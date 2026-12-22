// Hotel Cancellation Risk Manager — /brag-slim composition. Every frame is a pure function of t (seconds).
const $ = id => document.getElementById(id);
const C = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const P = (t, a, b) => C((t - a) / (b - a));
const L = (a, b, p) => a + (b - a) * p;
const E = {
  o3: p => 1 - Math.pow(1 - p, 3), io3: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
  o5: p => 1 - Math.pow(1 - p, 5), i3: p => p * p * p, ie: p => p <= 0 ? 0 : Math.pow(2, 10 * p - 10),
  oe: p => p >= 1 ? 1 : 1 - Math.pow(2, -10 * p),
  ob: p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
};
const D = window.DATA;
const show = (el, on) => { const v = on ? '' : 'none'; if (el._d !== v) { el.style.display = on ? 'block' : 'none'; el._d = v; } };
const css = (el, o) => { for (const k in o) { if (el['_' + k] !== o[k]) { el.style[k] = o[k]; el['_' + k] = o[k]; } } };
const pct = v => Math.round(v * 100) + '%';

function words(el, text, cls = 'w') {
  el.innerHTML = '';
  el._w = text.split(' ').map((w, i, a) => { const s = document.createElement('span'); s.className = cls; s.textContent = w + (i < a.length - 1 ? ' ' : ''); el.appendChild(s); return s; });
  return el._w;
}
function chars(el, text) {
  el.innerHTML = '';
  el._w = [...text].map(ch => { const s = document.createElement('span'); s.className = 'w'; s.textContent = ch; el.appendChild(s); return s; });
}
// word/char reveal: rise + unblur, optional exit
function anim(el, t, tin, st = .05, dur = .5, tout = 1e9, odur = .3, dy = 38) {
  const ws = el._w; let any = false;
  ws.forEach((s, i) => {
    const p = E.o3(P(t, tin + i * st, tin + i * st + dur));
    const q = E.i3(P(t, tout + i * st * .4, tout + i * st * .4 + odur));
    const o = p * (1 - q); if (o > 0) any = true;
    css(s, { opacity: o.toFixed(3), transform: `translateY(${((1 - p) * dy - q * dy * .6).toFixed(2)}px)`, filter: p < 1 || q > 0 ? `blur(${((1 - p) * 7 + q * 5).toFixed(2)}px)` : 'none' });
  });
  return any;
}
function fadeUp(el, t, tin, dur = .45, tout = 1e9, odur = .3, dy = 26) {
  const p = E.o3(P(t, tin, tin + dur)), q = E.i3(P(t, tout, tout + odur));
  css(el, { opacity: (p * (1 - q)).toFixed(3), transform: `translateY(${((1 - p) * dy).toFixed(2)}px)` });
}

/* ---------------------------------------------------------------- S1 HOOK */
const TAGS = [];
const CANCEL = [2, 7, 9, 14, 21, 19, 24, 28, 30];
const ZOOM_TAG = 21;
(function buildGrid() {
  const g = $('grid'); let seed = 11;
  const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < 32; i++) {
    const r = Math.floor(i / 8), c = i % 8;
    const room = (1 + Math.floor(rnd() * 5)) * 100 + 1 + Math.floor(rnd() * 32);
    const n = 1 + Math.floor(rnd() * 6);
    const d = document.createElement('div'); d.className = 'tag';
    d.style.left = (c * 200) + 'px'; d.style.top = (r * 138) + 'px';
    d.innerHTML = `<div class="face front"><div class="rm">ROOM ${room}</div><div class="nt">${n} night${n > 1 ? 's' : ''}</div><div class="st">★★★★★</div></div><div class="face back"><div class="stamp">CANCELLED</div></div>`;
    g.appendChild(d);
    const dist = Math.hypot(c - 3.5, (r - 1.5) * 1.6);
    TAGS.push({ el: d, r, c, delay: .1 + dist * .085 + rnd() * .05, ci: CANCEL.indexOf(i) });
  }
  words($('hl1'), 'More than 1 in 4 bookings');
  const br = document.createElement('br'); $('hl1').appendChild(br);
  const extra = 'was cancelled.'.split(' ').map((w, i, a) => { const s = document.createElement('span'); s.className = 'w'; s.textContent = w + (i < a.length - 1 ? ' ' : ''); $('hl1').appendChild(s); return s; });
  $('hl1')._w = $('hl1')._w.concat(extra);
  words($('hl2'), 'Which one is next?');
})();
function s1(t) {
  const on = t < 4.86; show($('s1'), on); if (!on) return;
  TAGS.forEach((g, i) => {
    const p = P(t, g.delay, g.delay + .5), pe = E.ob(p);
    let o = C(P(t, g.delay, g.delay + .22));
    let ry = 0, lift = 0;
    if (g.ci >= 0) { const tf = 1.8 + g.ci * .15, f = E.io3(P(t, tf, tf + .34)); ry = f * 180; lift = Math.sin(f * Math.PI) * 46; }
    else o *= L(1, .3, E.io3(P(t, 3.3, 3.75)));
    css(g.el, { opacity: o.toFixed(3), transform: `translateY(${((1 - pe) * -46).toFixed(1)}px) translateZ(${lift.toFixed(1)}px) rotateY(${ry.toFixed(1)}deg) scale(${(.86 + .14 * pe).toFixed(3)})` });
  });
  anim($('hl1'), t, .3, .055, .5, 3.0, .28);
  anim($('hl2'), t, 3.3, .07, .5, 4.3, .25);
  fadeUp($('src'), t, 1.0, .5, 4.15, .25, 14);
  // zoom-through into a cancelled tag
  const z = E.ie(P(t, 4.22, 4.8)), s = 1 + z * 64;
  const tx = 171 + (ZOOM_TAG % 8) * 200 + 30, ty = 392 + Math.floor(ZOOM_TAG / 8) * 138 + 105;
  css($('s1z'), { transform: `translate(${tx}px,${ty}px) scale(${s.toFixed(4)}) translate(${-tx}px,${-ty}px)` });
}

/* ---------------------------------------------------------------- S2 / S3 */
(function buildLobby() {
  $('stars').innerHTML = [0, 1, 2, 3, 4].map(() => '<span class="w">★</span>').join('');
  $('stars')._w = [...$('stars').children];
  chars($('ttl'), 'Hotel Cancellation Risk Manager');
  words($('sub'), 'Know which bookings are likely to cancel — and why.');
  const ch = $('chips'); ch.style.display = 'flex'; ch.style.justifyContent = 'center'; ch.style.gap = '28px';
  ['Two hotels · Portugal · 2015–2017', 'Random Forest, calibrated', 'Explained with SHAP'].forEach(x => { const d = document.createElement('div'); d.className = 'chipL'; d.style.position = 'relative'; d.textContent = x; ch.appendChild(d); });
  words($('s3b'), 'real hotel bookings'); words($('s3c'), '+ 17,446 more held back to test it');
})();
function drawRect(el, t, t0, t1, per) { const p = E.io3(P(t, t0, t1)); css(el, { strokeDasharray: per, strokeDashoffset: ((1 - p) * per).toFixed(1) }); }
function s2(t) {
  const on = t >= 4.68 && t < 14.62; show($('s2'), on); if (!on) return;
  css($('s2'), { opacity: C(P(t, 4.68, 4.8)).toFixed(3) });
  drawRect($('fr1'), t, 4.8, 5.75, 5552); drawRect($('fr2'), t, 4.95, 5.9, 5440);
  $('stars')._w.forEach((s, i) => { const t0 = 5.1 + i * .15, p = E.ob(P(t, t0, t0 + .4)); css(s, { opacity: C(P(t, t0, t0 + .15)).toFixed(3), transform: `scale(${(.3 + .7 * p).toFixed(3)})` }); });
  anim($('ttl'), t, 5.25, .016, .55, 1e9, .3, 50);
  const rp = E.io3(P(t, 5.95, 6.5)); css($('rule'), { width: (rp * 380) + 'px', transform: 'translateX(-50%)' });
  anim($('sub'), t, 6.25, .05, .5);
  // lockup lifts, window rises
  const lp = E.io3(P(t, 7.2, 8.05));
  const lo = 1 - P(t, 9.6, 9.95);
  css($('lock'), { transform: `translateY(${(-232 * lp).toFixed(1)}px) scale(${L(1, .62, lp).toFixed(4)})`, opacity: lo.toFixed(3) });
  const wp = E.o3(P(t, 7.4, 8.45));
  const wz = E.io3(P(t, 9.6, 10.15));
  const push = L(1, 1.03, P(t, 8.45, 9.6));
  const wsc = push * L(1, 1.55, wz);
  const wy = (1 - wp) * 680 + wz * -60;
  css($('win'), {
    opacity: C(P(t, 7.4, 7.75)).toFixed(3),
    transform: `perspective(1800px) translateY(${wy.toFixed(1)}px) rotateX(${((1 - wp) * 16).toFixed(2)}deg) scale(${wsc.toFixed(4)})`,
    filter: wz > 0 ? `blur(${(wz * 12).toFixed(2)}px)` : 'none', transformOrigin: '50% 100%'
  });
  css($('winimg'), { transform: `translateY(${(-70 * E.io3(P(t, 8.6, 9.6))).toFixed(1)}px)` });
  css($('frame'), { opacity: L(1, .35, E.io3(P(t, 7.4, 8.2))).toFixed(3) });
  // S3 credibility
  const vo = P(t, 9.6, 10.0);
  css($('veil'), { opacity: vo.toFixed(3) });
  const s3o = 1 - P(t, 13.95, 14.2);
  show($('s3'), t >= 9.7);
  css($('s3'), { opacity: s3o.toFixed(3), transform: `scale(${L(1, 1.04, P(t, 13.95, 14.2)).toFixed(4)})` });
  fadeUp($('s3a'), t, 9.85, .45);
  const cp = E.oe(P(t, 10.0, 11.25));
  $('cnt').textContent = Math.round(cp * 69784).toLocaleString('en-US');
  fadeUp($('cnt'), t, 9.9, .4, 1e9, .3, 30);
  anim($('s3b'), t, 10.3, .06, .5);
  anim($('s3c'), t, 11.4, .05, .5);
  [...$('chips').children].forEach((c, i) => fadeUp(c, t, 12.0 + i * .3, .45, 1e9, .3, 24));
}

/* ---------------------------------------------------------------- PAGE (real app, camera) */
const B = window.BOXES.boxes;
const cam = $('cam');
const IMGS = {};
['A0_form', 'A1_base', 'A1_result', 'B1_repeat', 'B2_requests', 'B3_prev', 'B4_result', 'E1_adults', 'E2_price', 'E3_base', 'T0_batch', 'T1_table', 'Ab_about']
  .forEach(n => { const im = document.createElement('img'); im.className = 'st'; im.src = `img/${n}.jpg`; im.style.display = 'none'; cam.appendChild(im); IMGS[n] = im; });
const STATES = [[14.2, 'A0_form', 0], [18.75, 'A1_base', .15], [21.0, 'A1_result', 0], [29.45, 'B1_repeat', 0], [30.6, 'B2_requests', 0], [31.8, 'B3_prev', 0],
  [33.15, 'B4_result', .2], [39.3, 'E1_adults', 0], [40.2, 'E2_price', 0], [41.5, 'E3_base', .15], [46.25, 'T0_batch', .25], [47.55, 'T1_table', 0], [55.8, 'Ab_about', .25]];
function el(tag, cls, st, html) { const e = document.createElement(tag); if (cls) e.className = cls; Object.assign(e.style, st || {}); if (html) e.innerHTML = html; cam.appendChild(e); return e; }
const CROPS = { a_label: [378, 1214, 760, 1238], a_value: [378, 1243, 760, 1290], a_prog: [378, 1318, 760, 1336], a_key: [370, 1350, 764, 1505], a_cap: [378, 1508, 760, 1530], a_shap: [762, 1214, 1532, 1563], a_words: [762, 1584, 1532, 1790] };
const CR = {};
for (const k in CROPS) { const r = CROPS[k]; CR[k] = el('img', 'el', { left: r[0] + 'px', top: r[1] + 'px', width: (r[2] - r[0]) + 'px', height: (r[3] - r[1]) + 'px', display: 'none' }); CR[k].src = `img/${k}.png`; }
const ctr = el('div', 'el', { left: '381px', top: '1238px', font: '400 49px CG', color: '#2B1D14', display: 'none', whiteSpace: 'nowrap' });
const track = el('div', 'el', { left: '380px', top: '1323px', width: '380px', height: '8px', borderRadius: '4px', background: '#EADFC5', display: 'none' });
const fill = el('div', 'el', { left: '380px', top: '1323px', width: '0px', height: '8px', borderRadius: '4px', background: '#6B1E2A', display: 'none' });
const errImg = el('img', 'el', { left: '374px', top: '1209px', width: '1153px', height: '131px', display: 'none' }); errImg.src = 'img/e_err.png';
const wipeCover = el('div', 'el', { left: '366px', top: '680px', width: '1170px', height: '640px', background: '#F5EDDC', display: 'none' });
const sumLine = el('div', 'el', { left: '380px', top: '712px', height: '3px', width: '0px', background: '#B8923A', display: 'none' });
const csv = el('div', 'el', { left: '0px', top: '0px', width: '330px', height: '86px', display: 'none', background: '#FBF6EA', border: '1.5px solid #B8923A', boxShadow: '0 18px 36px rgba(43,29,20,.28)', borderRadius: '4px' },
  `<div style="position:absolute;left:16px;top:14px;width:44px;height:56px;background:#2F4A3A;border-radius:3px;color:#F5EDDC;font:700 13px JB;text-align:center;line-height:56px">CSV</div><div style="position:absolute;left:76px;top:14px;font:500 22px JB;color:#2B1D14">sample_bookings.csv</div><div style="position:absolute;left:76px;top:46px;font:italic 500 22px CG;color:#6B1E2A">22 bookings</div>`);
const dropGlow = el('div', 'ring', { display: 'none' });
const RINGS = [[15.5, 16.35, B.A0_form['Market segment']], [16.4, 17.95, B.A0_form['Special requests']], [18.15, 18.95, B.A0_form.est],
  [29.15, 29.85, [776, 926, 98, 27]], [30.05, 31.15, B.A0_form['Special requests']], [31.25, 32.35, B.A0_form['Previous completed stays']], [32.6, 33.2, B.A0_form.est],
  [38.75, 39.7, B.A0_form.Adults], [39.75, 40.7, B.A0_form['Price per night (€)']], [41.0, 41.6, B.A0_form.est],
  [45.95, 46.55, B.T0_batch.tab], [55.55, 56.1, B.Ab_about.tab]].map(([a, b, r]) => ({ a, b, r, e: el('div', 'ring', { display: 'none' }) }));
const CLICKS = [18.6, 29.4, 30.3, 31.5, 33.0, 39.0, 40.0, 41.4, 46.2, 55.8];
const RIP = CLICKS.map(tc => ({ tc, e: el('div', 'ripple', { display: 'none' }) }));
const STRIKES = [[387, 746, 483.5], [387, 775.5, 512.5], [387.5, 816.7, 495], [387, 867.7, 478.5], [387, 918.7, 541]].map(([x, y, x2], i) => ({ x, y, x2, t0: 60.6 + i * .3, e: el('div', 'el', { left: (x - 4) + 'px', top: (y - 1.5) + 'px', height: '3px', width: '0px', background: '#6B1E2A', display: 'none' }) }));
const CAM = [
  { t: 14.2, cx: 950, cy: 790, W: 1560 }, { t: 15.0, cx: 950, cy: 790, W: 1520 }, { t: 15.9, cx: 1180, cy: 760, W: 1000 }, { t: 16.8, cx: 1170, cy: 780, W: 980 },
  { t: 17.7, cx: 760, cy: 1010, W: 1250 }, { t: 18.6, cx: 740, cy: 1010, W: 1180 }, { t: 19.0, cx: 740, cy: 1010, W: 1180 }, { t: 19.8, cx: 950, cy: 1440, W: 1240 },
  { t: 26.4, cx: 950, cy: 1450, W: 1150 }, { t: 26.4, cx: 760, cy: 1400, W: 1000, cut: 1 }, { t: 28.8, cx: 760, cy: 1400, W: 930 }, { t: 29.35, cx: 1000, cy: 1000, W: 1250 },
  { t: 32.4, cx: 1000, cy: 1010, W: 1220 }, { t: 33.0, cx: 900, cy: 1090, W: 1300 }, { t: 33.6, cx: 950, cy: 1420, W: 1240 },
  { t: 38.4, cx: 1050, cy: 760, W: 1150, cut: 1 }, { t: 40.5, cx: 1050, cy: 760, W: 1100 }, { t: 41.1, cx: 950, cy: 1230, W: 1250 }, { t: 42.0, cx: 950, cy: 1265, W: 1260 }, { t: 45.5, cx: 950, cy: 1272, W: 1200 },
  { t: 45.6, cx: 900, cy: 560, W: 1500, cut: 1 }, { t: 46.9, cx: 930, cy: 600, W: 1420 }, { t: 47.6, cx: 950, cy: 660, W: 1400 }, { t: 48.4, cx: 950, cy: 910, W: 1260 }, { t: 50.4, cx: 950, cy: 920, W: 1180 },
  { t: 55.2, cx: 900, cy: 560, W: 1450, cut: 1 }, { t: 56.4, cx: 900, cy: 620, W: 1380 },
  { t: 60.0, cx: 770, cy: 800, W: 900, cut: 1 }, { t: 62.4, cx: 770, cy: 800, W: 840 }];
function camAt(t) {
  let i = 0; while (i < CAM.length - 1 && CAM[i + 1].t <= t) i++;
  const a = CAM[i], b = CAM[i + 1];
  if (!b || b.cut) return a;
  const p = E.io3(P(t, a.t, b.t));
  return { cx: L(a.cx, b.cx, p), cy: L(a.cy, b.cy, p), W: L(a.W, b.W, p) };
}
const CUR = [
  [[14.9, 1560, 1180], [15.55, 1306, 557], [16.0, 1306, 557], [16.45, 1290, 971], [17.6, 1290, 971], [18.45, 548, 1156], [19.6, 562, 1170]],
  [[28.9, 640, 1190], [29.35, 831, 939], [29.6, 831, 939], [30.2, 1290, 971], [31.0, 1290, 971], [31.45, 918, 1099], [32.0, 918, 1099], [32.9, 548, 1156], [33.5, 562, 1170]],
  [[38.45, 1120, 880], [38.95, 918, 555], [39.5, 918, 555], [39.95, 1290, 887], [40.6, 1290, 887], [41.3, 548, 1156], [42.2, 572, 1172]],
  [[45.65, 820, 520], [46.1, 532, 388], [46.8, 560, 422]],
  [[55.25, 900, 520], [55.7, 650, 388], [56.3, 664, 412]]];
function curAt(t) {
  for (const path of CUR) {
    const t0 = path[0][0], t1 = path[path.length - 1][0];
    if (t < t0 || t > t1) continue;
    let i = 0; while (i < path.length - 1 && path[i + 1][0] <= t) i++;
    const a = path[i], b = path[Math.min(i + 1, path.length - 1)];
    const p = b === a ? 1 : E.io3(P(t, a[0], b[0]));
    const o = Math.min(P(t, t0, t0 + .2), 1 - P(t, t1 - .3, t1));
    return { x: L(a[1], b[1], p), y: L(a[2], b[2], p), o };
  }
  return null;
}
function page(t) {
  const on = (t >= 14.2 && t < 33.95) || (t >= 38.3 && t < 50.85) || (t >= 55.15 && t < 56.85) || (t >= 59.95 && t < 62.75);
  show($('pg'), on);
  const cu = $('cursor');
  if (!on) { show(cu, false); return; }
  css($('pg'), { opacity: (t < 15 ? P(t, 14.22, 14.5) : 1).toFixed(3) });
  // states
  let si = 0; while (si < STATES.length - 1 && STATES[si + 1][0] <= t) si++;
  const [ts, name, cf] = STATES[si];
  const prev = si > 0 ? STATES[si - 1][1] : null;
  const fp = cf > 0 ? P(t, ts, ts + cf) : 1;
  for (const n in IMGS) {
    const im = IMGS[n];
    const dip = cf >= .25;  // layout change (tab switch): dip old out, then new in, no double exposure
    const fin = dip ? P(t, ts + cf * .45, ts + cf) : fp, fout = dip ? 1 - P(t, ts, ts + cf * .45) : 1;
    if (n === name) { show(im, true); css(im, { opacity: fin.toFixed(3), zIndex: 2 }); }
    else if (n === prev && fp < 1) { show(im, true); css(im, { opacity: fout.toFixed(3), zIndex: 1 }); }
    else show(im, false);
  }
  // camera
  const c = camAt(t), s = 1920 / c.W;
  css(cam, { transform: `translate(${(960 - c.cx * s).toFixed(2)}px,${(540 - c.cy * s).toFixed(2)}px) scale(${s.toFixed(5)})` });
  // result A reveal (on A1_base)
  const resA = t >= 18.9 && t < 21.0;
  for (const k in CR) show(CR[k], resA && k !== 'a_value' && k !== 'a_prog' || (resA && t >= 19.98));
  show(ctr, resA && t < 20.12); show(track, resA && t < 20.12); show(fill, resA && t < 20.12);
  if (resA) {
    const cp = E.o3(P(t, 19.2, 20.0)); const v = D.A.risk * cp;
    ctr.textContent = Math.round(v * 100) + '%';
    css(ctr, { opacity: C(P(t, 19.15, 19.3)).toFixed(3) });
    css(track, { opacity: C(P(t, 19.15, 19.3)).toFixed(3) });
    css(fill, { width: (222.5 * cp).toFixed(1) + 'px', opacity: C(P(t, 19.15, 19.3)).toFixed(3) });
    css(CR.a_value, { opacity: C(P(t, 19.98, 20.12)).toFixed(3) }); css(CR.a_prog, { opacity: C(P(t, 19.98, 20.12)).toFixed(3) });
    css(CR.a_label, { opacity: C(P(t, 19.1, 19.35)).toFixed(3) });
    const kp = E.o3(P(t, 19.8, 20.2)); css(CR.a_key, { opacity: kp.toFixed(3), transform: `translateX(${((1 - kp) * -34).toFixed(1)}px)` });
    css(CR.a_cap, { opacity: C(P(t, 20.3, 20.6)).toFixed(3) });
    const sp = E.io3(P(t, 19.45, 20.35)); css(CR.a_shap, { clipPath: `inset(0 ${((1 - sp) * 100).toFixed(2)}% 0 0)` });
    const wp = E.o3(P(t, 20.35, 20.8)); css(CR.a_words, { opacity: wp.toFixed(3), transform: `translateY(${((1 - wp) * 18).toFixed(1)}px)` });
  }
  // error slide + shake
  const eOn = t >= 41.5 && t < 50.85 && name === 'E3_base';
  show(errImg, eOn);
  if (eOn) {
    const p = E.o3(P(t, 41.55, 41.9));
    const sh = t > 41.9 && t < 42.45 ? 9 * Math.sin((t - 41.9) * Math.PI * 2 * 7.5) * Math.exp(-(t - 41.9) * 8) : 0;
    css(errImg, { opacity: p.toFixed(3), transform: `translate(${sh.toFixed(2)}px,${((1 - p) * -22).toFixed(1)}px)` });
  }
  // batch wipe
  const wOn = name === 'T1_table' && t < 48.5;
  show(wipeCover, wOn);
  if (wOn) { const p = E.io3(P(t, 47.6, 48.4)); css(wipeCover, { top: (680 + p * 640).toFixed(1) + 'px', height: (640 - p * 640).toFixed(1) + 'px' }); }
  show(sumLine, name === 'T1_table' && t >= 48.3); css(sumLine, { width: (330 * E.io3(P(t, 48.35, 48.8))).toFixed(1) + 'px' });
  // csv card flight
  const cOn = t >= 46.6 && t < 47.75; show(csv, cOn);
  if (cOn) {
    const p = E.io3(P(t, 46.65, 47.4)); const x = L(1720, 785, p), y = L(470, 594, p) - Math.sin(p * Math.PI) * 120;
    const land = P(t, 47.4, 47.72);
    css(csv, { left: x.toFixed(1) + 'px', top: y.toFixed(1) + 'px', opacity: (C(P(t, 46.6, 46.8)) * (1 - land)).toFixed(3), transform: `rotate(${((1 - p) * 8).toFixed(2)}deg) scale(${(1 + Math.sin(land * Math.PI) * .06 - land * .2).toFixed(3)})` });
  }
  const g = B.T0_batch.dropzone, gp = P(t, 47.38, 47.95); show(dropGlow, gp > 0 && gp < 1);
  if (gp > 0 && gp < 1) css(dropGlow, { left: (g[0] - 6) + 'px', top: (g[1] - 6) + 'px', width: (g[2] + 12) + 'px', height: (g[3] + 12) + 'px', opacity: (Math.sin(gp * Math.PI)).toFixed(3), borderWidth: '3px' });
  // strikes on leak table
  STRIKES.forEach(k => { const p = E.io3(P(t, k.t0, k.t0 + .22)); show(k.e, t >= k.t0 && name === 'Ab_about'); css(k.e, { width: ((k.x2 - k.x + 8) * p).toFixed(1) + 'px' }); });
  // rings
  RINGS.forEach(R => {
    const o = Math.min(P(t, R.a, R.a + .2), 1 - P(t, R.b - .22, R.b)); show(R.e, o > 0);
    if (o > 0) { const r = R.r, sc = L(1.12, 1, E.o3(P(t, R.a, R.a + .3))); css(R.e, { left: (r[0] - 6) + 'px', top: (r[1] - 5) + 'px', width: (r[2] + 12) + 'px', height: (r[3] + 10) + 'px', opacity: o.toFixed(3), transform: `scale(${sc.toFixed(3)})` }); }
  });
  // cursor + ripples
  const k = curAt(t);
  show(cu, !!k && k.o > 0);
  RIP.forEach(R => {
    const p = P(t, R.tc, R.tc + .55); const vis = p > 0 && p < 1; show(R.e, vis);
    if (vis) { const pos = curAt(R.tc) || { x: 0, y: 0 }; const rr = L(8, 52, E.o3(p)); css(R.e, { left: (pos.x - rr) + 'px', top: (pos.y - rr) + 'px', width: 2 * rr + 'px', height: 2 * rr + 'px', opacity: (1 - p).toFixed(3) }); }
  });
  if (k && k.o > 0) {
    let press = 1; for (const tc of CLICKS) { const p = P(t, tc - .06, tc + .16); if (p > 0 && p < 1) press = 1 - .16 * Math.sin(p * Math.PI); }
    const sx = 960 + (k.x - c.cx) * s, sy = 540 + (k.y - c.cy) * s;
    css(cu, { transform: `translate(${(sx - 6).toFixed(1)}px,${(sy - 3).toFixed(1)}px) scale(${press.toFixed(3)})`, opacity: k.o.toFixed(3), transformOrigin: '6px 3px' });
  }
}

/* ---------------------------------------------------------------- chips & captions */
const CHIPS = [[14.6, 19.0, 'CASE A', 'An online booking, 60 days ahead, no special requests'],
  [26.5, 28.7, 'HIGH RISK', 'Suggested action: confirm the booking, send a reminder'],
  [28.9, 33.5, 'CASE B', 'Same booking: a repeat guest, 3 requests, 2 past stays'],
  [38.5, 42.85, 'BAD INPUT', 'What if someone types nonsense?'],
  [45.7, 50.3, 'BATCH', 'Score a whole CSV of bookings at once'],
  [55.3, 56.35, 'ABOUT', 'Everything is documented'],
  [60.1, 62.35, 'NO LEAKAGE', 'Columns the model never sees: they would give the answer away']];
const CAPS = [[19.5, 21.55, 'A real probability, plus the reasons.'], [43.0, 45.5, 'A friendly message. Never a crash.']];
function chips(t) {
  const ch = $('chip'); const c = CHIPS.find(c => t >= c[0] && t < c[1]);
  show(ch, !!c); if (c) {
    if (ch._k !== c[2]) { ch.children[0].textContent = c[2]; ch.children[1].textContent = c[3]; ch._k = c[2]; }
    const p = E.o3(P(t, c[0], c[0] + .38)), q = P(t, c[1] - .25, c[1]);
    css(ch, { opacity: (p * (1 - q)).toFixed(3), transform: `translateX(${((1 - p) * -50).toFixed(1)}px)`, display: 'flex' });
  }
  const cp = $('cap'); const k = CAPS.find(c => t >= c[0] && t < c[1]);
  show(cp, !!k); if (k) {
    if (cp._k !== k[2]) { cp.children[0].textContent = k[2]; cp._k = k[2]; }
    const p = E.o3(P(t, k[0], k[0] + .35)), q = P(t, k[1] - .25, k[1]);
    css(cp, { opacity: (p * (1 - q)).toFixed(3), transform: `translateY(${((1 - p) * 24).toFixed(1)}px)` });
  }
}

/* ---------------------------------------------------------------- O1 SHAP spotlight */
const O1ROWS = [['Special requests: none', D.A.shap[0][1]], ['Market segment: Online TA', D.A.shap[1][1]], ['Guest country: PRT', D.A.shap[2][1]],
  ['Arrival month: February', D.A.shap[3][1]], ['Lead time: 60 days', D.A.shap[4][1]]];
const fmt = v => (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(2);
(function buildO1() {
  const box = $('o1rows');
  O1ROWS.forEach(([lab, v], i) => {
    const r = document.createElement('div'); r.className = 'barrow'; r.style.top = (i * 80) + 'px';
    r.innerHTML = `<div class="lab" style="right:auto;left:0;width:520px;text-align:right">${lab}</div><div class="bar" style="background:${v >= 0 ? '#6B1E2A' : '#2F4A3A'}"></div><div class="val" style="color:${v >= 0 ? '#6B1E2A' : '#2F4A3A'}">${fmt(v)}</div>`;
    box.appendChild(r); r._v = v;
  });
})();
function o1(t) {
  const on = t >= 21.6 && t < 26.45; show($('o1'), on);
  css($('pg'), { filter: on ? `blur(${(6 * Math.min(P(t, 21.6, 21.95), 1 - P(t, 26.2, 26.45))).toFixed(2)}px)` : 'none' });
  if (!on) return;
  const vin = P(t, 21.6, 21.95), vout = P(t, 26.2, 26.45), cout = E.i3(P(t, 25.95, 26.22));
  css($('o1veil'), { opacity: (vin * (1 - vout)).toFixed(3) });
  const p = E.o3(P(t, 21.65, 22.15));
  css($('o1card'), { opacity: (C(P(t, 21.65, 21.9)) * (1 - cout)).toFixed(3), transform: `translateY(${((1 - p) * 40 + cout * 30).toFixed(1)}px) scale(${(L(.95, 1, p) - cout * .04).toFixed(4)})` });
  const AX = 720, K = 4300;
  [...$('o1rows').children].forEach((r, i) => {
    const t0 = 22.05 + i * .3, q = E.o3(P(t, t0, t0 + .32)), bw = Math.abs(r._v) * K * E.o3(P(t, t0 + .1, t0 + .6));
    css(r, { opacity: q.toFixed(3), transform: `translateX(${((1 - q) * -30).toFixed(1)}px)` });
    const bar = r.children[1], val = r.children[2];
    if (r._v >= 0) { css(bar, { left: (AX + 2) + 'px', width: bw.toFixed(1) + 'px' }); css(val, { left: (AX + 2 + bw + 16).toFixed(1) + 'px', opacity: C(P(t, t0 + .45, t0 + .65)).toFixed(3) }); }
    else { css(bar, { left: (AX - bw).toFixed(1) + 'px', width: bw.toFixed(1) + 'px' }); css(val, { left: (AX + 18) + 'px', opacity: C(P(t, t0 + .45, t0 + .65)).toFixed(3) }); }
  });
  css($('o1axis'), { opacity: (C(P(t, 21.95, 22.2)) * .7).toFixed(3), left: (70 + 720) + 'px' });
  fadeUp($('o1leg'), t, 23.6, .45);
}

/* ---------------------------------------------------------------- O2 split A vs B */
function cardHTML(id, tag, desc, reasons) {
  return `<div class="abs" style="left:50px;top:40px;font:700 18px PF;letter-spacing:.3em;color:#B8923A">${tag}</div>
  <div class="abs" style="left:50px;top:70px;font:italic 500 33px CG;color:#2B1D14;white-space:nowrap">${desc}</div>
  <div id="${id}n" class="abs" style="left:44px;top:112px;font:700 186px/1 PF;font-variant-numeric:lining-nums"></div>
  <div class="abs" style="left:52px;top:318px;font:italic 500 30px CG;color:#2B1D14;opacity:.8">cancellation probability</div>
  <div class="abs" style="left:50px;top:372px;width:660px;height:14px;border-radius:7px;background:#DCCDA8"></div>
  <div id="${id}f" class="abs" style="left:50px;top:372px;height:14px;border-radius:7px"></div>
  <div id="${id}k" class="abs kc" style="left:50px;top:418px;width:660px;height:118px"><div class="tg"></div><div class="tx"></div></div>
  <div class="abs" style="left:50px;top:594px;font:700 16px PF;letter-spacing:.3em;color:#B8923A">TOP REASONS</div>
  <div id="${id}r" class="abs" style="left:50px;top:630px;width:660px">${reasons.map(([l, v]) => `<div class="mrow"><span>${l}</span><div class="mb" style="left:420px;width:${(Math.abs(v) * 1500).toFixed(0)}px;background:${v >= 0 ? '#6B1E2A' : '#2F4A3A'}"></div><div class="mv" style="left:${(430 + Math.abs(v) * 1500).toFixed(0)}px;color:${v >= 0 ? '#6B1E2A' : '#2F4A3A'}">${fmt(v)}</div></div>`).join('')}</div>`;
}
(function buildO2() {
  words($('o2h'), 'Same booking. A loyal guest.');
  $('cA').innerHTML = cardHTML('A', 'CASE A', 'Online booking · no special requests', [['Special requests: none', D.A.shap[0][1]], ['Market segment', D.A.shap[1][1]], ['Guest country', D.A.shap[2][1]]]);
  $('cB').innerHTML = cardHTML('Bc', 'CASE B', 'Repeat guest · 3 requests · 2 past stays', [['Previous completed stays', D.B.shap[0][1]], ['Special requests: 3', D.B.shap[1][1]], ['Repeat guest', D.B.shap[2][1]]]);
})();
const mix = (a, b, p) => { const h = x => [1, 3, 5].map(i => parseInt(x.substr(i, 2), 16)); const A = h(a), Bc = h(b); return `rgb(${A.map((v, i) => Math.round(L(v, Bc[i], p))).join(',')})`; };
function setCard(id, risk, col, high) {
  $(id + 'n').textContent = Math.round(risk * 100) + '%'; css($(id + 'n'), { color: col });
  css($(id + 'f'), { width: (660 * risk).toFixed(1) + 'px', background: col });
  const k = $(id + 'k'); if (k._h !== high) {
    k._h = high; k.children[0].textContent = high ? 'High risk' : 'Low risk';
    k.children[1].textContent = high ? 'Confirm the booking, send a reminder.' : 'No special action needed.';
  }
  css(k, { borderLeft: `10px solid ${col}` }); css(k.children[0], { color: col });
}
function wipe(elm, t, tin, tout) {
  // reveal from the right edge leftwards; leave towards the right
  const pi = E.io3(P(t, tin, tin + .45)), po = E.io3(P(t, tout, tout + .45));
  const left = (1 - pi) * 100, right = 0, l2 = po * 100;
  css(elm, { clipPath: `inset(0 0 0 ${Math.max(left, l2).toFixed(2)}%)` });
  const line = $('wipeLine');
  if (pi > 0 && pi < 1) return (1 - pi) * 1920; if (po > 0 && po < 1) return po * 1920; return null;
}
let WIPEX = null;
function o2(t) {
  const on = t >= 33.6 && t < 38.85; show($('o2'), on); if (!on) return;
  const x = wipe($('o2'), t, 33.6, 38.4); if (x !== null) WIPEX = x;
  anim($('o2h'), t, 33.85, .07, .5);
  const pa = E.o3(P(t, 33.75, 34.25)), pb = E.o3(P(t, 33.95, 34.45));
  css($('cA'), { opacity: pa.toFixed(3), transform: `translateX(${((1 - pa) * -70).toFixed(1)}px)` });
  css($('cB'), { opacity: pb.toFixed(3), transform: `translateX(${((1 - pb) * 70).toFixed(1)}px)` });
  setCard('A', D.A.risk, '#6B1E2A', true);
  const m = E.io3(P(t, 34.6, 35.6));
  const rb = L(D.A.risk, D.B.risk, m);
  setCard('Bc', rb, mix('#6B1E2A', '#2F4A3A', C((m - .3) / .5)), rb >= D.meta.threshold);
  const ar = E.ob(P(t, 34.3, 34.7)); css($('arrow'), { opacity: C(P(t, 34.3, 34.5)).toFixed(3), transform: `scale(${(.4 + .6 * ar).toFixed(3)})` });
  [...$('Ar').children].forEach((r, i) => fadeUp(r, t, 35.5 + i * .15, .4, 1e9, .3, 16));
  [...$('Bcr').children].forEach((r, i) => fadeUp(r, t, 35.8 + i * .15, .4, 1e9, .3, 16));
}

/* ---------------------------------------------------------------- O3 batch board */
const COLS = [['Hotel', 130], ['Lead time', 420], ['Segment', 610], ['Deposit', 880], ['Country', 1100], ['Risk', 1270], ['Status', 1630]];
(function buildO3() {
  const pills = $('pills');
  const hi = D.batch.filter(r => r.status === 'HIGH').length, lo = D.batch.filter(r => r.status === 'low').length, inv = D.batch.filter(r => r.status === 'invalid').length;
  [[hi, 'high-risk', '#6B1E2A'], [lo, 'low-risk', '#2F4A3A'], [inv, 'invalid', '#8A7A66']].forEach(([n, l, c]) => { const s = document.createElement('span'); s.className = 'pill'; s.style.background = c; s.innerHTML = `<b class="n">${n}</b> ${l}`; s._n = n; pills.appendChild(s); });
  const th = $('thead'); COLS.forEach(([l, x]) => { const d = document.createElement('div'); d.className = 'th'; d.style.left = x + 'px'; d.style.top = '262px'; d.textContent = l; th.appendChild(d); });
  const tb = $('tbody'); const top = D.batch.filter(r => r.status !== 'invalid').slice(0, 5); const bad = D.batch.filter(r => r.status === 'invalid');
  const reason = r => r.issue.includes('guest') ? 'needs at least one guest' : 'price −10 € is out of range';
  let y = 300;
  const mk = (r, isBad) => {
    const d = document.createElement('div'); d.className = 'tr'; d.style.top = y + 'px'; d.style.left = '0px'; d.style.width = '1920px';
    const col = r.status === 'HIGH' ? '#6B1E2A' : r.status === 'low' ? '#2F4A3A' : '#8A7A66';
    d.innerHTML = `<div style="left:130px">${r.hotel}</div><div style="left:420px">${r.lead} days</div><div style="left:610px">${r.segment}</div><div style="left:880px">${r.deposit}</div><div style="left:1100px">${r.country}</div>` +
      (isBad ? `<div style="left:1270px;font-style:italic;color:#8A7A66">${reason(r)}</div>` : `<div class="rb" style="left:1270px;top:30px;height:14px;border-radius:7px;background:${col};width:0px"></div><div class="rv" style="left:1270px;font-weight:600;color:${col}">${pct(r.risk)}</div>`) +
      `<div style="left:1630px;top:16px"><span class="sc" style="background:${col}">${r.status === 'invalid' ? 'INVALID' : r.status === 'HIGH' ? 'HIGH' : 'LOW'}</span></div>`;
    d._r = r; d._bad = isBad; tb.appendChild(d); y += 72;
  };
  top.forEach(r => mk(r, false));
  const dv = document.createElement('div'); dv.className = 'tr'; dv.style.top = y + 'px'; dv.style.left = '0px'; dv.style.width = '1920px'; dv.style.height = '56px';
  dv.innerHTML = `<div style="left:0;right:0;width:1920px;text-align:center;top:10px;font:italic 500 29px CG;color:#8A7A66">· · ·  ${D.batch.filter(r => r.status === 'low').length - 3} more low-risk bookings  · · ·</div>`; tb.appendChild(dv); y += 56;
  bad.forEach(r => mk(r, true));
})();
function o3(t) {
  const on = t >= 50.4 && t < 55.65; show($('o3'), on); if (!on) return;
  const x = wipe($('o3'), t, 50.4, 55.2); if (x !== null) WIPEX = x;
  [...$('pills').children].forEach((s, i) => { fadeUp(s, t, 50.75 + i * .15, .4, 1e9, .3, 14); const n = Math.round(s._n * E.o3(P(t, 50.8 + i * .15, 51.4 + i * .15))); s.querySelector('.n').textContent = n; });
  [...$('thead').children].forEach(h => fadeUp(h, t, 50.85, .4, 1e9, .3, 8));
  [...$('tbody').children].forEach((d, i) => {
    const t0 = 51.05 + i * .15; const p = E.o3(P(t, t0, t0 + .4));
    css(d, { opacity: p.toFixed(3), transform: `translateX(${((1 - p) * 40).toFixed(1)}px)` });
    const rb = d.querySelector('.rb'), rv = d.querySelector('.rv');
    if (rb) { const w = 230 * d._r.risk * E.o3(P(t, t0 + .15, t0 + .65)); css(rb, { width: w.toFixed(1) + 'px' }); css(rv, { left: (1270 + w + 16).toFixed(1) + 'px' }); }
  });
}

/* ---------------------------------------------------------------- O4 metrics */
const MET = [['ROC-AUC', D.meta.metrics.test['ROC-AUC'], v => v.toFixed(3), 'how well it ranks risky bookings (1.0 = perfect)'],
  ['Recall', D.meta.metrics.test.Recall, v => Math.round(v * 100) + '%', 'of real cancellations caught'],
  ['Precision', D.meta.metrics.test.Precision, v => Math.round(v * 100) + '%', 'of alerts that were right'],
  ['Calibration error', D.meta.metrics.test_ece, v => v.toFixed(3), 'so “60%” really means about 60%']];
(function buildO4() {
  words($('o4h'), 'Tested once, on 17,446 bookings it never saw');
  const m = $('mcards');
  MET.forEach(([l, v, f, e], i) => { const d = document.createElement('div'); d.className = 'mcard'; d.style.left = (140 + i * 420) + 'px'; d.style.top = '300px'; d.innerHTML = `<div class="ml">${l.toUpperCase()}</div><div class="mn"></div><div class="me">${e}</div>`; d._v = v; d._f = f; m.appendChild(d); });
})();
function o4(t) {
  const on = t >= 56.4 && t < 60.45; show($('o4'), on); if (!on) return;
  const x = wipe($('o4'), t, 56.4, 60.0); if (x !== null) WIPEX = x;
  anim($('o4h'), t, 56.6, .05, .5);
  [...$('mcards').children].forEach((d, i) => {
    const t0 = 56.85 + i * .3, p = E.ob(P(t, t0, t0 + .55));
    css(d, { opacity: C(P(t, t0, t0 + .2)).toFixed(3), transform: `translateY(${((1 - p) * 70).toFixed(1)}px)` });
    d.children[1].textContent = d._f(d._v * E.o3(P(t, t0 + .1, t0 + .8)));
  });
}

/* ---------------------------------------------------------------- O5 statement + outro */
words($('o5a'), 'Decision support only.'); words($('o5b'), 'Never a reason to refuse a guest.');
$('ostars').innerHTML = [0, 1, 2, 3, 4].map(() => '<span class="w">★</span>').join(''); $('ostars')._w = [...$('ostars').children];
chars($('ottl'), 'Hotel Cancellation Risk Manager'); words($('osub'), 'Know which bookings are likely to cancel — and why.');
function o5(t) {
  const on = t >= 62.4 && t < 64.85; show($('o5'), on); if (!on) return;
  const x = wipe($('o5'), t, 62.4, 99); if (x !== null) WIPEX = x;
  anim($('o5a'), t, 62.65, .08, .5);
  css($('o5r'), { width: (420 * E.io3(P(t, 63.05, 63.5))) + 'px', transform: 'translateX(-50%)' });
  anim($('o5b'), t, 63.2, .06, .5);
}
function outro(t) {
  const on = t >= 64.8; show($('ou'), on); if (!on) return;
  drawRect($('ofr1'), t, 64.8, 65.6, 5552); drawRect($('ofr2'), t, 64.9, 65.75, 5440);
  $('ostars')._w.forEach((s, i) => { const t0 = 64.95 + i * .15, p = E.ob(P(t, t0, t0 + .4)); css(s, { opacity: C(P(t, t0, t0 + .15)).toFixed(3), transform: `scale(${(.3 + .7 * p).toFixed(3)})` }); });
  anim($('ottl'), t, 65.15, .016, .55, 1e9, .3, 50);
  css($('orule'), { width: (380 * E.io3(P(t, 65.85, 66.35))) + 'px', transform: 'translateX(-50%)' });
  anim($('osub'), t, 66.05, .05, .5);
  fadeUp($('ocode'), t, 66.9, .5); fadeUp($('ourl'), t, 67.4, .5); fadeUp($('ocred'), t, 67.9, .5);
  const settle = E.io3(P(t, 68.4, 71.6)); css($('ou'), { transform: `scale(${L(1, 1.025, settle).toFixed(4)})` });
}

/* ---------------------------------------------------------------- master */
function render(t) {
  WIPEX = null;
  s1(t); s2(t); page(t); o1(t); chips(t); o2(t); o3(t); o4(t); o5(t); outro(t);
  const wl = $('wipeLine'); show(wl, WIPEX !== null); if (WIPEX !== null) css(wl, { transform: `translateX(${(WIPEX - 2).toFixed(1)}px)` });
  css($('grain'), { transform: `translate(${(Math.floor(t * 30) * 37) % 40 - 20}px,${(Math.floor(t * 30) * 53) % 40 - 20}px)` });
  css($('fade'), { opacity: (E.io3(P(t, 71.35, 72.0))).toFixed(3) });
  // chip/caption hidden outside page scenes
}
window.render = render;
window.ready = (async () => {
  await document.fonts.ready;
  await Promise.all([...document.images].map(im => im.decode().catch(() => {})));
  ['PF', 'CG', 'JB'].forEach(f => document.fonts.load(`20px ${f}`));
  await document.fonts.ready;
  render(0);
  return true;
})();
