import math
from collections import defaultdict
from collections.abc import Iterable, Mapping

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


def _find_distances(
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


def find_middle(graph: Graph) -> int:
    # Find any corner.
    for node, neighs in graph.items():
        if len(neighs) == 2:
            corner = node
            break
    else:
        raise ValueError

    # Find each node's distance from the corner.
    distances = _find_distances(graph, corner)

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
            for node, distance in _find_distances(graph, mid).items()
            if distance == half_size
        }
        for mid in mids
    ]
    middle, = a.intersection(b, c)

    return middle
