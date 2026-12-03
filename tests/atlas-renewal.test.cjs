const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const test = require('node:test');

const read = path => readFileSync(join(__dirname, '..', path), 'utf8');
const analyzer = read('tools/contract-analyzer/index.html');
const dealCheck = read('tools/deal-check/index.html');
const scripts = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(([, src]) => src);
const [engine, controller] = scripts(analyzer);
const [bridge] = scripts(dealCheck);

function block(source, start, end) {
  const startAt = source.indexOf(start);
  const endAt = source.indexOf(end, startAt + start.length);
  assert.ok(startAt >= 0 && endAt > startAt, 'Could not load the shipped browser function');
  return source.slice(startAt, endAt);
}

const sample = block(controller, 'var SAMPLE = ', 'var TOTAL_CHECKS');
const extract = block(controller, 'function extractInboundBridgeInputs(', 'function applyBridgeInputsToDom(');
const inputsFn = block(controller, 'function getDealInputs()', 'function resetResultsToIdle()');
const battery = block(controller, 'function runSelfCheckBattery()', '\n\n      updateTextStats();');
const evidence = block(controller, "function locateEvidenceSpan(", "function getEvidenceForKey(");
const atlasText = block(bridge, 'var ATLAS_SAMPLE_TEXT =', 'var textEl =');
const bridgeFn = block(bridge, 'function buildInboundBridgePayload(', 'function sendContractAcrossBridge(');
const context = vm.createContext({
  window: {},
  console: { assert: (condition, message) => assert.ok(condition, message) },
  inputAcvEl: null, inputDiscountEl: null, inputNetDaysEl: null, inputBillingEl: null,
  inputUpliftEl: { value: '' }, inputTermEl: null
});
vm.runInContext([engine, sample, extract, inputsFn, evidence, battery, atlasText, bridgeFn].join('\n'), context);

const A = context.window.ContractAnalyzer;
function run(text, inputs) {
  const checks = A.runChecks(text);
  const flags = A.computeFlags(text, checks);
  const ledger = A.computeLedgerAndIndicators(text, checks, flags, inputs);
  return { checks, flags, ledger, renewal: ledger.cells.L3_RenewalUplift };
}

test('both public URL variants ship identical files', () => {
  assert.equal(analyzer, read('tools/contract-analyzer/S6-P03d-contract-analyzer.html'));
  assert.equal(dealCheck, read('tools/deal-check/S6-P03a-deal-check.html'));
});
test('all built-in Analyzer checks pass with corrected figures', () => {
  vm.runInContext('runSelfCheckBattery()', context);
});
test('Atlas preset, Deal Check handoff, and returned result agree', () => {
  const { text, inputs, label } = A.PROJECT_ATLAS_PRESET;
  const inbound = vm.runInContext('buildInboundBridgePayload(ATLAS_SAMPLE_TEXT)', context);
  assert.equal(inbound.isFreeSample, true);
  assert.equal(inbound.text, text);
  const preset = run(text, inputs);
  const { ledger, checks, flags, renewal } = run(inbound.text, context.extractInboundBridgeInputs(inbound));
  assert.equal(ledger.totalLeak, preset.ledger.totalLeak);
  assert.equal(renewal.amount, 12000);
  assert.equal(ledger.totalLeak, 61202);
  assert.equal(ledger.truePocketRev, 178798);
  assert.equal(ledger.dealHealthScore, 39);
  assert.ok(A.assertLedgerTieOut(ledger));
  assert.ok(A.assertWindow3MesoTieOut(ledger, ledger.window3.mesos));
  const packet = A.buildCarryBackPacket(ledger, flags, checks, label);
  assert.equal(packet.totalLeak, 61202);
  assert.ok(packet.alternatives.every(r => r.rescued + r.residual === packet.totalLeak));
});

for (const [rate, expectedAmount, expectedRate] of [
  ['2.0%', 5000, '2.0%'],
  ['10%', 0, '10.0%'],
  ['0.50%', 6500, '0.5%'],
  ['.05%', 6950, '0.05%'],
  ['0%', 7000, '0.0%'],
  ['0.0 %', 7000, '0.0%'],
  ['0 %', 7000, '0.0%']
]) {
  test('renewal cap parses and displays ' + rate, () => {
    const text = 'At renewal, any price increase shall be capped at ' + rate + ' uplift per annum.';
    const { renewal } = run(text, { acv: 100000, upliftCapPct: 7 });
    assert.equal(renewal.amount, expectedAmount);
    assert.ok(renewal.source.includes('at ' + expectedRate), renewal.source);
  });
}

test('plain-English and manually entered zero rates still count as freezes', () => {
  assert.equal(run('There shall be no price increase at renewal.', { acv: 100000 }).renewal.amount, 7000);
  context.inputUpliftEl.value = '0';
  assert.equal(run('Fees are payable annually.', context.getDealInputs()).renewal.amount, 7000);
});
test('blank manual input is unknown, not zero', () => {
  context.inputUpliftEl.value = '';
  assert.equal(context.getDealInputs().upliftCapPct, null);
  assert.equal(run('Fees are payable annually.', context.getDealInputs()).renewal.amount, 0);
});
