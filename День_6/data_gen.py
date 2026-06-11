import numpy as np

np.random.seed(42)


def generate_sizes():
    return [100, 15000, 50000]


def generate_random_array(n):
    return np.random.randint(0, 100000, size=n).tolist()


def generate_sorted_array(n):
    return list(range(n))


def generate_reversed_array(n):
    return list(range(n, 0, -1))


def generate_matrix(n):
    return np.random.randint(0, 100, size=(n, n)).tolist()