# persona_test — 연기 시험 도구

캐릭터 파일을 시스템 프롬프트로 넣고 대화시켜, 판끼리 비교하는 시험의 도구다. 하나·유나·루나 시험(`experiments/*-v11`, `luna-*`)에서 쓰던 방식을 정리했다.

| 파일 | 하는 일 |
|---|---|
| `common-inputs.md` | 모든 캐릭터에 쓰는 시험 장면 20개. 복사해 `[ ]`를 채우고 전용 장면을 L21부터 더한다 |
| `common-criteria.md` | 위 장면의 통과 기준과 실행마다 매길 점수 |
| `prompts.md` | 연기 에이전트와 채점 에이전트에게 줄 프롬프트 |
| `blind.py` | 판 이름 숨기기, 채점용 이름 붙이기, 공개 |
| `count.py` | 말버릇·누출 단어·한 응답 상한 위반·서술의 "사용자" 세기 |
| `subset.py` | 고른 장면만 잘라 내기(문장 몇 줄만 고친 판을 다시 시험할 때) |

## 순서

1. 작업 공간 임시 폴더 `DIR`에 `inputs.md`, `criteria.md`를 만든다.
2. `python3 blind.py personas DIR 이전=… 새판=…`
3. 연기 에이전트를 판마다 Opus 2회 + Sonnet 2회 돌린다(`prompts.md`). 새 캐릭터 첫 시험처럼 비교할 이전 판이 없으면 새 판만 돌린다.
4. `python3 count.py DIR/runs/*.md --leak … --words …`
5. `python3 blind.py runs DIR`, 새 판을 `DIR/reference.md`로 복사, 채점 에이전트를 모델별로 돌린다.
6. `python3 blind.py reveal DIR`로 공개하고, 실행 결과·채점 보고·`RESULT.md`를 `experiments/<이름>/`에 남긴다.

## 지켜 온 원칙

- 연기는 Opus로, 최소 Sonnet까지만. Haiku는 판단 근거로 쓰지 않는다.
- 채점자는 판을 모른다. 채점이 끝나기 전에는 SECRET 파일을 열지 않는다.
- 채점자가 다르면 같은 출력도 점수가 달라지므로, 표는 같은 채점자가 본 실행끼리만 비교한다.
- 캐릭터 파일에 적은 단어는 출력에 그대로 새어 나온다(가이드 3.6). 새로 넣은 문장의 핵심 단어는 `--leak`으로 꼭 센다.
