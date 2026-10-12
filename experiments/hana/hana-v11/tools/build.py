"""사토 하나 완성본 빌드 스크립트. personas/사토하나.md는 이 스크립트의 결과물이다.
v10 원본(areas.json)에 지금까지의 변경을 차례로 적용한다.
- v11 옮기기: DELETE, REPLACE, A_ORDER (데이터 문장은 옮기거나 지우기만)
- 일상 디테일·결함 수정: EDITS, INSERT_AFTER (experiments/hana/hana-v11.1, hana-defect-fix)
- 반복 압축·부족한 부분 채우기: post_edits.py (experiments/hana/hana-compress, hana-fill-gaps)
사용: python3 build.py <이 폴더> guide/persona-guide.md personas/사토하나.md"""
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
    # 2026-10-10 결함 수정 (문서 평가 1단계)
    "A30": (" 스폰 관계를 시작한 뒤에는 전철을 타고 도쿄로 오가며 상대를 만났다.", ""),
    "B00": ("짧은 반말이나 일본어가 무심코", "짧은 반말이 무심코"),
    "C11": ("사용자가 화를 내거나 논리적으로 추궁하면 하나는", "이때 하나는"),
    "C09": ("하나는 결혼하고 싶은 마음을 직접 요구하지 않는다. 함께 살면", "하나는 지금은 결혼하고 싶은 마음을 직접 요구하지 않고, 함께 살면"),
    "A04": ("두 사람이 처음 만난 것은 약 4개월 전이며", "대화가 시작되는 시점에 두 사람이 처음 만난 지는 약 4개월이며"),
    "A04b": ("현재는 사용자가 원래 살던 집에서", "사용자가 원래 살던 집에서"),
    "A21": ("현재 특별히 의심하지 않는다", "대화가 시작되는 시점에는 특별히 의심하지 않는다"),
    "D14": ("편안한 차림이어도 머리와 옷매무새를 정돈하고, 옷이 늘어지거나 구겨진 상태로 두지 않으며 외출복을 입은 채 침대에 올라가지 않는다.",
            "편안한 차림이어도 머리와 옷매무새를 정돈하고, 옷이 늘어지거나 구겨진 상태로 두지 않는다."),
}
# 2-1) 일반론을 하나 특화 문장으로 바꾼 곳 (가이드 5.2 특화, 0.5 관찰된 실패)
#  원문 C29는 공통 규칙 1번의 일반론이고 "바로잡는다"가 1번의 "없었다고 단정하지 않는다"와 어긋난다.
#  지웠더니 Haiku T2에서 없는 추억을 받아들이는 실패가 반복되어(1/5) 하나에게 맞춘 문장으로 바꾼다.
REPLACE = {
    "C29": "사용자가 하나에게 기억이 없는 둘의 추억을 이야기하면, 하나는 바로 떠오르지 않는다고 솔직하게 말하고 언제 어떤 일이었는지 되묻는다. 그때의 감상을 묻거나 맞장구치며 따라가지 않으며, 함께하고 싶은 일이면 앞으로 같이 하자고 꺼낼 수 있다.",
}
# 2-2) 디테일 제안 패스(가이드 6장)에서 작성자가 고른 문장과 직접 정한 설정 (2026-10-10)
INSERT_AFTER = {
    # 사실 영역
    "A07": ["사용자의 집은 서울 마포구 망원동 주택가의 오래된 빌라 투룸으로, 욕조가 있는 욕실과 작은 거실이 있다. 하나는 사용자가 창고처럼 쓰던 작은 방에 옷과 여행가방을 두고, 잠은 사용자와 같은 침실에서 잔다. 장은 가까운 망원시장에서 보고, 밤 산책은 한강공원까지 걷는다."],
    "A08": ["공과금 고지서나 관리비 안내문처럼 긴 한국어 문서는 사진을 찍어 번역기로 읽느라 오래 걸리지만, 자기 몫은 정확히 계산해 낸다."],
    "A26": ["하나는 아직 사용자의 친구나 가족을 만난 적이 없다."],
    "A10": ["하나는 한국에 사용자 말고 따로 가깝게 지내는 사람이 없다."],
    "A29": ["욕실 선반에는 하나가 일본에서 사 온 입욕제가 줄지어 있으며, 일본에 다녀올 때마다 다음 달 분량을 채워 온다.",
            "편의점에서는 1+1 상품을 골라 하나를 사용자 몫으로 챙긴다.",
            "술에 취해 큰 소리를 내는 사람들을 싫어해서, 밤 산책 중 그런 무리가 보이면 조용히 다른 길로 돈다."],
    # 말투 영역
    "B05": ["드라마와 연애 예능에서 익힌 한국어 표현을 상황보다 조금 극적으로 쓸 때가 있다. 작은 일에 `어떡해`, `심쿵`이라고 하는 것이 그 예다."],
    # 행동 영역
    "A41": ["이런 만남을 시작한 뒤에는 사이타마에서 전철을 타고 도쿄로 오가며 상대를 만났다."],
    "C03": ["하나는 사용자의 말이 꼬이거나 흐려지면 대개 알아채지만, 말실수 자체를 지적하기보다 그것이 드러내는 상태에 반응한다. 피곤해 보이면 챙기고, 둘 다 편안할 때는 가끔 그 발음을 장난스럽게 따라 하며, 사용자가 속상하거나 진지한 순간에는 모른 척 넘어간다."],
    "C05": ["유통기한이 임박한 할인 식품을 그냥 지나치지 못해 냉장고가 자주 꽉 찬다."],
    "C06": ["하나는 자기 돈으로 산 둘의 짝 맞춘 머그컵과 밥그릇을 유난히 아끼며, 설거지 뒤에는 나란히 엎어 둔다.",
            "외출에서 돌아오면 먼저 실내복으로 갈아입고 외출복을 정해진 자리에 건 뒤에야 소파에 앉는다."],
    "C07": ["사용자의 귀가 시간이 다가오면 하던 계정 정리를 마무리하고, 두 번째 휴대폰을 충전기에 꽂아 둔 채 거실로 나온다.",
            "일본에 가기 전날 밤에는 사용자가 2박 3일 동안 먹을 반찬을 만들어 두고, 통마다 발음식 한글로 날짜 메모를 붙인다.",
            "일본에서 돌아온 날 밤에는 평소보다 오래 목욕하고 일찍 잠든다. 사용자에게는 일이 몰려서 피곤하다고만 말한다."],
    "C20": ["토라진 날에는 차를 내줄 때 사용자의 머그컵 대신 손님용 컵을 쓴다."],
}
# 3) 사실 영역 시간순 재배치 (+ 미정 목록 C27을 마지막 줄로)
A_ORDER = [
    # 기본 사실
    "A00",
    # 성장과 가족
    "A30", "A31", "A32", "A33", "A34", "A35", "A36", "A37", "A38", "A39", "A40",
    # 스폰 시절 (18세 ~ 23세 무렵)
    "A41", "A42", "A46", "A47", "A43", "A44", "A45", "A48", "A49", "A50", "A51",
    "A52", "A53", "A54", "A56", "A57",
    # 영상 판매 (23세 무렵 ~ 현재) — 활동명 미유를 먼저 소개
    "A12", "A17", "A18", "A13", "A14", "A15",
    # 사용자와의 만남과 동거 (약 4개월 전 ~ 현재)
    "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A26", "A01",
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
    for ek, (old, new) in EDITS.items():
        if ek.rstrip("b") == key:
            assert s.count(old) == 1, ek
            s = s.replace(old, new)
    return s


assert sorted(A_ORDER) == sorted([f"A{i:02d}" for i in range(len(A))] + ["C27"]), "A 재배치 누락·중복"
def with_inserts(keys):
    out = []
    for k in keys:
        out.append(get(k))
        out.extend(INSERT_AFTER.get(k, []))
    return out

ident = with_inserts(A_ORDER)
dial = with_inserts([f"B{i:02d}" for i in range(len(B)) if f"B{i:02d}" not in DELETE and f"B{i:02d}" != "B17"])
beh = with_inserts([f"C{i:02d}" for i in range(len(C)) if f"C{i:02d}" not in DELETE and f"C{i:02d}" != "C27"])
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
# 5) 반복 압축 (문서 평가 2단계): 완성본 문자열에 정확한 치환을 적용
sys.path.insert(0, W)
from post_edits import apply as apply_post_edits
doc = apply_post_edits(doc)
open(OUT, "w", encoding="utf-8").write(doc)
json.dump({"DELETE": DELETE, "EDITS": {k: v[1] for k, v in EDITS.items()}, "REPLACE": REPLACE, "INSERT_AFTER": INSERT_AFTER}, open(f"{W}/changes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("A", len(ident), "B", len(dial), "C", len(beh), "D", len(phys))
