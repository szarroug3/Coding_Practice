# !/bin/python3

import math
from collections import defaultdict

from src.utils import read_input

colors = ["r", "o", "y", "g", "b", "v"]


class PatternDetectionException(Exception):
    pass


def repeat(current, barcode):
    total = math.ceil(len(barcode) / len(current))
    repeated = current * total
    return repeated[: len(barcode)]


def check(current, barcode):
    for curr, color in zip(current, barcode):
        if curr != "?" and color != "?" and color != curr:
            return False
    return True


def add_node(unvisited, current, barcode):
    next_value = barcode[len(current)]
    if not next_value:
        return unvisited

    if next_value in colors:
        unvisited.append(current + next_value)
    else:
        for color in colors:
            unvisited.append(current + color)
    sorted(unvisited, key=lambda x: len(x))
    return unvisited


def find_next_index(barcode, temp):
    starting_index = len(temp)
    next_question_index = barcode.find("?", starting_index)
    next_color_index = barcode.find(temp[0], starting_index)
    if next_question_index == -1 and next_color_index == -1:
        return -1
    if next_question_index == -1:
        return next_color_index
    if next_color_index == -1:
        return next_question_index
    return min(next_question_index, next_color_index)


def check_if_possible(current, barcode):
    temp = current
    while len(temp) < len(barcode):
        next_index = find_next_index(barcode, temp)
        if next_index == -1:
            break
        if len(temp) == next_index:
            temp += "?"
        else:
            temp = temp.ljust(next_index, "?")
        repeated = repeat(temp, barcode)
        if check(repeated, barcode):
            return True
    return False


def djikstra(unvisited, barcode):
    while len(unvisited) > 0:
        node = unvisited.pop(0)
        repeated = repeat(node, barcode)
        if check(repeated, barcode):
            return len(node)
        if not check_if_possible(node, barcode):
            continue

        unvisited = add_node(unvisited, node, barcode)
    return len(barcode)


def part_a(barcodes):
    total = 0
    for barcode in barcodes:
        unvisited = add_node([], "", barcode)
        total += djikstra(unvisited, barcode)
    return total


def get_sections(barcode):
    sections = []
    starting_index = 0
    while starting_index < len(barcode):
        if barcode[starting_index] == "?":
            starting_index += 1
            continue

        next_question_index = barcode.find("?", starting_index)
        if next_question_index == -1:
            sections.append((barcode[starting_index:], (starting_index, len(barcode))))
            break

        sections.append(
            (
                barcode[starting_index:next_question_index],
                (starting_index, next_question_index),
            )
        )
        starting_index = next_question_index + 1
    return sections


def get_distances_for_section(barcode, colors, start, distances, possible_distances):
    for distance in possible_distances[:]:
        if distance < len(colors):
            possible_distances.remove(distance)
            continue

        extra = distance - len(colors)
        offset = start % (len(colors) + extra)
        piece = ("?" * offset) + colors + ("?" * (extra - offset))
        repeated = repeat(piece, barcode)
        if check(repeated, barcode):
            distances[distance].append(repeated)
        else:
            possible_distances.remove(distance)
    return distances, possible_distances


def find_shortest(section_count, distances):
    curr = ""
    for _, pieces in distances:
        if len(pieces) != section_count:
            continue

        matches = True
        for i in range(len(pieces[0])):
            values = sorted({piece[i] for piece in pieces})
            if (len(values) == 1) or ("?" in values and len(values) == 2):
                curr += values[-1]
            else:
                matches = False
                break
        if matches:
            return curr


def find_shortest_from_complete(complete):
    for i in range(1, len(complete)):
        section = complete[:i]
        repeated = repeat(section, complete)
        if check(repeated, complete):
            return i


def part_b(barcodes):
    barcode = "".join(barcodes)
    sections = sorted(get_sections(barcode), key=lambda x: len(x[0]), reverse=True)
    distances = defaultdict(list)
    possible_distances = [i for i in range(len(barcode))]

    for section, (start, end) in sections:
        distances, possible_distances = get_distances_for_section(
            barcode, section, start, distances, possible_distances
        )

    ordered_distances = sorted(distances.items(), key=lambda x: x[0])
    complete = find_shortest(len(sections), ordered_distances) or barcode

    return find_shortest_from_complete(complete)


def main():
    barcodes = read_input()
    print("part a:", part_a(barcodes))
    print("part b:", part_b(barcodes))


main()
