// Prompt 1: asset cleanup with positioning + audience
/*CSS
#ttl{position:absolute;left:150px;top:100px;display:flex;gap:20px;align-items:center}
#files{position:absolute;left:150px;top:180px;display:flex;gap:16px}
#files .tag{font-size:26px;opacity:0}
#chat{position:absolute;left:150px;top:270px;width:1620px;height:600px}
#q{right:0;max-width:1520px;font-size:37px}
#q mark{background:var(--accent);color:#fff;padding:0 8px;border-radius:8px}
*/
/*HTML
<div id="ttl"><span class="claude">Claude</span><span class="lab">PROMPT 1 · CLEAN UP</span></div>
<div id="files"><span class="tag" id="f0">asset_details.csv</span><span class="tag" id="f1">combinations_report.csv</span></div>
<div id="chat"><div class="bub me" id="q"></div></div>
*/
const PQ = "Here are the asset performance results for this campaign. Our product positioning is: a simple CRM that small sales teams can start using in a day. Our target audience is: small sales teams who've outgrown spreadsheets. Recommend (1) which headlines to remove and why, (2) replacement headlines that match our positioning, (3) any description changes.";
window.SCENE = {
  dur: 21.8,
  tick(t) {
    show('ttl', t, 0.05); show('f0', t, 0.2); show('f1', t, 0.35);
    const q = document.getElementById('q'); show(q, t, 0.1, 0.3);
    typeInto(q, PQ, t, 0.15, 17.5);
    let h = q.innerHTML;
    if (t > R(70.3)) h = h.replace('a simple CRM that small sales teams can start using in a day', '<mark>a simple CRM that small sales teams can start using in a day</mark>');
    if (t > R(76.5)) h = h.replace("small sales teams who've outgrown spreadsheets", "<mark>small sales teams who've outgrown spreadsheets</mark>");
    q.innerHTML = h;
  },
};
