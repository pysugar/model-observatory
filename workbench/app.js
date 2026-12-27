(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const data = JSON.parse($("workbench-data").textContent);
  const {defaults, evidence} = data;
  const prefKey = "model-workbench.prefs.v1";
  const resultLabels = {first:"首次通过", retry:"重试通过", failed:"未通过", blocked:"环境阻塞"};
  const actualFallback = {yes:"是", no:"否", unknown:"未知"};
  const origin = r => r.kind ? (r.kind === "local" ? "本地部署" : "自定义网关") : evidence.bench;
  const flag = r => r.kind ? "无评测" : r.fallback || "未标注";
  const title = r => r.name + " · " + r.effort + " / " + r.harness;
  const label = id => defaults.tasks.find(t=>t.id===id)?.label || id;
  const fmt = (v, n=2) => Number.isFinite(v) ? v.toFixed(n) : "—";
  const elem = (tag, cls="", value="") => {
    const el = document.createElement(tag);
    el.className = cls;
    el.textContent = value;
    return el;
  };
  function action(text, cls, click) {
    const el = elem("button", cls, text);
    el.addEventListener("click", click);
    return el;
  }
  function notify(message) {
    $("toast").textContent = message;
    $("toast").hidden = false;
    clearTimeout(notify.timer);
    notify.timer = setTimeout(()=>$("toast").hidden = true, 3000);
  }
  function warn(message) {
    if (!$("warning").textContent.includes(message)) $("warning").append(message + " ");
    $("warning").hidden = false;
    $("storage").textContent = "存储受限";
  }
  let prefs = Routing.initial(data);
  let override = "";
  let decision;
  let logs = [];
  let db;
  try {
    const raw = localStorage.getItem(prefKey);
    if (raw) prefs = Routing.validate(JSON.parse(raw), data);
  } catch {
    warn("无法读取偏好，已使用默认设置。");
  }
  function persist() {
    try { localStorage.setItem(prefKey, JSON.stringify(prefs)); }
    catch { warn("偏好无法保存到浏览器，请在关闭页面前导出。"); }
  }
  function change(values, updateSettings=false) {
    prefs = {...prefs, ...values};
    override = "";
    persist();
    renderPick();
    if (updateSettings) renderSettings();
  }
  function show(id) {
    for (const item of ["pick","history","settings"]) $(item).hidden = item !== id;
    for (const b of document.querySelectorAll("nav button")) {
      if (b.dataset.view===id) b.setAttribute("aria-current","page");
      else b.removeAttribute("aria-current");
    }
    if (id==="settings") renderSettings();
    if (id==="history") renderHistory();
  }
  document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>show(b.dataset.view));
  $("snapshot").textContent = evidence.bench + "  ·  " + evidence.checkedAt;
  for (const [name,url] of [["原始榜单",evidence.url],["评测方法",evidence.methodologyUrl]]) {
    if (!url.startsWith("https://artificialanalysis.ai/")) continue;
    const a = elem("a","link",name+" ↗");
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    $("source-links").append(a);
  }
  const icons = {
    architecture:"M4 4h6v6H4zM14 14h6v6h-6zM10 7h7v7M4 14v6h6",
    implementation:"m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16",
    debug:"M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6M7 10h6m-3-3v6",
    review:"M14 3H5v18h14V8zM14 3v5h5M8 14l3 3 5-6",
    long:"M20 8a9 9 0 1 0 1 7M20 3v5h-5M12 7v5l3 2",
    reading:"M12 6q-5-3-10-1v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"
  };
  const ns = "http://www.w3.org/2000/svg";
  $("filter").add(new Option("全部任务",""));
  for (const t of defaults.tasks) {
    const b = action("","task",()=>change({task:t.id}));
    b.dataset.task = t.id;
    const svg = document.createElementNS(ns,"svg");
    svg.setAttribute("viewBox","0 0 24 24");
    svg.setAttribute("aria-hidden","true");
    const path = document.createElementNS(ns,"path");
    path.setAttribute("d",icons[t.id]);
    svg.append(path);
    const box = elem("span","",t.label);
    box.append(elem("small","",t.detail));
    b.append(svg,box);
    $("tasks").append(b);
    $("filter").add(new Option(t.label,t.id));
  }
  for (const [id,name] of Object.entries(Routing.priorities)) {
    const b = action(name,"",()=>change({priority:id}));
    b.dataset.priority = id;
    $("priorities").append(b);
  }
  function check(container, field, value, name, detail) {
    const el = elem("label","choice");
    const input = elem("input");
    input.type = "checkbox";
    input.value = value;
    input.checked = prefs[field].includes(value);
    input.onchange = ()=>change({[field]:input.checked ? [...prefs[field],value] : prefs[field].filter(v=>v!==value)});
    el.append(input,elem("span","",name),elem("small","",detail));
    container.append(el);
  }
  for (const tool of Routing.tools(data)) {
    check($("tools"),"tools",tool,tool,{"Antigravity CLI":"Gemini","Codex":"OpenAI","Claude Code":"Claude"}[tool]);
  }
  $("local").onchange = ()=>change({localOnly:$("local").checked});
  function valueRow(items) {
    const grid = elem("div","values");
    for (const [label, val] of items) {
      const cell = elem("div");
      cell.append(elem("small","",label),elem("strong","",val));
      grid.append(cell);
    }
    return grid;
  }
  function scores(row) {
    const box = elem("div","scores");
    box.append(valueRow([["AA 总分",fmt(row.score)],["估计 API 费用",row.cost==null ? "—" : "$"+fmt(row.cost)],
      ["代理耗时（分）",fmt(row.time==null ? null : row.time/60,1)]]));
    const bars = elem("div","bars");
    for (const [name,id] of [["补丁","FrontierCode 2.0"],["终端","Terminal-Bench v4"],["仓库问答","SWE-Atlas-QnA"]]) {
      const v = row.components[id];
      const line = elem("div","barline");
      line.title = id;
      const track = elem("span","track");
      const fill = elem("span");
      fill.style.width = (Number.isFinite(v) ? Math.min(100,Math.max(v,0)) : 0) + "%";
      track.append(fill);
      line.append(elem("span","",name),track,elem("b","",fmt(v)));
      bars.append(line);
    }
    box.append(bars);
    return box;
  }
  function renderPick() {
    document.documentElement.dataset.theme = prefs.theme;
    document.querySelectorAll("[data-task]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.task===prefs.task));
    document.querySelectorAll("[data-priority]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.priority===prefs.priority));
    $("local").checked = prefs.localOnly;
    for (const input of $("tools").querySelectorAll("input")) {
      input.checked = prefs.tools.includes(input.value);
      input.disabled = prefs.localOnly;
    }
    decision = Routing.recommend(data,prefs,override);
    const {preferred:r, alternate, reason, available, task, missingPin} = decision;
    if ($("prompt").dataset.task!==task.id) {
      $("prompt").value = Routing.prompt(task);
      $("prompt").dataset.task = task.id;
    }
    const out = $("recommendation");
    const strategy = $("strategy");
    out.replaceChildren();
    strategy.replaceChildren();
    strategy.hidden = !r;
    $("copy").disabled = $("log").disabled = $("pin").disabled = !r;
    $("override-controls").hidden = !available.length;
    $("override").replaceChildren(new Option("按当前偏好推荐",""));
    for (const opt of available) {
      $("override").add(new Option(title(opt)+(opt.kind ? " · "+origin(opt) : ""),Routing.key(opt)));
    }
    $("override").value = override;
    const fixed = r && prefs.pins[Routing.context(prefs)]===Routing.key(r);
    $("pin").textContent = fixed ? "取消首选" : "设为首选";
    $("pin-hint").textContent = missingPin ? "原首选不可用，已保留设置。" :
      "首选仅用于"+task.label+" · "+Routing.priorities[prefs.priority]+(prefs.localOnly ? " · 仅本地" : " · 常规范围");
    if (!r) {
      out.append(elem("h2","","暂无可用推荐"),elem("p","",available.length ? "仅剩手动档位，请在下方改选。" :
        prefs.localOnly ? "仅限本地已开启，请先添加本地模型。" : "请启用工具，或在偏好中添加可用模型。"),
        action("打开个人偏好 ↗","link",()=>show("settings")));
      return;
    }
    const hero = elem("div","hero");
    const eyebrow = elem("div","between");
    eyebrow.append(elem("span","eyebrow","推荐配置  /  "+task.label),elem("span","tag",reason));
    const heading = elem("h2","",r.name);
    heading.append(elem("span","effort",r.effort));
    hero.append(eyebrow,heading,elem("div","runner",r.harness+"   ·   "+(r.kind ? origin(r) : "回退标记 "+flag(r))));
    out.append(hero);
    if (r.kind) out.append(elem("p","note","此配置没有同工具的实测数据。档位与支持范围以本机环境为准。"));
    else {
      out.append(scores(r),elem("p","caption","每项任务的基准估计，仅供比较。API 费用不能换算成订阅额度。"));
      const next = available.find(v=>v.model===r.model && v.harness===r.harness &&
        v.effort===Routing.grades[Routing.grades.indexOf(r.effort)+1]);
      const lower = available.find(v=>v.model===r.model && v.harness===r.harness && v.effort==="xhigh");
      const [a,b] = r.effort==="max" ? [lower,r] : [r,next];
      if (a && b && [a.score,b.score,a.cost,b.cost,a.time,b.time].every(Number.isFinite)) {
        const delta = (n,unit,d=2)=>(n>=0?"+":"−")+fmt(Math.abs(n),d)+unit;
        out.append(elem("div","compare",a.effort+" → "+b.effort+"　"+delta(b.score-a.score," 分")+
          "　"+delta(b.cost-a.cost," 美元")+"　"+delta((b.time-a.time)/60," 分钟",1)));
      }
    }
    if (r.effort==="max") {
      out.append(elem("p","note","仅在已有失败样例、可验证的新方案和足够预算时试一次 max。没有新证据就停。"));
    }
    if (alternate) {
      const line = elem("div","between alt");
      const alt = elem("div");
      alt.append(elem("small","","备选配置"),elem("strong","",title(alternate)));
      line.append(alt,action("切换","plain",()=>{ override=Routing.key(alternate); renderPick(); }));
      strategy.append(line);
    }
    strategy.append(elem("h3","","何时调整档位"),elem("p","",task.escalate),elem("h3","","何时换任务或工具"),elem("p","",task.switchTo));
    if (r.kind || !task.balanced.concat(task.quality).includes(r.model+"/"+r.effort))
      strategy.append(elem("p","caption","以上为任务预设建议。手动配置或替补的可用档位可能不同。"));
  }
  $("override").onchange = ()=>{ override=$("override").value; renderPick(); };
  $("pin").onclick = ()=>{
    const slot=Routing.context(prefs);
    const id=Routing.key(decision.preferred);
    if (prefs.pins[slot]===id) delete prefs.pins[slot];
    else prefs.pins[slot]=id;
    change({});
  };
  $("copy").onclick = async ()=>{
    try { await navigator.clipboard.writeText($("prompt").value); notify("已复制任务提示词"); }
    catch { $("prompt-details").open=true; $("prompt").select(); notify("请手动复制已选中的提示词"); }
  };

  function removable(list, name, detail, remove) {
    const item = elem("div","between item");
    const box = elem("div","",name);
    box.append(elem("small","",detail));
    item.append(box,action("移除","link",remove));
    list.append(item);
  }
  for (const key of ["default",...Routing.grades]) $("custom-effort").add(new Option(key,key));
  function renderSettings() {
    $("theme").value = prefs.theme;
    $("pool").replaceChildren();
    const rows = Routing.choices(data,prefs.custom);
    for (const [id,tool] of Object.entries(defaults.pool)) {
      check($("pool"),"models",id,rows.find(r=>r.model===id).name,tool);
    }
    $("custom-list").replaceChildren();
    for (const r of rows.filter(r=>r.kind)) {
      removable($("custom-list"),title(r),origin(r),()=>{
        const pins = Object.fromEntries(Object.entries(prefs.pins).filter(([,id])=>id!==Routing.key(r)));
        change({pins,custom:prefs.custom.filter(c=>Routing.key(Routing.customRow(c))!==Routing.key(r))},true);
      });
    }
    $("pins").replaceChildren();
    if (!Object.keys(prefs.pins).length) $("pins").append(elem("p","caption","在任务选型页将常用档位设为首选。"));
    for (const [slot,id] of Object.entries(prefs.pins)) {
      const [task,priority,scope] = slot.split("|");
      removable($("pins"),title(rows.find(r=>Routing.key(r)===id)),
        [label(task),Routing.priorities[priority],scope==="local"?"仅本地":"常规范围"].join(" · "),
        ()=>{ delete prefs.pins[slot]; change({},true); });
    }
  }
  $("theme").onchange = ()=>change({theme:$("theme").value});
  $("add").onclick = ()=>{
    const item={kind:$("kind").value, name:$("custom-name").value.trim(),
      harness:$("custom-tool").value.trim(), effort:$("custom-effort").value};
    try {
      change(Routing.validate({...prefs,custom:[...prefs.custom,item]},data),true);
      $("custom-name").value="";
      notify("配置已添加，可在临时改选中选择");
    } catch { notify("请检查名称与运行工具。配置不能重复或包含 |，最多 32 项。"); }
  };
  $("reset").onclick = ()=>{
    if (confirm("恢复全部默认偏好？会移除自定义配置，保留工程记录。")) change(Routing.initial(data),true);
  };

  // Keep the log database separate from preferences. Never treat a failed transaction as durable.
  function storageError() {
    db?.close();
    db = null;
    warn("工程记录存储不可用，当前修改仅在本页有效，请先导出备份。");
  }
  function openDatabase() {
    return new Promise((resolve,reject)=>{
      const req = indexedDB.open("model-workbench",1);
      req.onupgradeneeded = ()=>req.result.createObjectStore("records",{keyPath:"id"});
      req.onerror = ()=>reject(req.error);
      req.onblocked = ()=>warn("工程记录正在等待其他窗口关闭。");
      req.onsuccess = ()=>{
        db = req.result;
        db.onversionchange = storageError;
        const tx = db.transaction("records");
        const read = tx.objectStore("records").getAll();
        tx.oncomplete = ()=>{
          try { logs=read.result.map(Routing.validateLog); resolve(); }
          catch (error) { reject(error); }
        };
        tx.onabort = ()=>reject(tx.error);
      };
    });
  }
  const ready = openDatabase().catch(storageError).then(renderHistory);
  async function updateLogs(additions, removeId) {
    await ready;
    const merge = current =>{
      const map = new Map(current.map(r=>[r.id,r]));
      if (removeId) map.delete(removeId);
      for (const r of additions) if (!map.has(r.id)) map.set(r.id,r);
      return [...map.values()];
    };
    if (db) {
      try {
        logs = await new Promise((resolve,reject)=>{
          const tx = db.transaction("records","readwrite");
          const store = tx.objectStore("records");
          const all = store.getAll();
          let next;
          all.onsuccess = ()=>{
            next = merge(all.result);
            const existing = new Set(all.result.map(r=>r.id));
            if (removeId) store.delete(removeId);
            for (const r of next) if (!existing.has(r.id)) store.add(r);
          };
          tx.oncomplete = ()=>resolve(next);
          tx.onabort = ()=>reject(tx.error);
        });
      } catch { storageError(); logs=merge(logs); }
    } else logs=merge(logs);
    renderHistory();
  }
  function billFields() {
    const mode=$("billing").value;
    $("api-field").hidden = mode!=="api";
    $("window-field").hidden = $("quota-field").hidden = mode!=="subscription";
  }
  $("billing").onchange = billFields;
  $("log").onclick = ()=>{
    const r=decision.preferred;
    $("invalid").hidden = true;
    $("record-summary").textContent = decision.task.label+" · "+title(r)+" · "+flag(r);
    for (const el of $("record").querySelectorAll("input,select")) el.value=el.tagName==="INPUT" ? "" : el.options[0].value;
    $("billing").value = r.kind==="local" ? "local" : r.kind==="gateway" ? "api" : "subscription";
    billFields();
    $("record").showModal();
  };
  $("close").onclick = ()=>$("record").close();
  $("save").onclick = async ()=>{
    if (!$("result").value) {
      $("invalid").textContent="请选择验收结果";
      $("invalid").hidden=false;
      return;
    }
    const mode=$("billing").value, r=decision.preferred;
    const num = id => {
      const el=$(id);
      if (!el.checkValidity()) throw new Error("请检查时间、费用或额度范围");
      return el.value==="" ? null : el.valueAsNumber;
    };
    try {
      $("save").disabled=true;
      const record=Routing.validateLog({
        id:Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-"),at:new Date().toISOString(),
        task:decision.task.id,project:$("project").value.trim(),model:r.name,harness:r.harness,effort:r.effort,
        flag:flag(r),source:origin(r)+(r.kind?"":" · "+evidence.checkedAt),actual:$("actual").value.trim(),
        fallback:$("fallback").value,result:$("result").value,elapsed:num("elapsed"),human:num("human"),
        mode,api:mode==="api"?num("api"):null,quota:mode==="subscription"?num("quota"):null,
        window:mode==="subscription"?$("window").value.trim():""
      });
      await updateLogs([record]);
      $("record").close();
      notify(db ? "已保存到工程记录" : "仅暂存于本页，请导出记录");
    } catch (err) { $("invalid").textContent=err.message; $("invalid").hidden=false; }
    finally { $("save").disabled=false; }
  };
  function renderHistory() {
    $("count").textContent=logs.length;
    $("export-logs").disabled=!logs.length;
    const items=logs.filter(r=>!$("filter").value || r.task===$("filter").value)
      .sort((a,b)=>Date.parse(b.at)-Date.parse(a.at));
    const completed=items.filter(r=>r.result!=="blocked");
    const elapsed=completed.filter(r=>r.elapsed!==null);
    const first=completed.filter(r=>r.result==="first").length;
    $("stats").replaceChildren(valueRow([["首次通过",completed.length ? first+" / "+completed.length : "—"],
      ["平均耗时（分）",elapsed.length ? fmt(elapsed.reduce((s,r)=>s+r.elapsed,0)/elapsed.length,1) : "—"],
      ["环境阻塞",items.length-completed.length]]));
    const list=$("entries");
    list.replaceChildren();
    if (!items.length) list.append(elem("p","empty","还没有匹配的工程记录。完成任务后，可以从选型页记录结果。"));
    for (const r of items) {
      const card=elem("article","item");
      const head=elem("div","between");
      head.append(elem("strong","",[label(r.task),r.project,resultLabels[r.result]].filter(Boolean).join(" · ")),
        action("删除","link",async ()=>{ if (confirm("删除此条工程记录？")) await updateLogs([],r.id); }));
      const bill=r.mode==="api" ? "API "+(r.api===null?"—":"$"+r.api) :
        r.mode==="local" ? "本地" : ["订阅",r.window,r.quota===null?"—":r.quota+" 个百分点"].filter(Boolean).join(" · ");
      card.append(head,elem("p","",title({...r,name:r.model})+" · "+bill),
        elem("small","",new Date(r.at).toLocaleString("zh-CN")+" · 总耗时 "+(r.elapsed??"—")+" 分钟 · 人工 "+(r.human??"—")+" 分钟"),
        elem("small","",r.source+" · 评测回退 "+r.flag+" · 实际回退 "+actualFallback[r.fallback]+" · 实际配置 "+(r.actual||"未知")));
      list.append(card);
    }
  }
  $("filter").onchange=renderHistory;
  function download(kind,payload) {
    const body=JSON.stringify({schema:"model-workbench/1",kind,payload},null,2);
    const a=elem("a");
    a.href=URL.createObjectURL(new Blob([body],{type:"application/json"}));
    a.download="workbench-"+kind+".json";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  }
  $("export-logs").onclick=()=>download("logs",logs);
  $("export-prefs").onclick=()=>download("preferences",prefs);
  $("import").onclick=()=>$("infile").click();
  $("infile").onchange=async ()=>{
    const file=$("infile").files[0];
    if (!file) return;
    $("infile").value="";
    try {
      if (file.size>10000000) throw new Error("文件超过 10 MB，请分批导入");
      const {schema,kind,payload}=JSON.parse(await file.text());
      if (schema!=="model-workbench/1") throw new Error("不支持的备份版本");
      if (kind==="preferences") {
        const next=Routing.validate(payload,data);
        if (!confirm("替换当前偏好和自定义配置？")) return;
        change(next,true);
      } else if (kind==="logs" && Array.isArray(payload)) {
        const additions=payload.map(Routing.validateLog);
        if (!confirm("合并 "+additions.length+" 条记录？会保留已有的同标识记录。")) return;
        await updateLogs(additions);
      } else throw new Error("无法识别的备份类型");
      notify("已导入，请检查本机存储状态");
    } catch (err) { notify(err instanceof SyntaxError ? "JSON 文件格式错误" : err.message); }
  };
  renderPick();
})();
