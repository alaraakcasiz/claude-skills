// Standard scene runner. Page defines window.SCENE = { dur, build(): markup into #stage, tick(t, D) }.
(function () {
  const S = window.SCENE;
  window.DURATION = S.dur;
  window.setDuration = (d) => { window.DURATION = d; };
  if (S.build) document.getElementById('art').innerHTML = S.build();
  prepDraw();
  window.draw = (t) => {
    const D = window.DURATION;
    applyDraw(t); applyPops(t); edgeFade(t, D);
    if (S.tick) S.tick(t, D);
    // slow breathing drift so held frames never look frozen
    document.getElementById('stage').style.transform = `translateY(${Math.sin(t * 0.7) * 3}px)`;
  };
})();
