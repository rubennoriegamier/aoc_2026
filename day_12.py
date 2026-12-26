import fileinput
from collections import defaultdict
from collections.abc import Sequence
from contextlib import suppress
from functools import cache
from itertools import combinations

import rustworkx as rx

type Room = Sequence[Sequence[str]]
type Rooms = dict[str, tuple[list[str], list[str]]]
type Weights = dict[tuple[str, int, int], dict[tuple[str, int, int], int]]


def main():
    rooms = get_rooms()

    print(part_1(rooms, 8))


def get_rooms() -> Rooms:
    raw_rooms = list(map(str.strip, ''.join(fileinput.input()).split('\n\n')))
    rooms = {}

    for i in range(0, len(raw_rooms), 3):
        name = raw_rooms[i].split('"')[1]
        recursive = raw_rooms[i + 1].split()
        mundane = raw_rooms[i + 2].split()
        rooms[name] = recursive, mundane

    return rooms


def get_mundane_weights(mun_room: Room) -> Weights:
    g = rx.PyGraph()
    nodes = {}

    for y, row in enumerate(mun_room):
        for x, tile in enumerate(row):
            if tile == '.':
                yx = y, x
                idx = g.add_node(yx)
                nodes[yx] = idx
                if y > 0 and mun_room[y - 1][x] == '.':
                    g.add_edge(idx, nodes[y - 1, x], 1)
                if x > 0 and mun_room[y][x - 1] == '.':
                    g.add_edge(idx, nodes[y, x - 1], 1)

    mid_idx = len(mun_room) // 2
    last_idx = len(mun_room) - 1
    weights = defaultdict(dict)

    for (a_name, a_idx), (b_name, b_idx) in combinations([('N', nodes[0, mid_idx]),
                                                          ('E', nodes[mid_idx, last_idx]),
                                                          ('S', nodes[last_idx, mid_idx]),
                                                          ('W', nodes[mid_idx, 0])], 2):
        with suppress(IndexError):
            weight = round(rx.dijkstra_shortest_path_lengths(g, a_idx, float, goal=b_idx)[b_idx])
            weights[a_name, 0, 0][b_name, 0, 0] = weight
            weights[b_name, 0, 0][a_name, 0, 0] = weight

    return weights


def simplify_weights(grid: Sequence[Sequence[Weights]], cell_doors: int) -> Weights:
    g = rx.PyGraph(multigraph=False)
    nodes = {}
    entrances = set()
    last_idx = len(grid) - 1

    for y, row in enumerate(grid):
        for x, distances in enumerate(row):
            for (a_dir, a_y, a_x), neighbors in distances.items():
                a_y += cell_doors * y
                a_x += cell_doors * x
                a = a_dir, a_y, a_x
                if (a_idx := nodes.get(a)) is None:
                    a_idx = g.add_node(a)
                    nodes[a] = a_idx
                for (b_dir, b_y, b_x), weight in neighbors.items():
                    b_y += cell_doors * y
                    b_x += cell_doors * x
                    b = b_dir, b_y, b_x
                    if (b_idx := nodes.get(b)) is None:
                        b_idx = g.add_node(b)
                        nodes[b] = b_idx
                    g.add_edge(a_idx, b_idx, weight)
                if a_dir == 'N':
                    if above_idx := nodes.get(('S', a_y - 1, a_x)):
                        g.add_edge(a_idx, above_idx, 1)
                elif a_dir == 'W':
                    if left_idx := nodes.get(('E', a_y, a_x - 1)):
                        g.add_edge(a_idx, left_idx, 1)
                if (y == 0 and a_dir == 'N'
                        or y == last_idx and a_dir == 'S'
                        or x == 0 and a_dir == 'W'
                        or x == last_idx and a_dir == 'E'):
                    entrances.add(a_idx)

    weights = defaultdict(dict)

    for island in rx.connected_components(g):
        island.intersection_update(entrances)
        for a, b in combinations(island, 2):
            weight = round(rx.dijkstra_shortest_path_lengths(g, a, float, goal=b)[b])
            a = g[a]
            b = g[b]
            weights[a][b] = weight
            weights[b][a] = weight

    return weights


def part_1(rooms: Rooms, rec_cycles: int) -> int:
    size = len(next(iter(rooms.values()))[0])

    @cache
    def simplify_weights_(name: str, cycle: int) -> Weights:
        if cycle == -1:
            return get_mundane_weights(rooms[name][1])
        return simplify_weights([[simplify_weights_(name_, cycle - 1) for name_ in row]
                                 for row in rooms[name][0]], size ** cycle)

    return next(iter(next(iter(simplify_weights_('T', rec_cycles).values())).values()))


if __name__ == '__main__':
    main()
