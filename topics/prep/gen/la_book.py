# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math

from .dc_diff import _wr_from
from .ex_core import Problem


def mk(title, level, st, ans, wrongs, hints, sol, rng, meta=None, short=None):
    w = [x if isinstance(x, tuple) else (x, '計算を確かめよう．') for x in wrongs]
    return Problem(title, level, st, _wr_from(ans, w, rng), hints=hints, solution=sol if isinstance(sol, list) else [sol], meta=meta or {}, exam_short=short, exam_answer=ans)

def prim(v):
    g = 0
    for c in v:
        g = math.gcd(g, int(c))
    if g == 0:
        return list(v)
    v = [c // g for c in v]
    if next((c for c in v if c)) < 0:
        v = [-c for c in v]
    return v
