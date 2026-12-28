# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from .ex_core import fill_choices


def _pick(ans, wrongs, rng, pool=()):
    return fill_choices(ans, [w for w in wrongs if w[0] != ans], list(pool), rng)

def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v
