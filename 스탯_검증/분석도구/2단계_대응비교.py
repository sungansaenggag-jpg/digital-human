"""2단계 대응표 문서와 대응 일치도를 만든다.

쓰는 법: python -I 2단계_대응비교.py <스탯_검증 폴더> <번호표.csv> <배정_B.csv>
- 번호표.csv: 서브에이전트에게 준 문항 번호와 SAPA 문항 이름(q_...)의 짝
- 배정_B.csv: 서브에이전트가 낸 배정(번호, 칸, 방향)
출력: 결과/2단계_대응표.md, 결과/2단계_계산/대응일치.csv
판정 보류 기준: 한 칸에 내가 넣은 문항의 절반 넘게를 서브에이전트가 다른 칸(또는 없음)에 넣으면 그 칸은 보류.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

base, key_path, b_path = Path(sys.argv[1]), sys.argv[2], sys.argv[3]

info = {}
with open(base / '자료_원본/sapa_2013/ItemInfo696.csv', encoding='mac_roman') as f:
    for r in list(csv.reader(f))[1:]:
        info[r[0]] = r[1].replace('’', "'").replace('–', '-').strip()

mine = list(csv.DictReader(open(base / '분석도구/2단계_대응.csv', encoding='utf-8')))
num2q = {r['번호']: r['문항'] for r in csv.DictReader(open(key_path, encoding='utf-8'))}
theirs = {}
for r in csv.DictReader(open(b_path, encoding='utf-8-sig')):
    q = num2q.get(r['번호'].strip())
    if q:
        theirs[q] = (r['칸'].strip().replace(' (후보)', ''), r.get('방향', '').strip())

by_cell = defaultdict(list)
for r in mine:
    by_cell[r['칸']].append(r)

rows, lines = [], []
both = agree = 0
for cell, items in by_cell.items():
    same = sum(1 for r in items if theirs.get(r['문항'], ('', ''))[0] == cell)
    n = len(items)
    hold = (n - same) > n / 2
    rows.append({'칸': cell, '내 문항 수': n, '같게 넣은 수': same, '일치 비율': round(same / n, 2), '보류': '보류' if hold else ''})
    both += n
    agree += same

# 문항 단위 코헨 카파(내 배정이 있는 문항 + 섞어 넣은 다른 문항 전체)
labels_a, labels_b = [], []
mine_cell = {r['문항']: r['칸'] for r in mine}
for q, (c, _) in theirs.items():
    labels_a.append(mine_cell.get(q, '없음'))
    labels_b.append(c)
n = len(labels_a)
po = sum(a == b for a, b in zip(labels_a, labels_b)) / n
ca, cb = Counter(labels_a), Counter(labels_b)
pe = sum(ca[k] * cb.get(k, 0) for k in ca) / n / n
kappa = (po - pe) / (1 - pe)

out = base / '결과/2단계_계산'
with open(out / '대응일치.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

md = ['# 2단계 대응표', '',
      'SAPA 문항(영어)을 우리 칸에 대응시킨 판단 기록이다. 문항은 2013~2014 SAPA 자료(CC0)의 문항 정보 파일(ItemInfo696.csv)에서 왔다.',
      '방향 1은 문항에 "그렇다"일수록 칸이 높다는 뜻, -1은 거꾸로 매긴 문항이다.',
      '"독립 배정"은 이 작업을 모르는 서브에이전트가 칸정의서만 보고 같은 문항(내 문항 302개 + 섞어 넣은 다른 문항 60개)을 따로 넣은 칸이다.', '',
      f'- 문항 단위 일치: {po:.2f}, 코헨 카파: {kappa:.2f} (문항 {n}개)',
      f'- 내 대응 문항 {both}개 가운데 서브에이전트도 같은 칸에 넣은 것: {agree}개({agree / both:.0%})',
      '- 칸 단위 보류 기준: 내가 넣은 문항의 절반 넘게를 서브에이전트가 다른 칸에 넣으면 그 칸은 겹침 판정을 보류한다.', '']
for cell, items in by_cell.items():
    rr = next(x for x in rows if x['칸'] == cell)
    tag = ' — **보류**' if rr['보류'] else ''
    md += [f'## {cell} (문항 {rr["내 문항 수"]}개, 독립 배정 일치 {rr["같게 넣은 수"]}/{rr["내 문항 수"]}){tag}', '',
           '| 문항 | 방향 | 독립 배정 |', '|---|---|---|']
    for r in items:
        c, d = theirs.get(r['문항'], ('(없음)', ''))
        mark = '같음' if c == cell else f'{c}'
        md.append(f"| {info.get(r['문항'], r['문항'])} | {r['방향']} | {mark} |")
    md.append('')
(base / '결과/2단계_대응표.md').write_text('\n'.join(md), encoding='utf-8')
print(f'문항 일치 {po:.2f}, 카파 {kappa:.2f}, 내 문항 일치 {agree}/{both}')
for x in rows:
    if x['보류'] or x['일치 비율'] < 0.7:
        print(x)
