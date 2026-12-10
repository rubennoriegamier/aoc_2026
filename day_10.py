import fileinput
import sys
from collections import deque
from collections.abc import Iterable
from functools import cache, reduce
from operator import mul

import networkx as nx


def main():
    regions = get_regions(map(str.rstrip, fileinput.input()))

    print(part_1(regions))
    print(part_2(regions))


def get_regions(lines: Iterable[str]) -> list[list[str]]:
    regions = [[]]

    for line in lines:
        if line:
            regions[-1].append(line)
        else:
            regions.append([])

    return regions


def remove_dead_ends(region: list[str]) -> list[str]:
    region = list(map(list, region))
    paths = deque((y, x)
                  for y, row in enumerate(region)
                  for x, tile in enumerate(row)
                  if tile == '.')

    while paths:
        y, x = paths.popleft()
        if region[y][x] == '.':
            next_paths = [(y_, x_)
                          for y_offset, x_offset in [(-1, 0), (0, 1), (1, 0), (0, -1)]
                          if region[y_ := y + y_offset][x_ := x + x_offset] != '#']
            if len(next_paths) == 1:
                region[y][x] = '#'
                paths.append(next_paths[0])

    return list(map(''.join, region))


def part_1(regions: list[list[str]]) -> int:
    # noinspection bad-return
    return reduce(mul, (sum(1
                            for row in region
                            for tile in row
                            if tile in '.S')
                        for region in map(remove_dead_ends, regions)))


def get_region_min_instructions(region: list[str]):
    g = nx.grid_2d_graph(len(region), len(region[0]))
    robots_start = []
    shelters = []
    for y, row in enumerate(region):
        for x, tile in enumerate(row):
            if tile == '@':
                robots_start.append((y, x))
            elif tile == 'S':
                shelters.append((y, x))
            elif tile == '#':
                g.remove_node((y, x))
    shelters = [next(shelter for shelter in shelters if nx.has_path(g, robot, shelter))
                for i, robot in enumerate(robots_start)]

    @cache
    def distance_to_shelter(robot: tuple[int, int], i: int) -> int:
        # noinspection bad-return
        return nx.shortest_path_length(g, robot, shelters[i])

    visited = {}
    min_instructions = sys.maxsize

    # noinspection shadowing-names
    def walk(robots: tuple[int, ...], instructions: int = 0, prev_robots: tuple[int, ...] | None = None) -> None:
        nonlocal visited
        nonlocal min_instructions
        if instructions >= min_instructions or instructions >= visited.get(robots, sys.maxsize):
            return
        visited[robots] = instructions

        distances = [distance_to_shelter(robot, i) for i, robot in enumerate(robots)]
        if sum(distances) == 0:
            min_instructions = instructions
            visited = {robot: robot_ins for robot, robot_ins in visited.items()
                       if robot_ins < instructions}
            return

        next_pos = []

        for y_offset, x_offset in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
            robots_ = []
            max_distance_ = 0
            ok = 0
            ko = 0
            for i, (y, x) in enumerate(robots):
                if region[y + y_offset][x + x_offset] == '#':
                    robot_ = y, x
                    distance_ = distances[i]
                else:
                    robot_ = y + y_offset, x + x_offset
                    distance_ = distance_to_shelter(robot_, i)
                    if distance_ < distances[i]:
                        ok += 1
                    elif distance_ > distances[i]:
                        ko += 1
                robots_.append(robot_)
                max_distance_ = max(max_distance_, distance_)

            if instructions + max_distance_ >= min_instructions or (robots_ := tuple(robots_)) == prev_robots:
                continue

            if ok:
                if ko:
                    priority = 1, ko - ok, max_distance_
                    next_pos.append((priority, robots_))
                else:
                    priority = 0, ko - ok, max_distance_
                    next_pos.append((priority, robots_))
            elif ko:
                priority = 2, ko - ok, max_distance_
                next_pos.append((priority, robots_))

        next_pos.sort()
        for _, robots_ in next_pos:
            walk(robots_, instructions + 1, robots)

    walk(tuple(robots_start), 0)

    return min_instructions


def part_2(regions: list[list[str]]) -> int:
    return reduce(mul, map(get_region_min_instructions, regions))


if __name__ == '__main__':
    main()
