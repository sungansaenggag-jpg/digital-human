#!/usr/bin/env python3
"""저장소 전체 점검. 모델을 부르지 않는다. 도우미가 무엇이든 고친 뒤 한 번 돌린다.

python3 도우미_점검도구/전체_점검.py

한 번에 다섯 가지를 본다. 모두 통과하면 '전체 통과', 아니면 걸린 것을 출력하고 1로 끝난다.
1. 경로: 문서에 적힌 파일·폴더 경로가 실제로 있는가 (경로_점검.py)
2. 공통 규칙: 페르소나의 ROLE·CONSTRAINTS가 가이드 1장 원문과 같은가 (공통규칙_점검.py)
3. 옛말: 이름을 바꾸거나 지운 말이 남아 있는가 (아래 OLD_WORDS)
4. 목록: 각 폴더의 파일이 README 폴더 표에 모두 적혀 있는가
5. 지침 쓰는 법: 도우미_지침의 파일에 강조어(절대, 반드시, 대문자 영어)가 있는가 (돕는 방법 6장)
   그리고 돕는_방법.md의 '판'이 '바뀐 것'의 마지막 판과 같은가

이름을 바꾸거나 지울 때는 옛말을 OLD_WORDS에 더한다. 그래야 다음에 남은 것을 이 점검이 잡는다.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent

# 옛말: (찾을 말, 대신 쓸 말). 바뀐 것 기록과 회고, 세션원문, 가이드·사전·페르소나 원문, 13개 기준 원문은 보지 않는다.
OLD_WORDS = [
    ("창작자_성향", "창작자_프로필"),
    ("작가_성향", "창작자_프로필"),
    ("작업방식/", "도우미_지침/"),
    ("탄생기록", "세션원문"),
    ("점검도구/", "도우미_점검도구/"),
    ("support/", "도우미_지침/"),
    ("personas/", "페르소나_아카이브/"),
    ("guide/", "페르소나_설계방법/"),
    ("autogen/", "(보관 브랜치)"),
    ("bibles/", "(지움)"),
    ("tests/", "(지움)"),
    ("분량_세기", "(지움)"),
    ("작가", "창작자"),
]
SKIP_FILES = {"페르소나_가이드.md", "상세항목_사전.md", "프롬프트_점검기준.md"}
SKIP_DIRS = {".git", "세션원문", "회고", "페르소나_아카이브"}
README_DIRS = ["페르소나_아카이브", "페르소나_설계방법", "도우미_지침", "도우미_점검도구"]
EMPHASIS = re.compile(r"절대|반드시|\b(?!YYYY\b)[A-Z]{4,}\b")


def docs():
    for p in sorted(ROOT.rglob("*.md")):
        rel = p.relative_to(ROOT)
        if any(d in SKIP_DIRS for d in rel.parts[:-1]) or p.name in SKIP_FILES:
            continue
        yield p, rel


def run(name):
    r = subprocess.run([sys.executable, str(HERE / name)], capture_output=True, text=True, cwd=ROOT)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def check_old_words():
    bad = []
    for p, rel in docs():
        in_log = False
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("## "):
                in_log = line.strip() in ("## 바뀐 것",)
            if in_log or "보관" in line or "→" in line or "옛 " in line:
                continue
            for old, new in OLD_WORDS:
                if old == "작가" and ("세계 최고의 작가" in line or "작가라서" in line):
                    continue
                if re.search(r"(?<![가-힣A-Za-z_])" + re.escape(old), line):
                    bad.append(f"{rel}:{n}  '{old}' → '{new}'")
    return bad


def check_readme_list():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    bad = []
    for d in README_DIRS:
        for p in sorted((ROOT / d).iterdir()):
            if p.name.startswith(".") or p.name == "__pycache__":
                continue
            name = p.name + ("/" if p.is_dir() else "")
            if d == "페르소나_아카이브" and p.suffix == ".md" and p.name != "목록.md":
                continue  # 페르소나 파일은 목록.md가 맡는다
            if f"`{name}`" not in readme and f"`{p.name}`" not in readme:
                bad.append(f"README에 없음: {d}/{name}")
    return bad


def check_guidance():
    bad = []
    for p in sorted((ROOT / "도우미_지침").glob("*.md")):
        if p.name in SKIP_FILES:
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("- v") or "강조" in line:
                continue
            m = EMPHASIS.search(line)
            if m:
                bad.append(f"도우미_지침/{p.name}:{n}  강조어 '{m.group(0)}'")
    s = (ROOT / "도우미_지침" / "돕는_방법.md").read_text(encoding="utf-8")
    cur = re.search(r"\*\*판:\*\* (v[\d.]+)", s)
    vers = re.findall(r"^- (v[\d.]+) \(", s, re.M)
    if cur and vers and cur.group(1) != vers[-1]:
        bad.append(f"돕는_방법.md: 판 {cur.group(1)} ≠ 바뀐 것의 마지막 {vers[-1]}")
    return bad


def main():
    results = []
    ok, out = run("경로_점검.py")
    results.append(("1 경로", [] if ok else out.splitlines()[1:]))
    ok, out = run("공통규칙_점검.py")
    results.append(("2 공통 규칙", [] if ok else [l for l in out.splitlines() if not l.startswith("✓")]))
    results.append(("3 옛말", check_old_words()))
    results.append(("4 README 목록", check_readme_list()))
    results.append(("5 지침 쓰는 법", check_guidance()))
    failed = False
    for name, bad in results:
        if bad:
            failed = True
            print(f"[걸림] {name}")
            for b in bad:
                print("  " + b)
        else:
            print(f"[통과] {name}")
    print("전체 통과" if not failed else "걸린 것을 고친 뒤 다시 돌린다")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
