const assert = require("assert");
const { runOPT } = require("./opt");
const { getStats } = require("./stats");

// Test 1: shared test case (3 frames)
const sample = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2];
const steps = runOPT(sample, 3);
const stats = getStats(steps);

assert.strictEqual(steps.length, 13);
assert.strictEqual(stats.hits + stats.faults, sample.length);
assert.strictEqual(stats.hits, 6);
assert.strictEqual(stats.faults, 7);
assert.strictEqual(stats.hitRate, 46.15);
assert.strictEqual(stats.faultRate, 53.85);

const victims = steps.map((s) => s.victim);
assert.deepStrictEqual(victims, [null, null, null, 7, null, 1, null, 0, null, null, 4, null, null]);

// Test 2: 1 frame with [0, 1] -> step 1 victim is null, step 2 evicts 0
const oneFrame = runOPT([0, 1], 1);
assert.strictEqual(oneFrame[0].victim, null);
assert.strictEqual(oneFrame[1].victim, 0);

// Test 3: tie case (no page used again) -> pick first frame
const tieCase = runOPT([1, 2, 3, 4], 3);
assert.strictEqual(tieCase[3].slot, 0);
assert.strictEqual(tieCase[3].victim, 1);

// Test 4: hit should have victim = null
const hitCase = runOPT([2, 2, 2], 3);
assert.strictEqual(hitCase[1].hit, true);
assert.strictEqual(hitCase[1].victim, null);

console.log("All OPT tests passed!");
console.log("Sample:", sample.join(" "), "| Frames: 3");
console.log("Hits:", stats.hits, `(${stats.hitRate}%)`);
console.log("Faults:", stats.faults, `(${stats.faultRate}%)`);
console.log("Victims:", victims);