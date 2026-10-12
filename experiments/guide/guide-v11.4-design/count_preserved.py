"""기존 완성본의 데이터 문장이 설계 AI 출력에 그대로 남았는지 센다.
사용: python3 count_preserved.py migrate.md runs/design-migrate-*.md
- 원문 항목: migrate.md의 네 데이터 영역에서 '- '로 시작하는 줄 하나
- 그대로: 출력에 같은 문자열이 있음
- 고쳐 씀: 그대로는 없지만 출력의 한 줄과 유사도 0.6 이상
- 빠짐: 둘 다 아님"""
import re, sys, difflib

AREAS = ("IDENTITY_AND_FACTS", "DIALOGUE_STYLE", "BEHAVIORAL_RULES", "PHYSICAL_TRAITS")

def data_sentences(text):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            on = any(a in line for a in AREAS)
            continue
        if on and line.strip().startswith("- "):
            out.append(line.strip()[2:].strip())
    return out

def all_sentences(text):
    return [s.strip(" -*") for s in text.splitlines() if len(s.strip()) > 5]

orig = data_sentences(open(sys.argv[1], encoding="utf-8").read())
print(f"원문 데이터 항목 {len(orig)}개")
for path in sys.argv[2:]:
    out = open(path, encoding="utf-8").read()
    outs = all_sentences(out)
    same = rew = 0
    for s in orig:
        if s in out:
            same += 1
        elif any(difflib.SequenceMatcher(None, s, o).ratio() >= 0.6 for o in outs):
            rew += 1
    print(f"{path}: 그대로 {same}, 고쳐 씀 {rew}, 빠짐 {len(orig)-same-rew}")
