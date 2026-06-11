import pandas as pd
import numpy as np

from algorithms import *
from data_gen import *
from benchmark import *
from plots import *

results = []

sizes = generate_sizes()

for n in sizes:
    print(f"Обработка n = {n}")

    random_arr = generate_random_array(n)
    sorted_arr = generate_sorted_array(n)
    reversed_arr = generate_reversed_array(n)

    t = benchmark_algorithm(
        constant_access,
        (random_arr, n // 2)
    )

    results.append([
        "constant_access",
        n,
        "random",
        t
    ])

    t = benchmark_algorithm(
        binary_search,
        (sorted_arr, sorted_arr[-1])
    )

    results.append([
        "binary_search",
        n,
        "sorted",
        t
    ])

    t = benchmark_algorithm(
        linear_search,
        (random_arr, -1)
    )

    results.append([
        "linear_search",
        n,
        "random",
        t
    ])

    t = benchmark_algorithm(
        sum_elements,
        random_arr
    )

    results.append([
        "sum_elements",
        n,
        "random",
        t
    ])

    t = benchmark_algorithm(
        merge_sort,
        random_arr
    )

    results.append([
        "merge_sort",
        n,
        "random",
        t
    ])

    if n <= 15000:
        for case_name, arr in [
            ("best", sorted_arr),
            ("average", random_arr),
            ("worst", reversed_arr)
        ]:
            t = benchmark_algorithm(
                bubble_sort,
                arr,
                repeats=3
            )

            results.append([
                "bubble_sort",
                n,
                case_name,
                t
            ])

            t = benchmark_algorithm(
                insertion_sort,
                arr,
                repeats=3
            )

            results.append([
                "insertion_sort",
                n,
                case_name,
                t
            ])

matrix_sizes = [10, 30, 50]

heatmap_times = []

for size in matrix_sizes:
    a = generate_matrix(size)
    b = generate_matrix(size)

    t = benchmark_algorithm(
        matrix_multiply,
        (a, b),
        repeats=3
    )

    results.append([
        "matrix_multiply",
        size,
        "random",
        t
    ])

    heatmap_times.append(t)

fib_sizes = [10, 20, 30]

for n in fib_sizes:
    t = benchmark_algorithm(
        fibonacci_recursive,
        n,
        repeats=1
    )

    results.append([
        "fibonacci_recursive",
        n,
        "recursive",
        t
    ])

save_results("results.csv", results)

df = pd.DataFrame(
    results,
    columns=[
        "algorithm",
        "n",
        "case",
        "time"
    ]
)

plot_linear(df)
plot_loglog(df)
plot_best_worst(df)
plot_heatmap(matrix_sizes, heatmap_times)

print("Готово.")
print("Созданы:")
print("- results.csv")
print("- plot_linear.png")
print("- plot_loglog.png")
print("- plot_cases.png")
print("- plot_heatmap.png")