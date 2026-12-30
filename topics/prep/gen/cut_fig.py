# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math
import numpy as np

from .fig_kit import G, S3


PI = math.pi

def two_solid(a, name, W=4.6, H=4.0):
    s = S3(35, 20, W=W, H=H).axes(1.95 * a, 1.95 * a, 1.8 * a)
    w = np.linspace(0, 2 * PI, 73)
    L = 1.35 * a
    for h in (L, -L):
        s.line(*[(a * math.cos(t), a * math.sin(t), h) for t in w], color='gray').line(*[(a * math.cos(t), h, a * math.sin(t)) for t in w], color='gray')
    e = math.radians(35) + PI / 2
    for g in (1, -1):
        s.line((g * a * math.cos(e), g * a * math.sin(e), -L), (g * a * math.cos(e), g * a * math.sin(e), L), color='gray')
        c = math.atan2(math.sin(math.radians(20)), math.cos(math.radians(20)) * math.cos(math.radians(35))) + PI / 2
        s.line((g * a * math.cos(c), -L, g * a * math.sin(c)), (g * a * math.cos(c), L, g * a * math.sin(c)), color='gray')
        s.line(*[(a * math.cos(t), a * math.sin(t), g * a * abs(math.sin(t))) for t in w], color='blue', dash=g < 0)
    x = 0.45 * a
    q = math.sqrt(a * a - x * x)
    s.line((x, q, q), (x, q, -q), (x, -q, -q), (x, -q, q), (x, q, q), color='red')
    s.text((a, 0, 0), name, 'below')
    s.g.cap = '細い線：2つの円柱．太い線：2つの曲面の交わり．四角形は，$x$ 軸に垂直な平面で切った切り口である．'
    return s

def section(P, w, h, cap, corner=True):
    g = G(False, W=3.2, H=3.2, raw=True, cap=cap).area(*P, color='red')
    x0, x1, y0, y1 = (f((q[i] for q in P)) for i in (0, 1) for f in (min, max))
    if corner:
        r = 0.09 * max(x1 - x0, y1 - y0)
        g.line((x1 - r, y0), (x1 - r, y0 + r), (x1, y0 + r))
    return g.text(((x0 + x1) / 2, y0), w, 'below').text((x1, (y0 + y1) / 2), h, 'right')

def two_section(aa, half):
    s = f"{('' if half else '2')}\\sqrt{{{aa} - x^{{2}}}}"
    return section([(0, 0), (2.4, 0), (2.4, 2.4), (0, 2.4)], s, s, '切り口は正方形', True)
