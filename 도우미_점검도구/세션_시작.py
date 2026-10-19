"""세션을 시작하거나 대화가 요약(압축)된 직후 도우미에게 꼭 알아야 할 것을 다시 넣는다. 모델을 부르지 않는다.

.claude/settings.json 의 SessionStart 훅이 이 파일을 돌린다(시작, 이어하기, 요약 뒤 모두).
출력한 글이 그대로 도우미의 맥락에 들어간다. 그래서 짧게, 꼭 필요한 것만 쓴다.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "도우미_지침"

def learned():
    s = (G / "돕는_방법.md").read_text(encoding="utf-8")
    m = re.search(r"## 배운 것\n(.*?)(?=\n## )", s, re.S)
    return [l for l in (m.group(1) if m else "").splitlines() if l.startswith("- ")]

def unfinished_retro():
    """회고를 마치지 않은 파일(창작자 답이 비었거나 대기)을 찾는다."""
    out = []
    for f in sorted((G / "회고").glob("*.md")):
        m = re.search(r"- 창작자 답:\s*(.*)", f.read_text(encoding="utf-8"))
        if not m or not m.group(1).strip() or "대기" in m.group(1) or m.group(1).strip().startswith("("):
            out.append(f.relative_to(ROOT))
    return out[-3:]

print("[digital-human 저장소 도우미 안내 — 세션 시작 또는 대화 요약 직후]")
print("1. 먼저 읽는다: 도우미_지침/돕는_방법.md, 도우미_지침/창작자_프로필.md (요약 뒤라면 다시 확인). 지난 회고는 읽지 않는다.")
u = unfinished_retro()
if u:
    print("   회고 미완: " + ", ".join(map(str, u)) + " → 그 파일의 '실수'만 보고 돕는_방법.md 3장 '끝: 회고'의 행동을 먼저 한다.")
print("2. 배운 것(창작자가 '응' 한 규칙):")
for l in learned():
    print("   " + l)
print("3. 마무리할 때(창작자가 끝내자고 하면): 회고는 어떤 세션이든 도우미_지침/회고/YYYY-MM-DD_이름.md 에 4장 양식으로(인물이 없으면 작업 이름), 세션원문은 페르소나를 만들거나 다듬은 세션만 세션원문/YYYY-MM-DD_이름.md, 프로필 고치기, 커밋 이름 sungansaenggag-jpg / sungansaenggag@gmail.com, 끝으로 python3 도우미_점검도구/전체_점검.py 가 '전체 통과'일 때까지.")
print("4. 답은 쉬운 한국어, 질문은 하나씩 추천과 함께. 저장소는 늘 깔끔하게(지난 것은 깃 기록에 맡김).")
