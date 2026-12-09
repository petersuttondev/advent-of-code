import math
from collections import defaultdict
from collections.abc import Iterable, Mapping
from itertools import count

type Graph = Mapping[int, tuple[int, ...]]


def parse_graph(text: str) -> Graph:
    graph: defaultdict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        node_name, _, neigh_names = line.partition("-")
        node = int(node_name)
        neigh = tuple(map(int, neigh_names.split(",")))
        graph[node].update(neigh)
        for light_b in neigh:
            graph[light_b].add(node)
    return {node: tuple(neighs) for node, neighs in graph.items()}


def calc_grid_size(graph: Graph) -> int:
    size = math.sqrt(len(graph))
    assert size.is_integer()
    size = int(size)
    assert size % 2 == 1
    return size


def find_distances(
    graph: Mapping[int, Iterable[int]], from_: int
) -> dict[int, int]:
    distances: dict[int, int] = {from_: 0}
    frontier = [from_]
    while frontier:
        node = frontier.pop(0)
        distance = distances[node] + 1
        for neigh in graph[node]:
            if neigh not in distances:
                distances[neigh] = distance
                frontier.append(neigh)
    return distances


def rotate_matrix(m: list[list[int]]) -> list[list[int]]:
    return [
        [m[j][i] for j in range(len(m))] for i in range(len(m[0]) - 1, -1, -1)
    ]


def recover_locs(conns: Graph):
    # Find the corners:
    corners: list[int] = []
    for node, neighs in conns.items():
        if len(neighs) == 2:
            corners.append(node)
            if len(corners) == 4:
                break
    else:
        raise ValueError

    corners.sort()
    tl = corners[0]
    tl_dists = find_distances(conns, tl)
    corners.sort(key=lambda corner: tl_dists[corner])
    tr, _ = corners[1:3]

    left = tl
    right = tr
    seen: set[int] = set()
    by_idx: dict[tuple[int, int], int] = {}
    by_node: dict[int, tuple[int, int]] = {}
    size = calc_grid_size(conns)
    for i in count():
        node = left
        stop_dists = find_distances(conns, right)
        for j in count():
            seen.add(node)
            idx = (j, i)
            by_idx[idx] = node
            by_node[node] = idx
            if node == right:
                break
            node = min(conns[node], key=lambda neigh: stop_dists[neigh])
        if i + 1 == size:
            break
        (left,) = (neigh for neigh in conns[left] if neigh not in seen)
        (right,) = (neigh for neigh in conns[right] if neigh not in seen)

    mat = [[by_idx[(j, i)] for j in range(size)] for i in range(size)]
    # mat = rotate_matrix(mat)
    mat = [row[::-1] for row in mat]
    mat = mat[::-1]
    assert mat[20][20] == 1552
    for row in mat:
        for node in row:
            if node in {1, 2, 3, 2026}:
                print("\033[0;45m", end="")
            print(f"{node:#4d}", end=" ")
            if node in {1, 2, 3, 2026}:
                print("\033[0m", end="")
        print()
    archors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    by_node = {
        node: (j, i) for i, row in enumerate(mat) for j, node in enumerate(row)
    }
    x1, y1 = archors[1]
    j1, i1 = by_node[1]
    x2, y2 = archors[2]
    j2, i2 = by_node[2]
    x3, y3 = archors[3]
    j3, i3 = by_node[3]
    print(x1 - j1)
    print(x2 - j2)
    print(x3 - j3)
    print(y1 - i1)
    print(y2 - i2)
    print(y3 - i3)
    j, i = by_node[2026]
    print(j + 20, i + 26)


def find_middle(graph: Graph) -> int:
    # Find any corner.
    for node, neighs in graph.items():
        if len(neighs) == 2:
            corner = node
            break
    else:
        raise ValueError

    # Find each node's distance from the corner.
    distances = find_distances(graph, corner)

    # Find the mid point of 3 edges
    size = calc_grid_size(graph)
    half_size = size // 2
    mid_distances = frozenset((half_size, size + half_size - 1))
    mids: list[int] = []
    for node, neighs in graph.items():
        if len(neighs) == 3 and distances[node] in mid_distances:
            mids.append(node)
            if len(mids) == 3:
                break
    assert len(mids) == 3

    # The middle is half way across the grid from each mid point.
    a, b, c = [
        {
            node
            for node, distance in find_distances(graph, mid).items()
            if distance == half_size
        }
        for mid in mids
    ]
    (middle,) = a.intersection(b, c)

    return middle
