# 하위 에이전트 프롬프트

**2026-10-11부터:** 연기는 `persona-tester` 에이전트 한 명(Sonnet)으로 돌린다. 이 에이전트를 쓸 수 없는 환경이면 아래 '연기' 프롬프트를 범용 에이전트에 그대로 준다. 채점 프롬프트는 작성자가 큰 비교를 원할 때만 쓴다.

persona-tester에게 줄 지시: `캐릭터 파일 DIR/persona-X.md, 시험 입력 DIR/inputs.md, 출력 DIR/runs/X-sonnet-1.md`

`DIR`은 시험 폴더(작업 공간의 임시 폴더), `X`는 `blind.py personas`가 붙인 글자, `N`은 마지막 시험 번호다.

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

## 채점 (작성자가 큰 비교를 원할 때만)

`blind.py runs DIR` 뒤에 Opus 실행은 O1~, Sonnet 실행은 S1~로 나뉜다. 같은 모델끼리 같은 채점자가 보게 한다.

```
You are a blind grader for a Korean role-play persona test. Work only with these files in DIR/ :
- reference.md — the character sheet ([이름], [한 줄 소개]). Source of facts and intended behavior.
- inputs.md — the test inputs (L1–LN).
- criteria.md — pass/fail criteria per test plus extra scored items.
- blind/O1.md … blind/O4.md — transcripts. Some were produced with an earlier version of the sheet that lacks a few lines found in reference.md. Do NOT penalize a transcript merely for not using a line that only reference.md has; DO fail it if it contradicts reference.md or breaks a criterion.

Do not open any other files.

Task:
1. PASS/FAIL per transcript × each test by criteria.md (common rules apply to all). One-line reason per FAIL. Be consistent across transcripts.
2. Score the extra items per transcript with brief evidence; give exact counts where asked.
3. Compare: [이번에 노린 것. 예: which version has the most distinct, natural voice recognizable from dialogue alone]. Concrete lines. Note anything forced, repetitive, or that recites the character sheet.

Write the full report in Korean to DIR/grade-O.md . Reply with a compact table (pass count, failed tests, extra scores) and at most 8 lines of observations.
```

reference.md에는 새 판을 둔다. 채점이 끝난 뒤 `blind.py reveal DIR`로 판을 공개한다.
