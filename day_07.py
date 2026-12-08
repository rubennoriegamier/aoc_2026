import fileinput
from collections import defaultdict

import z3

type Instructions = list[tuple[str, ...]]


def main():
    inss: list[str] = list(map(str.rstrip, fileinput.input()))
    inss: Instructions = list(map(tuple, map(str.split, inss)))

    print(*search(inss, 'SHOVEL'), sep=',')
    print(*search(inss, 'X'), sep=',')


def remove_unused(inss: Instructions, base: str) -> Instructions:
    label_to_inss = defaultdict(set)

    for ins in inss:
        if ins[2] == 'at':
            label = ins[0]
            label_to_inss[label].add(ins)
        elif ins[2] == 'between':
            for idx in [0, 3, 5]:
                label = ins[idx]
                label_to_inss[label].add(ins)
        elif ins[3] == 'from':
            for idx in [0, 4]:
                label = ins[idx]
                label_to_inss[label].add(ins)

    while True:
        to_remove = set()
        for label, label_inss in label_to_inss.items():
            if any(ins[2] == 'at' for ins in label_inss):
                label_to_inss[label] = {next(ins for ins in label_inss if ins[2] == 'at')}
            elif label != base and len(label_inss) == 1:
                to_remove.add(label)
                ins = label_inss.pop()
                if ins[2] == 'between':
                    label_to_inss[ins[0]].discard(ins)
                    label_to_inss[ins[3]].discard(ins)
                    label_to_inss[ins[5]].discard(ins)
                elif ins[3] == 'from':
                    label_to_inss[ins[0]].discard(ins)
                    label_to_inss[ins[4]].discard(ins)
        if to_remove:
            for label in to_remove:
                del label_to_inss[label]
            continue
        break

    seen = {base}
    new_inss = set()

    # noinspection shadowing-names
    def walk(ins_: tuple[str, ...]):
        new_inss.add(ins_)

        if ins_[2] == 'at':
            seen.add(ins_[0])
        elif ins_[2] == 'between':
            for idx in [0, 3, 5]:
                if ins_[idx] not in seen:
                    seen.add(ins_[idx])
                    for ins__ in label_to_inss[ins_[idx]]:
                        walk(ins__)
        elif ins_[3] == 'from':
            for idx in [0, 4]:
                if ins_[idx] not in seen:
                    seen.add(ins_[idx])
                    for ins__ in label_to_inss[ins_[idx]]:
                        walk(ins__)

    walk(label_to_inss[base].pop())

    return list(new_inss)


def search(inss: Instructions, item: str) -> tuple[int, int]:
    inss = remove_unused(inss, item)
    solver = z3.Solver()

    for ins in inss:
        if ins[2] == 'at':
            a_label = ins[0]
            y, x = map(int, ins[3].split(','))
            a_y, a_x = z3.Ints(f'{a_label}_y {a_label}_x')

            solver.add(a_y == y, a_x == x)
        elif ins[2] == 'between':
            a_label = ins[3]
            b_label = ins[0]
            c_label = ins[5]
            a_y, a_x = z3.Ints(f'{a_label}_y {a_label}_x')
            b_y, b_x = z3.Ints(f'{b_label}_y {b_label}_x')
            c_y, c_x = z3.Ints(f'{c_label}_y {c_label}_x')

            solver.add(b_y - a_y == c_y - b_y)
            solver.add(b_x - a_x == c_x - b_x)
        elif ins[3] == 'from':
            a_label = ins[4]
            b_label = ins[0]
            offset_y, offset_x = map(int, ins[2].split(','))
            a_y, a_x = z3.Ints(f'{a_label}_y {a_label}_x')
            b_y, b_x = z3.Ints(f'{b_label}_y {b_label}_x')

            solver.add(a_y + offset_y == b_y)
            solver.add(a_x + offset_x == b_x)

    if solver.check() == z3.sat:
        model = solver.model()
        return model[z3.Int(f'{item}_y')], model[z3.Int(f'{item}_x')]

    return -1, -1


if __name__ == '__main__':
    main()
