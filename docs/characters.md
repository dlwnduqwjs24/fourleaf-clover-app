# 교수진 캐릭터 이미지 설명서 (팀 → AI 이미지 생성용)

맞춤형 대학 체험 소개 화면의 **교수진 카드 5장**에 들어갈 그림이에요. 성격 유형 테스트 결과에 나오는 캐릭터처럼, 그림만 봐도 성격과 하는 일이 느껴지는 컨셉이에요.
그림이 없으면 지금처럼 역할 아이콘이 대신 보이고, 파일을 넣으면 **코드 수정 없이 바로** 그림으로 바뀌어요.

## 파일 규칙
| 역할 | 파일 이름 | 별명 | 대표 색 |
|---|---|---|---|
| Advisor 지도교수 | `static/characters/advisor.png` | 길을 그리는 설계자 | 파랑 `#2F6BD8` |
| Librarian 자료 큐레이터 | `static/characters/librarian.png` | 믿을 자료만 고르는 큐레이터 | 보라 `#7C3AED` |
| Tutor 개인 튜터 | `static/characters/tutor.png` | 답 대신 질문하는 튜터 | 초록 `#16946A` |
| Examiner 시험관 | `static/characters/examiner.png` | 기준이 분명한 시험관 | 빨강 `#D9483B` |
| Roommate 룸메이트 | `static/characters/roommate.png` | 엉뚱한 비유왕 룸메이트 | 주황 `#D98A0B` |

- **정사각형 PNG, 1024×1024, 배경 투명**(투명이 안 되면 흰 배경도 괜찮아요. 카드 위쪽이 역할 색의 옅은 그라데이션이라 흰 배경은 네모가 보일 수 있어요).
- 화면에서는 **140×140px**로, 카드 위쪽 칸 **아래쪽에 붙어서** 보여요 → 인물은 **허리 위(상반신)**, 머리 위 여백 조금, 아래쪽은 잘려도 돼요.
- 그림 안에 **글자 넣지 않기**(이름·별명은 앱이 글자로 씀).
- 다섯 장 모두 **같은 화풍**이어야 해요. 한 장 만든 뒤 "이 그림과 같은 화풍으로"라고 이어서 만들면 잘 맞아요.
- 실존 인물, 유명 캐릭터, 브랜드 로고를 닮지 않게. 생성 서비스의 이용 약관에서 **공개 웹사이트에 써도 되는지** 확인해 주세요.

## 공통 화풍 (모든 프롬프트 앞에 붙이기)
```
플랫한 2D 캐릭터 일러스트, 부드러운 둥근 선, 은은한 그림자 한 단계, 파스텔 톤 + 역할 대표 색 포인트,
대학생 또래가 친근하게 느끼는 20대 후반~30대 인물, 상반신, 정면에서 살짝 비스듬히, 밝은 표정,
배경 없음(투명), 그림 안에 글자 없음, 정사각형 구도, 인물은 가운데 아래쪽에 배치
```
English (영어 프롬프트가 더 잘 되는 서비스용):
```
flat 2D character illustration, soft rounded lines, single-step soft shading, pastel palette with one accent color,
friendly mentor in late 20s to 30s, waist-up portrait, slight three-quarter view, cheerful expression,
transparent background, no text, square composition, character placed bottom-center
```

## 역할별 프롬프트
1. **Advisor (파랑)**: 자신감 있는 지도교수. 한 손에 둥글게 만 강의계획서, 다른 손은 앞을 가리킴. 목에 나침반 펜던트. 깔끔한 셔츠+카디건. 포인트 색 #2F6BD8.
   - EN: confident academic advisor holding a rolled syllabus, pointing forward, small compass pendant, neat shirt and cardigan, accent color #2F6BD8
2. **Librarian (보라)**: 차분하고 꼼꼼한 큐레이터. 둥근 안경, 책 세 권을 반듯하게 안고, 목에 헤드폰(팟캐스트). 포인트 색 #7C3AED.
   - EN: calm meticulous librarian with round glasses, neatly holding three books, headphones around the neck, accent color #7C3AED
3. **Tutor (초록)**: 따뜻한 튜터. 옆에 물음표가 든 말풍선 하나(글자 없이 기호만), 손바닥을 펴서 "당신 생각은?" 하는 몸짓. 포인트 색 #16946A.
   - EN: warm encouraging tutor with an open-palm "what do you think?" gesture, a speech bubble with only a question mark symbol, accent color #16946A
4. **Examiner (빨강)**: 기준이 분명한 시험관. 클립보드와 빨간 펜, 작은 스톱워치. 단정한 재킷, 살짝 장난스러운 미소. 포인트 색 #D9483B.
   - EN: fair but strict examiner with a clipboard, red pen and small stopwatch, tidy blazer, slight playful smile, accent color #D9483B
5. **Roommate (주황)**: 엉뚱한 룸메이트. 후드티, 한 손에 축구공, 머리 위에 작은 전구(아이디어). 장난기 많은 표정. 포인트 색 #D98A0B.
   - EN: playful roommate in a hoodie holding a soccer ball, small light bulb above head, mischievous grin, accent color #D98A0B

## 넣는 방법
1. 파일 이름을 위 표대로 바꾸기
2. GitHub 저장소 `static/characters/` 폴더에서 **Add file → Upload files**로 올리기 (또는 주엽에게 전달)
3. 1~2분 뒤 배포 사이트 '체험관 → 개인 학습 → 맞춤형 대학' 아래 교수진 카드에서 확인

> 홈 화면 움직이는 그림(체험관 → 내 노트북)은 코드로 그린 그림이라 이미지가 필요 없어요.
> 같은 화풍으로 '네잎클로버 마스코트'를 하나 더 만들면 나중에 홈 그림의 집게를 조종하는 캐릭터로 넣을 수 있어요(선택).
