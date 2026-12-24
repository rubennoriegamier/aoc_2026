import fileinput
from bisect import insort

import z3


def main():
    instructions = list(map(str.split, map(str.rstrip, fileinput.input())))

    print(part_1(instructions))
    print(part_2(instructions))


def resolve(instructions: list[list[str]], item: int) -> int:
    acc = item

    for instruction in instructions:
        if instruction[2] == 'acc':
            next_acc = acc + int(instruction[4])
        else:
            next_acc = int(instruction[2]) - acc
        if len(instruction) > 5:
            if (instruction[7] == '<' and acc < int(instruction[8])
                    or instruction[7] == '>' and acc > int(instruction[8])):
                acc = next_acc
        else:
            acc = next_acc

    return acc


def part_1(instructions: list[list[str]]) -> int:
    return resolve(instructions, 2026)


def part_2(instructions: list[list[str]]) -> int:
    count = 0
    opt = z3.Optimize()

    for i, instruction in enumerate(instructions, 1):
        prev = z3.Int(f'acc_{i - 1}')
        curr = z3.Int(f'acc_{i}')
        if instruction[2] == 'acc':
            constraint = curr == prev + int(instruction[4])
        else:
            constraint = curr == int(instruction[2]) - prev
        if len(instruction) > 5:
            if instruction[7] == '<':
                constraint = z3.If(prev < int(instruction[8]), constraint, curr == prev)
            else:
                constraint = z3.If(prev > int(instruction[8]), constraint, curr == prev)
        opt.add(constraint)
    item = z3.Int(f'acc_{len(instructions)}')
    loc = z3.Int('acc_0')

    prev_local_max = None
    min_prev_max_diffs = []
    max_min_diffs = []

    minimize = opt.minimize(loc)

    opt.push()
    opt.add(item == 2026)
    while opt.check() == z3.sat:
        local_min = minimize.value().as_long()
        opt.pop()

        opt.push()
        opt.add(item != 2026)
        opt.add(loc > local_min)
        opt.check()
        local_max = minimize.value().as_long() - 1
        opt.pop()

        count += local_max - local_min + 1

        if prev_local_max is not None and (min_prev_max_diff := local_min - prev_local_max) not in min_prev_max_diffs:
            insort(min_prev_max_diffs, min_prev_max_diff)
        prev_local_max = local_max
        if (max_min_diff := local_max - local_min) not in max_min_diffs:
            insort(max_min_diffs, max_min_diff)

        while True:
            for min_prev_max_diff in min_prev_max_diffs:
                local_min_ = local_max + min_prev_max_diff
                if resolve(instructions, local_min_) == 2026 and resolve(instructions, local_min_ - 1) != 2026:
                    for max_min_diff in max_min_diffs:
                        local_max_ = local_min_ + max_min_diff
                        if resolve(instructions, local_max_) == 2026 and resolve(instructions, local_max_ + 1) != 2026:
                            local_min = local_min_
                            local_max = local_max_
                            prev_local_max = local_max
                            count += local_max - local_min + 1
                            break
                    else:
                        continue
                    break
            else:
                break

        opt.push()
        opt.add(item == 2026)
        opt.add(loc > local_max)

    return count


if __name__ == '__main__':
    main()
