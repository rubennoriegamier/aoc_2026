import fileinput
from collections import defaultdict
from collections.abc import Generator, Iterable
from itertools import combinations
from math import isqrt
from operator import itemgetter

type Lights = dict[int, set[int]]
type Grid = list[list[int]]


def main():
    lights: Lights = parse_lights(fileinput.input())
    grid: Grid = get_grid(lights)

    print(part_1(grid))
    print(*part_2(grid, References({1: (47, 30), 2: (29, 59), 3: (56, 35)}), 2026), sep=',')


def parse_lights(raw_lights: Iterable[str]) -> Lights:
    lights = defaultdict(set)

    for raw_light in raw_lights:
        from_, to = raw_light.split('-')
        from_ = int(from_)
        for to in map(int, to.split(',')):
            lights[from_].add(to)
            lights[to].add(from_)

    return lights


def get_grid(lights: Lights) -> Grid:
    size = isqrt(len(lights))
    grid = [[0 for _ in range(size)] for _ in range(size)]
    grid[0][0] = next(light for light, neighbors in lights.items() if len(neighbors) == 2)

    for x in range(1, size):
        candidates = lights[grid[0][x - 1]].copy()
        if x > 1:
            candidates.discard(grid[0][x - 2])
        grid[0][x] = min(candidates, key=lambda c: len(lights[c]))

    for y in range(1, size):
        candidates = lights[grid[y - 1][0]].copy()
        candidates.discard(grid[y - 1][1])
        if y > 1:
            candidates.discard(grid[y - 2][0])
        grid[y][0] = candidates.pop()

        for x in range(1, size):
            candidates = lights[grid[y][x - 1]] & lights[grid[y - 1][x]]
            candidates.discard(grid[y - 1][x - 1])
            grid[y][x] = candidates.pop()

    return grid


def draw_grid(grid: Grid) -> None:
    for y, row in enumerate(grid):
        for x, light in enumerate(row):
            print(f'{light: 5}', end='')
        print()


def part_1(grid: Grid) -> int:
    return grid[len(grid) // 2][len(grid) // 2]


class References:
    def __init__(self, refs: dict[int, tuple[int, int]]):
        self._refs = refs.copy()
        self._diffs = [(y_2 - y_1, x_2 - x_1)
                       for (y_1, x_1), (y_2, x_2) in
                       combinations(map(itemgetter(1), sorted(refs.items())), 2)]

    def __eq__(self, other: object, /) -> bool:
        if type(other) is type(self):
            return self._diffs == other._diffs
        else:
            return False

    def __getitem__(self, item: int) -> tuple[int, int]:
        return self._refs[item]

    def __iter__(self):
        return iter(self._refs)


def rot_90(grid: Grid) -> Grid:
    return [list(reversed(x)) for x in zip(*grid)]


def mirror(grid: Grid) -> Grid:
    return [x[::-1] for x in grid]


def all_grid_confs(grid: Grid) -> Generator[Grid]:
    yield grid
    for _ in range(3):
        grid = rot_90(grid)
        yield grid
    grid = mirror(grid)
    yield grid
    for _ in range(3):
        grid = rot_90(grid)
        yield grid


def get_index(grid: Grid, light: int) -> tuple[int, int]:
    return next((y, x)
                for y, row in enumerate(grid)
                for x, light_ in enumerate(row)
                if light_ == light)


def part_2(grid: Grid, refs: References, find: int) -> tuple[int, int]:
    for grid in all_grid_confs(grid):
        grid_refs = References({light: get_index(grid, light) for light in refs})
        if grid_refs == refs:
            light: int = next(iter(refs))
            find_y, find_x = get_index(grid, find)
            y = find_y - grid_refs[light][0] + refs[light][0]
            x = find_x - grid_refs[light][1] + refs[light][1]
            return y, x
    return -1, -1


if __name__ == '__main__':
    main()
