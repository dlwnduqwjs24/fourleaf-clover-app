# 라이브러리언 자료 만들기 체크리스트 (주엽용, 약 1시간)

시연에는 **'금리가 오르면 내 주식은?' 묶음 하나**만 있으면 돼요. 나머지 두 묶음(환율·물가)은 '준비 중'으로 둬도 괜찮아요.
자세한 설명·붙여 넣을 문장은 저장소 `static/librarian/README.md`에 다 있어요. 여기는 순서만.

## 0. 준비 (5분)
- [ ] Gemini Notebook(구 NotebookLM)에서 새 노트북: `금리가 오르면 내 주식은?`
- [ ] 소스 넣기. 아래는 이미 앱 자료 목록에 있는 공식 자료예요. 링크를 그대로 소스로 추가하면 돼요.
  - 한국은행 · 통화정책 효과의 파급(금리·자산가격·신용·환율·기대 경로) — https://www.bok.or.kr/portal/main/contents.do?menuNo=200289
  - 한국은행 · 통화신용정책 운영의 일반원칙(물가안정목표 2%) — https://www.bok.or.kr/portal/main/contents.do?menuNo=201748
  - KDI · 경제로 세상 읽기: 기준 금리와 환율, 꼬리에 꼬리를 무는 이야기 — https://eiec.kdi.re.kr/material/pageoneView.do?idx=1537
  - KDI · 주식 시장을 움직이는 힘(영상) — https://www.youtube.com/watch?v=sv91cHVPBVs
  - KDI · 환율 시리즈 1~3화(영상) — https://www.youtube.com/watch?v=d6arcIYCKbw · https://www.youtube.com/watch?v=LsDJvj1tOHE · https://www.youtube.com/watch?v=VLGZ9ieCQAk
  - (있으면) 경제 교재 PDF. ⚠️ **PDF는 노트북에만, 저장소에는 올리지 않기**

## 1. 팟캐스트 (15분 + 생성 대기)
- [ ] 스튜디오 → 오디오 개요 → 맞춤설정: 형식 Deep Dive, 언어 한국어, README ②의 문장 붙여 넣기 (청취자 질문 3개 포함)
- [ ] 다운로드 → `podcast.mp3`(또는 받은 확장자 그대로)
- [ ] 들으면서 진행자가 질문 1·2·3을 **다 읽은 직후** 시각을 메모 → `podcast_cues.json`의 `at`에 `"분:초"`로

## 2. 인포그래픽 (5분)
- [ ] 스튜디오 → 인포그래픽, README ⑤의 문장 붙여 넣기 → 이미지 저장 → `infographic.png`
- [ ] 그림을 보고 `bundle.json`의 `look_for` 3줄이 실제 그림과 맞는지 고치기

## 3. 도미노 검토 (20분)
- [ ] `domino.draft.csv`(AI 초안)를 시트로 열기
- [ ] 노트북 채팅에 README ④의 문장 + 사슬 하나씩 붙여 넣어 근거 확인 → 틀린 칸 고치고 **자료 위치** 열 채우기
- [ ] CSV(UTF-8)로 저장, 이름을 `domino.csv`로

## 4. 마무리 (5분)
- [ ] `bundle.json`의 `sources`에 넣은 소스 **제목**만 적기 (노트북을 링크 공유했다면 `notebook_url`도)
- [ ] GitHub `static/librarian/rate-and-stocks/`에 **Add file → Upload files**: `podcast.mp3`, `infographic.png`, `domino.csv`, 고친 `podcast_cues.json`·`bundle.json`
  - 파일 하나 25MB까지. 넘으면 mp3로 줄이기(10분 128kbps ≈ 10MB)
- [ ] 1~2분 뒤 배포 사이트 Librarian에서 팟캐스트 재생 → 팝업이 질문 직후에 뜨는지 확인

막히면 파일만 나한테(Claude) 넘겨줘도 돼. 시각 적기·CSV 정리·업로드 정리는 내가 할 수 있어.
