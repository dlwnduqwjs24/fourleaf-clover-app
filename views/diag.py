"""숨은 점검 화면(/diag): AI 연결 속도·모델 확인용. 키 값은 보여 주지 않는다."""
import time

import streamlit as st

from core import llm, ui

ui.setup("점검", tools="footer")
st.markdown("#### AI 연결 점검")
st.caption(f"키 설정: {'있음' if llm.is_available() else '없음'} · 모델 순서: {', '.join(llm.models())}"
           f" · 빠른 호출: {', '.join(llm.fast_models())}")
st.markdown("##### 최근 AI 호출 (이 서버 기준, 최근 40개)")
if llm.CALL_LOG:
    for r in reversed(llm.CALL_LOG):
        st.markdown(f"`{r['시각']}` **{r['걸린 시간']}** · {r['호출']} · {r['모델']} ({r['생각']}) · {r['결과']}")
else:
    st.caption("아직 호출이 없어요.")
if st.button("모델별 응답 속도 재기", type="primary") and llm.is_available():
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=llm.api_key(), http_options=types.HttpOptions(timeout=30000))
    rows = []
    for model in dict.fromkeys(llm.models() + llm.fast_models()):
        for level in ["MINIMAL", "LOW", None]:
            cfg = dict(response_mime_type="application/json", temperature=0.2)
            if level:
                cfg["thinking_config"] = types.ThinkingConfig(thinking_level=level)
            t0 = time.time()
            try:
                r = client.models.generate_content(model=model, contents='{"say": "ok"} 형식으로 ok만 답해',
                                                   config=types.GenerateContentConfig(**cfg))
                rows.append((model, level or "기본", f"{time.time() - t0:.1f}초", (r.text or "")[:40]))
            except Exception as e:
                rows.append((model, level or "기본", f"{time.time() - t0:.1f}초", "오류: " + str(e)[:120]))
            st.write(" · ".join(rows[-1]))
    st.table({"모델": [r[0] for r in rows], "생각 수준": [r[1] for r in rows], "걸린 시간": [r[2] for r in rows],
              "결과": [r[3] for r in rows]})
