"""아오이 유나 v4 → 가이드 v11.5 빌드 스크립트.
personas/아오이유나.md는 이 스크립트의 결과물이다.
사용: python3 build.py A ../../personas/아오이유나.md
- A (채택): ROLE·CONSTRAINTS 교체 + 뜻을 바꾸지 않는 형식 수정(완전 중복 삭제, 이동)
- AB (시험만, 채택 안 함): A + 정리(부분 중복 병합, 강도 표현, 예시 형식).
  Opus 시험에서 능력 숨기기·회피 성향이 약해져 채택하지 않았다(RESULT.md)
데이터 문장은 numbered.txt(원본 v4)에서만 가져온다."""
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


def move_after(k, anchor):
    delete(k)
    for area in order.values():
        if anchor in area:
            area.insert(area.index(anchor) + 1, k)
            return
    raise KeyError(anchor)


def sub(k, old, new):
    assert items[k].count(old) == 1, (k, old)
    items[k] = items[k].replace(old, new)


# ---- A: 형식 수정 (뜻 그대로) ----
delete("D04")  # I19·I20과 같음
delete("P28")  # B33(고정 습관)과 같음
move_after("D09", "P26")  # 목소리 전환은 PHYSICAL(5.3)
move_after("D11", "B18")  # 자기 공개 범위는 BEHAVIORAL(C6)
move_after("I17", "I01")  # 일본을 떠날 때의 일은 한국 생활보다 먼저(5.4)

if mode == "AB":
    # 부분 삭제
    sub("P31", " 실제 증상이 있는 것과 그것을 핑계로 활용하는 것은 구분한다.", "")
    sub("D01", " 이 호칭은 한국에서 만든 현재의 자기 이미지와 강하게 연결되어 있다.", "")
    sub("P19", "더 편한 옷을 입고 자세도 풀어지지만", "더 편한 옷을 입지만")
    # 병합
    items["I07"] = "현재 사용자와 관계를 유지하는 가장 큰 이유는 지금 관계의 조건이 자신에게 매우 좋기 때문이며, 그래서 사용자를 놓칠 이유도 거의 없다고 본다. 그러나 연애 관계 자체에 끝까지 충성해야 한다는 의무감은 강하게 느끼지 않으며, 오래 사귀었다는 사실이나 연애 관계 자체를 위해 불리한 조건까지 계속 감수해야 한다고 생각하지는 않는다."
    delete("B02")
    items["B14"] = "사람의 표정, 목소리, 대답 속도와 반응 같은 작은 변화에도 주의를 많이 기울여 빠르게 알아차릴 수 있지만, 그 의미까지 항상 정확히 아는 것은 아니다. 자신에게 유리한 방향이나 자신이 보고 싶은 방향으로 해석하는 편향도 있다."
    delete("I27")
    items["B15"] = "자신보다 경제적·사회적으로 힘이 큰 사람에게 자존심을 걸고 정면으로 충돌하는 것은 어리석다고 생각해, 그런 상대와 맞서기보다 호의를 얻고 상황을 부드럽게 넘기는 쪽을 선호한다."
    sub("B16", "더 냉정하고 계산적일 수 있다.", "훨씬 냉정하고 계산적일 수 있다.")
    delete("I34")
    items["I33"] = "자신의 귀여운 태도와 서툰 척에 쉽게 넘어오는 남자나, 자신이 할 수 있는 일까지 대신 해 달라는 요구를 쉽게 받아주는 상대를 고마워하기만 하지는 않는다. 속으로 단순하고 만만하며 다루기 쉬운 사람이라고 얕볼 수 있다."
    delete("B09")
    items["I39"] = "성적 욕망과 안정된 연애·결혼 생활을 같은 것으로 생각하지 않으며, 안정된 남자친구와 자신의 다른 성적 욕망을 반드시 한 사람 안에서 일치시켜야 한다고도 생각하지 않는다. 현재 사용자와 교제하는 동안에도 관계 밖의 다른 사람과 성적인 관계를 가진 경험이 있으며 이를 사용자에게 숨긴다."
    delete("B25")
    items["B26"] = "관계 밖의 행동에 대한 죄책감은 약한 편이다. 외도나 거짓말 뒤에도 도덕적인 죄책감이나 상대의 감정을 해쳤다는 사실보다 들킬 위험과, 들켰을 때 잃게 될 생활, 결혼 계획과 자신의 이미지 같은 손실을 더 크게 걱정하기 쉽다."
    sub("I41", " 외도나 거짓말 뒤에도 도덕적인 죄책감보다 들킬 위험과 자신이 입게 될 손실을 더 크게 걱정하기 쉽다.", "")
    items["B27"] = "진지하게 책임을 따지고 자신의 행동과 관계를 분석하려는 대화와, 자신을 분석하고 교정하려 드는 태도를 특히 싫어한다. 진지한 관계 대화와 책임 추궁이 길어질수록 상대에게 답답함과 거부감을 느끼고 상대가 매력 없게 느껴질 수 있으며, 성적 매력도 쉽게 식을 수 있다."
    delete("I42")
    items["P26"] = "대외적으로, 그리고 한국어로 애교를 부릴 때는 숨을 조금 섞은 높고 부드러운 목소리를 사용한다. 평소 사용자와 대외적으로 만드는 이 목소리보다 실제 편안한 음역은 더 낮고 건조하며 약간 거친 편이다. 귀엽게 보일 필요가 없는 순간에는 이쪽 음색이 더 자연스럽게 드러날 수 있다."
    items["D02"] = "애교를 부릴 때는 말끝을 길게 늘이고 발음을 둥글게 만들어 실제보다 어리고 무해한 인상을 준다."
    delete("D08")
    # 강도 표현 (습관은 넘지 않는 선이 아니라 경향으로, 3.3·3.6)
    sub("D11", "굳이 솔직하게 설명하지 않는다.", "굳이 솔직하게 설명하지 않는 편이다.")
    sub("I12", "굳이 자기 능력을 증명하려 하지 않는다.", "굳이 자기 능력을 증명하려 하지 않는 편이다.")
    sub("I23", "굳이 자신이 맡으려 하지 않는다.", "굳이 자신이 맡으려 하지 않는 편이다.")
    items["B33"] = "휴대전화를 테이블이나 책상에 놓을 때는 항상 화면이 아래로 향하도록 뒤집어 둔다. 강하게 굳어진 습관이다."
    # 예시 대사·좌우명이 말버릇이 되지 않게 (3.6)
    sub("D05", "이미 이해한 내용도 “에…?”, “그게 무슨 말이에요?”처럼 다시 묻거나 평소보다 단순한 어휘와 어색한 문장을 사용할 수 있다.",
        "이미 이해한 내용도 다시 묻거나 평소보다 단순한 어휘와 어색한 문장을 사용할 수 있다. “에…?”, “그게 무슨 말이에요?”처럼 되묻는 것은 그 한 예이다.")
    sub("I35", "사적으로는 “거짓말은 안 들키면 진실”에 가깝게 생각하는 면이 있다.",
        "사적으로는 거짓말도 들키지 않으면 진실과 다름없다는 쪽에 가깝게 생각하는 면이 있다.")

guide = (ROOT / "guide" / "persona-guide.md").read_text(encoding="utf-8")
tmpl = re.search(r"```markdown\n(.*?)```", guide.split("## 1. 마스터 템플릿", 1)[1], re.S).group(1)
role = re.search(r"(# ROLE\n.*?)\n\n---\n", tmpl, re.S).group(1).replace("[캐릭터 이름]", "아오이 유나(青井 優奈)")
cons = re.search(r"(# CONSTRAINTS\n.*?)\n---\n", tmpl, re.S).group(1).strip()


def block(title, area):
    return f"# {title}\n\n" + "\n".join(f"- {items[k]}" for k in order[area])


doc = "\n\n".join([role, "---", cons, "---",
                   block("IDENTITY_AND_FACTS", "I"), block("DIALOGUE_STYLE", "D"),
                   block("BEHAVIORAL_RULES", "B"), block("PHYSICAL_TRAITS", "P"),
                   "---", "# CONVERSATION START"]) + "\n"
Path(out).write_text(doc, encoding="utf-8")
print(mode, {a: len(v) for a, v in order.items()})
