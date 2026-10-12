#!/usr/bin/env python3
"""연기 시험 출력이나 입력 파일에서 고른 장면만 잘라 낸다.
문장 몇 줄만 고친 판을 다시 시험할 때, 이전 판 출력에서 같은 장면만 잘라 함께 채점한다.

python3 tools/subset.py RUN.md L8,L26,L47 > out.md     # 출력 파일 (## L번호 단위)
python3 tools/subset.py inputs.md L8,L26,L47 > sub.md  # 입력 파일 (- L번호 줄 단위)
"""
import re
import sys
from pathlib import Path

path, keep = Path(sys.argv[1]), sys.argv[2].split(",")
text = path.read_text(encoding="utf-8")
if re.search(r"(?m)^## L\d+", text):
    parts = re.split(r"(?m)^(?=## L\d+\s*$)", text)
    found = {p.split("\n", 1)[0][3:].strip(): p.rstrip() + "\n\n" for p in parts if p.startswith("## L")}
    sys.stdout.write("".join(found[k] for k in keep if k in found))
else:
    lines = text.splitlines()
    head = [ln for ln in lines if not re.match(r"- L\d+ ", ln)]
    sel = [ln for ln in lines if re.match(r"- L\d+ ", ln) and ln.split(" ")[1] in keep]
    sys.stdout.write("\n".join(head).rstrip() + "\n\n" + "\n".join(sel) + "\n")
