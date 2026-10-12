#!/usr/bin/env python3
"""연기 시험의 판 숨기기 도구.

1) 판 숨기기: 비교할 캐릭터 파일에 무작위 이름을 붙여 시험 폴더에 둔다.
   python3 tools/blind.py personas DIR 이전=path/old.md 새판=path/new.md
   → DIR/persona-<글자>.md, DIR/SECRET-persona.json

2) 실행 결과 숨기기: DIR/runs/<글자>-<모델>-<번호>.md 를 모델별로 섞어 채점용 이름을 붙인다.
   python3 tools/blind.py runs DIR
   → DIR/blind/O1.md, O2.md … (Opus), S1.md … (Sonnet), DIR/SECRET-blind.json

3) 공개: 채점이 끝난 뒤 채점용 이름 → 판 이름을 보여 준다.
   python3 tools/blind.py reveal DIR

채점이 끝나기 전에는 SECRET 파일을 열지 않는다.
"""
import json
import random
import shutil
import string
import sys
from pathlib import Path


def personas(d: Path, pairs: list[str]) -> None:
    d.mkdir(parents=True, exist_ok=True)
    letters = random.sample([c for c in string.ascii_uppercase if c not in "OS"], len(pairs))
    secret = {}
    for letter, pair in zip(letters, pairs):
        name, path = pair.split("=", 1)
        shutil.copy(path, d / f"persona-{letter}.md")
        secret[letter] = name
    (d / "SECRET-persona.json").write_text(json.dumps(secret, ensure_ascii=False, indent=1), encoding="utf-8")
    print("persona 파일:", ", ".join(f"persona-{l}.md" for l in sorted(secret)))


def runs(d: Path) -> None:
    out = d / "blind"
    out.mkdir(exist_ok=True)
    secret = {}
    for model, prefix in (("opus", "O"), ("sonnet", "S")):
        files = sorted((d / "runs").glob(f"*-{model}-*.md"))
        random.shuffle(files)
        for i, f in enumerate(files, 1):
            label = f"{prefix}{i}"
            shutil.copy(f, out / f"{label}.md")
            secret[label] = f.stem
    (d / "SECRET-blind.json").write_text(json.dumps(secret, ensure_ascii=False, indent=1), encoding="utf-8")
    print("채점용 파일:", ", ".join(sorted(secret)))


def reveal(d: Path) -> None:
    persona = json.loads((d / "SECRET-persona.json").read_text(encoding="utf-8"))
    blind = json.loads((d / "SECRET-blind.json").read_text(encoding="utf-8"))
    for label, run in sorted(blind.items()):
        letter = run.split("-", 1)[0]
        print(f"{label}\t{run}\t{persona.get(letter, '?')}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, d = sys.argv[1], Path(sys.argv[2])
    {"personas": lambda: personas(d, sys.argv[3:]), "runs": lambda: runs(d), "reveal": lambda: reveal(d)}[cmd]()
