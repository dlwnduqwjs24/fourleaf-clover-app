"""도미노 사슬 그림 (Librarian · 빠른 코스 공용). 스타일은 core/ui.py의 .dmn-* 클래스."""
from __future__ import annotations

import html


def esc(x) -> str:
    return html.escape(str(x))


PIPS = {1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8]}


def domino_stage(chain: dict, pos: int, results: dict, just: list[int] | None, given: int = 1) -> str:
    """사슬을 진짜 도미노처럼 그린다. 쓰러진 칸은 다음 칸에 기대고, 다음 칸은 흔들린다.
    given: 처음부터 보여 주는 칸 수(뉴스 칸 포함). 이 칸들은 맞힘/빗나감 표시 없이 그린다."""
    steps, n = chain["steps"], len(chain["steps"])
    tiles = []
    for i, s in enumerate(steps):
        on = PIPS.get(i + 1, [])
        pips = '<div class="dmn-pips">' + "".join(f'<i class="{"on" if j in on else ""}"></i>' for j in range(9)) + "</div>"
        if i == 0:
            cls, badge, text = ["start", "fallen"], "📰 뉴스", esc(s["text"])
        elif i < given:
            cls, badge, text = ["fallen", "seen"], "", esc(s["text"])
        elif i < pos:
            r = results.get(i)
            cls = ["fallen", {True: "right", False: "wrong", None: "seen"}[r]]
            badge, text = {True: "✓ 맞힘", False: "✗ 빗나감", None: "👀 봄"}[r], esc(s["text"])
        elif i == pos:
            cls, badge, text = ["next"], "다음은?", "?"
        else:
            cls, badge, text = ["hidden"], "", "?"
        style = ""
        if just and i in just and "fallen" in cls:
            cls.append("just")
            style = f' style="animation-delay:{just.index(i) * 0.22:.2f}s"'
        tip = f' title="왜? {esc(s["why"])}"' if 0 < i < pos and s["why"] else ""
        tiles.append(f'<div class="dmn-tile {" ".join(cls)}"{style}{tip}>{pips}<div class="dmn-line"></div>'
                     f'<div class="dmn-text">{text}</div>' + (f'<div class="dmn-badge">{badge}</div>' if badge else "")
                     + "</div>")
    head = (f'<div class="dmn-head"><div class="t">🧩 {esc(chain["name"])}</div>'
            f'<div class="p">도미노 {n}개 중 {min(pos, n)}개 쓰러짐</div></div>')
    return f'<div class="dmn-stage">{head}<div class="dmn-row">{"".join(tiles)}</div><div class="dmn-floor"></div></div>'
