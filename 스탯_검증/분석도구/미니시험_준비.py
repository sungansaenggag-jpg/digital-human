"""미니 연기 시험 준비(결과/미니시험_계획.md 1~2번).

생성기로 5명을 굴린 뒤 극단 칸을 심고, 상태창 5개와 심은 표를 결과/미니시험/에 쓴다.
  python 미니시험_준비.py
같은 씨앗 값이면 같은 사람과 같은 심기가 나온다.
"""
import json
import random
import re
import sys
from pathlib import Path

여기 = Path(__file__).resolve().parent
sys.path.insert(0, str(여기))
import 주사위_생성기 as g  # noqa: E402

검증 = 여기.parent
출력 = 검증 / '결과' / '미니시험'
씨앗 = 2026

덩어리_차례 = ['외형', '신체', '지성', '감정', '성향', '관계', '신념', '배경', '상태', '욕구']
관용구_10 = ['불안', '내색', '끈기', '꼼꼼함', '소속욕', '가정욕']

# 시험 전에 정한 "대본(갈등, 부탁, 유혹, 위기)에서 드러나기 어려운 칸"
어려움 = set('''키 살집 근육 얼굴 몸매 목소리 크기 목소리 높이 꾸밈
힘 빠르기 날렵함 유연성 균형 지구력 건강 몸의 고질 시력 청력 손끝
지능 머리 회전 기억력 학식 셈 공간 감각 집중력
명성 몸의 성별 전형성 마음 남성성 마음 여성성 집안 형편 위세
식욕 성욕 운동욕 아름다움 감각'''.replace('목소리 크기', '목소리_크기').replace('목소리 높이', '목소리_높이')
           .replace('몸의 고질', '몸의_고질').replace('머리 회전', '머리_회전').replace('공간 감각', '공간_감각')
           .replace('몸의 성별 전형성', '몸의_성별_전형성').replace('마음 남성성', '마음_남성성').replace('마음 여성성', '마음_여성성')
           .replace('집안 형편', '집안_형편').replace('아름다움 감각', '아름다움_감각').split())
어려움 = {x.replace('_', ' ') for x in 어려움}


def 이름표():
    표 = {}
    for f in (검증 / '이름').glob('*.md'):
        줄들 = f.read_text(encoding='utf-8').splitlines()
        i = 0
        while i < len(줄들):
            if 줄들[i].startswith('| 칸 |'):
                머리 = [c.strip() for c in 줄들[i].strip('|').split('|')][1:]
                j = i + 2
                while j < len(줄들) and 줄들[j].startswith('|'):
                    칸들 = [c.strip() for c in 줄들[j].strip('|').split('|')]
                    if 칸들[0].isdigit():
                        for k, h in enumerate(머리):
                            h = re.sub(r'\(.*?\)', '', h).strip()
                            표.setdefault(h, {})[int(칸들[0])] = 칸들[k + 1]
                    j += 1
                i = j
            else:
                i += 1
    return 표


def 단계이름(표, 칸, 값, 성별):
    이름 = 표[칸][값]
    if ' / ' in 이름 and 칸 == '몸의 성별 전형성':
        남, 여 = 이름.split(' / ')
        return 남 if 성별 == '남' else 여
    return 이름


def main():
    rng = random.Random(씨앗)
    효과 = g.효과_읽기()
    칸목록 = g.칸_목록()
    덩어리 = {칸: d for d, 칸, 사실 in 칸목록 if not 사실}
    사람들 = [g.사람_굴리기(rng, 효과) for _ in range(5)]
    자연극단 = [{c: v for c, v in p.items() if c in 덩어리 and isinstance(v, int) and (v <= 2 or v >= 9)} for p in 사람들]

    # 위쪽 10: 관용구 여섯 칸을 다섯 명에게 나눈다(첫 사람이 둘)
    높은10 = [[] for _ in range(5)]
    for i, c in enumerate(관용구_10):
        높은10[i % 5].append(c)
    심기 = [[] for _ in range(5)]
    쓴덩어리 = [set() for _ in range(5)]
    쓴칸 = set()
    for i in range(5):
        for c in 높은10[i]:
            심기[i].append((c, 10, '위'))
            쓴덩어리[i].add(덩어리[c]); 쓴칸.add(c)
    후보 = [c for c in 덩어리 if c not in 쓴칸 and c != '꾸밈']
    낮은값 = [1, 2]
    for i in range(5):
        while sum(1 for _, _, k in 심기[i] if k == '위') < 3:
            c = rng.choice(후보)
            if c in 쓴칸 or 덩어리[c] in 쓴덩어리[i]:
                continue
            보이는 = sum(1 for x, _, k in 심기[i] if k == '위' and x not in 어려움)
            if c in 어려움 and 보이는 < 2:
                continue
            심기[i].append((c, 9, '위')); 쓴덩어리[i].add(덩어리[c]); 쓴칸.add(c)
        n = 0
        while n < 3:
            c = rng.choice(후보)
            if c in 쓴칸 or 덩어리[c] in 쓴덩어리[i]:
                continue
            보이는 = sum(1 for x, _, k in 심기[i] if k == '아래' and x not in 어려움)
            if c in 어려움 and 보이는 < 2:
                continue
            v = 낮은값[(i + n) % 2]
            심기[i].append((c, v, '아래')); 쓴덩어리[i].add(덩어리[c]); 쓴칸.add(c); n += 1
    심기[2].append(('꾸밈', 3, '확인'))  # 꾸밈 3은 셋째 사람
    for i, p in enumerate(사람들):
        for c, v, _ in 심기[i]:
            p[c] = v

    표 = 이름표()
    출력.mkdir(parents=True, exist_ok=True)
    사실칸 = ['몸의 성별', '나이', '성적 지향', '학력', '혼인', '자녀 수', '고향 크기', '고향 거리', '사는 곳 크기']
    for i, p in enumerate(사람들):
        줄 = ['[상태창]']
        줄.append(' · '.join(f'{c} {p[c]}' + ('세' if c == '나이' else '') for c in 사실칸[:6]))
        줄.append(' · '.join(f'{c} {p[c]}' for c in 사실칸[6:]))
        줄.append('')
        for d in 덩어리_차례:
            칸들 = [c for dd, c, s in 칸목록 if dd == d and not s]
            if not 칸들:
                continue
            줄.append(f'【{d}】 ' + ' · '.join(f'{c} {p[c]} {단계이름(표, c, p[c], p["몸의 성별"])}' for c in 칸들))
        (출력 / f'시트{i + 1}.txt').write_text('\n'.join(줄) + '\n', encoding='utf-8')
    기록 = {'씨앗': 씨앗, '어려움': sorted(어려움),
          '사람': [{'번호': i + 1, '심은 칸': [{'칸': c, '값': v, '쪽': k, '대본에서': '어려움' if c in 어려움 else '드러날 수 있음'} for c, v, k in 심기[i]],
                  '굴려서 나온 극단': [{'칸': c, '값': v, '대본에서': '어려움' if c in 어려움 else '드러날 수 있음'} for c, v in 자연극단[i].items() if c not in [x for x, _, _ in 심기[i]]],
                  '값': 사람들[i]} for i in range(5)]}
    (출력 / '심은표.json').write_text(json.dumps(기록, ensure_ascii=False, indent=1), encoding='utf-8')
    # 사람이 읽는 심은 표
    md = ['# 미니 시험: 심은 극단 칸(시험 전에 적음)\n', f'씨앗 값 {씨앗}. 생성기로 5명을 굴린 뒤 아래 칸을 심었다. "대본에서"는 시험 전에 정한 구분이다(어려운 칸은 통과 판정에서 뺀다).\n',
          '| 사람 | 칸 | 값 | 쪽 | 단계 이름 | 대본에서 |', '|---|---|---|---|---|---|']
    for i, p in enumerate(사람들):
        for c, v, k in 심기[i]:
            md.append(f'| {i + 1} | {c} | {v} | {k} | {단계이름(표, c, v, p["몸의 성별"])} | {"어려움" if c in 어려움 else "드러날 수 있음"} |')
        for c, v in 자연극단[i].items():
            if c not in [x for x, _, _ in 심기[i]]:
                md.append(f'| {i + 1} | {c} | {v} | 굴려서 나옴 | {단계이름(표, c, v, p["몸의 성별"])} | {"어려움" if c in 어려움 else "드러날 수 있음"} |')
    (출력 / '심은표.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('썼다:', 출력)


if __name__ == '__main__':
    main()
