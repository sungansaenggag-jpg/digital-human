#!/usr/bin/env python3
"""콘셉트 '먼 짝'용 낱말 짝 뽑기 (생성과정 S1). 모델을 부르지 않는다.

python3 scripts/pick_pairs.py [--pairs 4] [--first 판타지] [--seed 7]

- 낱말은 scripts/data/낱말.txt (이 저장소의 자체 목록, 갈래별).
- 짝마다 서로 다른 갈래에서 한 낱말씩 뽑는다. 멀수록 다리를 놓는 상상이 커진다.
- --first를 주면 짝의 첫 낱말을 그 갈래에서 뽑는다(장르 맞추기).
"""
import argparse
import random
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--pairs", type=int, default=4)
ap.add_argument("--first", default="")
ap.add_argument("--seed", type=int)
a = ap.parse_args()
groups = {}
for line in (Path(__file__).parent / "data" / "낱말.txt").read_text(encoding="utf-8").splitlines():
    if line.strip() and not line.startswith("#") and ":" in line:
        k, v = line.split(":", 1)
        groups[k.strip()] = [w.strip() for w in v.split(",") if w.strip()]
rng = random.Random(a.seed)
for i in range(1, a.pairs + 1):
    g1 = a.first if a.first in groups else rng.choice(list(groups))
    g2 = rng.choice([g for g in groups if g != g1])
    print(f"{i}. {rng.choice(groups[g1])} ({g1})  ×  {rng.choice(groups[g2])} ({g2})")
