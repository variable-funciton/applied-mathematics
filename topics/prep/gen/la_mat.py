# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F

from .ex_core import Retry
from .ia_ch1 import nz
from .ia_poly import ftex


def mtex(M, env='pmatrix'):
    rows = [' & '.join((ftex(F(c)) for c in r)) for r in M]
    return f'\\begin{{{env}}} ' + ' \\\\ '.join(rows) + f' \\end{{{env}}}'

def mmul(A, B):
    return [[sum((F(A[i][k]) * B[k][j] for k in range(len(B)))) for j in range(len(B[0]))] for i in range(len(A))]

def det(M):
    n = len(M)
    if n == 1:
        return F(M[0][0])
    return sum(((-1) ** j * F(M[0][j]) * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(n) if M[0][j]))

def minor(M, i, j):
    return [r[:j] + r[j + 1:] for k, r in enumerate(M) if k != i]

def inv(M):
    n = len(M)
    d = det(M)
    if d == 0:
        return None
    return [[(-1) ** (i + j) * det(minor(M, j, i)) / d for j in range(n)] for i in range(n)]

def unimod(rng, n):
    M = [[int(i == j) for j in range(n)] for i in range(n)]
    for _ in range(n + 2):
        i, j = rng.sample(range(n), 2)
        k = nz(rng, -2, 2)
        M[i] = [a + k * b for a, b in zip(M[i], M[j])]
    if rng.random() < 0.5:
        M[0], M[1] = (M[1], M[0])
    if max((abs(c) for r in M for c in r)) > 6 or sum((1 for r in M for c in r if c)) < (3 if n == 2 else 6):
        raise Retry
    return M
