"""iPad: pekkontroller i lopp (autogas på 🐣🐢, gasknapp annars), tryck på presenter, stadens pizzaval och bokstavstangentbordet,
tryck-för-att-fortsätta, vänd-iPaden och att ett riktigt tangentbord stänger av pekläget. Körs med iPad-emulering (pekskärm, 1024×768)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import URL, SHOTS
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ipad = dict(viewport={"width": 1024, "height": 768}, device_scale_factor=2, is_mobile=True, has_touch=True,
                    user_agent="Mozilla/5.0 (iPad; CPU OS 16_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1")
        ctx = await b.new_context(**ipad); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(700)
        st = await pg.evaluate("() => ({ touch: document.body.classList.contains('touch'), dpr: window.devicePixelRatio, canvasW: document.getElementById('game').width })")
        print('start:', st); assert st['touch']
        await pg.screenshot(path=f"{SHOTS}/ipad_title.png")
        tapb = lambda txt: pg.evaluate(f"() => {{ const b=[...document.querySelectorAll('.screen.on .nav')].find(b=>b.textContent.includes('{txt}')); if(!b) throw new Error('ingen {txt}'); b.click(); }}")
        center = lambda sel: pg.evaluate(f"() => {{ const r=document.querySelector('{sel}').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2, r.width, r.height]; }}")
        await pg.evaluate("() => { const b=[...document.querySelectorAll('.screen.on .nav')][0]; b.click(); }"); await pg.wait_for_timeout(300)
        if await pg.evaluate("() => document.querySelector('.screen.on').id") == 'scr-fig': await tapb('KLAR'); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { window.__TRx.SETTINGS.show = false; window.__TRx.ui.buildHub(); window.__TRx.ui.showScreen('hub'); }"); await pg.wait_for_timeout(200)
        # ---- lopp på 🐢: autogas, inga tangentbordstips ----
        await tapb('RACE'); await pg.wait_for_timeout(150); await tapb('BLIXT'); await pg.wait_for_timeout(150); await tapb('STADEN'); await pg.wait_for_timeout(150); await tapb('LÅNGSAM'); await pg.wait_for_timeout(1300)
        # present: tryck på paket 2 två gånger
        g = await pg.evaluate("() => { const G=window.__TR; return { mode: G.mode, read: getComputedStyle(document.getElementById('t-read')).display }; }"); print('present:', g)
        await pg.screenshot(path=f"{SHOTS}/ipad_present.png")
        W = await pg.evaluate("() => [innerWidth, innerHeight]")
        await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<50;i++) f.update(1/60); }")
        await pg.touchscreen.tap(W[0]/2 + 190, W[1]*0.48); await pg.wait_for_timeout(100)
        sel = await pg.evaluate("() => window.__TR.gift && window.__TR.gift.sel"); print('valt paket:', sel); assert sel == 2
        await pg.touchscreen.tap(W[0]/2 + 190, W[1]*0.48); await pg.wait_for_timeout(100)
        picked = await pg.evaluate("() => window.__TR.gift && window.__TR.gift.picked"); print('öppnat paket:', picked); assert picked == 2
        await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<60*6;i++) f.update(1/60); }"); await pg.wait_for_timeout(100)
        vis = await pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('#tpad .tb')].map(b => [b.id, getComputedStyle(b).display !== 'none']))"); print('knappar 🐢:', vis)
        assert vis['t-steer'] and not vis['t-gas'] and vis['t-item'] and vis['t-turbo']
        r = await pg.evaluate("() => { const G=window.__TR, f=window.__TRf; const p0=G.player.prog; for(let i=0;i<60*4;i++) f.update(1/60); return { läge: G.mode, framåt: G.player.prog - p0, gas: !!window.__TRf.keys.ArrowUp, raketstart: G.rs && G.rs.result }; }"); print('autogas:', r); assert r['framåt'] > 50
        # styr: håll vänster halva av ratten
        cx, cy, w, h = await center('#t-steer')
        await pg.evaluate(f"() => {{ const el=document.getElementById('t-steer'); el.dispatchEvent(new PointerEvent('pointerdown', {{ pointerId: 7, clientX: {cx - w/4}, clientY: {cy}, bubbles: true, pointerType: 'touch' }})); }}")
        left = await pg.evaluate("() => window.__TRf.keys.ArrowLeft"); 
        await pg.evaluate(f"() => {{ const el=document.getElementById('t-steer'); el.dispatchEvent(new PointerEvent('pointerup', {{ pointerId: 7, clientX: {cx}, clientY: {cy}, bubbles: true, pointerType: 'touch' }})); }}")
        print('styr vänster:', left); assert left
        # steglöst: lite till höger om mitten ger lite sväng
        part = await pg.evaluate(f"() => {{ const el=document.getElementById('t-steer'); el.dispatchEvent(new PointerEvent('pointerdown', {{ pointerId: 7, clientX: {cx + (w/2-34)*0.3}, clientY: {cy}, bubbles: true, pointerType: 'touch' }})); const s1=window.__TRx.touch.steer; el.dispatchEvent(new PointerEvent('pointermove', {{ pointerId: 7, clientX: {cx + w/2}, clientY: {cy}, bubbles: true, pointerType: 'touch' }})); const s2=window.__TRx.touch.steer; el.dispatchEvent(new PointerEvent('pointermove', {{ pointerId: 7, clientX: {cx + 2}, clientY: {cy}, bubbles: true, pointerType: 'touch' }})); const s3=window.__TRx.touch.steer; el.dispatchEvent(new PointerEvent('pointerup', {{ pointerId: 7, bubbles: true, pointerType: 'touch' }})); return [s1,s2,s3,window.__TRx.touch.steer]; }}")
        print('steglös styrning (30 %, kant, mitten, släppt):', part); assert 0.2 < part[0] < 0.6 and part[1] == 1 and part[2] == 0 and part[3] == 0
        await pg.wait_for_timeout(150); await pg.screenshot(path=f"{SHOTS}/ipad_lopp_auto.png")
        # turbo-knappen: håll in med full mätare
        await pg.evaluate("() => { window.__TR.player.meter = 100; }")
        tx, ty, _, _ = await center('#t-turbo')
        await pg.evaluate(f"() => {{ const el=document.getElementById('t-turbo'); el.dispatchEvent(new PointerEvent('pointerdown', {{ pointerId: 8, clientX: {tx}, clientY: {ty}, bubbles: true, pointerType: 'touch' }})); }}")
        await pg.wait_for_timeout(300); await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<20;i++) f.update(1/60); }")
        sup = await pg.evaluate("() => !!window.__TR.player.superOn"); 
        await pg.evaluate(f"() => {{ const el=document.getElementById('t-turbo'); el.dispatchEvent(new PointerEvent('pointerup', {{ pointerId: 8, clientX: {tx}, clientY: {ty}, bubbles: true, pointerType: 'touch' }})); }}")
        print('superturbo med knappen:', sup); assert sup
        # pausknapp
        await pg.evaluate("() => document.getElementById('t-pause').dispatchEvent(new PointerEvent('pointerdown', { pointerId: 9, bubbles: true, pointerType: 'touch' }))"); await pg.wait_for_timeout(200)
        ps = await pg.evaluate("() => document.querySelector('.screen.on') && document.querySelector('.screen.on').id"); print('paus:', ps); assert ps == 'scr-pause'
        await pg.screenshot(path=f"{SHOTS}/ipad_paus.png")
        # ---- lopp på 🐇: gasknapp syns ----
        await pg.evaluate("() => { window.__TRx.ui.buildHub(); window.__TRx.ui.showScreen('hub'); }"); await pg.wait_for_timeout(200)
        await tapb('RACE'); await pg.wait_for_timeout(150); await tapb('BLIXT'); await pg.wait_for_timeout(150); await tapb('STADEN'); await pg.wait_for_timeout(150); await tapb('MELLAN'); await pg.wait_for_timeout(1300)
        await pg.evaluate("() => { const G=window.__TR, f=window.__TRf; for(let i=0;i<60*8;i++) f.update(1/60); if (G.gift) { G.gift.picked=0; } for(let i=0;i<60*6;i++) f.update(1/60); }")
        vis = await pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('#tpad .tb')].map(b => [b.id, getComputedStyle(b).display !== 'none']))"); print('knappar 🐇:', vis); assert vis['t-gas']
        await pg.wait_for_timeout(100); await pg.screenshot(path=f"{SHOTS}/ipad_lopp_gas.png")
        # håll gasen och dra tummen till ⚡ – gasen ska vara kvar och superturbon gå igång; sedan till SAK
        await pg.evaluate("() => { const P=window.__TR.player; P.meter = 100; P.superOn = false; P.item = 'shield'; }")
        gx, gy, _, _ = await center('#t-gas'); tx, ty, _, _ = await center('#t-turbo'); ix, iy, _, _ = await center('#t-item')
        ev = lambda t, x, y: pg.evaluate(f"() => document.getElementById('t-gas').dispatchEvent(new PointerEvent('{t}', {{ pointerId: 11, clientX: {x}, clientY: {y}, bubbles: true, pointerType: 'touch' }}))")
        await ev('pointerdown', gx, gy); await ev('pointermove', (gx+tx)/2, (gy+ty)/2); await ev('pointermove', tx, ty)
        await pg.wait_for_timeout(300); await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<20;i++) f.update(1/60); }")
        r1 = await pg.evaluate("() => ({ gas: !!window.__TRf.keys.ArrowUp, sup: !!window.__TR.player.superOn })")
        await ev('pointermove', ix, iy); await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<5;i++) f.update(1/60); }")
        r2 = await pg.evaluate("() => ({ gas: !!window.__TRf.keys.ArrowUp, item: window.__TR.player.item, turboOn: document.getElementById('t-turbo').classList.contains('on') })")
        await pg.evaluate(f"() => document.getElementById('t-steer').dispatchEvent(new PointerEvent('pointerdown', {{ pointerId: 12, clientX: {cx - (w/2-34)*0.35}, clientY: {cy}, bubbles: true, pointerType: 'touch' }}))")
        await pg.wait_for_timeout(120); await pg.screenshot(path=f"{SHOTS}/ipad_glid.png")
        await pg.evaluate("() => document.getElementById('t-steer').dispatchEvent(new PointerEvent('pointerup', { pointerId: 12, bubbles: true, pointerType: 'touch' }))")
        await ev('pointerup', ix, iy)
        r3 = await pg.evaluate("() => !!window.__TRf.keys.ArrowUp")
        print('gas → ⚡:', r1, 'gas → SAK:', r2, 'släppt gas:', r3); assert r1['gas'] and r1['sup'] and r2['gas'] and r2['item'] != 'shield' and not r2['turboOn'] and not r3
        # ---- Turbostaden: pizzaval och bokstavstangentbord ----
        await pg.evaluate("() => { document.querySelectorAll('.screen').forEach(s=>s.classList.remove('on')); document.getElementById('ui').classList.remove('on'); window.__TRx.startCity('pizza'); }"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f"{SHOTS}/ipad_stad_brief.png")
        await pg.touchscreen.tap(W[0]/2, W[1]/2); await pg.wait_for_timeout(150)
        ph = await pg.evaluate("() => window.__TR.city.phase"); print('stad efter tryck:', ph); assert ph == 'drive'
        await pg.evaluate("() => { const f=window.__TRf; for(let i=0;i<30;i++) f.update(1/60); }"); await pg.wait_for_timeout(100)
        await pg.screenshot(path=f"{SHOTS}/ipad_stad_kor.png")
        # skrivläge: ställ in en leverans med skrivning
        await pg.evaluate("""() => { const S=window.__TR.city; S.phase='deliver'; S.m.foods=['OST']; S.D={ kind:'pizza', stage:'type', typed:'', err:0, t:0 }; const f=window.__TRf; for(let i=0;i<5;i++) f.update(1/60); }"""); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => getComputedStyle(document.getElementById('tkbd')).display"); print('tangentbord:', r); assert r == 'block'
        await pg.screenshot(path=f"{SHOTS}/ipad_skriv.png")
        for ch in 'OST':
            await pg.evaluate(f"() => document.querySelector('#tkbd .tk[data-k=\"{ch}\"]').dispatchEvent(new PointerEvent('pointerdown', {{ bubbles: true, pointerType: 'touch' }}))")
        typed = await pg.evaluate("() => window.__TR.city.D && window.__TR.city.D.typed"); print('skrivet:', typed); assert typed == 'OST'
        # ---- stående iPad ----
        await pg.set_viewport_size({"width": 768, "height": 1024}); await pg.evaluate("() => { const f=window.__TRf; f.update(1/60); }"); await pg.wait_for_timeout(200)
        por = await pg.evaluate("() => getComputedStyle(document.getElementById('turnme')).display"); print('stående:', por); assert por == 'flex'
        await pg.screenshot(path=f"{SHOTS}/ipad_stående.png")
        await pg.set_viewport_size({"width": 1024, "height": 768})
        # ---- riktigt tangentbord stänger av pekläget ----
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(100)
        off = await pg.evaluate("() => document.body.classList.contains('touch')"); print('pekläge efter tangent:', off); assert not off
        print(errs or 'no errors'); await b.close()
asyncio.run(main())
