import csv
import time
import statistics
from tqdm import tqdm


def benchmark_algorithm(func, data, repeats=7):

    times = []

    for _ in range(repeats):
        start = time.perf_counter()

        if isinstance(data, tuple):
            func(*data)
        else:
            func(data)

        end = time.perf_counter()

        times.append(end - start)

    return statistics.median(times)


def save_results(filename, rows):

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "algorithm",
            "n",
            "case",
            "time"
        ])

        writer.writerows(rows)