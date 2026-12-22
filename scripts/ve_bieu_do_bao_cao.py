"""Vẽ sơ đồ và biểu đồ báo cáo từ số liệu E09, M10 và E08 đã lưu."""

import csv
from collections import Counter
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "docs/bao_cao/figures"
PROTOCOLS = {
    "random_stratified": "Chia phân tầng",
    "source_held_out": "Giữ riêng nguồn",
}
MODELS = {
    "svm": ("Linear SVM", "#195691"),
    "sgd": ("SGD", "#b45818"),
    "textcnn": ("TextCNN", "#008278"),
}
LABELS = (("0", "Lành", "#556980"), ("1", "Injection", "#a76442"))


def read(name: str) -> list[dict[str, str]]:
    """Đọc các hàng CSV, giữ định dạng gốc cho tên và định danh."""
    with (TABLES / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save(fig: Figure, name: str) -> None:
    """Lưu PNG 300 dpi và giải phóng figure."""
    directory = FIGURES / name
    fig.savefig(directory, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def diagram() -> None:
    """Thể hiện bước fit, luồng validation và đường đi của test giữ riêng."""
    fig, ax = plt.subplots(figsize=(8.1, 5.5))
    ax.set(xlim=(0, 10), ylim=(-0.41, 7.22))
    ax.axis("off")

    def box(x: float, y: float, w: float, label: str, color: str = "#eaf1f8") -> None:
        """Vẽ nút tại tâm x, y."""
        ax.add_patch(
            FancyBboxPatch(
                (x - w / 2, y - 0.35),
                w,
                0.70,
                boxstyle="round,pad=0.08,rounding_size=0.10",
                facecolor=color,
                edgecolor="#405870",
                linewidth=1.15,
            )
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=10.5, color="#142d45")

    def arrow(start: tuple[float, float], end: tuple[float, float]) -> None:
        """Nối hai nút theo hướng xử lý dữ liệu."""
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={"arrowstyle": "-|>", "color": "#405870", "lw": 1.25},
        )

    box(5, 6.75, 3.0, "1. Dataset đa nguồn")
    box(5, 5.75, 3.5, "2. Chia Train / Validation / Test")
    for x, label in ((1.7, "Train"), (5.0, "Validation"), (8.3, "Test giữ riêng")):
        box(x, 4.60, 2.5, label)
        arrow((5, 5.30), (x, 5.03))
    box(
        5.0,
        3.42,
        9.3,
        "3. Tiền xử lý\nFit trên train · Dùng lại bộ biến đổi cho validation và test",
    )
    for x in (1.7, 5.0, 8.3):
        arrow((x, 4.16), (x, 3.85))
    box(1.7, 2.28, 2.8, "4. Thuật toán\nSVM / SGD / TextCNN")
    box(1.7, 1.18, 2.8, "5. Huấn luyện")
    box(5.0, 1.18, 2.8, "Chọn mô hình và ngưỡng\ntrên validation")
    box(8.3, 1.18, 2.8, "Suy luận với mô hình\nvà ngưỡng đã chốt", "#edf5f0")
    arrow((1.7, 2.98), (1.7, 2.72))
    arrow((1.7, 1.84), (1.7, 1.62))
    for x in (5, 8.3):
        arrow((x, 2.98), (x, 1.62))
    arrow((3.18, 1.18), (3.52, 1.18))
    arrow((6.48, 1.18), (6.82, 1.18))
    box(8.3, 0.08, 2.8, "6. Kết quả trên test", "#edf5f0")
    arrow((8.3, 0.74), (8.3, 0.52))
    save(fig, "01_quy_trinh_ai.png")


def label_distribution() -> None:
    """Cộng số đếm theo nhãn và tập từ thống kê M9."""
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.2), layout="constrained")
    for ax, (protocol, title) in zip(axes, PROTOCOLS.items(), strict=True):
        name = (
            "data_stats.csv"
            if protocol == "random_stratified"
            else "data_stats_source_held_out.csv"
        )
        counts: Counter[tuple[str, str]] = Counter()
        for row in read(name):
            counts[row["split"], row["label"]] += int(row["count"])
        x = np.arange(3)
        for index, (label, display, color) in enumerate(LABELS):
            ax.bar(
                x + (index - 0.5) * 0.33,
                [counts[p, label] for p in ("train", "val", "test")],
                0.33,
                color=color,
                label=display,
            )
        ax.set(title=title, ylabel="Số mẫu", xticks=x, xticklabels=["Train", "Validation", "Test"])
        ax.legend()
    save(fig, "02_phan_bo_nhan.png")


def test_rows() -> dict[tuple[str, str], dict[str, str]]:
    """Tra chỉ số theo cặp giao thức, mô hình từ bảng tổng hợp đã xác minh."""
    return {(row["protocol"], row["model"]): row for row in read("bao_cao_e09_test.csv")}


def model_bars(test: dict[tuple[str, str], dict[str, str]], latency: bool = False) -> None:
    """So sánh các chỉ số cùng giao thức, với màu cố định của mỗi mô hình."""
    keys = ("latency_mean_ms", "latency_p95_ms") if latency else ("precision", "recall", "f1")
    labels = ["Trung bình", "p95"] if latency else ["Precision", "Recall", "F1"]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.55), layout="constrained")
    for ax, (protocol, title) in zip(axes, PROTOCOLS.items(), strict=True):
        x = np.arange(len(keys))
        for i, (model, (name, color)) in enumerate(MODELS.items()):
            values = [float(test[protocol, model][key]) for key in keys]
            ax.bar(
                x + (i - 1) * 0.24,
                values if latency else np.array(values) * 100,
                width=0.23,
                color=color,
                label=name,
            )
        ax.set(
            title=title,
            ylabel="Độ trễ (ms)" if latency else "Điểm (%)",
            xticks=x,
            xticklabels=labels,
            ylim=(0, 6.4 if latency else 108),
        )
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="outside upper center", ncols=3, frameon=False)
    save(fig, "10_do_tre.png" if latency else "03_precision_recall_f1.png")


def epochs() -> None:
    """Vẽ BCE train/validation và F1 validation theo đúng cột trong log."""
    fig, axes = plt.subplots(2, 2, figsize=(8.4, 5.55), layout="constrained")
    for col, model in enumerate(("sgd", "textcnn")):
        title, color = MODELS[model]
        rows = read(f"m10_random_stratified_{model}_training_log_cpufull.csv")
        x = [int(row["epoch"]) for row in rows]
        for key, label, style in (("train_loss", "Train", "-"), ("val_loss", "Validation", "--")):
            axes[0, col].plot(x, [float(row[key]) for row in rows], style, color=color, label=label)
        axes[0, col].set(title=title, xlabel="Epoch", ylabel="Binary log loss")
        axes[0, col].legend()
        axes[1, col].plot(
            x, [float(row["val_f1"]) for row in rows], color=color, marker=".", label="Validation"
        )
        axes[1, col].set(xlabel="Epoch", ylabel="F1 lớp injection")
        axes[1, col].legend()
        for row in rows:
            if row.get("selected_checkpoint") == "1":
                for ax in axes[:, col]:
                    ax.axvline(int(row["epoch"]), color="#6b7280", linestyle=":", linewidth=1.3)
    save(fig, "04_theo_epoch.png")


def learning_curve() -> None:
    """Vẽ các lần fit SVM đã chạy và kết quả E08 đã lưu của SGD."""
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.4), layout="constrained", sharey=True)
    svm = read("bao_cao_svm_learning_curve.csv")
    for ax, (protocol, title) in zip(axes, PROTOCOLS.items(), strict=True):
        for model, rows in (
            ("svm", [r for r in svm if r["protocol"] == protocol]),
            ("sgd", read(f"e08_{protocol}_full.csv")),
        ):
            label, color = MODELS[model]
            ax.plot(
                [int(r["n_train"]) for r in rows],
                [float(r["f1"]) for r in rows],
                color=color,
                marker="o",
                label=label,
            )
        ax.set(title=title, xlabel="Số mẫu train", ylabel="F1 lớp injection trên validation")
        ax.legend(fontsize=9)
    save(fig, "05_learning_curve.png")


def confusion(test: dict[tuple[str, str], dict[str, str]]) -> None:
    """Vẽ số đếm TN, FP, FN, TP với độ đậm chuẩn hóa theo nhãn thật."""
    fig, grid = plt.subplots(2, 3, figsize=(8.4, 5.1), layout="constrained")
    for i, (protocol, title) in enumerate(PROTOCOLS.items()):
        for j, (model, (name, color)) in enumerate(MODELS.items()):
            ax = grid[i, j]
            row = test[protocol, model]
            values = np.array([[int(row["tn"]), int(row["fp"])], [int(row["fn"]), int(row["tp"])]])
            relative = values / values.sum(axis=1, keepdims=True)
            ax.imshow(
                relative,
                vmin=0,
                vmax=1,
                cmap=LinearSegmentedColormap.from_list(model, ("#f7fafc", color)),
            )
            for y, x in np.ndindex(values.shape):
                ax.text(
                    x,
                    y,
                    str(values[y, x]),
                    ha="center",
                    va="center",
                    fontsize=11,
                    color="white" if relative[y, x] > 0.65 else "#172a3e",
                )
            ax.set(
                title=f"{title}\n{name}",
                xticks=(0, 1),
                yticks=(0, 1),
                xticklabels=("Lành", "Injection"),
                yticklabels=("Lành", "Injection"),
                ylabel="Nhãn thật" if j == 0 else "",
                xlabel="Nhãn dự đoán" if i == 1 else "",
            )
    save(fig, "06_confusion_matrix.png")


def ranking_curves(test: dict[tuple[str, str], dict[str, str]], pr: bool = False) -> None:
    """Dùng các điểm ROC/PR đã lưu trên test, ghi AUC của ROC trong chú giải."""
    kind, x_key, y_key = ("pr", "recall", "precision") if pr else ("roc", "fpr", "tpr")
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.5), layout="constrained")
    for ax, (protocol, title) in zip(axes, PROTOCOLS.items(), strict=True):
        rows = read(f"e09_{protocol}_{kind}_cpufull.csv")
        for model, (name, color) in MODELS.items():
            points = [r for r in rows if r["model"] == model]
            auc = f"{float(test[protocol, model]['roc_auc']):.3f}".replace(".", ",")
            ax.plot(
                [float(r[x_key]) for r in points],
                [float(r[y_key]) for r in points],
                color=color,
                label=name if pr else f"{name} (AUC {auc})",
                linewidth=1.8,
            )
        if not pr:
            ax.plot([0, 1], [0, 1], "--", color="#a0a7af", linewidth=1)
        ax.set(
            title=title,
            xlabel="Recall" if pr else "FPR",
            ylabel="Precision" if pr else "TPR",
            xlim=(0, 1.01),
            ylim=(0, 1.045),
        )
        ax.legend(loc="lower left" if pr else "lower right", fontsize=8)
    save(fig, "08_precision_recall.png" if pr else "07_roc.png")


def validation_thresholds() -> None:
    """Vẽ F1 validation theo điểm cắt, đánh dấu ngưỡng E09 của từng mô hình."""
    summary = read("bao_cao_e09_validation.csv")
    rows = read("bao_cao_e09_validation_curve.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.45), layout="constrained")
    for ax, (protocol, title) in zip(axes, PROTOCOLS.items(), strict=True):
        for model, (name, color) in MODELS.items():
            points = [row for row in rows if row["protocol"] == protocol and row["model"] == model]
            selected = next(
                row
                for row in summary
                if row["protocol"] == protocol
                and row["model"] == model
                and row["point"] == "frozen_e09"
            )
            ax.step(
                [float(r["threshold"]) for r in points],
                [float(r["f1"]) for r in points],
                where="pre",
                color=color,
                label=name,
                alpha=0.9,
            )
            ax.scatter(
                float(selected["threshold"]), float(selected["f1"]), color=color, s=22, zorder=4
            )
        ax.set(
            title=title,
            xlabel="Ngưỡng quyết định",
            ylabel="F1 lớp injection",
            xlim=(0, 1),
            ylim=(0, 1.04),
        )
        ax.legend(loc="lower left", fontsize=8)
    save(fig, "09_f1_theo_nguong.png")


def main() -> None:
    """Sinh các hình từ artifact đã lưu, theo thứ tự xuất hiện trong báo cáo."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": "#253746",
        }
    )
    test = test_rows()
    diagram()
    label_distribution()
    model_bars(test)
    epochs()
    learning_curve()
    confusion(test)
    ranking_curves(test)
    ranking_curves(test, pr=True)
    validation_thresholds()
    model_bars(test, latency=True)


if __name__ == "__main__":
    main()
