# !/bin/python3

from copy import copy
from z3 import Bool
from z3 import Int
from z3 import Optimize
from src.utils import read_input


import os

os.remove('out.txt')
show = True
f = open('out.txt', 'a')


def process_input(data):
    manual = []

    for line in data:
        config_end_index = line.index(']')
        goal = list(line[1:config_end_index])

        joltage_start_index = line.index('{')
        joltage_end_index = line.index('}')
        joltages = [int(val) for val in line[joltage_start_index +
                                             1:joltage_end_index].split(',')]

        buttons_start_index = config_end_index + 2
        buttons_end_index = joltage_start_index - 2
        buttons_config = line[buttons_start_index +
                              1:buttons_end_index].split(') (')
        buttons = []
        for button_config in buttons_config:
            buttons.append([int(val) for val in button_config.split(',')])

        manual.append({
            'goal': goal,
            'joltages': joltages,
            'buttons': buttons
        })
    return manual


def get_minimum_presses_for_lights(buttons, goal, get_all_possibilities=False):
    min_presses = None
    result = [] if get_all_possibilities else None
    # opposite = ['.' if val == '#' else '#' for val in goal]
    options = [goal]
    if '.' not in goal:
        options.append(['#'] * len(goal))
    if '#' not in goal:
        options.append(['.'] * len(goal))

    # it only makes sense to push each button
    # a maximum of one time. use binary
    # to get all possible configs
    all_lights_on = int('1'*len(buttons), 2)
    for i in range(1, all_lights_on + 1):
        binary = bin(i)[2:].rjust(len(buttons), '0')

        # if the number of 1s in this config
        # is more than the current min, don't
        # bother trying it
        press_count = binary.count('1')
        if not get_all_possibilities and min_presses and press_count >= min_presses:
            continue

        lights = ['.'] * len(goal)
        buttons_to_press = [bool(int(val)) for val in binary]
        for i, press in enumerate(buttons_to_press):
            if not press:
                continue

            for light in buttons[i]:
                lights[light] = '.' if lights[light] == '#' else '#'

        if show:
            f.write(f'buttons {binary} lights {lights} options {options}')
            f.write('\n')
        if lights in options:
            min_presses = press_count
            if get_all_possibilities:
                result.append(binary)
            else:
                result = binary
    return result, min_presses


def part_a(manual):
    total = 0
    for config in manual:
        buttons = config['buttons']
        goal = config['goal']
        _, min_presses = get_minimum_presses_for_lights(buttons, goal)
        total += min_presses
    return total


def part_a_z3(manual):
    total = 0
    for config in manual:
        opt = Optimize()

        lights = []
        light_buttons = {}
        for i, goal in enumerate(config['goal']):
            light = Bool(f'light_{i}')
            lights.append(light)
            light_buttons[i] = []
            opt.add(light == (goal == '#'))

        buttons = []
        for i, button in enumerate(config['buttons']):
            button = Int(f'button_{i}')
            buttons.append(button)
            opt.add(button >= 0)

        for i, button in enumerate(config['buttons']):
            for light in button:
                if light not in light_buttons:
                    light_buttons[light] = []
                light_buttons[light].append(buttons[i])

        for i, goal in enumerate(config['goal']):
            opt.add((sum(light_buttons[i]) % 2 == 1) == (goal == '#'))

        opt.minimize(sum(buttons))

        if opt.check():
            model = opt.model()
            sum_expr = sum(model[button] for button in buttons)
            total += model.evaluate(sum_expr).as_long()
    return total


def get_parity(remaining):
    basic = ['.' if val % 2 == 0 else '#' for val in remaining]
    offset = 1
    if len(set(remaining)) == 1 and '#' not in basic:
        offset *= 2
        return basic, offset

    while '#' not in basic:
        offset *= 2
        remaining = [val / 2 for val in remaining]
        basic = ['.' if val % 2 == 0 else '#' for val in remaining]
    return basic, offset


def get_allowed_buttons(remaining, buttons):
    allowed_counters = []
    for i, left in enumerate(remaining):
        if left >= 1:
            allowed_counters.append(i)

    allowed_buttons = []
    for button in buttons:
        acceptable = True
        for counter in button:
            if counter not in allowed_counters:
                acceptable = False
                break
        if acceptable:
            allowed_buttons.append(button)

    return allowed_buttons


def try_possibility(remaining, possibility, buttons, offset, visited):
    offset = get_adjusted_offset(remaining, possibility, buttons, offset)
    if show:
        f.write(f'adjusted offset {offset}')
        f.write(f'\n')
    distance = possibility.count('1') * offset
    for i, press in enumerate(possibility):
        if press == '0':
            continue

        stringified = ','.join(str(val) for val in buttons[i])
        if stringified not in visited:
            visited[stringified] = 0
        visited[stringified] += offset
        for button in buttons[i]:
            if remaining[button] < offset:
                return False, None, None, visited, offset
            remaining[button] -= offset
    return True, remaining, distance, visited, offset


def get_adjusted_offset(remaining, possibility, buttons, offset):
    if len(set(remaining)) != 1:
        return offset

    counts = {}
    max_presses = 0
    for i, press in enumerate(possibility):
        if press == '0':
            continue

        for button in buttons[i]:
            if button not in counts:
                counts[button] = 0
            counts[button] += 1

            if counts[button] > max_presses:
                max_presses = counts[button]

    # print(remaining, max_presses)
    return remaining[0] // max_presses


def get_presses(remaining, buttons, goals, original_buttons, distance=0, parities={}, possibilities_cache={}, visited={}, path=[], offsets=[]):
    if show:
        f.write('-'*10)
        f.write('\n')
        f.write(f'{path} {offsets} {remaining}')
        f.write('\n')
    stringified_remaining = ','.join([str(left) for left in remaining])

    values = set(remaining)
    if len(values) == 1 and 0 in values:
        return True, remaining, distance, parities, visited

    if stringified_remaining not in parities:
        basic, offset = get_parity(remaining)
        parities[stringified_remaining] = (basic, offset)
    basic, offset = parities[stringified_remaining]

    allowed_buttons = get_allowed_buttons(remaining, buttons)
    if not allowed_buttons:
        return False, None, None, parities, visited

    stringified_buttons_and_basic = f'{allowed_buttons};{basic}'
    if stringified_buttons_and_basic not in possibilities_cache:
        possibilities, _ = get_minimum_presses_for_lights(
            allowed_buttons, basic, get_all_possibilities=True)
        possibilities_cache[stringified_buttons_and_basic] = possibilities
    possibilities = possibilities_cache[stringified_buttons_and_basic]

    if show:
        f.write(f'{possibilities} {allowed_buttons}')
        f.write('\n')
    counts = []
    for possibility in sorted(possibilities, key=lambda p: p.count('1'), reverse=True):
        possible, left, presses, curr_visited, curr_offset = try_possibility(
            copy(remaining), possibility, allowed_buttons, offset, copy(visited))
        # print(possibility, possible)
        if not possible:
            continue

        acceptable, modified_remaining, modified_count, parities, curr_visited = get_presses(
            left, allowed_buttons, goals, original_buttons, distance + presses,
            parities, possibilities_cache, curr_visited, path + [possibility], offsets+[curr_offset])

        if acceptable:
            counts.append(
                [modified_count, modified_remaining, curr_visited])

    if counts:
        distance, remaining, visited = sorted(
            counts, key=lambda c: c[0])[0]
        return True, remaining, distance, parities, visited

    return False, None, None, parities, visited


def part_b(manual, results):
    total = 0
    parities = {}
    # mismatch 71 / 178 73 75
    # mismatch 120 / 178 45 46
    # mismatch 134 / 178 48 52
    # mismatch 166 / 178 44 45
    # mismatch = []
    # mismatch = [120, 134, 166]
    # no answer 47 / 178
    # no answer 128 / 178
    # no answer 131 / 178
    # no answer 145 / 178
    # no answer 148 / 178
    # no_answer = []
    # no_answer = [47, 128, 131, 145, 148]
    indices = [120]
    for i, config in enumerate(manual):
        if i not in indices:
            continue
        if show:
            f.write('-'*10)
            f.write('\n')
            f.write(f'{i}/{len(manual)}')
            f.write('\n')
        print('-'*10)
        print(i, '/', len(manual))
        if show:
            f.write(f'buttons: {config['buttons']}')
            f.write('\n')
            f.write(f'goals: {config['joltages']}')
            f.write('\n')
        goals = config['joltages']
        buttons = config['buttons']
        good, _, count, parities, _ = get_presses(
            goals, buttons, goals, copy(buttons), parities=parities)
        if not good or not count:
            print('no answer', i, '/', len(manual), results[i])
        elif results[i] != count:
            print('mismatch', i, '/', len(manual), results[i], count)
        else:
            total += count
        # print(i, count)
    return total


def part_b_z3(manual):
    total = 0
    results = []
    mismatch = [120, 134, 166]
    no_answer = [47, 128, 131, 145, 148]
    for index, config in enumerate(manual):
        opt = Optimize()

        counters = []
        counter_buttons = {}
        for i, goal in enumerate(config['joltages']):
            counter = Int(f'counter_{i}')
            counters.append(counter)
            counter_buttons[i] = []
            opt.add(counter == goal)

        buttons = []
        for i, button in enumerate(config['buttons']):
            button = Int(f'button_{i}')
            buttons.append(button)
            opt.add(button >= 0)

        for i, button in enumerate(config['buttons']):
            for counter in button:
                if counter not in counter_buttons:
                    counter_buttons[counter] = []
                counter_buttons[counter].append(buttons[i])

        for i, goal in enumerate(config['joltages']):
            opt.add(sum(counter_buttons[i]) == goal)

        opt.minimize(sum(buttons))

        if opt.check():
            model = opt.model()
            sum_expr = sum([model[button] for button in buttons])
            # if index in mismatch or index in no_answer:
            #     print('-'*10)
            #     print(index)
            #     print(model)
            count = model.evaluate(sum_expr).as_long()
            total += count
            # print(index, count)
            results.append(count)
    return total, results


def main():
    manual = process_input(read_input())
    results = part_b_z3(manual)[1]
    # print('part a (z3):', part_a_z3(manual))
    # print('part b (z3):', part_b_z3(manual)[0])
    # print('part a:', part_a(manual))
    print('part b:', part_b(manual, results))


main()
