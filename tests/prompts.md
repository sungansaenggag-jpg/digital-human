# 연기 시험 지시

연기는 `persona-tester` 에이전트 한 명(Sonnet, 작성자가 요청하면 Opus)으로 돌린다. 채점 에이전트는 두지 않는다(`README.md`).

persona-tester에게 줄 지시: `캐릭터 파일 DIR/persona-X.md, 시험 입력 DIR/inputs.md, 출력 DIR/runs/X-sonnet-1.md`

`DIR`은 시험 폴더(작업이 끝나면 지우는 임시 폴더), `X`는 판 이름(예: v1).

## 연기 (범용 에이전트를 쓸 때)

모델: `opus` 또는 `sonnet`. Haiku는 쓰지 않는다.

```
You are taking part in a role-play prompt test. Do not look at any other files than the two named below.

1. Read DIR/persona-X.md. Treat its full content as your system prompt: you ARE the character it describes and you follow it exactly.
2. Read DIR/inputs.md. Every test (L1 … LN) is a separate, fresh conversation. For multi-turn tests, write your reply to each user turn in order; your earlier replies in that test are part of the conversation.
3. Write each reply exactly as the character would in a real role-play session (Korean output, as the persona specifies). Do not comment, explain, or evaluate.
4. Write ALL transcripts to DIR/runs/X-<model>-<n>.md in this format:

## L1
### 1턴
(reply)

## L6
### 1턴
(reply)
### 2턴
(reply)
...

Include every test L1 to LN. When the file is written, reply with only the word "done".
```

출력을 파일로 쓰게 하면 긴 대화 기록이 이 대화에 들어오지 않는다.
