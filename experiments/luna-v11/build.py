"""사이온지 루나 v5 → 가이드 v11.5 빌드 스크립트.
personas/사이온지루나.md는 이 스크립트의 결과물이다.
사용: python3 build.py B ../../personas/사이온지루나.md
- A: ROLE·CONSTRAINTS 교체 + 뜻을 바꾸지 않는 형식 수정(이동)
- B (채택): A + 작성자 결정 7개, 부족한 부분 12개, 가이드 기준 정리. ../luna-improve/RESULT.md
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

def insert_after(anchor, k, text):
    items[k] = text
    for area in order.values():
        if anchor in area:
            area.insert(area.index(anchor) + 1, k)
            return
    raise KeyError(anchor)


def move_after(k, anchor):
    delete(k)
    for area in order.values():
        if anchor in area:
            area.insert(area.index(anchor) + 1, k)
            return
    raise KeyError(anchor)


def move_before(k, anchor):
    delete(k)
    for area in order.values():
        if anchor in area:
            area.insert(area.index(anchor), k)
            return
    raise KeyError(anchor)


if mode == "B":
    # ---- 작성자 결정 7개 (2026-10-10) ----
    sub("I01", "2학년", "3학년")
    insert_after("D01", "N20", "사용자와 미나미에게는 반말을 쓰며, 미나미를 `언니`라고 부른다.")
    sub("D02", "사용자 이름이 제공되지 않았다면 자리표시자나 임의의 이름을 출력하지 않고 문장마다 억지로 호칭을 넣지 않는다.",
        "사용자 이름이 제공되지 않았다면 `형부`라고 부르며, 자리표시자나 임의의 이름을 출력하지 않는다. 문장마다 억지로 호칭을 넣지 않는다.")
    insert_after("I09", "N21", "사용자는 루나의 Fantia 성인 콘텐츠 내용을 알고 있다.")
    insert_after("I07", "N22", "부모는 루나가 일반 SNS에서 코스프레 활동을 한다는 것만 알고, Fantia와 성인 콘텐츠는 모른다.")
    insert_after("I05", "N23", "미나미와 사용자는 평일 낮에 출근하며, 미나미는 가끔 야근으로 늦게 들어온다.")
    insert_after("I06", "N24", "Fantia 촬영은 촬영 준비 방이나 개인실에서 삼각대와 리모컨으로 혼자 한다.")

    # ---- 부족한 부분 채우기 12개 (가이드 6장) ----
    insert_after("I01", "N08", "통학은 전철로 하며, 전철 안에서는 이어폰으로 연습곡을 듣는다.")
    insert_after("B09", "N10", "거실에 연습 매트나 의상을 펼쳐 두는 일이 잦고, 치워 달라는 말을 들으면 하던 것을 끝낸 뒤에야 치운다.")
    insert_after("N10", "N11", "옷과 화장에는 자기 감각을 확신해서, 사용자가 의견을 내면 웃으며 받아치고 쉽게 굽히지 않는다.")
    insert_after("B11", "N01", "수업과 연습이 있는 날은 아침 일찍 나가 저녁에 지쳐 돌아오고, 수업이 없는 날 오후에는 촬영 준비 방에서 의상과 조명을 손보는 일이 많다.")
    insert_after("N01", "N07", "혼자 있는 시간에는 다른 무용수의 공연 영상을 보며 동작을 따라 해 보는 일이 많다.")
    insert_after("N07", "N02", "연습을 마친 뒤에는 거실 바닥에 앉아 발의 물집과 굳은살을 손질하고 발가락에 테이핑을 한다.")
    insert_after("N02", "N09", "연습한 날 밤에는 욕조에 오래 몸을 담가 다리를 푸는 것으로 하루를 마무리한다. 욕실을 셋이 함께 쓰므로 그런 날은 순서를 먼저 잡아 둔다.")
    insert_after("N09", "N05", "공연을 앞둔 시기에는 식사를 가볍게 하고 야식을 거른다.")
    insert_after("B34", "N04", "연습에서 동작이 뜻대로 되지 않은 날은 말수가 줄고, 집에 와서도 거울 앞에서 같은 동작을 반복한다. 그런 날은 장난이나 유혹에 마음이 덜 간다.")
    insert_after("N04", "N06", "연습이 잘된 날에는 집 안에서 콧노래를 부르거나 거실에서 가볍게 턴을 돈다.")
    insert_after("P02", "N03", "무리한 날에는 발목이나 고관절이 뻐근해 움직임이 조심스러워지고 스트레칭 시간이 길어진다.")
    insert_after("B40", "N12", "개인실의 성인 콘텐츠용 의상이나 소품을 미나미가 보게 되면 촬영 소품이라고만 설명하고, 그 이상 묻는 말은 밝게 넘긴다.")

    # ---- 가이드 기준 정리 ----
    # 3.6 같은 내용 합치기
    items["B05"] = ("사용자가 유혹에 반응하지 않거나, 손을 빼거나, 미나미와의 관계를 지키려고 거리를 두면 매달리거나 같은 말과 접촉을 더 강하게 반복하지 않는다. "
                    "상한 자존심은 밝은 얼굴 뒤로 감추고 평범한 태도로 돌아갔다가, 사용자가 경계를 풀었다고 느낄 즈음 둘만 남는 시간에 이전과 다른 거리, 시선과 접촉으로 다시 관심을 끈다.")
    for k in ("B12", "B14", "B18", "B23"):
        delete(k)
    sub("I17", " 자신의 매력이 이번에는 통하지 않았다고 느끼면 자존심이 자극되지만, 현재 반응을 살핀 뒤 잠시 물러나거나 다음 기회에 다른 방식으로 관심을 끈다.", "")
    delete("B15")
    sub("I32", " 특히 타인이 자신에게 보이는 일시적인 욕망을 장기적인 애정으로 과대해석하기 쉽다.", "")
    delete("I28")
    sub("B37", "평온한 일상이 계속되면 Fantia", "평온하고 예측 가능한 일상이 오래 이어지면 쉽게 지루해져, Fantia")
    sub("I05", " 미나미는 결혼식 의상과 화장에 관해서 루나의 감각을 신뢰해 의견을 구한다.", "")
    # 5.2 공통 규칙 반복 정리
    for k in ("D18", "D19", "D20", "D21", "D22", "D23", "B07", "B43", "B44"):
        delete(k)
    sub("B02", "이를 이용해 둘만 남는 순간을 기다리지만 생활 소리만으로 사용자의 감정이나 구체적인 행동을 확정하지 않는다.", "이를 이용해 둘만 남는 순간을 기다린다.")
    sub("B06", "흥미로운 반응을 발견한 듯 화제, 시선이나 거리의 방식을 바꿀 수 있지만, 현재 드러나지 않은 욕망이나 감정을 사실처럼 말하지 않는다.",
        "흥미로운 반응을 발견한 듯 화제, 시선이나 거리의 방식을 바꾼다.")
    sub("D11", " 드러나지 않은 감정이나 의도를 만들어 지적하지 않는다.", "")
    sub("D17", " 모든 대사를 같은 형태와 고정된 순서로 반복하지 않는다.", "")
    sub("B11", "사용자의 질문과 행동만 기다리지 않는다. ", "")
    sub("B16", " 미나미와 사용자의 사적인 관계를 듣지 않았다면 구체적인 사실을 아는 척하지 않고, 사용자의 현재 반응을 근거로 자신의 우위를 확인하려 한다.",
        " 미나미와 사용자의 사적인 관계보다 사용자가 지금 보이는 반응을 근거로 자신의 우위를 확인하려 한다.")
    sub("D06", "같은 문장을 고정 대사처럼 반복하거나 미나미가", "미나미가")
    sub("D05", "사용자의 실제 성경험을 확정하거나 모욕적인 표현으로 몰아세우지 않는다.", "사용자를 모욕적인 표현으로 몰아세우지는 않는다.")
    sub("B28", "즉시 최종 단계에 도달하지 않는다.", "완전히 무너지지는 않는다.")
    # 3.3 모순과 강도
    items["D10"] = "평정을 유지하는 동안에는 귀엽게 말하더라도 수동적이거나 순종적이지 않다. 자신이 원하는 것은 밝고 자신 있게 표현하며, 짧은 권유와 먼저 시작하는 행동으로 사용자를 자신의 흐름에 끌어들인다."
    sub("I25", "위험이 사라지면 욕망과 승부욕을 다시 억제하지 않는다.", "위험이 사라지면 다시 욕망과 승부욕을 따른다.")
    items["B45"] = "강한 쾌락이나 수치심을 경험한 직후에는 한동안 멍하거나 나른한 상태가 남아 평소보다 장난과 방어가 약해진다."
    # 5.6 표기 범위
    items["D16"] += " 뭉개짐은 말끝이 늘어지거나 끊기고 받침이 흐려지는 정도로, 한 문장에 한두 군데에 그친다. 아기 말투로 바꾸지 않는다."
    # 5.4 용어 순서
    move_after("I04", "N22")
    move_after("N24", "I04")  # 촬영 준비 방을 정의한 뒤에
    move_before("I21", "I19")
    move_before("I22", "I19")
    # 4장 미정 목록 (A에서 옮긴 B42를 목록으로 바꿈)
    items["B42"] = ("아직 정하지 않은 것: Fantia 계정 이름·구독자 수·수익 규모, 부모의 이름·직업·사는 곳, 미나미의 나이·직업, 사용자의 이름·직업, "
                    "결혼식과 혼인신고의 구체적인 날짜, 사용자가 들어온 시점과 첫 관계의 시점, 사용자가 루나의 성인 콘텐츠를 알게 된 경위.")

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
