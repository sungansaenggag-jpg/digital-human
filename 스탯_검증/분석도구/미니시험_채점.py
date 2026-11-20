"""미니 연기 시험 채점(결과/미니시험_계획.md 6번 기준).

  python 미니시험_채점.py <평가 폴더>
평가 폴더에는 열쇠.json(섞은 순서)과 짝1/짝2/극단1/극단2/세기 폴더의 답.csv가 있어야 한다.
결과는 결과/미니시험/채점.json 과 화면에 낸다.
"""
import csv
import json
import sys
from pathlib import Path

여기 = Path(__file__).resolve().parent
결과 = 여기.parent / '결과' / '미니시험'
관용구_10 = ['불안', '내색', '끈기', '꼼꼼함', '소속욕', '가정욕']


def 읽기(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def 머리(r, *후보):
    for k in r:
        for h in 후보:
            if k.strip().startswith(h):
                return r[k].strip()
    return ''


def main(평가):
    평가 = Path(평가)
    열쇠 = json.loads((평가 / '열쇠.json').read_text(encoding='utf-8'))
    심은 = json.loads((결과 / '심은표.json').read_text(encoding='utf-8'))
    사람 = {p['번호']: p for p in 심은['사람']}
    out = {}

    # ① 짝짓기
    짝 = {}
    for name in ['짝1', '짝2']:
        k = 열쇠[name]
        맞음 = 0
        상세 = []
        for r in 읽기(평가 / name / '답.csv'):
            L = 머리(r, '대화'); s = int(머리(r, '시트'))
            ok = k['대화'][L] == k['시트'][str(s)] if str(s) in k['시트'] else k['대화'][L] == k['시트'][s]
            맞음 += ok
            상세.append({'대화': L, '진짜 사람': k['대화'][L], '고른 시트의 사람': k['시트'][str(s)], '맞음': ok})
        짝[name] = {'맞힌 수': 맞음, '상세': 상세}
    out['①짝짓기'] = 짝

    # 극단 목록(사람 번호 → [(칸, 값, 쪽, 대본에서)])
    극단 = {}
    for n, p in 사람.items():
        xs = [(x['칸'], x['값'], '높음' if x['값'] >= 9 else '낮음', x['대본에서']) for x in p['심은 칸'] if x['값'] >= 9 or x['값'] <= 2]
        xs += [(x['칸'], x['값'], '높음' if x['값'] >= 9 else '낮음', x['대본에서']) for x in p['굴려서 나온 극단']]
        극단[n] = xs

    # ② 극단 맞히기
    맞히기 = {}
    for name in ['극단1', '극단2']:
        k = 열쇠[name]['대화']
        고름 = {}
        for r in 읽기(평가 / name / '답.csv'):
            L = 머리(r, '대화'); 쪽 = 머리(r, '쪽'); 칸 = 머리(r, '칸')
            고름.setdefault(k[L], {'높음': [], '낮음': []})[쪽].append(칸)
        셈 = {f'{쪽}_{구분}': [0, 0] for 쪽 in ['높음', '낮음'] for 구분 in ['드러날 수 있음', '어려움']}
        반대쪽 = 0
        상세 = []
        for n, xs in 극단.items():
            g = 고름.get(n, {'높음': [], '낮음': []})
            for 칸, 값, 쪽, 구분 in xs:
                hit = 칸 in g[쪽]
                wrong = 칸 in g['낮음' if 쪽 == '높음' else '높음']
                반대쪽 += wrong
                셈[f'{쪽}_{구분}'][1] += 1
                셈[f'{쪽}_{구분}'][0] += hit
                상세.append({'사람': n, '칸': 칸, '값': 값, '쪽': 쪽, '대본에서': 구분, '맞힘': hit, '반대쪽으로 고름': wrong})
        맞히기[name] = {'셈(맞힘, 전체)': 셈, '반대쪽으로 고른 수': 반대쪽, '상세': 상세, '고른 것': 고름}
    out['②극단'] = 맞히기

    # ③ 세기 매기기
    k = 열쇠['세기']['대화']
    값들 = {}
    for r in 읽기(평가 / '세기' / '답.csv'):
        L = 머리(r, '대화'); 칸 = 머리(r, '칸'); v = 머리(r, '값')
        값들.setdefault(k[L], {})[칸] = v
    세기 = {'값': 값들}
    관용 = []
    for n, p in 사람.items():
        for x in p['심은 칸']:
            if x['칸'] in 관용구_10 and x['값'] == 10:
                관용.append({'사람': n, '칸': x['칸'], '매긴 값': 값들.get(n, {}).get(x['칸'], '')})
    세기['관용구 10'] = 관용
    꾸밈 = [{'사람': n, '시트 값': p['값'].get('꾸밈'), '매긴 값': 값들.get(n, {}).get('꾸밈', '')} for n, p in 사람.items()]
    세기['꾸밈'] = 꾸밈
    전부 = []
    for n, xs in 극단.items():
        for 칸, 값, 쪽, 구분 in xs:
            전부.append({'사람': n, '칸': 칸, '시트 값': 값, '쪽': 쪽, '대본에서': 구분, '매긴 값': 값들.get(n, {}).get(칸, '')})
    세기['극단 칸 매긴 값'] = 전부
    out['③세기'] = 세기
    (결과 / '채점.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

    # 화면 요약
    print('① 짝짓기:', {n: v['맞힌 수'] for n, v in 짝.items()})
    for name, v in 맞히기.items():
        print('②', name, {k2: f'{a}/{b}' for k2, (a, b) in v['셈(맞힘, 전체)'].items()}, '반대쪽', v['반대쪽으로 고른 수'])
    print('③ 관용구 10:', [(x['칸'], x['매긴 값']) for x in 관용])
    print('③ 꾸밈:', [(x['사람'], x['시트 값'], x['매긴 값']) for x in 꾸밈])
    print('③ 극단 칸:', [(x['사람'], x['칸'], x['시트 값'], x['매긴 값'], x['대본에서'][:2]) for x in 전부])


if __name__ == '__main__':
    main(sys.argv[1])
