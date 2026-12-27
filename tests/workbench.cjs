// Run against the literal data embedded by the Python builder.
const assert = require("node:assert/strict");
const {test} = require("node:test");
const data = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const R = require("../workbench/policy.js");
const defaults = R.initial(data);
const pick = (p={},choice="") => R.recommend(data,{...defaults,...p},choice);
const path = r => r.model+"/"+r.effort;
const custom = [
  {kind:"local",name:"Local",harness:"Local CLI",effort:"default"},
  {kind:"gateway",name:"Gemini 4 Neon",harness:"Other CLI",effort:"high"}
];

test("balanced tasks use deliberate defaults and preserve the underlying harness",()=>{
  const expected = {
    architecture:"claude-opus-5-6/high", implementation:"claude-sonnet-5-6/high",
    debug:"gpt-6.3-astra/high", review:"gemini-4-neon/high",
    long:"gpt-6.3-astra/high", reading:"gemini-4-neon/high"
  };
  for (const task of data.defaults.tasks) {
    const r = pick({task:task.id});
    assert.equal(path(r.preferred),expected[task.id]);
    assert.equal(r.preferred.harness,data.defaults.pool[r.preferred.model]);
    assert.notEqual(r.preferred.harness,r.alternate.harness);
    assert.ok(R.prompt(task).includes(task.prompt));
    for (const mode of ["quality","balanced"]) {
      assert.equal(path(pick({task:task.id,priority:mode}).preferred),task[mode][0]);
      assert.ok(task[mode].every(id=>r.available.some(v=>path(v)===id)));
    }
  }
  assert.equal(pick({task:"implementation"}).preferred.fallback,"默认回退");
  assert.equal(pick({task:"debug"}).preferred.fallback,null);
  assert.equal(pick({task:"review"}).preferred.harness,"Antigravity CLI");
});

test("all combinations of available tools, task and priority respect manual limits",()=>{
  const tools = R.tools(data);
  for (let mask=0;mask<2**tools.length;mask++) {
    const allowed=tools.filter((_,i)=>mask & (1<<i));
    for (const t of data.defaults.tasks) for (const priority of Object.keys(R.priorities)) {
      const r=pick({task:t.id,priority,tools:allowed,custom:[]});
      if (!allowed.length) { assert.equal(r.preferred,undefined); continue; }
      assert.ok(allowed.includes(r.preferred.harness));
      assert.notEqual(r.preferred.effort,"max");
      if (r.alternate) assert.ok(allowed.includes(r.alternate.harness));
      const prop = {speed:"time",cost:"cost"}[priority];
      if (prop) {
        const values = r.available.filter(v=>v.effort!=="max" && (v.effort!=="low" || t.balanced.includes(path(v))))
          .map(v=>v[prop]).filter(Number.isFinite);
        assert.equal(r.preferred[prop],Math.min(...values));
      }
    }
  }
  assert.equal(pick({models:[]}).preferred,undefined);
  assert.equal(pick({models:["gemini-4-neon"]}).preferred.model,"gemini-4-neon");
  const sparse=structuredClone(data);
  const fastest=pick({priority:"speed"}).preferred;
  sparse.evidence.rows.find(r=>R.key(r)===R.key(fastest)).time=null;
  assert.notEqual(R.key(R.recommend(sparse,{...defaults,priority:"speed"}).preferred),R.key(fastest));
});

test("explicit max and pins are scoped and unavailable pins do not override constraints",()=>{
  const max=pick().available.find(r=>r.model==="claude-opus-5-6" && r.effort==="max");
  assert.equal(pick({},R.key(max)).preferred,max);
  const pins={[R.context(defaults)]:R.key(max)};
  assert.equal(pick({pins}).preferred,max);
  assert.notEqual(pick({pins,priority:"speed"}).preferred,max);
  assert.notEqual(pick({pins,task:"review"}).preferred,max);
  assert.equal(pick({pins,tools:["Codex"]}).missingPin,true);
  assert.equal(pick({pins,tools:["Codex"]},R.key(max)).preferred.harness,"Codex");
  assert.equal(pick({pins,localOnly:true},R.key(max)).preferred,undefined);
  assert.equal(pick({custom,localOnly:true},R.key(max)).preferred.kind,"local");
  assert.equal(pick({custom,localOnly:true}).alternate,undefined);
});

test("unmeasured configurations never inherit benchmark evidence or pricing",()=>{
  for (const c of custom) {
    const r = pick({custom},R.key(R.customRow(c))).preferred;
    assert.equal(r.name,c.name);
    for (const k of ["score","time","components","cost","fallback"]) assert.equal(r[k],undefined);
  }
  assert.ok(!pick({custom,priority:"cost"}).preferred.kind);
  assert.deepEqual(R.validate({...defaults,custom},data),{...defaults,custom});
  for (const bad of [{task:"other"},{priority:"constructor"},{models:["toString"]},
    {custom:[...custom,...custom]},{custom:[{...custom[0],harness:"x|y"}]},
    {pins:{"debug|quality|local":R.key(pick().preferred)}}])
    assert.throws(()=>R.validate({...defaults,...bad},data));
});

test("backup validation separates bills, subscription deltas, fallback and missing values",()=>{
  const record={id:"one",at:"2026-12-27T00:00:00Z",task:"review",project:"test",model:"Model",
    harness:"CLI",effort:"high",actual:"",flag:"未标注",source:"AA",fallback:"unknown",
    mode:"subscription",window:"weekly",quota:0,api:null,result:"first",elapsed:30,human:null};
  assert.deepEqual(R.validateLog({...record,extra:"unused"}),record);
  assert.equal(R.validateLog({...record,mode:"api",quota:null,window:"",api:0}).api,0);
  for (const bad of [{window:""},{quota:-1},{quota:101},{elapsed:-1},{human:31},
    {mode:"api"},{fallback:"probably"},{api:0.22},{result:"x"},{mode:"local",quota:null}])
    assert.throws(()=>R.validateLog({...record,...bad}));
});
