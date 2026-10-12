#!/usr/bin/env python3
"""바이블 정적 점검. 모델을 부르지 않는다.

python3 scripts/bible_lint.py bibles/사토하나.md [다른 파일 …]

찾는 것
1. 빠진 절: 양식 v4(v3 + 0-1, 6-1, 6-2, 7-1, 13-1, 16-1, 16-2, 19-1), v3(0~21, 1부·2부, 3-0 나이 표)
   또는 v2(0~19, 15-2)와 0절의 '이 인물만의 것'.
2. 나이 표: 나이 열의 첫 숫자가 뒤로 갈수록 줄어드는 줄(계산 실수 후보).
3. 연대기: 3-1 이후의 절 가운데 '여기서 생긴' 칸이 없는 절(지금 행동의 기원이 빠짐),
   인용(>)도 숫자도 없는 절(구체성이 낮은 후보).
4. 연결표: 상태가 '없음'인 줄, '캐릭터 파일에만'인 줄.
5. 대기 중인 [제안]: 아직 고르지 않은 제안의 수와 위치.
7. (v4) 꼬리표 풀이 10개 이상인지, 끌림 설계표의 행동 칸이 빈 줄, 명장면의 압박 선택 수,
   압축 손실 표의 '찾을 말'이 캐릭터 파일에 없는 줄.
6. 캐릭터 파일 대조: 바이블의 '미정' 항목에 적힌 말이 캐릭터 파일에 확정처럼 들어갔는지는
   자동으로 판단하기 어려워, 캐릭터 파일 경로만 확인한다.

결과는 고칠 후보일 뿐이다. 조용한 시기의 짧은 절은 '여기서 생긴'이 없어도 된다.
"""
import re
import sys
from pathlib import Path

SECTIONS_V2 = [f"## {n}." for n in range(0, 20)] + ["### 3-0.", "## 15-2."]
SECTIONS_V3 = [f"## {n}." for n in range(0, 22)] + ["### 3-0.", "# 1부", "# 2부"]
SECTIONS_V4 = SECTIONS_V3 + [f"## {s}." for s in ("0-1", "6-1", "6-2", "7-1", "13-1", "16-1", "16-2", "19-1")]


def table_rows(lines, head):
    """head로 시작하는 절의 표 본문 줄(머리줄·구분줄 제외)을 셀 목록으로 돌려준다."""
    rows, inside, seen_sep = [], False, False
    for l in lines:
        if l.startswith(head):
            inside = True
            continue
        if inside and l.startswith("## "):
            break
        if inside and l.startswith("|"):
            if l.startswith("|---"):
                seen_sep = True
                continue
            if seen_sep:
                rows.append([c.strip() for c in l.strip().strip("|").split("|")])
        elif inside and seen_sep and not l.strip():
            seen_sep = False
    return rows


def check(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    print(f"===== {path.name} =====\n")

    v4 = "양식 v4" in text
    v3 = v4 or "양식 v3" in text
    sections = SECTIONS_V4 if v4 else SECTIONS_V3 if v3 else SECTIONS_V2
    link_head = "## 19." if v3 else "## 17."

    # 1. 빠진 절
    missing = [s for s in sections if not any(l.startswith(s) for l in lines)]
    if "이 인물만의 것" not in text:
        missing.append("0절 '이 인물만의 것'")
    print(f"[1] 빠진 절 (양식 {'v4' if v4 else 'v3' if v3 else 'v2'})")
    print("  " + (", ".join(missing) if missing else "없음"))

    # 2. 나이 표
    print("\n[2] 나이 표에서 앞 줄보다 나이가 줄어드는 줄")
    probs, prev, in_table = [], None, False
    for i, l in enumerate(lines, 1):
        if l.startswith("### 3-0."):
            in_table = True
            continue
        if in_table and l.startswith("### "):
            break
        if in_table and l.startswith("|") and not l.startswith("|---") and "시기" not in l:
            cells = [c.strip() for c in l.strip("|").split("|")]
            if len(cells) >= 2:
                m = re.search(r"\d[\d,]*", cells[1])
                if m:
                    age = int(m.group().replace(",", ""))
                    if prev is not None and age < prev:
                        probs.append(f"  {i}행: {cells[0]} {cells[1]} (앞 줄 {prev})")
                    prev = age
    print("\n".join(probs) if probs else "  없음")

    # 3. 연대기 절
    print("\n[3] 연대기 절 점검")
    chunks, cur, title = [], [], None
    for l in lines:
        if l.startswith("### 3-") and not l.startswith("### 3-0."):
            if title:
                chunks.append((title, cur))
            title, cur = l, []
        elif l.startswith("## ") and title:
            chunks.append((title, cur))
            title, cur = None, []
        elif title:
            cur.append(l)
    if title:
        chunks.append((title, cur))
    no_origin = [t for t, c in chunks if not any("여기서 생긴" in x for x in c)]
    flat = [t for t, c in chunks
            if not any(x.lstrip().startswith(">") for x in c) and not any(re.search(r"\d", x) for x in c)]
    print(f"  절 {len(chunks)}개")
    print("  '여기서 생긴'이 없는 절: " + (", ".join(t[4:].split(" ")[0] for t in no_origin) if no_origin else "없음"))
    print("  인용도 숫자도 없는 절: " + (", ".join(t[4:].split(" ")[0] for t in flat) if flat else "없음"))

    # 4. 연결표
    print("\n[4] 연결표에서 손볼 줄")
    in_link, rows = False, []
    for i, l in enumerate(lines, 1):
        if l.startswith(link_head):
            in_link = True
            continue
        if in_link and l.startswith("## "):
            break
        if in_link and l.startswith("|") and ("없음" in l.split("|")[-2] or "캐릭터 파일에만" in l):
            rows.append(f"  {i}행: {l[:90]}")
    print("\n".join(rows) if rows else "  없음")

    # 5. 대기 중인 제안
    print("\n[5] 아직 고르지 않은 [제안]")
    pend = [i for i, l in enumerate(lines, 1)
            if re.search(r"\[제안(?! 채택)[\]:]", l) and "아직 고르지 않은" not in l]
    print(f"  {len(pend)}곳" + (f" (행: {', '.join(map(str, pend[:20]))})" if pend else ""))

    # 6. 캐릭터 파일
    m = re.search(r"`\.\./personas/([^`]+)`", text)
    print("\n[6] 캐릭터 파일")
    persona = None
    if m:
        p = path.parent.parent / "personas" / m.group(1)
        print(f"  {p.relative_to(path.parent.parent)}: " + ("있음" if p.exists() else "없음"))
        if p.exists():
            persona = p.read_text(encoding="utf-8")
    else:
        print("  바이블 머리에 캐릭터 파일 경로가 없음")

    # 7. v4 장치
    if v4:
        print("\n[7] v4 장치")
        tags = [r for r in table_rows(lines, "## 0-1.") if len(r) >= 2 and r[1]]
        print(f"  꼬리표 풀: {len(tags)}개" + ("" if len(tags) >= 10 else " (10개 미만)"))
        kinds = {r[0] for r in tags}
        miss = [k for k in ("외형", "말", "버릇", "태도") if not any(k in x for x in kinds)]
        if miss:
            print("  꼬리표 종류 빠짐: " + ", ".join(miss))
        attr = table_rows(lines, "## 7-1.")
        empty = [r[1][:20] for r in attr if len(r) >= 4 and not r[3]]
        print("  끌림 설계표 행동 칸 빈 줄: " + (", ".join(empty) if empty else "없음"))
        scenes = table_rows(lines, "## 13-1.")
        press = sum(1 for r in scenes if len(r) >= 5 and r[4] and r[4] not in ("-", "아니오", "없음"))
        print(f"  명장면: {len(scenes)}개, 압박 선택 {press}개" + ("" if len(scenes) >= 10 and press >= 3 else " (10개·3개 미만)"))
        loss = table_rows(lines, "## 19-1.")
        if persona is None:
            print(f"  압축 손실 표: {len(loss)}줄 (캐릭터 파일이 없어 대조 못 함)")
        else:
            lost = []
            for r in loss:
                if len(r) >= 3 and r[2]:
                    words = [w.strip() for w in re.split(r"[,/]", r[2]) if w.strip()]
                    if words and not any(w in persona for w in words):
                        lost.append(f"{r[0]}·{r[1][:20]} ({r[2][:30]})")
            print(f"  압축 손실 표 {len(loss)}줄, 캐릭터 파일에 없는 줄: " + ("; ".join(lost) if lost else "없음"))
    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for a in sys.argv[1:]:
        check(Path(a))
