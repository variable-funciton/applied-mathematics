# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない



def _f(v):
    return [float(x) for x in v]

def preset(key, m):
    m = m or {}
    k = m.get('kind')
    if key == 'cu_sph2':
        return ('balls', {'A': _f(m['A']), 'B': _f(m['B']), 'r1': float(m['r1']), 'r': float(m['r2q']) ** 0.5})
    if key == 'cu_vint':
        a, b, c, e, t = m['v']
        return ('vint', {'a': a, 'b': b, 'k': c, 'e': e, 'T': t, 'hemi': k == 'stokes', 'R': m['R'], 'F': list(m['F'])})
    if key == 'cu_dep':
        return ('solid', {'t': 'dep', 'a': _f(m['a']), 'b': _f(m['b']), 'c': _f(m['c']), 'i': m['i'], 'p': float(m['p'])})
    if key == 'cu_space':
        return ('solid', {'t': 'tri', 'P': [_f(q) for q in m['pts']]} if k == 'tri' else {'t': 'sph', 'C': _f(m['C']), 'r': float(m['r2']) ** 0.5, 'P': _f(m['P']), 'M': _f(m['M']), 'u': _f(m['u'])})
    if key == 'cu_tri':
        return ('solid', {'t': 'tristokes', 'P': [_f(q) for q in m['P']], 'nm': m['names'], 'w': _f(m['rot'])})
    if key == 'vk_gauss':
        return ('solid', {'t': 'gauss', 'a': m['a'], 'hemi': k == 'hemi'})
    if key == 'vk_stokes':
        al, be, h = m['pl']
        return ('solid', {'t': 'stokes', 'a': m['a'], 'al': al, 'be': be, 'h': h})
    if key == 'cu_qform3':
        if k == 'ell':
            return ('qform', {'t': k, 'A0': m['A0'], 'A1': m['A1'], 'lo': m['lo'], 'hi': m['hi']})
        return ('qform', {'t': k, 'A': m['A']})
    if key == 'tr_volume' and k == 'two_cyl':
        return ('cutsolid', {'t': 'two', 'a': m['a'], 'oct': False})
    if key == 'tr_volume':
        return ('solid', {'t': k, 'a': m['a'], 'p': m['p'], 'b': m['b']})
    if key == 'tr_cyl_sph':
        return ('solid', {'t': 'ball' if k.startswith('ball') else 'cyl' if k.startswith('cyl') else 'parab', 'a': m['a'], 'h': m['h']})
    if key == 'tr_triple':
        return ('solid', {'t': k, 'a': m['a'], 'b': m['b'], 'c': m['c']})
    return None

def height(key, phone=False):
    pc, sp = {'cu_sph2': (1150, 1500), 'cu_vint': (870, 1330), 'cu_qform3': (720, 960), 'tr_volume': (980, 1080)}.get(key, (650, 790) if key in ('cu_dep', 'cu_space', 'vk_stokes', 'cu_tri') else (960, 1020))
    return sp if phone else pc
