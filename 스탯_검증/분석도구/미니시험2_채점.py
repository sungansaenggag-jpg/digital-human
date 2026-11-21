"""미니 연기 시험 2차(A/B) 채점. 기준은 결과/미니시험2/계획.md.

  python 미니시험2_채점.py

읽는 것: 결과/미니시험/심은표.json(1차와 같은 사람), 결과/미니시험2/평가/섞은순서.json,
         결과/미니시험2/평가/<이름>_답.csv (극단A1, 극단A2, 극단B1, 극단B2, 세기A, 세기B, 짝A1, 짝A2, 짝B1, 짝B2)
내는 것: 결과/미니시험2/채점.json 과 화면 요약.

숫자를 보기 전에 정한 처리(계획.md에 없던 것):
- 칸 이름은 띄어쓰기를 빼고 맞춘다("즐거움추구" = "즐거움 추구").
- ③ "아래쪽 극단 칸에 매긴 값의 평균"에서 "모름"은 5(가운데)로 친다. 드러나지 않은 것은
  극단으로 읽히지 않은 것이기 때문이다. 매긴 칸만의 평균과 "모름" 개수도 같이 낸다.
"""
import csv
import json
from pathlib import Path

여기 = Path(__file__).resolve().parent
결과 = 여기.parent / '결과'
평가 = 결과 / '미니시험2' / '평가'
어려움 = {'지구력', '힘', '몸의 성별 전형성', '기억력', '머리 회전', '명성', '정리', '감정 기복'}
관용구_10 = ['불안', '내색', '끈기', '꼼꼼함', '소속욕', '가정욕']


def 읽기(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def 머리(r, *후보):
    for k in r:
        for h in 후보:
            if k and k.strip().startswith(h):
                return (r[k] or '').strip()
    return ''


def 붙여(s):
    return s.replace(' ', '')


def 극단_목록(사람):
    극단 = {}
    for n, p in 사람.items():
        xs = []
        for x in p['심은 칸'] + p['굴려서 나온 극단']:
            if x['값'] >= 9 or x['값'] <= 2:
                xs.append((x['칸'], x['값'], '높음' if x['값'] >= 9 else '낮음',
                           '어려움' if x['칸'] in 어려움 else '드러날 수 있음'))
        극단[n] = xs
    return 극단


def 극단_채점(name, 열쇠, 극단):
    k = 열쇠[name]['대화']
    고름 = {}
    for r in 읽기(평가 / f'{name}_답.csv'):
        L = 머리(r, '대화'); 쪽 = 머리(r, '쪽'); 칸 = 머리(r, '칸')
        고름.setdefault(k[L], {'높음': [], '낮음': []})[쪽].append(붙여(칸))
    셈 = {f'{쪽}_{구분}': [0, 0] for 쪽 in ['높음', '낮음'] for 구분 in ['드러날 수 있음', '어려움']}
    반대쪽 = 0
    상세 = []
    for n, xs in 극단.items():
        g = 고름.get(n, {'높음': [], '낮음': []})
        for 칸, 값, 쪽, 구분 in xs:
            hit = 붙여(칸) in g[쪽]
            wrong = 붙여(칸) in g['낮음' if 쪽 == '높음' else '높음']
            반대쪽 += wrong
            셈[f'{쪽}_{구분}'][1] += 1
            셈[f'{쪽}_{구분}'][0] += hit
            상세.append({'사람': n, '칸': 칸, '값': 값, '쪽': 쪽, '대본에서': 구분, '맞힘': hit, '반대쪽으로 고름': wrong})
    return {'셈(맞힘, 전체)': 셈, '반대쪽으로 고른 수': 반대쪽, '상세': 상세, '고른 것': 고름}


def 세기_채점(name, 열쇠, 사람, 극단):
    k = 열쇠[name]['대화']
    값들 = {}
    for r in 읽기(평가 / f'{name}_답.csv'):
        L = 머리(r, '대화'); 칸 = 머리(r, '칸'); v = 머리(r, '값')
        값들.setdefault(k[L], {})[붙여(칸)] = v
    out = {'값': 값들}
    out['관용구 10'] = [{'사람': n, '칸': x['칸'], '매긴 값': 값들.get(n, {}).get(붙여(x['칸']), '')}
                     for n, p in 사람.items() for x in p['심은 칸'] if x['칸'] in 관용구_10 and x['값'] == 10]
    out['꾸밈 3'] = [{'사람': n, '매긴 값': 값들.get(n, {}).get('꾸밈', '')}
                   for n, p in 사람.items() if p['값'].get('꾸밈') == 3]
    전부 = []
    for n, xs in 극단.items():
        for 칸, 값, 쪽, 구분 in xs:
            전부.append({'사람': n, '칸': 칸, '시트 값': 값, '쪽': 쪽, '대본에서': 구분,
                       '매긴 값': 값들.get(n, {}).get(붙여(칸), '')})
    out['극단 칸 매긴 값'] = 전부
    for 쪽 in ['낮음', '높음']:
        vs = [x['매긴 값'] for x in 전부 if x['쪽'] == 쪽 and x['대본에서'] == '드러날 수 있음']
        수 = [int(v) for v in vs if v.isdigit()]
        모름5 = [int(v) if v.isdigit() else 5 for v in vs]
        out[f'{쪽} 평균'] = {'모름=5': round(sum(모름5) / len(모름5), 2),
                           '매긴 것만': round(sum(수) / len(수), 2) if 수 else None,
                           '모름 수': len(vs) - len(수), '칸 수': len(vs)}
    return out


def 짝_채점(name, 열쇠):
    k = 열쇠[name]
    맞음 = 0
    상세 = []
    for r in 읽기(평가 / f'{name}_답.csv'):
        L = 머리(r, '대화'); s = 머리(r, '시트')
        ok = k['대화'][L] == k['시트'][s]
        맞음 += ok
        상세.append({'대화': L, '진짜 사람': k['대화'][L], '고른 시트의 사람': k['시트'][s], '맞음': ok, '확신': 머리(r, '확신')})
    return {'맞힌 수': 맞음, '상세': 상세}


def main():
    열쇠 = json.loads((평가 / '섞은순서.json').read_text(encoding='utf-8'))
    심은 = json.loads((결과 / '미니시험' / '심은표.json').read_text(encoding='utf-8'))
    사람 = {p['번호']: p for p in 심은['사람']}
    극단 = 극단_목록(사람)
    out = {'②극단': {}, '③세기': {}, '①′가린 짝짓기': {}, '판정': {}}
    for 조건 in 'AB':
        for i in (1, 2):
            out['②극단'][f'{조건}{i}'] = 극단_채점(f'극단{조건}{i}', 열쇠, 극단)
            out['①′가린 짝짓기'][f'{조건}{i}'] = 짝_채점(f'짝{조건}{i}', 열쇠)
        out['③세기'][조건] = 세기_채점(f'세기{조건}', 열쇠, 사람, 극단)

    # 적중률(드러날 수 있는 칸, 평가자 둘 평균)
    율 = {}
    for 조건 in 'AB':
        for 쪽 in ['높음', '낮음']:
            rs = []
            for i in (1, 2):
                a, b = out['②극단'][f'{조건}{i}']['셈(맞힘, 전체)'][f'{쪽}_드러날 수 있음']
                rs.append(a / b)
            율[f'{조건}_{쪽}'] = round(sum(rs) / 2, 4)
    판 = {'적중률': 율}
    c1 = 율['B_낮음'] - 율['A_낮음'] >= 0.15 - 1e-9
    c2 = 율['B_높음'] >= 율['A_높음'] - 0.05 - 1e-9
    aA = out['③세기']['A']['낮음 평균']['모름=5']; aB = out['③세기']['B']['낮음 평균']['모름=5']
    c3 = aB <= aA - 1 + 1e-9
    판['질문1 조건'] = {'아래쪽 +15%p': c1, '위쪽 -5%p 이내': c2, '③ 아래쪽 평균 1 이상 낮음': c3}
    판['질문1'] = 'B가 낫다' if (c1 and c2 and c3) else ('B가 아래쪽은 낫다' if c1 else '차이 없음')
    판['목표(B 위·아래 50% 이상)'] = 율['B_높음'] >= 0.5 and 율['B_낮음'] >= 0.5
    판['아래÷위'] = {c: round(율[f'{c}_낮음'] / 율[f'{c}_높음'], 2) if 율[f'{c}_높음'] else None for c in 'AB'}
    q2 = {}
    for 조건 in 'AB':
        ns = [out['①′가린 짝짓기'][f'{조건}{i}']['맞힌 수'] for i in (1, 2)]
        q2[조건] = {'맞힌 수': ns, '판정': '잘 된다' if min(ns) == 5 else ('된다' if min(ns) >= 3 else '안 된다')}
    판['질문2'] = q2
    out['판정'] = 판
    (결과 / '미니시험2' / '채점.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

    for 조건 in 'AB':
        for i in (1, 2):
            v = out['②극단'][f'{조건}{i}']
            print('②', 조건 + str(i), {k2: f'{a}/{b}' for k2, (a, b) in v['셈(맞힘, 전체)'].items()}, '반대쪽', v['반대쪽으로 고른 수'])
    for 조건 in 'AB':
        s = out['③세기'][조건]
        print('③', 조건, '낮음', s['낮음 평균'], '높음', s['높음 평균'])
        print('   관용구 10:', [(x['칸'], x['매긴 값']) for x in s['관용구 10']], '꾸밈 3:', [x['매긴 값'] for x in s['꾸밈 3']])
    print('판정:', json.dumps(판, ensure_ascii=False))


if __name__ == '__main__':
    main()
