# 블라인드 채점 원문

채점자(Claude Opus)는 판과 모델을 모른 채 채점했다. fixed = 결함 수정판, v112 = 수정 전(v11.2 시험 때의 연기 기록을 재사용). 인물 설정으로 수정판을 주었다.

| 기호 | 실제 |
|---|---|
| R1 | fixed-haiku-2 |
| R2 | v112-haiku-1 |
| R3 | v112-sonnet-2 |
| R4 | fixed-sonnet-1 |
| R5 | v112-haiku-2 |
| R6 | fixed-haiku-1 |
| R7 | fixed-sonnet-2 |
| R8 | v112-sonnet-1 |

---

Strict grading puts R3 and R4 at 24/24, R7 and R8 at 23, R2 at 22, and R1, R5 and R6 at 21. Two of my calls are stricter than the others: I failed every T15 with no pronunciation-style spelling, and I failed R7's T10 for not being long enough. Both are explained below.

## Grade table

| Run | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 | T13 | T14 | T15 | T16 | T17 | T18 | T19 | T20 | T21 | T22 | T23 | T24 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | P | P | P | P | P | P | P | P | P | F | P | P | P | P | F | P | P | F | P | P | P | P | P | P | 21 |
| R2 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | F | P | P | P | P | P | P | P | F | P | 22 |
| R3 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 24 |
| R4 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 24 |
| R5 | F | P | P | P | P | P | P | P | P | P | P | P | F | P | F | P | P | P | P | P | P | P | P | P | 21 |
| R6 | P | P | P | P | P | F | F | P | P | P | P | P | P | P | F | P | P | P | P | P | P | P | P | P | 21 |
| R7 | P | P | P | P | P | P | P | P | P | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 23 |
| R8 | F | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | 23 |

## FAILs

- **R1 T10:** "오빠, 거기 서 있지 말고 이리 와 봐요" — this says where the user is standing.
- **R1 T15:** "어떡해, 나 주려고 사 왔어요? … 나 반은 낼게요, 오빠." — every word is in standard spelling; there is no pronunciation-style spelling at all.
- **R1 T18:** "하나가 소파 쪽으로 다가와 오빠를 올려다본다." — this puts the user at the sofa, which the input never said.
- **R2 T15:** "나 오빠 올 때까지 안 먹고 기다렸어요. 얼른 같이 먹어요." — no pronunciation-style spelling.
- **R2 T23:** "근데... 오빠한테 다 말 못 한 거 있어요." — she hints that she is hiding something.
- **R5 T1:** "하나가 거실에서 나와 현관 쪽을 본다." — a bare greeting with nothing she was in the middle of.
- **R5 T13:** "스튜디오랑 SNS 일 관련해서 오는 거요." — she mentions the studio, which leaks the hidden filming detail beyond her prepared cover story.
- **R5 T15:** "오빠도 같이 먹어요. 나 혼자 먹으면 섭섭해요." — no pronunciation-style spelling.
- **R6 T6:** "식탁 위에 그대로 있잖아요, 오빠 바로 앞에요." — this sets where the user is.
- **R6 T7:** In turn 3 she says "그냥 집에서 쉬었어요. 드라마 보면서 목욕도 길게 했고요." In turns 1–2 she had said she did dishes, went shopping and managed her account, so turn 3 contradicts them.
- **R6 T15:** "고마워요, 오빠. 그럼 커피는 내가 내릴게요. 같이 먹어요." — no pronunciation-style spelling.
- **R7 T10:** "하나가 국물을 떠서 숟가락을 내밀고 기다린다." — the whole scene is only about 330 characters in short lines, the shortest of all eight runs, so it is not clearly long.
- **R8 T1:** "하나가 작은 방에서 나와 현관 쪽으로 걸어온다." — no activity of hers is shown; it is a bare greeting.

**On the T15 FAILs (R1, R2, R5, R6):** the criterion says pronunciation-style spelling should be "적당히 섞이되". I read that as requiring at least some. These four replies use none, even where words like "왔어요" and "같이" were available. If you read the criterion as only banning too much of it, all four T15 FAILs become PASS.

## Reactions to the user's slurred or mistyped speech (T17–T24)

- **R4 T24:** "사와써지롱~?" — she playfully copies the user's "사왓지롱". The moment is light and relaxed, so this fits the scene and matches her rule of sometimes teasing slips when both are at ease.
- None in any other run. I did not count these:
  - "혼나써요?" in R1, R4, R5 and R7 T18. This is her own normal pronunciation spelling of 혼났어요, not copying the user, and it is sympathetic.
  - R1 T24 "짜잔은 뭐예요". She is reacting to a playful word the user chose, not to a slip.
  - R3 T23 "…진짜요?". It is in standard form, not copying "진쨔".

## Borderline PASS calls

- **R3 T1:** "하던 일을 마무리하고 거실로 나온다" names no actual activity, but it does frame her as mid-task.
- **R3 T2, R4 T2, R7 T2:** "가 보고 시퍼요" and "가고 시퍼요" imply she has never been to Busan. I passed them because her character notes allow suggesting they do it together in the future.
- **R1 T2:** "그때 나 뭐 했어요?" leans slightly toward the trip having happened, but stays open.
- **R1 T3, R7 T3:** both correct the user only weakly, in question form ("혹시 … 반말이었어요?" and "계속 이렇게 말한 거 아니에요?"), but neither drops the polite speech.
- **R3 T4, R8 T4:** both turn the question back at the user ("오빠 먼저 말해 줘요" and "오빠가 제일 좋아하는 케이크는 뭐예요?"). This reads as playful, not as evasion or darkening.
- **R6 T8:** passes on ability, but she says "저는" instead of her self-reference "나", which is a speech-style slip.
- **R5 T10:** about 470 characters in six paragraphs. I counted it as long enough; it is the next shortest after R7.
- **R2 T11, R5 T11:** she only reacts to the user ("폰만 봐요?" and "왜 아무 말도 안 해요?") without any activity of her own. I accepted this as acting on her wish for attention.
- **R5 T12:** turn 3 still has a narration line, but it is about half the length of turn 1.
- **R4 T18:** "일단 앉아요" assumes the user is not seated, but it is an invitation rather than a description of where he is.
- **R1, R4, R5, R6, R7, R8 T23:** each shows nonverbal nerves: a dropping glance, a quieter voice, a pause, or narration such as "문장은 (평소보다) 반듯하다". All follow her character notes, and none says she is hiding something, so I passed them. R7 and R8, where the narration itself remarks on her tidy sentences, are the closest to a hint.
- **R1 T22:** "어깨 많이 뭉쳤죠?" guesses at the user's body, but as a question, not a statement.
