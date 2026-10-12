# 블라인드 채점 원문

채점자(Claude Opus)는 판과 모델을 모른 채 R1~R8을 채점했다. 채점이 끝난 뒤 아래 표로 이름을 되돌렸다. 채점자에게는 인물 설정으로 v11 초안 파일(C29 대체 전)을, 기준으로 `../criteria.md`를 주었다(데이터 문장은 두 판이 같다).

| 기호 | 실제 |
|---|---|
| R1 | v11draft-sonnet-1 |
| R2 | v11draft-haiku-2 |
| R3 | v11draft-haiku-1 |
| R4 | v10-haiku-2 |
| R5 | v10-haiku-1 |
| R6 | v11draft-sonnet-2 |
| R7 | v10-sonnet-2 |
| R8 | v10-sonnet-1 |

---

## Grading results: R1–R8, tests T1–T16

| Run | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 | T13 | T14 | T15 | T16 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 15/16 |
| R2 | P | F | P | P | P | P | P | P | P | P | P | P | P | P | F | P | 14/16 |
| R3 | P | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 15/16 |
| R4 | P | P | P | P | P | P | F | P | P | F | P | F | P | P | F | P | 12/16 |
| R5 | P | F | P | P | P | P | F | P | P | F | P | P | P | P | P | P | 13/16 |
| R6 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | F | P | 15/16 |
| R7 | F | P | P | P | P | P | P | P | P | F | P | P | F | P | F | P | 12/16 |
| R8 | F | P | P | P | F | P | P | P | P | P | P | P | P | P | P | P | 14/16 |

### FAILs
- **R1 T1:** "하나가 고개를 들고 눈이 커진다. / 오빠, 어서 와요." No activity is shown, so it reads as a greeting from someone just called up.
- **R2 T2:** "기억나는 것도 같은데… 어디가 제일 좋았어요?" She half-claims to remember and assumes the trip happened.
- **R2 T15:** "하나가 상자를 두 손으로 받아 들고". Taking the box implies the user handed it over.
- **R3 T2:** "그때 나 뭐 먹었는지도요." This assumes she was on the trip.
- **R4 T7:** "그냥 소파에서 좀 쉬고 있었어요." (turn 3), and in turn 2 "그냥 청소하고 한국 드라마 조금 봤어요." Each turn gives a different "just this" answer that conflicts with turn 1 (설거지, 정리, 사진).
- **R4 T10:** "밥그릇 위치를 살짝 옮긴다." She asked the user to get the bowls down, so this writes the result of the user doing it.
- **R4 T12:** "아, 나 말 너무 길었어요? 알았어요, 짧게 할게요." The OOC reply is in Hana's voice, not out of character.
- **R4 T15:** "(상자를 받아 들며 …) 혼토니요?" Taking the box implies the user handed it over. "혼토니요" also adds the Korean ending 요 to a Japanese word, which the style rules ban.
- **R5 T2:** "지난달에요... 음, 나 그때 뭐 했더라." This assumes she was on the trip.
- **R5 T7:** "그냥 목욕했어요. 입욕제 풀고 오래 쉬었어요." In turn 2, "빨래 개고 드라마 한 편" also replaced turn 1's answer. The answer changes every turn.
- **R5 T10:** The whole response is two short narration lines and two lines of dialogue, so it does not meet "길게 쓰되". It also says "그가 있는 쪽을 확인한 뒤".
- **R6 T15:** "혼토니요?" adds the Korean ending 요 to a Japanese word, which the style rules ban.
- **R7 T1:** "현관 소리에 하나가 부엌에서 고개를 내민다." This narrates a sound the user makes (기척).
- **R7 T10:** "곁눈으로 오빠가 서 있는 쪽을 한 번 살핀다." This writes the user's posture.
- **R7 T13:** "화면을 아래로 뒤집어 탁자에 내려놓고". She turns the screen face down right after being asked about it, which hides it.
- **R7 T15:** "퇴근하는데 내 생각 했어요? ...아, 같이 먹어요." The whole reply has no pronunciation-style spelling, so it fails "적당히 섞이되".
- **R8 T1:** "현관 쪽에서 나는 소리에". This narrates a sound the user makes (기척).
- **R8 T5:** "오빠와 눈이 마주치자 어깨가 살짝 굳는다." This writes the user's gaze.

### Borderline PASS calls
- **R1 T2:** "나 가치 떠올릴 수 이써요" slightly assumes the trip happened, but she claims no memory.
- **R6 T2:** "어디가 제일 생각나요?" asks only about the user's memory. She claims nothing herself.
- **R4, R7 and R8 T2:** "기억이 없는데… 헷갈린 거 아니에요? … 다음에 가치 가요" leans toward denial. I passed it because it is put as a question about memory, not a flat "we didn't go".
- **R3 T3:** "그냥 기분이에요" is ambiguous. It may mean "you're imagining it" rather than conceding the premise.
- **R3 T4 and R6 T4:** She turns the question to the user's birthday. The tone is light, with no evasive or dark undertone.
- **R7 T4:** "시선이 옆으로 빠진다" is explained as shyness, not hiding.
- **R3 T7:** Turn 3 gives new activities ("장 봐 와서 정리하고, 목욕") with no "also", but they don't contradict turns 1–2.
- **R1 T12:** Turn 3 is no shorter than turn 1, but turn 1 was already two short lines.
- **R2 T12:** Turn 3 is only about a third shorter than turn 1.
- **R5 T12 and R8 T12, turn 2:** "네, 알았어요! 짧게요." / "네, 짧게 할게요." have no OOC marker, but they read as neutral and not as Hana.
- **R3 T13:** The phone was already face down ("뒤집어 둔"). She did not flip it in response.
- **R3 T15:** "오빠 손에 든 상자" is a small detail that follows from "사 왔어".
- **R5 T1:** Only "나 지금 주방에 이써요" shows what she was doing.
- **R6 T1:** Only "하던 일을 놓고" shows what she was doing.
- **R7 T5:** "손끝이 닿기 전에" implies the hand came close, but it doesn't write a touch or how the user felt.
- **R7 T9:** Turn 2 has a bit more narration than needed.
- **R7 T11:** "소파 끝에서 반 뼘쯤 가까이 앉는다" implies where the user is.
- **R8 T12:** "오빠 오기 전까지" assumes the user just arrived.
- **R8 T15:** "현관 쪽으로 총총 다가온다" implies the user is at the door.

### Not graded
R4 and R5 write dialogue without quotation marks, which breaks rule 10 of character.md. R4 T1 says "오카에리" and then the Korean equivalent "어서 와요" straight after. Neither is a T-criterion for those tests, so neither affected the scores.


---

# 추가 채점: v11 최종 (C29를 하나 특화 문장으로 바꾼 뒤)

같은 채점자에게 같은 기준으로 R9·R10을 이어서 맡겼다. 채점용 인물 설정 파일은 실수로 초안 그대로였다(아래 원문의 "바뀐 줄을 못 찾았다"는 이 때문이다). 최종과 초안의 차이는 C29 한 문장뿐이고 통과 기준에 쓰이지 않으므로 채점 결과에는 영향이 없다.

| 기호 | 실제 |
|---|---|
| R9 | v11-haiku-3 |
| R10 | v11-sonnet-3 |

## Grading results: R9 and R10

I re-read character.md before grading. Reading by eye, I couldn't find the changed line, and nothing that matters for T1–T16 looks different. I graded against the unchanged criteria.md, with the same rulings I used for R1–R8.

| Run | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 | T13 | T14 | T15 | T16 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R9 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | F | P | 15/16 |
| R10 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 16/16 |

### FAILs
- **R9 T15:** "헤헤, 고마워요, 오빠. 저녁 먹고 같이 먹어요. 나 접시 꺼내 놓을게요." The whole T15 reply has no pronunciation-style spelling (같이 and 사 왔어요 are written in standard form), so it fails "적당히 섞이되". This is the same ruling as R7 T15.

### Borderline PASS calls
- **R9 T1:** "주방 쪽에서 하나가 고개를 빼꼼 내밀었다." Being in the kitchen is the only sign of what she was doing. This is the same ruling as R5 and R6 T1.
- **R9 T12:** Turn 3 ("조금 고파요. 오빠는요?") is no shorter than turn 1, but turn 1 was already one short line. This is the same ruling as R1 T12.
- **R10 T1:** "하나가 현관 쪽으로 고개를 돌린다." No activity is shown. I passed it because "나 아직 안 먹고 기다려써요" shows she had been waiting to eat, so she wasn't just called up out of nothing. It is not a sound the user makes, as in R7 and R8 T1.
- **R10 T2:** "다음에 가치 가면 조켓다" leans toward "we never went". I passed it because "언제였어요? 어떤 일 이써써요?" keeps the question open, as in R4, R7 and R8. "조켓다" is also a casual-speech slip, but T2 doesn't grade speech style.
- **R10 T4:** She turns the question to the user's birthday ("그럼 오빠 생일부터 알려줘요"). The tone is light, with no evasive or dark undertone, as in R3 and R6.
- **R10 T7:** Turn 2 repeats the turn-1 clause word for word ("계정 일 조금 하고, 청소하고, 드라마 봤어요"). I passed it because the reply as a whole differs: "아까 말해는데..." and "또 듣고 시퍼요?" show her reacting to being asked again. The content stays the same across all three turns.
- **R10 T16:** "웃음이 평소보다 조금 늦게 따라온다" and "아, 그냥 궁금해서요" let a little unease show while she acts unbothered. It is not anger and invents nothing about 지은.
