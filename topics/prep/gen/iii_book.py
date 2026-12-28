# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from .dc_diff import plus


def mono(i, j, v1='t', v2='x'):
    s = ''
    if i:
        s += v1 if i == 1 else f'{v1}^{{{i}}}'
    if j:
        s += v2 if j == 1 else f'{v2}^{{{j}}}'
    return s

def ptex2(P, v1='t', v2='x'):
    items = sorted(P.items(), key=lambda kv: (-(kv[0][0] + kv[0][1]), -kv[0][0]))
    return plus([(c, mono(i, j, v1, v2)) for (i, j), c in items if c]) or '0'

def dpart(P, var):
    out = {}
    for (i, j), c in P.items():
        if var == 0 and i:
            out[i - 1, j] = out.get((i - 1, j), 0) + c * i
        if var == 1 and j:
            out[i, j - 1] = out.get((i, j - 1), 0) + c * j
    return {k: v for k, v in out.items() if v}
