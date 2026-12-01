// Run the actual v1.4 browser gate functions with a mocked DOM. No live browser claim.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname, "../runbook-a-tools/step1_tool_primary_source_gate.html"), "utf8");
const start = html.indexOf("function checkManifest(");
const stop = html.indexOf("function downloadFile(", start);
assert.ok(start >= 0 && stop > start);
const source = html.slice(start, stop);
function run(change = () => {}) {
  const m = {
    reviewer:"Fictional reviewer", opportunity_id:"OPP-1", scope_confirmed:true,
    playbook_shape:"combined", components:{
      b:{quote:"quote.pdf",pricing_spreadsheet:"pricing.xlsx"},
      c:{contract:"contract.pdf",order_form:"order.pdf"},
      e:{price_book:"prices.pdf",discount_rules:"discount.pdf"},
      f:{combined:"combined.pdf"}
    }
  };
  const state = {
    header:{oppId:"OPP-1"},
    artifacts:Array.from({length:6},(_,i)=>({key:"abcdef"[i],label:"Artifact "+(i+1),status:"Received",native:true,file:"item-"+i+".pdf"})),
    playbookProvenance:{evidenceType:"primary_export"},
    quarantine:{qPullFirst:true,qNoSummary:true,qLoggedClaims:true,qFirewall:true},
    qManifestReceipt:true
  };
  let receipts = new Set(Object.values(m.components).flatMap(x=>Object.values(x)));
  change(state,m,receipts);
  state.manifestJson = state.manifestJson === "" ? "" : JSON.stringify(m);
  state.manifestReceipt = [...receipts].join("\n");
  const elements = new Map();
  const ctx={collectState:()=>state,document:{getElementById(id){
    if(!elements.has(id)) elements.set(id,{innerHTML:"",textContent:"",className:""});
    return elements.get(id);
  }}};
  vm.runInNewContext(source,ctx,{timeout:1000});
  ctx.recalc();
  return elements.get("gateText").textContent;
}
const tests=[
  ["all components",()=>{},/^GREEN/],
  ["unchecked firewall",s=>s.quarantine.qFirewall=false,/^RED/],
  ["partial CRM",s=>{s.artifacts[0].status="Partial";s.artifacts[0].native=false;},/^RED/],
  ["named withheld policy",(s,m,r)=>{m.components.e.discount_rules=null;r.delete("discount.pdf");s.artifacts[4].status="PROPRIETARY-HELD";s.playbookProvenance.eSeparateLocation="Policy wiki";},/^YELLOW — PROCEED/],
  ["missing playbook despite flag",(s,m,r)=>{r.delete("combined.pdf");s.artifacts[5].status="PROPRIETARY-HELD";},/^RED/],
  ["screenshot not governing",(s,m,r)=>{m.components.f.combined="screen.png";r.add("screen.png");},/^RED/],
  ["one missing category",s=>{s.artifacts[3].status="Missing";s.artifacts[3].native=false;s.artifacts[3].file="";},/^YELLOW — CONDITIONAL HOLD/],
  ["multiple missing",(s,m,r)=>{r.delete("quote.pdf");r.delete("contract.pdf");},/^RED/],
  ["missing manifest",s=>s.manifestJson="",/^RED/],
  ["unconfirmed scope",(s,m)=>m.scope_confirmed=false,/^RED/],
  ["wrong opportunity",(s,m)=>m.opportunity_id="OTHER",/^RED/],
  ["receipt not attested",s=>s.qManifestReceipt=false,/^RED/],
  ["four playbooks one present",(s,m,r)=>{m.playbook_shape="per_product";m.products=["A","B","C","D"];m.components.f=Object.fromEntries(m.products.map(p=>["product:"+p,p+".pdf"]));r.add("A.pdf");},/^RED/],
  ["four playbooks all present",(s,m,r)=>{m.playbook_shape="per_product";m.products=["A","B","C","D"];m.components.f=Object.fromEntries(m.products.map(p=>["product:"+p,p+".pdf"]));m.products.forEach(p=>r.add(p+".pdf"));},/^GREEN/],
  ["missing discount rules",(s,m,r)=>r.delete("discount.pdf"),/^YELLOW — CONDITIONAL HOLD/],
  ["missing price book",(s,m,r)=>r.delete("prices.pdf"),/^YELLOW — CONDITIONAL HOLD/],
  ["cross-category double count",(s,m)=>m.components.f.combined="prices.pdf",/^RED/],
  ["stale proprietary flag",s=>{s.artifacts[5].status="PROPRIETARY-HELD";s.artifacts[5].native=false;s.playbookProvenance.evidenceType="proprietary_held";},/^GREEN/],
  ["confirmation supersedes marker",(s,m,r)=>{m.playbook_shape="separate";m.components.f={sales:"sales.pdf",confirmation:"CONFIRMED_NONE.eml"};r.add("sales.pdf");r.add("CONFIRMED_NONE.eml");s.artifacts[5].status="PROPRIETARY-HELD";s.playbookProvenance.evidenceType="proprietary_held";},/^GREEN/],
  ["confirmation without governing file",(s,m,r)=>{m.playbook_shape="separate";m.components.f={sales:"sales.pdf",confirmation:"CONFIRMED_NONE.eml"};r.add("CONFIRMED_NONE.eml");},/^RED/],
  ["four verified not yellow",(s,m,r)=>{s.artifacts[0].status="Missing";s.artifacts[0].file="";s.artifacts[3].status="Missing";s.artifacts[3].file="";},/^RED/],
  ["quarantine incomplete",s=>s.quarantine.qLoggedClaims=false,/^YELLOW — CONDITIONAL HOLD/]
];
tests.forEach(([name,change,expected])=>assert.match(run(change),expected,name));
console.log("PASS: "+tests.length+" actual gate-function verdict scenarios (mocked DOM)");
const snapStart=html.indexOf("function snapshotForReview(");
const snapEnd=html.indexOf("function loadJSON(",snapStart);
assert.ok(snapStart>=0 && snapEnd>snapStart);
const snapCtx={};
vm.runInNewContext(html.slice(snapStart,snapEnd),snapCtx);
const restored=snapCtx.snapshotForReview(JSON.stringify({manifestReceipt:"old.pdf",qManifestReceipt:true,quarantine:{qFirewall:true,qPullFirst:true}}));
assert.equal(restored.manifestReceipt,"old.pdf");
assert.equal(restored.qManifestReceipt,false);
assert.equal(restored.quarantine.qFirewall,false);
assert.equal(restored.quarantine.qPullFirst,true);
assert.throws(()=>snapCtx.snapshotForReview("null"));
assert.throws(()=>snapCtx.snapshotForReview("not-json"));
console.log("PASS: snapshot import invalidates old receipt and firewall attestations; invalid input rejected");

