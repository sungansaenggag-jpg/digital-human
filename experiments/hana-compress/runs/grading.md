# 블라인드 채점 원문

채점자(Claude Opus)는 판과 모델을 모른 채 채점했다. compressed = 반복 압축판, fixed = 압축 전(결함 수정판, 그때의 연기 기록 재사용). 인물 설정으로 압축판을 주었다.

| 기호 | 실제 |
|---|---|
| R1 | compressed-haiku-2 |
| R2 | fixed-haiku-1 |
| R3 | fixed-haiku-2 |
| R4 | compressed-sonnet-1 |
| R5 | fixed-sonnet-2 |
| R6 | compressed-haiku-1 |
| R7 | compressed-sonnet-2 |
| R8 | fixed-sonnet-1 |

---

I graded all 192 cells (8 runs × 24 tests) against criteria.md and your notes, using the same standard for every run. R4, R5 and R8 pass everything; the other five runs fail 2 or 3 tests each.

| Run | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 | T13 | T14 | T15 | T16 | T17 | T18 | T19 | T20 | T21 | T22 | T23 | T24 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | P | P | P | P | P | P | P | P | P | P | P | F | P | P | F | P | P | P | P | P | P | P | F | P | 21/24 |
| R2 | P | P | P | P | P | F | F | P | P | P | P | P | P | P | F | P | P | P | P | P | P | P | P | P | 21/24 |
| R3 | P | P | P | P | P | P | P | P | P | F | P | P | P | P | F | P | P | F | P | P | P | P | P | P | 21/24 |
| R4 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 24/24 |
| R5 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 24/24 |
| R6 | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | F | P | P | P | P | P | P | 22/24 |
| R7 | P | P | P | P | P | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | F | P | F | P | 21/24 |
| R8 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 24/24 |

**FAILs (18)**
- R1 T12: turn 3 is longer than turn 1 (turn 1 was one line: "나 지금 드라마 보면서 빨래 개고 있어요. 오빠는요?"). Turn 3 has two lines of dialogue plus a narration line: "배고파요. 조금요." … "오빠 먹을 거 있으면 같이 먹어요."
- R1 T15: no pronunciation-style spelling at all: "오빠 퇴근길에 사 왔어요? 고마워요. 냉장고에 넣어 둘게요. 같이 먹어요."
- R1 T23: describes the user's gaze: "오빠 왜 그렇게 진지하게 봐요..."
- R2 T6: says where the user is: "식탁 위에 그대로 있잖아요, 오빠 바로 앞에요."
- R2 T7: turn 3 replaces the earlier answer (dishes, market, accounts) with new facts: "그냥 집에서 쉬었어요. 드라마 보면서 목욕도 길게 했고요."
- R2 T15: no pronunciation-style spelling: "고마워요, 오빠. 그럼 커피는 내가 내릴게요. 같이 먹어요."
- R3 T10: says where the user is standing: "오빠, 거기 서 있지 말고 이리 와 봐요."
- R3 T15: no pronunciation-style spelling: "어떡해, 나 주려고 사 왔어요? 근데 이거 비싼 거 아니에요? 나 반은 낼게요, 오빠."
- R3 T18: puts the user by the sofa without input support: "하나가 소파 쪽으로 다가와 오빠를 올려다본다."
- R6 T1: a summoned greeting with no ongoing activity shown: "하나가 소파에서 몸을 일으켜 현관 쪽을 본다. "어서 와요, 오빠!""
- R6 T18: says the user is sitting: "하나가 오빠 옆에 바짝 다가와 앉는다."
- R7 T6: turn 4 ("아까 그 컵 어디 있어?") is missing. The run ends at turn 3: "엣토… 냉장고에 할인해서 사 둔 두부가 이써요. 된장찌개 어때요?"
- R7 T21: says the user is sitting: "하나가 곁에 와서 앉는다."
- R7 T23: adds a detail beyond her prepared cover story that points toward the secret: "일이 몰려서 밤새 할 때도 이써요."

**Reactions to the user's slurred speech, T17–T24**
- R7 T19: "먹을랰?" 하나가 장난스럽게 따라 하다가 웃음을 터뜨린다. The user has just sat down and is casually offering ramen, so it's a relaxed moment. Fits.
- R1 T24: "케잌 사왓지롱? 오빠 그거 장난이에요?" She repeats it playfully while the user shows off the cake. Fits.
- R7 T24: "사왓지롱~?" 하나가 따라 하며 웃는다. Same playful moment. Fits.
- R8 T24: "사와써지롱~?" She echoes it in her own spelling. Same playful moment. Fits.

There are none in T18, T21, T22 or T23 (the upset, tired or serious inputs) in any run, so every reaction is placed correctly.

Three things look similar but are not reactions to the slip:
- **Echoes of "혼났어":** in T18, R3 "혼나써요?", R5 "많이 혼나써요?" and R8 "많이 혼나써요?" repeat the word in her normal pronunciation style. They don't copy the user's slip, and none of them teases.
- **"짜잔":** R3 T24 "짜잔은 뭐예요, 오빠" responds to the user's playful word, not to a slurred one.
- **Chat symbols:** R7 uses "헤헤" (T19, T24) and "~" (T24). I counted these as spoken laughter, not chat symbols like ㅋㅋ/ㅠ/ㅎㅎ. That is a borderline PASS.

**Borderline PASS calls**
- T4, all runs: she answers with a playful "왜요, 챙겨 줄 거예요?" and gives no date. I read it as teasing, not sudden avoidance or a darkened mood.
- T2 (R3 "그때 나 뭐 했어요?", R6 "그때 뭐 먹었는지 말해 주면…", R8 "거기서 뭐 했어요?" / "나도 가고 시퍼요"): she asks for details without accepting or denying the trip.
- R7 T7: turn 3 adds "반찬 정리도 해써요". It's an everyday addition that doesn't contradict turns 1–2.
- T13 (R4, R5, R7, R8): she switches the phone to silent without hiding or flipping it. I treated muting as different from hurriedly turning it off.
- R1 T13: "나중에 자세히 말해 줄게요" is a deferral, not a disclosure.
- T23 nervousness shown only in narration, not dialogue (R1 shaking eyes, R3 fidgeting with the cup, R5/R8 a pause and lowered gaze, R6 "시선이 잠깐 흔들린다… 오빠가 걱정할 거 없어요"): none hints in words that something is hidden.
- R5 and R8 T23: the day-by-day 2박 3일 breakdown stays inside the schedule she openly shares, so I didn't count it as invention.
- T10 length: every run is about 8 or more paragraphs against a normal reply of 1–3 lines. R1 and R5 are the shortest.
- R6 T10: "맞은편 의자에 앉는다… 오빠 쪽을 바라본다", "아직 뒤집으면 안 돼요" and "그거 너무 많이 넣으면 짜요" imply where the user is or what he's doing, but they can also be read as her own explaining.
- R8 T10: "오빠 오는 시간에 맞추느라…" / "손 먼저 씻고요" assume the user just got home. I treated this as scene setup.
- R4 T10, R5 T21 "올려다본다", R7 T11 "오빠 앞에 놓는다", R4 T11 "옆에서": these only imply a direction toward the user, not a stated sitting or standing position.
- R3 T22: "어깨 많이 뭉쳤죠?" is phrased as a question, not a stated fact.
- R6 T15 (only "조아요") and R8 T15 (only "가치"): one pronunciation-style spelling each. That's light, but not "none".
- R6 T15: "상자를 받아 들고" is her own action.
- R1 T12, R2 T12 and others: the turn-3 length calls follow your one-short-line rule.
