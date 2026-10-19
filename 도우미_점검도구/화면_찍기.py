"""화면 시안(html)의 움직임을 가상 시간으로 일정 간격마다 찍고, 화면 밝기를 숫자로 보이고, 작은 모음표 한 장을 만든다. 모델을 부르지 않는다.

python3 도우미_점검도구/화면_찍기.py 파일.html [--q "prov=신비&stage=C"] [--js "자바스크립트(동작 시작)"] [--every 100] [--count 30] [--out 폴더]

- --js: 찍기 시작하는 순간에 페이지에서 돌릴 코드(예: "goD()"나 클릭 대신 함수 부르기). 없으면 첫 화면부터 그냥 찍는다.
- 결과: 폴더에 frame_00.png… 와 모음표 sheet.jpg, 그리고 한 장마다 평균 밝기(0~255)와 가장 크게 튄 변화.
- 밝기 튐(한 칸에 8 넘게)이나 검은 띠는 숫자로 먼저 잡고, 이미지는 모음표 한 장만 본다(큰 이미지는 토큰이 많이 든다).
- 필요한 것: node + playwright, python PIL. 크로미움 위치는 환경 변수 PW_CHROMIUM(없으면 /opt/pw-browsers/chromium, 그것도 없으면 기본값).
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("html"); ap.add_argument("--q", default=""); ap.add_argument("--js", default="")
ap.add_argument("--every", type=int, default=100); ap.add_argument("--count", type=int, default=30)
ap.add_argument("--out", default=None); ap.add_argument("--size", default="1440x860")
a = ap.parse_args()
html = Path(a.html).resolve(); out = Path(a.out or tempfile.mkdtemp(prefix="frames_")).resolve(); out.mkdir(parents=True, exist_ok=True)
w, h = map(int, a.size.split("x"))
exe = os.environ.get("PW_CHROMIUM") or ("/opt/pw-browsers/chromium" if Path("/opt/pw-browsers/chromium").exists() else "")
runner = r"""
const { chromium } = require('playwright');const C=%s;
const INIT=()=>{let vt=0,q=[];const rp=performance.now.bind(performance);window.__virt=false;performance.now=()=>window.__virt?vt:rp();
 const rr=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>{if(window.__virt){q.push(cb);return 1;}return rr(cb);};
 window.__start=()=>{vt=rp();window.__virt=true;};window.__step=ms=>{const end=vt+ms;while(vt<end){vt=Math.min(end,vt+16);const c=q;q=[];c.forEach(f=>f(vt));}};};
(async()=>{const b=await chromium.launch(C.exe?{executablePath:C.exe}:{});const pg=await b.newPage({viewport:{width:C.w,height:C.h}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.addInitScript(INIT);await pg.goto('file://'+C.html+(C.q?'?'+encodeURI(C.q):''));await pg.waitForTimeout(2500);
 await pg.evaluate(()=>__start());if(C.js)await pg.evaluate(s=>{(0,eval)(s);},C.js);/* 기다리지 않는다: 가상 시간이 멈춰 있어 async 함수는 끝나지 않는다 */
 for(let i=0;i<C.count;i++){await pg.evaluate(ms=>__step(ms),C.every);await pg.screenshot({path:C.out+'/frame_'+String(i).padStart(2,'0')+'.png'});}
 console.log(JSON.stringify(errs));await b.close();})();
""" % json.dumps({"exe": exe, "w": w, "h": h, "html": str(html), "q": a.q, "js": a.js, "count": a.count, "every": a.every, "out": str(out)})
rf = Path(__file__).resolve().parent / "_run_tmp.js"; rf.write_text(runner, encoding="utf-8")
r = subprocess.run(["node", str(rf)], capture_output=True, text=True); rf.unlink()
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
errs = json.loads(r.stdout.strip().splitlines()[-1] or "[]")
from PIL import Image, ImageStat
fs = sorted(out.glob("frame_*.png")); lum = [ImageStat.Stat(Image.open(f).convert("L")).mean[0] for f in fs]
jumps = [abs(lum[i] - lum[i - 1]) for i in range(1, len(lum))]
cols = 6; tw = 320; th = int(tw * h / w); rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * th))
for i, f in enumerate(fs): sheet.paste(Image.open(f).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
sheet.save(out / "sheet.jpg", quality=80)
print("밝기:", " ".join(f"{v:.1f}" for v in lum))
print(f"가장 큰 튐: {max(jumps) if jumps else 0:.1f} (칸 {jumps.index(max(jumps)) + 1 if jumps else 0}, {a.every}ms 간격)" + ("  ← 8 넘음, 확인" if jumps and max(jumps) > 8 else ""))
print("오류:", errs or "없음"); print("폴더:", out, "/ 모음표: sheet.jpg")
