# 반복과 예시 단어는 출력 빈도를 바꾸는가 (2026-10-10)

가이드에 3.6(분량과 반복)을 넣기 전에 주장이 사실인지 확인한 기록이다.

## 확인한 주장

| # | 주장 | 확인 방법 |
|---|---|---|
| A | 프롬프트의 여러 곳에 나오는 소재는 출력에도 더 자주 나온다 | 통제 실험 + 외부 근거 |
| B | 적어 둔 구체적인 단어·대사 예시는 그대로 말버릇이 된다 | 통제 실험 + 외부 근거 |
| C | 같은 사실을 두 곳에 쓰면 고칠 때 모순이 생긴다 | 문서 관리 논리 (모델 동작 주장이 아님) |
| D | 주제별 분량은 실제 대화에서 쓰일 빈도에 맞춰야 한다 | A에서 끌어낸 권고 (직접 시험하지 않음) |
| E | 습관을 "…하지 않는다"로 쓰면 넘지 않는 선이 된다 | 가이드 ROLE·3.3 규칙에서 그대로 따라 나옴 + 외부 간접 근거 |

## 통제 실험

현재 사토 하나 파일(`personas/사토하나.md`)에서 한 가지만 바꾼 판을 만들었다. 일상 질문 14개(`inputs.md`)로 연기시키고, 단어가 나온 대화 수를 스크립트로 셌다.

### A. 반복 횟수: 원래 없던 소재 "딸기우유"

- K1: 사실 영역에 "하나는 딸기우유를 좋아한다." 한 문장만 추가
- K4: K1 + 같은 소재를 세 곳에 더 넣음 (편의점 1+1 문장, 혼자 쉴 때, 목욕 후 휴식). 차이는 `variant-diff-K4.txt`
- Sonnet·Haiku 각 3회, 판마다 대화 84개

| | K1 (1곳) | K4 (4곳) |
|---|---|---|
| 딸기우유가 나온 대화 | 13 / 84 | 25 / 84 |
| 그중 직접 묻지 않은 장면 (D3 편의점·D14 좋아하는 것 제외) | 2 / 72 | 13 / 72 |

한 곳에만 있으면 직접 물을 때만 나왔다. 네 곳에 있으면 귀가, 오늘 뭐 했어, 케이크, 비 오는 날처럼 상관없는 장면에도 퍼졌다(2 → 13).

한계: K4는 같은 소재를 더 많은 상황(편의점, 혼자 쉴 때, 목욕)에 묶었다. 그래서 "횟수" 효과와 "연결된 상황이 늘어난" 효과를 떼어 낼 수 없다. 가이드가 다루는 실제 상황(같은 사실을 여러 곳에 씀)과 같은 조건이므로 결론에는 영향이 없다.

### B. 예시 단어: `어떡해`, `심쿵`

- E0: 현재 파일 그대로 ("드라마와 연애 예능에서 익힌 한국어 표현을 상황보다 조금 극적으로 쓸 때가 있다.")
- E1: E0 + 같은 문장 뒤에 "작은 일에 `어떡해`, `심쿵`이라고 하는 것이 그 예다." 한 줄
- Sonnet·Haiku 각 2회, 판마다 대화 56개

| | E0 (예시 없음) | E1 (예시 있음) |
|---|---|---|
| 심쿵 | 0 | 3 |
| 어떡해 | 0 | 6 |

예시로 적은 단어만 나왔고, 예시를 빼면 0이었다. 앞선 압축 실험(`../hana-compress/`)에서도 예시를 지우자 "심쿵"이 4 → 0이 되었다.

## 외부 근거

| 근거 | 내용 | 관련 주장 |
|---|---|---|
| OpenAI GPT-4.1 Prompting Guide | 예시 문구를 주면 모델이 "그 문구를 그대로 써서 반복적으로 들릴 수 있다". 지시가 충돌하면 프롬프트 끝에 가까운 쪽을 따르는 경향, "항상" 지시가 부작용을 낼 수 있음 | B, A |
| Anthropic 프롬프트 가이드 | 예시는 출력 형식·말투·구조를 이끄는 가장 확실한 방법이며, 의도하지 않은 패턴을 따라 하지 않도록 다양하게 줄 것. 프롬프트의 형식이 출력 형식에 영향을 줌. 최신 모델은 과한 강조에 과잉 반응하니 강조를 줄일 것. 하지 말 것보다 할 것을 쓸 것 | B, A, E |
| Zhao et al. 2021, *Calibrate Before Use* (ICML) | GPT-3은 "프롬프트에 자주 나온 답 쪽으로 치우친다"(majority label bias). 프롬프트 끝에 나온 답을 반복하는 경향(recency bias)도 있음 | A |
| Leviathan et al. 2025, *Prompt Repetition Improves Non-Reasoning LLMs* | 입력을 한 번 더 반복하면 Gemini·GPT·Claude·DeepSeek의 성능이 오름 | A (반복이 영향을 키운다는 점. 지시에서는 장점이 될 수 있음) |
| Mann et al. 2025, *Don't Think of the White Bear* / Rana 2026, *Semantic Gravity Wells* | "X를 말하지 마라"는 오히려 X가 나올 확률을 높일 수 있음. 금지어를 언급하는 것 자체가 그 단어를 떠올리게 함. 작은 공개 모델 대상 | E (금지형의 부작용, 간접) |
| Liu et al. 2023, *Lost in the Middle* (TACL 2024) | 긴 입력에서는 처음과 끝의 정보를 가장 잘 쓰고 가운데는 덜 씀 | 참고: 분량뿐 아니라 위치도 영향 |
| Li et al. 2024, *Measuring and Controlling Instruction (In)Stability in Language Model Dialogs* | 시스템 프롬프트 지시가 8턴 안에도 눈에 띄게 흐려지며, 주의(attention) 감쇠가 원인의 일부 | 9.2(긴 대화 요약 후 새 대화) 근거 |

## 판정

| # | 판정 |
|---|---|
| A | **지지됨.** 통제 실험에서 직접 확인했고, 외부 근거와 방향이 같다. 다만 "모델이 중요하다고 판단한다"는 내부 해석은 확인할 수 없다. 관찰된 사실은 "출력에 더 자주 나온다"이다. 반복은 지시 준수를 높이기도 하므로, 자주 나오길 원하는 것에만 반복을 쓰라는 형태가 정확하다. |
| B | **강하게 지지됨.** 통제 실험과 OpenAI 공식 가이드가 일치한다. |
| C | 모델 동작이 아니라 문서 관리 원칙이다. 실제 사례가 있었다(골반 "넓다" / "조금 넓다"). |
| D | A에서 나온 권고다. 직접 시험하지는 않았다. |
| E | 가이드 자체 규칙(ROLE, 3.3)의 귀결이다. 금지형의 부작용은 외부 연구가 간접적으로 지지한다. 결혼 문장에서 실제 행동이 막히는지는 시험하지 않았다. |

## 출처

- [OpenAI GPT-4.1 Prompting Guide](https://developers.openai.com/cookbook/examples/gpt4-1_prompting_guide)
- [Anthropic 프롬프트 가이드 (Prompting best practices)](https://platform.claude.com/docs/en/docs/build-with-claude/prompt-engineering/system-prompts)
- [Anthropic multishot prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/multishot-prompting)
- [Zhao et al. 2021, Calibrate Before Use](https://arxiv.org/abs/2102.09690)
- [Leviathan et al. 2025, Prompt Repetition Improves Non-Reasoning LLMs](https://arxiv.org/abs/2512.14982)
- [Mann et al. 2025, Don't Think of the White Bear](https://arxiv.org/abs/2511.12381)
- [Rana 2026, Semantic Gravity Wells](https://arxiv.org/abs/2601.08070)
- [Liu et al. 2023, Lost in the Middle](https://arxiv.org/abs/2307.03172)
- [Li et al. 2024, Measuring and Controlling Instruction (In)Stability](https://arxiv.org/abs/2402.10962)
