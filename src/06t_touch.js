// ===================== PEKSKÄRM (iPad) =====================
// Allt i spelet ska gå med fingrarna. Knapparna skickar samma tangenttryck som tangentbordet,
// så spelets logik är densamma. Tryckytor (TOUCH.zones) registreras av ritfunktionerna varje bildruta
// (presenter, pizzakartonger, valknappar); trycker man någon annanstans i en "tryck för att fortsätta"-vy blir det ENTER.
function sendKey(code, down = true, key) {
  const k = key || { Space: ' ', Enter: 'Enter', Escape: 'Escape', ShiftLeft: 'Shift', KeyH: 'h' }[code] || code;
  window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, key: k, bubbles: true }));
}
function tapKey(code, key) { sendKey(code, true, key); sendKey(code, false, key); }
// ritfunktioner anropar tz() för att göra en yta tryckbar (enhetspixlar, samma som canvasen)
function tz(x, y, w, h, fn) { TOUCH.zones.push({ x, y, w, h, fn }); }
function touchSetOn(on) {
  if (TOUCH.on === on) return; TOUCH.on = on; document.body.classList.toggle('touch', on);
  if (!on) { for (const k of ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']) keys[k] = false; }
  logEv('pekskärm', on ? 'på' : 'av');
}
// OBS: initTouch() körs från init() i 06_ui.js innan den här filen har körts – därför var utan startvärden
var TPAD, TKBD, TITEM;
function initTouch() {
  TITEM = { item: null, cv: null };
  TOUCH.dev = (navigator.maxTouchPoints || 0) > 0 && (matchMedia('(pointer: coarse)').matches || /iPad|Macintosh/.test(navigator.userAgent));
  if (/[?&]touch=1/.test(location.search)) TOUCH.dev = true;
  if (TOUCH.dev) { touchSetOn(true); resize(); }
  // ett riktigt tangentbord stänger av pekkontrollerna, ett finger slår på dem igen
  window.addEventListener('keydown', e => { if (e.isTrusted && TOUCH.on && /^Arrow|^Key|^Digit|^Space/.test(e.code)) touchSetOn(false); }, true);
  window.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && !TOUCH.on) touchSetOn(true); }, true);
  // iPad: ljud och röst får bara starta efter ett tryck – lås upp vid första trycket
  const unlock = () => { Snd.init(); if (!TOUCH.spoke && window.speechSynthesis) { TOUCH.spoke = true; try { const u = new SpeechSynthesisUtterance(' '); u.volume = 0; speechSynthesis.speak(u); } catch (e) { } } };
  window.addEventListener('touchend', unlock, { passive: true }); window.addEventListener('click', unlock);
  buildTouchPad(); buildTouchKbd();
  // tryck på spelytan
  canvas.addEventListener('pointerdown', e => {
    if (curScreen) return;
    const x = e.clientX * DPR, y = e.clientY * DPR;
    for (let i = TOUCH.zones.length - 1; i >= 0; i--) { const z = TOUCH.zones[i]; if (x >= z.x && x <= z.x + z.w && y >= z.y && y <= z.y + z.h) { e.preventDefault(); Snd.init(); z.fn(); return; } }
    const S = G.city;
    const tapOn = G.mode === 'show' || G.mode === 'brief' || (G.mode === 'finish' && G.victory) || (G.mode === 'city' && S && (S.phase === 'brief' || (S.phase === 'result' && !TOUCH.zones.length)));
    if (tapOn) { e.preventDefault(); tapKey('Enter'); }
  });
}
function buildTouchPad() {
  const el = document.createElement('div'); el.id = 'tpad'; document.body.appendChild(el); TPAD = el;
  // in = i vilka lägen knappen syns: race (lopp), school (körskolan), city (stadskörning), cityx (stad men inte körning), gift (present)
  el.innerHTML = `
    <div class="tb steer" id="t-steer" data-in="race school city"><span class="l">◀</span><b class="knob"></b><span class="r">▶</span></div>
    <button class="tb big" id="t-gas" data-in="race school city">GAS</button>
    <button class="tb" id="t-brake" data-in="race school city">BROMS</button>
    <button class="tb" id="t-item" data-in="race school"><canvas width="96" height="96"></canvas></button>
    <button class="tb" id="t-turbo" data-in="race"><span>⚡</span><i></i></button>
    <button class="tb sm" id="t-hop" data-in="race city">HOPP</button>
    <button class="tb sm" id="t-read" data-in="city cityx gift">🔊</button>
    <button class="tb sm" id="t-horn" data-in="race city">📯</button>
    <button class="tb sm" id="t-pause" data-in="race school gift">⏸</button>
    <button class="tb sm" id="t-home" data-in="city cityx">🏠</button>`;
  const hold = (id, on, off) => { const b = el.querySelector(id); b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (_) { } b.classList.add('on'); on(); }); const up = () => { if (!b.classList.contains('on')) return; b.classList.remove('on'); off(); }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up); };
  const tap = (id, fn) => hold(id, fn, () => { });
  // styrning: steglös. Fingrets plats på ytan avgör hur mycket bilen svänger – mitten = rakt fram,
  // vid pilarna (och utanför) = fullt. Dra tummen fram och tillbaka för att finjustera.
  const st = el.querySelector('#t-steer'), knob = st.querySelector('.knob'); let stAct = false;
  const steerAt = e => {
    const r = st.getBoundingClientRect(), half = r.width / 2 - 34, t = (e.clientX - (r.left + r.width / 2)) / half, a = Math.abs(t);
    const s = a < STEER_DEAD ? 0 : Math.sign(t) * Math.min(1, (a - STEER_DEAD) / (STEER_FULL - STEER_DEAD));
    TOUCH.steer = s; keys.ArrowLeft = s < 0; keys.ArrowRight = s > 0; st.dataset.dir = s < 0 ? 'l' : s > 0 ? 'r' : '';
    knob.style.transform = `translateX(${Math.max(-1, Math.min(1, t)) * half}px)`; st.classList.add('act');
  };
  const steerOff = () => { stAct = false; TOUCH.steer = 0; keys.ArrowLeft = keys.ArrowRight = false; st.dataset.dir = ''; st.classList.remove('act'); knob.style.transform = ''; };
  st.addEventListener('pointerdown', e => { e.preventDefault(); try { st.setPointerCapture(e.pointerId); } catch (_) { } stAct = true; steerAt(e); });
  st.addEventListener('pointermove', e => { if (stAct) steerAt(e); });
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) st.addEventListener(ev, steerOff);
  // GAS: håll tummen på gasen och dra den till ⚡ (superturbo så länge tummen är där), SAK eller HOPP – gasen släpps inte
  const gas = el.querySelector('#t-gas'); let over = null;
  const slideOff = () => { if (!over) return; over.classList.remove('on'); if (over.id === 't-turbo') sendKey('ShiftLeft', false); over = null; };
  hold('#t-gas', () => { keys.ArrowUp = true; }, () => { keys.ArrowUp = false; slideOff(); });
  gas.addEventListener('pointermove', e => {
    if (!gas.classList.contains('on')) return;
    const hit = document.elementFromPoint(e.clientX, e.clientY), b = hit && hit.closest ? hit.closest('#t-turbo, #t-item, #t-hop') : null;
    if (b === over) return; slideOff(); if (!b) return;
    over = b; b.classList.add('on');
    if (b.id === 't-turbo') sendKey('ShiftLeft', true); else if (b.id === 't-item') tapKey('Space'); else { tapKey('ShiftLeft'); tapKey('ShiftLeft'); }
  });
  hold('#t-brake', () => { keys.ArrowDown = true; }, () => { keys.ArrowDown = false; });
  tap('#t-item', () => tapKey('Space'));
  hold('#t-turbo', () => sendKey('ShiftLeft', true), () => sendKey('ShiftLeft', false));
  tap('#t-hop', () => { tapKey('ShiftLeft'); tapKey('ShiftLeft'); });
  tap('#t-read', () => tapKey('Space'));
  tap('#t-horn', () => tapKey('KeyH', 'h'));
  tap('#t-pause', () => tapKey('Escape'));
  tap('#t-home', () => tapKey('Escape'));
  TITEM.cv = el.querySelector('#t-item canvas');
}
// bokstavstangentbord för skrivläget i Turbostaden (svensk ordning, som på iPaden)
function buildTouchKbd() {
  const el = document.createElement('div'); el.id = 'tkbd'; document.body.appendChild(el); TKBD = el;
  const rows = ['QWERTYUIOPÅ', 'ASDFGHJKLÖÄ', 'ZXCVBNM'], code = ch => ({ 'Å': 'BracketLeft', 'Ö': 'Semicolon', 'Ä': 'Quote' })[ch] || 'Key' + ch;
  el.innerHTML = rows.map(r => `<div class="krow">${[...r].map(ch => `<button class="tk" data-k="${ch}">${ch}</button>`).join('')}</div>`).join('');
  el.addEventListener('pointerdown', e => { const b = e.target.closest('.tk'); if (!b) return; e.preventDefault(); b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 140); tapKey(code(b.dataset.k), b.dataset.k); });
}
// varje bildruta: vilka knappar ska synas, automatisk gas, ikonen för saken, turbomätaren
function touchTick() {
  if (!TPAD) return;
  TOUCH.zones.length = 0;
  let ctxName = '';
  if (TOUCH.on && !curScreen && !G.paused) {
    if ((G.mode === 'race' || G.mode === 'countdown') && !G.demo && G.player) ctxName = G.school ? 'school' : 'race';
    else if (G.mode === 'gift') ctxName = 'gift';
    else if (G.mode === 'city' && G.city) ctxName = G.city.phase === 'drive' ? 'city' : 'cityx';
  }
  if (TPAD.dataset.ctx !== ctxName) { TPAD.dataset.ctx = ctxName; for (const b of TPAD.children) b.style.display = ctxName && b.dataset.in.split(' ').includes(ctxName) ? '' : 'none'; if (!ctxName) { keys.ArrowLeft = keys.ArrowRight = keys.ArrowUp = keys.ArrowDown = false; } }
  // automatisk gas på 🐣 och 🐢 (bara i lopp). Under nedräkningen gasar den inte – den trycker vid GO och får raketstart.
  const auto = ctxName === 'race' && G.diff && (G.diff.id === 'beginner' || G.diff.id === 'easy');
  TPAD.classList.toggle('auto', auto); TOUCH.auto = auto;
  if (ctxName === 'race' || ctxName === 'school') {
    const P = G.player, it = P.item || (ctxName === 'race' && isPeaCar(P) ? 'pea' + Math.floor(P.peaAmmo || 0) : null);
    if (TITEM.item !== it) { TITEM.item = it; const c = TITEM.cv.getContext('2d'); c.clearRect(0, 0, 96, 96); if (it) { c.save(); c.translate(48, 48); drawItemIcon(c, it, 84, G.time); c.restore(); } else { c.font = 'bold 26px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = 'rgba(255,255,255,0.55)'; c.fillText('—', 48, 48); } TPAD.querySelector('#t-item').classList.toggle('has', !!it && it !== 'pea0'); }
    if (ctxName === 'race') { TPAD.querySelector('#t-item').style.visibility = ''; const m = Math.max(0, Math.min(100, P.meter || 0)), tb = TPAD.querySelector('#t-turbo'); tb.style.setProperty('--fill', m + '%'); tb.classList.toggle('ready', m >= SUPER_MIN); }
    if (ctxName === 'school') { const ks = (G.school && G.school.ch && G.school.ch.keys) || []; TPAD.querySelector('#t-item').style.visibility = ks.includes('space') ? '' : 'hidden'; }
  }
  // bokstavstangentbordet
  const S = G.city, typing = TOUCH.on && !curScreen && G.mode === 'city' && S && S.phase === 'deliver' && S.D && (S.D.stage === 'type' || S.D.stage === 'typeIntro');
  if (TKBD.classList.contains('on') !== !!typing) { TKBD.classList.toggle('on', !!typing); TPAD.querySelector('#t-read').classList.toggle('kbd-up', !!typing); }
  // vänd iPaden
  document.body.classList.toggle('portrait', TOUCH.dev && innerHeight > innerWidth * 1.05);
}
