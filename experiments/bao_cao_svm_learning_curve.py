"""Measure Linear SVM validation F1 at increasing train sizes without saving models."""

import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

from bao_cao_e09 import MODEL_ROOT, PROTOCOLS, TABLES
from extended_common import write_csv
from threadpoolctl import threadpool_limits  # type: ignore[import-untyped]

from pidefense.config import load_config
from pidefense.data.multisource import load_corpus, text_hash
from pidefense.data.schema import PromptSample
from pidefense.eval.metrics import compute_classification_metrics
from pidefense.models.extended import train_sparse
from pidefense.provenance import git_state, sha256, write_metadata
from pidefense.rng import SimRNG

FRACTIONS = (0.05, 0.10, 0.25, 0.50, 1.0)
THRESHOLD = 0.5
OUTPUT = TABLES / "bao_cao_svm_learning_curve.csv"


def identity(samples: tuple[PromptSample, ...]) -> list[dict[str, str]]:
    """Match the ordered train or validation membership saved in M10."""
    return [
        {"source_id": sample.source_id, "hash": text_hash(sample.text)} for sample in samples
    ]


def measure(
    protocol: str, config_path: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fit fresh TF-IDF and SVM on nested stratified train subsets, then score validation."""
    config = load_config(config_path)
    rng = SimRNG.from_config(config).generator
    corpus = load_corpus(config.data, rng, offline=True)
    train, validation = corpus.splits.train, corpus.splits.val
    baseline_path = MODEL_ROOT / protocol / "cpufull/svm/metadata.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    if (
        baseline["seed"] != config.seed
        or baseline["used_train"] != identity(train)
        or baseline["used_validation"] != identity(validation)
    ):
        raise ValueError("Learning-curve train/validation differ from the original E09 run")
    settings = baseline["compute_budget"]["settings"]
    labels: list[int] = [sample.label for sample in validation]
    texts = [sample.text for sample in validation]
    by_label = tuple(
        tuple(sample for sample in train if sample.label == label) for label in (0, 1)
    )
    shuffled = tuple(
        tuple(group[int(index)] for index in rng.permutation(len(group))) for group in by_label
    )
    rows = []
    with threadpool_limits(limits=int(settings["threads"])):
        for fraction in FRACTIONS:
            subset = (
                train
                if fraction == 1.0
                else tuple(
                    sample
                    for group in shuffled
                    for sample in group[: round(len(group) * fraction)]
                )
            )
            model, _ = train_sparse(
                subset,
                validation,
                rng,
                kind="svm",
                max_features=int(settings["max_features"]),
            )
            result = compute_classification_metrics(labels, model.score_batch(texts), THRESHOLD)
            row = {
                "protocol": protocol,
                "model": "svm",
                "fraction": fraction,
                "n_train": len(subset),
                "n_validation": len(validation),
                "threshold": THRESHOLD,
                "precision": result.precision,
                "recall": result.recall,
                "f1": result.f1,
                "roc_auc": result.roc_auc,
                "estimator_seed": model.random_state,
            }
            rows.append(row)
            print(f"{protocol}: train={len(subset)} validation F1={result.f1:.6f}", flush=True)
    return rows, {
        "seed": config.seed,
        "config": asdict(config),
        "settings": settings,
        "checkpoint_metadata_sha256": sha256(baseline_path),
        "config_sha256": sha256(config_path),
        "original_split_digest": baseline["split_digest"],
    }


def main() -> None:
    """Save an isolated CSV and its provenance. Test rows never enter fitting or scoring."""
    rows: list[dict[str, Any]] = []
    runs = {}
    for protocol, config_path in PROTOCOLS.items():
        protocol_rows, metadata = measure(protocol, config_path)
        rows.extend(protocol_rows)
        runs[protocol] = metadata
    write_csv(OUTPUT, rows)
    write_metadata(
        OUTPUT.with_suffix(".metadata.json"),
        {
            **git_state(),
            "runs": runs,
            "script_sha256": sha256(Path(__file__)),
            "versions": {
                name: version(name)
                for name in ("numpy", "scikit-learn", "scipy", "pandas", "pyarrow", "threadpoolctl")
            },
            "partition": "validation",
            "method": "seeded nested train subsets by label, fresh fit, fixed 0.5 cutoff",
            "fractions": FRACTIONS,
            "threshold": THRESHOLD,
            "checkpoints_written": False,
        },
        [OUTPUT],
    )


if __name__ == "__main__":
    main()
