"""Reproduce sorting-event animation and validated timing charts."""

import random
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

from sorting_benchmark import ALGORITHMS, benchmark, trace_sort, write_csv
from sorting_benchmark.benchmark import SCENARIOS

PALETTE = [
    "#a8e7d1",
    "#a9d6f5",
    "#c7b9f3",
    "#f8b3d1",
    "#ffc7ad",
    "#f2e1a4",
    "#8ccfc4",
    "#94b0e8",
    "#e4a8f2",
    "#f7d2d7",
]


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def render_traces(output):
    values = [i * 2209 for i in range(1, 49)]
    random.Random(31).shuffle(values)
    traces = {name: trace_sort(values, name, max_frames=100) for name in ALGORITHMS}
    frames = []
    for i in range(72):
        fraction = i / 71
        canvas = Image.new("RGB", (1240, 660), "#202b3e")
        draw = ImageDraw.Draw(canvas)
        draw.text(
            (30, 15), "Sorting algorithms | actual execution events", font=font(30), fill="#edf1ff"
        )
        draw.text(
            (30, 55),
            "48 identical shuffled integer keys   /   per-algorithm event progress   /   highlighted writes or swaps",
            font=font(16),
            fill="#a9d6f5",
        )
        for j, (name, states) in enumerate(traces.items()):
            x, y = 25 + (j % 5) * 242, 100 + (j // 5) * 267
            draw.rounded_rectangle((x, y, x + 225, y + 250), radius=10, fill="#29384f")
            state = states[round(fraction * (len(states) - 1))]
            draw.text((x + 12, y + 11), name.title() + " sort", font=font(18), fill=PALETTE[j])
            label = (
                "Built-in: before / after"
                if name == "tim"
                else f"Event {state.event:,} / {states[-1].event:,}"
            )
            draw.text((x + 12, y + 36), label, font=font(12), fill="#edf1ff")
            baseline = y + 212
            for k, value in enumerate(state.values):
                left = x + 12 + 4 * k
                height = int(150 * value / max(values))
                color = (
                    "#fff6dc"
                    if k in state.active
                    else PALETTE[min(9, (value - 1) * 10 // max(values))]
                )
                draw.rectangle((left, baseline - height, left + 2, baseline), fill=color)
            draw.rectangle((x + 12, y + 229, x + 212, y + 234), fill="#1a2434")
            draw.rectangle(
                (x + 12, y + 229, x + 12 + int(200 * fraction), y + 234), fill=PALETTE[j]
            )
        draw.text(
            (30, 633),
            "Events are normalized for comparison; their duration is measured independently.",
            font=font(14),
            fill="#cad8ee",
        )
        frames.append(canvas)
    frames[34].save(output / "sorting_steps.png", optimize=True)
    frames[0].save(
        output / "sorting_steps.gif",
        save_all=True,
        append_images=frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )


def render_benchmark(output):
    sizes = (64, 256, 1024, 2048)
    results = benchmark(sizes=sizes, repeats=3)
    write_csv(results, output / "benchmark.csv")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": "#edf1ff",
            "axes.facecolor": "#29384f",
            "axes.labelcolor": "#edf1ff",
            "axes.edgecolor": "#54647c",
            "xtick.color": "#cad8ee",
            "ytick.color": "#cad8ee",
            "grid.color": "#54647c",
            "figure.facecolor": "#202b3e",
        }
    )
    fig, axes = plt.subplots(2, 3, figsize=(13, 8), layout="constrained")
    fig.suptitle(
        "Sorting performance | median of three validated runs", fontsize=23, fontweight="bold"
    )
    for ax, scenario in zip(axes.flat, SCENARIOS, strict=False):
        for j, name in enumerate(ALGORITHMS):
            rows = [r for r in results if r.scenario == scenario and r.algorithm == name]
            ax.plot(
                [r.size for r in rows],
                [r.median_ns / 1e6 for r in rows],
                color=PALETTE[j],
                marker="o",
                ms=3,
                lw=1.6,
                label=name.title(),
            )
        ax.set(
            xscale="log",
            yscale="log",
            xlabel="Values",
            ylabel="Median time (ms)",
            title=scenario.replace("_", " ").title(),
        )
        ax.grid(alpha=0.2)
    final = axes.flat[-1]
    ranking = sorted(
        (r for r in results if r.scenario == "random" and r.size == sizes[-1]),
        key=lambda r: r.median_ns,
        reverse=True,
    )
    final.barh(
        [r.algorithm.title() for r in ranking],
        [r.median_ns / 1e6 for r in ranking],
        color=[PALETTE[list(ALGORITHMS).index(r.algorithm)] for r in ranking],
    )
    final.set(xscale="log", xlabel="Median time (ms)", title=f"Random | {sizes[-1]:,} values")
    final.grid(axis="x", alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="outside lower center", ncols=5, frameon=False, labelcolor="#edf1ff"
    )
    fig.savefig(output / "benchmark.png", dpi=112)
    plt.close(fig)
    print(f"Validated {len(results)} median measurements across {len(SCENARIOS)} workloads.")


if __name__ == "__main__":
    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    render_traces(output)
    render_benchmark(output)
