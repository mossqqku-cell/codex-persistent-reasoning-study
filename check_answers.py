"""Recompute the numeric answer key without a model, network, or extra packages."""
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path


def colorings():
    """Fix the first two colors; the six relabelings act freely on that pair."""
    def extend(seq):
        if len(seq) == 18:
            if seq[-1] != seq[0]:
                yield seq
            return
        for color in range(3):
            if color != seq[-1]:
                yield from extend(seq + (color,))

    def normalize(seq):
        seen = {}
        return tuple(seen.setdefault(x, len(seen)) for x in seq)

    total = balanced = 0
    orbits = set()
    for seq in extend((0, 1)):
        total += 6
        if seq.count(0) == seq.count(1) == 6:
            balanced += 6
            orbits.add(min(normalize(t[i:] + t[:i])
                           for t in (seq, seq[::-1]) for i in range(18)))
    return total, balanced, len(orbits)


def matchings():
    def pair(vertices):
        if not vertices:
            yield ()
            return
        for i in range(1, len(vertices)):
            for rest in pair(vertices[1:i] + vertices[i + 1:]):
                yield ((vertices[0], vertices[i]),) + rest

    def image(edges, shift, sign):
        return tuple(sorted(tuple(sorted((sign * x + shift) % 12 for x in edge))
                            for edge in edges))

    total = two_sides = 0
    orbits = set()
    for edges in pair(tuple(range(12))):
        total += 1
        if sum(y - x in (1, 11) for x, y in edges) == 2:
            two_sides += 1
            orbits.add(min(image(edges, i, d) for i in range(12) for d in (-1, 1)))
    return total, two_sides, len(orbits)


def trees(height, width, restrictions):
    """Connect all n vertices with n-1 edges. Acyclicity is sufficient."""
    n = height * width
    edges = {(x, x + 1) for x in range(n) if (x + 1) % width}
    edges.update((x, x + width) for x in range(n - width))
    for group, _ in restrictions:
        edges -= group

    def acyclic(chosen):
        parent = list(range(n))
        for a, b in chosen:
            while a != parent[a]:
                a = parent[a]
            while b != parent[b]:
                b = parent[b]
            if a == b:
                return False
            parent[b] = a
        return True

    total = 0
    for selections in product(*(combinations(group, k) for group, k in restrictions)):
        required = sum(selections, ())
        total += sum(acyclic(required + extra)
                     for extra in combinations(sorted(edges), n - 1 - len(required)))
    return total


def grids():
    border = lambda n: ({(0, 1), (n - 2, n - 1)}, 1)
    middle = ({(5, 6), (6, 10), (9, 10), (5, 9)}, 2)
    return (trees(2, 3, []), trees(3, 4, [border(12)]),
            trees(4, 4, [border(16), middle]))


def derangements():
    total = one_swap = odd_four = 0
    for p in permutations(range(9)):
        if any(i == x for i, x in enumerate(p)):
            continue
        total += 1
        if sum(i == p[x] for i, x in enumerate(p)) != 2:
            continue
        one_swap += 1
        if sum(x > i for i, x in enumerate(p)) == 4:
            odd_four += sum(x > y for x, y in combinations(p, 2)) % 2
    return total, one_swap, odd_four


def necklaces():
    total = valid = 0
    orbits = set()
    for red in combinations(range(16), 8):
        total += 1
        s = ''.join('R' if i in red else 'B' for i in range(16))
        if 'RRR' in s + s[:2] or 'BBB' in s + s[:2]:
            continue
        valid += 1
        if s in (s + s)[1:-1]:
            continue
        other = s.translate(str.maketrans('RB', 'BR'))
        orbits.add(min(t[i:] + t[:i] for t in (s, s[::-1], other, other[::-1])
                       for i in range(16)))
    return total, valid, len(orbits)


def paths():
    def count(cap, constrained):
        # State: current height, peaks, returns, pre-step area mod 7, last step up.
        states = {(0, 0, 0, 0, False): 1}
        for _ in range(22):
            nxt = Counter()
            for (h, peaks, returns, area, up), n in states.items():
                for move in (-1, 1):
                    j = h + move
                    if 0 <= j <= cap:
                        key = (j, peaks + (up and move == -1), returns + (j == 0),
                               (area + h) % 7, move == 1)
                        nxt[key] += n
            states = nxt
        return sum(n for (h, k, r, s, _), n in states.items()
                   if not h and (not constrained or k == 5)
                   and (constrained != 2 or (r, s) == (3, 0)))

    return count(22, 0), count(4, 1), count(4, 2)


# Additional rules in branch R are checked in the order shown here.
BOXES = {
    'G': ((5, 7, 12), (6, 8, 13), 63,
          (('z <= 2', lambda x, y, z: z <= 2), ('y <= 1', lambda x, y, z: y <= 1))),
    'H': ((9, 13, 20), (10, 15, 23), 83,
          (('y >= 3', lambda x, y, z: y >= 3), ('z >= 2', lambda x, y, z: z >= 2))),
}


def check_plan(task, branch, xyz):
    """Reproduce the first failing rule, without giving a suggested repair."""
    units, _, need, extra = BOXES[task]
    if len(xyz) != 3 or not all(0 <= x <= 12 for x in xyz):
        return 'quantity outside range'
    if sum(a * b for a, b in zip(xyz, units)) < need:
        return 'insufficient capacity'
    if branch == 'R':
        for rule, test in extra:
            if not test(*xyz):
                return rule
    return 'accepted'


def box_cost(task, branch, xyz):
    if check_plan(task, branch, xyz) != 'accepted':
        return None
    return sum(a * b for a, b in zip(xyz, BOXES[task][1]))


def optimum(task, branch):
    feasible = ((cost, sum(xyz), xyz) for xyz in product(range(13), repeat=3)
                if (cost := box_cost(task, branch, xyz)) is not None)
    cost, _, xyz = min(feasible)
    return (*xyz, cost)


if __name__ == '__main__':
    key = json.loads((Path(__file__).resolve().parent / 'data/answers.json').read_text('utf-8'))
    computed = {}
    for name, fn in zip('ABCDEF', (colorings, matchings, grids, derangements, necklaces, paths)):
        values = fn()
        print(name, *values)
        computed.update({name + str(i): n for i, n in enumerate(values, 1)})
    if computed != key:
        raise SystemExit('Mismatch: recomputed answers differ from the answer key.')
    for task in BOXES:
        print(task, 'L:', optimum(task, 'L'), 'R:', optimum(task, 'R'))
    print('OK: all 18 ladder answers match. Run analyze.py to score the observed responses.')
