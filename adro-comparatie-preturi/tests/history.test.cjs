const assert=require('node:assert/strict');const H=require('../history.js');
// Synthetic values only: do not embed negotiated purchase prices in Git.
const old={rows:{A:{fara:100,cu:121,um:'BUC'},B:{fara:20,cu:24.2,um:'SET'}}};
const current={rows:{A:{fara:125,cu:151.25},B:{fara:40,cu:48.4}},cota_tva:21};
let m=H.metrics({cod:'A',ded:242,ded_2610:200},current,old);
assert.equal(m.buy_delta,25);assert.equal(m.buy_growth,.25);assert(Math.abs(m.shelf_growth-.21)<1e-12);assert.equal(m.shelf_delta,42);assert(Math.abs(m.adaos-.6)<1e-12);
assert.equal(H.metrics({cod:'A',ded:242},current,old).shelf_growth,null);
assert.equal(H.metrics({cod:'A',ded:242,ded_prev:200},current,old).shelf_growth,null);
assert.equal(H.metrics({cod:'B'},current,old).buy_growth,null);
assert.equal(H.metrics({cod:'B',um:'SET'},current,old).buy_growth,1);
assert.equal(H.metrics({cod:'A'},{rows:{}},old).buy_growth,null);
assert.equal(H.metrics({cod:'A'},current,{rows:{A:{fara:0,cu:0}}}).buy_growth,null);
assert.equal(H.num('1.234,50'),1234.5);assert.equal(H.num('—'),null);
assert.throws(()=>H.importComparison([['Cod','Dedeman (lei)'],['A',242]]),/Achiziție/);
const imported=H.importComparison([['Cod','Dedeman (lei)','Achiziție Dedeman fără TVA','Achiziție cu TVA'],['A',242,125,151.25]]);
assert.equal(imported.data.rows[0].ded_2610,null);assert.equal(imported.ach.rows.A.fara,125);
assert.throws(()=>H.importComparison([['Cod','Dedeman (lei)','Achiziție Dedeman fără TVA'],['A',242,125],['a',200,100]]),/duplicat/);
console.log('OK: growth, missing retail history, units, zero baseline, number parsing and duplicate checks.');

const snapshot='<script>window.__ADRO_DATA__='+JSON.stringify({rows:[{cod:'A',ded:242,ded_2610:200}]})+';window.__ADRO_ACH__='+JSON.stringify(current)+';</script><script>const text="window.__ADRO_DATA__="+JSON.stringify(data);</script>';
assert.equal(H.importSnapshot(snapshot).data.rows[0].ded_2610,200);
assert.throws(()=>H.importSnapshot('<script>const text="window.__ADRO_DATA__="+JSON.stringify(data)</script>'),/nu conține/);
