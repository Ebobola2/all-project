import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


def plot_linear(df):
    fig, ax = plt.subplots(figsize=(10, 6))

    algorithms = df["algorithm"].unique()

    for algo in algorithms:
        subset = df[df["algorithm"] == algo]

        ax.plot(
            subset["n"],
            subset["time"],
            marker="o",
            label=algo
        )

    ax.set_title("Линейный график")
    ax.set_xlabel("Размер входа")
    ax.set_ylabel("Время")

    ax.legend()

    fig.savefig(
        "plot_linear.png",
        dpi=150,
        bbox_inches="tight"
    )


def plot_loglog(df):
    fig, ax = plt.subplots(figsize=(10, 6))

    algorithms = df["algorithm"].unique()

    for algo in algorithms:
        if algo == "fibonacci_recursive":
            continue

        subset = df[df["algorithm"] == algo]

        ax.loglog(
            subset["n"],
            subset["time"],
            marker="o",
            label=algo
        )

    ax.set_title("Log-Log график")
    ax.set_xlabel("Размер входа")
    ax.set_ylabel("Время")

    ax.legend()

    fig.savefig(
        "plot_loglog.png",
        dpi=150,
        bbox_inches="tight"
    )


def plot_best_worst(df):
    fig, ax = plt.subplots(figsize=(10, 6))

    target_algorithms = [
        "bubble_sort",
        "merge_sort"
    ]

    for algo in target_algorithms:
        subset = df[df["algorithm"] == algo]

        for case in subset["case"].unique():
            data = subset[subset["case"] == case]

            ax.plot(
                data["n"],
                data["time"],
                marker="o",
                label=f"{algo} - {case}"
            )

    ax.set_title("Лучший / средний / худший случаи")
    ax.set_xlabel("Размер входа")
    ax.set_ylabel("Время")

    ax.legend()

    fig.savefig(
        "plot_cases.png",
        dpi=150,
        bbox_inches="tight"
    )


def plot_heatmap(matrix_sizes, times):
    fig, ax = plt.subplots(figsize=(8, 6))

    heatmap = np.array(times).reshape(len(matrix_sizes), 1)

    im = ax.imshow(heatmap, aspect="auto")

    ax.set_yticks(range(len(matrix_sizes)))
    ax.set_yticklabels(matrix_sizes)

    ax.set_xticks([0])
    ax.set_xticklabels(["matrix_multiply"])

    fig.colorbar(im)

    ax.set_title("Heatmap времени матричного умножения")

    fig.savefig(
        "plot_heatmap.png",
        dpi=150,
        bbox_inches="tight"
    )