# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math
import re


_SYM = {'pi': 'π', 'theta': 'θ', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'Delta': 'Δ', 'varepsilon': 'ε', 'epsilon': 'ε', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'rho': 'ρ', 'sigma': 'σ', 'Sigma': 'Σ', 'tau': 'τ', 'phi': 'φ', 'varphi': 'φ', 'psi': 'ψ', 'chi': 'χ', 'omega': 'ω', 'Omega': 'Ω', 'xi': 'ξ', 'eta': 'η', 'kappa': 'κ', 'ell': 'ℓ', 'infty': '∞', 'circ': '°', 'cdot': '·', 'cdots': '…', 'ldots': '…', 'dots': '…', 'times': '×', 'div': '÷', 'pm': '±', 'leqq': '≦', 'geqq': '≧', 'leq': '≦', 'geq': '≧', 'neq': '≠', 'fallingdotseq': '≒', 'approx': '≒', 'to': '→', 'rightarrow': '→', 'nabla': '∇', 'partial': '∂', 'triangle': '△', 'angle': '∠', 'perp': '⊥', 'parallel': '∥', 'cap': '∩', 'cup': '∪', 'in': '∈', 'prime': '′', 'quad': '  ', 'qquad': '    ', 'left': '', 'right': '', 'displaystyle': '', 'scriptsize': '', 'big': '', 'Big': ''}

_KEEP = ('mathrm', 'text', 'mathbf', 'boldsymbol', 'mathit', 'operatorname', 'textbf', 'mbox')

_MARK = {'vec': '⃗', 'overrightarrow': '⃗', 'overline': '̅', 'bar': '̄', 'hat': '̂', 'tilde': '̃', 'dot': '̇'}

def web_text(tex):
    s = str(tex).replace('$', '')

    def arg(i):
        while i < len(s) and s[i] == ' ':
            i += 1
        if i >= len(s):
            return ('', i)
        if s[i] == '{':
            d = 0
            for k in range(i, len(s)):
                d += (s[k] == '{' and s[k - 1] != '\\') - (s[k] == '}' and s[k - 1] != '\\')
                if d == 0:
                    return (s[i + 1:k], k + 1)
            return (s[i + 1:], len(s))
        if s[i] == '\\':
            m = re.compile('\\\\[A-Za-z]+').match(s, i)
            if m:
                return (m[0], m.end())
        return (s[i], i + 1)
    par = lambda t: f'({t})' if re.search('[-+−/ ·]', re.sub('<[^>]*>', '', t)) else t
    out, i = ('', 0)
    while i < len(s):
        c = s[i]
        if c in '^_':
            a, i = arg(i + 1)
            t = web_text(a)
            out += t if t in ('°', '′') else f"<su{('p' if c == '^' else 'b')}>{t}</su{('p' if c == '^' else 'b')}>"
        elif c == '\\':
            m = re.compile('\\\\([A-Za-z]+)').match(s, i)
            if not m:
                out += {'{': '{', '}': '}', '|': '|', '!': ''}.get(s[i + 1:i + 2], ' ')
                i += 2
                continue
            n, i = (m[1], m.end())
            if n in ('frac', 'dfrac', 'tfrac'):
                a, i = arg(i)
                b, i = arg(i)
                t = par(web_text(a)) + '/' + par(web_text(b))
                out += f'({t})' if re.match('\\s*(?:[A-Za-z]|\\\\[a-zA-Z])', s[i:]) and (not re.match('\\s*\\\\(?:right|cdot|leq|geq|times|quad|qquad|text|to|pm)', s[i:])) else t
            elif n == 'sqrt':
                a, i = arg(i)
                out += '√' + par(web_text(a))
            elif n in _KEEP:
                a, i = arg(i)
                out += web_text(a)
            elif n in _MARK:
                a, i = arg(i)
                t = web_text(a)
                one = re.sub('<[^>]*>', '', t)
                out += (f'<i>{t}</i>' if len(one) == 1 and n == 'vec' else ''.join((x + '̅' for x in t)) if n == 'overline' and '<' not in t else t) + ('' if n == 'overline' and '<' not in t else _MARK[n])
            elif n in _SYM:
                out += _SYM[n]
                i += _SYM[n].isalpha() and s[i:i + 1] == ' ' and s[i + 1:i + 2].isalnum()
            else:
                out += (' ' if out and out[-1].isalnum() else '') + n
                i += s[i:i + 1] == ' '
                out += ' ' if s[i:i + 1] and (s[i].isalnum() or s[i] == '\\') else ''
        elif c in '{}':
            i += 1
        else:
            out += c
            i += 1
    return out

def _nice_ticks(lo, hi, n=4):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=mag * 10)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-09:
        out.append(round(t, 10))
        t += step
    return out

def _fmt(v):
    return f'{v:g}'

def _paths_box(spec):
    xs = [q[0] for c in spec['curves'] for q in c['pts']] + [q[0] for q in spec.get('points', [])]
    ys = [q[1] for c in spec['curves'] for q in c['pts']] + [q[1] for q in spec.get('points', [])] + [h for h, _ in spec.get('hlines', [])]
    for x, y, dx, dy, _ in spec.get('arrows', []):
        xs.append(x + dx)
        ys.append(y + dy)
    x0, x1 = (min(0, min(xs)), max(0, max(xs)))
    y0, y1 = (spec.get('ymin', min(0, min(ys))), spec.get('ymax', max(0, max(ys))))
    y0, y1 = (min(0, y0), max(0, y1))
    m = 0.12 * max(x1 - x0, y1 - y0)
    if x1 - x0 < m:
        x0, x1 = (x0 - m / 2, x1 + m)
    if y1 - y0 < m:
        y0, y1 = (y0 - m / 2, y1 + m)
    return (x0, x1, y0, y1)

_plain = web_text

_AT = {'above': 'top center', 'below': 'bottom center', 'left': 'middle left', 'right': 'middle right'}

def _tpos(pos):
    p = str(pos or 'above right').split('=')[0]
    v = 'top' if 'above' in p else 'bottom' if 'below' in p else ''
    h = 'left' if 'left' in p else 'right' if 'right' in p else ''
    return f'{v} {h}' if v and h else _AT[{'top': 'above', 'bottom': 'below'}.get(v, h) or 'above']

def paths_plotly(spec, height=340):
    import plotly.graph_objects as go
    x0, x1, y0, y1 = _paths_box(spec)
    col = {'blue': '#1f3b73', 'red': 'crimson', 'gray': 'gray'}
    fig = go.Figure()
    for c in spec['curves']:
        g = c.get('color') == 'gray'
        fig.add_trace(go.Scatter(x=[q[0] for q in c['pts']], y=[q[1] for q in c['pts']], mode='lines', name=_plain(c.get('lab', '')), line=dict(color=col[c.get('color', 'blue')], width=1 if g else 3, dash='dash' if c.get('dash') or (c.get('color') == 'red' and spec.get('legend')) else 'solid'), **dict(fill='toself', fillcolor='rgba(120,120,120,0.3)') if c.get('fill') else {}))
    for h, _ in spec.get('hlines', []):
        fig.add_hline(y=h, line_dash='dash', line_color='gray')
    pts = spec.get('points', [])
    if pts:
        fig.add_trace(go.Scatter(x=[q[0] for q in pts], y=[q[1] for q in pts], mode='markers+text', text=[_plain(q[2] or '') for q in pts], textposition=[_tpos(q[3] if len(q) > 3 else '') for q in pts], marker=dict(color='black', size=8)))
    for x, y, dx, dy, lab in spec.get('arrows', []):
        fig.add_annotation(x=x + dx, y=y + dy, ax=x, ay=y, xref='x', yref='y', axref='x', ayref='y', showarrow=True, arrowhead=2, arrowcolor='crimson', text=_plain(lab))
    for x, y, lab, pos in spec.get('texts', []):
        fig.add_annotation(x=x, y=y, text=_plain(lab), showarrow=False, xshift=12 * (('right' in pos) - ('left' in pos)), yshift=12 * (('above' in pos) - ('below' in pos)))
    pad = 0.08 * (y1 - y0)
    if not spec.get('axes', True):
        fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor='x'), showlegend=False)
        return fig
    yax = dict(title=_plain(spec.get('y', 'y')), range=[y0 - pad, y1 + pad])
    if spec.get('equal'):
        yax['scaleanchor'] = 'x'
    fig.update_layout(height=height, margin=dict(l=40, r=10, t=10, b=40), xaxis=dict(title=_plain(spec.get('x', 'x'))), yaxis=yax, showlegend=bool(spec.get('legend')))
    return fig

_SIDES = ('above right', 'above left', 'below right', 'below left', 'above', 'below', 'right', 'left')

def place_labels(p, k):
    x0, x1, y0, y1 = _paths_box(p)
    seg = [(c['pts'][i], c['pts'][i + 1]) for c in p['curves'] for i in range(len(c['pts']) - 1)] + [((a[0], a[1]), (a[0] + a[2], a[1] + a[3])) for a in p.get('arrows', [])]
    if p.get('axes', True):
        seg += [((x0, 0), (x1, 0)), ((0, y0), (0, y1))]
    dots = []
    for a, b in seg:
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) * k / 0.06))
        dots += [((a[0] + (b[0] - a[0]) * i / n) * k, (a[1] + (b[1] - a[1]) * i / n) * k) for i in range(n + 1)]
    boxes = []
    if p.get('axes', True):
        boxes += [(-0.3, -0.3, 0, 0), (x1 * k, -0.12, x1 * k + 0.65, 0.12), (-0.12, y1 * k, 0.12, y1 * k + 0.65)]
        if p.get('ticks', True):
            boxes += [(t * k - 0.12, -0.36, t * k + 0.12, -0.05) for t in _nice_ticks(x0, x1) if t] + [(-0.4, t * k - 0.1, -0.05, t * k + 0.1) for t in _nice_ticks(y0, y1) if t]
    marks = [(q[0] * k, q[1] * k) for q in p.get('points', [])]

    def side(q):
        w, h = (0.13 * max(1, len(_plain(q[2]).replace('<i>', '').replace('</i>', '').replace('⃗', ''))) + 0.05, 0.25)
        x, y, best = (q[0] * k, q[1] * k, None)
        for i, s in enumerate(_SIDES):
            g = 0.08
            bx = x + g if 'right' in s else x - g - w if 'left' in s else x - w / 2
            by = y + g if 'above' in s else y - g - h if 'below' in s else y - h / 2
            hit = sum((bx < u < bx + w and by < v < by + h for u, v in dots))
            hit += 25 * sum((bx < b[2] and b[0] < bx + w and (by < b[3]) and (b[1] < by + h) for b in boxes))
            hit += 8 * sum((bx < u < bx + w and by < v < by + h for u, v in marks))
            r = (hit, s != q[3], i)
            if best is None or r < best[0]:
                best = (r, s, (bx, by, bx + w, by + h))
        boxes.append(best[2])
        return (*q[:3], best[1])
    return dict(p, points=[side(q) if q[2] else q for q in p.get('points', [])], texts=[side(q) for q in p.get('texts', [])])
