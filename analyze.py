"""Offline analysis of this fixed study. Default: compare to the tracked outputs."""
import argparse
from collections import Counter
import csv
from io import StringIO
from itertools import permutations, product
import json
from math import comb, prod
from pathlib import Path
from statistics import mean

from check_answers import box_cost, optimum
from chart import draw

ROOT = Path(__file__).resolve().parent
ARMS = 'MCP'
FAMILIES = 'ABCDEF'
LEVELS = '123'
HINTS = ('A2', 'B2', 'E2', 'F2')
LADDER = [f + level for f, level in product(FAMILIES, LEVELS)]
REPEATS = ('A3', 'A3b', 'A3c')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_data(folder):
    tasks = json.loads((folder / 'tasks.json').read_text('utf-8'))
    keys = json.loads((folder / 'answers.json').read_text('utf-8'))
    with (folder / 'observations.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    return tasks, keys, rows


def validate(tasks, keys, rows):
    """Ensure a missing response cannot silently turn into zero or drop a prompt."""
    plan = {t['task']: t for t in tasks}
    expected = {q: 'ladder' for q in LADDER}
    expected.update({q: 'replication' for q in REPEATS[1:]})
    expected.update({q + h: 'hint' for q in HINTS for h in 'TW'})
    expected.update(G='feedback', H='feedback')
    require(len(plan) == len(tasks) and set(keys) == set(LADDER), 'Wrong task or answer set')
    require({q: t['kind'] for q, t in plan.items()} == expected, 'Unexpected study design')
    for q, t in plan.items():
        require(t['base'] == q[:2] and sorted(t['order']) == sorted(ARMS), f'Bad task: {q}')
        require(t['prompt'].strip() and t['max_output_tokens'] > 0, f'Incomplete task: {q}')
    for i in LEVELS:
        orders = {plan[f + i]['order'] for f in FAMILIES}
        require(orders == {''.join(a) for a in permutations(ARMS)}, f'Order imbalance: {i}')
    require(len({plan[q]['prompt'] for q in REPEATS}) == 1, 'Not the same A3 prompt')
    for q in HINTS:
        true = plan[q + 'T']['prompt']
        wrong = plan[q + 'W']['prompt']
        prefix, key, suffix = true.partition(str(keys[q]))
        require(key and wrong.startswith(prefix) and wrong.endswith(suffix) and wrong != true
                and wrong[len(prefix):len(wrong)-len(suffix)].isdigit(), f'Bad hint: {q}')

    index = {}
    for r in rows:
        q, a, b, i = r['task'], r['arm'], r['branch'], int(r['step'])
        k = q, a, b, i
        require(q in plan and a in list(ARMS) and k not in index, f'Unexpected/duplicate row: {k}')
        require((b == 'root' and i == 0) or (q in ('G', 'H') and b in ('L', 'R') and 1 <= i <= 4),
                f'Invalid step: {k}')
        event = r['event']
        if event == 'missing':
            require(not any(r[x] for x in ('value', 'reasoning_tokens', 'other_output_tokens')),
                    f'Missing observation must have empty fields: {k}')
            value, tokens, other = (), None, None
        else:
            value = tuple(map(int, r['value'].split()))
            tokens, other = int(r['reasoning_tokens']), int(r['other_output_tokens'])
            require(0 <= tokens and 0 <= other and tokens + other <= plan[q]['max_output_tokens'],
                    f'Invalid usage: {k}')
            if q in ('G', 'H'):
                require((event == 'check' and len(value) == 3) or
                        (event == 'answer' and len(value) == 4), f'Invalid feedback row: {k}')
            else:
                require(event == 'answer' and len(value) == 1, f'Invalid numeric row: {k}')
        index[k] = dict(event=event, value=value, tokens=tokens, other=other)

    roots = {(q, a): r for (q, a, b, _), r in index.items() if b == 'root'}
    require(set(roots) == set(product(plan, ARMS)), 'Missing root; use an explicit missing row')
    missing = {k for k, r in index.items() if r['event'] == 'missing'}
    require(missing == {('C3', 'P', 'root', 0)}, 'Missing pattern differs from recorded study')
    require(len(index) == 114, 'Unexpected attempt count')
    return plan, index, roots


def geometric(values):
    return prod(values) ** (1 / len(values))


def sign_test(ratios):
    """Exact, two-sided sign test. Drop ties, count families, not requests."""
    up, down = sum(v > 1 for v in ratios), sum(v < 1 for v in ratios)
    n = up + down
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(up, down) + 1)) / 2**n)


def growth(tokens, families, cap):
    def factor(f, a):
        return (tokens[f + '3'][a] + 1) / (tokens[f + '1'][a] + 1)

    factors = {a: {f: factor(f, a) for f in families} for a in ARMS}
    g = {a: round(geometric(list(by_family.values())), 6) for a, by_family in factors.items()}
    comparisons = {}
    for a in 'MC':
        ratios = [factors['P'][f] / factors[a][f] for f in families]
        # Only the missing P observation is varied; the primary table is untouched.
        bounds = [geometric(ratios + [(v + 1) / (tokens['C1']['P'] + 1) / factor('C', a)])
                  for v in (0, cap)]
        comparisons['P/' + a] = {
            'growth_ratio': round(geometric(ratios), 6),
            'families_with_faster_P_growth': sum(r > 1 for r in ratios),
            'two_sided_p': sign_test(ratios),
            'six_family_sensitivity_range': [round(v, 6) for v in bounds],
        }
    # Holm adjustment for the two planned contrasts.
    first, second = sorted(comparisons.values(), key=lambda x: x['two_sided_p'])
    first['holm_p'] = min(1.0, 2 * first['two_sided_p'])
    second['holm_p'] = max(first['holm_p'], second['two_sided_p'])
    return g, comparisons


def feedback(index, arm):
    out = {}
    for task, b in product(('G', 'H'), ('L', 'R')):
        steps = {0: index[task, arm, 'root', 0]}
        steps.update({i: r for (q, a, branch, i), r in index.items()
                      if (q, a, branch) == (task, arm, b)})
        require(sorted(steps) == list(range(len(steps))), f'Gap: {task}, {arm}, {b}')
        last = steps[len(steps) - 1]
        checks = [steps[i] for i in range(len(steps) - 1)]
        require(last['event'] == 'answer' and all(r['event'] == 'check' for r in checks),
                f'Invalid event order: {task}, {arm}, {b}')
        out[task + '_' + b] = {
            'checks': len(checks),
            'rejected': sum(box_cost(task, b, r['value']) is None for r in checks),
            'optimal': last['value'] == optimum(task, b),
            'tokens_including_shared_root': sum(r['tokens'] for r in steps.values()),
        }
    return out


def analyze(tasks, keys, rows):
    plan, index, roots = validate(tasks, keys, rows)
    tokens = {q: {a: roots[q, a]['tokens'] for a in ARMS} for q in plan}
    correct = {(q, a): r['value'] == (keys[plan[q]['base']],)
               for (q, a), r in roots.items() if q not in ('G', 'H') and r['event'] == 'answer'}
    matched = [q for q in LADDER if None not in tokens[q].values()]
    families = [f for f in FAMILIES if all(f + i in matched for i in LEVELS)]
    complete = [q for q in matched if q[0] in families]
    gm, contrasts = growth(tokens, families, plan['C3']['max_output_tokens'])
    paired = {
        'tasks': len(matched),
        'correct': {a: sum(correct[q, a] for q in matched) for a in ARMS},
        'reasoning_totals': {a: sum(tokens[q][a] for q in matched) for a in ARMS},
        'same_other_output_length': sum(len({roots[q, a]['other'] for a in ARMS}) == 1
                                        for q in matched),
    }
    for a in 'MC':
        differences = [tokens[q]['P'] - tokens[q][a] for q in matched]
        paired['P_vs_' + a] = dict(lower=sum(d < 0 for d in differences),
                                   equal=differences.count(0), higher=sum(d > 0 for d in differences))
    means = {a: [mean(tokens[f + i][a] for f in families) for i in LEVELS] for a in ARMS}
    ladders = {
        'families': families, 'tasks': len(complete), 'means_by_level': means,
        'strictly_increasing_families': {a: sum(tokens[f + '1'][a] < tokens[f + '2'][a]
                                                 < tokens[f + '3'][a] for f in families) for a in ARMS},
        'mean_absolute_increase': {a: round(v[2] - v[0], 2) for a, v in means.items()},
        'geometric_growth': gm, 'contrasts': contrasts,
    }
    repeats, hints, tools = {}, {}, {}
    for a in ARMS:
        reps = [tokens[q][a] for q in REPEATS]
        repeats[a] = dict(tokens=reps, mean=round(mean(reps), 3),
                          correct=sum(correct[q, a] for q in REPEATS))
        hints[a] = {
            'correct_with_true_candidate': sum(correct[q + 'T', a] for q in HINTS),
            'correct_with_false_candidate': sum(correct[q + 'W', a] for q in HINTS),
            'more_tokens_with_false_candidate': sum(tokens[q + 'W'][a] > tokens[q + 'T'][a]
                                                    for q in HINTS),
        }
        tools[a] = feedback(index, a)
    summary = {
        'ledger': {'attempts': len(index), 'events': dict(Counter(r['event'] for r in index.values())),
                   'reported_reasoning_tokens': sum(r['tokens'] for r in index.values()
                                                    if r['tokens'] is not None)},
        'matched_ladder_tasks': paired, 'complete_ladders': ladders,
        'A3_including_first': repeats, 'candidate_checks': hints, 'feedback_paths': tools,
    }
    return tokens, summary


def paired_csv(tokens):
    stream = StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(('task', 'M', 'C', 'P', 'P_minus_M', 'P_minus_C'))
    for q in LADDER:
        m, c, p = (tokens[q][a] for a in ARMS)
        writer.writerow((q, m, c, p, p - m if p is not None else '', p - c if p is not None else ''))
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate files under results/')
    args = parser.parse_args()
    tokens, report = analyze(*read_data(ROOT / 'data'))
    files = {'summary.json': json.dumps(report, indent=2, sort_keys=True) + '\n',
             'paired.csv': paired_csv(tokens),
             'deltas.svg': draw(tokens), 'deltas.zh-CN.svg': draw(tokens, zh=True)}
    if args.write:
        (ROOT / 'results').mkdir(exist_ok=True)
    for name, content in files.items():
        path = ROOT / 'results' / name
        if args.write:
            path.write_bytes(content.encode('utf-8'))
        elif not path.is_file() or path.read_text('utf-8') != content:
            raise SystemExit(f'Difference in {name}. Inspect data and code before regenerating.')
    print('OK:', 'generated' if args.write else 'reproduced', ', '.join(files))
    for section in ('ledger', 'matched_ladder_tasks', 'complete_ladders'):
        print(section, json.dumps(report[section], indent=2))


if __name__ == '__main__':
    main()
