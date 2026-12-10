"""앱 개선 설문: 쓰던 화면에서 바로 30초.
data/site.json의 feedback.form_action·entries가 채워져 있으면 구글 폼으로 보내고(응답은 구글 시트에 쌓임),
비어 있거나 보내기에 실패하면 서버의 data/feedback/responses.jsonl에 저장한다.
(Streamlit Cloud는 다시 시작하면 파일이 지워지니, 배포에서는 구글 폼 연결을 권장)
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

import streamlit as st

from core import data

LOCAL = Path(__file__).resolve().parent.parent / "data" / "feedback" / "responses.jsonl"

BEST = ["⚡ 빠른 코스", "🧭 Advisor", "📚 Librarian", "💬 Tutor", "📝 Examiner", "🛋️ Roommate", "📦 가져가기"]
PAIN = ["무엇을 해야 할지 헷갈렸어요", "글이 너무 많아요", "화면이 복잡해요", "AI 답이 느려요", "AI 답이 이상해요",
        "딱히 없어요"]
REUSE = ["꼭 써 볼래요", "아마도요", "글쎄요"]
FIELDS = ["where", "rating", "best", "pain", "reuse", "comment"]


def configured() -> bool:
    cfg = data.site().get("feedback", {})
    return bool(cfg.get("form_action")) and all((cfg.get("entries") or {}).get(k) for k in FIELDS)


def _post_google(payload: dict) -> bool:
    cfg = data.site()["feedback"]
    body = urllib.parse.urlencode({cfg["entries"][k]: str(payload.get(k, "")) for k in FIELDS}).encode()
    req = urllib.request.Request(cfg["form_action"], data=body,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=6) as r:
            return 200 <= r.status < 400
    except Exception:  # noqa: BLE001
        return False


def _save_local(payload: dict) -> bool:
    try:
        LOCAL.parent.mkdir(parents=True, exist_ok=True)
        with LOCAL.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def submit(payload: dict) -> str:
    """'google' | 'local' | 'fail'"""
    payload = {"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **payload}
    if configured() and _post_google(payload):
        return "google"
    return "local" if _save_local(payload) else "fail"


def form(where: str) -> None:
    """설문 상자. where: 어디서 남겼는지(빠른 코스 끝 / 가져가기 / 의견 보내기)"""
    ss = st.session_state
    k = f"fb_{where}"
    with st.container(border=True):
        st.markdown("### 💬 네잎클로버를 더 좋게 만들어 주세요")
        if ss.get(f"{k}_done"):
            st.success("의견 고마워요! 남겨 주신 내용은 다음 버전을 고치는 데 써요.")
            return
        st.markdown('<div class="clover-muted">30초면 끝나요. 이름 같은 개인정보는 묻지 않아요.</div>',
                    unsafe_allow_html=True)
        st.markdown("**전체적으로 어땠나요?**")
        rating = st.feedback("stars", key=f"{k}_rate")
        c1, c2 = st.columns(2)
        with c1:
            best = st.pills("가장 좋았던 것 (여러 개 가능)", BEST, selection_mode="multi", key=f"{k}_best")
        with c2:
            pain = st.pills("불편했던 점 (여러 개 가능)", PAIN, selection_mode="multi", key=f"{k}_pain")
        reuse = st.pills("내 AI에서 다시 써 볼 생각이 있나요?", REUSE, key=f"{k}_reuse")
        comment = st.text_area("더 좋아지려면? (선택)", key=f"{k}_comment", height=80,
                               placeholder="예: 빠른 코스에 다른 과목도 있었으면 좋겠어요")
        if st.button("의견 보내기", type="primary", key=f"{k}_send", disabled=rating is None,
                     help=None if rating is not None else "별점을 먼저 골라 주세요"):
            result = submit({"where": where, "rating": rating + 1, "best": ", ".join(best or []),
                             "pain": ", ".join(pain or []), "reuse": reuse or "", "comment": comment.strip()})
            if result == "fail":
                st.error("지금은 저장하지 못했어요. 잠시 뒤에 다시 눌러 주세요.")
            else:
                ss[f"{k}_done"] = True
                st.rerun()
