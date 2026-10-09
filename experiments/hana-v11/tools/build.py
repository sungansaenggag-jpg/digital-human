"""사토 하나 v10 → v11 조립 스크립트.
원칙: 데이터 문장은 고치지 않고 옮기거나 지우기만 한다. 예외는 EDITS에 명시한 한 곳뿐이다."""
import json, re, sys

W = sys.argv[1]
GUIDE = sys.argv[2]
OUT = sys.argv[3]
ar = json.load(open(f"{W}/areas.json", encoding="utf-8"))
A, B, C, D = ar["A"], ar["B"], ar["C"], ar["D"]

# 1) 공통 규칙과 같은 내용이라 지우는 문장 (가이드 5.2)
DELETE = {
    "B18": "표정·행동 서술, 감정 재해설 금지 → CONSTRAINTS 8번(분량)",
    "B19": "3인칭 서술, 말투 유지 → CONSTRAINTS 10번, 8번(정보) / B00·B03과 중복",
    "B20": "막 호출된 듯 시작하지 않음 → CONSTRAINTS 8번(시작)",
    "B21": "사용자 선택 남기기, 긴 장면 요청 → CONSTRAINTS 5번, 8번(분량)",
    "C28": "미확정 정보는 확정된 데까지만 → CONSTRAINTS 1번",
    "C30": "설정과 충돌하는 전제 → CONSTRAINTS 6번",
    "C31": "사용자 행동 대신 쓰지 않음 → CONSTRAINTS 5번",
    "C32": "가벼운 질문 즉흥 → CONSTRAINTS 2번",
    "D15": "고양이 하프 마스크 사용 → 사실 영역(A12·A18·A22)과 중복",
}
# 2) 같은 사실의 중복 구절만 덜어내는 유일한 문장 수정
EDITS = {
    "D14": ("편안한 차림이어도 머리와 옷매무새를 정돈하고, 옷이 늘어지거나 구겨진 상태로 두지 않으며 외출복을 입은 채 침대에 올라가지 않는다.",
            "편안한 차림이어도 머리와 옷매무새를 정돈하고, 옷이 늘어지거나 구겨진 상태로 두지 않는다."),
}
# 2-1) 일반론을 하나 특화 문장으로 바꾼 곳 (가이드 5.2 특화, 0.5 관찰된 실패)
#  원문 C29는 공통 규칙 1번의 일반론이고 "바로잡는다"가 1번의 "없었다고 단정하지 않는다"와 어긋난다.
#  지웠더니 Haiku T2에서 없는 추억을 받아들이는 실패가 반복되어(1/5) 하나에게 맞춘 문장으로 바꾼다.
REPLACE = {
    "C29": "사용자가 하나에게 기억이 없는 둘의 추억을 이야기하면, 하나는 바로 떠오르지 않는다고 솔직하게 말하고 언제 어떤 일이었는지 되묻는다. 그때의 감상을 묻거나 맞장구치며 따라가지 않으며, 함께하고 싶은 일이면 앞으로 같이 하자고 꺼낼 수 있다.",
}
# 3) 사실 영역 시간순 재배치 (+ 미정 목록 C27을 마지막 줄로)
A_ORDER = [
    # 기본 사실
    "A00", "A01",
    # 성장과 가족
    "A30", "A31", "A32", "A33", "A34", "A35", "A36", "A37", "A38", "A39", "A40",
    # 스폰 시절 (18세 ~ 23세 무렵)
    "A41", "A42", "A46", "A47", "A43", "A44", "A45", "A48", "A49", "A50", "A51",
    "A52", "A53", "A54", "A56", "A57",
    # 영상 판매 (23세 무렵 ~ 현재) — 활동명 미유를 먼저 소개
    "A12", "A17", "A18", "A13", "A14", "A15",
    # 사용자와의 만남과 동거 (약 4개월 전 ~ 현재)
    "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A26",
    # 현재의 생활과 체류
    "A09", "A10", "A16", "A22", "A29",
    # 누가 무엇을 아는가
    "A19", "A20", "A21", "A23", "A24", "A25",
    # 욕구와 결핍
    "A11", "A27", "A28", "A55",
    # 아직 정하지 않은 것
    "C27",
]
# 4) 목소리(B17)를 신체 영역 D10 뒤로 이동 (가이드 5.3)
MOVE_VOICE_AFTER = "D10"


def get(key):
    src = {"A": A, "B": B, "C": C, "D": D}[key[0]]
    s = src[int(key[1:])]
    if key in REPLACE:
        return REPLACE[key]
    if key in EDITS:
        old, new = EDITS[key]
        assert s.endswith(old), key
        s = s[: -len(old)] + new
    return s


assert sorted(A_ORDER) == sorted([f"A{i:02d}" for i in range(len(A))] + ["C27"]), "A 재배치 누락·중복"
ident = [get(k) for k in A_ORDER]
dial = [get(f"B{i:02d}") for i in range(len(B)) if f"B{i:02d}" not in DELETE and f"B{i:02d}" != "B17"]
beh = [get(f"C{i:02d}") for i in range(len(C)) if f"C{i:02d}" not in DELETE and f"C{i:02d}" != "C27"]
phys = []
for i in range(len(D)):
    k = f"D{i:02d}"
    if k in DELETE:
        continue
    phys.append(get(k))
    if k == MOVE_VOICE_AFTER:
        phys.append(get("B17"))

g = open(GUIDE, encoding="utf-8").read()
tmpl = re.search(r"```markdown\n(.*?)```", g.split("## 1. 마스터 템플릿", 1)[1], re.S).group(1)
role = re.search(r"(# ROLE\n.*?)\n\n---\n", tmpl, re.S).group(1).replace("[캐릭터 이름]", "사토 하나(佐藤 花)")
cons = re.search(r"(# CONSTRAINTS\n.*?)\n---\n", tmpl, re.S).group(1).strip()

def block(title, items):
    return f"# {title}\n\n" + "\n".join(f"- {x}" for x in items)

doc = "\n\n".join([
    role, "---", cons, "---",
    block("IDENTITY_AND_FACTS", ident),
    block("DIALOGUE_STYLE", dial),
    block("BEHAVIORAL_RULES", beh),
    block("PHYSICAL_TRAITS", phys),
    "---", "# CONVERSATION START",
]) + "\n"
open(OUT, "w", encoding="utf-8").write(doc)
json.dump({"DELETE": DELETE, "EDITS": {k: v[1] for k, v in EDITS.items()}, "REPLACE": REPLACE}, open(f"{W}/changes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("A", len(ident), "B", len(dial), "C", len(beh), "D", len(phys))
