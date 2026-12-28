# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F

from .ia_ch1 import _pick
from .ia_poly import ftex


def ctex(c, body):
    c = F(c)
    if body == '':
        return ftex(c)
    if c == 1:
        return body
    if c == -1:
        return '-' + body
    return ftex(c) + body

def plus(terms):
    out = ''
    for c, b in terms:
        c = F(c)
        if c == 0:
            continue
        t = ctex(abs(c), b)
        out += ('-' if c < 0 else '') + t if not out else (' - ' if c < 0 else ' + ') + t
    return out or '0'

def _wr_from(ans, alts, rng):
    return _pick(ans, [(a, w) for a, w in alts if a != ans], rng)
