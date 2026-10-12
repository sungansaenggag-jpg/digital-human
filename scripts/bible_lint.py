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

8. (--layer N) 단계 점검: 과정 v0.3의 단계 지도에서 1~N단계의 절이 있고 비어 있지 않은지,
   4단계 이상이면 감정 표현표(6-2)에서 같은 낱말이 세 감정 이상의 신호 칸에 나오는지(감정 신호 겹침).

python3 scripts/bible_lint.py --layer 3 bibles/이름.md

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


STAGE = {1: "콘셉트 잡기", 2: "뿌리 세우기", 3: "살아온 길과 버릇", 4: "말투와 감정 입히기", 5: "행동 규칙 만들기", 6: "관계와 무대 세우기"}
LAYERS = {
    1: ["## 0.", "## 0-1.", "## 1."],
    2: ["## 2.", "### 3-0.", "## 4.", "## 5.", "## 6-1.", "## 7-1."],
    3: ["## 3.", "### 3-Z.", "### 3-Y.", "## 6.", "## 7."],
    4: ["## 6-2.", "## 8.", "## 10.", "## 11.", "## 11-1.", "## 12.", "## 13."],
    5: ["## 9.", "## 13-1.", "## 13-2.", "## 19.", "## 19-1."],
    6: ["## 14.", "## 15.", "## 16.", "## 17.", "## 18."],
}
CLICHE = ["붉어", "붉게", "두근", "심장", "갸웃", "떨린", "떨리", "눈물", "한숨"]
STOP = {"있다", "한다", "된다", "없다", "그리고", "조금", "더", "말이", "말을", "손을", "눈이", "얼굴이"}


SEXUAL = ["성적", "섹스", "알몸", "나체", "가슴을", "자위", "야한", "음란", "성인 장면", "성관계", "애무"]


def section_body(lines, head):
    out, inside = [], False
    sub = head.startswith("### ")
    for l in lines:
        if l.startswith(head):
            inside = True
            continue
        if inside and (l.startswith("## ") or l.startswith("# ") or (sub and l.startswith("### "))) and not (not sub and l.startswith("### ")):
            break
        if inside:
            out.append(l)
    return out


def layer_check(lines, upto):
    print(f"\n[8] 단계 점검 (1~{upto}단계)")
    for n in range(1, upto + 1):
        problems = []
        for head in LAYERS[n]:
            if not any(l.startswith(head) for l in lines):
                problems.append(f"{head.split(" ", 1)[1]} 없음")
                continue
            body = [l for l in section_body(lines, head)
                    if l.strip() and not l.startswith("|---") and not l.startswith("<!--")]
            rows = [l for l in body if l.startswith("|")]
            text = [l for l in body if not l.startswith("|")]
            if len("".join(text)) < 40 and len(rows) < 2:
                problems.append(f"{head.split(" ", 1)[1]} 비어 있음")
        if n == 2:
            ages = table_rows(lines, "### 3-0.")
            if ages and "지금" not in ages[-1][0] + (ages[-1][2] if len(ages[-1]) > 2 else ""):
                problems.append("나이 표 마지막 줄이 '지금'이 아님")
        if n == 3:
            z = " ".join(" ".join(r) for r in table_rows(lines, "### 3-Z."))
            for k in ("1년", "한 달", "일주일", "오늘"):
                if k not in z:
                    problems.append(f"3-Z에 '{k}' 줄 없음")
            y = [r for r in table_rows(lines, "### 3-Y.") if any(c for c in r)]
            if len(y) < 3:
                problems.append(f"3-Y 앞으로의 달력 {len(y)}줄 (3줄 이상)")
            minors = []
            for i, l in enumerate(lines):
                if l.startswith("### 3-") and not l.startswith(("### 3-0.", "### 3-Z.", "### 3-Y.")):
                    ages = [int(x) for x in re.findall(r"(\d+)\s*세", l)]
                    if ages and max(ages) < 18:
                        body = " ".join(x for x in section_body(lines, " ".join(l.split(" ")[:2]))
                                        if "않는다" not in x and "않고" not in x)  # 규칙 문장은 제외
                        hit = [w for w in SEXUAL if w in body]
                        if hit:
                            minors.append(f"{l[4:20]}({', '.join(hit)})")
            if minors:
                problems.append("미성년 시기 절에 성적인 낱말: " + "; ".join(minors))
        print(f"  {n}단계 {STAGE[n]}: " + ("; ".join(problems) if problems else "통과"))
    if upto >= 4:
        emo = table_rows(lines, "## 6-2.")
        cells = [" ".join(r[1:4]) for r in emo if len(r) >= 4]
        hits = {}
        for w in CLICHE:
            c = sum(1 for x in cells if w in x)
            if c >= 3:
                hits[w] = c
        words = {}
        for x in cells:
            for w in set(re.findall(r"[가-힣]{2,}", x)):
                w2 = re.sub(r"(이|가|을|를|은|는|에|로|고|다|며|게)$", "", w)
                if len(w2) >= 2 and w2 not in STOP:
                    words[w2] = words.get(w2, 0) + 1
        common = {w: c for w, c in words.items() if c >= 3}
        print(f"  감정 신호 겹침 (6-2, 감정 {len(cells)}개): "
              + (", ".join(f"{w} {c}" for w, c in {**hits, **common}.items()) if (hits or common) else "없음"))


def check(path: Path, upto: int = 0) -> None:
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
        if l.startswith("### 3-") and not l.startswith(("### 3-0.", "### 3-Z.", "### 3-Y.")):
            if title:
                chunks.append((title, cur))
            title, cur = l, []
        elif (l.startswith("## ") or l.startswith(("### 3-Z.", "### 3-Y."))) and title:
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
    if upto:
        layer_check(lines, upto)
    print()


if __name__ == "__main__":
    args = sys.argv[1:]
    upto = 0
    if "--layer" in args:
        i = args.index("--layer")
        upto = int(args[i + 1])
        del args[i:i + 2]
    if not args:
        print(__doc__)
        sys.exit(1)
    for a in args:
        check(Path(a), upto)
