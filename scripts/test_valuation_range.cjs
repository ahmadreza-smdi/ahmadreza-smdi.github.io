const assert = require('node:assert/strict');
const {summarize} = require('../js/valuation-range-core.js');
// Three independently worked fictional examples: close, skewed, and even-count median.
let a = summarize([950000,1000000,1050000]);
assert.deepEqual([a.low,a.high,a.median,a.spread],[950000,1050000,1000000,10]);
assert.deepEqual(a.flagged,[false,false,false]);
let b = summarize([800000,1000000,1400000]);
assert.deepEqual([b.low,b.high,b.median,b.spread],[800000,1400000,1000000,60]);
assert.deepEqual(b.flagged,[true,false,true]);
let c = summarize([900000,1000000,1100000,1200000]);
assert.equal(c.median,1050000);assert.ok(Math.abs(c.spread-28.57142857142857)<1e-10);
assert.deepEqual(c.flagged,[true,false,false,true]);
// Boundary behavior: exactly ten percent is not "more than" ten percent.
assert.deepEqual(summarize([90,100,110]).flagged,[false,false,false]);
assert.deepEqual(summarize([90,100,110.01]).flagged,[false,false,true]);
assert.equal(summarize([200,200]).spread,0);
assert.equal(summarize([1e308,1e308]).median,1e308);
for(const x of [[],[1],[1,2,3,4,5,6],[0,10],[-1,10],[NaN,10],[Infinity,10],['10',20],[1e-300,2e-300,1e308]])assert.throws(()=>summarize(x));
console.log('PASS valuation range: three worked examples; even median, strict threshold, duplicates, finite/positive/count/overflow guards');

// Check the complete set of ways to add up to two copies, treating permutations alike.
const fs = require('node:fs');
const filename = require('node:path').resolve(__dirname, '../tools/valuation-repeats.csv');
const [header, ...records] = fs.readFileSync(filename, 'utf8').trimEnd().split('\n');
assert.equal(header,'extra_low,extra_middle,extra_high,entries,median_aed,spread_percent,flagged_entries,flagged_aed');
const distinct = new Set();
const base = [950000,1000000,1050000];
for (const record of records) {
 const [lo,mid,hi,size,median,spread,count,flag] = record.split(',').map(Number);
 assert.ok([lo,mid,hi].every(x=>Number.isInteger(x)&&x>=0)&&lo+mid+hi<=2);
 distinct.add([lo,mid,hi].join(','));
 const input = [lo,mid,hi].flatMap((q,i)=>Array(1+q).fill(base[i]));
 const result = summarize(input);
 const flagged = input.filter((v,i)=>result.flagged[i]);
 assert.deepEqual([input.length,result.median,Number(result.spread.toFixed(2)),flagged.length,flagged[0]||0],
                  [size,median,spread,count,flag]);
 assert.deepEqual(input.map(x=>Math.abs(x-median)*10>median),result.flagged);
}
assert.equal(distinct.size,10);
assert.equal(records.length,10);
assert.equal(summarize([950000,1000000,1050000,950000,950000]).median,950000);
assert.equal(summarize([950000,1000000,1050000,1050000,1050000]).flagged.some(Boolean),false);
console.log('PASS all ten repeat scenarios with an exact integer check of the review flag');
