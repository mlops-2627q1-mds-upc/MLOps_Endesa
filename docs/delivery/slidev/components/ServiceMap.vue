<template>
  <div class="system">
    <svg viewBox="0 0 1152 462" aria-hidden="true">
      <g fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M253 97 H409 m-12 -9 12 9 -12 9 M409 154 H253 m12 -9 -12 9 12 9"/>
        <path d="M121 205 V330 m-9 -12 9 12 9 -12"/>
        <path d="M576 337 V265 m-9 12 9 -12 9 12"/>
        <path d="M744 125 H877 m-12 -9 12 9 -12 9"/>
        <path d="M1015 204 V234 Q1015 249 1000 249 H866 Q851 249 851 264 V389"/>
        <path d="M851 304 H885 m-12 -9 12 9 -12 9 M851 389 H885 m-12 -9 12 9 -12 9"/>
      </g>
    </svg>
    <div class="block replay">
      <svg width="54" height="46" viewBox="0 0 54 46" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <rect x="2" y="2" width="50" height="42" rx="9"/>
        <path d="M13 14 22 23 13 32 M28 32 h11"/>
      </svg>
      <h2>Replay client</h2>
    </div>
    <span class="history">512 readings</span>
    <span class="reply">48 steps</span>
    <span class="store">Save</span>
    <div class="block journal">
      <div><MediaIcon name="sqlite"/>SQLite</div>
      <p>Score when the<br/>readings arrive</p>
    </div>
    <div class="block runtime">
      <div class="host"><MediaIcon name="docker"/>Virtech · 1 vCPU</div>
      <div><MediaIcon name="fastapi"/>FastAPI</div>
      <div><MediaIcon name="pytorch"/>Chronos</div>
    </div>
    <span class="mount-label">Read only</span>
    <div class="block weights">
      <div><MediaIcon name="dvc"/>DVC checkpoint</div>
      <p>Weights and settings</p>
    </div>
    <span class="metrics">/metrics</span>
    <div class="block scrape"><MediaIcon name="prometheus"/><h2>Prometheus</h2></div>
    <div class="consumer graph"><MediaIcon name="grafana"/>Grafana</div>
    <div class="consumer alert">
      <svg width="41" height="41" viewBox="0 0 40 40" fill="none" stroke="#984716" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
        <path d="M17 7 V5 Q20 1 23 5 V7 Q30 8 30 20 L34 28 H6 L10 20 Q10 8 17 7 M16 33 Q20 39 24 33"/>
      </svg>
      Alertmanager
    </div>
  </div>
</template>

<style scoped>
.system {
  position: absolute; inset: 194px var(--edge) auto; height: 462px;
  color: #242d57; letter-spacing: -.035em;
}
.system > * { position: absolute; }
.system > svg { inset: 0; width: 100%; color: #4a5986; }
.system .block {
  border-radius: 30px; border: 2px solid #fff;
  background: linear-gradient(130deg,#ffffffed,#ebefffc9);
  box-shadow: inset 1px 1px 11px #ffffff94, 0 12px 26px #172d7112;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;
}
.system .block > div, .system .consumer {
  display: flex; align-items: center; gap: 12px;
  font: 650 31px/1.1 var(--display); letter-spacing: -.05em;
}
.system .tech-icon { width: 40px; height: 40px; }
.system h2 { font-size: 34px; }
.system .block p { text-align: center; line-height: 1.16; font-size: 24px; }
.system .replay, .system .scrape { top: 57px; height: 138px; }
.system .replay { width: 242px; color: #07576c; }
.system .scrape { right: 0; width: 266px; }
.system .scrape .tech-icon { width: 48px; height: 48px; }
.system .journal { width: 242px; height: 136px; top: 339px; gap: 7px; }
.system .weights { width: 316px; height: 118px; top: 346px; left: 418px; }
.system .runtime {
  top: 0; left: 418px; height: 255px; width: 316px; gap: 18px; color: white;
  background: linear-gradient(145deg,#172644,#2b2977 65%,#5746be);
  border: 1.5px solid #8387df; box-shadow: inset 2px 2px 16px #a0b0ff3b,0 16px 31px #2413852a;
}
.system .runtime > div { width: 228px; justify-content: flex-start; gap: 17px; font-size: 37px; }
.system .runtime .tech-icon { width: 46px; height: 46px; }
.system .runtime .host {
  font: 580 23px/1 var(--type); letter-spacing: -.04em; gap: 10px; white-space: nowrap;
  padding-bottom: 12px; border-bottom: 1px solid #aeb8ff64; color: #c4edff;
}
.system .consumer { left: 903px; height: 54px; }
.system .graph { top: 277px; }
.system .alert { top: 362px; }
.system > span { font-size: 23px; font-weight: 580; }
.history, .reply { left: 243px; width: 175px; text-align: center; }
.history { top: 51px; }
.reply { top: 166px; }
.store { left: 138px; top: 248px; }
.mount-label { left: 595px; top: 285px; }
.metrics { left: 734px; width: 152px; top: 79px; text-align: center; }
</style>
