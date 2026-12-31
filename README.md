# 理巢 · NestTidy

简体中文 | [English](README.en.md)

**面向下载资源与本地媒体库的 Windows 离线目录整理工具。先看清文件会去哪里，再决定是否执行。**

![Version](https://img.shields.io/badge/version-1.17.0-166451)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
[![Windows regression](https://github.com/NopantsNobra/NetTidy/actions/workflows/windows-regression.yml/badge.svg?branch=main)](https://github.com/NopantsNobra/NetTidy/actions/workflows/windows-regression.yml)
[![Browser smoke](https://github.com/NopantsNobra/NetTidy/actions/workflows/browser-smoke.yml/badge.svg?branch=main)](https://github.com/NopantsNobra/NetTidy/actions/workflows/browser-smoke.yml)

它的由来很朴素：大量 BT/PT 下载后形成的众多不规则文件难以整理，因此希望通过自动化减少嵌套层级、提高阅览效率。适合 P2P 玩家、BTer/PTer、电子仓鼠等用户。

理巢按固定结构规则剥掉资源包里多余的空壳目录，把深层散落的文件提到包内合适位置；同名冲突用来源目录链区分，不覆盖、不用数字后缀。它不做内容语义分类，不上传文件，也不要求第三方 Python 运行时依赖。

## 适合谁

- 资源包散在深层目录，想整理却不敢直接批量移动；
- 需要保留做种目录——先用「复制整理」生成独立副本，验证后再考虑原地整理；
- 重视可追溯：执行前可逐条查看路径对照，原地整理有事务日志、可按条件撤销。

## 主要功能

| 功能 | 说明 |
| --- | --- |
| 整理预览 | 只读扫描并生成冻结计划，查看每条文件的去向、动作与原因；可切换「路径对照表 / 目录树对照」两种视图，筛选条对两种视图同时生效 |
| 整理效果 | 一眼看清层级、含文件的目录数、文件数守恒、同名处理与覆盖 0，数字全部来自冻结计划；同名处理详情列出来源、最终名与依据 |
| 复制整理 | 写入独立输出目录，源目录保持不变；适合首次使用与做种目录 |
| 原地整理 | 在资源包内移动、改名与清理空目录；执行前确认（含做种/媒体库提醒），事后可撤销 |
| 重复文件 | 初筛 + 全文签名复核，分组卡片对照；保留建议四选一（路径最短 / 最早 / 最新 / 指定目录优先），默认移入 Windows 回收站，彻底删除为高级操作；跨页勾选有汇总与清单 |
| 文件属性修复 | 主动清除只读、隐藏与 Zone.Identifier（网络来源标记）等属性，并说明影响 |
| 诊断与恢复 | 规则命中、异常项（预览页有摘要条与直达入口）、恢复中心（任务历史、撤销前预检、续跑入口，页头直达），以及 CSV/JSON/Markdown 报告 |

网页端提供四个独立页签、最近目录快捷入口、整理方式说明卡（含目标盘剩余空间）、进度反馈与窄屏布局。整理规则、接口契约与执行边界见[产品手册](docs/理巢_产品开发手册_v1.0.md)和[规则对照表](docs/规则对照表.md)。

## 开始使用

需要 Windows 10/11、Python 3.11+ 与现代浏览器。双击 `start_nesttidy.bat`，或在仓库目录运行 `python -m nesttidy.app`，然后打开 [http://127.0.0.1:8766](http://127.0.0.1:8766)。服务只监听本机，无需 `pip install`。

首次使用建议选择「复制整理」并指定一个不与源目录互相包含的输出目录。EXE 尚未通过发布验收，当前推荐使用源码运行。

## 当前状态

v1.17.0，规则版本 `P0-R0-R5-R6-v5`（规则语义未变）。Windows 双版本与 Chromium 回归通过；维护者已在 20–30 万文件量级的真实目录中使用。性能实验口径、未验收项与后续裁决见[路线图](ROADMAP.md)。

## 项目资料

- [详细介绍](docs/理巢_详细介绍.md) — 设计、架构与取舍
- [产品手册](docs/理巢_产品开发手册_v1.0.md) — 产品范围、工作方式与明确不做
- [规则对照表](docs/规则对照表.md) — 规则语义的唯一权威
- [路线图](ROADMAP.md) — 验收状态、性能实验与待办
- [版本记录](CHANGELOG.md) · [提交历史](https://github.com/NopantsNobra/NetTidy/commits/main)

本项目由服雲个人维护，以 [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) 授权（Copyright © 2025-2026 服雲）。作者主页：[github.com/NopantsNobra](https://github.com/NopantsNobra)；仓库：[github.com/NopantsNobra/NetTidy](https://github.com/NopantsNobra/NetTidy)。
