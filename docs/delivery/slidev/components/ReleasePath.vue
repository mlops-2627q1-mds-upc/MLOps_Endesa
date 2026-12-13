<template>
  <div class="release">
    <div class="handoff">
      <MediaIcon name="githubactions"/>
      <span>We start each release step. The checks run automatically.</span>
    </div>
    <div class="sequence">
      <section>
        <h2>Merge</h2>
        <p>One teammate<br/>approves the PR.</p>
        <div class="track"><i></i></div>
        <strong>CI must pass</strong>
        <p>Lint the code and<br/>run the tests.</p>
      </section>
      <section>
        <h2>Validate</h2>
        <p>Choose the commit<br/>and checkpoint.</p>
        <div class="track"><i></i></div>
        <strong>Release tests</strong>
        <p>118 data checks<br/>23 model cases</p>
      </section>
      <section>
        <h2>Publish</h2>
        <p>Select the successful<br/>validation run.</p>
        <div class="track"><i></i></div>
        <strong>Before the build</strong>
        <p>Verify the commit<br/>and archive hash.</p>
      </section>
      <section>
        <h2>Deploy</h2>
        <p>Choose an image<br/>by its digest.</p>
        <div class="track"><i></i></div>
        <strong>Test a forecast</strong>
        <p>Roll back if the<br/>check fails.</p>
      </section>
    </div>
    <div class="published">
      <span>43ffa8b</span><b>→</b>
      <span>RC1 and RC2 in private GHCR</span><b>→</b>
      <span>Both ran on Virtech</span>
    </div>
  </div>
</template>

<style scoped>
.release {
  position: absolute; inset: 134px var(--edge) 62px; display: flex;
  flex-direction: column; justify-content: space-between; letter-spacing: -.03em;
}
.handoff { display: flex; align-items: center; gap: 14px; font-size: 28px; color: #e7eaff; }
.handoff .tech-icon { width: 41px; height: 41px; }
.sequence { display: grid; grid-template-columns: repeat(4,1fr); margin-right: -32px; }
.release section { --accent: #85ecde; }
.release section:nth-child(2) { --accent: #9adeff; }
.release section:nth-child(3) { --accent: #d3baff; }
.release section:last-child { --accent: #ffcc9e; }
.release h2 { font-size: 41px; color: var(--accent); }
.release p { font-size: 25px; line-height: 1.28; margin-top: 12px; color: #eff1ff; }
.track { position: relative; height: 74px; }
.track i {
  position: absolute; left: 0; top: 24px; width: 26px; height: 26px;
  border: 6px solid var(--accent); background: #222553; border-radius: 50%;
  box-shadow: 0 0 0 8px #f0edff10; box-sizing: border-box;
}
section:not(:last-child) .track::before {
  content: ''; position: absolute; top: 35px; left: 38px; right: 24px; height: 4px;
  background: linear-gradient(90deg,var(--accent),#cedaff); border-radius: 3px;
}
section:not(:last-child) .track::after {
  content: ''; position: absolute; top: 28px; right: 24px;
  width: 18px; height: 18px; border-top: 4px solid #cedaff;
  border-right: 4px solid #cedaff; transform: rotate(45deg);
}
.release strong { font: 660 30px/1.1 var(--display); letter-spacing: -.036em; }
.published {
  display: flex; align-items: center; justify-content: space-between; padding: 18px 34px;
  border: 1.5px solid #c0c6ff59; border-radius: 24px; box-shadow: inset 0 1px 3px #ffffff40, 0 20px 46px #0e0a351f;
  background: linear-gradient(120deg,#96d9ff22,#a081ff29); font: 600 28px/1.2 var(--display);
}
.published b { font-size: 37px; color: #b7caff; }
</style>
