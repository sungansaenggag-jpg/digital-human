#!/usr/bin/env python3
"""캐릭터 파일 데이터 영역의 길이를 잰다 (생성 과정 v0.4, 5단계). 모델을 부르지 않는다.

python3 scripts/persona_size.py personas/이름.md [다른 파일 …]

- 데이터 영역 = IDENTITY_AND_FACTS부터 PHYSICAL_TRAITS까지 (ROLE·CONSTRAINTS 제외), 공백 포함 글자 수.
- 권장 6,000~12,000자. 넘으면 '!'를 붙인다. 넘는 것이 잘못은 아니며, 설정집 21절에 무엇이 플레이에 쓰이는지 근거를 적는다.
- 영역별 글자 수와 줄(항목) 수도 보인다.
"""
import re
import sys
from pathlib import Path

LOW, HIGH = 6000, 12000
for a in sys.argv[1:] or [print(__doc__) or sys.exit(1)]:
    t = Path(a).read_text(encoding="utf-8")
    try:
        d = t[t.index("# IDENTITY_AND_FACTS"):t.index("# CONVERSATION START")]
    except ValueError:
        print(f"{Path(a).name}: 데이터 영역을 찾지 못함")
        continue
    parts = re.split(r"(?m)^# (IDENTITY_AND_FACTS|DIALOGUE_STYLE|BEHAVIORAL_RULES|PHYSICAL_TRAITS)\s*$", d)
    total = len(d.strip())
    flag = " !" if total > HIGH else (" (짧음)" if total < LOW else "")
    print(f"{Path(a).name}: 데이터 영역 {total:,}자{flag}")
    for k in range(1, len(parts), 2):
        body = parts[k + 1].strip()
        print(f"  {parts[k]}: {len(body):,}자, 항목 {sum(1 for l in body.splitlines() if l.startswith('- '))}")
