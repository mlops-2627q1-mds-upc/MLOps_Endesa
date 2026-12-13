<template>
  <div class="api-checks">
    <section class="pair">
      <h2>POST /forecast</h2>
      <div class="request">
        <div><b>512</b> readings</div><span aria-hidden="true">→</span>
        <div><b>200</b> 48 steps</div>
      </div>
      <div class="request short">
        <div><b>511</b> readings</div><span aria-hidden="true">→</span>
        <div><b>422</b> Too short</div>
      </div>
    </section>
    <section class="suite">
      <h2><MediaIcon name="pytest"/>97 API tests passed locally</h2>
      <div><span>Unknown state</span><b>422</b></div>
      <div><span>Missing weights</span><b>Startup stops</b></div>
      <div><span>Invalid model output</span><b>500</b></div>
      <div><span>Inference error</span><b>503</b></div>
      <div class="probe">
        <strong>Process running, model unavailable</strong>
        <span>/health <b>200</b></span><span>/ready <b>503</b></span>
      </div>
    </section>
  </div>
</template>

<style scoped>
.api-checks {
  position: absolute; inset: 194px var(--edge) 58px; display: grid;
  grid-template-columns: 474px 1fr; gap: 65px; align-items: center; letter-spacing: -.035em;
}
.api-checks h2 { font-size: 37px; }
.request {
  padding: 28px 0; display: grid; grid-template-columns: 1fr 100px 1fr;
  align-items: center; text-align: center; color: #243357;
}
.request + .request { border-top: 1.5px solid #b6c4df; }
.request span { color: #666fa0; font-size: 60px; line-height: 1; transform: translateY(-18px); }
.request b { display: block; font: 610 79px/1.1 var(--display); letter-spacing: -.08em; color: #171f42; }
.request div:last-child { color: #03635e; font-weight: 580; }
.request div:last-child b { color: inherit; }
.short div:last-child { color: #a44213; }
.suite {
  padding: 24px 36px 26px; border: 2px solid white; border-radius: 32px;
  background: linear-gradient(115deg,#ffffffed,#f2f4ffce); box-shadow: 0 15px 40px #272c7215;
}
.suite h2 { font-size: 34px; display: flex; align-items: center; gap: 16px; padding-bottom: 15px; }
.suite .tech-icon { width: 47px; height: 47px; }
.suite > div { display: flex; align-items: center; justify-content: space-between; padding: 9px 0; border-top: 1px solid #c9cde3; }
.suite b { color: #5836bf; }
.suite .probe { padding: 17px 0 0; flex-wrap: wrap; justify-content: flex-start; column-gap: 55px; row-gap: 7px; }
.probe strong { width: 100%; }
.probe span b { color: #006963; margin-left: 9px; }
.probe span:last-child b { color: #a44213; }
</style>
