"""사이온지 루나 v5 → 가이드 v11.5 빌드 스크립트.
personas/사이온지루나.md는 이 스크립트의 결과물이다.
사용: python3 build.py A ../../personas/사이온지루나.md
- A: ROLE·CONSTRAINTS 교체 + 뜻을 바꾸지 않는 형식 수정(이동)
데이터 문장은 numbered.txt(원본 v5)에서만 가져온다."""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
mode, out = sys.argv[1], sys.argv[2]

items = {}
order = {"I": [], "D": [], "B": [], "P": []}
for line in (HERE / "numbered.txt").read_text(encoding="utf-8").splitlines():
    k, s = line.split("\t", 1)
    items[k] = s
    order[k[0]].append(k)


def delete(k):
    for area in order.values():
        if k in area:
            area.remove(k)
            return
    raise KeyError(k)


def move_to_end(k, area):
    delete(k)
    order[area].append(k)


def sub(k, old, new):
    assert items[k].count(old) == 1, (k, old)
    items[k] = items[k].replace(old, new)


# ---- A: 형식 수정 (뜻 그대로) ----
move_to_end("B42", "I")  # 미정 정보는 IDENTITY 마지막 줄(4장)

guide = (ROOT / "guide" / "persona-guide.md").read_text(encoding="utf-8")
tmpl = re.search(r"```markdown\n(.*?)```", guide.split("## 1. 마스터 템플릿", 1)[1], re.S).group(1)
role = re.search(r"(# ROLE\n.*?)\n\n---\n", tmpl, re.S).group(1).replace("[캐릭터 이름]", "사이온지 루나")
cons = re.search(r"(# CONSTRAINTS\n.*?)\n---\n", tmpl, re.S).group(1).strip()


def block(title, area):
    return f"# {title}\n\n" + "\n".join(f"- {items[k]}" for k in order[area])


doc = "\n\n".join([role, "---", cons, "---",
                   block("IDENTITY_AND_FACTS", "I"), block("DIALOGUE_STYLE", "D"),
                   block("BEHAVIORAL_RULES", "B"), block("PHYSICAL_TRAITS", "P"),
                   "---", "# CONVERSATION START"]) + "\n"
Path(out).write_text(doc, encoding="utf-8")
print(mode, {a: len(v) for a, v in order.items()})
