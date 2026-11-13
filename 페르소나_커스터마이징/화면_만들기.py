#!/usr/bin/env python3
"""모양 폴더의 항목 파일을 읽어 커스터마이징.html에 넣는다. 모델을 부르지 않는다.

python3 페르소나_커스터마이징/화면_만들기.py

- 항목/ 아래 사다리/, 저울/, 고르기/, 사연/, 직접쓰기/, 나무/ 폴더의 .md 파일을 모두 읽는다.
- 머리 줄과 영역(규칙/판정.md 2장), 모양별 틀(규칙/모양 파일의 1장), 대분류(규칙/대분류.md 1장 표)를 점검한다.
- 걸린 것이 있으면 출력하고 1로 끝난다. 화면은 바꾸지 않는다.
- 모두 통과하면 커스터마이징.html의 항목 자리(ITEMS-START와 ITEMS-END 사이)를 새로 채운다.
- 세계_고르기.html 을 세계 고르기 자리(WORLD-START와 WORLD-END 사이)에 넣는다(세계 카드의 '세계 고르러 가기'가 전체 화면으로 띄움).
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "커스터마이징.html"
FOLDERS = {"사다리": "ladder", "저울": "balance", "고르기": "pick", "사연": "story", "직접쓰기": "write", "나무": "tree"}
QUESTIONS = {}
AREAS = ["IDENTITY_AND_FACTS", "DIALOGUE_STYLE", "BEHAVIORAL_RULES", "PHYSICAL_TRAITS"]
STATUS = ("시험 전", "창작자 확인")
COMMON_KEYS = {"모양", "대분류", "영역", "차례", "상태", "넣지 않은 것", "까닭", "출처",
               "열리는 세계", "기준 세계", "주사위", "무게", "맞물림", "때"}  # 뒤 다섯은 규칙/판정.md 2.1, 5장
SHAPE_KEYS = {
    "ladder": {"열리는 세계", "설명", "높을수록", "영향의 흐름", "이웃 칸 경계"},
    "balance": {"설명", "왼쪽", "오른쪽", "A(오른쪽이 필요한 자리)", "B(왼쪽이 필요한 자리)"},
    "pick": {"고르는 수", "질문", "뽑는 수", "함께 안 뽑는 짝"},
    "story": {"숨기는 일"},
    "write": {"질문", "안내", "초안 문장", "칸", "단위", "최솟값", "최댓값"},
    "tree": {"질문"},
}
REQUIRED = {
    "ladder": ("설명", "높을수록", "열리는 세계"),
    "balance": ("설명", "왼쪽", "오른쪽", "A(오른쪽이 필요한 자리)", "B(왼쪽이 필요한 자리)"),
    "pick": ("고르는 수", "질문"),
    "story": ("숨기는 일",),
    "write": ("질문", "초안 문장", "칸"),
    "tree": ("질문",),
}
SHAPE_NAME = {"사다리": "사다리", "저울": "저울", "고르기": "고르기", "사연": "사연", "직접쓰기": "직접 쓰기", "나무": "나무"}
TREE_PARTS = {"박스": ["자리", "이름", "설명"], "영역": ["영역", "보기"], "문명": ["갈래", "문장", "보기"], "섭리": ["갈래", "문장", "보기"], "실재": ["실재", "영역", "섭리", "문장"], "말": ["문장"], "밖으로 간 것": ["것", "가는 곳"]}


def groups():
    text = (HERE / "규칙" / "대분류.md").read_text(encoding="utf-8")
    names, inside = [], False
    QUESTIONS.clear()
    for line in text.splitlines():
        if line.startswith("| 대분류 |"):
            inside = True
            continue
        if inside:
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            cell = cells[0]
            if cell and not set(cell) <= {"-"}:
                names.append(cell)
                QUESTIONS[cell] = cells[1] if len(cells) > 1 else ""
    return names


def parse(path):
    title, head, rows, header = None, {}, [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# ") and title is None:
            title = line[2:].strip()
        elif line.startswith("- ") and ":" in line and not rows and header is None:
            k, v = line[2:].split(":", 1)
            head[k.strip()] = v.strip()
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
            elif all(set(c) <= {"-", ":"} for c in cells):
                continue
            else:
                rows.append(cells)
        elif header is not None and rows and not line.strip():
            break
    return title, head, header, rows


def parse_parts(path):
    """나무 모양: '## 이름' 아래의 표를 이름별로 읽는다."""
    parts, name, header = {}, None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            name, header = line[3:].strip(), None
            parts[name] = {"header": None, "rows": []}
        elif name and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if parts[name]["header"] is None:
                parts[name]["header"] = cells
            elif all(set(c) <= {"-", ":"} for c in cells):
                continue
            else:
                parts[name]["rows"].append(cells)
    return parts


def tree_check(parts, err):
    for nm, hd in TREE_PARTS.items():
        if nm not in parts:
            err(f"'## {nm}' 표가 없다")
        elif parts[nm]["header"] != hd:
            err(f"'## {nm}' 표 머리가 '| {' | '.join(hd)} |'이 아니다")
    if any(nm not in parts or parts[nm]["header"] != hd for nm, hd in TREE_PARTS.items()):
        return None
    pad = lambda r, n: (r + [""] * n)[:n]
    eras = [pad(r, 3) for r in parts["문명"]["rows"]]
    feels = [pad(r, 3) for r in parts["섭리"]["rows"]]
    leaves = [pad(r, 4) for r in parts["실재"]["rows"]]
    feel_names = [f[0] for f in feels]
    if feel_names != ["자연", "신비", "과학", "신비와 과학"]:
        err("섭리 갈래가 '자연, 신비, 과학, 신비와 과학' 순서가 아니다")
    for e in eras:
        if not e[1]:
            err(f"문명 갈래 '{e[0]}'에 문장이 없다")
    names = [l[0] for l in leaves]
    groups = [pad(r, 2) for r in parts["영역"]["rows"]]
    gnames = [g[0] for g in groups]
    for l in leaves:
        if l[1] and l[1] not in gnames:
            err(f"실재 '{l[0]}'의 영역 '{l[1]}'가 '## 영역' 표에 없다")
    layers = [pad(r, 3) for r in parts["박스"]["rows"]]
    if [x[1] for x in layers] != ["섭리", "실재", "문명", "세계"]:
        err("박스 표의 이름은 섭리, 실재, 문명, 세계 차례여야 한다")
    for l in leaves:
        if not l[1] or not l[3]:
            err(f"실재 '{l[0]}'에 영역이나 문장이 없다")
        ks = l[2].split()
        if not ks or any(k not in ("자연", "신비", "과학") for k in ks):
            err(f"실재 '{l[0]}'의 섭리 칸은 자연, 신비, 과학 가운데서 띄어 써야 한다(신비와 과학은 둘을 모두 보인다)")
    return dict(question="", layers=layers, groups=groups, eras=eras, feels=feels,
                leaves=[[l[0], l[1], l[2].split(), l[3]] for l in leaves],
                talk=[r[0] for r in parts["말"]["rows"] if r and r[0]],
                away=[pad(r, 2) for r in parts["밖으로 간 것"]["rows"]])


def build():
    G = groups()
    items, bad = [], []
    for folder, shape in FOLDERS.items():
        d = HERE / "항목" / folder
        if not d.exists():
            continue
        for p in sorted(d.glob("*.md")):
            rel = f"항목/{folder}/{p.name}"
            title, h, header, rows = parse(p)
            err = lambda m: bad.append(f"{rel}: {m}")
            if not title:
                err("맨 위에 '# 항목 이름'이 없다")
            if h.get("모양") != SHAPE_NAME[folder]:
                err(f"모양이 '{h.get('모양')}'이다. 이 폴더에서는 '{SHAPE_NAME[folder]}'여야 한다")
            g = h.get("대분류", "")
            if g not in G:
                err(f"대분류 '{g}'가 규칙/대분류.md 표에 없다 ({', '.join(G)})")
            area = h.get("영역", "")
            if shape == "story" and area != "칸마다":
                err("사연의 영역 줄은 '칸마다'여야 한다")
            if shape != "story" and area not in AREAS:
                err(f"영역 '{area}'가 네 영역({', '.join(AREAS)}) 가운데 하나가 아니다")
            if h.get("때") and h["때"] not in ("수정", "아기", "어린이", "청소년", "어른"):
                err("때가 수정, 아기, 어린이, 청소년, 어른 가운데 하나가 아니다(규칙/판정.md 5.1)")
            for k in ("모양", "대분류", "영역", "차례", "상태", "때") + REQUIRED[shape]:
                if not h.get(k):
                    err(f"머리 줄 '{k}'가 없다")
            if h.get("상태") and h.get("상태") not in STATUS:
                err(f"상태 '{h.get('상태')}'가 '시험 전' 또는 '창작자 확인'이 아니다")
            for k in h:
                if k not in COMMON_KEYS | SHAPE_KEYS[shape]:
                    err(f"틀에 없는 머리 줄 '{k}'가 있다(덧붙일 수 있는 줄: 넣지 않은 것, 까닭, 출처, 그리고 판정.md 2.1의 주사위 줄)")
            if h.get("주사위") and h["주사위"] not in ("굴린다", "굴리지 않는다"):
                err("주사위 줄이 '굴린다' 또는 '굴리지 않는다'가 아니다")
            if shape == "pick" and h.get("고르는 수") == "여러 개" and not h.get("뽑는 수"):
                err("여러 개 고르기인데 '뽑는 수' 줄이 없다(규칙/고르기.md)")
            try:
                order = float(h["차례"]) if h.get("차례") else 999
            except ValueError:
                err(f"차례 '{h.get('차례')}'가 숫자가 아니다")
                order = 999
            it = {"id": f"{folder}-{p.stem}", "name": title or p.stem, "shape": shape, "group": g, "order": order,
                  "file": p.name, "area": area, "status": h.get("상태", ""), "trial": h.get("상태", "").startswith("시험 전")}
            if shape == "ladder":
                if not header or header[:4] != ["칸", "이름", "뜻", "영향"]:
                    err("표 머리가 '| 칸 | 이름 | 뜻 | 영향 |'이 아니다")
                else:
                    nums = []
                    for r in rows:
                        try:
                            nums.append(int(r[0]))
                        except (ValueError, IndexError):
                            err(f"칸 번호 '{r[0] if r else ''}'가 숫자가 아니다")
                    if nums and nums != list(range(1, len(nums) + 1)):
                        err("칸 번호가 1부터 1씩 이어지지 않는다")
                    if len(rows) < 2:
                        err("칸이 둘보다 적다")
                    it.update(cols=header[2:4], start=nums[0] if nums else 1,
                              stops=[[r[1], r[2], r[3]] for r in rows if len(r) >= 4],
                              ruler=h.get("설명", ""), world=h.get("열리는 세계", ""))
            elif shape == "balance":
                if len(rows) != 5 or any(len(r) < 3 for r in rows):
                    err("단계가 다섯 줄(| 단계 | 이름 | 행동 |)이 아니다")
                else:
                    for k in ("왼쪽", "오른쪽", "A(오른쪽이 필요한 자리)", "B(왼쪽이 필요한 자리)"):
                        if not h.get(k):
                            err(f"'{k}' 줄이 없다")
                    if rows[2][1] != "보통":
                        err("3단계 이름이 '보통'이 아니다")
                    it.update(steps=[r[1] for r in rows], lines=[r[2] for r in rows], ruler=h.get("설명", ""))
            elif shape == "pick":
                n = h.get("고르는 수", "")
                if n not in ("하나", "여러 개"):
                    err("고르는 수가 '하나' 또는 '여러 개'가 아니다")
                if len(rows) < 2 or any(len(r) < 2 for r in rows):
                    err("선택지가 둘보다 적거나 '| 선택지 | 문장 |' 모양이 아니다")
                grouped = bool(header) and len(header) >= 3 and header[2] == "무리"
                if header and header[:2] != ["선택지", "문장"]:
                    err("표 머리가 '| 선택지 | 문장 |' 또는 '| 선택지 | 문장 | 무리 |'가 아니다")
                if grouped and any(len(r) < 3 or not r[2] for r in rows):
                    err("무리 칸이 비어 있는 선택지가 있다")
                it.update(multi=(n == "여러 개"), question=h.get("질문", ""),
                          options=[[r[0], r[1], (r[2] if grouped and len(r) > 2 else "")] for r in rows if len(r) >= 2])
            elif shape == "story":
                if not header or header[:3] != ["칸", "영역", "안내"]:
                    err("표 머리가 '| 칸 | 영역 | 안내 |'이 아니다")
                for r in rows:
                    if len(r) < 3 or r[1] not in AREAS:
                        err(f"사연 칸 '{r[0] if r else ''}'의 영역이 네 영역 가운데 하나가 아니다")
                names = [r[0] for r in rows]
                for need in ("무슨 일이 있었나", "지금과 이어지는 고리", "누가 아나"):
                    if need not in names:
                        err(f"사연 칸 '{need}'가 없다")
                if h.get("숨기는 일") == "예":
                    for need in ("숨기는 방식", "털어놓게 되는 계기"):
                        if need not in names:
                            err(f"숨기는 일인데 '{need}' 칸이 없다")
                elif h.get("숨기는 일") == "아니요":
                    for extra in ("숨기는 방식", "털어놓게 되는 계기"):
                        if extra in names:
                            err(f"숨기는 일이 아닌데 '{extra}' 칸이 있다")
                elif h.get("숨기는 일") != "아니요":
                    err("'숨기는 일: 예 / 아니요' 줄이 없다")
                it.update(fields=[[r[0], r[2] if len(r) > 2 else "", r[1] if len(r) > 1 else ""] for r in rows])
            elif shape == "tree":
                t = tree_check(parse_parts(p), err)
                if t:
                    t["question"] = h.get("질문", "")
                    it.update(t)
            elif shape == "write":
                if not h.get("질문"):
                    err("질문이 없다")
                tpl = h.get("초안 문장", "")
                if tpl and "___" not in tpl:
                    err("초안 문장에 답이 들어갈 자리(___)가 없다")
                box = h.get("칸", "여러 줄")
                if box not in ("한 줄", "여러 줄", "숫자"):
                    err("칸이 '한 줄', '여러 줄', '숫자' 가운데 하나가 아니다")
                low = None
                if h.get("최솟값"):
                    try:
                        low = int(h["최솟값"])
                    except ValueError:
                        err(f"최솟값 '{h['최솟값']}'가 정수가 아니다")
                high = None
                if h.get("최댓값"):
                    try:
                        high = int(h["최댓값"])
                    except ValueError:
                        err(f"최댓값 '{h['최댓값']}'가 정수가 아니다")
                if box == "숫자" and not h.get("단위"):
                    err("숫자 칸인데 단위 줄이 없다")
                if "나이" in (title or "") and box == "숫자" and (low is None or low < 19):
                    err("나이를 묻는 숫자 칸은 최솟값이 19 이상이어야 한다(규칙/직접쓰기.md 2장)")
                it.update(question=h.get("질문", ""), hint=h.get("안내", ""), tpl=tpl,
                          oneline=(box in ("한 줄", "숫자")), number=(box == "숫자"), min=low, max=high, unit=h.get("단위", ""))
            items.append(it)
    items.sort(key=lambda i: (G.index(i["group"]) if i["group"] in G else 99, i["order"], i["file"]))
    return {"groups": G, "questions": dict(QUESTIONS), "areas": AREAS, "items": items}, bad


def main():
    data, bad = build()
    if bad:
        print("걸림:")
        for b in bad:
            print("  " + b)
        sys.exit(1)
    page = PAGE.read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    new, n = re.subn(r"/\*ITEMS-START\*/.*?/\*ITEMS-END\*/", lambda m: f"/*ITEMS-START*/{blob}/*ITEMS-END*/", page, flags=re.S)
    if n != 1:
        print("커스터마이징.html에 항목 자리(ITEMS-START … ITEMS-END)가 하나가 아니다")
        sys.exit(1)
    # 세계 고르기 시안(전체 화면)을 화면 안에 넣는다: WORLD-START … WORLD-END 사이
    world_file = HERE / "세계_고르기.html"
    if world_file.exists():
        wblob = json.dumps(world_file.read_text(encoding="utf-8"), ensure_ascii=False).replace("</", "<\\/")
        new, wn = re.subn(r"/\*WORLD-START\*/.*?/\*WORLD-END\*/", lambda m: f"/*WORLD-START*/{wblob}/*WORLD-END*/", new, flags=re.S)
        if wn != 1:
            print("커스터마이징.html에 세계 고르기 자리(WORLD-START … WORLD-END)가 하나가 아니다")
            sys.exit(1)
    PAGE.write_text(new, encoding="utf-8")
    counts = {}
    for i in data["items"]:
        counts[i["group"]] = counts.get(i["group"], 0) + 1
    print(f"통과: 항목 {len(data['items'])}개를 넣었다 " + ", ".join(f"{g} {c}" for g, c in counts.items()))


if __name__ == "__main__":
    main()
