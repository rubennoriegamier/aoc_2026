WPS: str = 'roygbv'
IDXS: dict[str, int] = {wp: idx for idx, wp in enumerate(WPS)}


def main():
    wps = input().rstrip()

    print(part_1(wps))
    print(part_2(wps))


def part_1(wps: str) -> int:
    curr = 'r'
    dist = 0

    for wp in wps:
        dist += (IDXS[wp] - IDXS[curr]) % len(WPS) or len(WPS)
        curr = wp

    return dist


def part_2(wps: str) -> int:
    reorder = WPS[0] + WPS[-1:0:-1]

    return part_1(''.join(sorted(wps, key=lambda wp: reorder.index(wp))))


if __name__ == '__main__':
    main()
