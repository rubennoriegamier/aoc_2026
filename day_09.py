import fileinput
from collections import deque
from collections.abc import Iterable
from typing import Final

import networkx as nx

TRACE_MICROSECONDS: Final[dict[str, int]] = {'|': 2,
                                             '-': 3,
                                             'F': 5,
                                             '7': 7,
                                             'L': 11,
                                             'J': 13}


def main():
    board = list(map(str.rstrip, fileinput.input()))

    print(*part_1_and_2(board), sep='\n')


def pad_grid(grid: list[str]) -> list[str]:
    new_grid = ['#' * (len(grid[0]) + 2)]
    new_grid.extend(f'#{row}#' for row in grid)
    new_grid.append('#' * (len(grid[0]) + 2))

    return new_grid


def tile_is_valid(tile: str, top: str, bottom: str, left: str, right: str) -> bool:
    match tile:
        case '|':
            return (top in '.|F7*' and
                    bottom in '.|LJ*' and
                    left not in '-FL' and
                    right not in '-7J')
        case '-':
            return (top not in '|F7' and
                    bottom not in '|LJ' and
                    left in '.-FL*' and
                    right in '.-7J*')
        case 'F':
            return (top not in '|F7' and
                    bottom in '.|LJ*' and
                    left not in '-FL' and
                    right in '.-7J*')
        case '7':
            return (top not in '|F7' and
                    bottom in '.|LJ*' and
                    left in '.-FL*' and
                    right not in '-7J')
        case 'L':
            return (top in '.|F7*' and
                    bottom not in '|LJ' and
                    left not in '-FL' and
                    right in '.-7J*')
        case 'J':
            return (top in '.|F7*' and
                    bottom not in '|LJ' and
                    left in '.-FL*' and
                    right not in '-7J')

    return False


def board_microseconds(board: Iterable[Iterable[str]]) -> int:
    return sum(TRACE_MICROSECONDS.get(tile, 0) * (1 + y + x * 1000)
               for y, row in enumerate(board)
               for x, tile in enumerate(row))


def build_graph(board: list[list[str]]) -> nx.Graph:
    g = nx.Graph()

    for y, row in enumerate(board):
        for x, tile in enumerate(row):
            if tile not in '#.':
                g.add_node(node := (y, x))
                match tile:
                    case '|':
                        if board[y - 1][x] not in '#.':
                            g.add_edge(node, (y - 1, x))
                        if board[y + 1][x] not in '#.':
                            g.add_edge(node, (y + 1, x))
                    case '-':
                        if board[y][x - 1] not in '#.':
                            g.add_edge(node, (y, x - 1))
                        if board[y][x + 1] not in '#.':
                            g.add_edge(node, (y, x + 1))
                    case 'F':
                        if board[y + 1][x] not in '#.':
                            g.add_edge(node, (y + 1, x))
                        if board[y][x + 1] not in '#.':
                            g.add_edge(node, (y, x + 1))
                    case '7':
                        if board[y + 1][x] not in '#.':
                            g.add_edge(node, (y + 1, x))
                        if board[y][x - 1] not in '#.':
                            g.add_edge(node, (y, x - 1))
                    case 'L':
                        if board[y - 1][x] not in '#.':
                            g.add_edge(node, (y - 1, x))
                        if board[y][x + 1] not in '#.':
                            g.add_edge(node, (y, x + 1))
                    case 'J':
                        if board[y - 1][x] not in '#.':
                            g.add_edge(node, (y - 1, x))
                        if board[y][x - 1] not in '#.':
                            g.add_edge(node, (y, x - 1))

    return g


def part_1_and_2(board: list[str]) -> tuple[int, int]:
    board = list(map(list, pad_grid(board)))
    candidates = {(y, x): deque('|-F7LJ')
                  for y in range(len(board))
                  for x in range(len(board[0]))}

    # noinspection shadowing-names,unresolved-references
    def deduce_traces() -> bool:
        to_remove = []

        for yx, trace_candidates in candidates.items():
            y, x = yx
            tile = board[y][x]

            if tile == '#':
                to_remove.append(yx)
            elif tile == '.':
                for _ in range(len(trace_candidates)):
                    if tile_is_valid(candidate := trace_candidates.popleft(),
                                     board[y - 1][x], board[y + 1][x], board[y][x - 1],
                                     board[y][x + 1]):
                        trace_candidates.append(candidate)
                if len(trace_candidates) == 1:
                    board[y][x] = trace_candidates.pop()
                    to_remove.append(yx)
            else:
                to_remove.append(yx)

        for yx in to_remove:
            del candidates[yx]

        return bool(to_remove)

    def remove_candidates() -> bool:
        # noinspection bad-argument-type
        g = build_graph(board)
        result = False

        for (y, x), trace_candidates in candidates.items():
            for _ in range(len(trace_candidates)):
                changes = False
                match candidate := trace_candidates.popleft():
                    case '|':
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('|' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y + 2][x] != '.'
                                    and nx.has_path(g, (y - 1, x), (y + 2, x))):
                                del neighbor_candidates[neighbor_candidates.index('|')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('L' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y - 1, x), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('L')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('J' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y + 1][x - 1] != '.'
                                    and nx.has_path(g, (y - 1, x), (y + 1, x - 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                    case '-':
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('-' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y][x + 2] != '.'
                                    and nx.has_path(g, (y, x - 1), (y, x + 2))):
                                del neighbor_candidates[neighbor_candidates.index('-')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('7' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y, x - 1), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('7')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('J' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y - 1][x + 1] != '.'
                                    and nx.has_path(g, (y, x - 1), (y - 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                    case 'F':
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('L' in neighbor_candidates
                                    and board[y][x + 1] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y, x + 1), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('L')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('J' in neighbor_candidates
                                    and board[y][x + 1] != '.'
                                    and board[y + 1][x - 1] != '.'
                                    and nx.has_path(g, (y, x + 1), (y + 1, x - 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('|' in neighbor_candidates
                                    and board[y][x + 1] != '.'
                                    and board[y + 2][x] != '.'
                                    and nx.has_path(g, (y, x + 1), (y + 2, x))):
                                del neighbor_candidates[neighbor_candidates.index('|')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('7' in neighbor_candidates
                                    and board[y + 1][x] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y + 1, x), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('7')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('J' in neighbor_candidates
                                    and board[y + 1][x] != '.'
                                    and board[y - 1][x + 1] != '.'
                                    and nx.has_path(g, (y + 1, x), (y - 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('-' in neighbor_candidates
                                    and board[y + 1][x] != '.'
                                    and board[y][x + 2] != '.'
                                    and nx.has_path(g, (y + 1, x), (y, x + 2))):
                                del neighbor_candidates[neighbor_candidates.index('-')]
                                changes = True
                    case '7':
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('L' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y, x - 1), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('L')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('J' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y + 1][x - 1] != '.'
                                    and nx.has_path(g, (y, x - 1), (y + 1, x - 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                        if neighbor_candidates := candidates.get((y + 1, x)):
                            if ('|' in neighbor_candidates
                                    and board[y][x - 1] != '.'
                                    and board[y + 2][x] != '.'
                                    and nx.has_path(g, (y, x - 1), (y + 2, x))):
                                del neighbor_candidates[neighbor_candidates.index('|')]
                                changes = True
                    case 'L':
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('7' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y + 1][x + 1] != '.'
                                    and nx.has_path(g, (y - 1, x), (y + 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('7')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('J' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y - 1][x + 1] != '.'
                                    and nx.has_path(g, (y - 1, x), (y - 1, x + 1))):
                                del neighbor_candidates[neighbor_candidates.index('J')]
                                changes = True
                        if neighbor_candidates := candidates.get((y, x + 1)):
                            if ('-' in neighbor_candidates
                                    and board[y - 1][x] != '.'
                                    and board[y][x + 2] != '.'
                                    and nx.has_path(g, (y - 1, x), (y, x + 2))):
                                del neighbor_candidates[neighbor_candidates.index('-')]
                                changes = True
                if changes:
                    result = True
                else:
                    trace_candidates.append(candidate)

        return result

    while deduce_traces():
        pass

    part_1 = board_microseconds([row[1:-1] for row in board[1:-1]])

    while remove_candidates():
        while deduce_traces():
            pass

    part_2 = board_microseconds([row[1:-1] for row in board[1:-1]])

    return part_1, part_2


if __name__ == '__main__':
    main()
