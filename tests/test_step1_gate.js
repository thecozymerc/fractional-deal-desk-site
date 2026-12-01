// Runs the actual browser gate recalc() against representative states in Node.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname, "../runbook-a-tools/step1_tool_primary_source_gate.html"), "utf8");
const start = html.indexOf("function recalc() {");
const stop = html.indexOf("function downloadFile(", start);
assert.ok(start >= 0 && stop > start, "Find actual recalc() source in HTML");
const recalcSource = html.slice(start, stop);

function run(options = {}) {
  const state = {
    artifacts: Array.from({length:6}, (_, i) => ({
      label: "Artifact " + (i + 1),
      status:"Received", native:true, file:"item-" + (i + 1) + ".pdf",
    })),
    playbookProvenance: {evidenceType:"primary_export"},
    quarantine: {qPullFirst:true, qNoSummary:true, qLoggedClaims:true, qFirewall:true},
  };
  if (options.firewall === false) state.quarantine.qFirewall = false;
  if (options.corePartial) {state.artifacts[0].status = "Partial";state.artifacts[0].native = false;}
  if (options.proprietary) {
    state.artifacts[5].status = "PROPRIETARY-HELD";
    state.artifacts[5].native = false;
    state.playbookProvenance.evidenceType = "proprietary_held";
  }
  if (options.secondary) {
    state.artifacts[5].status = "SECONDARY-ONLY";
    state.artifacts[5].native = false;
    state.playbookProvenance.evidenceType = "secondary_phone";
  }
  if (options.oneMissing) {state.artifacts[3].status = "Missing";state.artifacts[3].native = false;state.artifacts[3].file = "";}
  if (options.missing) for (let i = 1; i < 6; i++) {state.artifacts[i].status = "Missing";state.artifacts[i].native = false;}
  const elements = new Map();
  const ctx = {collectState:() => state, document:{getElementById(id) {
    if(!elements.has(id)) elements.set(id, {innerHTML:"",textContent:"",className:""});
    return elements.get(id);
  }}};
  vm.runInNewContext(recalcSource, ctx, {timeout:1000});
  ctx.recalc();
  return elements.get("gateText").textContent;
}

const tests = [
  [{}, /^GREEN/],
  [{firewall:false}, /^RED/],
  [{corePartial:true}, /^RED/],
  [{proprietary:true}, /^YELLOW — PROCEED/],
  [{proprietary:true,firewall:false}, /^RED/],
  [{secondary:true}, /^YELLOW — CONDITIONAL HOLD/],
  [{oneMissing:true}, /^YELLOW — CONDITIONAL HOLD/],
  [{missing:true}, /^RED/],
];
tests.forEach(([state,expected],i) => {
  const result = run(state);
  assert.match(result,expected,"Scenario " + (i+1) + ": " + result);
});
console.log("PASS: " + tests.length + " actual browser gate verdict scenarios");
