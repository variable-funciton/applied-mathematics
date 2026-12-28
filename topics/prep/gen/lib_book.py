# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F


def dfr(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    return ('-' if v < 0 else '') + f'\\dfrac{{{abs(v.numerator)}}}{{{v.denominator}}}'

def dm(s):
    return f'$$ {s} $$'
