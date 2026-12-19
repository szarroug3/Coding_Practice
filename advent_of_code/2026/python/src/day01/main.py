# !/bin/python3

from src.utils import read_input


def part_a(ids):
    uniques = set(ids)
    counts = [(val, ids.count(val)) for val in uniques]
    sorted_counts = sorted(counts, key=lambda x: x[1], reverse=True)
    return sorted_counts[0][0] * sorted_counts[1][0] * sorted_counts[2][0]


def part_b(ids):
    uniques = set(ids)
    counts = [(val, ids.count(val)) for val in uniques]
    sorted_counts = sorted(counts, key=lambda x: x[1], reverse=True)
    return sorted_counts[-1][0] * sorted_counts[-2][0] * sorted_counts[-3][0]


def main():
    instructions = read_input(val_type=int)
    print("part a:", part_a(instructions))
    print("part b:", part_b(instructions))


main()
