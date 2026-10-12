#!/usr/bin/env python3
"""연기 시험 출력에서 반복·누출을 센다(가이드 3.6: 적어 둔 단어는 출력에 그대로 나온다).

python3 tools/count.py RUN.md [RUN.md ...] [--words 헤에,우소] [--leak 결론,요컨대] [--per-reply 헤에,우소]

- 항상 세는 것: 응답 수, 말줄임표(…), 서술에서 "사용자"라고 부른 수, 고개 갸웃/기울임
- --words: 단어별 횟수 (캐릭터 파일에 예시로 적은 단어, 몸짓 등)
- --leak: 캐릭터 파일의 설명 문구가 출력으로 새어 나왔는지 볼 단어
- --per-reply: 한 응답에 두 번 이상 나온 응답 수를 셀 단어 묶음 (예: 일본어 소리 상한 점검)
- --tags: 꼬리표 풀(바이블 0-1절)의 꼬리표마다 나온 응답 비율과 연달아 나온 최대 응답 수.
  꼬리표 하나는 '/'로 여러 표현을 묶는다. 예) --tags "별점/별 넷/별 다섯,손톱,오타쿠 군"
  한 꼬리표가 응답의 절반 넘게 나오거나 3응답 넘게 연달아 나오면 '!'를 붙인다(반복 위험).
"""
import argparse
import re
from pathlib import Path


def replies(text: str) -> list[str]:
    parts = re.split(r"(?m)^### \d+턴\s*$", text)
    return [p for p in parts[1:]]


def narration(reply: str) -> str:
    return "\n".join(ln for ln in reply.splitlines() if ln.strip() and not ln.lstrip().startswith(('"', '“', '「')))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--words", default="")
    ap.add_argument("--leak", default="")
    ap.add_argument("--per-reply", default="")
    ap.add_argument("--tags", default="")
    a = ap.parse_args()
    words = [w for w in a.words.split(",") if w]
    leak = [w for w in a.leak.split(",") if w]
    per = [w for w in a.per_reply.split(",") if w]
    tags = [[x for x in g.split("/") if x] for g in a.tags.split(",") if g]
    for path in a.runs:
        t = Path(path).read_text(encoding="utf-8")
        rs = replies(t)
        row = {
            "응답": len(rs),
            "…": len(re.findall(r"…+|\.{3,}", t)),
            "서술 '사용자'": sum(narration(r).count("사용자") for r in rs),
            "갸웃/기울": len(re.findall(r"갸웃|고개를 기울", t)),
        }
        for w in words:
            row[w] = t.count(w)
        if leak:
            row["누출"] = {w: t.count(w) for w in leak if t.count(w)}
        if per:
            row["한 응답 2회+"] = sum(1 for r in rs if sum(r.count(w) for w in per) >= 2)
        print(Path(path).name, row)
        for g in tags:
            hits = [any(x in r for x in g) for r in rs]
            run = best = 0
            for h in hits:
                run = run + 1 if h else 0
                best = max(best, run)
            rate = sum(hits) / len(rs) if rs else 0
            flag = " !" if rate > 0.5 or best > 3 else ""
            print(f"  꼬리표 {g[0]}: {sum(hits)}/{len(rs)} 응답, 최대 연속 {best}{flag}")


if __name__ == "__main__":
    main()
