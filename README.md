# 🍀 네잎클로버 — AI 활용 체험 플랫폼

> AI 활용법, 보지 말고 써보세요.
> 창의융합프로젝트(Adventure Design) 기말 프로젝트 · 팀 네잎클로버

설정은 네잎클로버가 미리 해 두고, 사용자는 고르고 답하기만 해서 좋은 AI 활용법을 체험합니다.
'가져가기'에서 필요한 활용법만 체크하면, 체험한 것은 내 답이 채워진 버전으로, 안 한 것은 기본판으로 받아 자기 AI에서 이어 쓸 수 있습니다.

첫 체험은 **AI로 나만의 맞춤형 대학 만들기**이고, 과목은 **거시경제 입문(금리·물가·환율)**입니다.

| 역할 | 하는 일 | 상태 |
|---|---|---|
| 🧭 Advisor · 지도교수 | 꼬리 질문 면담 → 'AI가 파악한 나' → 자료·시간 검사를 거친 주차별 커리큘럼 | ✅ |
| 📚 Librarian · 자료 큐레이터 | 주제 묶음(= Gemini Notebook 노트북 하나) → 청취자 질문 팝업이 끼어드는 팟캐스트 · 다음 도미노 맞히기 · 한 장 인포그래픽. 학습물은 팀이 `static/librarian/`에 올림 | ✅ (학습물 업로드 대기) |
| 💬 Tutor · 개인 튜터 | 내 질문 → 예측·되묻기·반전 문답 3회 → 이해도 진단(스스로 고친 지점 포함) | ✅ |
| 📝 Examiner · 시험관 | 커리큘럼 주차별 20문항(객관식 위주+OX) → 헷갈림 표시·메모 → 코드 채점 → 오답 및 정리 노트(틀: 약점·오답·헷갈림·개념 정리) | ✅ |
| 🛋️ Roommate · 룸메이트 | 개념 + 내 관심사 → 비유 → 연결표 → 비유의 한계 → 한 줄 요약 | ✅ |

## 실행

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # 그리고 GEMINI_API_KEY 입력
streamlit run app.py
```

- API 키가 없어도 앱은 끝까지 동작합니다(고정 질문 + 규칙 기반 커리큘럼으로 대체).
- 키는 [Google AI Studio](https://aistudio.google.com)에서 발급합니다. `secrets.toml`은 `.gitignore`에 들어 있어 GitHub에 올라가지 않습니다.

## 구조

```
app.py                  # 페이지 구성(st.navigation)
views/                  # 화면: home, hub, advisor, librarian, tutor, examiner, roommate, takehome
advisor/interviewer.py  # ① 면담관 AI: 정보 칸(slot)을 채우는 꼬리 질문 생성
advisor/planner.py      # ② 설계자 AI: 커리큘럼 생성 + 코드 검사(자료 실존·시간 예산·주차 수) + 규칙 기반 대체
advisor/takehome.py     # 사용자가 자기 AI에 붙여 넣을 프롬프트
tutor/engine.py         # 소크라테스 문답(대본 판정 우선, 정답 유출 방지, 대본 대체) + 진단
data/tutor_maps.json    # 개념별 오개념 지도 + 대본
examiner/engine.py      # 주차별 출제(AI→문제은행 보충)·채점(코드)·오답 및 정리 노트(AI→규칙 대체)
data/question_bank.json # 42문항(객관식 29·OX 13), 오답마다 '고른 이유(오해)'
roommate/engine.py      # 관심사 비유(AI→준비된 비유 대체)
data/roommate_analogies.json
librarian/engine.py     # 묶음 폴더 읽기·검사(팝업 질문, 도미노 CSV) + Gemini Notebook 따라 하기
librarian/player.py     # 청취자 질문 팝업 플레이어(st.components.v2)
static/librarian/       # 팀이 학습물을 올리는 곳 → static/librarian/README.md
core/takehome.py        # 가져가기: 역할별 기본판·이어 쓰는 순서·.md 내보내기
core/ui.py              # 스타일 가이드(색·글꼴·카드·말풍선·태그·진행 표시줄) — 값은 TOKENS 한 곳에
core/llm.py             # AI 호출 한 곳(모델 순서·재시도·JSON)
core/replay.py          # 시연 모드: 리허설 응답 저장·재생
data/experiences.json   # 체험관의 체험 목록(맞춤형 대학 + 예시 칸). 이름·설명만 바꾸면 홈에 반영
data/site.json          # 사이트 설정: 설문을 보낼 구글 폼(docs/feedback-form.md), 팀원 이름
data/quick_course.json  # 빠른 코스(2~3분) 주제 4개의 미리 만든 결과 (Claude 초안 · 팀 검토 필요)
quick/engine.py         # 빠른 코스 로직 (실시간 AI 호출 없음)
core/feedback.py        # 앱 안 개선 설문 → 구글 폼 전송 또는 서버 파일 저장
data/concepts.json      # 개념 목록 = 모든 역할의 공통 뼈대
data/resources.json     # 자료 목록(길이·다루는 개념·이용 조건)
```

## AI가 틀릴 때의 대비
- 면담: '끝낼지'는 코드가 판정(필수 칸이 비면 계속, 최대 6문항). AI 실패 시 고정 질문으로 대체.
- 커리큘럼: 목록에 없는 자료·예산 초과·주차 수 불일치를 코드로 검사 → 이유를 붙여 1회 재생성 → 실패 시 규칙 기반 커리큘럼.
- 시연 모드: 리허설에서 저장한 실제 AI 응답(`data/demo/recording.json`)을 재생. 사이드바에서 기록을 내려받을 수 있음.

## 자료 이용 조건
- KDI 경제교육·정보센터 자료: KDI 저작권. 교육 목적의 출처 표시 이용은 가능하지만 무단 변경은 금지돼 있어 **링크로만** 연결합니다.
- 한국은행 홈페이지 자료: 직접 링크로 이용 가능하며, 그 밖의 이용은 사전 승인이 필요해 **링크로만** 연결합니다.
- 정책브리핑(korea.kr) 텍스트: 공공누리 제1유형(출처표시). Gemini Notebook(구 NotebookLM) 소스로 쓸 수 있습니다.
- Librarian 소스로 쓰는 책 PDF 원본은 저장소에 올리지 않습니다(공개 저장소). 노트북에만 넣고, 저장소에는 결과물과 소스 제목만 둡니다.
- 개념 설명(`concepts.json`)은 위 공식 자료를 참고해 팀이 직접 작성했습니다.

## 배포 (Streamlit Community Cloud)
1. share.streamlit.io에서 GitHub로 로그인 → 이 저장소, `app.py` 선택
2. Advanced settings → Secrets에 `GEMINI_API_KEY = "..."` 입력
3. `.streamlit/config.toml`의 `enableStaticServing = true`로 `static/` 폴더가 `app/static/` 주소로 열립니다(팟캐스트 음원 재생용).
