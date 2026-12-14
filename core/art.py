"""코드로 그린 그림(SVG + CSS 움직임). 캐릭터 이미지는 팀이 AI로 만들어 static/characters/에 넣으면 바뀐다."""
from __future__ import annotations

import re
from pathlib import Path

from core import ui

STATIC = Path(__file__).resolve().parent.parent / "static"


def _ico(name: str, x: float, y: float, size: float, color: str, stroke: float = 2) -> str:
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{ui._icons()[name]}</svg>')


def _card(x: float, y: float, key: str, cls: str = "", w: float = 40, h: float = 52) -> str:
    c = ui.ROLE_COLORS[key]
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="#fff" stroke="{c}" stroke-width="2"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="7" fill="{c}" opacity=".14"/>'
            + _ico(ui.ROLE_ICON[key], x + w / 2 - 10, y + 20, 20, c) + '</g>')


CLAW_CSS = """
<style>
.claw-wrap { position: relative; border-radius: 12px; overflow: hidden; border: 1px solid #E4E7E5; background:
  radial-gradient(circle at 1px 1px, rgba(19,62,45,.08) 1px, transparent 0) 0 0 / 18px 18px, #F4F7F5; }
.claw-wrap svg.claw { display:block; width:100%; height:auto; }
.claw text { font-family: "Clover Display", Pretendard, sans-serif; }
.claw .cl-x, .claw .cl-y, .claw .arm-l, .claw .arm-r, .claw .carry, .claw .shelf-card, .claw .got, .claw .spark {
  animation-duration: 7.5s; animation-iteration-count: infinite; animation-timing-function: cubic-bezier(.45,0,.3,1); }
.claw .cl-x { animation-name: clX; }
.claw .cl-y { animation-name: clY; }
.claw .arm-l { transform-box: fill-box; transform-origin: 100% 0; animation-name: armL; }
.claw .arm-r { transform-box: fill-box; transform-origin: 0 0; animation-name: armR; }
.claw .carry { animation-name: carry; }
.claw .shelf-card { animation-name: shelf; }
.claw .got { transform-box: fill-box; transform-origin: 50% 50%; animation-name: got; }
.claw .spark { transform-box: fill-box; transform-origin: 50% 50%; animation-name: spark; }
@keyframes clX { 0%,34% { transform: translateX(0) } 52%,82% { transform: translateX(298px) } 96%,100% { transform: translateX(0) } }
@keyframes clY { 0%,8% { transform: translateY(0) } 20%,27% { transform: translateY(76px) } 38%,54% { transform: translateY(0) }
  64%,70% { transform: translateY(98px) } 78%,100% { transform: translateY(0) } }
@keyframes armL { 0%,21% { transform: rotate(24deg) } 26%,66% { transform: rotate(3deg) } 71%,100% { transform: rotate(24deg) } }
@keyframes armR { 0%,21% { transform: rotate(-24deg) } 26%,66% { transform: rotate(-3deg) } 71%,100% { transform: rotate(-24deg) } }
@keyframes carry { 0%,24.5% { opacity: 0 } 25%,67% { opacity: 1 } 68.5%,100% { opacity: 0 } }
@keyframes shelf { 0%,24.5% { opacity: 1 } 25%,92% { opacity: 0 } 97%,100% { opacity: 1 } }
@keyframes got { 0%,67% { opacity: 0; transform: scale(.5) } 72% { opacity: 1; transform: scale(1.1) } 76%,92% { opacity: 1; transform: scale(1) }
  97%,100% { opacity: 0; transform: scale(1) } }
@keyframes spark { 0%,68% { opacity: 0; transform: scale(.4) } 73% { opacity: 1; transform: scale(1.15) } 82%,100% { opacity: 0; transform: scale(1.3) } }
@media (prefers-reduced-motion: reduce) { .claw * { animation: none !important; } .claw .carry { opacity: 0 } }
</style>
"""


def claw_scene() -> str:
    """홈 히어로 그림: 체험관 선반에서 활용법 카드를 집어 내 노트북(내 AI)으로 옮긴다."""
    G, L = ui.TOKENS["primary"], ui.TOKENS["lime"]
    stripes = "".join(f'<rect x="{36 + i * 24}" y="150" width="12" height="26" fill="{L}"/>' for i in range(8))
    scallops = "".join(f'<circle cx="{42 + i * 12}" cy="176" r="6" fill="{G if i % 2 else "#fff"}" stroke="{G}" stroke-width="1.5"/>'
                       for i in range(16))
    shelf1 = _card(62, 208, "advisor") + _card(112, 208, "tutor", "shelf-card") + _card(162, 208, "examiner")
    shelf2 = (_card(62, 276, "librarian") + _card(112, 276, "roommate") + _card(162, 276, "takehome"))
    chat = (f'<rect x="356" y="222" width="70" height="10" rx="5" fill="#E7E4DA"/>'
            f'<rect x="426" y="240" width="78" height="10" rx="5" fill="{G}" opacity=".85"/>'
            f'<rect x="356" y="258" width="56" height="10" rx="5" fill="#E7E4DA"/>')
    got = (f'<g class="got"><rect x="398" y="226" width="64" height="62" rx="9" fill="#fff" stroke="{ui.ROLE_COLORS["tutor"]}" stroke-width="2"/>'
           f'<rect x="398" y="226" width="64" height="15" rx="8" fill="{ui.ROLE_COLORS["tutor"]}" opacity=".14"/>'
           + _ico("message-circle", 420, 246, 20, ui.ROLE_COLORS["tutor"]) +
           f'<circle cx="460" cy="228" r="10" fill="{L}" stroke="{G}" stroke-width="1.5"/>'
           + _ico("check", 453, 221, 14, G, 2.6) + '</g>')
    spark = (f'<g class="spark" fill="{G}"><path d="M372 214 l3 -9 l3 9 l9 3 l-9 3 l-3 9 l-3 -9 l-9 -3z"/>'
             f'<path d="M488 298 l2 -6 l2 6 l6 2 l-6 2 l-2 6 l-2 -6 l-6 -2z"/></g>')
    claw = f'''
    <g transform="translate(132,0)"><g class="cl-x">
      <g class="cl-y">
        <line x1="0" y1="-400" x2="0" y2="96" stroke="{G}" stroke-width="2.5" clip-path="url(#below-rail)"/>
        <g class="carry">{_card(-20, 132, "tutor")}</g>
        <rect x="-12" y="92" width="24" height="12" rx="4" fill="{G}"/>
        <path class="arm-l" d="M-6 102 C-16 110 -20 122 -12 140" stroke="{G}" stroke-width="4" fill="none" stroke-linecap="round"/>
        <path class="arm-r" d="M6 102 C16 110 20 122 12 140" stroke="{G}" stroke-width="4" fill="none" stroke-linecap="round"/>
      </g>
      <rect x="-20" y="30" width="40" height="18" rx="5" fill="{G}"/>
      <rect x="-12" y="34" width="24" height="5" rx="2.5" fill="{L}"/>
    </g></g>'''
    html = f'''<div class="claw-wrap"><svg class="claw" viewBox="0 0 560 400" role="img"
      aria-label="체험관 선반에서 AI 활용법 카드를 집어 내 노트북으로 옮기는 그림">
    <defs><clipPath id="below-rail"><rect x="0" y="44" width="560" height="400"/></clipPath></defs>
    <rect x="36" y="36" width="488" height="8" rx="4" fill="{G}"/>
    <rect x="92" y="362" width="80" height="26" rx="13" fill="{G}"/>
    <text x="132" y="380" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">체험관</text>
    <rect x="48" y="176" width="168" height="176" rx="12" fill="#fff" stroke="{G}" stroke-width="2.5"/>
    {stripes}<rect x="36" y="150" width="192" height="26" fill="none" stroke="{G}" stroke-width="2.5"/>
    {scallops}
    <line x1="58" y1="262" x2="206" y2="262" stroke="{G}" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="58" y1="330" x2="206" y2="330" stroke="{G}" stroke-width="2.5" stroke-linecap="round"/>
    {shelf1}{shelf2}
    <path d="M232 300 C 270 250, 300 250, 326 268" stroke="{G}" stroke-width="2" stroke-dasharray="5 6" fill="none" opacity=".45"/>
    <rect x="338" y="196" width="184" height="126" rx="12" fill="{G}"/>
    <rect x="346" y="204" width="168" height="108" rx="7" fill="#fff"/>
    <circle cx="356" cy="212" r="2.5" fill="#E7E4DA"/><circle cx="364" cy="212" r="2.5" fill="#E7E4DA"/>
    {chat}{got}{spark}
    <path d="M318 322 H542 L530 338 H330 Z" fill="#0B2A1E"/>
    <rect x="410" y="322" width="40" height="5" rx="2.5" fill="{L}"/>
    <rect x="370" y="362" width="120" height="26" rx="13" fill="#fff" stroke="{G}" stroke-width="1.5"/>
    <text x="430" y="380" text-anchor="middle" font-size="13" font-weight="700" fill="{G}">내 노트북 · 내 AI</text>
    {claw}
    </svg></div>'''
    # 마크다운이 들여쓴 줄을 코드로 보지 않게 한 줄로
    return CLAW_CSS + re.sub(r"\n\s*", " ", html)


def _char_file(key: str) -> str | None:
    for ext in ("png", "webp", "jpg"):
        if (STATIC / "characters" / f"{key}.{ext}").exists():
            return f"{key}.{ext}"
    return None


def has_character(key: str) -> bool:
    return _char_file(key) is not None


def character(key: str, size: int = 120, mark: bool = False) -> str:
    """교수진 캐릭터: static/characters/<key>.png 가 있으면 그 그림, 없으면 역할 색 배지(자리 표시)."""
    f = _char_file(key)
    if f:
        return (f'<img src="app/static/characters/{f}" alt="" width="{size}" height="{size}" '
                f'style="width:{size}px;height:{size}px;object-fit:contain;display:block">')
    c = ui.ROLE_COLORS.get(key, ui.TOKENS["primary"])
    ph = (f'<div style="width:{size}px;height:{size}px;border-radius:{size // 3}px;background:{c}1A;display:flex;'
          f'align-items:center;justify-content:center">{ui.icon(ui.ROLE_ICON.get(key, "clover"), int(size * .46), c, 1.6)}</div>')
    return ph


# ---------------------------------------------------------------- 홈 히어로: 낚아서 넘기기 (12/14 인형뽑기 → 낚시)
FISH_CSS = """
<style>
.fs-wrap { position: relative; border-radius: 12px; overflow: hidden; background: #F4F7F5; border: 1px solid #E4E7E5; }
.fs-wrap svg { display:block; width:100%; height:auto; }
.fs-wrap text { font-family: "Pretendard Variable", Pretendard, sans-serif; }
.fs-rod { transform-origin: 268px 250px; animation: fsRod 8s ease-in-out infinite; }
@keyframes fsRod { 0%,50% { transform: rotate(0deg) } 56% { transform: rotate(25deg) } 62% { transform: rotate(20deg) } 80% { transform: rotate(8deg) } 90%,100% { transform: rotate(0deg) } }
.fs-line { stroke-dasharray: 110 110; animation: fsLine 8s ease-in-out infinite; }
@keyframes fsLine { 0%,8% { stroke-dashoffset: 110; opacity: 1 } 25%,30% { stroke-dashoffset: 8; opacity: 1 }
  48%,50% { stroke-dashoffset: 98; opacity: 1 } 51%,95% { stroke-dashoffset: 110; opacity: 0 } 96%,100% { stroke-dashoffset: 110; opacity: 1 } }
.fs-catch { animation: fsCatch 8s ease-in-out infinite; }
@keyframes fsCatch { 0% { transform: translate(196px,269px); opacity: 1 } 12% { transform: translate(196px,271px) }
  25% { transform: translate(196px,269px) } 30% { transform: translate(196px,264px) }
  48%,50% { transform: translate(196px,177px) } 56% { transform: translate(245px,154px) scale(1) } 63% { transform: translate(335px,112px) scale(.9) }
  70% { transform: translate(425px,170px) scale(.72) } 76% { transform: translate(470px,232px) scale(.5); opacity: 1 } 79% { transform: translate(470px,232px) scale(.4); opacity: 0 }
  81%,92% { transform: translate(196px,269px); opacity: 0 } 100% { transform: translate(196px,269px); opacity: 1 } }
.fs-bob { animation: fsBob 3.2s ease-in-out infinite alternate; }
.fs-bob2 { animation: fsBob 2.7s ease-in-out infinite alternate-reverse; }
@keyframes fsBob { from { transform: translateY(0) } to { transform: translateY(3px) } }
.fs-ripple { transform-origin: 196px 287px; opacity: 0; animation: fsRip 8s ease-out infinite; }
@keyframes fsRip { 0%,26% { opacity: 0; transform: scale(.4) } 30% { opacity: .9; transform: scale(.8) } 42%,100% { opacity: 0; transform: scale(1.5) } }
.fs-lean { transform-origin: 292px 318px; animation: fsLean 8s ease-in-out infinite; }
@keyframes fsLean { 0%,48% { transform: rotate(0deg) } 55% { transform: rotate(-3deg) } 64%,80% { transform: rotate(4deg) } 90%,100% { transform: rotate(0deg) } }
.fs-new { opacity: 0; animation: fsNew 8s ease-in-out infinite; }
@keyframes fsNew { 0%,78% { opacity: 0; transform: translateY(6px) } 82%,94% { opacity: 1; transform: translateY(0) } 98%,100% { opacity: 0 } }
@media (prefers-reduced-motion: reduce) { .fs-wrap * { animation: none !important; } }
</style>
"""


def _ui_card(x: float, y: float, key: str, label: str) -> str:
    """연못에 떠 있는 체험 카드: 실제 앱 카드처럼 흰 바탕 · 얇은 테두리 · 역할 색 점 · 회색 줄."""
    c = ui.ROLE_COLORS[key]
    return (f'<rect x="{x}" y="{y + 2}" width="80" height="34" rx="6" fill="#16231C" opacity=".06"/>'
            f'<rect x="{x}" y="{y}" width="80" height="34" rx="6" fill="#fff" stroke="#DCE2DF"/>'
            f'<circle cx="{x + 12}" cy="{y + 12}" r="4" fill="{c}"/>'
            f'<text x="{x + 21}" y="{y + 16}" font-size="10.5" font-weight="700" fill="#1F2723">{label}</text>'
            f'<rect x="{x + 9}" y="{y + 23}" width="52" height="4" rx="2" fill="#E6EAE8"/>')


def fishing_scene() -> str:
    """홈 히어로 그림: 체험관(연못)에서 활용법 카드를 낚아 올려 내 노트북(내 AI)으로 넘긴다."""
    G = ui.TOKENS["primary"]
    tutor = ui.ROLE_COLORS["tutor"]
    waves = "".join(f'<path d="M{x} {y} q7 -4 14 0 t14 0" stroke="#C8DCD5" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
                    for x, y in ((128, 356), (214, 344), (230, 300), (120, 236), (214, 240)))
    catch = (f'<g class="fs-catch"><g transform="translate(-40,-17)">{_ui_card(0, 0, "tutor", "Tutor")}</g>'
             f'<circle cx="0" cy="-17" r="2.4" fill="#4B5650"/></g>')
    screen = (
        '<rect x="388" y="178" width="144" height="94" rx="3" fill="#fff"/>'
        '<rect x="388" y="178" width="34" height="94" fill="#F2F4F3"/>'
        '<rect x="394" y="188" width="22" height="4" rx="2" fill="#D5DBD8"/><rect x="394" y="198" width="18" height="4" rx="2" fill="#E1E6E3"/>'
        '<rect x="394" y="208" width="20" height="4" rx="2" fill="#E1E6E3"/>'
        '<text x="430" y="193" font-size="8.5" font-weight="700" fill="#1F2723">내 AI</text>'
        '<rect x="430" y="202" width="62" height="12" rx="5" fill="#EEF1EF"/>'
        f'<rect x="470" y="219" width="54" height="12" rx="5" fill="{G}" opacity=".85"/>'
        f'<g class="fs-new"><rect x="430" y="238" width="94" height="26" rx="5" fill="#fff" stroke="{tutor}" stroke-width="1.2"/>'
        f'<circle cx="440" cy="251" r="3.4" fill="{tutor}"/>'
        '<text x="448" y="249" font-size="8" font-weight="700" fill="#1F2723">Tutor 프롬프트</text>'
        '<text x="448" y="259" font-size="7" fill="#6B756F">내 AI에 담김</text>'
        f'<circle cx="514" cy="251" r="5.5" fill="{tutor}"/>'
        '<path d="M511.4 251 l1.8 1.8 l3.2 -3.6" stroke="#fff" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    html = f'''<div class="fs-wrap"><svg viewBox="0 92 560 312" role="img"
      aria-label="체험관 연못에서 AI 활용법 카드를 낚아 올려 내 노트북의 AI로 넘기는 그림">
    <rect x="20" y="222" width="232" height="146" rx="14" fill="#E3EEEA"/>
    {waves}
    <g class="fs-bob">{_ui_card(34, 236, "advisor", "Advisor")}</g>
    <g class="fs-bob2">{_ui_card(34, 280, "librarian", "Librarian")}</g>
    <g class="fs-bob">{_ui_card(34, 324, "examiner", "Examiner")}</g>
    <g class="fs-bob2">{_ui_card(132, 312, "roommate", "Roommate")}</g>
    <ellipse class="fs-ripple" cx="196" cy="287" rx="40" ry="7" fill="none" stroke="#9CC4B6" stroke-width="1.6"/>
    <rect x="246" y="318" width="96" height="8" rx="2" fill="#B99D80"/>
    <rect x="258" y="326" width="5" height="34" fill="#A1866B"/><rect x="326" y="326" width="5" height="34" fill="#A1866B"/>
    <g class="fs-lean">
      <path d="M287 272 L285 317 M299 272 L301 317" stroke="#2C3A33" stroke-width="8" stroke-linecap="round" fill="none"/>
      <path d="M281 316 h10 M297 316 h10" stroke="#1C2420" stroke-width="5" stroke-linecap="round"/>
      <path d="M280 228 q13 -8 26 0 l2 46 h-30 z" fill="#2F5D48"/>
      <rect x="289" y="214" width="8" height="10" rx="3" fill="#D9A57F"/>
      <circle cx="293" cy="204" r="11" fill="#E3B08A"/>
      <path d="M282 203 a11 11 0 0 1 22 -2 q-6 -5 -12 -2 q-6 -3 -10 4z" fill="#2A211C"/>
      <path d="M284 234 Q274 242 268 250" stroke="#2F5D48" stroke-width="7" stroke-linecap="round" fill="none"/>
      <circle cx="268" cy="250" r="3.6" fill="#E3B08A"/>
    </g>
    <g class="fs-rod">
      <path d="M268 250 L196 150" stroke="#3B3129" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <circle cx="262" cy="242" r="4" fill="#4B5650"/>
    </g>
    <line class="fs-line" x1="196" y1="150" x2="196" y2="252" stroke="#6B756F" stroke-width="1.2"/>
    {catch}
    <rect x="380" y="170" width="160" height="110" rx="7" fill="#1F2723"/>
    {screen}
    <path d="M366 280 H554 L546 292 H374 Z" fill="#CBD1CE"/>
    <rect x="446" y="280" width="28" height="3" rx="1.5" fill="#B3BAB6"/>
    <text x="136" y="390" text-anchor="middle" font-size="12" font-weight="600" fill="#6B756F">체험관</text>
    <text x="460" y="314" text-anchor="middle" font-size="12" font-weight="600" fill="#6B756F">내 노트북 · 내 AI</text>
    </svg></div>'''
    return FISH_CSS + re.sub(r"\n\s*", " ", html)
