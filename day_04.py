import fileinput
from itertools import batched


def main():
    barcodes: list[str] = list(map(str.rstrip, fileinput.input()))

    print(part_1(barcodes))
    print(part_2(barcodes))


def part_1(barcodes: list[str]) -> int:
    total_size = 0

    for barcode in barcodes:
        for size in range(1, len(barcode) + 1):
            pattern = ['?' for _ in range(size)]
            for chunk in batched(barcode, size):
                for idx, ins in enumerate(chunk):
                    if ins != '?':
                        if pattern[idx] == '?':
                            pattern[idx] = ins
                        elif pattern[idx] != ins:
                            break
                else:
                    continue
                break
            else:
                total_size += size
                break

    return total_size


def part_2(barcodes: list[str]) -> int:
    return part_1([''.join(barcodes)])


if __name__ == '__main__':
    main()
