# Original calculation, MITNC-1.0. Python 3 standard library.
# 2011.10033v1, PDF p.6, Table 1, Ours
# Observations transcribed in order. See README for links and assumptions.
from decimal import Decimal as D

labels = 'car bicycle motorcycle truck other-vehicle person bicyclist motorcyclist road parking sidewalk other-ground building fence vegetation trunk terrain pole traffic-sign'.split()
cells = '97.1 67.6 64.0 59.0 58.6 73.9 67.9 36.0 91.4 65.1 75.5 32.3 91.0 66.5 85.4 71.8 68.5 62.6 65.6'.split()
reported = '67.8'
assert len(cells) == len(labels) == 19


def bounds(text, trunc):
    x = D(text)
    unit = D(10) ** x.as_tuple().exponent
    if trunc:
        return x, min(D(100), x+unit)
    return max(D(0), x-unit/2), min(D(100), x+unit/2)


def compare(name, data, stated, trunc=False):
    n = len(data)
    total = sum(map(D, data))
    lo, hi = [sum(side)/n for side in zip(*(bounds(x, trunc) for x in data))]
    a, b = bounds(stated, trunc)
    gap = max(lo-b, a-hi, D(0))
    rule = 'truncate' if trunc else 'nearest'
    print(f'{name} {rule}: sum={total}, n={n}, mean={total/n:.8f}, report={stated}')
    print(f'mean range=[{lo:.8f},{hi:.8f}], report range=[{a},{b}], gap={gap:.8f}')
    return gap


for rule in (False, True):
    gap = compare('paper', cells, reported, rule)
    assert gap > 0
assert not compare('perfect control', ['100.0']*len(cells), '100.0')

# Same method name on the SemanticKITTI site, single-scan JSON on 2026-12-31.
# The board may describe a different submission. This is a sensitivity check.
board = '97.1 67.6 64.0 50.8 58.6 73.9 67.9 36.0 91.4 65.1 75.5 32.3 91.0 66.5 85.4 71.8 68.5 62.6 65.6'.split()
target = 'truck'
changes = [(k, x, y) for k, x, y in zip(labels, cells, board) if D(x) != D(y)]
assert len(board) == len(cells) and [k for k, _, _ in changes] == [target]
print('changed class, paper, board:', changes)
print('other 18 sum:', sum(D(x) for k, x in zip(labels, cells) if k != target))
gap = compare('board', board, '67.8')
assert (gap > 0) == True
