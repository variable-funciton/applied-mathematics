# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F


def _ftex(q):
    q = F(q)
    if q.denominator == 1:
        return str(q.numerator)
    return f'\\frac{{{q.numerator}}}{{{q.denominator}}}'

def ftex(q):
    q = F(q)
    return ('-' if q < 0 else '') + _ftex(abs(q))
