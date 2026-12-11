// Asset details: performance ratings + combinations report
/*CSS
#ttl{position:absolute;left:110px;top:90px}
#path{position:absolute;left:110px;top:140px;display:flex;gap:14px;align-items:center;font-size:40px;font-weight:800}
#path span{opacity:0}
#ad{left:110px;top:240px;width:1100px;padding:26px 34px;opacity:0}
.ar{display:grid;grid-template-columns:2.6fr 1fr;align-items:center;height:82px;font-size:32px;font-weight:600;border-top:2px solid #eee;opacity:0}
.ar.hd{height:44px;font-size:20px;letter-spacing:.08em;color:#8a8a8a;font-weight:700;border-top:none;opacity:1}
.rt{justify-self:start;opacity:0}
.rt.low{background:var(--accent-soft);color:var(--accent)}
.rt.best{background:var(--ink);color:#fff}
#same{position:absolute;left:110px;top:760px;opacity:0}
#cmb{left:1290px;top:240px;width:520px;padding:26px 30px;opacity:0}
.cb{border:2px solid #e6e6e6;border-radius:14px;padding:14px 18px;margin-top:14px;font-size:24px;font-weight:600;line-height:1.4;opacity:0}
.cb b{color:#1a56c4}
*/
/*HTML
<div class="lab" id="ttl">NOVACRM · PERFORMANCE MAX</div>
<div id="path"><span id="p0">Asset group</span><span id="p1" style="color:#bbb">→</span><span id="p2" style="color:var(--accent)">View details</span></div>
<div class="card" id="ad">
 <div class="ar hd"><span>HEADLINE</span><span>PERFORMANCE</span></div>
 <div class="ar" id="r0"><span>Start Your Free Trial Today</span><span class="tag rt low" id="t0">Low</span></div>
 <div class="ar" id="r1"><span>First Month Free</span><span class="tag rt" id="t1">Good</span></div>
 <div class="ar" id="r2"><span>Simple CRM for Small Teams</span><span class="tag rt best" id="t2">Best</span></div>
 <div class="ar" id="r3"><span>Track Every Deal in One Place</span><span class="tag rt" id="t3">Good</span></div>
 <div class="ar" id="r4"><span>CRM Software</span><span class="tag rt low" id="t4">Low</span></div>
</div>
<div id="same"><span class="tag dark" style="font-size:30px;padding:12px 24px">compared with other headlines, not other ads</span></div>
<div class="card" id="cmb"><div class="lab">COMBINATIONS REPORT</div>
 <div class="cb" id="c0"><b>Simple CRM for Small Teams</b> · First Month Free<br>Set up your pipeline in a day.</div>
 <div class="cb" id="c1"><b>Track Every Deal in One Place</b> · CRM Software<br>Built for small sales teams.</div>
 <div class="cb" id="c2"><b>First Month Free</b> · Start Your Free Trial Today<br>No credit card needed.</div></div>
*/
window.SCENE = {
  dur: 20.3,
  tick(t) {
    show('ttl', t, 0.05);
    show('p0', t, R(44.0)); show('p1', t, R(45.4)); show('p2', t, R(45.7));
    show('ad', t, R(46.9), 0.4, 24);
    for (let i = 0; i < 5; i++) show('r' + i, t, R(47.2) + i * 0.15, 0.3, 10);
    const at = [50.9, 52.4, 52.9, 52.4, 50.9];
    for (let i = 0; i < 5; i++) popEl('t' + i, t, R(at[i]) + i * 0.08, 0.25);
    show('same', t, R(53.8));
    show('cmb', t, R(57.0), 0.4, 24);
    for (let i = 0; i < 3; i++) show('c' + i, t, R(59.2) + i * 0.4, 0.3, 10);
  },
};
