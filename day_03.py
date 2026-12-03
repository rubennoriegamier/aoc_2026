import fileinput


def main():
    forest: list[str] = list(map(str.rstrip, fileinput.input()))

    print(part_1(forest))
    print(part_2(forest))


def part_1(forest: list[str]) -> int:
    return sum(forest[y + offset][x] == '#' and forest[y][x + offset] == '#' and forest[y + offset][x + offset] == '#'
               for y in range(len(forest) - 1)
               for x in range(len(forest[0]) - 1)
               if forest[y][x] == '#'
               for offset in range(1, min(len(forest) - y, len(forest[0]) - x)))


def part_2(forest: list[str]) -> int:
    total = set()

    for y_1 in range(len(forest) - 1):
        for x_1 in range(len(forest[0]) - 1):
            if forest[y_1][x_1] == '#':
                for y_2 in range(y_1, len(forest)):
                    y_diff = y_2 - y_1
                    for x_2 in range(x_1, len(forest[0])):
                        if forest[y_2][x_2] == '#' and (x_1 != x_2 or y_1 != y_2):
                            x_diff = x_2 - x_1

                            y_3 = y_1 - x_diff
                            x_3 = x_1 + y_diff
                            y_4 = y_2 - x_diff
                            x_4 = x_2 + y_diff

                            if (0 <= y_3 < len(forest)
                                    and 0 <= x_3 < len(forest[0])
                                    and forest[y_3][x_3] == '#'
                                    and 0 <= y_4 < len(forest)
                                    and 0 <= x_4 < len(forest[0])
                                    and forest[y_4][x_4] == '#'):
                                total.add(tuple(sorted([(y_1, x_1), (y_2, x_2), (y_3, x_3), (y_4, x_4)])))

    return len(total)


if __name__ == '__main__':
    main()
