"""Verify the TTNOpt sample using its unit-length tree and rho = 0.2."""

import csv
from pathlib import Path
import sys

import networkx as nx
import numpy as np


def distances(path, n):
    with path.open() as stream:
        graph = nx.Graph((int(r["node1"]), int(r["node2"])) for r in csv.DictReader(stream))
    if not nx.is_tree(graph) or {v for v, d in graph.degree if d == 1} != set(range(n)):
        raise ValueError(f"Invalid tree or leaf labels in {path}")
    if any(d != 3 for v, d in graph.degree if v >= n):
        raise ValueError(f"Nonbinary tree in {path}")
    return np.array([[nx.shortest_path_length(graph, i, j) for j in range(n)] for i in range(n)])


def check(run):
    data = run / "normal_distribution_data"
    cov = np.load(data / "cov/cov.npy")
    n = len(cov)
    target = np.rint(np.log(cov) / np.log(0.2)).astype(int)
    np.testing.assert_allclose(0.2 ** target, cov, atol=0, rtol=1e-12)
    for stage in ("before", "after"):
        actual = distances(data / stage / "basic.csv", n)
        matches = np.count_nonzero(np.triu(actual == target, 1))
        print(f"{stage}: {matches}/{n*(n-1)//2} leaf-pair distances match")
    np.testing.assert_array_equal(actual, target)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
