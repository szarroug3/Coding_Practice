# !/bin/python3

from src.utils import read_input

order = ["r", "o", "y", "g", "b", "v"]


def part_a(instructions):
    curr_index = 0
    moves = 0
    for instruction in instructions:
        dest_index = order.index(instruction)
        if curr_index == dest_index:
            moves += len(order)
        elif curr_index < dest_index:
            moves += dest_index - curr_index
        else:
            moves += dest_index - curr_index + len(order)
        curr_index = dest_index
    return moves


def part_b(instructions):
    modified_order = ["r"] + order[-1:0:-1]
    moves = 0
    dist = len(order)
    total_count = len(order)
    for waypoint in modified_order:
        if waypoint in instructions:
            moves += dist + (instructions.count(waypoint) - 1) * total_count
            dist = total_count - 1
        else:
            dist -= 1
    return moves


def main():
    instructions = read_input(line_delimiter="")
    print("part a:", part_a(instructions))
    print("part b:", part_b(instructions))


main()
