// Developer-only Chromium smoke: Node 22 native WebSocket + CDP, no npm packages.
import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {existsSync} from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
async function waitFor(fn, timeout=30000) {
  const end = Date.now()+timeout;
  let last;
  while(Date.now()<end) {
    try { const value=await fn(); if(value) return value; } catch(e) { last=e; }
    await sleep(100);
  }
  throw new Error('Timed out waiting for browser/server: '+String(last||'condition'));
}
const temp=await fs.mkdtemp(path.join(os.tmpdir(),'nesttidy-ui-'));
const out=path.resolve(process.argv[2]||'ui-screenshots');
const browserPath=[process.env.CHROME_PATH,
  ...[process.env.ProgramFiles,process.env['ProgramFiles(x86)'],process.env.LOCALAPPDATA].filter(Boolean)
    .flatMap(p=>[path.join(p,'Google','Chrome','Application','chrome.exe'),path.join(p,'Microsoft','Edge','Application','msedge.exe')]),
  '/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&existsSync(p));
if(!browserPath) throw new Error('Set CHROME_PATH to a Chromium browser executable');
let backend,browser,ws;
try {
  await fs.mkdir(out,{recursive:true});
  const info=path.join(temp,'server.json');
  const fixture=String.raw`
import json, os, sys
from pathlib import Path
from nesttidy.web import create_server
base = Path(sys.argv[1]).resolve()
os.chdir(base)
root = base / "资源测试"
for n in range(125):
    p = root / "示例资源包" / "下载" / "内容" / f"文件-{n:03}.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"file {n}", encoding="utf-8")
p = root / "另一资源包" / "保留.txt"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("keep", encoding="utf-8")
server = create_server("127.0.0.1", 0)
Path(sys.argv[2]).write_text(json.dumps({"url": f"http://127.0.0.1:{server.server_address[1]}", "root": str(root)}), encoding="utf-8")
server.serve_forever()
`;
  backend=spawn(process.env.PYTHON||'python',['-u','-c',fixture,temp,info],{stdio:['ignore','ignore','inherit']});
  const data=await waitFor(async()=>JSON.parse(await fs.readFile(info,'utf8')));
  const profile=path.join(temp,'chrome-profile');
  browser=spawn(browserPath,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
    '--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=1440,1000','about:blank'],
    {stdio:'ignore'});
  const port=await waitFor(async()=>Number((await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0]));
  const page=await waitFor(async()=>(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(t=>t.type==='page'));
  ws=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
  let next=0;
  const pending=new Map(), errors=[];
  ws.addEventListener('message',event=>{
    const msg=JSON.parse(event.data);
    if(msg.id&&pending.has(msg.id)){
      const {resolve,reject,timer}=pending.get(msg.id);pending.delete(msg.id);clearTimeout(timer);
      if(msg.error)reject(new Error(JSON.stringify(msg.error)));else resolve(msg.result);
    }
    if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails.text);
  });
  function send(method,params={}){
    return new Promise((resolve,reject)=>{
      const id=++next,timer=setTimeout(()=>{pending.delete(id);reject(new Error('CDP timeout: '+method));},30000);
      pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));
    });
  }
  async function evaluate(expression){
    const res=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
    if(res.exceptionDetails)throw new Error(JSON.stringify(res.exceptionDetails));
    return res.result.value;
  }
  async function size(width,height){await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});}
  async function screenshot(name){
    const image=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
    await fs.writeFile(path.join(out,name+'.png'),Buffer.from(image.data,'base64'));
  }
  await send('Runtime.enable');await send('Page.enable');await size(1440,1000);
  await send('Page.navigate',{url:data.url});
  await waitFor(()=>evaluate("document.readyState==='complete' && typeof makePlan==='function'"));
  assert.equal(await evaluate("document.querySelector('[aria-selected=true]').id"),'tab-preview');
  assert.ok((await evaluate("fetch('/').then(r=>r.headers.get('Content-Security-Policy'))")).includes("frame-ancestors 'none'"));
  await screenshot('desktop-start');
  assert.equal(await evaluate("document.getElementById('execMode').getBoundingClientRect().height > 0"),true);
  await evaluate("root.value="+JSON.stringify(data.root)+"; output.value="+JSON.stringify(path.join(temp,'output'))+"; execMode.value='copy'; makePlan()");
  assert.equal(await evaluate("!!lastPlan && !!lastPlan.output_root"),true);
  assert.equal(await evaluate("document.getElementById('execBtn').classList.contains('danger')"),false);
  await evaluate("execMode.value='move';execMode.dispatchEvent(new Event('change'));true");
  assert.equal(await evaluate("document.getElementById('execBtn').disabled"),true);
  await evaluate("makePlan()");
  await waitFor(()=>evaluate("!!lastPlan && !busy && !document.getElementById('previewSection').classList.contains('hidden')"));
  assert.equal(await evaluate("lastPlan.mapping_count"),126);
  assert.equal(await evaluate("document.querySelectorAll('#cards .card').length"),7);
  // v1.15.0：整理效果统计、整理方式说明卡、最近目录、目录树对照
  assert.equal(await evaluate("document.getElementById('outcome').classList.contains('hidden')"),false);
  assert.equal(await evaluate("document.querySelectorAll('#outcome > div').length"),5);
  assert.equal(await evaluate("document.getElementById('outcome').textContent.includes('覆盖已有文件')"),true);
  assert.equal(await evaluate("document.getElementById('modeCard').textContent.includes('直接在源目录里换位置')"),true);
  await waitFor(()=>evaluate("document.querySelectorAll('#recentRoots [data-recent]').length>=1"));
  assert.equal(await evaluate("[...document.querySelectorAll('#recentRoots [data-recent]')].some(b=>b.dataset.recent===lastPlan.selected_root)"),true);
  await evaluate("setView('tree')");
  await waitFor(()=>evaluate("document.querySelectorAll('#treeView li').length>0 && !document.getElementById('treeView').classList.contains('hidden')"));
  assert.equal(await evaluate("document.getElementById('preview').classList.contains('hidden')"),true);
  assert.equal(await evaluate("document.querySelectorAll('#treeView h4').length"),2);
  // v1.16.0：筛选联动树视图（未变化目录隐藏、层级保留），同名处理块/异常条与计数一致
  const treeFilter=await evaluate("(async()=>{const all=document.getElementById('treeView').innerText; setFilter('changed'); await new Promise(r=>setTimeout(r,600)); const changed=document.getElementById('treeView').innerText; setFilter('all'); await new Promise(r=>setTimeout(r,600)); return {note:changed.includes('仅显示有文件换位置的目录'), smaller:changed.length<all.length||changed===all};})()");
  assert.equal(treeFilter.note,true);
  assert.equal(await evaluate("document.getElementById('issueStrip').classList.contains('hidden')"),(await evaluate("lastPlan.issue_total"))===0);
  assert.equal(await evaluate("document.getElementById('renamedBlock').classList.contains('hidden')"),(await evaluate("lastPlan.display.readable.counts.renamed"))===0);
  assert.equal(await evaluate("document.querySelector('#cards .card:nth-child(7)').classList.contains('clickable')"),true);
  await screenshot('desktop-tree');
  // v1.17.0：目录树点节点 → 对照表只看该目录直接包含的文件，再清除（夹具全是平铺文件时跳过）
  const dirLink=await evaluate("[...document.querySelectorAll('#treeView a.dirlink')].map(a=>a.dataset.dir).find(d=>d)||null");
  if(dirLink){
    await evaluate("[...document.querySelectorAll('#treeView a.dirlink')].find(a=>a.dataset.dir).click();true");
    await waitFor(()=>evaluate("!!document.getElementById('dirChip') && !document.getElementById('preview').classList.contains('hidden')"));
    assert.equal(await evaluate("document.getElementById('dirChip').textContent.includes('只看目录')"),true);
    await evaluate("document.getElementById('dirChip').click();true");
    await waitFor(()=>evaluate("!document.getElementById('dirChip')"));
    console.log('Tree directory filter passed for '+dirLink);
  } else {
    console.log('Tree directory filter skipped: fixture has no nested directories');
    assert.equal(await evaluate("document.querySelectorAll('#treeView a.dirlink').length>0"),true);
  }
  await evaluate("setView('tree');true");
  await screenshot('desktop-tree');
  await evaluate("setView('table');true");
  await waitFor(()=>evaluate("!document.getElementById('preview').classList.contains('hidden')"));
  await evaluate("forgetRecent(lastPlan.selected_root)");
  assert.equal(await evaluate("[...document.querySelectorAll('#recentRoots [data-recent]')].some(b=>b.dataset.recent===lastPlan.selected_root)"),false);
  assert.equal(await evaluate("document.getElementById('execBtn').classList.contains('danger')"),true);
  assert.equal(await evaluate("document.getElementById('execProgress').offsetHeight"),0);
  assert.equal(await evaluate("document.getElementById('undoProgress').offsetHeight"),0);
  await evaluate("window.smokeProgress=trackProgress('execFill','execProg');true");
  assert.equal(await evaluate("document.getElementById('execProgress').offsetHeight > 0"),true);
  await evaluate("window.smokeProgress.stop();document.getElementById('execProgress').classList.add('idle');true");
  await waitFor(()=>evaluate("document.querySelectorAll('#preview [data-row]').length>0"));
  await evaluate("chooseGroup(previewGroups.findIndex(g=>g.row_total===125))");
  assert.equal(await evaluate("document.querySelectorAll('#preview [data-row]').length"),80);
  await evaluate("showPreviewPage(80)");
  assert.equal(await evaluate("document.querySelectorAll('#preview [data-row]').length"),45);
  await evaluate("showPreviewPage(0)");
  assert.equal(await evaluate("document.querySelectorAll('#preview [data-row]').length"),80);
  await evaluate("setFilter('changed')");
  assert.equal(await evaluate("document.querySelector('[data-f=changed]').getAttribute('aria-pressed')"),'true');
  await evaluate("setFilter('all')");
  await evaluate("document.getElementById('summarySection').scrollIntoView()");
  await screenshot('desktop-preview');
  const perf = await evaluate(`(async()=>{
    const savedPlan=lastPlan, savedId=currentPlanId, realApi=api;
    const original=JSON.parse(JSON.stringify(lastPlan));
    const realRows=await realApi('/api/plan/rows',{plan_id:currentPlanId,root:previewGroups[previewGroup].root_path,offset:0,limit:80});
    const template=realRows.rows[0];
    original.mapping_count=200000;
    original.display.readable.groups=Array.from({length:1000},(_,i)=>({root_path:'root-'+i,root_name:'资源包 '+i,row_total:200,changed:1,renamed:0,moved:1,rows:[]}));
    original.display.readable.counts={total:200000,changed:1000,renamed:0,in_place:199000,moved:1000,folders:0};
    api=async (url,body)=>({root_path:body.root,offset:body.offset,total:body.filter==='changed'?1:200,
      rows:Array.from({length:Math.min(body.limit,Math.max(0,(body.filter==='changed'?1:200)-body.offset))},(_,i)=>({...template,before:'文件 '+(body.offset+i),after:'文件 '+(body.offset+i)}))});
    try{
      lastPlan=original;
      const start=performance.now();
      renderPlan(original);
      await showPreviewPage(0);
      document.getElementById('preview').getBoundingClientRect();
      const first=performance.now()-start;
      let maxRows=0,maxNodes=0,latencies=[];
      for(let i=0;i<25;i++){
        const t=performance.now();
        await chooseGroup(i*39);
        await showPreviewPage(80);
        document.getElementById('preview').getBoundingClientRect();
        latencies.push(performance.now()-t);
        maxRows=Math.max(maxRows,document.querySelectorAll('#preview [data-row]').length);
        maxNodes=Math.max(maxNodes,document.querySelectorAll('#preview *').length);
      }
      await setFilter('changed');
      const filtered=document.querySelectorAll('#preview [data-row]').length;
      return {first_ms:first,max_rows:maxRows,max_nodes:maxNodes,group_options:groupSelect.options.length,filtered,transition_ms:latencies};
    }finally{api=realApi;lastPlan=savedPlan;currentPlanId=savedId;renderPlan(savedPlan);await showPreviewPage(0);}
  })()`);
  assert.equal(perf.max_rows,80);
  assert.equal(perf.group_options,100);
  assert.equal(perf.filtered,1);
  assert.ok(perf.max_nodes<1000);
  console.log('200k simulated browser display benchmark (no disk/network): '+JSON.stringify(perf));
  await evaluate("window.uiModal=showModal({title:'确认原地整理',body:'仅验证取消操作',danger:true}); true");
  assert.equal(await evaluate("document.activeElement.classList.contains('dno')"),true);
  await screenshot('desktop-confirm');
  await evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); true");
  assert.equal(await evaluate("window.uiModal"),false);
  await evaluate("document.getElementById('tab-preview').focus();document.getElementById('tab-preview').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));true");
  assert.equal(await evaluate("document.querySelector('[aria-selected=true]').id"),'tab-dup');
  assert.equal(await evaluate("document.getElementById('tab-dup').tabIndex"),0);
  const dupRoot=path.join(temp,'duplicate-fixture');
  await fs.mkdir(dupRoot,{recursive:true});
  for(let i=0;i<405;i++)await fs.writeFile(path.join(dupRoot,'a-'+String(i).padStart(3,'0')+'.txt'),'identical A');
  for(let i=0;i<3;i++)await fs.writeFile(path.join(dupRoot,'b-'+i+'.txt'),'identical BB');
  const dupData=await evaluate("api('/api/duplicates',"+JSON.stringify({selected_root:dupRoot,level:'deep',view:'paged'})+")");
  assert.equal(dupData.row_total,408);assert.equal(dupData.group_total,2);
  await evaluate("renderDup("+JSON.stringify(dupData)+","+JSON.stringify(dupRoot)+")");
  const dupPerf=await evaluate(`(async()=>{
    const choose=()=>{const box=document.querySelector('#dupResult .delbox');box.checked=true;box.dispatchEvent(new Event('change',{bubbles:true}));};
    choose();await chooseDupPage(400);choose();
    const pageRows=document.querySelectorAll('#dupResult tbody tr').length;
    await chooseDupGroup(1);choose();
    const across=collect().length, group0=collect(dupState.data.group_total?'dup-1':'').length;
    const selNote=document.getElementById('dupSelNote').textContent, selSummary=document.getElementById('dupSelNote').classList.contains('sel-summary');
    await chooseDupGroup(0);
    const preserved=document.querySelector('#dupResult .delbox').checked;
    checkAll(true);const all=collect().length;
    checkAll(false);const none=collect().length;
    clearDuplicateState();document.getElementById('dupTools').innerHTML='';document.getElementById('dupResult').innerHTML='';
    return {pageRows,across,group0,preserved,all,none,selNote,selSummary};
  })()`);
  assert.deepEqual(dupPerf,{pageRows:5,across:3,group0:2,preserved:true,all:81,none:0,selNote:'本页已选 1 个 · 跨页累计 3 个 · 涉及 2 组',selSummary:true});
  // v1.17.0：保留建议四选一且切换不重新诊断（只重算标记）；切换后旧勾选清空；分组卡片头存在
  await evaluate("renderDup("+JSON.stringify(dupData)+","+JSON.stringify(dupRoot)+")");
  assert.equal(await evaluate("document.getElementById('keepPolicy').options.length"),4);
  assert.equal(await evaluate("document.querySelector('#dupResult .group-card-head')!==null"),true);
  const keepSwitch=await evaluate("(async()=>{dupState.selected.set('probe',{}); const before=dupState.data.stats.deletable_files; document.getElementById('keepPolicy').value='oldest'; await applyKeepPolicy(); return {ok:dupState.data.stats.deletable_files===before, cleared:dupState.selected.size===0, hinted:document.getElementById('keepHint').textContent.length>0};})()");
  assert.deepEqual(keepSwitch,{ok:true,cleared:true,hinted:true});
  await evaluate("clearDuplicateState();document.getElementById('dupTools').innerHTML='';document.getElementById('dupResult').innerHTML='';true");
  const lastDupPage=await evaluate("api('/api/duplicates/rows',"+JSON.stringify({diagnosis_id:dupData.diagnosis_id,group:0,offset:400,limit:80})+")");
  const victim=lastDupPage.rows.at(-1), keep=lastDupPage.group.keep_path;
  assert.equal(victim.deletable,true);
  const removed=await evaluate("api('/api/duplicates/delete',"+JSON.stringify({diagnosis_id:dupData.diagnosis_id,selected_root:dupRoot,mode:'purge',confirm:true,entries:[{path:victim.path,keep_path:keep,expected_sha256:lastDupPage.group.verified_hash}]})+")");
  assert.equal(removed.deleted,1);assert.equal(existsSync(victim.path),false);assert.equal(existsSync(keep),true);
  const retired=await evaluate("api('/api/duplicates/rows',"+JSON.stringify({diagnosis_id:dupData.diagnosis_id,group:0,offset:400,limit:80})+").then(()=>false,()=>true)");
  assert.equal(retired,true);
  console.log('Full duplicate server pagination beyond 400 rows, selection and deletion: '+JSON.stringify(dupPerf));
  const resultPerf=await evaluate(`(()=>{
    const box=document.getElementById('execResult');
    const rows=Array.from({length:200000},(_,i)=>({path:'file '+i,status:'ok'}));
    const start=performance.now();
    mountPagedTable('execResult',rows,['path','status'],['文件','状态'],{prefix:'<p>summary</p>'});
    let maxRows=0;
    for(let i=0;i<25;i++){
      box.querySelector('[data-result-next]').click();
      maxRows=Math.max(maxRows,box.querySelectorAll('tbody tr').length);
    }
    const jump=box.querySelector('[data-result-jump]');jump.value='2500';
    box.querySelector('[data-result-go]').click();
    const last=box.querySelector('tbody tr:last-child td').textContent;
    const disabled=box.querySelector('[data-result-next]').disabled;
    setBusy(true);setBusy(false);
    const stillDisabled=box.querySelector('[data-result-next]').disabled;
    const ms=performance.now()-start;
    box.innerHTML='';
    return {maxRows,last,disabled,stillDisabled,ms};
  })()`);
  assert.equal(resultPerf.maxRows,80);
  assert.equal(resultPerf.last,'file 199999');
  assert.equal(resultPerf.disabled,true);
  assert.equal(resultPerf.stillDisabled,true);
  console.log('Bounded 200k result table: '+JSON.stringify(resultPerf));
  await size(420,900);
  await evaluate("setTab('preview');window.scrollTo(0,0)");
  await sleep(250);
  assert.equal(await evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),true,'narrow layout must not overflow document');
  const mobileTargets=await evaluate("['#root','#mode','#execMode','#panel-preview button'].map(sel=>parseFloat(getComputedStyle(document.querySelector(sel)).minHeight))");
  assert.equal(mobileTargets.every(h=>h>=44),true,'narrow primary controls should have 44px targets');
  const workspaceState=await evaluate(`(()=>{
    const output=document.getElementById('output'),mode=document.getElementById('execMode');
    const moveDisabled=output.disabled;
    mode.value='copy';mode.dispatchEvent(new Event('change'));
    const copyEnabled=!output.disabled,copyHint=document.getElementById('outputHint').textContent;
    mode.value='move';mode.dispatchEvent(new Event('change'));
    return {moveDisabled,copyEnabled,moveDisabledAgain:output.disabled,
      moveHint:document.getElementById('outputHint').textContent,copyHint};
  })()`);
  assert.deepEqual(workspaceState,{moveDisabled:true,copyEnabled:true,moveDisabledAgain:true,
    moveHint:'原地整理会直接在源目录内调整文件位置。',
    copyHint:'整理后的文件将复制到这里，源目录内容保持不变。'});
  const flowBounds=await evaluate(`(()=>{
    const nodes=[...document.querySelectorAll('.workspace-flow .flow-node')].map(el=>{
      const r=el.getBoundingClientRect();return {left:r.left,right:r.right,width:r.width};
    });
    return {nodes,viewport:innerWidth,doc:document.documentElement.scrollWidth};
  })()`);
  assert.equal(flowBounds.nodes.length,3);
  assert.equal(flowBounds.doc<=flowBounds.viewport+1,true,'workspace flow should fit narrow viewport');
  assert.ok(flowBounds.nodes.every(n=>n.width>0&&n.left>=0&&n.right<=flowBounds.viewport+1));


  assert.equal(await evaluate("document.getElementById('preview').scrollWidth > document.getElementById('preview').clientWidth"),true,'preview should scroll inside its own region');
  await screenshot('narrow-start');
  await evaluate("document.getElementById('previewSection').scrollIntoView()");
  await screenshot('narrow-preview');
  const undoRoot=path.join(temp,'undo-fixture'), oldFile=path.join(undoRoot,'shell','restore.txt');
  await fs.mkdir(path.dirname(oldFile),{recursive:true});await fs.writeFile(oldFile,'restore me');
  const undoPlan=await evaluate("api('/api/plan',"+JSON.stringify({selected_root:undoRoot,mode:'single',view:'summary'})+")");
  const moved=await evaluate("api('/api/execute-move',"+JSON.stringify({plan_id:undoPlan.plan_id,confirm:true})+")");
  assert.equal(moved.failed,0);assert.equal(existsSync(oldFile),false);
  assert.ok(existsSync(moved.transaction_log));
  await send('Page.reload');
  await waitFor(()=>evaluate("typeof setTab==='function'"));
  await evaluate("setTab('diag')");
  await waitFor(()=>evaluate("!!document.querySelector('#history [data-history-tx]')"));
  await evaluate("document.querySelector('#history [data-history-tx]').click()");
  await waitFor(()=>evaluate("!document.getElementById('overlay').classList.contains('hidden')"));
  // v1.17.0：撤销先弹「撤销前预检」（一次确认即执行），恢复中心有四条能力说明
  assert.equal(await evaluate("document.querySelector('.dtitle').textContent"),'撤销前预检');
  assert.equal(await evaluate("document.querySelectorAll('.recovery-legend li').length"),4);
  await evaluate("document.querySelector('.dok').click()");
  await waitFor(()=>existsSync(oldFile)&&!existsSync(moved.transaction_log));
  await waitFor(()=>evaluate("!busy && !document.querySelector('#history [data-history-tx]')"));
  assert.equal(await fs.readFile(oldFile,'utf8'),'restore me');
  console.log('Cross-session Web history undo passed after browser reload');
  assert.deepEqual(errors,[],'page must not emit uncaught runtime errors');
  console.log('UI smoke passed: actual plan, pagination, filter, risk confirmation, keyboard tabs and 420px layout.');
} finally {
  if(ws)ws.close();
  if(browser)browser.kill();
  if(backend)backend.kill();
  await sleep(500);
  await fs.rm(temp,{recursive:true,force:true,maxRetries:5,retryDelay:300}).catch(e=>console.warn('Temporary browser profile cleanup:',e.message));
}
