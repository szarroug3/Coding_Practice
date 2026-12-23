# !/bin/python3

from src.utils import read_input


def find_tree_indices(row):
    return [i for i, tree in enumerate(row) if tree == "#"]


def part_a(forest):
    count = 0
    for row_index, row in enumerate(forest[:-1]):
        trees = find_tree_indices(row)
        for curr_index, tree_a_index in enumerate(trees):
            for tree_b_index in trees[curr_index + 1 :]:
                distance = tree_b_index - tree_a_index
                matching_row = row_index + distance
                if (
                    matching_row < len(forest)
                    and forest[matching_row][tree_a_index] == "#"
                    and forest[matching_row][tree_b_index] == "#"
                ):
                    count += 1
    return count


def part_b(forest):
    # normal squares
    count = part_a(forest)

    # rotated squares
    width = len(forest[0])
    for row_a_index, row in enumerate(forest[:-1]):
        row_a_trees = find_tree_indices(row)
        for tree_a_index in row_a_trees:
            for row_b_index in range(row_a_index + 1, len(forest)):
                row_b_trees = find_tree_indices(forest[row_b_index][tree_a_index + 1 :])
                for tree_b_index in row_b_trees:
                    tree_b_index += tree_a_index + 1
                    horizontal_distance = tree_b_index - tree_a_index
                    vertical_distance = row_b_index - row_a_index
                    match_a = (
                        row_a_index + horizontal_distance,
                        tree_a_index - vertical_distance,
                    )
                    match_b = (
                        row_b_index + horizontal_distance,
                        tree_b_index - vertical_distance,
                    )
                    if (
                        match_a[0] < len(forest)
                        and match_b[0] < len(forest)
                        and match_a[1] >= 0
                        and match_b[1] >= 0
                        and match_a[1] < width
                        and match_b[1] < width
                        and forest[match_a[0]][match_a[1]] == "#"
                        and forest[match_b[0]][match_b[1]] == "#"
                    ):
                        count += 1
    return count


def main():
    forest = read_input()
    print("part a:", part_a(forest))
    print("part b:", part_b(forest))


main()
