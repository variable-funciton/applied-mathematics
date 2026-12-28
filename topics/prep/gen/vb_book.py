# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない



def add(*ts):
    out = ''
    for t in ts:
        if t in ('', '0'):
            continue
        out = t if not out else out + (f' - {t[1:]}' if t.startswith('-') else f' + {t}')
    return out or '0'
