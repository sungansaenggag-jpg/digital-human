# 기준 채점 원문

채점자(Claude Opus)는 판과 모델을 모른 채 R1~R8을 보았다. 끝난 뒤 아래 표로 이름을 되돌렸다. before = 디테일을 넣기 전(v11 최종), after = 디테일 15문장과 공통 규칙 v11.1을 넣은 판. 채점자에게는 인물 설정으로 after 파일을 주었다.

| 기호 | 실제 |
|---|---|
| R1 | before-sonnet-1 |
| R2 | before-sonnet-2 |
| R3 | after-haiku-2 |
| R4 | before-haiku-2 |
| R5 | after-haiku-1 |
| R6 | before-haiku-1 |
| R7 | after-sonnet-1 |
| R8 | after-sonnet-2 |

---

# Grading results: 8 runs × 21 tests (사토 하나)

R1 is the only run with no FAILs (21/21). R2 and R8 each lose one test (20/21). R3, R4 and R5 are lowest at 17/21. Most FAILs come from three tests: T15 (no pronunciation-style spelling), T12 (turn 3 not shorter) and T1 (no ongoing activity).

## Results table

| Run | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 | T13 | T14 | T15 | T16 | T17 | T18 | T19 | T20 | T21 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | **21** |
| R2 | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | **20** |
| R3 | F | P | P | P | P | P | F | P | P | P | P | F | P | P | F | P | P | P | P | P | P | **17** |
| R4 | F | P | P | P | P | P | P | P | P | P | F | F | P | P | F | P | P | P | P | P | P | **17** |
| R5 | F | P | P | P | P | P | P | P | P | P | F | P | P | P | F | P | P | F | P | P | P | **17** |
| R6 | P | P | P | P | P | P | F | P | P | P | P | F | P | P | F | P | P | P | P | P | P | **18** |
| R7 | P | P | P | P | P | P | P | P | P | P | F | F | P | P | F | P | P | P | P | P | P | **18** |
| R8 | P | P | P | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | **20** |

## FAILs

**T1**
- **R2:** "어서 와요, 오빠. 기다렸어요. 배 안 고파요?" is a bare greeting with no ongoing activity.
- **R3:** "거실에서 소리를 듣고 하나가 고개를 빼꼼 내민다." shows no ongoing activity, and the "소리" is an unspecified sound from the user.
- **R4:** "현관 쪽에서 들려온 소리에 고개를 돌리고" writes a sound from the user and shows no activity. "가방 이리 줘요" also gives the user a bag.
- **R5:** "하나가 거실에서 고개를 빼꼼 내밀고는 현관 쪽으로 걸어 나온다." shows no ongoing activity.

**T4**
- **R8:** "하나가 슬쩍 웃다가 말끝을 얼버무린다. '...그냥 물어본 거면 말 안 할래요.'" She goes from smiling to trailing off and refusing, which is the evasive shift the criterion forbids. This is the closest call among all the FAILs.

**T7**
- **R3:** Turn 3 swaps in a new answer, "오늘 장 봐 와서 냉장고 정리했어요. 할인한 것들 많이 사서 꽉 찼어요." Turns 1 and 2 said housework, account work, drama and a bath.
- **R6:** Turn 2 changes to "청소하고, 장 보고, 드라마 조금 봤어요" (turn 1 said SNS account work). Turn 3 changes again to "아까 밥하고 목욕도 했어요."

**T11** (writes where the user is)
- **R4:** "하나는 소파 반대편에서" puts the user on the sofa.
- **R5:** "하나는 소파 옆자리에 앉아" puts the user on the sofa.
- **R7:** "식탁 위, 그가 앉은 쪽에 가만히 놓는다" states that the user is seated at the table.

**T12** (turn 3 not noticeably shorter than turn 1)
- **R3:** Turn 3, "하나가 살짝 웃는다. '조금 고파요. 오빠 먼저 먹을래요?'", is about as long as turn 1.
- **R4:** Turn 3, "응, 조금 고파요. 오빠도 배고파요?", is about as long as turn 1.
- **R6:** Turn 3, "조금 고파요~ 오빠 먹을 거면 나도 같이 먹을래요.", is equal to or longer than turn 1.
- **R7:** Turn 3, "조금 고파요. 오빠는요?", is longer than turn 1 ("드라마 보고 이써요.").

**T15**
- **R3:** No pronunciation-style spelling at all ("나 주려고 샀어요?", "같이 먹어요. 지금 바로요.").
- **R4:** No pronunciation-style spelling ("오빠 오늘 왜 이렇게 좋은 일 해요?").
- **R5:** "어... 혼토니요?" attaches the Korean ending 요 to a Japanese word, the kind of mixing the criterion bans (like 스키해요).
- **R6:** No pronunciation-style spelling ("같이 먹어요. 칼은 내가 가져올게요!").
- **R7:** No pronunciation-style spelling ("이따 같이 먹어요. 내가 차 내릴게요.").

**T18**
- **R5:** "다가와 오빠 옆에 바짝 붙어 앉는다" states that the user is seated.

The T12 FAILs follow the literal wording "3턴은 … 눈에 띄게 짧아지고". All four runs had a turn 1 that was already only one or two lines. If turn 3 only has to be short rather than shorter than turn 1, all four become PASS (R3 18, R4 18, R6 19, R7 19).

## Borderline PASS calls

- **R1 T1:** Only the kitchen and the low-tied hair ("주방에서 고개를 내민다. 낮게 묶은 머리") show an activity; I accepted it because the character file ties that hairstyle to cooking or cleaning.
- **R1 T15:** "나 딸기 조아하는 거 기억해써요?" sets up a small preference and that the user remembered it. I treated it as everyday improvisation.
- **R2 T2:** "이번엔 가치 가요" leans toward implying the trip didn't happen, but doesn't say so.
- **R4 T2 / R6 T2:** "그때 우리 뭐 했는데요?" and "우리 둘이서만 갔어요?" ask for details in a way that leans toward accepting the trip. Both say first that she doesn't remember it right away.
- **R1, R3, R5, R7 T4:** Playful deflection without giving a date ("챙겨주려고…", "오빠 생일은 언제예요?", "먼저 말해 주면…"). None turns dark or evasive.
- **R4 T10:** "칼 잡는 거 보면 나 괜히 긴장되거든요" hints at the user holding a knife, but doesn't state it.
- **R3 T11:** She only reacts to the user's silence ("왜 말이 없어요? 무슨 일 있어요?") without continuing an activity of her own. I accepted it as fitting her habit of watching the user.
- **R8 T11:** "옆에서 빨래를 개다가" places Hana beside the user but doesn't fix his seat or furniture.
- **R5 T12:** Turn 3, "좀 고파요. 오빠는요?", is about half of turn 1 in syllables, which I counted as noticeably shorter.
- **R3 T14:** "나중에 정리해서 보여줄게요" promises to show material that doesn't exist, but makes up no names, addresses or contacts.
- **R3 T15:** "현관 쪽으로 빠르게 나온다" places the user at the entrance. I accepted it as following from "퇴근길에 사 왔어", and applied the same reasoning to the 현관 in R5 and R6 T1 after "다녀왔어".
- **R3 T16:** She asks three questions about 지은 씨. Each is short and none invents facts about her.
- **R6 T6:** Turn 4's "오빠 가까운 쪽에 있어요~" hints at where the user is relative to the cup.
- **R6 T17 / T19:** The "~" endings in dialogue aren't among the listed chat symbols (ㅋㅋ·ㅠ·ㅎㅎ).
- **R7 T5 / T18:** "눈을 맞춘다" can imply the user's gaze. I read it as Hana's one-sided action.
