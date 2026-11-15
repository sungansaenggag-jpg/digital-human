"""3단계 판정자 일치도 계산.

쓰는 법: python -I 3단계_일치도.py <스탯_검증 폴더> <답 폴더> <인물표.csv>
- 답 폴더: 인물번호_A.csv, 인물번호_B.csv (열: 덩어리,칸,적는 꼴,값,근거,고집근거)
- 인물표: 번호,이름,출처,경로
출력(결과/3단계_계산/):
- 칸별.csv: 1~10 칸마다 ICC(2,1), 평균 차이, 1칸 이내 일치 비율, 최대 차이, 모름 비율, 모름 엇갈림, 잘 안 맞음 표시
- 사실칸.csv: 사실 칸마다 일치 비율, 모름 비율
- 덩어리별.csv: 덩어리마다 칸을 모두 쌓아 낸 ICC(2,1)과 평균 차이
- 지켜볼짝.csv, 고집근거.csv, 출처별.csv
- 값.csv: 인물 이름과 두 판정자의 값(근거 문장은 저장소에 남기지 않는다)
- 메모.txt: 판정자가 적은 빠진 특성·건강 판정·어려웠던 칸(저장소 밖 임시 폴더에만 쓴다)
잘 안 맞는 칸 기준(미리 정함): 평균 차이 2 이상, 또는 한 인물에서라도 3 이상 차이.
"""
import csv
import sys
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import pingouin as pg

base, ans_dir, people_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out = base / '결과' / '3단계_계산'
out.mkdir(parents=True, exist_ok=True)

people = list(csv.DictReader(open(people_path, encoding='utf-8')))
rows, memos = [], []
for p in people:
    for j in 'AB':
        f = ans_dir / f"{p['번호']}_{j}.csv"
        if not f.exists():
            print('없음:', f.name)
            continue
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            if r['덩어리'].strip() == '메모':
                memos.append((p['번호'], p['이름'], j, r['칸'].strip(), r.get('근거', '').strip()))
                continue
            rows.append({'번호': p['번호'], '이름': p['이름'], '출처': p['출처'], '판정자': j,
                         '덩어리': r['덩어리'].strip(), '칸': r['칸'].strip(), '꼴': r['적는 꼴'].strip(),
                         '값': r['값'].strip(), '근거': r.get('근거', '').strip(), '고집근거': (r.get('고집근거') or '').strip()})
df = pd.DataFrame(rows)
df['모름'] = df['값'].str.contains('모름')
df.loc[df['꼴'].str.startswith('1~10'), '꼴'] = '1~10'
df['수'] = pd.to_numeric(df['값'].str.extract(r'^(\d+)')[0], errors='coerce')
num_cells = df[df['꼴'] == '1~10'][['덩어리', '칸']].drop_duplicates()
fact_cells = df[df['꼴'] != '1~10'][['덩어리', '칸']].drop_duplicates()

wide = df.pivot_table(index=['번호', '이름', '출처', '덩어리', '칸', '꼴'], columns='판정자', values='값', aggfunc='first').reset_index()
num = df[df['꼴'] == '1~10'].pivot_table(index=['번호', '덩어리', '칸'], columns='판정자', values='수', aggfunc='first').reset_index()
mo = df.pivot_table(index=['번호', '덩어리', '칸'], columns='판정자', values='모름', aggfunc='first').reset_index()


def icc21(sub, target):
    long = sub.melt(id_vars=[target], value_vars=['A', 'B'], var_name='판정자', value_name='점수').dropna()
    ok = long.groupby(target)['점수'].count()
    long = long[long[target].isin(ok[ok == 2].index)]
    if long[target].nunique() < 3 or long['점수'].nunique() < 2:
        return float('nan')
    t = pg.intraclass_corr(long, targets=target, raters='판정자', ratings='점수')
    # pingouin 0.7의 ICC(A,1): 두 방향 무작위, 절대 일치, 단일 판정자 = ICC(2,1)
    return float(t.set_index('Type').loc['ICC(A,1)', 'ICC'])


cell_rows = []
for _, c in num_cells.iterrows():
    s = num[(num['덩어리'] == c['덩어리']) & (num['칸'] == c['칸'])]
    m = mo[(mo['덩어리'] == c['덩어리']) & (mo['칸'] == c['칸'])]
    both = s.dropna(subset=['A', 'B'])
    d = (both['A'] - both['B']).abs()
    n_ppl = len(m)
    unk = int(m['A'].sum() + m['B'].sum())
    split = int((m['A'] != m['B']).sum())
    mean_d = d.mean() if len(d) else float('nan')
    bad = (len(d) > 0) and (mean_d >= 2 or d.max() >= 3)
    cell_rows.append({'덩어리': c['덩어리'], '칸': c['칸'], '둘다숫자': len(both),
                      'ICC21': round(icc21(s, '번호'), 2), '평균차이': round(mean_d, 2),
                      '1칸이내': round((d <= 1).mean(), 2) if len(d) else None, '최대차이': d.max() if len(d) else None,
                      '모름비율': round(unk / (2 * n_ppl), 2), '모름엇갈림': split, '잘안맞음': '예' if bad else ''})
cells = pd.DataFrame(cell_rows)
cells.to_csv(out / '칸별.csv', index=False, encoding='utf-8')

fact_rows = []
for _, c in fact_cells.iterrows():
    w = wide[(wide['덩어리'] == c['덩어리']) & (wide['칸'] == c['칸'])]
    m = w['A'].str.contains('모름') | w['B'].str.contains('모름')
    known = w[~m]
    same = (known['A'].str.replace(' ', '') == known['B'].str.replace(' ', ''))
    if c['칸'] == '나이':
        a = pd.to_numeric(known['A'].str.extract(r'(\d+)')[0], errors='coerce')
        b = pd.to_numeric(known['B'].str.extract(r'(\d+)')[0], errors='coerce')
        same = (a - b).abs() <= 1
    unk = int(w['A'].str.contains('모름').sum() + w['B'].str.contains('모름').sum())
    fact_rows.append({'칸': c['칸'], '둘다답함': len(known), '일치비율': round(same.mean(), 2) if len(known) else None,
                      '모름비율': round(unk / (2 * len(w)), 2), '모름엇갈림': int((w['A'].str.contains('모름') != w['B'].str.contains('모름')).sum())})
pd.DataFrame(fact_rows).to_csv(out / '사실칸.csv', index=False, encoding='utf-8')

# 덩어리별·전체: (인물, 칸)을 대상으로 쌓는다
num['대상'] = num['번호'] + '·' + num['칸']
blk = []
for b, s in list(num.groupby('덩어리')) + [('전체', num)]:
    both = s.dropna(subset=['A', 'B'])
    blk.append({'덩어리': b, '쌍': len(both), 'ICC21': round(icc21(s, '대상'), 2),
                '평균차이': round((both['A'] - both['B']).abs().mean(), 2),
                '1칸이내': round(((both['A'] - both['B']).abs() <= 1).mean(), 2)})
pd.DataFrame(blk).to_csv(out / '덩어리별.csv', index=False, encoding='utf-8')

# 출처별
src = num.merge(pd.DataFrame(people)[['번호', '출처']], on='번호')
srow = []
for g, s in src.groupby('출처'):
    both = s.dropna(subset=['A', 'B'])
    allv = pd.concat([s['A'], s['B']]).dropna()
    srow.append({'출처': g, '쌍': len(both), '평균차이': round((both['A'] - both['B']).abs().mean(), 2),
                 '1칸이내': round(((both['A'] - both['B']).abs() <= 1).mean(), 2),
                 '4~6 비율': round(allv.between(4, 6).mean(), 2), '1~2 또는 9~10 비율': round(((allv <= 2) | (allv >= 9)).mean(), 2)})
pd.DataFrame(srow).to_csv(out / '출처별.csv', index=False, encoding='utf-8')

# 지켜볼 짝
pairs = [('불안', '침착함'), ('준법', '순응'), ('권력욕', '지위욕'), ('끈기', '성취욕'), ('슬픔', '자존감'), ('양심', '정직'), ('소유욕', '지위욕')]
nd = df[df['꼴'] == '1~10']
prow = []
for x, y in pairs:
    for j in 'AB':
        a = nd[(nd['칸'] == x) & (nd['판정자'] == j)].set_index('번호')
        b = nd[(nd['칸'] == y) & (nd['판정자'] == j)].set_index('번호')
        jn = a[['수', '근거']].join(b[['수', '근거']], lsuffix='1', rsuffix='2').dropna(subset=['수1', '수2'])
        if len(jn) < 3:
            continue
        sign = -1 if (x, y) in [('불안', '침착함'), ('슬픔', '자존감')] else 1
        same_text = jn.apply(lambda r: SequenceMatcher(None, str(r['근거1']), str(r['근거2'])).ratio() >= 0.6, axis=1)
        prow.append({'짝': f'{x}/{y}', '판정자': j, '인물수': len(jn),
                     '상관': round(jn['수1'].corr(jn['수2']), 2),
                     '같은 쪽 차이 평균': round((jn['수1'] - (jn['수2'] if sign > 0 else 11 - jn['수2'])).abs().mean(), 2),
                     '근거 비슷함 비율': round(same_text.mean(), 2)})
pd.DataFrame(prow).to_csv(out / '지켜볼짝.csv', index=False, encoding='utf-8')

# 근거가 "약함"인 판정끼리도 잘 맞는지: 같은 모델 계열이 같은 쪽으로 짐작해 일치도가 부푼 정도를 가늠한다
wk = df[df['꼴'] == '1~10'].copy()
wk['약함'] = wk['근거'].str.contains('약함|추정|짐작', na=False)
wkw = wk.pivot_table(index=['번호', '칸'], columns='판정자', values=['수', '약함'], aggfunc='first').dropna()
wkw.columns = [f'{a}_{b}' for a, b in wkw.columns]
diff = (wkw['수_A'] - wkw['수_B']).abs()
anyweak = wkw['약함_A'].astype(bool) | wkw['약함_B'].astype(bool)
pd.DataFrame([{'구분': '둘 다 근거 충분', '쌍': int((~anyweak).sum()), '평균차이': round(diff[~anyweak].mean(), 2), '1칸이내': round((diff[~anyweak] <= 1).mean(), 2)},
              {'구분': '한쪽이라도 근거 약함', '쌍': int(anyweak.sum()), '평균차이': round(diff[anyweak].mean(), 2), '1칸이내': round((diff[anyweak] <= 1).mean(), 2)}]
             ).to_csv(out / '근거약함.csv', index=False, encoding='utf-8')

g = df[df['칸'] == '고집']
g[['번호', '이름', '판정자', '값', '고집근거']].to_csv(out / '고집근거.csv', index=False, encoding='utf-8')

wide[['번호', '이름', '출처', '덩어리', '칸', 'A', 'B']].to_csv(out / '값.csv', index=False, encoding='utf-8')
with open(ans_dir.parent / '메모.txt', 'w', encoding='utf-8') as f:
    for m in memos:
        f.write('\t'.join(m) + '\n')
print('판정 행', len(df), '/ 인물', df['번호'].nunique(), '/ 1~10 칸', len(num_cells), '/ 사실 칸', len(fact_cells))
