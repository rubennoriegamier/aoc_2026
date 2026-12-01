import fileinput
from collections import Counter
from functools import reduce
from operator import itemgetter, mul


def main():
    ids = list(map(int, fileinput.input()))

    print(part_1(ids))
    print(part_2(ids))


def part_1(ids: list[int]) -> int:
    # noinspection bad-return
    return reduce(mul, map(itemgetter(0), Counter(ids).most_common(3)))


def part_2(ids: list[int]) -> int:
    # noinspection bad-return
    return reduce(mul, map(itemgetter(0), Counter(ids).most_common()[-3:]))


if __name__ == '__main__':
    main()
