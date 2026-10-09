#!/usr/bin/env python3
"""personas/ 안의 모든 캐릭터 파일이 가이드 1장의 CONSTRAINTS 원문과
한 글자도 다르지 않은지 검사한다.

사용법:  python3 scripts/check_constraints.py
결과:    모두 같으면 0, 하나라도 다르면 1로 끝난다.
"""
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE = ROOT / "guide" / "persona-guide.md"
PERSONAS = ROOT / "personas"


def constraints_block(text: str) -> str | None:
    """'# CONSTRAINTS' 제목부터 다음 '---' 줄 또는 다음 '# ' 제목 전까지를 꺼낸다."""
    m = re.search(r"^# CONSTRAINTS[ \t]*$(.*?)(?=^---[ \t]*$|^# (?!CONSTRAINTS))",
                  text, re.M | re.S)
    if not m:
        return None
    lines = [ln.rstrip() for ln in m.group(1).strip().splitlines()]
    return "\n".join(ln for ln in lines if ln)


def template_constraints() -> str:
    text = GUIDE.read_text(encoding="utf-8")
    # 1장 마스터 템플릿은 '## 1.' 다음에 나오는 첫 번째 코드 블록이다.
    sec = text.split("## 1. 마스터 템플릿", 1)[1]
    block = re.search(r"```markdown\n(.*?)```", sec, re.S).group(1)
    found = constraints_block(block)
    if not found:
        sys.exit("가이드 1장에서 CONSTRAINTS를 찾지 못했습니다.")
    return found


def main() -> int:
    ref = template_constraints()
    files = sorted(p for p in PERSONAS.glob("*.md") if p.name != "README.md")
    if not files:
        print("personas/ 에 검사할 캐릭터 파일이 없습니다.")
        return 0

    bad = 0
    for path in files:
        got = constraints_block(path.read_text(encoding="utf-8"))
        if got is None:
            print(f"✗ {path.name}: CONSTRAINTS 영역이 없습니다.")
            bad += 1
        elif got != ref:
            print(f"✗ {path.name}: 가이드 원문과 다릅니다.")
            for line in difflib.unified_diff(ref.splitlines(), got.splitlines(),
                                             "가이드", path.name, lineterm="", n=0):
                print("    " + line)
            bad += 1
        else:
            print(f"✓ {path.name}")

    print(f"\n{len(files)}개 중 {len(files) - bad}개 일치")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
