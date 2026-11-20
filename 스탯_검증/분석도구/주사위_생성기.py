"""스탯 시트 주사위 생성기(원본).

- 1~10 칸은 공용 희귀도 표를 따른다(10 = 백만 분의 1, 9 이상 = 만 분의 1, 8 이상 = 1%, 7 이상 = 10%,
  6 이상 = 30%, 5 = 가운데 40%, 4 이하 = 30%, 3 이하 = 10%, 2 이하 = 1%, 1 = 만 분의 1).
- 조건부 칸(조건부_효과.csv)은 성별·연령대 집단마다 정규분포를 놓고, 집단을 모두 합친 분포에서
  1~10 경계를 다시 계산해 집단별 확률을 낸다. 그래서 합치면 공용 표와 같다(스스로 검사한다).
- 사실 칸(몸의 성별, 성적 지향, 나이, 학력, 혼인, 자녀 수, 고향 크기, 고향 거리, 사는 곳 크기)은
  주사위표.md의 굴림표를 그대로 옮겼다.

쓰는 법(저장소 밖 가상 환경의 파이썬으로, 표준 라이브러리만 쓴다):
  python 주사위_생성기.py 검사            합친 분포가 공용 표와 같은지 본다
  python 주사위_생성기.py 표              ../주사위표_조건부.md 를 새로 쓴다
  python 주사위_생성기.py 보기 키 남       한 칸, 한 집단의 표를 화면에 보인다(집단: 남, 여, 20대, 70대, 남 70대 …)
  python 주사위_생성기.py 사람 3 --씨앗 7  사람 3명을 굴려 보인다
"""
import csv
import random
import re
import sys
from pathlib import Path
from statistics import NormalDist

여기 = Path(__file__).resolve().parent
검증 = 여기.parent

# 공용 표: 값 k 이하가 나올 누적 확률(k = 1..9)
누적 = [1e-4, 0.01, 0.10, 0.30, 0.70, 0.90, 0.99, 0.9999, 0.999999]
공용확률 = [누적[0]] + [누적[i] - 누적[i - 1] for i in range(1, 9)] + [1 - 누적[8]]

성별비 = {'남': 0.49, '여': 0.51}
연령대 = ['19~29세', '30대', '40대', '50대', '60대', '70대', '80세 이상']
연령대짧게 = ['20대', '30대', '40대', '50대', '60대', '70대', '80대']
연령비 = [0.15, 0.15, 0.18, 0.20, 0.17, 0.09, 0.06]  # 주사위표 3. 나이


def 효과_읽기():
    효과 = {}
    with open(여기 / '조건부_효과.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            성 = float(r['성별차_남빼기여']) if r['성별차_남빼기여'].strip() else None
            나이칸 = [k for k in r if k.startswith('나이_')]
            나이 = [float(r[k]) for k in 나이칸] if r[나이칸[0]].strip() else None
            효과[r['칸']] = {'성': 성, '나이': 나이, '어림값': r['어림값'], '출처키': r['출처키']}
    return 효과


def 집단_목록(e):
    """칸의 집단: [(이름, 무게, 평균)]. 집단 안 표준편차는 1로 둔다."""
    성들 = [('남', 성별비['남'], e['성'] / 2), ('여', 성별비['여'], -e['성'] / 2)] if e['성'] is not None else [('', 1.0, 0.0)]
    나이들 = [(연령대짧게[i], 연령비[i], e['나이'][i]) for i in range(7)] if e['나이'] is not None else [('', 1.0, 0.0)]
    out = []
    for s, ws, ms in 성들:
        for a, wa, ma in 나이들:
            out.append(((s + ' ' + a).strip(), ws * wa, ms + ma))
    return out


def 경계(집단):
    합 = sum(w for _, w, _ in 집단)
    F = lambda x: sum(w * NormalDist(m, 1).cdf(x) for _, w, m in 집단) / 합
    lo0 = min(m for *_, m in 집단) - 12
    hi0 = max(m for *_, m in 집단) + 12
    th = []
    for c in 누적:
        lo, hi = lo0, hi0
        for _ in range(200):
            mid = (lo + hi) / 2
            if F(mid) < c:
                lo = mid
            else:
                hi = mid
        th.append((lo + hi) / 2)
    return th


def 집단확률(m, th):
    d = NormalDist(m, 1)
    c = [0.0] + [d.cdf(t) for t in th] + [1.0]
    return [c[i + 1] - c[i] for i in range(10)]


_표기억 = {}


def 칸_표(e):
    """칸의 집단별 확률. 같은 효과 크기면 한 번만 계산해 기억해 둔다(사람을 많이 굴릴 때 빠르게)."""
    열쇠 = (e['성'], tuple(e['나이']) if e['나이'] is not None else None)
    if 열쇠 not in _표기억:
        집단 = 집단_목록(e)
        th = 경계(집단)
        _표기억[열쇠] = {이름: (w, 집단확률(m, th)) for 이름, w, m in 집단}
    return _표기억[열쇠]


def 검사(효과, 허용=1e-6, 조용히=False):
    나쁨 = []
    for 칸, e in 효과.items():
        표 = 칸_표(e)
        합 = sum(w for w, _ in 표.values())
        합친 = [sum(w * p[k] for w, p in 표.values()) / 합 for k in range(10)]
        for k in range(10):
            상대 = abs(합친[k] - 공용확률[k]) / 공용확률[k]
            if 상대 > 허용 * 1e3 and abs(합친[k] - 공용확률[k]) > 허용:
                나쁨.append((칸, k + 1, 합친[k], 공용확률[k]))
        for 이름, (w, p) in 표.items():
            if abs(sum(p) - 1) > 1e-9:
                나쁨.append((칸, 이름, sum(p), 1))
    if not 조용히:
        if 나쁨:
            print('검사 실패:')
            for x in 나쁨:
                print('  ', x)
        else:
            print(f'검사 통과: 조건부 칸 {len(효과)}개 모두, 집단을 합친 분포가 공용 표와 같다(값마다 상대 오차 0.1% 안).')
    return not 나쁨


# ---------- 사람이 읽는 100면체 표 ----------

def 백면체(p, 깊이=1, 최대깊이=3):
    """확률 p[0..9](값 1..10)를 100면체 표로. 한 칸에 값이 섞이면 다시 굴림 표를 붙인다.
    돌려주는 것: [(시작, 끝, 값 또는 ('다시', 하위표))]"""
    누 = [0.0]
    for x in p:
        누.append(누[-1] + x)
    return _나누기(누, 0.0, 1.0, 깊이, 최대깊이)


def _나누기(누, lo, hi, 깊이, 최대깊이):
    """이 구간을 100칸으로 나눈다. 한 칸 안에 값이 섞이면 더 많이 겹치는 값에 붙이되,
    그러면 아예 사라지는 값(이 구간에서 온전한 칸이 하나도 없는 값)이 있을 때만 다시 굴림 표를 붙인다.
    그래서 손 표는 칸 경계에서 1%p 안쪽의 반올림이 생기지만, 드문 값(9, 10, 1 등)은 빠지지 않는다."""
    w = (hi - lo) / 100
    겹들 = []
    for i in range(100):
        a, b = lo + i * w, lo + (i + 1) * w
        겹 = [(min(b, 누[v + 1]) - max(a, 누[v]), v + 1) for v in range(10)]
        겹들.append([(x, v) for x, v in 겹 if x > w * 1e-9])
    온전 = {g[0][1] for g in 겹들 if len(g) == 1}
    칸들 = []
    for i, 겹 in enumerate(겹들):
        a, b = lo + i * w, lo + (i + 1) * w
        사라질 = [v for x, v in 겹 if v not in 온전]
        if len(겹) == 1 or 깊이 >= 최대깊이 or not 사라질:
            칸들.append(max(겹)[1])
            온전.add(max(겹)[1])
        else:
            칸들.append(('다시', _나누기(누, a, b, 깊이 + 1, 최대깊이)))
    out = []
    for i, v in enumerate(칸들):
        if out and not isinstance(v, tuple) and out[-1][2] == v:
            out[-1] = (out[-1][0], i + 1, v)
        else:
            out.append((i + 1, i + 1, v))
    return out


def _면(n):
    return '00' if n == 100 else f'{n:02d}'


def 표_글(rows, 이름='', 깊이=0):
    줄 = []
    하위 = []
    글자 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for a, b, v in rows:
        범위 = _면(a) if a == b else f'{_면(a)}~{_면(b)}'
        if isinstance(v, tuple):
            표이름 = f'{이름}{글자[len(하위)]}' if 이름 else 글자[len(하위)]
            줄.append(f'| {범위} | 다시 굴림 → 표 {표이름} |')
            하위.append((표이름, v[1]))
        else:
            줄.append(f'| {범위} | **{v}** |')
    글 = '| 100면체 | 값 |\n|---|---|\n' + '\n'.join(줄) + '\n'
    for 표이름, sub in 하위:
        글 += f'\n표 {표이름}\n\n' + 표_글(sub, 표이름, 깊이 + 1)
    return 글


def 퍼센트(p):
    def f(x):
        x *= 100
        if x == 0:
            return '0'
        if x >= 1:
            return f'{x:.0f}%'
        if x >= 0.01:
            return f'{x:.2f}%'
        return f'{x:.1e}%'.replace('e-0', 'e-')
    return ' | '.join(f(x) for x in p)


def 한_집단_글(칸, 이름, p):
    글 = f'#### {칸} — {이름}\n\n| 값 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |\n|---|---|---|---|---|---|---|---|---|---|---|\n'
    글 += f'| 확률 | {퍼센트(p)} |\n\n'
    글 += 표_글(백면체(p)) + '\n'
    return 글


def 표_쓰기(효과):
    ok = 검사(효과, 조용히=True)
    글 = ['# 주사위표: 조건부 칸(생성기가 만든 표)\n',
          '`분석도구/주사위_생성기.py`가 `분석도구/조건부_효과.csv`로 만든 표다. 손으로 고치지 말고 생성기를 다시 돌린다.',
          '집단을 모두 합친 분포는 `주사위표.md`의 1~10 칸 공용 표와 같다(생성기가 스스로 검사한다: '
          + ('통과' if ok else '실패') + ').',
          '효과 크기는 모두 어림값이다(출처는 `자료_출처.md`). 성별은 몸의 성별, 연령대는 나이 표의 연령대를 쓴다.',
          '100면체 표는 손으로 굴리기 쉽게 칸 경계를 가까운 값에 붙여서, 값마다 1%p 안쪽의 반올림이 있다. 드문 값은 다시 굴림 표로 남겼다. 정확한 확률은 각 표 위의 "확률" 줄이고, 생성기는 이 확률로 굴린다.',
          '조건부가 아닌 1~10 칸은 `주사위표.md`의 공용 표로 굴린다.\n']
    for 칸, e in 효과.items():
        조건 = '성별 × 연령대' if e['성'] is not None and e['나이'] is not None else ('성별' if e['성'] is not None else '연령대')
        글.append(f'\n## {칸} ({조건})\n')
        for 이름, (w, p) in 칸_표(e).items():
            글.append(한_집단_글(칸, 이름, p))
    (검증 / '주사위표_조건부.md').write_text('\n'.join(글), encoding='utf-8')
    print('주사위표_조건부.md 를 썼다.', '검사 통과' if ok else '검사 실패')


# ---------- 사실 칸 ----------

def _표굴림(rng, 표):
    """표: [(끝 번호, 값)] 1..100. 100면체 하나로 굴린다."""
    n = rng.randint(1, 100)
    for 끝, v in 표:
        if n <= 끝:
            return v


def 공용굴림(rng):
    n = rng.randint(1, 100)
    if n == 1:
        return 1 if rng.randint(1, 100) == 1 else 2
    if n <= 10: return 3
    if n <= 30: return 4
    if n <= 70: return 5
    if n <= 90: return 6
    if n <= 99: return 7
    if rng.randint(1, 100) != 100: return 8
    return 9 if rng.randint(1, 100) != 100 else 10


def 확률굴림(rng, p):
    x = rng.random()
    s = 0.0
    for k, q in enumerate(p):
        s += q
        if x < s:
            return k + 1
    return 10


사실표 = {
    '몸의 성별': [(49, '남'), (100, '여')],
    '성적 지향': [(94, '이성애'), (97, '양성애'), (99, '동성애'), (100, '무성애')],
    '고향 크기': [(40, '대도시'), (75, '중소도시'), (100, '읍면')],
    '고향 거리': [(40, '같은 시군구'), (58, '같은 시도'), (96, '다른 시도'), (100, '외국')],
    '사는 곳 크기': [(50, '대도시'), (82, '중소도시'), (100, '읍면')],
}
학력표 = {  # 19~24, 25~39, 40~59, 60+
    '19~24': [(2, '중졸'), (80, '고졸'), (92, '전문대졸'), (100, '대졸')],
    '25~39': [(1, '중졸'), (28, '고졸'), (46, '전문대졸'), (92, '대졸'), (99, '석사'), (100, '박사')],
    '40~59': [(2, '초졸 이하'), (7, '중졸'), (45, '고졸'), (60, '전문대졸'), (93, '대졸'), (99, '석사'), (100, '박사')],
    '60+': [(28, '초졸 이하'), (45, '중졸'), (78, '고졸'), (83, '전문대졸'), (97, '대졸'), (99, '석사'), (100, '박사')],
}
혼인표 = [  # 연령대 순서
    [(90, '미혼'), (99, '기혼'), (100, '이혼')],
    [(42, '미혼'), (96, '기혼'), (99, '이혼'), (100, '사별')],
    [(18, '미혼'), (91, '기혼'), (99, '이혼'), (100, '사별')],
    [(8, '미혼'), (88, '기혼'), (96, '이혼'), (100, '사별')],
    [(4, '미혼'), (84, '기혼'), (93, '이혼'), (100, '사별')],
    [(2, '미혼'), (60, '기혼'), (65, '이혼'), (100, '사별')],
    [(2, '미혼'), (60, '기혼'), (65, '이혼'), (100, '사별')],
]
자녀표 = [
    [(50, 0), (85, 1), (98, 2), (100, '3 이상')],
    [(28, 0), (63, 1), (95, 2), (100, '3 이상')],
    [(12, 0), (38, 1), (88, 2), (100, '3 이상')],
    [(7, 0), (28, 1), (80, 2), (100, '3 이상')],
    [(5, 0), (20, 1), (66, 2), (100, '3 이상')],
    [(4, 0), (14, 1), (50, 2), (100, '3 이상')],
    [(4, 0), (14, 1), (50, 2), (100, '3 이상')],
]
나이표 = [(15, 0), (30, 1), (48, 2), (68, 3), (85, 4), (94, 5), (100, 6)]


def 칸_목록():
    """칸정의서에서 1~10 칸과 사실 칸 이름을 읽는다."""
    열 = []
    for f in sorted((검증 / '칸정의서').glob('*.md')):
        덩어리 = f.stem
        for 줄 in f.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\| ([^|]+?) \|(.*)$', 줄)
            if not m or m.group(1) in ('칸', '---'):
                continue
            칸 = m.group(1).strip()
            if 칸.startswith('-'):
                continue
            사실 = 덩어리 == '상태' and '사실' in m.group(2).split('|')[0]
            열.append((덩어리, 칸, 사실))
    return 열


def 사람_굴리기(rng, 효과):
    p = {}
    성 = _표굴림(rng, 사실표['몸의 성별']); p['몸의 성별'] = 성
    p['성적 지향'] = _표굴림(rng, 사실표['성적 지향'])
    대 = _표굴림(rng, 나이표)
    if 대 == 0:
        나이 = 19 if rng.randint(1, 100) <= 9 else 20 + rng.randint(0, 9)
    else:
        나이 = 20 + 대 * 10 + rng.randint(0, 9)
    p['나이'] = 나이
    학 = '19~24' if 나이 <= 24 else '25~39' if 나이 <= 39 else '40~59' if 나이 <= 59 else '60+'
    p['학력'] = _표굴림(rng, 학력표[학])
    p['혼인'] = _표굴림(rng, 혼인표[대])
    p['자녀 수'] = (0 if rng.randint(1, 100) <= 97 else 1) if p['혼인'] == '미혼' else _표굴림(rng, 자녀표[대])
    p['고향 크기'] = _표굴림(rng, 사실표['고향 크기'])
    p['고향 거리'] = _표굴림(rng, 사실표['고향 거리'])
    p['사는 곳 크기'] = p['고향 크기'] if p['고향 거리'] == '같은 시군구' else _표굴림(rng, 사실표['사는 곳 크기'])
    for 덩어리, 칸, 사실 in 칸_목록():
        if 사실:
            continue
        if 칸 in 효과:
            표 = 칸_표(효과[칸])
            e = 효과[칸]
            이름 = ((성 if e['성'] is not None else '') + ' ' + (연령대짧게[대] if e['나이'] is not None else '')).strip()
            p[칸] = 확률굴림(rng, 표[이름][1])
        else:
            p[칸] = 공용굴림(rng)
    return p


def main(argv):
    효과 = 효과_읽기()
    if not argv or argv[0] == '검사':
        sys.exit(0 if 검사(효과) else 1)
    if argv[0] == '표':
        표_쓰기(효과)
    elif argv[0] == '보기':
        칸, 집단 = argv[1], ' '.join(argv[2:])
        표 = 칸_표(효과[칸])
        print(한_집단_글(칸, 집단, 표[집단][1]))
    elif argv[0] == '사람':
        n = int(argv[1]) if len(argv) > 1 else 1
        씨앗 = int(argv[argv.index('--씨앗') + 1]) if '--씨앗' in argv else None
        rng = random.Random(씨앗)
        for i in range(n):
            print(사람_굴리기(rng, 효과))
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
