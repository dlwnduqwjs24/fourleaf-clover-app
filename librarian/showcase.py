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
.scn .stage {{ height:210px; display:flex; align-items:center; justify-content:center; position:relative; overflow:hidden; }}
.scn .cap {{ padding:12px 14px 14px; border-top:1px solid {T['border']}; word-break: keep-all; }}
.scn .cap b {{ display:block; font-size:.95rem; color:{T['text']}; }}
.scn .cap span {{ font-size:.82rem; color:{T['muted']}; line-height:1.5; }}
.scn .cap em {{ font-style:normal; font-size:.72rem; font-weight:800; color:{P}; letter-spacing:.03em; }}
/* 휴대폰 잠금 화면 */
.phone {{ width:132px; height:250px; border-radius:22px; background:#11161A; padding:6px; margin-top:44px; box-shadow:0 10px 24px -12px rgba(0,0,0,.45); }}
.phone .sc {{ height:100%; border-radius:17px; background:#2C3A4A; position:relative; overflow:hidden; color:#fff; text-align:center; }}
.phone .tm {{ font-size:2rem; font-weight:300; margin-top:16px; letter-spacing:-.02em; }}
.phone .dt {{ font-size:.55rem; opacity:.8; }}
.phone .np {{ position:absolute; left:6px; right:6px; top:84px; background:rgba(255,255,255,.16); border-radius:10px; padding:7px; text-align:left; }}
.phone .np .a {{ display:flex; gap:6px; align-items:center; }}
.phone .np .art {{ width:22px; height:22px; border-radius:5px; background:{P}; flex:0 0 auto; }}
.phone .np b {{ display:block; font-size:.5rem; line-height:1.25; }}
.phone .np small {{ font-size:.44rem; opacity:.75; }}
.phone .np .bar {{ height:2px; background:rgba(255,255,255,.3); border-radius:2px; margin:6px 0 3px; }}
.phone .np .bar i {{ display:block; width:34%; height:100%; background:#fff; border-radius:2px; }}
.phone .np .ctl {{ display:flex; justify-content:center; margin-top:3px; }}
.phone .np .ctl .pp {{ width:7px; height:8px; border-left:2px solid #fff; border-right:2px solid #fff; }}
.sk {{ position:absolute; font-size:.62rem; font-weight:700; color:#6B5A4C; background:#fff; border:1px solid #EADFD3; border-radius:6px; padding:3px 7px; }}
/* 차 화면 */
.car {{ position:relative; z-index:1; width:86%; height:128px; margin-top:-30px; border-radius:12px; background:#151A1E; padding:7px; box-shadow:0 10px 24px -12px rgba(0,0,0,.5); display:grid; grid-template-columns: 1fr 1.1fr; gap:6px; }}
.car .map {{ border-radius:7px; background:#26303A; position:relative; overflow:hidden; }}
.car .map i {{ position:absolute; background:#3A4652; }}
.car .map b {{ position:absolute; width:9px; height:9px; border-radius:50%; background:#4C9AFF; left:45%; top:55%; box-shadow:0 0 0 4px rgba(76,154,255,.25); }}
.car .np {{ border-radius:7px; background:#1E252B; color:#fff; padding:9px; display:flex; flex-direction:column; justify-content:space-between; }}
.car .np .art {{ width:30px; height:30px; border-radius:6px; background:{P}; }}
.car .np b {{ font-size:.58rem; line-height:1.3; }}
.car .np small {{ font-size:.5rem; opacity:.7; }}
.car .np .bar {{ height:2px; background:rgba(255,255,255,.25); border-radius:2px; }}
.car .np .bar i {{ display:block; width:58%; height:100%; background:#fff; }}
.wheel {{ position:absolute; z-index:2; bottom:-128px; width:210px; height:210px; border-radius:50%; border:16px solid #2B3136; }}
/* 영어 대화 */
.en {{ width:88%; display:flex; flex-direction:column; gap:6px; }}
.en .l {{ display:flex; gap:7px; align-items:flex-start; }}
.en .l .sp {{ width:20px; height:20px; border-radius:50%; flex:0 0 auto; font-size:.55rem; font-weight:800; color:#fff; display:flex; align-items:center; justify-content:center; }}
.en .l .bb {{ background:#F5F6F5; border-radius:4px 10px 10px 10px; padding:6px 9px; font-size:.68rem; line-height:1.4; color:#1F2723; }}
.en .l .bb small {{ display:block; color:#8A938E; font-size:.58rem; margin-top:2px; }}
@media (max-width: 900px) {{ .lsc-flow {{ grid-template-columns: 1fr; }} .lsc-ar {{ transform:rotate(90deg); }} .lsc-scenes {{ grid-template-columns: 1fr; }} }}
</style>
"""


def _wave(n: int = 16) -> str:
    hs = [6, 12, 18, 10, 22, 14, 8, 16, 20, 11, 7, 15, 19, 9, 13, 6][:n]
    return '<div class="wv">' + "".join(f'<i style="height:{h}px"></i>' for h in hs) + '</div>'


def html() -> str:
    lec = "".join(f'<i style="top:{8 + k * 7}px;width:{[70, 50, 60, 40][k]}%"></i>' for k in range(4))
    pdf = "".join(f'<i style="top:{6 + k * 5}px"></i>' for k in range(5))
    sources = (
        '<div class="lsc-col-h">이런 자료를 넣으면</div>'
        f'<div class="src"><span class="th yt"><em>48:12</em></span><span class="tx"><b>금리는 어떻게 내 통장을 움직일까</b>'
        '<small>유튜브 · 경제 다큐</small></span></div>'
        f'<div class="src"><span class="th lec">{lec}</span><span class="tx"><b>거시경제학 7주차 · 통화정책</b>'
        '<small>수업 녹화 · 1시간 14분</small></span></div>'
        '<div class="src"><span class="th book"><b></b></span><span class="tx"><b>돈의 흐름으로 읽는 금리</b>'
        '<small>책 · 312쪽</small></span></div>'
        f'<div class="src"><span class="th pdf">{pdf}<span>PDF</span></span><span class="tx"><b>4장 통화정책과 금리.pdf</b>'
        '<small>교재 · 38쪽</small></span></div>')
    notebook = (
        '<div class="lsc-col-h">노트북 하나에 모아서</div>'
        '<div class="nb"><div class="nb-top"><i></i><i></i><i></i><span>Gemini Notebook · 금리가 오르면 내 주식은?</span></div>'
        '<div class="nb-b"><div class="nb-s"><div class="h">소스 4개</div>'
        + "".join(f'<div class="r"><b></b>{t}</div>' for t in ["경제 다큐 영상", "7주차 강의 녹화", "돈의 흐름으로 읽는 금리", "4장 통화정책.pdf"])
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

    morning = (
        '<div class="stage" style="background:#F6EFE8">'
        '<span class="sk" style="left:12px;top:14px">스킨케어 중</span><span class="sk" style="right:12px;top:40px">옷 고르는 중</span>'
        '<div class="phone"><div class="sc"><div class="tm">7:40</div><div class="dt">12월 16일 화요일</div>'
        '<div class="np"><div class="a"><span class="art"></span><span><b>금리가 오르면 내 주식은?</b><small>심층 토론 · 4:12</small></span></div>'
        '<div class="bar"><i></i></div><div class="ctl"><i class="pp"></i></div></div></div></div></div>'
        '<div class="cap"><em>아침 준비 15분</em><b>스킨케어하고 옷 고르면서</b>'
        '<span>손이 바쁜 시간엔 귀로. 어제 배운 개념을 진행자 두 명의 대화로 다시 들어요.</span></div>')
    roads = ('<i style="left:0;right:0;top:44%;height:7px"></i><i style="left:36%;width:7px;top:0;bottom:0"></i>'
             '<i style="left:62%;width:5px;top:0;height:50%"></i>')
    drive = (
        '<div class="stage" style="background:#E9EDF0">'
        f'<div class="car"><div class="map">{roads}<b></b></div><div class="np"><span class="art"></span>'
        '<span><b>금리가 오르면 내 주식은?</b><br><small>심층 토론 · 7:05 / 12:30</small></span><div class="bar"><i></i></div></div></div>'
        '<div class="wheel"></div></div>'
        '<div class="cap"><em>출근길 운전 중</em><b>눈은 도로에, 귀로 복습</b>'
        '<span>화면을 볼 수 없는 시간에도 공부가 이어져요. 운전 중에는 조작하지 말고 틀어 두기만 해요.</span></div>')
    english = (
        '<div class="stage" style="background:#F3F1FB"><div class="en">'
        f'<div class="l"><span class="sp" style="background:{P}">A</span><span class="bb">So when the central bank raises rates, '
        'why do stocks feel it right away?<small>중앙은행이 금리를 올리면, 주식은 왜 바로 반응할까요?</small></span></div>'
        '<div class="l"><span class="sp" style="background:#0F766E">B</span><span class="bb">Because future profits are worth less today.'
        '<small>미래의 이익이 지금 가치로는 줄어들기 때문이죠.</small></span></div>'
        f'<div class="l"><span class="sp" style="background:{P}">A</span><span class="bb">Right — and safe deposits suddenly look better.'
        '<small>맞아요, 안전한 예금이 갑자기 더 좋아 보이고요.</small></span></div>'
        '</div></div>'
        '<div class="cap"><em>영어로 듣기</em><b>같은 자료로 영어 대화 팟캐스트</b>'
        '<span>전공 개념과 영어 듣기를 한 번에. 진행자 둘이 주고받는 대화라 회화 표현도 같이 익어요.</span></div>')
    scenes = (f'<div class="lsc-scenes"><div class="scn">{morning}</div><div class="scn">{drive}</div>'
              f'<div class="scn">{english}</div></div>')
    head = ('<div class="lsc-k">이렇게 공부가 바뀌어요</div>'
            '<div class="lsc-h">긴 자료는 넣기만 하고, 공부는 생활 속에서</div>'
            '<p class="lsc-l">유튜브·강의·책·교재를 노트북 하나에 넣으면, 들으면서·보면서 공부하는 학습자료로 바뀌어요.</p>')
    tail = ('<div class="lsc-k">생활 속에서는 이렇게</div>'
            '<div class="lsc-h">책상 앞이 아니어도 공부가 이어져요</div>'
            '<p class="lsc-l">팟캐스트로 만들어 두면, 손이 바쁘거나 화면을 못 보는 시간이 복습 시간이 돼요.</p>')
    return CSS + re.sub(r"\n\s*", " ", head + flow + tail + scenes)


def render() -> None:
    st.markdown(ui.dz(html(), "Librarian 소개 그림", "소스 → 노트북 → 학습자료 → 생활 장면 · 실제 화면 조각으로 1차 완성"),
                unsafe_allow_html=True)
