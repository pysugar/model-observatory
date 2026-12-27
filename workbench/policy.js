// Task policy is independent of the observatory's benchmark and sweet-spot calculations.
const Routing = (() => {
  "use strict";
  const priorities = {balanced: "均衡", quality: "质量", speed: "速度", cost: "API 成本"};
  const modes = {subscription: "订阅", api: "API", local: "本地"};
  const grades = ["low", "medium", "high", "xhigh", "max"];
  const key = r => [r.harness, r.model, r.effort].join("|");
  const context = p => [p.task, p.priority, p.localOnly ? "local" : "all"].join("|");
  const unique = items => [...new Set(items)];
  const validNumber = n => Number.isFinite(n) && n >= 0;
  const text = (v, limit=120) => typeof v === "string" && v.length <= limit && !/[\x00-\x1f]/.test(v);
  const object = v => v && typeof v === "object" && !Array.isArray(v);
  const own = (obj,k) => typeof k === "string" && Object.hasOwn(obj,k);
  const tools = data => unique(Object.values(data.defaults.pool));
  function initial(data) {
    const {defaults:d} = data;
    return {task:d.task, priority:d.priority, tools:tools(data), models:Object.keys(d.pool),
            custom:[], pins:{}, localOnly:false, theme:"auto"};
  }
  function validate(p, data) {
    const invalid = () => { throw new Error("偏好格式不正确，或包含当前版本没有的配置"); };
    if (!object(p) || !data.defaults.tasks.some(t => t.id === p.task) || !own(priorities,p.priority)
        || !["auto","light","dark"].includes(p.theme) || typeof p.localOnly !== "boolean"
        || !Array.isArray(p.tools) || !p.tools.every(t=>tools(data).includes(t))
        || !Array.isArray(p.models) || !p.models.every(m=>own(data.defaults.pool,m))
        || !Array.isArray(p.custom) || p.custom.length > 32 || !object(p.pins)) invalid();
    const custom = p.custom.map(c => {
      if (!object(c) || !text(c.name,50) || !c.name.trim() || !text(c.harness,40) || !c.harness.trim()
          || !["gateway","local"].includes(c.kind) || ![...grades,"default"].includes(c.effort)
          || [c.harness,c.name].some(v=>v.includes("|"))) invalid();
      return {name:c.name, harness:c.harness, effort:c.effort, kind:c.kind};
    });
    const rows = choices(data,custom);
    const ids = new Set(rows.map(key));
    if (ids.size !== rows.length) invalid();
    const pins = {};
    for (const [slot,id] of Object.entries(p.pins)) {
      const [task, priority, scope, ...rest] = slot.split("|");
      if (rest.length || !data.defaults.tasks.some(t=>t.id === task) || !own(priorities,priority)
          || !["local","all"].includes(scope) || !ids.has(id)
          || (scope==="local" && !rows.some(r=>key(r)===id && r.kind==="local"))) invalid();
      pins[slot]=id;
    }
    return {task:p.task, priority:p.priority, theme:p.theme, localOnly:p.localOnly,
            tools:unique(p.tools), models:unique(p.models), custom, pins};
  }
  function customRow(c) {
    return {...c, model:"custom:"+c.kind+":"+c.name};
  }
  function choices(data, custom) {
    const measured = data.evidence.rows.filter(r=>data.defaults.pool[r.model]===r.harness);
    return [...measured,...custom.map(customRow)];
  }
  function recommend(data, p, override) {
    const task = data.defaults.tasks.find(t=>t.id===p.task);
    const available = choices(data,p.custom).filter(r=>p.localOnly ? r.kind==="local"
      : r.kind || (p.models.includes(r.model) && p.tools.includes(r.harness)));
    const order = task[p.priority==="quality" ? "quality" : "balanced"];
    const path = r=>r.model+"/"+r.effort;
    const rank = r=>order.includes(path(r)) ? order.indexOf(path(r)) : order.length;
    const costKey = {cost:"cost",speed:"time"}[p.priority];
    // Limit automatic routing to viable starting levels. Max is an explicit override only.
    const ranked = available.filter(r=>!r.kind && r.effort!=="max"
      && (r.effort!=="low" || order.includes(path(r))) && (!costKey || validNumber(r[costKey])));
    const byTask = (a,b)=>rank(a)-rank(b)
      || Number(b.effort==="high")-Number(a.effort==="high") || b.score-a.score;
    ranked.sort((a,b)=>(costKey && a[costKey]-b[costKey]) || byTask(a,b));
    const pin = p.pins[context(p)];
    const fixed = available.find(r=>key(r)===pin);
    const manual = available.find(r=>key(r)===override);
    const preferred = manual || fixed || ranked[0] || available.find(r=>r.kind && r.effort!=="max");
    const others = preferred ? [...ranked,...available.filter(r=>r.kind && r.effort!=="max")]
      .filter(r=>key(r)!==key(preferred)) : [];
    const alternate = others.find(r=>r.harness!==preferred.harness) || others[0];
    const reason = manual ? "临时改选" : fixed ? "个人首选" : !preferred ? "暂无推荐"
      : preferred.kind ? "自定义配置" : costKey ? (costKey==="cost" ? "基准费用优先" : "基准耗时优先")
      : rank(preferred)<order.length ? "任务预设" : "可用备选";
    return {task, available, preferred, alternate, reason, pinned:!!fixed, missingPin:!!pin && !fixed};
  }
  function prompt(task) {
    return ["任务 · "+task.label, "目标与验收条件：[填写]", "范围与不可改动项：[填写]",
      task.prompt, "请给出实际验证结果，说明未覆盖的风险与下一步。"].join("\n");
  }
  function validateLog(r) {
    const nullable = n=>n===null || validNumber(n);
    if (!object(r) || !text(r.id,80) || !r.id || !text(r.at,40) || !Number.isFinite(Date.parse(r.at))
        || !text(r.task) || !text(r.project,80) || !text(r.model) || !text(r.harness)
        || !text(r.effort,30) || !text(r.actual) || !text(r.flag) || !text(r.source)
        || !["unknown","yes","no"].includes(r.fallback) || !own(modes,r.mode)
        || !["first","retry","failed","blocked"].includes(r.result)
        || ![r.elapsed,r.human,r.api,r.quota].every(nullable)
        || (r.mode!=="api" && r.api!==null) || (r.mode!=="subscription" && r.quota!==null)
        || !text(r.window,40) || (r.mode!=="subscription" && r.window!=="")
        || (r.quota!==null && (r.quota>100 || !r.window.trim()))
        || (r.elapsed!==null && r.human!==null && r.human>r.elapsed))
      throw new Error("记录无效。请检查时间、计费方式及额度窗口");
    return Object.fromEntries(["id","at","task","project","model","harness","effort","actual","flag","source",
      "fallback","mode","result","elapsed","human","api","quota","window"].map(k=>[k,r[k]]));
  }
  return {priorities,modes,grades,key,context,tools,initial,validate,customRow,choices,recommend,prompt,validateLog};
})();
if (typeof module !== "undefined" && module.exports) module.exports=Routing;
