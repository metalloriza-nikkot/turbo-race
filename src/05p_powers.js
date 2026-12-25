// ===================== FÖRMÅGOR: Ärtraketens ärtkanoner och Blixtvingens färger =====================
// ÄRTKANON: två skott i lager, ett nytt laddas på PEA_LOAD sekunder. Skjuts med samma knapp som saken (när man inte har någon sak).
const PEA_MAX = 2, PEA_LOAD = 9, PEA_RANGE = 800;
const isPeaCar = c => !!(c && c.d && c.d.type === 'combat') && !G.school;
const isWingCar = c => !!(c && c.d && c.d.type === 'wing');
// motståndare får bara skjuta på spelaren på 🚀 (samma regel som för bollen)
const peaMayHit = (by, c) => c !== by && !c.finished && !(c.isPlayer && !by.isPlayer && !G.diff.homePlayer);
function peaTarget(c, cone, range) {
  let best = null, bd = range * range;
  for (const o of G.cars) { if (!peaMayHit(c, o) || o.air > 0 || o.spin > 0) continue; const d = dist2(o.x, o.y, c.x, c.y); if (d < bd && Math.abs(angDiff(Math.atan2(o.y - c.y, o.x - c.x), c.a)) < cone) { bd = d; best = o; } }
  return best;
}
function firePeas(c) {
  if (!isPeaCar(c) || G.mode !== 'race' || c.spin > 0) return false;
  if ((c.peaAmmo || 0) < 1) { if (c.isPlayer && (c.peaCool || 0) <= 0) { Snd.play('tick'); addText(c.x, c.y - 34, 'LADDAR ...', '#dcedc8'); c.peaCool = 0.8; } return false; }
  if ((c.peaCool || 0) > 0) return false;
  c.peaAmmo -= 1; c.peaCool = 0.4;
  // siktar själv lite grann om någon är nästan rakt fram
  const t = peaTarget(c, 0.4, PEA_RANGE), sp = 1050 + Math.max(0, c.fs) * 0.6; let a = c.a;
  if (t) { const lead = Math.sqrt(dist2(t.x, t.y, c.x, c.y)) / sp; a = Math.atan2(t.y + t.vy * lead - c.y, t.x + t.vx * lead - c.x); }
  for (let k = 0; k < 6; k++) {
    const s = k % 2 ? 1 : -1, a2 = a + (k - 2.5) * 0.03, x = c.x + Math.cos(c.a) * 48 - Math.sin(c.a) * 14 * s, y = c.y + Math.sin(c.a) * 48 + Math.cos(c.a) * 14 * s, v = sp - k * 45;
    G.peas.push({ x, y, vx: Math.cos(a2) * v, vy: Math.sin(a2) * v, life: PEA_RANGE / 1050, owner: c, idx: c.idx });
  }
  if (near(c)) Snd.play('shoot'); if (c.isPlayer) addText(c.x, c.y - 34, 'ÄRTOR!', '#aeea00');
  return true;
}
function updatePowers(dt) {
  if (!G.peas) G.peas = [];
  const T = G.T, cl = T.cl, racing = G.mode === 'race' || G.mode === 'demo';
  for (const c of G.cars) if (isPeaCar(c)) {
    c.peaCool = Math.max(0, (c.peaCool || 0) - dt); if (!racing) continue;
    const was = Math.floor(c.peaAmmo || 0); c.peaAmmo = Math.min(PEA_MAX, (c.peaAmmo || 0) + dt / PEA_LOAD);
    if (c.isPlayer && !c.finished && Math.floor(c.peaAmmo) > was) Snd.play('tick');
    if ((!c.isPlayer || c.finished) && c.peaAmmo >= 1) { c.peaThink = (c.peaThink || 1) - dt; if (c.peaThink <= 0) { c.peaThink = 1.2; if (G.mode === 'race' && Math.random() < G.diff.items && peaTarget(c, 0.22, 520)) firePeas(c); } }
  }
  for (const p of G.peas) {
    p.life -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.idx = nearestLocal(cl, p.x, p.y, p.idx, 12);
    if (Math.abs((p.x - cl.px[p.idx]) * cl.nx[p.idx] + (p.y - cl.py[p.idx]) * cl.ny[p.idx]) > T.hw) p.life = 0;
    for (const o of T.obstacles) if (dist2(p.x, p.y, o.x, o.y) < (o.r + 6) ** 2) p.life = 0;
    for (const c of G.cars) {
      if (p.life <= 0 || !peaMayHit(p.owner, c) || c.air > 0 || dist2(c.x, c.y, p.x, p.y) > (CAR_R + 8) ** 2) continue;
      p.life = 0; for (let k = 0; k < 5; k++) { const a = Math.random() * TAU; G.parts.push({ x: p.x, y: p.y, vx: Math.cos(a) * 170, vy: Math.sin(a) * 170, life: 0.4, max: 0.4, size: 6, color: k % 2 ? '#aeea00' : '#7cb342', type: 'dot' }); }
      if (spinOut(c, 0.7, 'pea')) { addText(c.x, c.y - 44, 'HIHI! 😂', '#fff176'); if (near(c)) Snd.play('pop'); }
    }
  }
  G.peas = G.peas.filter(p => p.life > 0);
  // Blixtvingens färger
  if (G.colors && G.mode === 'race') for (const q of G.colors) if (!q.got && dist2(q.x, q.y, G.player.x, G.player.y) < 66 * 66) takeColor(q);
}
function drawPeas(inV) {
  for (const p of G.peas || []) if (inV(p.x, p.y, 20)) { ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.arc(p.x + 4, p.y + 6, 7, 0, TAU); ctx.fill(); ctx.fillStyle = '#8bc34a'; ctx.strokeStyle = '#33691e'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(p.x, p.y, 7.5, 0, TAU); ctx.fill(); ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(p.x - 2, p.y - 2.5, 2.2, 0, TAU); ctx.fill(); }
}
// ---------- BLIXTVINGEN: samla fem färger. Rösten säger färgen, delen på farkosten börjar lysa. Alla fem = regnbågsturbo ----------
const WING_COLORS = [['GUL', '#fdd835'], ['BLÅ', '#1e88e5'], ['GRÖN', '#43a047'], ['LILA', '#ab47bc'], ['RÖD', '#e53935']];
function resetPowers(T, demo, school) {
  G.peas = []; G.colors = null; const P = G.player;
  for (const c of G.cars) c.peaAmmo = c.isPlayer ? PEA_MAX : 0;
  if (!demo && !school && isWingCar(P)) { P.glow = []; G.colors = shuffle(WING_COLORS).map(([name, col], k) => { const q = T.at([0.1, 0.3, 0.55, 0.78, 0.96][k], (Math.random() - 0.5) * T.hw * 0.7); return { x: q.x, y: q.y, name, col }; }); }
}
function takeColor(q) {
  const P = G.player; q.got = true; P.glow.push(q.name); ring(q.x, q.y, q.col); sparks(q.x, q.y, q.col, 14); Snd.play('star');
  addText(P.x, P.y - 44, `${q.name}! ${P.glow.length}/${WING_COLORS.length}`, q.col);
  if (P.glow.length < WING_COLORS.length) { Voice.say(q.name.toLowerCase() + '!'); return; }
  giveBoost(P, 2, 1.5); confetti(); addCoins(5); banner('REGNBÅGSTURBO!', '#ffd600', 1.6); Snd.play('boost'); Voice.say(q.name.toLowerCase() + '! Alla färger! Regnbågsturbo!', true);
}
function drawColors(inV, t) {
  for (const q of G.colors || []) if (!q.got && inV(q.x, q.y, 60)) {
    const r = 25 + Math.sin(t * 4 + q.x) * 2; ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(-(G.cam.rot || 0));
    ctx.globalAlpha = 0.35; ctx.fillStyle = q.col; ctx.beginPath(); ctx.arc(0, 0, r * 1.5, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fill(); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.ellipse(-8, -10, 7, 4, -0.6, 0, TAU); ctx.fill(); ctx.restore();
  }
}
// ---------- LADDA ÄRTKANONEN (före loppet): hur många fattas till 10/20/100? Följer mattenivån ----------
function makePeaLoad() {
  const lvl = mathData().lvl, full = lvl <= 2 ? 10 : lvl === 3 ? 20 : 100;
  const have = lvl === 1 ? ri(6, 9) : lvl === 2 ? ri(2, 9) : lvl === 3 ? ri(11, 18) : lvl === 4 ? ri(1, 9) * 10 : ri(2, 8) * 10 + ri(1, 9), ans = full - have;
  const step = lvl === 4 ? 10 : 1, near2 = lvl >= 5 ? [ans + 10, ans - 10, ans + 1, ans - 1] : [ans + step, ans - step, ans + 2 * step];
  const opts = shuffle([ans, ...shuffle(near2.filter(x => x > 0 && x < full && x !== ans)).slice(0, 2)]);
  while (opts.length < 3) { const x = ri(1, 9) * step; if (!opts.includes(x)) opts.push(x); }
  return { t: 0, have, full, ans, opts, sel: 1, bad: [], ok: false, okT: 0, tries: 0 };
}
function peaLoadSay() { const L = G.gift.load; Voice.say(`Ladda ärtkanonen! Den har ${L.have} ärtor. Hur många fattas till ${L.full}?`, true); }
function peaLoadPick(k) {
  const L = G.gift.load, v = L.opts[k]; if (L.ok || L.bad.includes(k) || L.t < 0.5) return; L.tries++;
  if (L.tries === 1) MathQ.record({ key: `${L.have}+?=${L.full}`, q: `${L.have} + ? = ${L.full}`, op: '+' }, v === L.ans, false);
  if (v === L.ans) { L.ok = true; if (L.tries === 1) addCoins(2); Snd.play('star'); Voice.say(`Rätt! ${L.have} plus ${L.ans} är ${L.full}. ` + KT('Skjut med mellanslag!', 'Skjut med ärtknappen!'), true); }
  else { L.bad.push(k); Snd.play('boing'); Voice.say(L.full <= 20 ? 'Nästan! Räkna de tomma hålen.' : 'Nästan! Prova en till.', true); do L.sel = (L.sel + 1) % 3; while (L.bad.includes(L.sel)); }
}
function peaLoadKey(e) {
  const L = G.gift.load, d = e.code === 'ArrowLeft' ? 2 : e.code === 'ArrowRight' ? 1 : 0;
  if (e.code === 'Escape') { pause(); return; } if (L.ok) return;
  if (d) { do L.sel = (L.sel + d) % 3; while (L.bad.includes(L.sel)); Snd.play('move'); }
  else if (e.code === 'Space') peaLoadSay(); else if (e.code === 'Enter') peaLoadPick(L.sel);
}
function drawPeaLoad() {
  const L = G.gift.load, u = Math.min(H / 1000, W / 1300), cx = W / 2, Y = v => H / 2 + (v - 500) * u;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = 'rgba(10,30,15,0.8)'; ctx.fillRect(0, 0, W, H);
  const txt = (s, x, y, size, col, stroke = 0) => { ctx.font = `bold ${size * u | 0}px "Arial Rounded MT Bold", Arial`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = stroke * u; ctx.strokeStyle = '#12240f'; ctx.strokeText(s, x, y); } ctx.fillStyle = col; ctx.fillText(s, x, y); };
  const pea = (x, y, r, on, fresh) => { ctx.fillStyle = on ? (fresh ? '#ffeb3b' : '#8bc34a') : 'rgba(0,0,0,0.45)'; ctx.strokeStyle = on ? '#33691e' : 'rgba(255,255,255,0.55)'; ctx.lineWidth = 4 * u; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.stroke(); if (on) { ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.35, r * 0.24, 0, TAU); ctx.fill(); } };
  txt('LADDA ÄRTKANONEN!', cx, Y(165), 74, '#c6ff00', 12);
  txt(L.ok ? `${L.have} + ${L.ans} = ${L.full}` : `${L.have} ÄRTOR. HUR MÅNGA FATTAS TILL ${L.full}?`, cx, Y(262), L.ok ? 66 : 48, '#fff', 8);
  const filled = L.ok ? L.have + Math.min(L.ans, Math.floor(L.okT * L.ans / 0.8)) : L.have;
  if (L.full <= 20) { // rutnät med 5 i varje rad (tiotalsram): hålen går att räkna
    const s = 92 * u, frames = L.full / 10, fw = 5 * s, gap = 50 * u, x0 = cx - (frames * fw + (frames - 1) * gap) / 2;
    for (let f = 0; f < frames; f++) { ctx.fillStyle = '#4b5358'; rr(ctx, x0 + f * (fw + gap) - 12 * u, Y(330) - 12 * u, fw + 24 * u, 2 * s + 24 * u, 24 * u); ctx.fill(); for (let k = 0; k < 10; k++) { const n = f * 10 + k; pea(x0 + f * (fw + gap) + (k % 5 + 0.5) * s, Y(330) + (Math.floor(k / 5) + 0.5) * s, 36 * u, n < filled, n >= L.have); } }
  } else { // hundra: tio tiotalsrör
    const s = 84 * u, x0 = cx - 5 * s, h = 190 * u;
    for (let k = 0; k < 10; k++) { const v = clamp((filled - k * 10) / 10, 0, 1), x = x0 + k * s + 8 * u, w = s - 16 * u; ctx.fillStyle = 'rgba(0,0,0,0.5)'; rr(ctx, x, Y(325), w, h, 12 * u); ctx.fill(); ctx.fillStyle = '#8bc34a'; if (v > 0) { rr(ctx, x, Y(325) + h * (1 - v), w, h * v, 12 * u); ctx.fill(); } ctx.strokeStyle = '#fff'; ctx.lineWidth = 3 * u; rr(ctx, x, Y(325), w, h, 12 * u); ctx.stroke(); }
  }
  const bw = 230 * u, bh = 170 * u;
  L.opts.forEach((v, k) => {
    const x = cx + (k - 1) * (bw + 50 * u), y = Y(690), bad = L.bad.includes(k), sel = !L.ok && L.sel === k, good = L.ok && v === L.ans;
    ctx.globalAlpha = bad || (L.ok && !good) ? 0.3 : 1; ctx.fillStyle = good ? '#76ff03' : '#fff'; rr(ctx, x - bw / 2, y - bh / 2, bw, bh, 28 * u); ctx.fill(); ctx.strokeStyle = sel ? '#ffd600' : 'rgba(0,0,0,0.3)'; ctx.lineWidth = (sel ? 12 : 4) * u; ctx.stroke();
    txt(String(v), x, y + 4 * u, 100, '#1a3010'); ctx.globalAlpha = 1; if (!bad && !L.ok) tz(x - bw / 2, y - bh / 2, bw, bh, () => { L.sel = k; peaLoadPick(k); });
  });
  if (!L.ok) txt(KT('◀ ▶ VÄLJ · ENTER = SVARA · MELLANSLAG = LÄS UPP', 'TRYCK PÅ SVARET · 🔊 = LÄS UPP'), cx, Y(850), 32, '#fff', 6);
  ctx.restore();
}
