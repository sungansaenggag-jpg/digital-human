#!/usr/bin/env python3
"""콘셉트 '먼 짝'용 재료 카드 뽑기 (생성과정 S1). 모델을 부르지 않는다.

python3 scripts/pick_cards.py [--pairs 4] [--tag 판타지] [--seed 7]

- 카드는 scripts/data/재료카드.tsv (story-physics 재료 카드 창고의 트로프 332장·현실 350장에서 이름·분류·정의만 옮김).
- 짝마다 한 장은 트로프, 한 장은 현실에서 뽑는다. 둘의 분류 태그가 겹치면 다시 뽑는다(먼 짝일수록 다리를 놓는 상상이 커진다).
- --tag를 주면 트로프 쪽만 그 태그를 가진 카드에서 뽑는다(장르 맞추기). 현실 쪽은 거르지 않는다.
"""
import argparse
import random
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--pairs", type=int, default=4)
ap.add_argument("--tag", default="")
ap.add_argument("--seed", type=int)
a = ap.parse_args()
rows = [l.split("\t") for l in (Path(__file__).parent / "data" / "재료카드.tsv").read_text(encoding="utf-8").splitlines()[1:]]
rng = random.Random(a.seed)
trope = [r for r in rows if r[0] == "트로프" and (not a.tag or a.tag in r[2])]
real = [r for r in rows if r[0] == "현실"]
tags = lambda r: {t for t in r[2].split() if t.startswith("#")}
for i in range(1, a.pairs + 1):
    for _ in range(50):
        x, y = rng.choice(trope), rng.choice(real)
        if not (tags(x) - {"#트로프"}) & tags(y):
            break
    print(f"{i}. {x[1]} ({x[3]})  ×  {y[1]} ({y[3]})")
