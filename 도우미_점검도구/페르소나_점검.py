#!/usr/bin/env python3
"""캐릭터 파일 정적 점검. 모델을 부르지 않고, 연기 시험에서 실제로 문제가 됐던 문장 유형을 미리 찾는다.

python3 도우미_점검도구/페르소나_점검.py 페르소나_아카이브/보아핸콕.md [다른 파일 …]

찾는 것 (근거는 지난 시험 기록, 깃 기록에 있음)
0. 얇은 영역: 같은 폴더의 다른 캐릭터보다 눈에 띄게 적은 영역. 예: 핸콕 외형 7줄(다른 캐릭터 15~33줄).
1. 몰린 단어: 한 영역에 같은 말이 여러 번 나오면 출력이 그쪽으로 쏠린다(가이드 3.6). 예: 루나 말투 영역의 "짧은" 8번.
2. 예시 단어 중복: `…`로 적은 단어가 두 곳 이상 나오면 말버릇이 된다(3.6).
3. 대사처럼 읽히는 문장: 말할 내용을 적은 문장은 그대로 대사가 된다. 예: "베푸는 것처럼 말한다" → "베푸는 것이니라".
4. 빈도 없는 몸짓: 몸짓 습관에 빈도가 없으면 매 응답에 찍힌다. 예: "몸을 뒤로 젖혀 턱을 드는 버릇" 한 회 10번.
5. "…하지 않는다" 문장: 넘지 않는 선으로 읽힌다(3.3). 습관이면 다르게 써야 한다. 목록만 보여 준다.
6. 늘 참이 될 수 있는 조건: 말투 영역의 "…할 때"가 다른 문장에서 평소 상태로 정해져 있으면 늘 적용된다.
   예: "상대를 내려다볼 때 예스러운 말끝" + "남자에게는 내려다보며 말한다". 자동 판정이 어려워 조건만 모아 보여 준다.
7. 같은 방향(숨김·회피) 문장: 한 줄씩은 괜찮아도 여러 줄이 모이면 대화가 철벽이 된다. 숨김·회피 줄 수와
   말이 트이는 조건 줄 수를 나란히 센다. 회피가 세 영역 줄 수의 15% 이상인데 트이는 조건이 회피의 3분의 1보다 적으면 경고한다.
   예: 이노우에 미사키에서 밖에서 말 줄임·짧게 웃고 맒·"갠차나요"로 삼킴이 흩어져 Gemini가 "벽창호 루프"를 짚었다(2026-10-20).
"""
import re
import sys
from collections import Counter
from pathlib import Path

AREAS = ["IDENTITY_AND_FACTS", "DIALOGUE_STYLE", "BEHAVIORAL_RULES", "PHYSICAL_TRAITS"]
PARTICLES = ("에서는", "에게는", "으로는", "에서", "에게", "으로", "까지", "부터", "처럼", "보다", "와", "과",
             "은", "는", "이", "가", "을", "를", "의", "에", "로", "도", "만", "께")
STOP = set("""사용자 사용자가 사용자의 사용자에게 사용자를 사용자와 있다 한다 하는 하고 하며 하면 하지 않는다 않고 그 이 수 것 때 때는 때에는
때문이다 일이 일을 일은 더 잘 등 또는 및 그리고 하게 있는 없는 같은 다른 자신의 자신을 자신이 자신에게 대한 위해 통해 많다 편이다
경우 중 안 뒤 전 후 다시 모두 자신 것을 현재 사실 실제 상대 이런 그런 저런 아직 이미 한 두 세 할 될 된 되는 되어 있으며 없다 아니라 쓴다 말한다 보인다""".split())
SPEECH = re.compile(r"(라고|라며|느냐며|냐며|다며|자며|라는 말|고 말한다|며 말한다|처럼 말한다|태도를 보인다|라고 부른다|라고 여긴다)")
GESTURE = re.compile(r"(버릇|젖히|갸웃|기울이|올려다|내려다보|눈을 가늘|턱을 괴|입술을 깨|머리를 넘기|팔짱)")
AVOID = re.compile(r"(숨기|숨긴|숨겨|감추|감춘|피한다|피하|피해|화제를 .{0,6}돌리|돌려 말|넘긴다|넘기고|웃어넘|삼키|삼킨|말수를 줄|짧게 (말|답|웃)|둘러대|둘러댄|꺼내지 않|말하지 않|모른 척|거리를 둔|막는다|막거나)")
OPEN = re.compile(r"(말이 많아|털어놓|꺼내기도|말로 꺼내|풀린다|풀리|말문|트인다|트이|먼저 말을 걸|이야기하기도|한 단계씩)")
FREQ = re.compile(r"(가끔|종종|자주|때때로|이따금|드물게|어쩌다|편이다|일이 있다|일이 많다|할 때|하면|때는|때에는)")


def areas(text: str) -> dict[str, list[tuple[int, str]]]:
    out, cur = {}, None
    for i, ln in enumerate(text.splitlines(), 1):
        m = re.match(r"^# (\w+)", ln)
        if m:
            cur = m.group(1) if m.group(1) in AREAS else None
            out.setdefault(cur, []) if cur else None
            continue
        if cur and ln.startswith("- "):
            out[cur].append((i, ln[2:]))
    return out


def stem(w: str) -> str:
    for p in PARTICLES:
        if w.endswith(p) and len(w) - len(p) >= 2:
            return w[: -len(p)]
    return w


def main(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    name = re.search(r"당신은 (.+?)입니다", text)
    names = set(re.findall(r"[가-힣]+", name.group(1))) if name else set()
    ar = areas(text)
    print(f"\n===== {path.name} =====")

    print("\n[0] 얇은 영역 (같은 폴더 다른 캐릭터들의 중앙값의 절반 미만)")
    others = [q for q in path.parent.glob("*.md") if q.name != path.name and q.name != "목록.md"]
    thin = []
    if others:
        import statistics
        for a in AREAS:
            vals = [len(areas(q.read_text(encoding="utf-8")).get(a, [])) for q in others]
            med = statistics.median(vals)
            n = len(ar.get(a, []))
            if med and n < med / 2:
                thin.append(f"{a} {n}줄 (다른 캐릭터 중앙값 {med:g}줄)")
    print("  " + (", ".join(thin) if thin else "없음") + "  → 비었으면 원작 조사나 제안으로 채우고, 가이드 5.1 항목 지도로 빠진 항목을 확인한다")

    print("\n[1] 몰린 단어 (한 영역에 4번 이상)")
    for a, lines in ar.items():
        c = Counter()
        for _, s in lines:
            for w in re.findall(r"[가-힣]{2,}", s):
                w = stem(w)
                if w not in STOP and w not in names and len(w) >= 2:
                    c[w] += 1
        hot = [(w, n) for w, n in c.most_common() if n >= 4]
        if hot:
            print(f"  {a}: " + ", ".join(f"{w} {n}" for w, n in hot[:12]))

    print("\n[2] 예시 단어(`…`)가 두 곳 이상")
    allwords = Counter(re.findall(r"`([^`]+)`", text))
    dup = [(w, n) for w, n in allwords.items() if n >= 2]
    print("  " + (", ".join(f"{w} {n}" for w, n in dup) if dup else "없음"))

    def show(title: str, rows: list[tuple[int, str]]) -> None:
        print(f"\n{title}")
        if not rows:
            print("  없음")
        for i, s in rows:
            print(f"  {i}행: {s[:110]}")

    show("[3] 대사처럼 읽힐 수 있는 문장 (말할 내용을 적음)",
         [(i, s) for lines in ar.values() for i, s in lines if SPEECH.search(s)])
    show("[4] 빈도 표시 없는 몸짓 습관",
         [(i, s) for a in ("BEHAVIORAL_RULES", "PHYSICAL_TRAITS") for i, s in ar.get(a, [])
          if GESTURE.search(s) and not FREQ.search(s)])
    show("[5] '…하지 않는다' 문장 (선이면 그대로, 습관이면 고쳐 쓰기)",
         [(i, s) for a in ("DIALOGUE_STYLE", "BEHAVIORAL_RULES") for i, s in ar.get(a, []) if "않는다" in s])
    print("\n[6] 말투 영역의 조건과, 그 조건을 평소 상태로 만들 수 있는 다른 문장")
    rest = [(i, s) for a in ("DIALOGUE_STYLE", "BEHAVIORAL_RULES") for i, s in ar.get(a, [])]
    found = False
    for i, s in ar.get("DIALOGUE_STYLE", []):
        for w in re.findall(r"([가-힣]+) 때", s):
            key = w[:-1] if len(w) >= 3 else w
            hits = [j for j, t in rest if j != i and key in t and "때" not in t.split(key, 1)[1][:6]]
            if hits:
                found = True
                print(f"  {i}행 조건 '{w} 때' ↔ 같은 말이 평소 상태로 나오는 행: {hits[:6]}")
    if not found:
        print("  없음")

    print("\n[7] 같은 방향(숨김·회피) 문장과 말이 트이는 조건")
    scan = [(i, t) for x in ("IDENTITY_AND_FACTS", "DIALOGUE_STYLE", "BEHAVIORAL_RULES") for i, t in ar.get(x, [])]
    avoid = [(i, t) for i, t in scan if AVOID.search(t)]
    opens = [(i, t) for i, t in scan if OPEN.search(t)]
    ratio = len(avoid) / len(scan) if scan else 0
    print(f"  숨김·회피 {len(avoid)}줄({ratio:.0%}), 트이는 조건 {len(opens)}줄")
    if ratio >= 0.15 and len(opens) * 3 < len(avoid):
        print("  ⚠ 회피가 많은데 트이는 조건이 적다 → 어떤 상대·상황에서 말이 트이는지 함께 둔다")
    for i, t in avoid:
        print(f"  회피 {i}행: {t[:90]}")
    for i, t in opens:
        print(f"  트임 {i}행: {t[:90]}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(Path(p))
