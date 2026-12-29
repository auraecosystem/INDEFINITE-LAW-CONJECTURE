"""Statistical summaries and publication exports."""
from collections import defaultdict
import csv, json, math
from pathlib import Path
from typing import Iterable, Mapping

def summarize(records: Iterable[Mapping]) -> dict[str, dict]:
    grouped = defaultdict(lambda: defaultdict(list))
    for record in records:
        for metric, value in record["metrics"].items():
            grouped[record["experiment"]][metric].append(float(value))
    output = {}
    for experiment, metrics in grouped.items():
        output[experiment] = {}
        for metric, values in metrics.items():
            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / (len(values) - 1) if len(values) > 1 else 0.0
            output[experiment][metric] = {"n": len(values), "mean": mean, "std": math.sqrt(variance), "values": values}
    return output

def export_results(records: list[Mapping], output_dir: str | Path) -> dict[str, str]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    summary = summarize(records)
    json_path = destination / "summary.json"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    csv_path = destination / "summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["experiment", "metric", "n", "mean", "std"])
        writer.writeheader()
        for experiment, metrics in summary.items():
            for metric, stats in metrics.items():
                writer.writerow({"experiment": experiment, "metric": metric, **{k: stats[k] for k in ("n", "mean", "std")}})
    return {"json": str(json_path), "csv": str(csv_path)}

def export_latex(summary: Mapping[str, Mapping[str, Mapping]], *, metric: str = "test_accuracy", caption: str = "Experimental results", label: str = "tab:experimental-results") -> str:
    """Return a LaTeX table with mean, sample standard deviation and run count."""
    row_end = chr(92) * 2
    rows = []
    for experiment, metrics in summary.items():
        if metric not in metrics:
            continue
        stats = metrics[metric]
        escaped = experiment.replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")
        rows.append("{} & {:.3f} $\\pm$ {:.3f} & {} {}".format(escaped, stats["mean"], stats["std"], stats["n"], row_end))
    body = "\n".join(rows) if rows else "% No matching metric records"
    metric_name = metric.replace("_", r"\_")
    parts = [
        "\\begin{table}[ht]", "\\centering", "\\caption{" + caption + "}",
        "\\label{" + label + "}", "\\begin{tabular}{lrr}", "\\hline",
        "Experiment & " + metric_name + " (mean $\\pm$ SD) & $n$ " + row_end,
        "\\hline", body, "\\hline", "\\end{tabular}", "\\end{table}", ""
    ]
    return "\n".join(parts)

def plot_learning_curves(histories: list[Mapping[str, list[float]]], output_path: str | Path) -> str:
    """Plot mean learning curves with plus/minus one sample SD band."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("install matplotlib to create learning-curve plots") from exc
    if not histories:
        raise ValueError("at least one history is required")
    metrics = set.intersection(*(set(item) for item in histories))
    if not metrics:
        raise ValueError("histories have no metrics in common")
    fig, axes = plt.subplots(len(metrics), 1, squeeze=False, figsize=(8, 4 * len(metrics)))
    for axis, metric in zip(axes[:, 0], sorted(metrics)):
        series = [list(map(float, item[metric])) for item in histories]
        if any(not values for values in series):
            raise ValueError(f"empty learning curve for {metric}")
        width = min(map(len, series))
        matrix = [values[:width] for values in series]
        means = [sum(row[i] for row in matrix) / len(matrix) for i in range(width)]
        stds = [math.sqrt(sum((row[i] - means[i]) ** 2 for row in matrix) / (len(matrix) - 1)) if len(matrix) > 1 else 0.0 for i in range(width)]
        x = list(range(1, width + 1))
        axis.plot(x, means, label=metric)
        axis.fill_between(x, [m-s for m, s in zip(means, stds)], [m+s for m, s in zip(means, stds)], alpha=0.2)
        axis.set_xlabel("Epoch")
        axis.set_ylabel(metric)
        axis.grid(True, alpha=0.25)
        axis.legend()
    fig.tight_layout()
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return str(path)
