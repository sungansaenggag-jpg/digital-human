#!/usr/bin/env python3
"""항목/의 항목을 주사위로 굴려 인물 초안을 낸다. 모델을 부르지 않는다.

python3 페르소나_커스터마이징/주사위.py            # 한 명, 항목: 뽑힌 값 목록
python3 페르소나_커스터마이징/주사위.py --문장     # 목록 대신 뽑힌 문장(초안)
python3 페르소나_커스터마이징/주사위.py --명 10     # 열 명
python3 페르소나_커스터마이징/주사위.py --씨 7      # 같은 씨는 같은 인물
python3 페르소나_커스터마이징/주사위.py --섭리 자연  # 섭리를 정해 두고 굴림

굴리는 약속은 규칙/판정.md 5장, 나무는 규칙/나무.md 2장을 따른다.
- 나이를 맨 먼저 굴려 성장이 멈출 곳을 정하고, 때(수정 → 아기 → 어린이 → 청소년 → 어른)의 차례로 굴린다.
  같은 때 안에서는 대분류 차례, 그 안에서는 '차례' 숫자대로다. 문명은 '현대'로 둔다(판정.md 5.3).
- '열리는 세계'와 표의 '조건' 칸이 맞지 않으면 그 항목이나 선택지는 뽑지 않는다.
- '맞물림'에 걸린 뒤 항목은 조건에 맞는 범위에서 굴린다.
- '주사위: 굴리지 않는다'인 항목은 '아직 정하지 않은 것'에 이름으로 들어간다.
"""
import argparse, random, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREAS = ["IDENTITY_AND_FACTS", "DIALOGUE_STYLE", "BEHAVIORAL_RULES", "PHYSICAL_TRAITS"]
ERA = "현대"
WHEN = ["수정", "아기", "어린이", "청소년", "어른"]
START = {"수정": 0, "아기": 0, "어린이": 4, "청소년": 13, "어른": 19}  # 그 때가 시작되는 나이
COND = re.compile(r"^(.+?)(=|≠)(.+)$|^(.+?) (\d+)(칸|단계|세) (이상|이하)$")


def groups():
    names = []
    for line in (HERE / "규칙" / "대분류.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| 대분류 |"):
            names.append(None)
        elif names and line.startswith("|"):
            cell = line.strip().strip("|").split("|")[0].strip()
            if cell and not set(cell) <= {"-"}:
                names.append(cell)
        elif names:
            break
    return names[1:]


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read(path):
    """머리 줄, 첫 표, '## 이름' 아래 표들을 읽는다."""
    title, head, table, parts, name = None, {}, [], {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# ") and title is None:
            title = line[2:].strip()
        elif line.startswith("## "):
            name = line[3:].strip()
            parts[name] = []
        elif line.startswith("|"):
            c = cells(line)
            if all(set(x) <= {"-", ":"} for x in c):
                continue
            (parts[name] if name else table).append(c)
        elif line.startswith("- ") and ":" in line and not table and name is None:
            k, v = line[2:].split(":", 1)
            head[k.strip()] = v.strip()
    return title, head, table, parts


def conds(text):
    out = []
    for c in text.split(" 그리고 "):
        m = COND.match(c.strip())
        if not m:
            raise SystemExit(f"조건 꼴을 읽지 못했다: {text}")
        if m.group(1):
            out.append((m.group(1).strip(), m.group(2), [v.strip() for v in m.group(3).split(",")]))
        else:
            out.append((m.group(4).strip(), m.group(7), int(m.group(5))))
    return out


def meets(cs, got):
    for ref, op, val in cs:
        v = got.get(ref)
        if op == "=":
            if v is None or not set(val) & set(v if isinstance(v, list) else [v]):
                return False
        elif op == "≠":
            if v in val:
                return False
        elif op == "이상":
            if v is None or v < val:
                return False
        elif op == "이하":
            if v is None or v > val:
                return False
    return True


def lock(head, value, limits):
    """맞물림: 이 항목의 값이 왼쪽에 맞으면 오른쪽 조건을 뒤 항목의 범위로 건다."""
    for part in head.get("맞물림", "").split(" / "):
        if "→" not in part:
            continue
        left, right = [x.strip() for x in part.split("→")]
        m = re.match(r"^(\d+)(칸|세)( 이상| 이하)?$", left)
        if not m:
            raise SystemExit(f"맞물림 왼쪽 꼴을 읽지 못했다: {left}")
        n, how = int(m.group(1)), (m.group(3) or "").strip()
        if (how == "이상" and value >= n) or (how == "이하" and value <= n) or (not how and value == n):
            for c in conds(right):
                limits.setdefault(c[0], []).append(c)


def weights(n, head):
    if head.get("무게"):
        w = [float(x) for x in head["무게"].split(",")]
        if len(w) == n:
            return w
    return [1.0] * n


def roll_tree(parts, rnd, got, fixed):
    lines = []
    feels = {r[0]: r[1] for r in parts["섭리"][1:]}
    feel = fixed or rnd.choice(list(feels))
    got["섭리"] = feel
    if feels.get(feel):
        lines.append(feels[feel])
    shown = {"신비와 과학": {"신비", "과학"}}.get(feel, {feel})
    leaves = [r for r in parts["실재"][1:] if shown & set(r[2].split())]
    clash = {r[0]: [x.strip() for x in r[1].split(",")] for r in parts.get("안 맞는 짝", [])[1:]}
    leaves = [r for r in leaves if r[0] not in clash.get(ERA, [])]
    core = rnd.choice(leaves)
    picked = [core]
    if feel != "자연":
        rest = [r for r in leaves if r is not core and r[0] != "현실 그대로"]
        picked += rnd.sample(rest, min(len(rest), rnd.randint(0, 2)))  # 0~2개는 임시(나무.md 2장)
    got["실재"] = [r[0] for r in picked]
    lines += [r[3] for r in picked]
    got["문명"] = ERA
    lines += [r[1] for r in parts["문명"][1:] if r[0] == ERA]
    return lines


def load():
    G = groups()
    items = []
    for p in (HERE / "항목").rglob("*.md"):
        title, head, table, parts = read(p)
        items.append(dict(id=p.stem, title=title, h=head, cols=table[0] if table else [], rows=table[1:], parts=parts,
                          key=(0 if p.stem == "나이" else 1, WHEN.index(head["때"]), G.index(head["대분류"]), float(head["차례"]))))
    return sorted(items, key=lambda i: i["key"])


def roll(items, rnd, feel=None):
    got, limits = {}, {}
    draft = {a: [] for a in AREAS}
    undecided = []
    sheet = []  # (때, 항목, 뽑힌 값)
    for it in items:
        h, shape, n = it["h"], it["h"]["모양"], it["id"]
        area = h["영역"]
        put = lambda v: sheet.append((h["때"], it["title"], v))
        if "나이" in got and START[h["때"]] > got["나이"]:
            continue  # 성장이 멈춘 뒤의 때는 굴리지 않는다
        if h.get("기준 세계", "모든 세계") not in ("모든 세계", ERA):
            undecided.append(it["title"])
            put("(현대 밖이라 건너뜀)")
            continue
        world = h.get("열리는 세계", "모든 세계")
        if world != "모든 세계" and not meets(conds(world), got):
            continue
        if h.get("주사위") == "굴리지 않는다" or shape == "사연":
            undecided.append(it["title"])
            put("(직접 정함)")
            continue
        if shape == "나무":
            draft[area] += roll_tree(it["parts"], rnd, got, feel)
            put(f"{got['섭리']} / {', '.join(got['실재'])} / {got['문명']}")
        elif shape in ("사다리", "저울"):
            last = len(it["rows"])
            lo = max([c[2] for c in limits.get(n, []) if c[1] == "이상"] + [1])
            hi = min([c[2] for c in limits.get(n, []) if c[1] == "이하"] + [last])
            w = weights(last, h)
            k = rnd.choices(range(lo, hi + 1), weights=w[lo - 1:hi])[0]
            got[n] = k
            row = it["rows"][k - 1]
            draft[area].append(" ".join(row[2:4]) if shape == "사다리" else row[2])
            put(f"{k}{'칸' if shape == '사다리' else '단계'} {row[1]}")
            lock(h, k, limits)
        elif shape == "고르기":
            ci = it["cols"].index("조건") if "조건" in it["cols"] else None
            wi = it["cols"].index("무게") if "무게" in it["cols"] else None
            cand = [r for r in it["rows"] if not (ci is not None and len(r) > ci and r[ci] and not meets(conds(r[ci]), got))]
            if not cand:
                continue
            w = [float(r[wi]) if wi is not None and len(r) > wi and r[wi] else 1.0 for r in cand]
            if h["고르는 수"] == "하나":
                r = rnd.choices(cand, weights=w)[0]
                got[n] = r[0]
                draft[area].append(r[1])
                put(r[0])
            else:
                a, b = map(int, h["뽑는 수"].split("~"))
                ban = [set(x.strip().split("+")) for x in h.get("함께 안 뽑는 짝", "").split(",") if x.strip()]
                chosen = []
                for _ in range(min(len(cand), rnd.randint(a, b))):
                    left = [(r, x) for r, x in zip(cand, w) if r not in chosen
                            and not any({r[0], c[0]} == pair for c in chosen for pair in ban)]
                    if not left:
                        break
                    chosen.append(rnd.choices([r for r, _ in left], weights=[x for _, x in left])[0])
                got[n] = [r[0] for r in chosen]
                draft[area] += [r[1] for r in chosen]
                put(", ".join(r[0] for r in chosen) or "없음")
        elif shape == "직접 쓰기":
            if h.get("칸") == "숫자" and h.get("최솟값") and h.get("최댓값"):
                v = rnd.randint(int(h["최솟값"]), int(h["최댓값"]))
                got[n] = v
                draft[area].append(h["초안 문장"].replace("___", str(v)))
                put(f"{v}{h.get('단위', '')}")
                lock(h, v, limits)
            else:
                undecided.append(it["title"])
                put("(직접 정함)")
    return draft, undecided, sheet


def main():
    ap = argparse.ArgumentParser(description="항목을 굴려 인물 초안을 낸다")
    ap.add_argument("--명", type=int, default=1, dest="n")
    ap.add_argument("--씨", type=int, default=None, dest="seed")
    ap.add_argument("--문장", action="store_true", dest="text", help="목록 대신 뽑힌 문장을 영역별로 낸다")
    ap.add_argument("--섭리", default=None, dest="feel", choices=["자연", "신비", "과학", "신비와 과학"])
    a = ap.parse_args()
    items = load()
    base = a.seed if a.seed is not None else random.randrange(10 ** 6)
    for i in range(a.n):
        draft, undecided, sheet = roll(items, random.Random(base + i), a.feel)
        print(f"## 인물 {i + 1} (씨 {base + i})\n")
        if not a.text:
            age = next(v for _, name, v in sheet if name == "나이")
            print(f"나이 {age}")
            for stage in WHEN:
                rows = [f"{name} {v}" for s, name, v in sheet if s == stage and name != "나이"]
                if rows:
                    print(f"- {stage}: " + " · ".join(rows))
            print()
            continue
        for area in AREAS:
            print(f"# {area}\n")
            print("\n".join(draft[area]))
            if area == AREAS[0] and undecided:
                print("아직 정하지 않은 것: " + ", ".join(undecided) + ".")
            print()


if __name__ == "__main__":
    main()
