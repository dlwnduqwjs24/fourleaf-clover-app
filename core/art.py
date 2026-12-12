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
.claw-wrap { position: relative; border-radius: 28px; overflow: hidden; background:
  radial-gradient(circle at 1px 1px, rgba(19,62,45,.10) 1px, transparent 0) 0 0 / 18px 18px, #E9F0E8; }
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


def character(key: str, size: int = 120, mark: bool = True) -> str:
    """교수진 캐릭터: static/characters/<key>.png 가 있으면 그 그림, 없으면 역할 색 배지(자리 표시 + <디자인> 표시)."""
    f = _char_file(key)
    if f:
        return (f'<img src="app/static/characters/{f}" alt="" width="{size}" height="{size}" '
                f'style="width:{size}px;height:{size}px;object-fit:contain;display:block">')
    c = ui.ROLE_COLORS.get(key, ui.TOKENS["primary"])
    ph = (f'<div style="width:{size}px;height:{size}px;border-radius:{size // 3}px;background:{c}1A;display:flex;'
          f'align-items:center;justify-content:center">{ui.icon(ui.ROLE_ICON.get(key, "clover"), int(size * .46), c, 1.6)}</div>')
    return ui.dz(ph, "캐릭터", f"static/characters/{key}.png · 정사각 투명 PNG 512px · 넣으면 자동으로 바뀜",
                 inline=True) if mark else ph
