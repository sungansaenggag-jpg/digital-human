import json,sys,re
W=sys.argv[1]
ar=json.load(open(f"{W}/areas.json",encoding="utf-8"))
ch=json.load(open(f"{W}/changes.json",encoding="utf-8"))
sys.path.insert(0,W)
src=open(f"{W}/build.py",encoding="utf-8").read()
EDITS=eval(re.search(r"EDITS = (\{.*?\n\})",src,re.S).group(1))
new=open(f"{W}/사토하나.md",encoding="utf-8").read()
start=new.index("# IDENTITY_AND_FACTS")
data=new[start:new.rindex("\n---\n")]
nb=[l[2:] for l in data.splitlines() if l.startswith("- ")]
orig={f"{k}{i:02d}":s for k in "ABCD" for i,s in enumerate(ar[k])}
expected=[]
for key,s in orig.items():
    if key in ch["DELETE"]: continue
    if key in ch.get("REPLACE",{}):
        expected.append(ch["REPLACE"][key]); continue
    for ek,(o,n) in EDITS.items():
        if ek.rstrip("b")==key: assert s.count(o)==1; s=s.replace(o,n)
    expected.append(s)
for lst in ch.get("INSERT_AFTER",{}).values(): expected.extend(lst)
from post_edits import POST_EDITS
for name,o,n in POST_EDITS:
    hit=[i for i,x in enumerate(expected) if o in x]
    assert len(hit)==1,(name,len(hit))
    i=hit[0]
    if n=="DELETE_LINE": assert expected[i]==o; expected.pop(i)
    else: expected[i]=expected[i].replace(o,n)
ok=True
miss=[s for s in expected if s not in nb]
extra=[s for s in nb if s not in expected]
dup=len(nb)!=len(set(nb))
print("원본",len(orig),"삭제",len(ch["DELETE"]),"기대",len(expected),"새 파일",len(nb))
print("누락",len(miss),"추가",len(extra),"중복",dup)
for s in miss+extra: print("!!",s[:80]); ok=False
# 영역별 위치 확인
sec={}
cur=None
for l in data.splitlines():
    if l.startswith("# "): cur=l[2:]
    elif l.startswith("- "): sec[l[2:]]=cur
print("C27 위치:",sec[orig["C27"]], "/ 마지막 줄:", nb[[i for i,x in enumerate(nb) if sec[x]=="IDENTITY_AND_FACTS"][-1]]==orig["C27"])
print("B17 위치:",sec[orig["B17"]])
ds=[x for x in nb if sec[x]=="PHYSICAL_TRAITS"]
print("B17이 D10 바로 뒤:", ds.index(orig["B17"])==ds.index(orig["D10"])+1)
sys.exit(0 if ok and not dup else 1)
