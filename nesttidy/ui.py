"""页面外壳：只放静态 HTML/CSS/JS，所有数据来自 /api/*（含启动时 GET /api/config 预填上次的源目录）。

页面状态机：计划冻结在服务端（前端只持 plan_id）；试运行失败即作废旧计划；
执行过的计划不可再执行；切换执行方式后须重新试运行。逐版变更明细见 ROADMAP。
"""

INDEX_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>理巢 NestTidy</title>
<style>
:root {
  color-scheme: light;
  font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
  --canvas: #f3f5f4; --surface: #fff; --soft: #f6f8f7;
  --line: #dce4e0; --ink: #172d29; --mute: #586b65;
  --ok: #166451; --ok-hover: #104d3e; --accent: #e7f2ed;
  --bad: #a32932; --warn: #86540a; --focus: #177c72; --placeholder: #63746d; --disabled-ink: #53645c;
}
*{box-sizing:border-box}
body{margin:0;background:var(--canvas);color:var(--ink);font-size:14px;line-height:1.6}
header{background:var(--surface);border-bottom:1px solid var(--line)}
.masthead{max-width:1520px;margin:auto;padding:20px 28px;display:flex;align-items:center;justify-content:space-between;gap:24px}
.brand{display:flex;align-items:center;gap:13px;min-width:0}
.brand-mark{width:42px;height:42px;flex:none;background:#173f36;border-radius:13px;display:grid;place-items:center}
.brand-mark svg{width:28px;height:28px}
header h1{margin:0;font-size:22px;font-weight:700;letter-spacing:.02em;line-height:1.2}
header h1 span{font-size:14px;color:var(--mute);font-weight:500;margin-left:8px;letter-spacing:0}
header p{margin:5px 0 0;color:var(--mute);font-size:12.5px}
.local-state{white-space:nowrap;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--mute)}
.local-state::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--ok)}
main{max-width:1520px;margin:0 auto;padding:20px 28px 64px;min-width:0}
section{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0;min-width:0}
h2{font-size:18px;margin:0 0 12px;letter-spacing:.01em}
h3{font-size:14px;margin:16px 0 8px;font-weight:650}
p{overflow-wrap:anywhere}
label{display:block;font-weight:600;margin:9px 0 5px;font-size:13px}
input[type=text],select{width:100%;min-width:0;padding:10px 12px;border:1px solid #bfcfc8;border-radius:7px;background:#fff;color:var(--ink);font:inherit;font-size:13px}
input[type=text]::placeholder{color:var(--placeholder)}
input[type=checkbox]{accent-color:var(--ok);width:16px;height:16px;vertical-align:middle}
button{font:inherit;font-size:13px;font-weight:600;line-height:1.4;padding:9px 14px;min-height:36px;border:1px solid transparent;border-radius:7px;background:var(--ok);color:#fff;cursor:pointer;margin:4px 6px 4px 0;transition:background .12s,border-color .12s}
button:hover:not(:disabled){background:var(--ok-hover)}
button.secondary,button.ghost{background:var(--surface);border-color:#cbd8d2;color:var(--ink)}
button.secondary:hover:not(:disabled),button.ghost:hover:not(:disabled){background:var(--accent);border-color:#9ebcb0}
button.danger{background:var(--bad);color:#fff}
button.danger:hover:not(:disabled){background:#81212a}
button:disabled{background:#e3e9e6;color:var(--disabled-ink);border-color:#d6dfda;cursor:not-allowed;opacity:1}
button:focus-visible,input:focus-visible,select:focus-visible,[tabindex]:focus-visible,summary:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
table{width:100%;border-collapse:separate;border-spacing:0;background:var(--surface);font-size:12.5px}
th,td{padding:9px 10px;border-bottom:1px solid #e9eeeb;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th{background:#edf2ef;font-weight:650;color:#415750;white-space:nowrap}
tbody tr:nth-child(even){background:#fafcfb}
tbody tr:hover{background:#f0f7f3}
td:last-child,th:last-child{font-variant-numeric:tabular-nums}
code{font-family:Consolas,"Courier New",monospace;font-size:12px;overflow-wrap:anywhere;word-break:normal}
.row{display:flex;gap:16px;flex-wrap:wrap}
.row>div{flex:1 1 240px;min-width:0}
.workspace-fields>div:first-child{flex:2 1 440px}
.workspace-fields>div:last-child{flex:1 1 240px}
.output-fields>div:first-child{flex:0 1 240px}
.output-fields>div:last-child{flex:1 1 440px}
.task-progress.idle{display:none}
#panel-preview>section>.bar{position:static}
#previewSection{scroll-margin-top:14px}
#previewSection>.bar{padding-top:6px}
#modeHint{font-size:12px;margin:4px 0 8px}
#execHint{font-size:12px;padding:6px 0}
#previewSection>p{margin:8px 0}
.workspace-heading{display:flex;align-items:baseline;justify-content:space-between;gap:10px;flex-wrap:wrap}
.workspace-heading h2{margin-bottom:0}
.workspace-heading small{color:var(--mute);font-size:12px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(144px,1fr));gap:10px;margin-top:12px}
.card{border:1px solid var(--line);border-radius:9px;padding:13px 14px;background:var(--soft);min-width:0}
.card b{display:block;font-size:25px;line-height:1.2;letter-spacing:-.025em;font-variant-numeric:tabular-nums;color:var(--ink);margin:4px 0 5px}
.card .metric-label{color:#40594f;font-size:12px;font-weight:600}
.card span{display:block;color:var(--mute);font-size:11.5px;margin-top:3px}
.muted{color:var(--mute)} .error{color:var(--bad)} .ok{color:var(--ok)} .depth{color:var(--mute);font-size:11px}
.headline{background:var(--accent);border:1px solid #cddfd5;padding:12px 14px;border-radius:8px;font-size:14px;color:#254d3e}
.badge{display:inline-block;padding:1px 7px;border-radius:5px;font-size:11px;border:1px solid;margin-right:5px;white-space:nowrap}
.badge.ok{color:#0d5e4d;border-color:#9ecdc0;background:#eaf6f1}
.badge.warn{color:#79510a;border-color:#e2c98a;background:#fdf6e3}
.badge.bad{color:#9b1c1c;border-color:#e3a8a8;background:#fdeeee}
.chips{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}
button.chip{padding:5px 9px;min-height:30px;margin:0;border:1px solid var(--line);border-radius:6px;font-size:12px;background:#fff;color:var(--mute)}
button.chip:hover:not(:disabled){background:var(--accent);color:var(--ink)}
button.chip.active{background:var(--accent);color:var(--ok);border-color:#9abdae}
.group{border:1px solid var(--line);border-radius:8px;margin:10px 0;padding:10px 12px}
.group h4{margin:0 0 6px;font-size:13px}
details summary{cursor:pointer;font-weight:600;padding:4px 0}
.filtered{display:none} .hidden{display:none!important}
.pbar{height:6px;background:#e5ece8;border-radius:6px;overflow:hidden;margin:10px 0 6px}
.pfill{height:100%;width:0;background:var(--ok);transition:width .2s}
.pfill.failed{background:var(--bad)}
@keyframes pfslide{from{transform:translateX(-100%)}to{transform:translateX(380%)}}
.pfill.indeterminate{width:26%!important;animation:pfslide 1.4s linear infinite}
.bar{position:sticky;top:0;z-index:6;display:flex;gap:8px;align-items:center;flex-wrap:wrap;background:var(--surface);padding:10px 0;margin:0 0 6px;border-bottom:1px solid var(--line)}
.bar .sp{flex:1 1 24px}
.bar label{margin:0;display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:13px}
.bar select{width:auto;max-width:300px;padding:7px 9px}
.bar button{margin:0}
.tabs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin:0 0 16px;padding:5px;border:1px solid var(--line);border-radius:11px;background:#e9eeeb}
.tab{position:relative;padding:10px 14px;border:1px solid transparent;border-radius:7px;cursor:pointer;background:transparent;text-align:left;min-width:0}
.tab:hover{background:#f5f8f6}
.tab b{display:block;font-size:14px}
.tab small{display:block;color:var(--mute);font-size:11.5px;margin-top:2px}
.tab.active{background:var(--surface);border-color:#c7d8cf;color:var(--ok);box-shadow:0 1px 3px #173f3610}
.tab.active::after{content:"";position:absolute;left:14px;right:14px;bottom:0;height:2px;background:var(--ok);border-radius:2px}
.tab.active small{color:var(--mute)}
.panel>section>section{background:none;border:0;padding:0;margin:16px 0}
.scrollbox{max-height:60vh;overflow:auto;overscroll-behavior:contain;border:1px solid var(--line);border-radius:8px;padding:0;min-width:0;scrollbar-color:#afc1b8 #f2f5f3}
.scrollbox:empty{display:none}
.scrollbox th{position:sticky;top:0;z-index:2}
.scrollbox>p{margin:12px}
.preview-nav{display:flex;align-items:center;flex-wrap:wrap;gap:7px;margin:8px 0}.preview-nav label{margin:0}.preview-nav select{flex:1 1 220px;width:auto;min-width:0;max-width:100%}.preview-nav button{margin:0}.preview-nav input{width:70px;padding:7px;border:1px solid var(--line);border-radius:6px}.preview-nav #pageCount{flex:1 1 120px}
#preview .gblock{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:0;margin:0}
#preview .gblock:last-of-type{border-bottom:0}
#preview .gblock h3{margin:0;padding:10px 12px;background:#f6f9f7;border-bottom:1px solid var(--line)}
#preview .gblock h3 .muted{font-weight:400;font-size:12px}
#preview table{min-width:800px;table-layout:fixed}
#preview .gblock>p{margin:8px 12px}
#preview tr[data-changed="1"] td:nth-child(2){background:#edf7f0}
#preview tr[data-row]{cursor:default}
#dupResult .group{margin:10px}
#dupResult table{min-width:540px}
pre{white-space:pre-wrap;background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:9px;font-size:12px;margin:6px 0}
.msgbar{background:var(--surface);border:1px solid var(--line);border-left:3px solid var(--ok);border-radius:8px;padding:10px 14px;margin:0 0 14px;font-size:13px}
.msgbar.error{border-left-color:var(--bad);background:#fdf3f3;color:var(--bad)}
.msgbar.error #msg{color:var(--bad)}
.steps{color:var(--mute);font-size:12.5px;margin:9px 0 0}
.steps b{color:var(--ink)}
.roothint{font-size:12px;margin:4px 0 0;min-height:18px}
.roothint.ok{color:var(--ok)} .roothint.err{color:var(--bad)}
.overlay{position:fixed;inset:0;background:#172d2980;z-index:50;display:flex;align-items:center;justify-content:center;padding:20px}
.dialog{background:var(--surface);border:1px solid var(--line);border-radius:13px;max-width:540px;width:100%;max-height:90vh;overflow:auto;padding:22px;box-shadow:0 18px 52px #142c2930}
.dialog h3{margin:0 0 12px;font-size:18px}
.dialog .dbody{font-size:14px;margin:0 0 18px}
.dialog .dbody p{margin:8px 0}
.dialog .dactions{display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap}
.dialog .dactions button{margin:0}
@media (max-width:900px){
  .row>div,.workspace-fields>div:first-child,.workspace-fields>div:last-child,.output-fields>div:first-child,.output-fields>div:last-child{flex:1 1 100%}
  .bar select{max-width:100%} .bar label{flex:1 1 100%}
  main,.masthead{padding-left:16px;padding-right:16px}
  section{padding:15px}
}
@media (max-width:700px){
  .masthead{padding-top:14px;padding-bottom:14px;gap:10px}
  .local-state{display:none}
  header p{font-size:11px}
  .tabs{grid-template-columns:repeat(2,minmax(0,1fr))}
  input:not([type=checkbox]),select,button{min-height:44px}
  button.chip{min-height:44px}
  .preview-nav input[type=number]{min-height:44px}
  .tab{padding:9px 10px}
  .tab small{font-size:11px}
  .card b{font-size:21px}
  .scrollbox{max-height:48vh}
  .bar{position:static}
  .cards{grid-template-columns:repeat(2,minmax(0,1fr))}
  #dupTools{display:flex;flex-wrap:wrap;gap:5px}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.01ms!important;transition:none!important}
  .pfill.indeterminate{width:40%!important;animation:none}
}

.workspace-panel{border-top:3px solid #d5e6dd}
.workspace-flow{display:grid;grid-template-columns:minmax(0,1.35fr) 26px minmax(220px,1fr) 26px minmax(220px,1fr);align-items:stretch;gap:10px;margin-top:14px}
.flow-node{min-width:0;padding:14px;border:1px solid var(--line);border-radius:9px;background:var(--soft)}
.source-node{background:#f4f8f5}
.flow-step{display:flex;align-items:center;gap:9px;margin-bottom:12px}
.flow-step span{display:grid;place-items:center;width:25px;height:25px;border-radius:50%;background:#dcebe3;color:#245342;font-size:11px;font-weight:700;font-variant-numeric:tabular-nums}
.flow-step strong{font-size:13px}
.flow-arrow{display:grid;place-items:center;color:#56776a;font-size:20px;font-weight:600}
.flow-node label{display:block;margin-bottom:4px}
.flow-node input,.flow-node select{width:100%;min-width:0}
.flow-node .roothint,.flow-node .output-hint{min-height:0;margin:5px 0 0;font-size:12px}
.flow-node #modeHint{min-height:0;margin:5px 0 10px;line-height:1.45}
.flow-node label[for=execMode]{margin-top:10px}
.flow-node input:disabled{background:#edf1ef;color:var(--mute);cursor:not-allowed}
.steps{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:12px 2px 0;color:var(--mute);font-size:12px}
.steps span{display:flex;align-items:center;gap:6px}
.steps b{display:grid;place-items:center;width:19px;height:19px;border-radius:50%;background:var(--accent);color:#245342;font-size:11px}
@media(max-width:1050px){.workspace-flow{grid-template-columns:minmax(0,1fr);gap:7px}.flow-arrow{height:14px;transform:rotate(90deg);font-size:16px}.flow-node{padding:12px 14px}.flow-step{margin-bottom:8px}}
@media(max-width:700px){.workspace-flow{margin-top:10px}.flow-node{padding:11px}.steps{gap:8px 14px}.flow-node label[for=execMode]{margin-top:8px}}

/* v1.15.0 操作体验专项：最近目录、整理方式说明卡、整理效果、目录树对照、路径分色与复制 */
.recent{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0 0;font-size:12px;color:var(--mute)}
.recent .recent-label{margin-right:2px}
.recent button.chip{min-height:26px;padding:3px 8px;max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.recent button.chip.current{background:var(--accent);color:var(--ok);border-color:#9abdae}
.recent button.rm{min-height:22px;min-width:22px;padding:0 6px;margin:0;font-size:12px;line-height:1;background:transparent;border-color:transparent;color:var(--mute)}
.recent button.rm:hover:not(:disabled){background:#eef3f0;color:var(--bad);border-color:transparent}
.mode-card{border:1px solid #cddfd5;border-radius:9px;background:#f6faf7;padding:10px 12px;margin-top:9px;font-size:12.5px;line-height:1.5}
.mode-card .mc-title{font-weight:700;color:var(--ok);margin-bottom:3px}
.mode-card .mc-desc{margin:0 0 6px}
.mode-card dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0}
.mode-card dt{color:var(--mute);white-space:nowrap}
.mode-card dd{margin:0;overflow-wrap:anywhere}
.mode-card .mc-warn{color:var(--warn);margin-top:6px}
.mode-card .mc-ok{color:var(--ok);margin-top:6px}
.outcome{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:10px 0 0}
.outcome>div{border:1px solid #cddfd5;background:#f3f9f5;border-radius:8px;padding:9px 11px;min-width:0}
.outcome .metric-label{color:#40594f;font-size:12px;font-weight:600}
.outcome b{display:block;font-size:17px;line-height:1.3;margin:2px 0;color:var(--ink);font-variant-numeric:tabular-nums}
.outcome b .arrow{color:var(--ok);font-weight:600;padding:0 7px;font-size:15px}
.outcome b .before{color:var(--mute);font-weight:500}
.outcome b .after{color:var(--ok);font-weight:700}
.outcome b .same{color:var(--ok)}
.outcome span{display:block;color:var(--mute);font-size:11.5px}
.outcome-note{margin:6px 2px 0}
.tree{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:8px 0}
.tree>div{border:1px solid var(--line);border-radius:8px;background:var(--surface);min-width:0;overflow:hidden}
.tree h4{margin:0;padding:8px 12px;background:#f6f9f7;border-bottom:1px solid var(--line);font-size:13px}
.tree .tree-body{max-height:52vh;overflow:auto;padding:6px 10px}
.tree ul{list-style:none;margin:0;padding-left:16px}
.tree>div>div>ul{padding-left:2px}
.tree li{padding:1px 0;font-size:12.5px;overflow-wrap:anywhere}
.tree summary{cursor:pointer;display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:2px 0}
.tree summary::-webkit-details-marker{color:var(--mute)}
.tree .dir{font-weight:650}
.tree .cnt{color:var(--mute);font-size:11.5px;font-variant-numeric:tabular-nums}
.tree .names{color:var(--mute);font-size:11.5px;padding-left:22px}
.tree .ghost{color:var(--mute);text-decoration:line-through;opacity:.75}
.tree summary{gap:8px}
.tree .names code{font-size:11.5px}
.tree .tree-note{margin:0;padding:8px 12px;border-top:1px solid var(--line);color:var(--mute);font-size:12px}
.pcell{cursor:copy}
.pcell .pdir{color:var(--mute)}
.pcell b{font-weight:650;color:var(--ink)}
.pcell code,.pcell{font-family:Consolas,"Courier New",monospace;font-size:12px;overflow-wrap:anywhere}
.selbox{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px}
.issue-strip{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:10px 0 0;padding:9px 12px;border:1px solid #e6d6b4;background:#fdf8ec;border-radius:8px;font-size:12.5px}
.issue-strip b{color:var(--warn)}
.issue-strip .issue-reasons{color:var(--ink)}
.issue-strip button{margin:0;min-height:30px;padding:4px 10px}
.card.clickable{cursor:pointer}
.card.clickable:hover{border-color:#e2c98a;background:#fdf8ec}
.renamed-block{margin:10px 0 0;border:1px solid #e2c98a;border-radius:8px;background:#fffdf6}
.renamed-block>summary{cursor:pointer;padding:9px 12px;font-weight:600;font-size:13px}
.renamed-block .scrollbox{max-height:40vh}
.tree-note-filter{margin:0 0 6px;color:var(--warn);font-size:12px}
.dirlink{text-decoration:underline dotted;text-underline-offset:3px;cursor:pointer}
.dirlink:hover{color:var(--ok)}
.dirlink.selected{color:var(--ok);font-weight:700}
.recovery{border:1px solid #cddfd5;border-radius:10px;background:#f6faf7;padding:12px 14px;margin:6px 0 14px}
.recovery h3{margin-top:0}
.recovery-legend{margin:0 0 10px;padding-left:18px;font-size:12.5px;color:var(--mute)}
.recovery-legend li{margin:3px 0}
.recovery-legend b{color:var(--ink)}
.manual-undo{margin:10px 0 0}
.manual-undo>summary{cursor:pointer;font-weight:600;font-size:13px}
.group-card-head{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline}
.group-card-head .g-name{font-size:14px;font-weight:700}
.group-card-head .muted{font-weight:400}
.row-action{font-size:11.5px;color:var(--mute);white-space:nowrap}
.undo-plan{margin:0 0 12px}
.undo-plan li{margin:2px 0}
.selbox .sel-summary{padding:4px 9px;border-radius:6px;background:var(--accent);color:var(--ok);font-weight:600}
.header-actions{display:flex;align-items:center;gap:10px}
button.header-link{background:transparent;border-color:#cbd8d2;color:var(--ink);margin:0;min-height:34px}
button.header-link:hover:not(:disabled){background:var(--accent);border-color:#9ebcb0}
@media (max-width:900px){.tree{grid-template-columns:minmax(0,1fr)}}
@media (max-width:700px){.outcome{grid-template-columns:repeat(2,minmax(0,1fr))}.recent button.chip{max-width:100%}}
</style>
</head>
<body>
<header><div class="masthead"><div class="brand"><div class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none" stroke="#edf7f1" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h9l3 3h12v12H4z"/><path d="M7 7h8l3 3h7M9 18h14M9 22h9"/></svg></div><div><h1>理巢 <span>NestTidy</span></h1><p>本地文件整理工作台 · 先预览，再执行</p></div></div><div class="header-actions"><span class="local-state">本地离线 · 试运行只读</span><button type="button" class="header-link" id="historyLink" onclick="openHistory()">任务历史</button></div></div></header>
<main>
<div class="tabs" id="tabs"><span class="tab active" role="tab" tabindex="0" aria-selected="true" id="tab-preview" aria-controls="panel-preview" data-tab="preview"><b>整理预览</b><small>看清会怎么变，再执行</small></span><span class="tab" role="tab" tabindex="-1" aria-selected="false" id="tab-dup" aria-controls="panel-dup" data-tab="dup"><b>重复文件</b><small>两阶段比对，点选删除</small></span><span class="tab" role="tab" tabindex="-1" aria-selected="false" id="tab-repair" aria-controls="panel-repair" data-tab="repair"><b>文件属性修复</b><small>只读 / 隐藏 / 网络来源标记</small></span><span class="tab" role="tab" tabindex="-1" aria-selected="false" id="tab-diag" aria-controls="panel-diag" data-tab="diag"><b>诊断与恢复</b><small>异常项、规则、恢复中心</small></span></div>
<section class="workspace-panel" aria-labelledby="workspaceTitle"><div class="workspace-heading"><h2 id="workspaceTitle">工作目录</h2><small>四个功能页共享源目录</small></div>
  <div class="workspace-flow">
    <div class="flow-node source-node"><div class="flow-step"><span>01</span><strong>选择源目录</strong></div><label for="root">源目录</label><input type="text" id="root" placeholder="把文件夹路径粘贴到这里，例如 F:\\私人定制\\【系列作品】" autocomplete="off" spellcheck="false"><p class="roothint" id="rootHint"></p><div class="recent" id="recentRoots" aria-label="最近使用过的目录"></div></div>
    <span class="flow-arrow" aria-hidden="true">→</span>
    <div class="flow-node process-node"><div class="flow-step"><span>02</span><strong>设置整理方式</strong></div><label for="mode">整理单位（仅整理预览）</label><select id="mode"><option value="batch">批量：子文件夹各自成包</option><option value="single">单个：整个文件夹算一包</option></select><p class="muted" id="modeHint"></p><label for="execMode">执行方式</label><select id="execMode"><option value="move">原地整理</option><option value="copy">复制到输出目录</option></select><div class="mode-card" id="modeCard" aria-live="polite"></div></div>
    <span class="flow-arrow" aria-hidden="true">→</span>
    <div class="flow-node destination-node"><div class="flow-step"><span>03</span><strong>确认输出位置</strong></div><label for="output">输出目录</label><input type="text" id="output" placeholder="例如 F:\\私人定制\\理巢输出_20261118" spellcheck="false" disabled aria-describedby="outputHint"><p id="outputHint" class="muted output-hint">原地整理会直接在源目录内调整文件位置。</p></div>
  </div>
  <div class="steps" id="steps"><span><b>1</b> 试运行，检查文件对照表</span><span><b>2</b> 确认方案后执行</span><span class="muted">试运行只读，不会改动磁盘文件</span></div></section>
<div class="msgbar" id="msgbar" role="status" aria-live="polite"><span class="muted" id="msg">粘贴源目录路径后点「试运行」——试运行只读，不会改动磁盘上的任何东西。</span></div>
<div class="panel" id="panel-preview" role="tabpanel" aria-labelledby="tab-preview"><section><h2>整理预览</h2>
  <div class="bar"><button onclick="makePlan()">试运行</button><button class="secondary" onclick="exportReport()">导出报告文件</button><button class="secondary" onclick="makeManual()">生成 PDF 手册</button><span class="sp"></span></div>
  <div class="pbar"><div class="pfill" id="planFill"></div></div><p class="muted" id="planProg">尚未试运行。扫描时显示已处理的文件数量。</p>
  <section id="summarySection" class="hidden"><div class="headline" id="headline"></div><div class="cards" id="cards"></div><div class="outcome hidden" id="outcome" aria-label="整理效果"></div><p class="muted outcome-note hidden" id="outcomeNote"></p>
  <div class="issue-strip hidden" id="issueStrip" role="status"></div>
  <details class="renamed-block hidden" id="renamedBlock"><summary id="renamedSummary">同名处理详情</summary><div class="scrollbox" id="renamedList"></div></details></section>
  <section id="previewSection" class="hidden"><div class="bar"><span class="chips" id="filters" style="margin:0"></span><span class="sp"></span><span class="muted" id="execModeSummary"></span><button id="execBtn" onclick="executePlan()">确认执行</button></div>
    <p class="muted" id="execHint" style="margin:0 0 4px"></p>
    <div class="task-progress idle" id="execProgress"><div class="pbar"><div class="pfill" id="execFill"></div></div><p class="muted" id="execProg">尚未开始。</p></div><div id="execResult" class="scrollbox"></div>
    <div class="task-progress idle" id="undoProgress"><div class="pbar"><div class="pfill" id="undoFill"></div></div><p class="muted" id="undoProg">尚未撤销。</p></div>
    <p class="muted">左列是现在的位置（相对资源包），右列是整理后的位置；「藏了 N 层」表示这个文件现在被 N 层壳文件夹压着。<b>双击任意一行</b>在资源管理器里打开它所在的目录，<b>单击路径</b>复制完整路径。</p><div class="preview-nav"><span class="chips" id="viewSwitch" role="group" aria-label="预览视图"><button type="button" class="chip active" data-view="table" aria-pressed="true">路径对照表</button><button type="button" class="chip" data-view="tree" aria-pressed="false">目录树对照</button></span><label for="groupSelect">资源包</label><select id="groupSelect"></select><button class="secondary" id="groupPrev">上一包</button><button class="secondary" id="groupNext">下一包</button><label for="groupJump">包序号</label><input type="number" id="groupJump" min="1" value="1"><button class="secondary" id="groupGo">跳转</button><span id="groupCount" class="muted"></span></div><div id="treeView" class="tree hidden" aria-live="polite"></div><div id="preview" class="scrollbox" tabindex="0" role="region" aria-label="整理前后对照"></div><div class="preview-nav" id="pageNav"><button class="secondary" id="pagePrev">上一页</button><button class="secondary" id="pageNext">下一页</button><span class="muted" id="pageCount" role="status"></span><label for="pageJump">跳至</label><input type="number" id="pageJump" min="1" value="1"><button class="secondary" id="pageGo">跳转</button></div></section>
  <section id="foldersSection" class="hidden"><h3>会被清掉的空文件夹</h3><p class="muted">只有文件被提走、文件夹真的变空之后才会删；非空目录一律保留。</p><div id="folders" class="scrollbox" tabindex="0" role="region" aria-label="空目录清单"></div></section>
</section></div>
<div class="panel hidden" id="panel-dup" role="tabpanel" aria-labelledby="tab-dup"><section><h2>重复文件</h2>
  <div class="bar"><label>初筛口径<select id="dupLevel"><option value="standard">标准（推荐）</option><option value="fast">快速</option><option value="deep">深度</option></select></label><label>删除方式<select id="delMode"><option value="recycle">移入回收站（可还原）</option><option value="purge">高级：彻底删除（不可撤销）</option></select></label><label>保留建议<select id="keepPolicy"><option value="shortest">路径最短（默认）</option><option value="oldest">修改时间最早</option><option value="newest">修改时间最新</option><option value="prefer_root">指定目录优先</option></select></label><input type="text" id="keepRoot" class="hidden" placeholder="优先保留此目录下的文件（完整路径）" aria-label="优先保留的目录"><button onclick="runDuplicate()">诊断重复文件</button><span class="sp"></span><span id="dupTools"></span><span class="muted" id="dupSelNote"></span></div>
  <p class="muted" id="dupLevelHint"></p>
  <p class="muted" id="keepHint"></p>
  <p class="muted">第一遍按你选的级别初筛，程序按大小和全文件内容的 SHA-256 内部签名复核（深度模式直接复用签名）：各真实重复子组独立显示，单例标成「复核剔除」，永不进入可删名单。逐个勾选要删的副本（每组至少留一份），再点删除——程序不会自己删任何东西。<b>右键任意一行</b>可在资源管理器里定位到那个文件。</p>
  <div class="pbar"><div class="pfill" id="dupFill"></div></div><p class="muted" id="dupProg">尚未诊断。</p>
  <div id="dupResult" class="scrollbox" tabindex="0" role="region" aria-label="重复文件清单"><p class="muted">尚未诊断。</p></div></section></div>
<div class="panel hidden" id="panel-repair" role="tabpanel" aria-labelledby="tab-repair"><section><h2>文件属性修复</h2>
  <p class="muted">只处理三类文件属性：<b>只读</b>、<b>普通隐藏</b>、<b>网络来源标记（Zone.Identifier）</b>。这些属性本身未必是异常——请只勾选你确实想清除的项目。清除网络来源标记后，Windows 打开这些下载文件时不再提示「来自网络」，请确认你了解这一点再勾选。这里不改 NTFS 访问权限，也不是通用的权限修复工具。</p>
  <div class="bar"><label><input type="checkbox" id="fixReadonly" style="width:auto"> 清除只读属性</label><label><input type="checkbox" id="fixHidden" style="width:auto"> 清除普通隐藏属性</label><label><input type="checkbox" id="fixZone" style="width:auto"> 清除 Zone.Identifier（网络来源标记）</label><button onclick="runRepair()">执行所选属性修复</button></div>
  <div class="pbar"><div class="pfill" id="repairFill"></div></div><p class="muted" id="repairProg">尚未开始。</p>
  <div id="repairResult" class="scrollbox"></div></section></div>
<div class="panel hidden" id="panel-diag" role="tabpanel" aria-labelledby="tab-diag"><section><h2>诊断与恢复</h2>
  <div class="bar"><button onclick="makePlan(true)">重新扫描异常项</button><button class="secondary" onclick="loadHistory()">刷新历史</button><span class="sp"></span><span class="muted">恢复中心只读取任务历史与日志；异常项与规则统计来自最近一次扫描。</span></div>
  <div class="recovery" id="recoveryCenter"><h3 id="historyTitle">恢复中心 · 任务与报告历史（最近 50 条）</h3>
    <ul class="recovery-legend">
      <li><b>原地整理</b>：按事务日志撤销，文件搬回原处、被清掉的空目录重建；撤销前先预检，列出哪些能恢复、哪些不能。</li>
      <li><b>重复副本移入回收站</b>：不在这里撤销，去 Windows 回收站右键「还原」即可放回原位置；清空回收站才真正释放空间。</li>
      <li><b>彻底删除</b>：无法恢复，日志只保留记录。</li>
      <li><b>复制到输出目录</b>：源目录没动过，不需要撤销；想收回空间就删掉输出目录。复制中断过的任务可以从这里「续跑」。</li>
    </ul>
    <div id="history" class="scrollbox"></div>
    <details class="manual-undo"><summary>按事务日志路径撤销（历史列表之外的任务）</summary>
      <label for="manualUndoPath">事务日志路径</label><div class="row"><input id="manualUndoPath" type="text" placeholder="粘贴 transaction_log.jsonl 的完整路径"><button class="secondary" id="manualUndoBtn">预检并撤销</button></div></details>
    <div class="task-progress idle"><div class="pbar"><div class="pfill" id="historyUndoFill"></div></div><p class="muted" id="historyUndoProg">尚未撤销。</p></div><div id="historyUndoResult" class="scrollbox"></div></div>
  <h3 id="issuesTitle">异常项（这些文件不会被动）</h3><div id="issues" class="scrollbox" tabindex="0" role="region" aria-label="异常项清单"></div>
  <h3>规则分类计数与边界检查</h3><div id="ruleStats" class="scrollbox"></div><div id="boundaryNote"></div>
  <h3>健康检查</h3><div id="health"></div></section></div>
</main>
<div class="overlay hidden" id="overlay"><div class="dialog" role="dialog" aria-modal="true" aria-labelledby="dialogTitle" aria-describedby="dialogBody" id="dialogBox">
  <h3 class="dtitle" id="dialogTitle"></h3><div class="dbody" id="dialogBody"></div>
  <div class="dactions"><button class="secondary dno">取消</button><button class="dok">确认</button></div>
</div></div>
<script>
let currentPlanId = null, lastPlan = null, lastDup = null, filterMode = 'all', busy = false, planExecuted = false, planMode = null;
const root = document.getElementById('root'), mode = document.getElementById('mode'), output = document.getElementById('output');
const execMode = document.getElementById('execMode'), dupLevel = document.getElementById('dupLevel'), delMode = document.getElementById('delMode');
const fixReadonly = document.getElementById('fixReadonly');
const fixHidden = document.getElementById('fixHidden');
const fixZone = document.getElementById('fixZone');

const ISSUE_TEXT = {
  DOWNLOAD_IN_PROGRESS:'下载还没完成，先不动', SKIPPED_SYMLINK:'符号链接，不跟随不处理',
  SKIPPED_REPARSE_POINT:'目录联接（junction），不进入', SKIPPED_SYSTEM_FILE:'系统文件，跳过',
  SKIPPED_NESTTIDY_OUTPUT:'理巢自己的报告/输出/隔离目录，跳过', IGNORED_ROOT_FILE:'批量模式下的散落文件，原地不动',
  SOURCE_MISSING:'源文件不在了', SOURCE_CHANGED:'计划生成后文件被改过，本次跳过',
  TARGET_CONFLICT:'目标位置已有文件，不覆盖', PERMISSION_DENIED:'没有权限', FILE_LOCKED:'文件被别的程序占用',
  OUT_OF_BOUND:'目标跑到整理范围之外了，已拦截', RMDIR_SKIPPED_NON_EMPTY:'文件夹不是空的，保留'
};
function esc(s){return String(s ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function fmtBytes(n){n=Number(n||0);if(!n)return '0 B';const u=['B','KB','MB','GB','TB'];let i=0,v=n;while(v>=1024&&i<u.length-1){v/=1024;i++;}return (i?(v.toFixed(1)):(v.toFixed(0)))+' '+u[i];}
function fmtCount(n){return Number(n||0).toLocaleString('zh-CN');}
// 路径分三段显示：目录段灰色、文件名加粗；超过 5 段时中间用「…」收起，首尾各留两段，避免长路径把表格撑高。
function splitPath(p){
  const parts = String(p ?? '').split(/ › |\\\\/).filter(x=>x!=='');
  const name = parts.length ? parts.pop() : '';
  let shown = parts;
  if(parts.length > 4){ shown = parts.slice(0,2).concat(['…'], parts.slice(-2)); }
  return {dir: shown, name: name};
}
function pathCell(p, full){
  const s = splitPath(p);
  const head = s.dir.length ? '<span class="pdir">'+esc(s.dir.join(' › '))+' › </span>' : '';
  const title = full ? ' title="'+esc(full)+'"' : (p && String(p).length > 60 ? ' title="'+esc(p)+'"' : '');
  return '<code class="pcell"'+title+(full ? ' data-copy="'+esc(full)+'"' : '')+'>'+head+'<b>'+esc(s.name)+'</b></code>';
}
function fileName(p){const s=String(p);return s.slice(Math.max(s.lastIndexOf('\\\\'),s.lastIndexOf('/'))+1)||s;}
function issueText(code,message){return ISSUE_TEXT[code] || message || code || '';}
async function api(path, body){
  const res = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
  const data = await res.json();
  if(!res.ok) throw new Error(data.error || res.statusText);
  return data;
}
function say(text, isError){
  const bar = document.getElementById('msgbar'), el = document.getElementById('msg');
  el.textContent = text;
  bar.className = 'msgbar' + (isError ? ' error' : '');
}
function setBusy(on){
  if(busy === on) return;
  busy = on;
  document.querySelectorAll('button').forEach(b=>{ if(!b.classList.contains('dok') && !b.classList.contains('dno')) b.disabled = on || b.dataset.pageDisabled === 'true'; });
  if(!on){
    refreshDupControls();
    if(lastPlan){refreshGroupNav();pageControls(previewTotal,previewOffset,previewLoading);}
    const btn = document.getElementById('execBtn');
    if(btn && lastPlan && !planExecuted && planMode !== execMode.value) btn.disabled = true;  // 执行方式漂移后保持禁用
  }
}
function guard(fn){
  return async function(...args){
    if(busy){ say('上一步还在执行，请勿重复操作。',true); return; }
    setBusy(true);
    try{ await fn.apply(this, args); }
    finally{ setBusy(false); }
  };
}
const PHASE_LABEL = {扫描:'扫描目录', 计划:'生成计划', 报告:'导出报告', 执行:'执行整理', 撤销:'撤销整理', 修复:'修复属性', 去重:'重复文件'};
function renderProgress(d, fill, text){
  // 终态只读后端的 status：前端不根据「有没有抛异常」自己判定成功。
  if(d.status === 'ok'){
    fill.classList.remove('failed','indeterminate'); fill.style.width = '100%';
  }else if(d.status === 'failed'){
    fill.classList.remove('indeterminate'); fill.classList.add('failed');
  }else if(d.total){
    fill.classList.remove('indeterminate');
    fill.style.width = Math.min(100, Math.round(d.done / d.total * 100)) + '%';
  }else{
    // total=0 是总量未知：流动条表示在工作，不画假百分比。
    fill.classList.add('indeterminate');
  }
  const pct = d.total ? Math.round(d.done / d.total * 100) : 0;
  const count = d.total ? d.done + ' / ' + d.total + ' · ' + pct + '%' : (d.done ? '已处理 ' + d.done + ' 个' : '正在准备');
  const phase = PHASE_LABEL[d.phase] || d.phase || '处理中';
  const tail = d.status === 'failed' ? ' · 失败：' + (d.note || '请看上方提示')
    : d.status === 'ok' ? ' · 完成' : ' · 请勿重复操作';
  text.textContent = phase + '：' + count + (d.label ? ' · ' + d.label : '') + tail;
  if(d.status === 'failed') text.className = 'error';
  else text.className = 'muted';
}
function trackProgress(fillId, textId){
  const key = 'p' + Math.random().toString(36).slice(2), fill = document.getElementById(fillId), text = document.getElementById(textId);
  const region = fill.closest('.task-progress');
  if(region) region.classList.remove('idle');
  fill.classList.remove('failed','indeterminate'); fill.style.width = '0';
  let transportFailed = false;
  const tick = () => fetch('/api/progress?key=' + key).then(r => r.json()).then(d => {
    if(!transportFailed) renderProgress(d, fill, text);
    else if(d.status === 'failed' || d.status === 'ok') renderProgress(d, fill, text);
  }).catch(() => {});
  const timer = setInterval(tick, 300); tick();
  const fail = () => {
    // 请求没有拿到服务端响应（断网/代理/服务退出）时，后端不可能写终态。
    // 这里只兜底“传输失败”，不把正常响应自行判成成功。
    transportFailed = true;
    clearInterval(timer);
    fill.classList.remove('indeterminate'); fill.classList.add('failed');
    text.className = 'error';
    text.textContent = '请求未完成：未收到服务端的最终进度，请查看上方错误信息。';
    tick();
  };
  return {key: key, fail: fail, stop: () => { clearInterval(timer); if(!transportFailed) tick(); }};
}
function showModal(opts){
  return new Promise(resolve=>{
    const ov = document.getElementById('overlay'), box = document.getElementById('dialogBox');
    box.querySelector('.dtitle').textContent = opts.title || '请确认';
    box.querySelector('.dbody').innerHTML = opts.body || '';
    const okBtn = box.querySelector('.dok'), noBtn = box.querySelector('.dno');
    okBtn.textContent = opts.confirmText || '确认';
    okBtn.className = 'dok' + (opts.danger ? ' danger' : '');
    const previousFocus = document.activeElement;
    function close(v){
      ov.classList.add('hidden'); okBtn.onclick=noBtn.onclick=ov.onclick=null;
      document.removeEventListener('keydown', onKey);
      if(previousFocus && !previousFocus.disabled) previousFocus.focus();
      resolve(v);
    }
    function onKey(e){
      if(e.key==='Escape'){ e.preventDefault(); close(false); }
      if(e.key==='Tab'){
        e.preventDefault();
        if(document.activeElement===okBtn) noBtn.focus(); else okBtn.focus();
      }
    }
    okBtn.onclick = ()=>close(true); noBtn.onclick = ()=>close(false);
    ov.onclick = e=>{ if(e.target===ov) close(false); };
    document.addEventListener('keydown', onKey);
    ov.classList.remove('hidden');
    if(opts.danger) noBtn.focus(); else okBtn.focus();
  });
}
let rootFree = null;   // 源目录所在盘可用空间（validate-root 返回），null = 未知
let recentRoots = [];
async function validateRoot(){
  const hint = document.getElementById('rootHint');
  const raw = root.value.trim();
  if(!raw){ hint.textContent = ''; hint.className='roothint'; rootFree = null; renderRecent(); renderModeCard(); return; }
  try{
    const data = await api('/api/validate-root',{path:raw});
    rootFree = (typeof data.free_bytes === 'number') ? data.free_bytes : null;
    if(data.ok){ hint.textContent = '✓ 目录存在'+(data.resolved && data.resolved!==raw ? '：'+data.resolved : '')+(rootFree!==null ? '（所在盘剩余 '+fmtBytes(rootFree)+'）' : ''); hint.className='roothint ok'; }
    else { hint.textContent = '✗ '+data.error; hint.className='roothint err'; }
  }catch(e){ rootFree = null; hint.textContent = '✗ '+e.message; hint.className='roothint err'; }
  renderRecent(); renderModeCard();
}
function cleanPath(v){ return String(v||'').trim().replace(/^["']+/,'').replace(/["']+$/,''); }
function dropPath(e){
  e.preventDefault(); e.stopPropagation();
  let p = '';
  try{ p = e.dataTransfer.getData('text/uri-list') || e.dataTransfer.getData('text/plain') || ''; }catch(_){}
  if(p.indexOf('file://')===0){
    p = decodeURIComponent(p.slice(7).replace(/^\\/([A-Za-z]:)/,'$1'));
  }
  p = cleanPath(p);
  if(p){ root.value = p; validateRoot(); say('已填入拖入的目录：'+p+'。点「试运行」看看会怎么变。'); }
}
root.addEventListener('blur', ()=>{ if(root.value!==root.value.trim() || /^["']/.test(root.value)) root.value = cleanPath(root.value); validateRoot(); });
root.addEventListener('dragover', e=>{ e.preventDefault(); });
root.addEventListener('drop', dropPath);
root.addEventListener('keydown', e=>{ if(e.key==='Enter'){ e.preventDefault(); makePlan(); } });
output.addEventListener('blur', ()=>{ output.value = cleanPath(output.value); renderModeCard(); });
output.addEventListener('change', renderModeCard);

// 最近目录：只列出成功用过的目录（服务端配置），点击即填入；× 只从列表移除，不动磁盘。
async function refreshRecent(){
  try{
    const data = await fetch('/api/config').then(r=>r.json());
    recentRoots = Array.isArray(data.recent_roots) ? data.recent_roots : [];
  }
  catch(_){ recentRoots = []; }
  renderRecent();
}
function samePath(a, b){ return cleanPath(a).replace(/[\\/]+$/,'').toLowerCase() === cleanPath(b).replace(/[\\/]+$/,'').toLowerCase(); }
function renderRecent(){
  const box = document.getElementById('recentRoots');
  if(!recentRoots.length){ box.innerHTML = ''; return; }
  box.innerHTML = '<span class="recent-label">最近：</span>' + recentRoots.map(p =>
    '<button type="button" class="chip'+(samePath(p, root.value)?' current':'')+'" data-recent="'+esc(p)+'" title="点此填入：'+esc(p)+'">'+esc(p)+'</button>'
    + '<button type="button" class="rm" data-forget="'+esc(p)+'" title="从最近目录移除（不影响磁盘）" aria-label="移除最近目录 '+esc(p)+'">×</button>'
  ).join('');
  box.querySelectorAll('[data-recent]').forEach(b=>b.addEventListener('click', ()=>{ root.value = b.dataset.recent; root.focus(); validateRoot(); say('已填入最近使用的目录，点「试运行」重新扫描。'); }));
  box.querySelectorAll('[data-forget]').forEach(b=>b.addEventListener('click', ()=>forgetRecent(b.dataset.forget)));
}
async function forgetRecent(p){
  try{ const data = await api('/api/config/recent',{path:p}); recentRoots = Array.isArray(data.recent_roots) ? data.recent_roots : []; renderRecent(); }
  catch(e){ say('移除最近目录失败：'+e.message, true); }
}

// 整理方式说明卡：用一句话讲清两种方式的后果，并把「目标盘剩余 / 预计占用」摆在选项旁边。
function renderModeCard(){
  const card = document.getElementById('modeCard');
  const isCopy = execMode.value === 'copy';
  const est = (lastPlan && lastPlan.estimated_space) ? lastPlan.estimated_space : 0;
  const free = (lastPlan && typeof lastPlan.target_free_bytes === 'number' && planMode === execMode.value) ? lastPlan.target_free_bytes
    : (isCopy ? null : rootFree);
  const freeText = free === null ? '未知' : fmtBytes(free);
  if(isCopy){
    card.innerHTML = '<div class="mc-title">复制到输出目录：源目录一个字节都不改</div>'
      + '<p class="mc-desc">把整理好的副本写进输出目录，原目录和里面的空壳文件夹原样保留。适合第一次用、想先看结果，或原目录还要留着继续做种。</p>'
      + '<dl><dt>预计多占</dt><dd>'+(est ? fmtBytes(est)+'（按当前计划里的文件体积）' : '试运行后按文件体积计算')+'</dd>'
      + '<dt>目标盘剩余</dt><dd>'+(cleanPath(output.value) ? esc(cleanPath(output.value))+' · ' : '')+freeText+'</dd>'
      + '<dt>怎么回退</dt><dd>删掉输出目录即可</dd></dl>'
      + (free !== null && est && free < est ? '<p class="mc-warn">目标盘剩余空间小于预计占用，复制可能中途失败。</p>' : '');
  } else {
    card.innerHTML = '<div class="mc-title">原地整理：直接在源目录里换位置</div>'
      + '<p class="mc-desc">文件在资源包内部移动，因此变空的壳文件夹会被清掉。真正省掉层级，但源目录会变；执行前会再确认一次，执行后可按事务日志撤销。</p>'
      + '<dl><dt>适合</dt><dd>已看过预览、确认结果没问题、想真正省掉层级</dd>'
      + '<dt>空间</dt><dd>不额外占空间' + (free !== null ? '（所在盘剩余 '+freeText+'）' : '') + '</dd>'
      + '<dt>撤销</dt><dd>按事务日志逐条还原；清掉的空壳文件夹会重建</dd></dl>'
      + '<p class="mc-ok">不会移动或删除任何文件内容；只是换位置或改名。</p>';
  }
}
const MODE_HINTS = {
  batch: '批量模式：源目录下每个子文件夹视为一个独立资源包，文件最多提到各自资源包根部，不会跨包移动。',
  single: '单个模式：整个源目录当成一个资源包，文件最高提到源目录根部。'
};
const DUP_LEVEL_HINTS = {
  standard: '标准：大小 + 首尾各 1MB 哈希初筛，再自动全文件 SHA-256 复核（推荐）。',
  fast: '快速：大小 + 文件名初筛，同内容异名可能漏检；候选由第二遍全量哈希复核。',
  deep: '深度：直接全文件 SHA-256，最慢但一步到位，不再复核。'
};
const DEL_MODE_HINTS = {
  recycle: '移入回收站：可在回收站里还原；清空回收站才真正释放空间。',
  purge: '彻底删除：立即释放空间，不可撤销，需二次确认。'
};
function updateSelectHints(){
  document.getElementById('modeHint').textContent = MODE_HINTS[mode.value] || '';
  document.getElementById('dupLevelHint').textContent = (DUP_LEVEL_HINTS[dupLevel.value]||'') + ' ' + (DEL_MODE_HINTS[delMode.value]||'');
}
mode.addEventListener('change', updateSelectHints);
dupLevel.addEventListener('change', updateSelectHints);
delMode.addEventListener('change', updateSelectHints);
updateSelectHints();
async function makePlanInner(stay){
  const isCopy = execMode.value === 'copy';
  if(isCopy && !cleanPath(output.value)){ say('复制方式要先填输出目录，再点试运行。',true); return; }
  say('正在扫描并生成试运行计划（只读，不改磁盘）...');
  previewRequest++;
  const prog = trackProgress('planFill','planProg');
  try{
    const data = await api('/api/plan',{selected_root:cleanPath(root.value),mode:mode.value,output_root:isCopy?(cleanPath(output.value)||null):null,view:'summary',progress_key:prog.key});
    currentPlanId = data.plan_id; lastPlan = data; planExecuted = false; planMode = isCopy ? 'copy' : 'move';
    ['execProgress','undoProgress'].forEach(id=>document.getElementById(id).classList.add('idle'));
    renderPlan(data); if(!stay){setTab('preview');}
    document.getElementById('steps').classList.add('hidden');
    say('计划已生成：文件 '+data.mapping_count+' 个，操作 '+data.operation_count+' 个，异常 '+(data.issue_total||0)+' 个。磁盘上还没有任何改动。');
    refreshRecent(); renderModeCard();
  }catch(e){
    invalidatePlan();
    say('生成计划失败：'+e.message+'（上一份计划已失效，不再可执行）',true);
    prog.fail();
  }finally{
    prog.stop();
  }
}
const makePlan = guard(makePlanInner);
function invalidatePlan(){
  previewRequest++; previewGroups=[]; previewGroup=-1; previewOffset=0;
  currentPlanId = null; lastPlan = null; planExecuted = false; planMode = null;
  ['summarySection','previewSection','foldersSection'].forEach(id=>document.getElementById(id).classList.add('hidden'));
}
function renderPlan(plan){
  filterMode='all'; dirFilter=''; renderDirChip();
  previewGroups=[]; previewGroup=-1; previewOffset=0;   // 旧计划的包列表作废，避免切视图时拿旧包请求新计划
  const v = plan.display.readable;
  document.getElementById('summarySection').classList.remove('hidden');
  document.getElementById('headline').innerHTML = esc(v.headline);
  document.getElementById('cards').innerHTML = v.cards.map(c=>'<div class="card"><div class="metric-label">'+esc(c.label)+'</div><b>'+esc(c.value)+'</b><span>'+esc(c.hint)+'</span></div>').join('');
  renderOutcome(v.outcome);
  renderRenamedBlock(v);
  renderIssueStrip(plan, v);
  document.getElementById('previewSection').classList.remove('hidden');
  setView('table');
  document.getElementById('filters').innerHTML = [
    ['all','全部 '+v.counts.total],
    ['changed','只看会变的 '+v.counts.changed],
    ['renamed','只看改名 '+v.counts.renamed],
    ['same','只看原地不动 '+(v.counts.total-v.counts.changed)]
  ].map(x=>'<button type="button" class="chip'+(x[0]===filterMode?' active':'')+'" aria-pressed="'+(x[0]===filterMode)+'" data-f="'+x[0]+'">'+esc(x[1])+'</button>').join('');
  document.querySelectorAll('#filters .chip').forEach(el=>el.addEventListener('click',()=>setFilter(el.dataset.f)));
  initPreviewGroups();
  document.getElementById('foldersSection').classList.add('hidden');
  document.getElementById('folders').innerHTML='';
  if(v.folders.length){
    document.getElementById('foldersSection').classList.remove('hidden');
    mountPagedRows('folders',v.folders,['资源包','会被清掉的文件夹','层级'],
      f=>'<tr data-open="'+esc(f.full_path||'')+'"><td>'+esc(f.root_name)+'</td><td>'+pathCell(f.path)+'</td><td>第 '+f.depth+' 层</td></tr>',{total:v.folder_total});
  } else if (v.output_root) {
    document.getElementById('foldersSection').classList.remove('hidden');
    document.getElementById('folders').innerHTML = '<p class="muted">这次是复制到输出目录，源目录里的空壳会原样保留，所以没有要清的空文件夹。想连空壳一起清掉，就用 move 模式执行。</p>';
  }
  const d = plan.display;
  document.getElementById('ruleStats').innerHTML = '<p class="muted">口径：R0 = 删空目录条数；R1–R5 = 命中该规则的文件条数（一个文件可命中多条）。</p>'
    + table(d.rule_rows, ['rule','name','count'], ['规则','说明','条数']);
  const b = d.boundary;
  document.getElementById('boundaryNote').innerHTML = '<p>已校验 <b>'+b.checked+'</b> 条文件操作，目标越界 <b>'+b.out_of_bound+'</b> 条；边界口径：'+esc(b.label)+'。</p>';
  mountPagedRows('issues',plan.issues,['文件','为什么跳过','代码','状态'],
    i=>'<tr><td>'+pathCell(i.path)+'</td><td>'+esc(issueText(i.code,i.message))+'</td><td class="muted">'+esc(i.code)+'</td><td>'+esc(i.final_status)+'</td></tr>',{total:plan.issue_total,empty:'没有异常项。'});
  updateExecPanel(v);
  const issueCard = document.querySelector('#cards .card:nth-child(7)');
  if(issueCard){
    issueCard.classList.add('clickable'); issueCard.setAttribute('role','button'); issueCard.tabIndex = 0; issueCard.title = '点击查看异常项清单';
    const open = ()=>openIssues();
    issueCard.onclick = open;
    issueCard.onkeydown = e=>{ if(e.key==='Enter' || e.key===' '){ e.preventDefault(); open(); } };
  }
}
// 异常集中入口：预览页直接给出「哪些地方需要注意」，一键跳到完整清单（清单仍只在诊断页维护一份）。
function openIssues(){
  setTab('diag');
  const title = document.getElementById('issuesTitle');
  if(title) title.scrollIntoView({block:'start'});
}
function renderIssueStrip(plan, v){
  const strip = document.getElementById('issueStrip');
  const total = plan.issue_total || 0;
  if(!total){ strip.classList.add('hidden'); strip.innerHTML=''; return; }
  const reasons = (v.issue_summary||[]).map(item=>esc(issueText(item.code,item.message))+' <b>×'+item.count+'</b>').join('、');
  const more = (v.issue_summary||[]).length < total && (v.issue_summary||[]).reduce((a,i)=>a+i.count,0) < total ? ' 等' : '';
  strip.innerHTML = '<span><b>'+fmtCount(total)+' 个文件不会被整理</b>：<span class="issue-reasons">'+(reasons||'见清单')+more+'</span></span>'
    + '<button type="button" class="secondary" onclick="openIssues()">查看全部异常项</button>';
  strip.classList.remove('hidden');
}
// 同名处理可视化：撞名文件从哪来、最后叫什么、依据哪条规则；超过样例上限的提示去对照表「只看改名」。
function renderRenamedBlock(v){
  const block = document.getElementById('renamedBlock'), list = document.getElementById('renamedList'), summary = document.getElementById('renamedSummary');
  const samples = v.renamed_samples || [];
  const total = v.counts.renamed || 0;
  if(!total || !samples.length){ block.classList.add('hidden'); return; }
  summary.textContent = '同名处理详情：'+fmtCount(total)+' 个文件撞名，已用来源目录做前缀区分（显示前 '+samples.length+' 个）';
  list.innerHTML = '<table><thead><tr><th>资源包</th><th>原来在哪</th><th>整理后叫什么</th><th>依据</th></tr></thead><tbody>'
    + samples.map(r=>'<tr data-copy="'+esc(r.before)+'"><td>'+esc(r.root_name)+'</td><td>'+pathCell(r.before)+'</td><td>'+pathCell(r.after)+' <span class="badge warn">改名</span></td><td>'+esc(r.why)+'</td></tr>').join('')
    + '</tbody></table>'
    + (total>samples.length ? '<p class="muted">还有 '+(total-samples.length)+' 个未列出：在路径对照表里点「只看改名」可逐页核对。</p>' : '');
  block.classList.remove('hidden');
}
function rowHtml(g,r){
  const tag = r.renamed ? ' <span class="badge warn">改名</span>' : '';
  const depth = r.depth>=2 ? ' <span class="depth">藏了 '+r.depth+' 层</span>' : '';
  const SEP = String.fromCharCode(92);
  const beforeParts = String(r.before).split(' › ').join(SEP);
  const afterParts = String(r.after).split(' › ').join(SEP);
  const open = g.root_path ? g.root_path + SEP + beforeParts : '';
  // 整理后的完整路径：copy 模式落在「输出目录\同名资源包」下，与对照表的相对口径一致。
  const afterBase = lastPlan && lastPlan.output_root ? lastPlan.output_root + SEP + (g.root_path ? g.root_path.split(SEP).pop() : '') : g.root_path;
  const afterFull = afterBase ? afterBase + SEP + afterParts : '';
  return '<tr data-row data-open="'+esc(open)+'" data-changed="'+(r.changed?'1':'0')+'" data-renamed="'+(r.renamed?'1':'0')+'">'
    + '<td>'+pathCell(r.before, open)+depth+'</td><td>'+pathCell(r.after, afterFull)+tag+'</td><td>'+esc(r.action)+'</td>'
    + '<td>'+esc(r.rules.join('；')||'—')+'</td><td>'+esc(r.why)+'</td><td>'+esc(r.size)+'</td></tr>';
}
// 整理效果：层级、含文件的目录数、文件数守恒、同名处理、覆盖 0。数字全部来自冻结计划的映射，不在前端重算。
function renderOutcome(o){
  const box = document.getElementById('outcome'), note = document.getElementById('outcomeNote');
  if(!o){ box.classList.add('hidden'); note.classList.add('hidden'); return; }
  const pair = (a, b)=> '<b><span class="before">'+fmtCount(a)+'</span><span class="arrow">→</span><span class="after">'+fmtCount(b)+'</span></b>';
  const single = (v, suffix)=> '<b><span class="after">'+fmtCount(v)+(suffix||'')+'</span></b>';
  const metrics = [
    ['文件层级（最深）', pair(o.depth_before, o.depth_after), '文件离资源包根部最多隔几层文件夹'],
    ['含文件的目录', pair(o.dirs_before, o.dirs_after), '只数装着文件的目录；纯空壳另算'],
    ['文件数量', pair(o.files, o.files), '整理前后必须一个不少'],
    ['同名处理', single(o.renamed), '撞名时加来源目录前缀，绝不覆盖'],
    ['覆盖已有文件', single(o.overwrites), '规则保证：目标已有文件就改名或跳过'],
  ];
  box.innerHTML = metrics.map(m=>'<div><div class="metric-label">'+esc(m[0])+'</div>'+m[1]+'<span>'+esc(m[2])+'</span></div>').join('');
  box.classList.remove('hidden');
  note.textContent = o.note || '';
  note.classList.remove('hidden');
}
// 预览视图：路径对照表（逐文件）与目录树对照（按包，两棵树并排）。目录树按需向后端取，切换资源包时重取。
// 点目录树里的某个目录 → 切回对照表并只看「直接放在该目录下」的文件（dir 过滤在服务端按映射算，不读盘）。
let viewMode = 'table', treeRequest = 0, dirFilter = '';
function setDirFilter(path){
  dirFilter = path || '';
  setView('table');
  renderDirChip();
  if(lastPlan && previewGroup>=0) showPreviewPage(0);
}
function renderDirChip(){
  let chip=document.getElementById('dirChip');
  if(!dirFilter){ if(chip)chip.remove(); return; }
  if(!chip){ chip=document.createElement('button'); chip.type='button'; chip.id='dirChip'; chip.className='chip active'; chip.setAttribute('aria-pressed','true'); document.getElementById('filters').appendChild(chip); }
  const parts=dirFilter.split(/[\\/]/);
  chip.textContent='只看目录：'+(parts.length>2?'… / '+parts.slice(-2).join(' / '):dirFilter)+' ×';
  chip.title='只显示直接位于「'+dirFilter+'」下的文件；点击清除';
  chip.onclick=()=>{ dirFilter=''; chip.remove(); if(lastPlan && previewGroup>=0) showPreviewPage(0); };
}
document.getElementById('treeView').addEventListener('click', e=>{
  const link=e.target.closest('[data-dir]');
  if(!link) return;
  e.preventDefault();
  setDirFilter(link.dataset.dir);
  say(dirFilter ? '对照表已只显示「'+dirFilter+'」直接包含的文件；点筛选条上的「只看目录」标签可清除。' : '已清除目录过滤。');
});
function setView(v){
  viewMode = v === 'tree' ? 'tree' : 'table';
  document.querySelectorAll('#viewSwitch .chip').forEach(b=>{
    const on = b.dataset.view === viewMode;
    b.classList.toggle('active', on); b.setAttribute('aria-pressed', on?'true':'false');
  });
  const tree = document.getElementById('treeView');
  tree.classList.toggle('hidden', viewMode!=='tree');
  document.getElementById('preview').classList.toggle('hidden', viewMode==='tree');
  document.getElementById('pageNav').classList.toggle('hidden', viewMode==='tree');
  if(viewMode==='tree') renderTree();
  else if(lastPlan && previewGroup>=0) showPreviewPage(previewOffset);   // 回到表格视图时补拉当前页
}
document.querySelectorAll('#viewSwitch .chip').forEach(b=>b.addEventListener('click', ()=>setView(b.dataset.view)));
async function renderTree(){
  const box = document.getElementById('treeView');
  const g = previewGroups[previewGroup];
  if(!g){ box.innerHTML = '<p class="muted">当前筛选下没有资源包。</p>'; return; }
  const req = ++treeRequest;
  box.innerHTML = '<p class="muted">正在生成「'+esc(g.root_name)+'」的目录树对照…</p>';
  try{
    const data = await api('/api/plan/tree',{plan_id:currentPlanId,root:g.root_path});
    if(req !== treeRequest) return;   // 用户已切到别的包，丢弃过期响应
    box.innerHTML = treeSide('整理前', data.before, data, 'before') + treeSide('整理后', data.after, data, 'after');
  }catch(e){ if(req === treeRequest) box.innerHTML = '<p class="error">'+esc(e.message)+'</p>'; }
}
function treeParent(path){ const i = Math.max(path.lastIndexOf(String.fromCharCode(92)), path.lastIndexOf('/')); return i > 0 ? path.slice(0, i) : ''; }
function treeSide(title, side, data, which){
  const nodes = {}, order = [];
  side.dirs.forEach(d=>{ nodes[d.path || ''] = {d:d, children:[]}; order.push(d.path || ''); });
  if(!nodes['']){ nodes[''] = {d:{path:'', depth:0, files:0}, children:[]}; order.unshift(''); }   // 根目录自身不放文件时也要有根节点，两栏才有共同起点
  order.forEach(key=>{ const parent = treeParent(key); if(key && nodes[parent]) nodes[parent].children.push(nodes[key]); });
  if(which==='after' && data.mode==='move'){
    // 整理前会因此变空的目录，在整理后一栏以灰色划线幽灵条目保留位置，两栏才能逐项对照。
    (data.before.dirs||[]).filter(d=>d.moving && d.moving>=d.files).forEach(d=>{
      let parent = treeParent(d.path);
      while(parent && !nodes[parent]) parent = treeParent(parent);
      const ghost = {d:{path:d.path, depth:d.depth, files:0, ghost:true, name:d.path.split(/[\\/]/).pop()}, children:[]};
      nodes[parent || ''].children.push(ghost);
    });
  }
  // 「只看会变的 / 只看改名 / 只看原地不动」对树同样生效：隐藏无关目录但保留其祖先，层级关系不断。
  const nodeChanged = n=>((n.d.moving||0)+(n.d.arriving||0))>0;
  const nodeRenamed = n=>(n.d.renamed||0)>0;
  // 「只看原地不动」= 该目录里直接放着位置和名字都不变的文件（与对照表「原地不动」行同一口径）
  const nodeSame = n=>(n.d.files-((n.d.moving||0)+(n.d.arriving||0)))>0;
  const mark = new Map();
  const keep = n=>{
    if(mark.has(n)) return mark.get(n);
    const self = filterMode==='changed' ? nodeChanged(n) : filterMode==='renamed' ? nodeRenamed(n) : filterMode==='same' ? nodeSame(n) : true;
    const result = self || (filterMode!=='all' && n.children.some(c=>keep(c)));
    mark.set(n, result);
    return result;
  };
  const filterNote = filterMode==='all' ? '' : '<p class="tree-note-filter">'+(filterMode==='changed'?'仅显示有文件换位置的目录':filterMode==='renamed'?'仅显示有文件改名的目录':'仅显示直接放有「原地不动」文件的目录')+'（层级保留，可切回「全部」）</p>';
  const renderNode = (node, depth)=>{
    if(!keep(node)) return '';
    const d = node.d;
    const isRoot = !d.path;
    const label = isRoot ? esc(data.root_name)+(which==='after' && data.mode==='copy' ? '（输出目录中的副本）' : '') : esc(d.path.split(/[\\/]/).pop());
    const badge = which==='before'
      ? (d.moving ? (d.moving>=d.files ? ' <span class="badge warn">将变空</span>' : ' <span class="badge warn">'+d.moving+' 个移出</span>') : '')
      : (d.arriving ? ' <span class="badge ok">'+d.arriving+' 个移入</span>' : '');
    const names = (data.show_names && d.names && d.names.length) ? '<div class="names">'+d.names.map(n=>esc(n)).join(' · ')+(d.files>d.names.length?' · …':'')+'</div>' : '';
    const linkLabel = isRoot ? esc(data.root_name)+(which==='after' && data.mode==='copy' ? '（输出目录中的副本）' : '') : esc(d.path.split(/[\\/]/).pop());
    const inner = d.ghost ? '<span class="dir ghost">'+esc(d.name)+'</span><span class="cnt">已清掉的空壳</span>'
      : '<span class="dir"><a href="#" class="dirlink'+(which==='before' && dirFilter===d.path?' selected':'')+'" data-dir="'+esc(d.path)+'" title="点此在对照表里只看这个目录直接包含的文件">'+linkLabel+'</a></span>'+(d.files ? '<span class="cnt">'+fmtCount(d.files)+' 个文件</span>' : '')+badge+names;
    if(!node.children.length) return '<li>'+inner+'</li>';
    return '<li><details'+(depth<2?' open':'')+'><summary>'+inner+'</summary><ul>'+node.children.map(c=>renderNode(c, depth+1)).join('')+'</ul></details></li>';   // 默认展开两层：套娃结构一眼可见
  };
  const roots = order.map(k=>nodes[k]).filter(n=>!(n.d.path && nodes[treeParent(n.d.path)]));
  const truncated = side.truncated ? '<p class="tree-note">目录太多，只列出前 '+side.dirs.length+' 个（共 '+fmtCount(side.total)+' 个）；完整清单请用路径对照表。</p>' : '';
  const body = roots.map(n=>renderNode(n, 0)).join('');
  return '<div><h4>'+title+' · 最深 '+side.max_depth+' 层</h4><div class="tree-body">'+filterNote+'<ul>'+(body||'<li class="muted">当前筛选下没有目录。</li>')+'</ul></div>'+truncated+'</div>';
}
// 固定页大小，不累计 DOM 或历史文件行；资源包导航仅保留当前一段选项。
const PREVIEW_PAGE = 80, GROUP_OPTIONS = 100;
let previewGroups=[], previewGroup=-1, previewOffset=0, previewTotal=0, previewRequest=0, previewLoading=false;
const groupSelect=document.getElementById('groupSelect');
const groupPrev=document.getElementById('groupPrev'), groupNext=document.getElementById('groupNext');
const groupJump=document.getElementById('groupJump'), groupGo=document.getElementById('groupGo');
const pagePrev=document.getElementById('pagePrev'), pageNext=document.getElementById('pageNext');
const pageJump=document.getElementById('pageJump'), pageGo=document.getElementById('pageGo');
function groupMatches(g){
  return filterMode==='all'||(filterMode==='changed'&&g.changed>0)
    ||(filterMode==='renamed'&&g.renamed>0)||(filterMode==='same'&&g.row_total>g.changed);
}
function initPreviewGroups(){
  previewRequest++;
  previewGroups=lastPlan.display.readable.groups.filter(groupMatches);
  previewGroup=previewGroups.length?0:-1;
  refreshGroupNav();
  return showPreviewPage(0);
}
function refreshGroupNav(){
  const start=Math.max(0,Math.floor(previewGroup/GROUP_OPTIONS)*GROUP_OPTIONS);
  groupSelect.innerHTML=previewGroups.slice(start,start+GROUP_OPTIONS).map((g,i)=>
    '<option value="'+(start+i)+'">'+esc(g.root_name)+' · '+g.row_total+' 文件</option>').join('');
  if(previewGroup>=0)groupSelect.value=String(previewGroup);
  document.getElementById('groupCount').textContent=previewGroups.length?'资源包 '+(previewGroup+1)+' / '+previewGroups.length:'无匹配资源包';
  groupJump.max=String(Math.max(1,previewGroups.length));groupJump.value=String(Math.max(1,previewGroup+1));
  groupJump.disabled=groupGo.disabled=previewGroup<0;
  groupSelect.disabled=previewGroup<0;
  groupPrev.disabled=previewGroup<=0;
  groupNext.disabled=previewGroup<0||previewGroup>=previewGroups.length-1;
}
function chooseGroup(n){
  if(n<0||n>=previewGroups.length)return;
  previewGroup=n; if(dirFilter){ dirFilter=''; renderDirChip(); }refreshGroupNav();return showPreviewPage(0);
}
function pageControls(total,offset,loading){
  previewTotal=total;previewOffset=offset;previewLoading=loading;
  const pages=Math.max(1,Math.ceil(total/PREVIEW_PAGE)), page=Math.floor(offset/PREVIEW_PAGE)+1;
  pagePrev.disabled=loading||offset<=0;
  pageNext.disabled=loading||offset+PREVIEW_PAGE>=total;
  pageJump.disabled=pageGo.disabled=loading||total===0;
  pageJump.max=String(pages);pageJump.value=String(page);
  document.getElementById('pageCount').textContent=loading?'正在加载…':total?'第 '+page+' / '+pages+' 页 · '+(offset+1)+'–'+Math.min(offset+PREVIEW_PAGE,total)+' / '+total+' 文件':'没有匹配文件';
}
async function showPreviewPage(offset){
  const request=++previewRequest, planId=currentPlanId, g=previewGroups[previewGroup], kind=filterMode;
  const box=document.getElementById('preview');
  if(viewMode==='tree'){ pageControls(0,offset,false); renderTree(); return; }   // 目录树视图不需要逐文件明细
  if(!g){box.innerHTML='<p class="muted">当前筛选没有匹配文件。</p>';pageControls(0,0,false);return;}
  pageControls(0,offset,true);
  box.innerHTML='<p class="muted">正在加载文件明细…</p>';
  try{
    const data=await api('/api/plan/rows',{plan_id:planId,root:g.root_path,offset:offset,limit:PREVIEW_PAGE,filter:kind,dir:dirFilter});
    if(request!==previewRequest||planId!==currentPlanId)return;
    box.innerHTML='<section class="gblock"><h3>'+esc(g.root_name)+' <span class="muted">（'+g.row_total+' 个文件）</span></h3>'
      +'<table><thead><tr><th style="width:26%">现在在哪</th><th style="width:26%">整理后在哪</th><th>动作</th><th>规则</th><th>为什么要这样</th><th style="width:8%">大小</th></tr></thead><tbody>'
      +data.rows.map(r=>rowHtml(g,r)).join('')+'</tbody></table></section>';
    box.scrollTop=0;pageControls(data.total,offset,false);
  }catch(e){
    if(request!==previewRequest||planId!==currentPlanId)return;
    box.innerHTML='<p class="error">'+esc(e.message)+'</p>';pageControls(0,0,false);say('取文件明细失败：'+e.message,true);
  }
}
groupSelect.addEventListener('change',()=>chooseGroup(Number(groupSelect.value)));
groupPrev.addEventListener('click',()=>chooseGroup(previewGroup-1));
groupNext.addEventListener('click',()=>chooseGroup(previewGroup+1));
function jumpGroup(){return chooseGroup(Math.min(previewGroups.length,Math.max(1,Math.floor(Number(groupJump.value)||1)))-1);}
groupGo.addEventListener('click',jumpGroup);groupJump.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();jumpGroup();}});
pagePrev.addEventListener('click',()=>showPreviewPage(Math.max(0,previewOffset-PREVIEW_PAGE)));
pageNext.addEventListener('click',()=>showPreviewPage(previewOffset+PREVIEW_PAGE));
function jumpPage(){const n=Math.min(Math.max(1,Number(pageJump.value)||1),Math.max(1,Math.ceil(previewTotal/PREVIEW_PAGE)));return showPreviewPage((Math.floor(n)-1)*PREVIEW_PAGE);}
pageGo.addEventListener('click',jumpPage);
pageJump.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();jumpPage();}});
function updateExecPanel(v){
  const isCopy = execMode.value === 'copy';
  document.getElementById('execModeSummary').textContent = isCopy ? '复制到输出目录' : '原地整理 · 将修改源目录';
  const c = (v && v.counts) || {};
  const hintEl = document.getElementById('execHint'), btn = document.getElementById('execBtn');
  const modeDrifted = !!lastPlan && (planMode !== execMode.value);
  btn.classList.toggle('danger', !isCopy && !planExecuted);
  if(planExecuted){
    hintEl.textContent = '这份计划已经执行过了。要看现在的真实状态，请点「重新试运行」生成新计划（旧计划已失效，不会被再次执行）。';
    btn.textContent = '重新试运行（生成新计划）';
    btn.disabled = false;
  } else if(modeDrifted){
    hintEl.textContent = '执行方式已经切换，而计划是按生成时的方式冻结的（含输出目录）。请先点上方「试运行」重新生成计划，再执行。';
    btn.textContent = isCopy ? '确认复制到输出目录' : '确认原地整理';
    btn.disabled = true;
  } else {
    hintEl.textContent = isCopy
      ? '复制方式：把整理后的完整副本写到输出目录，源目录不动。会多占一份空间，看完满意后可以自己删掉源目录。'
      : '原地整理：'+ (c.moved||0) +' 个文件在资源包内换位置，顺手清掉 '+ (c.folders||0) +' 个空壳文件夹。源目录会变，执行前会再确认一次，执行后可撤销。';
    btn.textContent = isCopy ? '确认复制到输出目录' : '确认原地整理';
    btn.disabled = false;
  }
  document.getElementById('execResult').innerHTML = '';
}
function setFilter(f){filterMode=f;document.querySelectorAll('#filters .chip').forEach(c=>{const on=c.dataset.f===f;c.classList.toggle('active',on);c.setAttribute('aria-pressed',String(on));});if(viewMode==='tree'&&lastPlan){refreshGroupNav();renderTree();return Promise.resolve();}return initPreviewGroups();}
const runDuplicate = guard(async function runDuplicate(){
  clearDuplicateState();
  const requestedRoot = cleanPath(root.value);
  document.getElementById('dupResult').innerHTML = '<p class="muted">正在第一遍初筛并自动复核（大文件会比较久）...</p>';
  document.getElementById('dupTools').innerHTML = '';
  const prog = trackProgress('dupFill', 'dupProg');
  try{
    const data = await api('/api/duplicates',{selected_root:requestedRoot,level:dupLevel.value,verify:true,view:'paged',keep_policy:keepPolicy.value,keep_root:keepPolicy.value==='prefer_root'?cleanPath(keepRoot.value):'',progress_key:prog.key});
    lastDup = data; await renderDup(data, requestedRoot); refreshRecent();
  }catch(e){ prog.fail(); document.getElementById('dupResult').innerHTML = '<p class="error">'+esc(e.message)+'</p>'; say(e.message,true); }
  finally{ prog.stop(); }
});
const DUP_PAGE=80, DUP_GROUP_PAGE=100;
const keepPolicy=document.getElementById('keepPolicy'), keepRoot=document.getElementById('keepRoot');
let dupState=null, dupGroup=0, dupOffset=0;
// 保留建议只改变「建议保留哪一份」和随之而来的可删集合，不自动删除任何东西；切换后旧勾选清空。
function updateKeepHint(){
  const prefer=keepPolicy.value==='prefer_root';
  keepRoot.classList.toggle('hidden',!prefer);
  const hints={shortest:'建议保留路径最短的一份（层级最少）。',oldest:'建议保留修改时间最早的一份（通常是最初的收藏）。',newest:'建议保留修改时间最新的一份（通常是最近的下载）。',prefer_root:'建议保留指定目录（如收藏目录）下的那一份，其次路径最短。'};
  document.getElementById('keepHint').textContent='保留建议：'+(hints[keepPolicy.value]||'')+' 这只是勾选前的建议，保留项本身不可勾选，其余副本由你逐个勾选。'+(prefer?' 请在右侧填入优先保留的目录完整路径。':'');
}
async function applyKeepPolicy(){
  if(!dupState){ updateKeepHint(); return; }
  const prefer=keepPolicy.value==='prefer_root'?cleanPath(keepRoot.value):'';
  if(keepPolicy.value==='prefer_root'&&!prefer){ say('「指定目录优先」需要先填入目录路径。',true); return; }
  try{
    const data=await api('/api/duplicates/keep-policy',{diagnosis_id:dupState.data.diagnosis_id,policy:keepPolicy.value,keep_root:prefer});
    dupState.data.stats=data.stats; dupState.selected.clear();
    updateKeepHint(); await renderDupPage(dupGroup,dupOffset); updateSelNote();
    say('已按「'+keepPolicy.options[keepPolicy.selectedIndex].text.replace(/（.*$/,'')+'」重算保留建议：可删副本 '+data.stats.deletable_files+' 个，可回收 '+fmtBytes(data.stats.reclaimable_bytes)+'。之前的勾选已清空。');
  }catch(e){ say('重算保留建议失败：'+e.message,true); }
}
keepPolicy.addEventListener('change', applyKeepPolicy);
delMode.addEventListener('change', ()=>{ if(dupState && !dupState.loading) renderDupPage(dupGroup, dupOffset); });
keepRoot.addEventListener('blur', ()=>{ if(keepPolicy.value==='prefer_root' && dupState) applyKeepPolicy(); else updateKeepHint(); });
keepRoot.addEventListener('keydown', e=>{ if(e.key==='Enter'){ e.preventDefault(); applyKeepPolicy(); } });
updateKeepHint();
function clearDuplicateState(){
  dupState=null;lastDup=null;dupGroup=0;dupOffset=0;updateSelNote();
}
async function renderDup(data, requestedRoot=cleanPath(root.value)){
  dupState={data,requestedRoot,eligible:new Map(),selected:new Map(),request:0,loading:false,current:null};
  dupGroup=0;dupOffset=0;
  document.getElementById('dupTools').innerHTML = '<button class="ghost" onclick="checkAll(true)">全选本页可删副本</button><button class="ghost" onclick="checkAll(false)">取消本页勾选</button><button class="ghost" onclick="showSelectedList()">查看已选清单</button><button class="ghost" onclick="clearSelection()">清空跨页选择</button><button class="danger" onclick="deleteSelected()">删除所选副本</button>';
  await renderDupPage(0,0);
}
async function renderDupPage(index,offset){
  if(!dupState)return;
  const state=dupState, data=state.data, request=++state.request;
  const s=data.stats;
  let html = '<div class="headline">第一遍「'+esc(data.phase1_label)+'」找到 '+s.groups+' 组；自动跑第二遍全量哈希复核，剔除 '+s.recheck_rejected_groups
    + ' 组误判；可删副本 '+s.deletable_files+' 个，可回收 '+fmtBytes(s.reclaimable_bytes)+'。</div>';
  html += '<p class="muted">共 '+data.row_total+' 条明细、'+data.group_total+' 组，按需分页可查看全部诊断结果。</p>';
  const box=document.getElementById('dupResult');
  state.eligible.clear();state.loading=true;
  box.innerHTML=html+'<p class="muted">正在加载明细…</p>';
  if(!data.group_total){state.loading=false;box.innerHTML=html+'<p class="muted">没有发现重复文件。</p>';return;}
  try{
    const start=Math.floor(index/DUP_GROUP_PAGE)*DUP_GROUP_PAGE;
    const [groupPage,page]=await Promise.all([
      api('/api/duplicates/groups',{diagnosis_id:data.diagnosis_id,offset:start,limit:DUP_GROUP_PAGE}),
      api('/api/duplicates/rows',{diagnosis_id:data.diagnosis_id,group:index,offset,limit:DUP_PAGE})
    ]);
    if(state!==dupState||request!==state.request)return;
    dupGroup=index;dupOffset=offset;state.current=page;state.loading=false;
    const g=page.group,rows=page.rows;
    for(const r of rows)if(r.deletable){
      state.eligible.set(r.path,{path:r.path,keep_path:g.keep_path,expected_sha256:g.verified_hash,bytes:Number(r.size),group:g.duplicate_group_id});
    }
    html += '<div class="preview-nav"><label for="dupGroupSelect">重复组</label><select id="dupGroupSelect" onchange="chooseDupGroup(Number(this.value))">'
      +groupPage.groups.map((item,i)=>'<option value="'+(start+i)+'"'+(start+i===index?' selected':'')+'>'+esc(item.duplicate_group_id)+' · '+item.file_count+' 个文件</option>').join('')
      +'</select><button class="secondary" id="dupGroupPrev" onclick="chooseDupGroup(dupGroup-1)">上一组</button><button class="secondary" id="dupGroupNext" onclick="chooseDupGroup(dupGroup+1)">下一组</button><label>组序号 <input type="number" id="dupGroupJump" min="1" max="'+data.group_total+'" value="'+(index+1)+'"></label><button class="secondary" id="dupGroupGo">跳转</button><span class="muted">'+(index+1)+' / '+data.group_total+' 组</span></div>';
    const badge=g.verified?'<span class="badge ok">已复核</span>':'<span class="badge warn">复核剔除</span>';
    const keepName=fileName(g.keep_path||'');
    const actionLabel=delMode.value==='purge'?'彻底删除':'移入回收站';
    html += '<div class="group"><div class="group-card-head">'+badge+'<span class="g-name">'+esc(keepName||g.duplicate_group_id)+'</span><span class="muted">每个 '+fmtBytes(g.size)+' · '+g.file_count+' 份相同副本'+(g.deletable_total?' · 最多可释放 '+fmtBytes(g.size*g.deletable_total):'')+'</span></div>'
      + '<p class="muted">'+esc(g.note)+'；本组可删 '+g.deletable_total+' 个。勾选的副本将「'+esc(actionLabel)+'」；跨页勾选保留，建议保留的那一份不可勾选。</p>';
    html += '<table><thead><tr><th style="width:34px">删</th><th>文件</th><th>相对资源包</th><th>大小</th></tr></thead><tbody>';
    const rootPath=data.selected_root||'';
    rows.forEach(r=>{
      const rel = rootPath && String(r.path).startsWith(rootPath) ? String(r.path).slice(rootPath.length).replace(/^[\\\\/]+/,'') : r.path;
      const isKeep = r.suggested_keep;
      const canDel = dupState.eligible.has(r.path);
      const box = canDel
        ? '<input type="checkbox" class="delbox" aria-label="选择 '+esc(fileName(r.path))+'" data-path="'+esc(r.path)+'"'+(dupState.selected.has(r.path)?' checked':'')+'><span class="row-action">'+esc(actionLabel)+'</span>'
        : (isKeep ? '<span class="badge ok">建议保留</span>' : '<span class="muted">—</span>');
      html += '<tr data-pick="'+esc(r.path)+'" title="右键在资源管理器中定位"><td>'+box+'</td><td><code title="'+esc(r.path)+'">'+esc(fileName(r.path))+'</code></td><td>'+pathCell(rel)+'</td><td>'+fmtBytes(r.size)+'</td></tr>';
    });
    const pages=Math.max(1,Math.ceil(page.total/DUP_PAGE));
    html += '</tbody></table><div class="preview-nav"><button class="secondary" id="dupPagePrev" onclick="chooseDupPage(dupOffset-DUP_PAGE)">上一页</button><button class="secondary" id="dupPageNext" onclick="chooseDupPage(dupOffset+DUP_PAGE)">下一页</button><span class="muted">'+(offset+1)+'–'+Math.min(offset+DUP_PAGE,page.total)+' / '+page.total+' 个</span><label>页码 <input type="number" id="dupPageJump" min="1" max="'+pages+'" value="'+(Math.floor(offset/DUP_PAGE)+1)+'"></label><button class="secondary" id="dupPageGo">跳转</button></div>';
    if(g.deletable_total)html += '<p><button class="ghost" data-open-keep="'+esc(g.keep_path)+'" type="button">打开保留项位置</button> <button class="danger" data-g="'+esc(g.duplicate_group_id)+'" onclick="deleteGroup(this.dataset.g)">删除本组已选副本（'+esc(actionLabel)+'）</button>'+(delMode.value==='purge'?' <span class="muted">彻底删除不可撤销，会再确认一次</span>':'')+'</p>';
    box.innerHTML=html+'</div>';box.scrollTop=0;
    document.getElementById('dupGroupGo').addEventListener('click',()=>chooseDupGroup(Number(document.getElementById('dupGroupJump').value)-1));
    document.getElementById('dupPageGo').addEventListener('click',()=>chooseDupPage((Number(document.getElementById('dupPageJump').value)-1)*DUP_PAGE));
    const openKeep=box.querySelector('[data-open-keep]'); if(openKeep)openKeep.addEventListener('click',()=>reveal(openKeep.dataset.openKeep,true));
    refreshDupControls();updateSelNote();
  }catch(e){
    if(state!==dupState||request!==state.request)return;
    state.loading=false;state.current=null;box.innerHTML='<p class="error">'+esc(e.message)+'</p>';say(e.message,true);
  }
}
function refreshDupControls(){
  if(!dupState||!dupState.current)return;
  for(const [id,disabled] of [['dupGroupPrev',dupGroup<=0],['dupGroupNext',dupGroup>=dupState.data.group_total-1],['dupPagePrev',dupOffset<=0],['dupPageNext',dupOffset+DUP_PAGE>=dupState.current.total]]){
    const btn=document.getElementById(id);if(btn)btn.disabled=busy||disabled;
  }
}
function chooseDupGroup(n){
  if(busy||!dupState||dupState.loading||!Number.isInteger(n)||n<0||n>=dupState.data.group_total)return;
  return renderDupPage(n,0);
}
function chooseDupPage(n){
  if(busy||!dupState||dupState.loading||!dupState.current||!Number.isInteger(n)||n<0||n>=dupState.current.total)return;
  return renderDupPage(dupGroup,n);
}
function checkAll(on){
  if(!dupState||busy||dupState.loading)return;
  if(on){for(const [path,entry] of dupState.eligible)dupState.selected.set(path,entry);}
  else dupState.selected.clear();
  document.querySelectorAll('#dupResult .delbox').forEach(b=>{b.checked=on;});updateSelNote();
}
function updateSelNote(){
  const el=document.getElementById('dupSelNote');
  if(!el) return;
  const n=dupState?dupState.selected.size:0;
  if(!n){ el.textContent=''; el.classList.remove('sel-summary'); return; }
  const onPage=document.querySelectorAll('#dupResult .delbox:checked').length;
  const groups=new Set([...dupState.selected.values()].map(e=>e.group)).size;
  el.textContent='本页已选 '+onPage+' 个 · 跨页累计 '+n+' 个 · 涉及 '+groups+' 组';
  el.classList.add('sel-summary');
  el.title='勾选状态跨页保留；「查看已选清单」可核对全部已选副本';
}
function showSelectedList(){
  const entries=collect();
  if(!entries.length){ say('还没有勾选任何副本。',true); return; }
  const byGroup={};
  entries.forEach(e=>{ (byGroup[e.group]=byGroup[e.group]||[]).push(e); });
  const body='<p>共 <b>'+entries.length+'</b> 个副本，分布在 '+Object.keys(byGroup).length+' 个重复组：</p>'
    +'<ul style="padding-left:18px;margin:6px 0;max-height:50vh;overflow:auto">'+entries.map(e=>'<li><code style="overflow-wrap:anywhere">'+esc(e.path)+'</code></li>').join('')+'</ul>'
    +'<p class="muted">关闭此窗口不会改变勾选；要全部取消请点「清空选择」。</p>';
  showModal({title:'已勾选的副本清单', body, confirmText:'知道了'});
}
function clearSelection(){
  if(!dupState) return;
  dupState.selected.clear();
  document.querySelectorAll('#dupResult .delbox').forEach(b=>{b.checked=false;});
  updateSelNote();
  say('已清空全部勾选（跨页）。');
}
function collect(groupId=null){
  if(!dupState||dupState.loading)return [];
  return [...dupState.selected.values()].filter(e=>groupId===null||e.group===groupId);
}
function deleteGroup(gid){const entries=collect(gid);if(!entries.length){say('这一组没有勾选任何副本，先勾选再删除。',true);return;}doDelete(entries);}
function deleteSelected(){const entries=collect();if(!entries.length){say('先勾选要删除的副本（每组至少留一个，保留项不能勾）。',true);return;}doDelete(entries);}
const doDelete = guard(async function doDelete(entries){
  if(!dupState||cleanPath(root.value)!==dupState.requestedRoot){say('源目录已改变，请重新诊断重复文件。',true);return;}
  const diagnosisRoot=dupState.data.selected_root;
  const delModeValue = delMode.value;
  const bytes = entries.reduce((a,e)=>a+e.bytes,0);
  const label = delModeValue==='purge' ? '彻底删除（不可撤销）' : '移入回收站（可在回收站还原）';
  const ok = await showModal({
    title:'删除重复副本',
    body:'<p>将<b>'+label+'</b> '+entries.length+' 个重复副本，约 '+fmtBytes(bytes)+'。</p><p>每组都保留一份；程序在删除前还会逐个复核内容一致性和保留副本存在性，任何一项不满足都会跳过并说明原因。</p>',
    confirmText:'删除', danger:true
  });
  if(!ok) return;
  if(delModeValue==='purge'){
    const again = await showModal({
      title:'再确认一次',
      body:'<p><b>彻底删除后无法恢复</b>（回收站里也不会有）。确定继续？</p>',
      confirmText:'仍然彻底删除', danger:true
    });
    if(!again) return;
  }
  const prog = trackProgress('dupFill', 'dupProg');
  try{
    const data = await api('/api/duplicates/delete',{selected_root:diagnosisRoot,diagnosis_id:dupState.data.diagnosis_id,mode:delModeValue,confirm:true,progress_key:prog.key,entries:entries.map(e=>({path:e.path,keep_path:e.keep_path,expected_sha256:e.expected_sha256}))});
    clearDuplicateState();
    const done = data.deleted + data.recycled;
    let html = '<div class="headline">已处理 '+done+' 个（回收站 '+data.recycled+' / 彻底删除 '+data.deleted+'），跳过 '+data.skipped+'，失败 '+data.failed+'。'
      + (data.recycled ? '想反悔就去回收站还原——清空回收站之前它们一直占着空间。' : '')
      + '</div>';
    const suffix=data.transaction_log?'<p class="muted">删除日志：<code>'+esc(data.transaction_log)+'</code></p>':'';
    document.getElementById('dupTools').innerHTML = '';
    mountPagedRows('dupResult',data.rows,['文件','结果','说明'],
      r=>'<tr data-pick="'+esc(r.path)+'"><td><code title="'+esc(r.path)+'">'+esc(fileName(r.path))+'</code></td><td>'+esc(r.status)+'</td><td>'+esc(issueText(r.code,r.message))+'</td></tr>',{prefix:html,suffix});
    say('删除完成：成功 '+done+'，跳过 '+data.skipped+'，失败 '+data.failed+'。');
  }catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
});
const runRepair = guard(async function runRepair(){
  if(!fixReadonly.checked && !fixHidden.checked && !fixZone.checked){
    say('请先勾选至少一项修复动作（清除只读 / 隐藏 / Zone.Identifier），再执行。',true);
    return;
  }
  const prog = trackProgress('repairFill', 'repairProg');
  say('正在执行文件属性修复...');
  try{
    const data = await api('/api/repair',{selected_root:cleanPath(root.value),clear_readonly:fixReadonly.checked,clear_hidden:fixHidden.checked,clear_zone_identifier:fixZone.checked,progress_key:prog.key});
    const bad = data.rows || [];
    mountPagedTable('repairResult',bad,['path','action','status','message'],['文件','动作','状态','说明'],
      {prefix:bad.length?'<div class="headline">检查 '+data.checked+' 项，异常 '+bad.length+' 项（正常项略）。</div>':'',
       empty:'检查 '+data.checked+' 项，全部正常，没有需要列出的异常。'});
    say('文件属性修复完成：检查 '+data.checked+' 项，异常 '+bad.length+' 项。'); refreshRecent();
  }catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
});
const executePlan = guard(async function executePlan(){
  if(planExecuted){ await makePlanInner(); return; }
  if(!currentPlanId){ say('请先生成试运行计划（点「试运行」）。',true); return; }
  return execMode.value === 'copy' ? executeCopy() : executeMove();
});
async function executeCopy(){
  if(!cleanPath(output.value)){ say('复制方式要先填输出目录。',true); return; }
  const c = ((lastPlan && lastPlan.display && lastPlan.display.readable) || {}).counts || {};
  const est = (lastPlan && lastPlan.estimated_space) || 0;
  const free = lastPlan && typeof lastPlan.target_free_bytes === 'number' ? lastPlan.target_free_bytes : null;
  const ok = await showModal({
    title:'确认复制到输出目录？',
    body:'<p>会把整理好的副本写入：<br><code>'+esc(cleanPath(output.value))+'</code></p>'
      +'<p>复制 <b>'+fmtCount(c.total||0)+' 个文件</b>（其中 '+(c.moved||0)+' 个在副本里换位置，'+(c.renamed||0)+' 个改名），预计占用约 <b>'+fmtBytes(est)+'</b>。</p>'
      +'<p>目标盘剩余 <b>'+(free===null?'未知':fmtBytes(free))+'</b>'+(free!==null && est && free<est?' <span class="error">——小于预计占用，可能中途失败</span>':'')+'。</p>'
      +'<p>原始文件<b>不会被移动或删除</b>，源目录里的空壳文件夹也会原样保留；回退只需删掉输出目录。</p>',
    confirmText:'确认复制'
  });
  if(!ok) return;
  const prog = trackProgress('execFill', 'execProg');
  say('正在复制...');
  try{
    const data = await api('/api/execute-copy',{plan_id:currentPlanId,progress_key:prog.key});
    markPlanExecuted();
    const outRoot = (lastPlan && lastPlan.output_root) || cleanPath(output.value);
    mountPagedTable('execResult',data.issues||[],['path','stage','code','message','final_status'],['文件','阶段','代码','说明','状态'],
      {prefix:'<div class="headline">复制完成：完成 '+data.completed+'，跳过 '+data.skipped+'，失败 '+data.failed+'。源目录没有动。</div>'+(data.history_warning?'<p class="error">'+esc(data.history_warning)+'</p>':'')
      + '<p>输出目录：<code>'+esc(outRoot)+'</code> <button class="secondary" data-open-out="'+esc(outRoot)+'">在资源管理器中打开</button></p>'});
    document.querySelectorAll('#execResult button[data-open-out]').forEach(b=>b.addEventListener('click',()=>reveal(b.dataset.openOut,false)));
    say('复制完成：完成 '+data.completed+'，跳过 '+data.skipped+'，失败 '+data.failed+'。源目录没有动，输出目录见下方。');
  }catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
}
async function executeMove(){
  const c = ((lastPlan && lastPlan.display && lastPlan.display.readable) || {}).counts || {};
  const ok = await showModal({
    title:'确认原地整理？',
    body:'<p>将在 <b>'+fmtCount(c.total||0)+' 个文件</b>中操作：<b>'+(c.moved||0)+' 个换位置</b>、<b>'+(c.renamed||0)+' 个改名</b>。<br>会清掉的空文件夹：<b>'+(c.folders||0)+' 个</b>（文件提走后因此变空的）。文件内容不会被修改。</p>'
      +'<p><b>如果这个目录正在做种（BT/PT 客户端），或是媒体库正在扫描的目录</b>，请先在客户端里暂停任务再执行：文件换位置后，客户端需要重新校验，媒体库可能暂时找不到文件。</p>'
      +'<p>执行会写入事务日志，之后可用「撤销这次整理」把文件搬回原处、重建被清掉的空文件夹。个别文件若被占用或没有权限，会跳过并列入异常项，不会强行处理。</p>',
    confirmText:'确认原地整理', danger:true
  });
  if(!ok) return;
  const prog = trackProgress('execFill', 'execProg');
  say('正在原地整理...');
  try{
    const data = await api('/api/execute-move',{plan_id:currentPlanId,confirm:true,progress_key:prog.key});
    markPlanExecuted();
    mountPagedTable('execResult',data.issues||[],['path','stage','code','message','final_status'],['文件','阶段','代码','说明','状态'],
      {prefix:'<div class="headline">整理完成：完成 '+data.completed+'，跳过 '+data.skipped+'，失败 '+data.failed+(data.swept?'，另清掉 '+data.swept+' 个变空的文件夹':'')+'。</div>'+(data.history_warning?'<p class="error">'+esc(data.history_warning)+'</p>':''),
       suffix:data.transaction_log?'<p class="muted">事务日志：'+esc(data.transaction_log)+' <button class="secondary" data-tx="'+esc(data.transaction_log)+'">撤销这次整理</button></p>':''});
    document.querySelectorAll('#execResult button[data-tx]').forEach(b=>b.addEventListener('click',()=>undoRun(b.dataset.tx)));
    say('整理完成：完成 '+data.completed+'，跳过 '+data.skipped+'，失败 '+data.failed+(data.swept?'，另清掉 '+data.swept+' 个变空的文件夹':'')+'。');
  }catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
}
function markPlanExecuted(){
  planExecuted = true;
  const v = (lastPlan && lastPlan.display && lastPlan.display.readable) || {};
  updateExecPanel(v);
  const hl = document.getElementById('headline');
  if(hl && hl.textContent.indexOf('已执行') < 0){
    hl.innerHTML = '<span class="badge ok">已执行</span>' + esc(v.headline||'') + ' <span class="muted">（卡片数字是执行前的计划值；要看现状请重新试运行）</span>';
  }
}
const UNDO_ACTION = {move:'搬回原处', mkdir:'删除新建文件夹', rmdir:'空目录删除', recycle:'回收站', delete:'彻底删除', quarantine:'放回原处'};
const undoRun = guard(async function undoRun(logPath, fromHistory=false){
  // 撤销前预检：同一套校验、不改盘。先让用户看到「能恢复什么、什么不能」，再决定是否执行。
  let plan;
  try{ plan = await api('/api/undo-preview',{transaction_log:logPath}); }
  catch(e){ say('撤销预检失败：'+e.message,true); return; }
  const sm = plan.summary || {};
  const reasons = (sm.blocked_reasons||[]).map(r=>'<li>'+esc(r.message)+' ×'+r.count+'</li>').join('');
  const body = '<p>事务日志：<code>'+esc(logPath)+'</code></p>'
    + '<ul class="undo-plan"><li>可恢复：<b>'+fmtCount(sm.restorable||0)+'</b> 条（文件搬回原处、被清掉的空目录重建）</li>'
    + '<li>无需处理：<b>'+fmtCount(sm.already||0)+'</b> 条（已处于恢复后的状态）</li>'
    + '<li>无法恢复：<b'+(sm.blocked?' class="error"':'')+'>'+fmtCount(sm.blocked||0)+'</b> 条</li></ul>'
    + (reasons?'<p class="muted">无法恢复的主要原因：</p><ul class="undo-plan">'+reasons+'</ul>':'')
    + (sm.blocked?'<p class="muted">执行后，无法恢复的条目会逐条列出并保留日志，处理完可以再试一次。</p>':'')
    + '<p class="muted">撤销不会覆盖已有文件：原路径被占用、文件已被改动或权限不足的条目会被跳过并说明原因。</p>';
  if(!await showModal({title:'撤销前预检', body, confirmText:'确认撤销', danger:true}))return;
  const prog = fromHistory?trackProgress('historyUndoFill','historyUndoProg'):trackProgress('undoFill','undoProg');
  try{
    const data = await api('/api/undo',{transaction_log:logPath,progress_key:prog.key});
    mountPagedRows(fromHistory?'historyUndoResult':'execResult',data.rows||[],['动作','路径','结果','说明'],
      r=>'<tr>'+[UNDO_ACTION[r.action]||r.action,r.source,r.status,r.message].map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>');
    say('撤销完成，逐条结果见下方。');
    if(fromHistory)await loadHistory();
  }catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
});
const exportReport = guard(async function exportReportInner(){
  if(!currentPlanId){ say('请先生成计划。',true); return; }
  const prog = trackProgress('planFill','planProg');
  try{ const data = await api('/api/report',{plan_id:currentPlanId,progress_key:prog.key}); say('报告已导出：'+data.report_dir); }
  catch(e){ prog.fail(); say(e.message,true); }
  finally{ prog.stop(); }
});
async function loadHistory(){
  try{ const response=await fetch('/api/history'), data=await response.json();
    if(!response.ok)throw Error(data.error||'读取历史失败');
    const states={started:'已开始（结果待确认）',completed:'已结束',partial:'存在失败项'};
    mountPagedRows('history',data,['时间','方式 / 状态','源目录','操作数 / 异常数','报告 / 日志','操作'],r=>{
      const isCopy=r.execution_mode==='copy';
      const actions=[];
      if(r.undo_available)actions.push('<button class="secondary" data-history-tx="'+esc(r.transaction_log)+'">预检并撤销</button>');
      if(isCopy){
        if(r.output_root)actions.push('<button class="ghost" data-history-open="'+esc(r.output_root)+'">打开输出目录</button>');
        if(r.execution_status!=='completed')actions.push('<button class="secondary" data-history-resume="'+esc(r.selected_root)+'" data-history-out="'+esc(r.output_root||'')+'">续跑</button>');
      }else{const dir=r.report_dir||(r.transaction_log?String(r.transaction_log).replace(/[\\/][^\\/]+$/,''):'');if(dir)actions.push('<button class="ghost" data-history-open="'+esc(dir)+'">打开报告目录</button>');}
      return '<tr><td>'+esc(r.executed_at||r.created_at)+'</td><td>'+esc(r.execution_mode?(r.execution_mode==='move'?'原地整理':'复制')+' / '+(states[r.execution_status]||r.execution_status):'报告记录')+'</td><td>'+pathCell(r.selected_root)+'</td><td>'+fmtCount(r.operation_count)+' / '+fmtCount(r.issue_count)+'</td><td>'+pathCell(r.transaction_log||r.report_dir||'')+'</td><td>'+(actions.length?actions.join(' '):'—')+'</td></tr>';
    },{empty:'暂无任务或报告记录。'});
  }catch(e){say(e.message,true);}
}
document.getElementById('history').addEventListener('click',e=>{
  const tx=e.target.closest('[data-history-tx]'); if(tx&&!busy){undoRun(tx.dataset.historyTx,true);return;}
  const open=e.target.closest('[data-history-open]'); if(open){reveal(open.dataset.historyOpen,false);return;}
  const resume=e.target.closest('[data-history-resume]'); if(resume&&!busy)resumeTask(resume.dataset.historyResume,resume.dataset.historyOut);
});
// 续跑：按历史任务填回源目录与输出目录并重新生成计划；复制执行会跳过已完整写入的文件，只补齐缺的。
async function resumeTask(rootPath, outputPath){
  root.value=rootPath||''; validateRoot();
  execMode.value='copy'; execMode.dispatchEvent(new Event('change'));
  output.value=outputPath||''; updateWorkspaceMode();
  setTab('preview'); invalidatePlan();
  say('已按历史任务填入源目录与输出目录。接下来点「试运行」生成计划，再确认复制——已完整写入的文件会跳过，只补齐缺的。');
  await makePlan();
}
document.getElementById('manualUndoBtn').addEventListener('click',()=>{const path=cleanPath(document.getElementById('manualUndoPath').value);if(!path){say('请填写事务日志路径。',true);return;}undoRun(path,true);});
async function makeManual(){
  try{ const data = await api('/api/manual',{}); say('PDF 手册已生成：'+data.manual_pdf); }catch(e){say(e.message,true);}
}
// Read-only result tables retain the received rows but never accumulate DOM.
const RESULT_PAGE=80;
function mountPagedRows(id,rows,heads,renderRow,opts={}){
  const box=document.getElementById(id), total=opts.total??rows.length;
  const note=total>rows.length?'<p class="muted">仅加载 '+rows.length+' / '+total+' 条；完整记录见报告或日志。</p>':'';
  box.innerHTML=(opts.prefix||'')+note+(rows.length?
    '<div class="result-page"></div><div class="preview-nav"><button class="secondary" data-result-prev>上一页</button><button class="secondary" data-result-next>下一页</button><span class="muted" data-result-count role="status"></span><label>跳至 <input type="number" data-result-jump min="1" value="1"></label><button class="secondary" data-result-go>跳转</button></div>'
    :'<p class="muted">'+esc(opts.empty||'无异常项。')+'</p>')+(opts.suffix||'');
  if(!rows.length)return;
  const page=box.querySelector('.result-page'), prev=box.querySelector('[data-result-prev]'),next=box.querySelector('[data-result-next]'),count=box.querySelector('[data-result-count]'),jump=box.querySelector('[data-result-jump]'),go=box.querySelector('[data-result-go]');
  let offset=0;
  const max=Math.ceil(rows.length/RESULT_PAGE);
  jump.max=String(max);
  function show(start){
    offset=Math.max(0,Math.min((max-1)*RESULT_PAGE,start));
    page.innerHTML='<table><thead><tr>'+heads.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.slice(offset,offset+RESULT_PAGE).map(renderRow).join('')+'</tbody></table>';
    for(const [btn,disabled] of [[prev,offset===0],[next,offset+RESULT_PAGE>=rows.length]]){
      btn.dataset.pageDisabled=String(disabled);btn.disabled=busy||disabled;
    }
    const n=offset/RESULT_PAGE+1;jump.value=String(n);
    count.textContent='第 '+n+' / '+max+' 页 · '+(offset+1)+'–'+Math.min(offset+RESULT_PAGE,rows.length)+' / '+rows.length+' 条';
  }
  prev.addEventListener('click',()=>{if(!busy)show(offset-RESULT_PAGE);});
  next.addEventListener('click',()=>{if(!busy)show(offset+RESULT_PAGE);});
  function jumpTo(){if(!busy)show((Math.min(max,Math.max(1,Math.floor(Number(jump.value)||1)))-1)*RESULT_PAGE);}
  go.addEventListener('click',jumpTo);jump.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();jumpTo();}});
  if(busy)go.disabled=true;
  show(0);
}
function mountPagedTable(id,rows,cols,heads,opts={}){
  return mountPagedRows(id,rows,heads||cols,r=>'<tr>'+cols.map(c=>'<td>'+esc(Array.isArray(r[c])?r[c].join(' | '):r[c])+'</td>').join('')+'</tr>',opts);
}
function table(rows, cols, heads){
  if(!rows || !rows.length) return '<p class="muted">无异常项。</p>';
  return '<table><thead><tr>'+cols.map((c,i)=>'<th>'+esc(heads?heads[i]:c)+'</th>').join('')+'</tr></thead><tbody>'
    + rows.map(r=>'<tr>'+cols.map(c=>'<td>'+esc(Array.isArray(r[c])?r[c].join(' | '):r[c])+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
}
document.addEventListener('change', e=>{if(e.target&&e.target.classList.contains('delbox')&&dupState){const p=e.target.dataset.path;if(busy||!dupState.eligible.has(p)){e.target.checked=dupState.selected.has(p);return;}if(e.target.checked)dupState.selected.set(p,dupState.eligible.get(p));else dupState.selected.delete(p);updateSelNote();}});
function reveal(path, select){ api('/api/reveal',{path:path,select:!!select}).catch(e=>say(e.message,true)); }
document.addEventListener('dblclick', e=>{ const el = e.target.closest('[data-open]'); if(el){ e.preventDefault(); reveal(el.dataset.open,false); } });
document.addEventListener('contextmenu', e=>{ const el = e.target.closest('[data-pick]'); if(el){ e.preventDefault(); reveal(el.dataset.pick,true); } });
// 单击路径复制完整路径（只在能访问剪贴板时；失败不打断，提示改用手动复制）。
document.addEventListener('click', e=>{
  const cell = e.target.closest('[data-copy]');
  if(!cell) return;
  const text = cell.dataset.copy || '';
  const done = ()=>say('已复制完整路径：'+text);
  if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(text).then(done, ()=>fallbackCopy(text, done)); }
  else fallbackCopy(text, done);
});
function fallbackCopy(text, done){
  const ta = document.createElement('textarea');
  ta.value = text; ta.setAttribute('readonly',''); ta.style.position='fixed'; ta.style.opacity='0';
  document.body.appendChild(ta); ta.select();
  try{ document.execCommand('copy'); done(); }catch(_){ say('复制失败：请右键单元格手动复制。', true); }
  document.body.removeChild(ta);
}
function updateWorkspaceMode(){
  const copying = execMode.value === 'copy';
  output.disabled = !copying;
  document.getElementById('outputHint').textContent = copying
    ? '整理后的文件将复制到这里，源目录内容保持不变。'
    : '原地整理会直接在源目录内调整文件位置。';
  renderModeCard();
}
execMode.addEventListener('change', ()=>{ updateWorkspaceMode(); if(lastPlan && lastPlan.display) updateExecPanel(lastPlan.display.readable); });
updateWorkspaceMode();
fetch('/api/health').then(r=>r.json()).then(rows=>{ document.getElementById('health').innerHTML = table(rows,['name','ok','detail'],['检查项','结果','详情']); });
fetch('/api/config').then(r=>r.json()).then(cfg=>{
  recentRoots = Array.isArray(cfg.recent_roots) ? cfg.recent_roots : [];
  renderRecent();
  if(!cfg.selected_root) return;
  root.value = cfg.selected_root;
  validateRoot();
  say('已从本地配置载入上次的源目录；试运行只读，不会改动磁盘上的任何东西。');
}).catch(()=>{});
renderModeCard();
const TAB_KEYS = ['preview','dup','repair','diag'];
document.getElementById('tabs').setAttribute('role','tablist');
function setTab(name){
  document.querySelectorAll('#tabs .tab').forEach(t=>{
    const on = t.dataset.tab===name;
    t.classList.toggle('active',on);
    t.setAttribute('aria-selected', on?'true':'false');
    t.tabIndex = on ? 0 : -1;
  });
  document.querySelectorAll('.panel').forEach(p=>p.classList.toggle('hidden',p.id!=='panel-'+name));
  if(name==='diag')loadHistory();
}
// 任务历史一级入口：页头按钮直达诊断页签的历史区块（历史本身仍只存一份，不另造页面）。
function openHistory(){
  setTab('diag');
  const title = document.getElementById('historyTitle');
  if(title) title.scrollIntoView({block:'start'});
  loadHistory();
}
document.querySelectorAll('#tabs .tab').forEach((t,i)=>{
  t.addEventListener('click',()=>setTab(t.dataset.tab));
  t.addEventListener('keydown',e=>{
    if(e.key==='Enter' || e.key===' '){ e.preventDefault(); setTab(t.dataset.tab); }
    else if(e.key==='ArrowRight' || e.key==='ArrowLeft'){
      e.preventDefault();
      const next = (i + (e.key==='ArrowRight'?1:-1) + TAB_KEYS.length) % TAB_KEYS.length;
      const el = document.querySelectorAll('#tabs .tab')[next];
      el.focus(); setTab(el.dataset.tab);
    }
  });
});
</script>
</body>
</html>"""
