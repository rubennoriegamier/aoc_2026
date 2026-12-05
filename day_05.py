from functools import partial


def main():
    buttons: list[Button] = list(map(Button, input().split()))

    print(part_1(buttons))
    print(part_2(buttons))


class Button:
    def __init__(self, raw_button: str):
        if len(raw_button) == 3:
            self._f = partial(self._append, int(raw_button[1:-1]))
        elif raw_button[1] == '*':
            self._f = partial(self._mul, int(raw_button[2]))
        elif raw_button[1] == '/':
            self._f = partial(self._div, int(raw_button[2]))
        elif raw_button[2] == '-':
            self._f = partial(self._replace, raw_button[1], raw_button[4])
        elif raw_button[1] == 'o':
            self._f = self._octal
        elif raw_button[1] == 'b':
            self._f = self._remove
        else:
            raise ValueError('Invalid button')

    def __call__(self, n: int) -> int:
        return n_ if (n_ := self._f(n)) <= 9999 else n

    @staticmethod
    def _append(a: int, n: int) -> int:
        return n * 10 + a

    @staticmethod
    def _mul(a: int, n: int) -> int:
        return a * n

    @staticmethod
    def _div(a: int, n: int) -> int:
        return n // a

    @staticmethod
    def _replace(a: str, b: str, n: int) -> int:
        return int(str(n).replace(a, b))

    @staticmethod
    def _octal(n: int) -> int:
        return int(f'{n:o}')

    @staticmethod
    def _remove(n: int) -> int:
        return n // 10


def part_1(buttons: list[Button]) -> int:
    numbers = {0}
    all_numbers = set()

    for _ in range(3):
        numbers = {button(number)
                   for number in numbers
                   for button in buttons}
        all_numbers.update(numbers)

    return sum(all_numbers)


def part_2(buttons: list[Button]) -> int:
    numbers = {0}
    all_numbers = set()

    while True:
        numbers = {button(number)
                   for number in numbers
                   for button in buttons}
        numbers.difference_update(all_numbers)
        if not numbers:
            return sum(all_numbers)
        all_numbers.update(numbers)


if __name__ == '__main__':
    main()
