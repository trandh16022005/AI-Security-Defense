"""Derive report metrics from E09 and score only its frozen validation partitions."""

import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

import numpy as np
from extended_common import write_csv
from extended_plotting import read_csv
from threadpoolctl import threadpool_limits  # type: ignore[import-untyped]

from pidefense.config import load_config
from pidefense.data.multisource import load_corpus, text_hash
from pidefense.models.checkpoint import load_checkpoint
from pidefense.models.extended import SparseDetector
from pidefense.models.neural import NeuralDetector, torch_backend
from pidefense.provenance import git_state, sha256, split_digest, write_metadata
from pidefense.rng import SimRNG

PROTOCOLS = {
    "random_stratified": Path("configs/data_multisource.yaml"),
    "source_held_out": Path("configs/data_source_held_out.yaml"),
}
MODELS = ("svm", "sgd", "textcnn")
TABLES = Path("results/tables")
MODEL_ROOT = Path("results/models")


def metrics(tp: int, tn: int, fp: int, fn: int) -> dict[str, float | int]:
    """Compute accuracy, injection metrics and the unweighted mean of both class F1s."""
    f1 = 2 * tp / (2 * tp + fp + fn)
    benign_f1 = 2 * tn / (2 * tn + fp + fn)
    return {
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": (tp + tn) / (tp + tn + fp + fn),
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn),
        "f1": f1,
        "f1_macro": (f1 + benign_f1) / 2,
        "fpr": fp / (fp + tn),
        "fnr": fn / (fn + tp),
    }


def threshold_curve(
    labels: list[int], scores: list[float], stored_threshold: float
) -> list[dict[str, float | int]]:
    """Use an inclusive threshold at every distinct score, 0.5 and the frozen cutoff."""
    values = np.asarray(scores)
    positive = np.sort(values[np.asarray(labels) == 1])
    negative = np.sort(values[np.asarray(labels) == 0])
    points = np.unique(np.r_[0.0, values, 0.5, stored_threshold, 1.0])
    true_positive = len(positive) - np.searchsorted(positive, points)
    false_positive = len(negative) - np.searchsorted(negative, points)
    return [
        {
            "threshold": float(cutoff),
            **metrics(int(tp), len(negative) - int(fp), int(fp), len(positive) - int(tp)),
        }
        for cutoff, tp, fp in zip(points, true_positive, false_positive, strict=True)
    ]


def evaluate_protocol(
    protocol: str, config_path: Path
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Verify the cached test table and score the matching validation IDs on CPU."""
    config = load_config(config_path)
    corpus = load_corpus(config.data, SimRNG.from_config(config).generator, offline=True)
    digest = split_digest(corpus.splits)
    validation = corpus.splits.val
    validation_ids = [
        {"source_id": sample.source_id, "hash": text_hash(sample.text)} for sample in validation
    ]
    texts = [sample.text for sample in validation]
    labels: list[int] = [sample.label for sample in validation]
    table = TABLES / f"e09_{protocol}_cpufull.csv"
    manifest = table.with_suffix(".metadata.json")
    e09 = json.loads(manifest.read_text(encoding="utf-8"))
    artifacts = {Path(path): checksum for path, checksum in e09["artifact_sha256"].items()}
    if (
        e09["split_digest"] != digest
        or e09["seed"] != config.seed
        or artifacts.get(table) != sha256(table)
    ):
        raise ValueError("E09 test table or split failed verification")
    expected_checkpoints = {
        Path(path): checksum for path, checksum in e09["checkpoint_metadata_sha256"].items()
    }
    test_by_model = {row["model"]: row for row in read_csv(table)}
    test_rows: list[dict[str, Any]] = []
    validation_rows: list[dict[str, Any]] = []
    curves: list[dict[str, Any]] = []
    inputs = {str(path): sha256(path) for path in (config_path, table, manifest)}
    for model in MODELS:
        directory = MODEL_ROOT / protocol / "cpufull" / model
        checkpoint = directory / "metadata.json"
        checkpoint_hash = sha256(checkpoint)
        if expected_checkpoints.get(checkpoint) != checkpoint_hash:
            raise ValueError("Checkpoint differs from E09")
        metadata = json.loads(checkpoint.read_text(encoding="utf-8"))
        if metadata["used_validation"] != validation_ids:
            raise ValueError("Validation rows differ from the checkpoint manifest")
        original = test_by_model[model]
        cutoff = float(original["threshold"])
        if cutoff != metadata["threshold"] or original["status"] != "completed":
            raise ValueError("E09 row does not match the completed checkpoint")
        observed = metrics(*(int(float(original[key])) for key in ("tp", "tn", "fp", "fn")))
        if sum(int(observed[key]) for key in ("tp", "tn", "fp", "fn")) != len(corpus.splits.test):
            raise ValueError("E09 confusion counts do not cover the frozen test split")
        identity = {"protocol": protocol, "model": model}
        test_rows.append(
            {
                **identity,
                "n_test": len(corpus.splits.test),
                "threshold": cutoff,
                **observed,
                **{
                    key: float(original[key])
                    for key in ("roc_auc", "latency_mean_ms", "latency_median_ms", "latency_p95_ms")
                },
                "model_bytes": int(original["model_bytes"]),
            }
        )
        detector = load_checkpoint(directory, trusted=True, expected_split=digest)
        if not isinstance(detector, SparseDetector | NeuralDetector):
            raise TypeError("Expected a batch-capable E09 detector")
        points = threshold_curve(labels, detector.score_batch(texts), cutoff)
        curves.extend({**identity, **point} for point in points)
        for name, threshold in (("frozen_e09", cutoff), ("fixed_0.5", 0.5)):
            point = next(point for point in points if point["threshold"] == threshold)
            validation_rows.append(
                {**identity, "n_validation": len(labels), "point": name, **point}
            )
        inputs[str(checkpoint)] = checkpoint_hash
        print(f"Verified and scored {protocol}/{model}: {len(labels)} validation rows", flush=True)
    return test_rows, validation_rows, curves, {
        "config": asdict(config),
        "seed": config.seed,
        "split_digest": digest,
        "input_sha256": inputs,
    }


def main() -> None:
    """Write source-linked metrics and threshold curves without text or model fitting."""
    all_test: list[dict[str, Any]] = []
    all_validation: list[dict[str, Any]] = []
    all_curves: list[dict[str, Any]] = []
    runs = {}
    torch = torch_backend()
    torch.set_num_threads(2)
    with threadpool_limits(limits=2):
        for protocol, config_path in PROTOCOLS.items():
            test, validation, curves, metadata = evaluate_protocol(protocol, config_path)
            all_test.extend(test)
            all_validation.extend(validation)
            all_curves.extend(curves)
            runs[protocol] = metadata
    artifacts = [
        TABLES / "bao_cao_e09_test.csv",
        TABLES / "bao_cao_e09_validation.csv",
        TABLES / "bao_cao_e09_validation_curve.csv",
    ]
    for path, rows in zip(artifacts, (all_test, all_validation, all_curves), strict=True):
        write_csv(path, rows)
    write_metadata(
        TABLES / "bao_cao_e09.metadata.json",
        {
            **git_state(),
            "runs": runs,
            "script_sha256": sha256(Path(__file__)),
            "versions": {
                name: version(name)
                for name in (
                    "numpy", "scikit-learn", "scipy", "pandas", "pyarrow", "torch", "joblib"
                )
            },
            "compute": {"device": "cpu", "threads": 2, "partition": "validation"},
            "test_policy": "read verified E09 aggregates; no test inference or threshold changes",
        },
        artifacts,
    )


if __name__ == "__main__":
    main()
