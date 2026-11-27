#!/usr/bin/env python3
"""문서 안에 적힌 파일·폴더 경로가 실제로 있는지 점검한다. 모델을 부르지 않는다.

python3 도우미_점검도구/경로_점검.py

- 저장소의 모든 .md 파일에서 `백틱` 안에 적힌 경로(.md, .py로 끝나거나 /가 들어간 것)를 찾는다.
- 그 문서가 있는 폴더 기준, 그리고 저장소 맨 위 기준으로 찾아보고, 둘 다 없으면 출력한다.
- 경로 없이 파일 이름만 적혔으면(예: `돕는_방법.md`) 저장소 어디에든 그 이름이 있는지 본다.
- 저장소 밖 경로(~나 /로 시작), 자리표시(YYYY, 인물이름, 이름.md 같은 것)와, 보관 브랜치나 이름 바꾼 기록(줄에 '보관' 또는 '→')은 건너뛴다.
- 결과가 없으면 '통과'. 이름이나 위치를 바꾼 뒤 옛 경로가 남았는지 찾는 데 쓴다.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "세션원문", "회고", "외부검토"}  # 회고: 지난 기록이라 지운 경로가 남아도 둠. 외부검토: 다른 모델이 쓴 원문 그대로 둠
LEGACY_ROOTS = {"스탯_검증", "페르소나_커스터마이징"}  # 정리 전 원본의 문서와 경로는 보관한다.
PLACEHOLDER = re.compile(r"^~|^/|YYYY|인물이름|이름\.|이름/|○|<|>|\*|…|\.\.\.$|^python3 ")
TOKEN = re.compile(r"`([^`\n]+)`")

def looks_like_path(t):
    t = t.strip()
    if " " in t or PLACEHOLDER.search(t):
        return False
    return t.endswith((".md", ".py")) or "/" in t

NAMES = None

def exists(doc, t):
    global NAMES
    t = t.rstrip("/")
    if (doc.parent / t).exists() or (ROOT / t).exists():
        return True
    if "/" not in t:
        if NAMES is None:
            NAMES = {p.name for p in ROOT.rglob("*") if ".git" not in p.parts}
        return t in NAMES
    return False

def main():
    bad = []
    for doc in sorted(ROOT.rglob("*.md")):
        parts = doc.relative_to(ROOT).parts
        if parts[0] in LEGACY_ROOTS or any(p in SKIP_DIRS for p in parts):
            continue
        for n, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            if "보관" in line or "→" in line:
                continue
            for t in TOKEN.findall(line):
                if looks_like_path(t) and not exists(doc, t):
                    bad.append(f"{doc.relative_to(ROOT)}:{n}  `{t}`")
    if bad:
        print("없는 경로:")
        print("\n".join(bad))
        sys.exit(1)
    print("통과")

if __name__ == "__main__":
    main()
