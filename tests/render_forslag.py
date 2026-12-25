"""Förslagsblad för nya farkoster: originalritning, spelversion, ovanifrån, på banan, förmågor. Användning: render_forslag.py liam.jpg lukas.jpg"""
import os, sys, base64, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import URL, SHOTS
from playwright.async_api import async_playwright
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
INFO = [
 dict(id='artraket', by='LIAM', bg='#17351f', ac='#9ccc3c', tr=0, orig=sys.argv[1], pw=[
  ('🟢', 'ÄRTKANONER', 'Skjuter ärtor. Den som träffas fnissar och snurrar till.'),
  ('🔟', 'LADDA TILL 10', 'Kanonen har 7 ärtor. Hur många fattas till 10?'),
  ('🚀', 'DUBBELRAKET', 'Superturbo med eld ur båda raketerna.')]),
 dict(id='blixtvinge', by='LUKAS', bg='#1c2a4a', ac='#fbc02d', tr=2, orig=sys.argv[2], pw=[
  ('⚡', 'BLIXTKUDDE', 'Svävar. Halkar inte på is, sand, pölar eller saft.'),
  ('🪽', 'LÅNGA HOPP', 'Vingarna fälls ut och den glider längre i luften.'),
  ('🌈', 'SAMLA FÄRGER', 'Rösten säger "GUL!" och en del på bilen börjar lysa.')]),
]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(500)
    for I in INFO:
      n = await pg.evaluate("id => window.__TRx.DRIVERS.findIndex(d => d.id === id)", I['id'])
      await pg.evaluate("""([n, tr]) => { const x=window.__TRx,G=window.__TR,f=window.__TRf; x.ui.hideUI(); x.startRace(x.TRACK_DEFS[tr], {me:{car:n,name:'T',fig:x.DEFAULT_FIG}, opps:x.pickOpps(n), diff:x.DIFFS[0]});
        if (G.mode==='gift') { G.gift.picked=0; G.gift.pt=2; } f.keys.ArrowUp=true; for (let i=0;i<60*12;i++) f.update(1/60); for (const c of G.cars) if (c !== G.player) { c.x += 5000; } G.texts && (G.texts.length = 0); }""", [n, I['tr']])
      await pg.wait_for_timeout(120); shot = await pg.screenshot(type='jpeg', quality=92); I['race'] = base64.b64encode(shot).decode()
      I['cv'] = await pg.evaluate("""n => { const X=window.__TRx, d=X.DRIVERS[n]; const mk=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.lineJoin='round';fn(g);return c.toDataURL();};
        return [mk(1100,640,g=>{g.translate(500,475);g.scale(5.4,5.4);X.drawCarFront(g,d,1.3,{speed:0.8});}), mk(640,380,g=>{g.translate(345,190);g.scale(4.7,4.7);X.drawCar(g,d,0.7);})]; }""", n)
      I['name'] = await pg.evaluate("n => window.__TRx.DRIVERS[n].name", n)
      await pg.evaluate("() => { window.__TRf.keys.ArrowUp=false; }")
    await pg.evaluate("() => { window.__TRx.ui.buildHub(); window.__TRx.ui.goDrivers(); }"); await pg.wait_for_timeout(500)
    await pg.evaluate("() => { const c=[...document.querySelectorAll('#driver-grid .card')].pop(); c.scrollIntoView({block:'end'}); }"); await pg.wait_for_timeout(700); await pg.screenshot(path=SHOTS + '/forslag_bilval.png')
    q = await b.new_page(viewport={"width": 1080, "height": 1440})
    for I in INFO:
      pw = ''.join(f'<div class="p"><i>{a}</i><div><b>{t}</b><span>{s}</span></div></div>' for a, t, s in I['pw'])
      await q.set_content(f"""<meta charset=utf8><style>*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1440px;background:{I['bg']};color:#fff;font-family:Arial;padding:44px 48px;display:flex;flex-direction:column;gap:22px}}
       h1{{font-size:84px;line-height:1;color:{I['ac']}}}h2{{font-size:30px;font-weight:bold}}.hero{{height:560px;display:flex;justify-content:center;background:rgba(255,255,255,.1);border-radius:28px}}.hero img{{height:560px;width:984px;object-fit:cover}}.hero{{overflow:hidden}}
       .r{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}}.r figure{{background:rgba(255,255,255,.1);border-radius:20px;overflow:hidden}}.r div{{height:200px;display:flex;align-items:center;justify-content:center;overflow:hidden}}.r img{{width:100%;height:100%;object-fit:cover}}.r .c{{object-fit:contain}}figcaption{{font-size:24px;font-weight:bold;padding:10px;text-align:center}}
       .p{{display:flex;gap:24px;align-items:center;background:rgba(0,0,0,.28);border-radius:20px;padding:16px 24px;margin-bottom:14px}}.p i{{font-style:normal;font-size:56px;width:72px}}.p b{{display:block;font-size:36px}}.p span{{font-size:27px;line-height:1.3}}</style>
       <div><h1>{I['name']}</h1><h2>DESIGN: {I['by']}</h2></div><div class=hero><img src="{I['cv'][0]}"></div>
       <div class=r><figure><div><img src="data:image/jpeg;base64,{b64(I['orig'])}" style="object-position:20% 30%"></div><figcaption>{I['by'] if I['by'][-1]=='S' else I['by']+'S'} DESIGN</figcaption></figure><figure><div><img class=c src="{I['cv'][1]}"></div><figcaption>OVANIFRÅN</figcaption></figure><figure><div><img src="data:image/jpeg;base64,{I['race']}" style="transform:scale(3.2);transform-origin:50% 66%"></div><figcaption>PÅ BANAN</figcaption></figure></div><div>{pw}</div>""")
      await q.wait_for_timeout(200); await q.screenshot(path=f"{SHOTS}/forslag_{I['id']}.png"); print(await q.evaluate("document.body.scrollHeight"))
    print(errs or 'no errors'); await b.close()
asyncio.run(main())
