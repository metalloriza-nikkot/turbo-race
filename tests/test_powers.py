"""Ärtraketen (ladda kanonen, skjuta, ladda om) och Blixtvingen (grepp, långa hopp, färger, flod)"""
import os, sys, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import URL, SHOTS
from playwright.async_api import async_playwright
START = """([id, tr, df]) => { const x=window.__TRx, n=x.DRIVERS.findIndex(d=>d.id===id); x.ui.hideUI(); x.startRace(x.TRACK_DEFS[tr], {me:{car:n,name:'T',fig:x.DEFAULT_FIG}, opps:x.pickOpps(n).map((o,i)=>({...o,car:i})), diff:x.DIFFS[df]}); const G=window.__TR,f=window.__TRf; G.gift.picked=0; G.gift.pt=2; f.update(1/60); return G.mode + (G.gift.load?'+load':''); }"""
GO = "() => { const G=window.__TR,f=window.__TRf; for(let i=0;i<60*20 && G.mode!=='race';i++) f.update(1/60); return G.mode; }"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1024, "height": 768}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const b=document.querySelector('.screen.on .nav'); b.click(); }"); await pg.wait_for_timeout(300)
        # frågorna: alltid tre olika svar och rätt svar med, på alla nivåer
        r = await pg.evaluate("() => { const x=window.__TRx,m=x.mathData(),old=m.lvl; let bad=0; for (let l=1;l<=6;l++) { m.lvl=l; for (let i=0;i<400;i++) { const L=x.makePeaLoad(); if (new Set(L.opts).size!==3||!L.opts.includes(L.ans)||L.have+L.ans!==L.full||L.opts.some(v=>v<=0)) bad++; } } m.lvl=old; return bad; }"); print('felaktiga frågor:', r); assert r == 0
        for lvl, nm in ((2, '10'), (3, '20'), (5, '100')):
            await pg.evaluate("l => { window.__TRx.mathData().lvl=l; }", lvl); m = await pg.evaluate(START, ['artraket', 0, 3]); assert m == 'gift+load', m
            await pg.wait_for_timeout(900); await pg.screenshot(path=f"{SHOTS}/art_ladda{nm}.png")
        # fel svar: inget straff, prova igen; rätt: loppet börjar
        await pg.evaluate("() => { const L=window.__TR.gift.load; L.sel=L.opts.findIndex(v=>v!==L.ans); }"); await pg.keyboard.press('Enter')
        assert await pg.evaluate("() => { const L=window.__TR.gift.load; return L.bad.length===1 && !L.ok && !L.bad.includes(L.sel); }")
        await pg.evaluate("() => { const L=window.__TR.gift.load; L.sel=L.opts.indexOf(L.ans); }"); await pg.keyboard.press('Enter')
        assert await pg.evaluate("() => window.__TR.gift.load.ok"); assert await pg.evaluate(GO) == 'race'
        # skjut på en bil rakt fram
        r = await pg.evaluate("""() => { const G=window.__TR,f=window.__TRf,P=G.player; P.item=null; P.roulette=0; const o=G.cars.find(c=>c!==P); G.cars.forEach(c=>{ if(c!==P&&c!==o){c.x+=9000;} }); o.x=P.x+Math.cos(P.a)*150; o.y=P.y+Math.sin(P.a)*150; o.idx=P.idx; o.hitCool=0; o.shield=0; o.spin=0; o.air=0; window.__o=o; return P.peaAmmo; }"""); assert r == 2
        r = await pg.evaluate("() => { const G=window.__TR,f=window.__TRf; window.dispatchEvent(new KeyboardEvent('keydown',{code:'Space',key:' '})); window.dispatchEvent(new KeyboardEvent('keyup',{code:'Space',key:' '})); const a=G.player.peaAmmo,n=G.peas.length; let hit=false; for(let i=0;i<40;i++){f.update(1/60); if(window.__o.spin>0||(G.spinLog,window.__o.hitCool>0))hit=true; } return {a,n,hit}; }"); print('skott:', r); assert r['a'] < 1.4 and (r['hit'])
        await pg.evaluate("() => { const G=window.__TR; G.player.peaAmmo=2; G.player.peaCool=0; window.dispatchEvent(new KeyboardEvent('keydown',{code:'Space',key:' '})); for(let i=0;i<4;i++) window.__TRf.update(1/60); window.__TRx.render(); }"); await pg.screenshot(path=f"{SHOTS}/art_skott.png")
        r = await pg.evaluate("() => { const G=window.__TR,f=window.__TRf; G.player.peaAmmo=0; let t=0; while(G.player.peaAmmo<1&&t<30){f.update(1/60);t+=1/60;} return t; }"); print('laddtid:', round(r, 1)); assert 8 < r < 10
        # motståndares ärtor träffar inte spelaren utom på 🚀
        for df, want in ((3, False), (4, True)):
            await pg.evaluate(START, ['blixt', 0, df]); await pg.evaluate(GO)
            r = await pg.evaluate("""() => { const G=window.__TR,f=window.__TRf,P=G.player,o=G.cars.find(c=>c!==P); G.peas=[]; P.hitCool=P.shield=P.spin=0; P.x+=0; for(let k=0;k<5;k++) G.peas.push({x:P.x,y:P.y,vx:P.vx,vy:P.vy,life:.5,owner:o,idx:P.idx}); let s=false; for(let i=0;i<4;i++){f.update(1/60); s=s||(G.spinLog||{}).pea>0;} return s; }"""); print('ärta mot spelaren på nivå', df, r); assert r == want
        # Blixtvingen: färger, långt hopp, grepp
        assert await pg.evaluate(START, ['blixtvinge', 2, 0]) == 'countdown'; await pg.evaluate(GO)
        await pg.evaluate("() => { const G=window.__TR; const go=q=>{ const cl=G.T.cl; let bd=1e18; for(let i=0;i<cl.N;i++){ const d=(cl.px[i]-q.x)**2+(cl.py[i]-q.y)**2; if(d<bd){bd=d;G.player.idx=i;} } Object.assign(G.player,{x:q.x,y:q.y,vx:0,vy:0,air:0}); }; go(G.colors[0]); window.__TRf.update(1/60); }"); await pg.wait_for_timeout(100)
        r = await pg.evaluate("() => { const G=window.__TR,f=window.__TRf,P=G.player; const one=P.glow.length; const go=q=>{ const cl=G.T.cl; let bd=1e18; for(let i=0;i<cl.N;i++){ const d=(cl.px[i]-q.x)**2+(cl.py[i]-q.y)**2; if(d<bd){bd=d;G.player.idx=i;} } Object.assign(G.player,{x:q.x,y:q.y,vx:0,vy:0,air:0}); }; for (const q of G.colors) { go(q); f.update(1/60); } return {one, all:P.glow.length, boost:P.boost>1}; }"); print('färger:', r); assert r == {'one': 1, 'all': 5, 'boost': True}
        r = await pg.evaluate("""([a,b]) => { const x=window.__TRx,G=window.__TR,f=window.__TRf; return [a,b].map(id=>{ const d=x.DRIVERS.find(q=>q.id===id); const P=G.player; P.d=d; P.air=0; P.spin=0; P.hopCool=0; f.hop(P); return P.airMax; }); }""", ['blixt', 'blixtvinge']) if await pg.evaluate("() => !!window.__TRf.hop") else None; print('hopptid:', r)
        await pg.evaluate("() => { window.__TRf.keys.ArrowUp=true; const G=window.__TR; for(let i=0;i<150;i++) window.__TRf.update(1/60); }"); await pg.screenshot(path=f"{SHOTS}/blixt_lopp.png")
        # hela lopp med båda bilarna, som spelare och motståndare
        for id in ('artraket', 'blixtvinge'):
            await pg.evaluate(START, [id, 1, 0]); await pg.evaluate("() => { const G=window.__TR; if (G.gift.load) { G.gift.load.ok=true; } const x=window.__TRx; G.cars.filter(c=>c!==G.player).slice(0,2).forEach((c,i)=>{ c.d=x.DRIVERS.find(d=>d.id===['artraket','blixtvinge'][i]); }); }"); await pg.evaluate(GO)
            r = await pg.evaluate("() => { const G=window.__TR,f=window.__TRf; f.keys.ArrowUp=true; let ai=0; for(let i=0;i<60*300&&G.mode==='race';i++){ f.update(1/60); if (G.peas.some(p=>!p.owner.isPlayer)) ai++; } f.keys.ArrowUp=false; return [G.mode, ai>0, G.colors && G.colors.filter(c=>c.got).length]; }"); print('helt lopp', id, r); assert r[0] != 'race'
        print(errs or 'no errors'); assert not errs; await b.close()
asyncio.run(main())
