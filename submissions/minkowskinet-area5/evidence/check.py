# Original calculation, MITNC-1.0. Python 3 standard library.
# 1904.08755v4, PDF p.14, Table 2, MinkowskiNet32
# Observations transcribed in order. See README for links and assumptions.
from decimal import Decimal as D

labels = 'ceiling floor wall beam column window door chair table bookcase sofa board clutter'.split()
cells = '91.75 98.71 86.19 0.0 34.06 48.90 62.44 89.82 81.57 74.88 47.21 74.44 58.57'.split()
reported = '65.35'
assert len(cells) == len(labels) == 13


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

# Deliberately remove the reported 0.0 to test an alternative denominator.
reduced = [D(x) for k,x in zip(labels,cells) if k != 'beam']
print(f'excluding beam: {sum(reduced)/len(reduced):.8f}')
# Neighbour model, same table and column order. No individual cell is imputed.
other = '91.55 98.49 84.99 0.8 26.47 46.18 55.82 88.99 80.52 71.74 48.29 62.98 57.72'.split()
compare('MinkowskiNet20', other, '62.60')
