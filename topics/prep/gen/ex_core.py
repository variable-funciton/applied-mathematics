# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from dataclasses import dataclass
from dataclasses import field


class Retry(Exception):
    pass

@dataclass
class Choice:
    tex: str
    correct: bool = False
    why: str = ''
    value: object = None

@dataclass
class Problem:
    title: str
    level: str
    statement: str
    choices: list
    hints: list = field(default_factory=list)
    solution: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)
    exam_short: str = None
    exam_answer: str = None
    exam_solution: list = None
    exam_choices: bool = False
    figure: dict = None
    answer_figure: dict = None
    figure_side: bool = False

@dataclass
class ProblemType:
    key: str
    name: str
    level: str
    gen: object
    intro: str = '次の問いに答えよ。'
    points: int = 5
    layout: str = 'list'
    height: float = 1 / 3
    cols: int = 5
    unit: str = ''

def fill_choices(correct_tex, wrongs, pool, rng, correct_value=None):
    out = [Choice(correct_tex, True, value=correct_value)]
    seen = {correct_tex}
    for tex, why in wrongs:
        if tex not in seen and len(out) < 4:
            out.append(Choice(tex, False, why))
            seen.add(tex)
    pool = list(pool)
    rng.shuffle(pool)
    for tex, why in pool:
        if tex not in seen and len(out) < 4:
            out.append(Choice(tex, False, why))
            seen.add(tex)
    if len(out) < 4:
        raise Retry
    return out
