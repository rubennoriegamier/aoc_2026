def main():
    seed = input().split()[1]
    pass_start = int(input().split()[-1])
    pass_len = int(input().split()[-1])

    print(part_1(seed, pass_start, pass_len))
    print(part_2(seed, pass_start, pass_len))


class PassGen:
    def __init__(self, seed: str):
        self._seed = seed
        self._cache = {}

    def __getitem__(self, idx: int) -> str:
        if idx <= len(self._seed):
            return self._seed[idx - 1]

        cache = next(((hem, hem_start, hem_stop)
                      for (hem_start, hem_stop), hem in self._cache.items()
                      if hem_start <= idx <= hem_stop), None)

        if cache:
            hem, hem_start, hem_stop = cache
        else:
            hem = 0
            hem_stop = len(self._seed)
            while hem_stop < idx:
                hem += 1
                hem_stop += hem
            hem_start = hem_stop - hem + 1
            self._cache[hem_start, hem_stop] = hem

        rev_idx = hem_start + (hem_stop - idx)
        prev_hem_idx = hem + (rev_idx - hem_start)

        return self[prev_hem_idx]


def part_1(seed: str, pass_start: int, pass_len: int) -> str:
    pass_gen = PassGen(seed)

    return ''.join(pass_gen[idx] for idx in range(pass_start, pass_start + pass_len))


def part_2(seed: str, pass_start: int, pass_len: int) -> str:
    return part_1(seed, pass_start + 100000000000000, pass_len)


if __name__ == '__main__':
    main()
