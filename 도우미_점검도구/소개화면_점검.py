#!/usr/bin/env python3
"""소개 화면 점검 (도우미_지침/소개화면_규칙.md). 규칙이 바뀌면 여기도 고친다. 모델을 부르지 않는다.

python3 도우미_점검도구/소개화면_점검.py 화면파일.md
'---' 줄 위만 본다. 걸린 것을 줄마다 출력하고, 없으면 '통과'.
"""
import re, sys

PROFILE = ["콘셉트", "이름", "나이", "국적", "직업", "사는 곳"]
PROFILE_ALT = ["콘셉트", "이름", "나이", "소속", "직업", "사는 곳"]
LOOKS = ["점수", "첫인상", "키·체형", "몸매", "얼굴", "피부", "머리", "옷차림", "특징"]
CAP = {"몸매": 90, "얼굴": 50, "옷차림": 40, "첫인상": 25, "키·체형": 35, "피부": 25, "머리": 35, "특징": 40}
TABLE_PHRASES = ["자신 있는 남자", "말 걸기 부담", "외모만 보고", "힘 있는 남자", "멀리서 동경", "남자 입장", "타입", "배짱 좋은 남자", "용기 있는 남자", "대담한 남자"]
MEANING = {0: "평범한 얼굴", 1: "예쁘장한 편", 2: "호감형 미인", 3: "눈에 띄는 미인", 4: "보기 드문 미인", 5: "세기의 미인", 6: "어디서든 눈에 띄는 급"}
JARGON = [r"\d+\s*호", r"\b\d{2}[A-HJ]\b", r"아웃라인", r"인아웃", r"물방울형", r"\b\d{2}[A-H]컵"]
UNIT = r"\d+(\.\d+)?\s*(cm|kg)|\([WBH]\s*\d+"
DESIRE = [r"싶은", r"싶어", r"기억나", r"시선이", r"눈을 못", r"품에"]


def main(path):
    text = open(path, encoding="utf-8").read().split("\n---")[0]
    blocks, cur = {}, None
    for line in text.splitlines():
        s = line.strip().strip("`")
        if s in ("프로필", "외형"):
            cur = s; blocks[cur] = []
        elif cur and s.startswith("- ") and ":" in s:
            k, v = s[2:].split(":", 1)
            blocks[cur].append((k.strip(), v.strip()))
    errs = []
    for name, want in (("프로필", PROFILE), ("외형", LOOKS)):
        got = [k for k, _ in blocks.get(name, [])]
        if got != want and not (name == "프로필" and got == PROFILE_ALT):
            errs.append(f"{name} 항목/순서: {got} (기대 {want})")
    items = dict(blocks.get("프로필", []) + blocks.get("외형", []))
    c = items.get("콘셉트", "")
    m = re.fullmatch(r"《(.+)》", c)
    if not m:
        errs.append("콘셉트: 《 》로 감싸지 않음")
    elif len(m.group(1)) > 25:
        errs.append(f"콘셉트: {len(m.group(1))}자 (25자 안)")
    sc = items.get("점수", "")
    m = re.match(r"(\d+)/10 · (.+)", sc)
    if not m:
        errs.append("점수: 모양이 '정수/10 · 점수 옆 글'가 아님")
    else:
        v = float(m.group(1))
        if v < 7:
            errs.append(f"점수: {v} (최소 7)")
        if any(mm in m.group(2) for mm in MEANING.values()):
            errs.append("점수: 기준 표의 문구를 화면에 씀 (기준은 화면에 쓰지 않는다)")
        one = m.group(2)
        if re.search(r"\d", one):
            errs.append("점수: 점수 옆 글에 숫자가 있음 (수치는 키·체형과 몸매에만)")
        if "점수" in one:
            errs.append("점수: 점수 옆 글에 '점수'라는 낱말")
        if len(one) > 200:
            errs.append(f"점수: 점수 옆 글 {len(one)}자 (상한 200)")
        if "미인" not in one:
            errs.append("점수: 점수 옆 글에 그녀를 미인으로 짚는 말이 없음")
        sents = [x for x in re.split(r"(?<=다)\.\s*", one.strip()) if x]
        if len(sents) != 3 or not one.strip().endswith("다."):
            errs.append(f"점수: 점수 옆 글은 '~다.'로 끝나는 세 문장 (지금 {len(sents)})")
        if re.search(r"때문이다\.", one):
            errs.append("점수: 점수 옆 글을 '~때문이다'로 설명하며 끝냄")
        hit = [w for w in TABLE_PHRASES if w in one]
        if hit:
            errs.append(f"점수: 기준 표 문장을 옮겨 씀 {hit}")
    age = items.get("나이", "")
    if not re.fullmatch(r"\d+세|\d+세의 모습 · 실제 [\d,]+살", age):
        errs.append("나이: '25세' 또는 '28세의 모습 · 실제 1,200살' 모양")
    else:
        nums = [int(x.replace(",", "")) for x in re.findall(r"[\d,]+", age)]
        if min(nums) < 18:
            errs.append("나이: 만 18세 미만 (겉나이와 실제 나이 둘 다 18 이상. 그 나라 성년 나이 이상인지는 도우미가 따로 확인한다)")
    if (items.get("국적") or items.get("소속") or "").strip() in ("", "없음"):
        errs.append("국적/소속: '없음'은 쓰지 않는다 (속한 나라나 곳의 이름)")
    fi = items.get("첫인상", "")
    if re.search(r"\S+(은|는) [^,]+, \S+(은|는) ", fi):
        errs.append("첫인상: '…은/는 …, …은/는 …' 나열 꼴")
    if re.search(r"(여신|공주|마왕|왕녀|천사|악마) ?(체격|얼굴|몸|외모)", items.get("첫인상", "")):
        errs.append("첫인상: 신분·정체 낱말을 외형 낱말에 붙임")
    for k, v in items.items():
        if k in LOOKS and re.search(r"(해|야|지|어)[.!]?$", v.strip()):
            errs.append(f"{k}: 반말 끝맺음")
        if k == "몸매" and re.search(r"\d", re.sub(r"\d+인치", "", v)):
            errs.append("몸매: 숫자는 컵과 허리 인치만 (둘레 cm는 화면에 쓰지 않음)")
        if k in CAP and len(v) > CAP[k]:
            errs.append(f"{k}: {len(v)}자 (상한 {CAP[k]})")
        if k in LOOKS and k not in ("키·체형", "점수") and re.search(UNIT, v):
            errs.append(f"{k}: 수치가 있음 (키·체형과 몸매에만)")
        if k in LOOKS:
            for j in JARGON:
                if re.search(j, v):
                    errs.append(f"{k}: 전문 용어 '{re.search(j, v).group(0)}'")
            for d in ([] if k == "점수" else DESIRE):
                if re.search(d, v):
                    errs.append(f"{k}: 보는 사람 반응 의심 '{d}'")
    print("\n".join(errs) if errs else "통과")


if __name__ == "__main__":
    main(sys.argv[1])
