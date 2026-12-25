from collections import defaultdict
from collections.abc import Sequence
from contextlib import suppress
from functools import cache
from itertools import combinations

import networkx as nx

type Room = Sequence[Sequence[str]]
type Rooms = dict[str, tuple[list[str], list[str]]]
type Weights = dict[tuple[str, int, int], dict[tuple[str, int, int], int]]


def main():
    rooms = get_rooms()

    print(part_1(rooms, 8))


def get_rooms() -> Rooms:
    with open('day_12.txt') as f:
        raw_rooms = list(map(str.strip, ''.join(f.readlines()).split('\n\n')))
    # raw_rooms = list(map(str.strip, ''.join(fileinput.input()).split('\n\n')))
    rooms = {}

    for i in range(0, len(raw_rooms), 3):
        name = raw_rooms[i].split('"')[1]
        recursive = raw_rooms[i + 1].split()
        mundane = raw_rooms[i + 2].split()
        rooms[name] = recursive, mundane

    return rooms


def get_mundane_weights(mun_room: Room) -> Weights:
    g = nx.Graph()

    for y, row in enumerate(mun_room):
        for x, tile in enumerate(row):
            if tile == '.':
                if y < len(mun_room) - 1 and mun_room[y + 1][x] == '.':
                    g.add_edge((y, x), (y + 1, x))
                if x < len(mun_room) - 1 and mun_room[y][x + 1] == '.':
                    g.add_edge((y, x), (y, x + 1))

    last_idx = len(mun_room) - 1
    mid_idx = len(mun_room) // 2
    weights = defaultdict(dict)

    for (a_name, a_yx), (b_name, b_yx) in combinations([('N', (0, mid_idx)),
                                                        ('E', (mid_idx, last_idx)),
                                                        ('S', (last_idx, mid_idx)),
                                                        ('W', (mid_idx, 0))], 2):
        with suppress(nx.NetworkXNoPath, nx.NodeNotFound):
            weight = nx.shortest_path_length(g, a_yx, b_yx)
            weights[a_name, 0, 0][b_name, 0, 0] = weight
            weights[b_name, 0, 0][a_name, 0, 0] = weight

    return weights


def simplify_weights(grid: Sequence[Sequence[Weights]], cell_doors: int) -> Weights:
    g = nx.Graph()
    entrances = []
    size = len(grid)

    for y, row in enumerate(grid):
        for x, distances in enumerate(row):
            for (a_dir, a_y, a_x), neighbors in distances.items():
                a_y += cell_doors * y
                a_x += cell_doors * x
                a = a_dir, a_y, a_x
                for (b_dir, b_y, b_x), weight in neighbors.items():
                    b_y += cell_doors * y
                    b_x += cell_doors * x
                    b = b_dir, b_y, b_x
                    g.add_edge(a, b, weight=weight)
                if a_dir == 'N':
                    if g.has_node(above := ('S', a_y - 1, a_x)):
                        g.add_edge(a, above, weight=1)
                elif a_dir == 'W':
                    if g.has_node(left := ('E', a_y, a_x - 1)):
                        g.add_edge(a, left, weight=1)
                if (y == 0 and a_dir == 'N'
                        or y == size - 1 and a_dir == 'S'
                        or x == 0 and a_dir == 'W'
                        or x == size - 1 and a_dir == 'E'):
                    entrances.append(a)

    weights = defaultdict(dict)

    for a, b in combinations(entrances, 2):
        with suppress(nx.NetworkXNoPath):
            weight = nx.shortest_path_length(g, a, b, weight='weight')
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
