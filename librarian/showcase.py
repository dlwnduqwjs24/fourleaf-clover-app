"""Librarian 소개: 큰 자료(유튜브·강의·책·교재 PDF) → 학습자료(팟캐스트·마인드맵·인포그래픽) → 생활 속 공부 장면.

12/14 주엽 요청: '소스를 넣고 학습자료로 만들어서 유용하게 학습하는 모습'을 보여 주는 게 중요.
그림은 모두 실제 화면 조각처럼 HTML/CSS로 그렸다(제목·채널은 지어낸 예시)."""
from __future__ import annotations

import re

import streamlit as st

from core import ui

T = ui.TOKENS
P = ui.ROLE_COLORS["librarian"]
I = ui.icon

CSS = f"""
<style>
.lsc-k {{ display:flex; align-items:center; gap:9px; font-size:.8rem; font-weight:800; color:{P}; letter-spacing:.04em; margin:26px 0 6px; }}
.lsc-k::before {{ content:""; width:18px; height:2px; background:{P}; }}
.lsc-h {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.55rem; font-weight:700; letter-spacing:-0.02em; color:{T['text']}; margin:0 0 4px; word-break: keep-all; }}
.lsc-l {{ color:{T['muted']}; margin:0 0 16px; word-break: keep-all; }}
.lsc-flow {{ display:grid; grid-template-columns: 1fr 34px 1.05fr 34px 1fr; align-items:center; gap:0; margin-bottom:26px; }}
.lsc-ar {{ text-align:center; color:#A3ACA7; font-size:1.3rem; }}
.lsc-col-h {{ font-size:.74rem; font-weight:800; color:{T['muted']}; letter-spacing:.03em; margin:0 0 6px 2px; }}
/* 소스 */
.src {{ display:flex; gap:10px; align-items:center; background:#fff; border:1px solid {T['border']}; border-radius:8px; padding:8px; margin-bottom:6px; }}
.src .th {{ width:64px; height:40px; border-radius:5px; flex:0 0 auto; position:relative; overflow:hidden; }}
.src .th.yt {{ background:#2B2B2B; }}
.src .th.yt::after {{ content:""; position:absolute; left:26px; top:13px; border-left:12px solid #fff; border-top:7px solid transparent; border-bottom:7px solid transparent; }}
.src .th em {{ position:absolute; right:3px; bottom:3px; font-style:normal; font-size:.55rem; color:#fff; background:rgba(0,0,0,.75); border-radius:2px; padding:0 3px; }}
.src .th.lec {{ background:#F6F7F6; border:1px solid #E4E7E5; }}
.src .th.lec i {{ position:absolute; left:6px; right:6px; height:3px; background:#D5DAD7; border-radius:2px; }}
.src .th.book {{ width:30px; height:42px; margin:0 17px; background:#7A3E2B; border-radius:2px 4px 4px 2px; box-shadow: inset 3px 0 0 rgba(0,0,0,.25); }}
.src .th.book b {{ position:absolute; left:6px; right:4px; top:7px; height:3px; background:#E9D8B4; }}
.src .th.pdf {{ width:32px; height:42px; margin:0 16px; background:#fff; border:1px solid #E4E7E5; border-radius:3px; }}
.src .th.pdf span {{ position:absolute; left:3px; bottom:4px; font-size:.48rem; font-weight:800; color:#fff; background:#D9483B; border-radius:2px; padding:0 3px; }}
.src .th.pdf i {{ position:absolute; left:5px; right:5px; height:2px; background:#E1E6E3; }}
.src .tx {{ min-width:0; line-height:1.3; }}
.src .tx b {{ display:block; font-size:.76rem; color:#1F2723; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.src .tx small {{ font-size:.66rem; color:#8A938E; }}
/* 노트북 */
.nb {{ background:#fff; border:1px solid #DADFDC; border-radius:10px; overflow:hidden; }}
.nb-top {{ display:flex; align-items:center; gap:5px; height:28px; padding:0 10px; background:#F4F6F5; border-bottom:1px solid #E4E7E5; font-size:.66rem; color:#7A847F; font-weight:600; }}
.nb-top i {{ width:7px; height:7px; border-radius:50%; background:#D5DAD7; }}
.nb-top span {{ margin-left:6px; }}
.nb-b {{ display:grid; grid-template-columns: 1fr 1fr; }}
.nb-s {{ padding:10px; border-right:1px solid #EEF0EF; }}
.nb-s .h, .nb-st .h {{ font-size:.66rem; font-weight:800; color:#6B756F; margin-bottom:6px; }}
.nb-s div.r {{ display:flex; gap:6px; align-items:center; font-size:.66rem; color:#2B3530; padding:3px 0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.nb-s div.r b {{ width:10px; height:10px; border-radius:3px; background:{P}; flex:0 0 auto; position:relative; }}
.nb-s div.r b::after {{ content:""; position:absolute; left:3px; top:1px; width:3px; height:5px; border:solid #fff; border-width:0 1.5px 1.5px 0; transform:rotate(45deg); }}
.nb-st {{ padding:10px; }}
.nb-st div.r {{ display:flex; gap:6px; align-items:center; font-size:.66rem; font-weight:700; color:#2B3530; border:1px solid #E4E7E5; border-radius:6px; padding:5px 7px; margin-bottom:5px; }}
.nb-st div.r.on {{ border-color:{P}; color:{P}; background:{P}0D; }}
/* 학습자료 */
.mt {{ background:#fff; border:1px solid {T['border']}; border-radius:8px; padding:9px 10px; margin-bottom:6px; display:flex; gap:10px; align-items:center; }}
.mt .vis {{ width:64px; height:40px; border-radius:6px; background:#F5F3FF; flex:0 0 auto; display:flex; align-items:center; justify-content:center; }}
.mt .tx b {{ display:block; font-size:.8rem; color:#1F2723; }}
.mt .tx small {{ font-size:.68rem; color:#8A938E; }}
.wv {{ display:flex; gap:2px; align-items:center; height:24px; }}
.wv i {{ width:3px; border-radius:2px; background:{P}; }}
/* 생활 장면 */
.lsc-scenes {{ display:grid; grid-template-columns: repeat(3, 1fr); gap:14px; margin-bottom:8px; }}
.scn {{ border:1px solid {T['border']}; border-radius:12px; overflow:hidden; background:#fff; display:flex; flex-direction:column; }}
.scn .stage {{ height:232px; display:flex; align-items:center; justify-content:center; position:relative; overflow:hidden; }}
.scn .cap {{ padding:12px 14px 14px; border-top:1px solid {T['border']}; word-break: keep-all; }}
.scn .cap b {{ display:block; font-size:.95rem; color:{T['text']}; }}
.scn .cap span {{ font-size:.82rem; color:{T['muted']}; line-height:1.5; }}
.scn .cap em {{ font-style:normal; font-size:.72rem; font-weight:800; color:{P}; letter-spacing:.03em; }}
@media (max-width: 900px) {{ .lsc-flow {{ grid-template-columns: 1fr; }} .lsc-ar {{ transform:rotate(90deg); }} .lsc-scenes {{ grid-template-columns: 1fr; }} }}
</style>
"""


def _wave(n: int = 16) -> str:
    hs = [6, 12, 18, 10, 22, 14, 8, 16, 20, 11, 7, 15, 19, 9, 13, 6][:n]
    return '<div class="wv">' + "".join(f'<i style="height:{h}px"></i>' for h in hs) + '</div>'


# ---------------------------------------------------------------- 생활 장면 3개 (12/14 다시 그림)
import math as _m

SCENE_CSS = """
<style>
.scn svg { display:block; width:100%; height:100%; }
@keyframes lsc-ride { %RIDE% }
.lsc-word { animation: lsc-ride 6.3s linear infinite; }
@keyframes lsc-pulse { 0%,100% { opacity:.15; } 40% { opacity:.9; } }
.lsc-arc { animation: lsc-pulse 1.6s ease-in-out infinite; }
@keyframes lsc-eq { 0%,100% { transform: scaleY(.35); } 50% { transform: scaleY(1); } }
.lsc-eq rect { transform-box: fill-box; transform-origin: 50% 100%; animation: lsc-eq .9s ease-in-out infinite; }
@keyframes lsc-lane { to { stroke-dashoffset: -28; } }
.lsc-lane { animation: lsc-lane .7s linear infinite; }
@keyframes lsc-tree-l { 0% { transform: translate(0,0) scale(.55); opacity:0; } 15% { opacity:1; } 100% { transform: translate(-82px,40px) scale(1.25); opacity:1; } }
@keyframes lsc-tree-r { 0% { transform: translate(0,0) scale(.55); opacity:0; } 15% { opacity:1; } 100% { transform: translate(88px,40px) scale(1.25); opacity:1; } }
.lsc-tree { transform-box: fill-box; transform-origin: 50% 100%; animation: lsc-tree-l 2.8s linear infinite; }
.lsc-tree.r { animation-name: lsc-tree-r; }
/* 대화형 팟캐스트 화면 */
.lv { width:92%; background:#fff; border:1px solid #E2DDF3; border-radius:10px; box-shadow:0 10px 24px -16px rgba(60,40,120,.35);
  padding:9px 10px 8px; font-size:.66rem; color:#1F2723; }
.lv-top { display:flex; align-items:center; gap:6px; border-bottom:1px solid #EEEBF7; padding-bottom:6px; }
.lv-top .live { background:#E5484D; color:#fff; font-weight:800; font-size:.55rem; border-radius:4px; padding:1px 5px; letter-spacing:.04em; }
.lv-top b { font-size:.68rem; flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.lv-top span.m { font-size:.56rem; color:#8A8F99; }
.lv-ln { display:flex; gap:6px; align-items:flex-start; margin-top:6px; }
.lv-ln .av { width:18px; height:18px; border-radius:50%; flex:0 0 auto; color:#fff; font-weight:800; font-size:.52rem;
  display:flex; align-items:center; justify-content:center; }
.lv-ln .bb { background:#F5F4FA; border-radius:3px 9px 9px 9px; padding:5px 8px; line-height:1.35; }
.lv-ln .bb small { display:block; color:#878C96; font-size:.55rem; margin-top:1px; }
.lv-ln.me { flex-direction:row-reverse; }
.lv-ln.me .bb { background:#133E2D; color:#fff; border-radius:9px 3px 9px 9px; }
.lv-ln.me .bb small { color:#BFD3C8; }
.lv-ln.me .av { background:#133E2D; }
.lv-ln .tag { font-size:.5rem; font-weight:800; color:#16946A; letter-spacing:.03em; display:block; margin-bottom:1px; }
.lv-bot { display:flex; align-items:center; gap:7px; margin-top:7px; padding-top:6px; border-top:1px solid #EEEBF7; }
.lv-mic { width:22px; height:22px; flex:0 0 auto; border-radius:50%; background:#133E2D; display:flex; align-items:center; justify-content:center;
  box-shadow:0 0 0 0 rgba(19,62,45,.4); animation: lsc-mic 2s ease-out infinite; }
@keyframes lsc-mic { 0% { box-shadow:0 0 0 0 rgba(19,62,45,.35); } 100% { box-shadow:0 0 0 9px rgba(19,62,45,0); } }
.lv-bot .tx { font-size:.58rem; color:#5E6A64; flex:1; }
.lv-bot .join { font-size:.56rem; font-weight:800; color:#133E2D; border:1px solid #133E2D; border-radius:5px; padding:1px 6px; }
@keyframes lsc-q { 0%,12% { opacity:0; transform:translateY(4px); } 18%,92% { opacity:1; transform:none; } 100% { opacity:0; } }
@keyframes lsc-a { 0%,34% { opacity:0; transform:translateY(4px); } 40%,92% { opacity:1; transform:none; } 100% { opacity:0; } }
@keyframes lsc-dots { 0%,18% { opacity:0; } 22%,34% { opacity:1; } 38%,100% { opacity:0; } }
.lv-q { animation: lsc-q 11s ease-out infinite; }
.lv-a { animation: lsc-a 11s ease-out infinite; }
.lv-dots { animation: lsc-dots 11s linear infinite; position:absolute; left:24px; font-size:.7rem; color:#7C3AED; letter-spacing:2px; }
@media (prefers-reduced-motion: reduce) { .lsc-word, .lsc-arc, .lsc-eq rect, .lsc-lane, .lsc-tree, .lv-q, .lv-a, .lv-mic { animation:none !important; } .lv-dots { display:none; } }
</style>
"""

# 휴대폰(스피커) → 귀: 소리 물결을 따라 단어가 흘러 들어가는 길
_W0, _W1 = (236, 150), (157, 113)


def _wave_pt(t: float) -> tuple[float, float]:
    x = _W0[0] + (_W1[0] - _W0[0]) * t
    y = _W0[1] + (_W1[1] - _W0[1]) * t + 7 * _m.sin(t * 2 * _m.pi * 1.5) * (1 - .4 * t)
    return x, y


def _ride_frames() -> str:
    out = []
    for i in range(11):
        t = min(i / 9, 1)
        x, y = _wave_pt(t)
        op = {0: 0, 8: .6, 9: 0, 10: 0}.get(i, 1)
        out.append(f"{i * 10}% {{ transform: translate({x:.1f}px,{y:.1f}px) scale({1 - .55 * t:.2f}); opacity:{op}; }}")
    return " ".join(out)


SCENE_CSS = SCENE_CSS.replace("%RIDE%", _ride_frames())


def _morning_svg() -> str:
    wave = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in (_wave_pt(k / 40) for k in range(41)))
    words = ["기준금리", "레버리지", "주가 하락"]
    pills = ""
    for k, w in enumerate(words):
        wd = 12 + 9.2 * len(w.replace(" ", "")) + (3 if " " in w else 0)
        pills += (f'<g class="lsc-word" style="animation-delay:{-2.1 * k:.1f}s" opacity="0">'
                  f'<rect x="{-wd / 2:.1f}" y="-8" width="{wd:.1f}" height="16" rx="8" fill="#fff" stroke="#C9B8F5"/>'
                  f'<text x="0" y="3.4" text-anchor="middle" font-size="9" font-weight="700" fill="{P}">{w}</text></g>')
    arcs = "".join(f'<path class="lsc-arc" style="animation-delay:{.25 * k}s" d="M{238 - 7 * k} {136 - 5 * k} q{-7 - 2 * k} {14 + 5 * k} 0 {28 + 10 * k}" '
                   f'fill="none" stroke="{P}" stroke-width="2" stroke-linecap="round"/>' for k in range(3))
    return f'''<svg viewBox="0 0 340 232" preserveAspectRatio="xMidYMid slice" role="img" aria-label="스킨케어를 하면서 옆에 둔 휴대폰 팟캐스트를 듣는 모습">
<rect width="340" height="232" fill="#F5EEE7"/>
<rect x="0" y="0" width="340" height="6" fill="#EFE5DA"/>
<g opacity=".55" stroke="#E9DED2" stroke-width="1"><line x1="0" y1="60" x2="340" y2="60"/><line x1="0" y1="120" x2="340" y2="120"/>
<line x1="200" y1="0" x2="200" y2="60"/><line x1="290" y1="60" x2="290" y2="120"/><line x1="240" y1="120" x2="240" y2="184"/></g>
<rect x="12" y="20" width="74" height="132" rx="37" fill="#DDEBEE" stroke="#CDB9A6" stroke-width="5"/>
<path d="M32 52 L56 34 M30 70 L64 44" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".75"/>
<rect x="0" y="182" width="340" height="50" fill="#E9DBCC"/><rect x="0" y="178" width="340" height="7" rx="2" fill="#D8C3AE"/>
<rect x="22" y="146" width="15" height="34" rx="3" fill="#fff" stroke="#D9CABC"/><rect x="26" y="138" width="7" height="9" rx="1.5" fill="#B9A796"/>
<rect x="42" y="160" width="22" height="20" rx="5" fill="#F4D3C8" stroke="#E3BBAE"/><rect x="40" y="156" width="26" height="6" rx="2" fill="#E6B8A8"/>
<path d="M96 232 L100 186 C104 170 120 162 140 160 C160 162 176 170 180 186 L184 232 Z" fill="#FBF8F4" stroke="#E6DCD1"/>
<path d="M126 162 L140 196 L154 162" fill="none" stroke="#E2D6C9" stroke-width="3"/>
<rect x="131" y="138" width="18" height="26" rx="6" fill="#E8B993"/>
<circle cx="140" cy="112" r="30" fill="#F3CDAA"/>
<path d="M111 108 q-7 7 -1 12 q3 2 5 0" fill="#F3CDAA"/>
<path d="M114 98 C114 78 132 70 150 74 C168 78 176 96 172 116 C170 128 165 138 158 144 C158 128 156 112 146 100 C136 94 124 94 114 98 Z" fill="#2F2522"/>
<path d="M116 93 C126 80 148 76 164 86" fill="none" stroke="#F09AA3" stroke-width="7" stroke-linecap="round"/>
<path d="M118 112 q4 3 8 0" fill="none" stroke="#5A403A" stroke-width="1.8" stroke-linecap="round"/>
<path d="M116 104 q5 -2 10 0" fill="none" stroke="#3A2C28" stroke-width="1.6" stroke-linecap="round"/>
<path d="M115 126 q4 2.5 8 0" fill="none" stroke="#C7756E" stroke-width="1.8" stroke-linecap="round"/>
<circle cx="125" cy="121" r="4" fill="#F4A9A0" opacity=".45"/>
<ellipse cx="152" cy="114" rx="6" ry="8.5" fill="#EDB993"/><path d="M153 109 q-3 5 0 10" fill="none" stroke="#C98F6C" stroke-width="1.4"/>
<path d="M108 232 L104 196 C100 178 104 160 116 136" fill="none" stroke="#FBF8F4" stroke-width="17" stroke-linecap="round"/>
<path d="M108 232 L104 196 C100 178 104 160 116 136" fill="none" stroke="#E6DCD1" stroke-width="1" />
<ellipse cx="120" cy="128" rx="8.5" ry="10" fill="#F0C29F"/>
<circle cx="116" cy="121" r="7.5" fill="#fff" stroke="#E7DCD2"/>
<path d="{wave}" fill="none" stroke="#B8A4F0" stroke-width="1.6" stroke-dasharray="3 4" opacity=".9"/>
{arcs}
<path d="M244 186 L298 186 L290 176 L252 176 Z" fill="#CDB8A2"/>
<rect x="246" y="96" width="50" height="86" rx="8" fill="#15191D"/>
<rect x="249.5" y="101" width="43" height="76" rx="5" fill="#263241"/>
<rect x="257" y="109" width="28" height="28" rx="4" fill="{P}"/>
<g class="lsc-eq" fill="#fff"><rect x="263" y="117" width="3" height="12" rx="1"/><rect x="268" y="117" width="3" height="12" rx="1" style="animation-delay:.2s"/>
<rect x="273" y="117" width="3" height="12" rx="1" style="animation-delay:.4s"/><rect x="278" y="117" width="3" height="12" rx="1" style="animation-delay:.1s"/></g>
<text x="271" y="148" text-anchor="middle" font-size="5.6" font-weight="700" fill="#fff">빚으로 만든 돈과</text>
<text x="271" y="155" text-anchor="middle" font-size="5.6" font-weight="700" fill="#fff">주식 시장의 함정</text>
<rect x="255" y="161" width="32" height="1.6" rx=".8" fill="#55606B"/><rect x="255" y="161" width="12" height="1.6" rx=".8" fill="#fff"/>
<rect x="268" y="166" width="2" height="6" fill="#fff"/><rect x="272" y="166" width="2" height="6" fill="#fff"/>
{pills}
</svg>'''


def _drive_svg() -> str:
    trees = ""
    for k, (x, side, c) in enumerate([(150, "", "#5E9C77"), (196, " r", "#6FA884"), (146, "", "#7DB28F"), (200, " r", "#5E9C77")]):
        trees += (f'<g class="lsc-tree{side}" style="animation-delay:{-.7 * k:.1f}s"><rect x="{x - 1}" y="66" width="2" height="6" fill="#7A5A44"/>'
                  f'<circle cx="{x}" cy="62" r="6" fill="{c}"/></g>')
    return f'''<svg viewBox="0 0 340 232" preserveAspectRatio="xMidYMid slice" role="img" aria-label="출근길 운전 중 거치대에 꽂은 휴대폰으로 팟캐스트를 듣는 모습">
<defs><linearGradient id="lsc-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9FCDEB"/><stop offset=".7" stop-color="#E3F0F7"/><stop offset="1" stop-color="#F6EBD9"/></linearGradient>
<clipPath id="lsc-ws"><path d="M26 10 Q170 0 314 10 L334 128 Q170 118 6 128 Z"/></clipPath></defs>
<rect width="340" height="232" fill="#1E2328"/>
<g clip-path="url(#lsc-ws)">
<rect width="340" height="132" fill="url(#lsc-sky)"/>
<circle cx="268" cy="38" r="13" fill="#FFE9B0"/><circle cx="268" cy="38" r="22" fill="#FFE9B0" opacity=".35"/>
<path d="M0 80 Q60 56 120 72 Q170 60 220 70 Q280 54 340 76 L340 132 L0 132 Z" fill="#BCD8C6"/>
<g fill="#A7B8C6"><rect x="40" y="48" width="14" height="30"/><rect x="56" y="40" width="12" height="38"/><rect x="70" y="54" width="16" height="24"/>
<rect x="244" y="52" width="14" height="26"/><rect x="260" y="44" width="11" height="34"/><rect x="273" y="56" width="18" height="22"/></g>
<g fill="#C6D3DD"><rect x="59" y="45" width="3" height="3"/><rect x="59" y="52" width="3" height="3"/><rect x="263" y="50" width="3" height="3"/><rect x="263" y="57" width="3" height="3"/></g>
<path d="M164 72 L176 72 L300 132 L40 132 Z" fill="#6F7882"/>
<path d="M164 72 L40 132 M176 72 L300 132" stroke="#F4F6F7" stroke-width="2"/>
<path class="lsc-lane" d="M170 74 L170 132" stroke="#F7E59A" stroke-width="3" stroke-dasharray="10 18"/>
{trees}
</g>
<path d="M26 10 Q170 0 314 10 L334 128 Q170 118 6 128 Z" fill="none" stroke="#14181B" stroke-width="5"/>
<rect x="150" y="10" width="40" height="13" rx="5" fill="#2A3036"/><rect x="167" y="4" width="6" height="8" fill="#2A3036"/>
<path d="M0 124 Q170 112 340 124 L340 232 L0 232 Z" fill="#2B3137"/><path d="M0 124 Q170 112 340 124" fill="none" stroke="#3D454D" stroke-width="3"/>
<circle cx="118" cy="202" r="70" fill="none" stroke="#121619" stroke-width="13"/>
<path d="M52 212 Q118 194 184 212" fill="none" stroke="#121619" stroke-width="11"/>
<path d="M72 232 L74 200 C78 184 96 176 118 175 C140 176 158 184 162 200 L164 232 Z" fill="#3E5D78"/>
<path d="M96 184 C84 180 72 174 64 168" fill="none" stroke="#3E5D78" stroke-width="13" stroke-linecap="round"/>
<path d="M140 184 C152 180 164 174 172 168" fill="none" stroke="#3E5D78" stroke-width="13" stroke-linecap="round"/>
<ellipse cx="59" cy="166" rx="7.5" ry="8.5" fill="#E7B38D"/><ellipse cx="177" cy="166" rx="7.5" ry="8.5" fill="#E7B38D"/>
<rect x="110" y="160" width="16" height="18" rx="5" fill="#D9A27C"/>
<circle cx="118" cy="144" r="25" fill="#2C2320"/>
<ellipse cx="93" cy="147" rx="4.5" ry="7" fill="#E7B38D"/><ellipse cx="143" cy="147" rx="4.5" ry="7" fill="#E7B38D"/>
<path d="M98 128 C108 118 130 118 140 130" fill="none" stroke="#3A302C" stroke-width="2" opacity=".6"/>
<rect x="208" y="176" width="60" height="16" rx="4" fill="#1A1F23"/>
<g stroke="#2E353C" stroke-width="2"><line x1="212" y1="181" x2="264" y2="181"/><line x1="212" y1="187" x2="264" y2="187"/></g>
<rect x="233" y="162" width="10" height="20" rx="3" fill="#0E1114"/>
<rect x="214" y="92" width="48" height="76" rx="7" fill="#121619"/>
<rect x="217" y="96" width="42" height="68" rx="4.5" fill="#243040"/>
<rect x="210" y="118" width="6" height="24" rx="2" fill="#0E1114"/><rect x="260" y="118" width="6" height="24" rx="2" fill="#0E1114"/>
<rect x="224" y="103" width="28" height="26" rx="4" fill="{P}"/>
<g class="lsc-eq" fill="#fff"><rect x="230" y="110" width="3" height="11" rx="1"/><rect x="235" y="110" width="3" height="11" rx="1" style="animation-delay:.25s"/>
<rect x="240" y="110" width="3" height="11" rx="1" style="animation-delay:.5s"/><rect x="245" y="110" width="3" height="11" rx="1" style="animation-delay:.15s"/></g>
<text x="238" y="138" text-anchor="middle" font-size="5.4" font-weight="700" fill="#fff">빚으로 만든 돈과</text>
<text x="238" y="145" text-anchor="middle" font-size="5.4" font-weight="700" fill="#fff">주식 시장의 함정</text>
<rect x="223" y="150" width="30" height="1.6" rx=".8" fill="#55606B"/><rect x="223" y="150" width="17" height="1.6" rx=".8" fill="#fff"/>
<text x="238" y="160" text-anchor="middle" font-size="4.6" fill="#AFB8C2">7:05 / 23:09</text>
{"".join(f'<path class="lsc-arc" style="animation-delay:{.25 * k}s" d="M{208 - 7 * k} {116 - 5 * k} q{-7 - 2 * k} {14 + 5 * k} 0 {28 + 10 * k}" fill="none" stroke="#C4B5FD" stroke-width="2" stroke-linecap="round"/>' for k in range(3))}
<rect x="270" y="196" width="52" height="16" rx="4" fill="#1A1F23"/><text x="296" y="207" text-anchor="middle" font-size="6.5" fill="#8FE3B5">52 km/h</text>
</svg>'''


def _live_html() -> str:
    mic = I("microphone", 12, "#fff")
    return (
        '<div class="lv"><div class="lv-top"><span class="live">LIVE</span><b>Debt, Money &amp; the Stock Market</b>'
        '<span class="m">대화형 · 영어</span></div>'
        f'<div class="lv-ln"><span class="av" style="background:{P}">A</span><span class="bb">So higher rates make future profits worth less today.'
        '<small>금리가 오르면 미래의 이익이 지금 가치로는 줄어들어요.</small></span></div>'
        '<div class="lv-ln me lv-q"><span class="av">나</span><span class="bb"><span class="tag" style="color:#9FE0BE">말로 끼어들기</span>'
        'Wait, why do growth stocks fall the most?<small>잠깐, 왜 성장주가 제일 많이 떨어져요?</small></span></div>'
        '<div style="position:relative;height:0"><span class="lv-dots">• • •</span></div>'
        '<div class="lv-ln lv-a"><span class="av" style="background:#0F766E">B</span><span class="bb">Great question! Most of their profits are far in the future.'
        '<small>좋은 질문이에요! 성장주는 이익이 먼 미래에 몰려 있거든요.</small></span></div>'
        f'<div class="lv-bot"><span class="lv-mic">{mic}</span><span class="tx">듣다가 궁금하면 말로 바로 질문</span><span class="join">Join</span></div></div>')


def html() -> str:
    lec = "".join(f'<i style="top:{8 + k * 7}px;width:{[70, 50, 60, 40][k]}%"></i>' for k in range(4))
    pdf = "".join(f'<i style="top:{6 + k * 5}px"></i>' for k in range(5))
    sources = (
        '<div class="lsc-col-h">이런 자료를 넣으면</div>'
        f'<div class="src"><span class="th yt"><em>4:40:06</em></span><span class="tx"><b>EBS 다큐프라임 〈자본주의〉 1~5부</b>'
        '<small>유튜브 · EBS 다큐</small></span></div>'
        f'<div class="src"><span class="th yt"><em>1:00:13</em></span><span class="tx"><b>EBS 다큐프라임 2026 〈주식의 시대〉 요약</b>'
        '<small>유튜브 · EBS 다큐</small></span></div>'
        f'<div class="src"><span class="th pdf">{pdf}<span>PDF</span></span><span class="tx"><b>경제학원론 교재</b>'
        '<small>교재 PDF</small></span></div>'
        f'<div class="src"><span class="th lec">{lec}</span><span class="tx"><b>경제학 강의 자료</b>'
        '<small>수업 자료</small></span></div>')
    notebook = (
        '<div class="lsc-col-h">노트북 하나에 모아서</div>'
        '<div class="nb"><div class="nb-top"><i></i><i></i><i></i><span>Gemini Notebook · 빚으로 만든 돈과 주식 시장</span></div>'
        '<div class="nb-b"><div class="nb-s"><div class="h">소스 4개</div>'
        + "".join(f'<div class="r"><b></b>{t}</div>' for t in ["〈자본주의〉 다큐", "〈주식의 시대〉 요약", "경제학원론 PDF", "경제학 강의 자료"])
        + '</div><div class="nb-st"><div class="h">만들기</div>'
        f'<div class="r on">{I("headphones", 13, P)}오디오 개요</div>'
        f'<div class="r">{I("sitemap", 13, "#6B756F")}마인드맵</div>'
        f'<div class="r">{I("photo", 13, "#6B756F")}인포그래픽</div></div></div></div>')
    mm = ('<svg width="52" height="34" viewBox="0 0 52 34"><g stroke="#B9A8F0" stroke-width="1.2">'
          '<line x1="26" y1="17" x2="8" y2="7"/><line x1="26" y1="17" x2="8" y2="27"/><line x1="26" y1="17" x2="44" y2="7"/>'
          f'<line x1="26" y1="17" x2="44" y2="27"/></g><circle cx="26" cy="17" r="5" fill="{P}"/>'
          '<g fill="#fff" stroke="#9F8BE6" stroke-width="1.2"><circle cx="8" cy="7" r="3.2"/><circle cx="8" cy="27" r="3.2"/>'
          '<circle cx="44" cy="7" r="3.2"/><circle cx="44" cy="27" r="3.2"/></g></svg>')
    ig = ('<svg width="44" height="34" viewBox="0 0 44 34"><rect x="2" y="2" width="40" height="7" rx="2" fill="#7C3AED"/>'
          '<rect x="2" y="12" width="12" height="9" rx="2" fill="#DDD6FE"/><rect x="16" y="12" width="12" height="9" rx="2" fill="#C4B5FD"/>'
          '<rect x="30" y="12" width="12" height="9" rx="2" fill="#DDD6FE"/><rect x="2" y="24" width="40" height="8" rx="2" fill="#EDE9FE"/></svg>')
    materials = (
        '<div class="lsc-col-h">듣고·보는 학습자료로</div>'
        f'<div class="mt"><span class="vis">{_wave(12)}</span><span class="tx"><b>팟캐스트</b><small>진행자 두 명의 심층 토론 · 12분</small></span></div>'
        f'<div class="mt"><span class="vis">{mm}</span><span class="tx"><b>마인드맵</b><small>개념 사이 관계를 한눈에</small></span></div>'
        f'<div class="mt"><span class="vis">{ig}</span><span class="tx"><b>인포그래픽</b><small>흐름을 한 장으로</small></span></div>')
    flow = (f'<div class="lsc-flow"><div>{sources}</div><div class="lsc-ar">›</div><div>{notebook}</div>'
            f'<div class="lsc-ar">›</div><div>{materials}</div></div>')

    morning = (f'<div class="stage">{_morning_svg()}</div>'
               '<div class="cap"><em>아침 준비 15분</em><b>스킨케어하면서 귀로 복습</b>'
               '<span>손은 바쁘고 귀는 비어 있는 시간. 옆에 둔 휴대폰에서 어제 배운 개념이 두 진행자의 대화로 흘러 들어와요.</span></div>')
    drive = (f'<div class="stage">{_drive_svg()}</div>'
             '<div class="cap"><em>출근길 운전 중</em><b>거치대에 꽂아 두고 듣기만</b>'
             '<span>눈은 도로에, 귀는 팟캐스트에. 출발 전에 틀어 두고, 운전 중에는 휴대폰을 만지지 않아요.</span></div>')
    english = (f'<div class="stage" style="background:#F4F2FB">{_live_html()}</div>'
               '<div class="cap"><em>대화형 팟캐스트</em><b>영어로 듣다가, 궁금하면 바로 질문</b>'
               '<span>영어 팟캐스트를 듣다가 끼어들어 물으면 진행자가 영어로 바로 답해요. 전공 개념과 회화를 한 번에.</span></div>')
    scenes = (f'<div class="lsc-scenes"><div class="scn">{morning}</div><div class="scn">{drive}</div>'
              f'<div class="scn">{english}</div></div>')
    head = ('<div class="lsc-k">이렇게 공부가 바뀌어요</div>'
            '<div class="lsc-h">긴 자료는 넣기만 하고, 공부는 생활 속에서</div>'
            '<p class="lsc-l">유튜브·강의·책·교재를 노트북 하나에 넣으면, 들으면서·보면서 공부하는 학습자료로 바뀌어요.</p>')
    tail = ('<div class="lsc-k">생활 속에서는 이렇게</div>'
            '<div class="lsc-h">책상 앞이 아니어도 공부가 이어져요</div>'
            '<p class="lsc-l">팟캐스트로 만들어 두면, 손이 바쁘거나 화면을 못 보는 시간이 복습 시간이 돼요.</p>')
    return CSS + SCENE_CSS + re.sub(r"\n\s*", " ", head + flow + tail + scenes)


def render() -> None:
    st.markdown(ui.dz(html(), "Librarian 소개 그림", "소스 → 노트북 → 학습자료 → 생활 장면 · 실제 화면 조각으로 1차 완성"),
                unsafe_allow_html=True)
