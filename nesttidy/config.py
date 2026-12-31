from __future__ import annotations

import json
import os
import threading
from dataclasses import dataclass, field, replace
from pathlib import Path

APP_NAME = "理巢 NestTidy"
# 1.9.0：分发形态阶段起点——管理员裁决解除 EXE 暂缓、启动封装准备；文档一致性治理：
# ROADMAP 新增「当前态速查表」为唯一当前态权威，修正风险台账提权条目与 guard 表述。
# 规则语义、计划/报告格式与 RULE_VERSION 均未变（按 AGENTS.md 6.1 严格口径本更接近 patch，
# 管理员以 1.9.0 作为 EXE 阶段起点，裁决优先）。EXE 构建期工具仅用于打包，运行时零依赖不变。
# 1.8.21：修复主启动入口 start_nesttidy.bat 的编码缺陷——原文件以 LF 行尾 + UTF-8 中文保存，
# cmd.exe 下 %VAR% 被截断、中文提示被当命令执行，双击无法打开浏览器/服务（管理员实机用 CLI
# 直接跑故未暴露）。转 CRLF + GBK，实测双击 HTTP 200、Chrome 真实发起 /api/health 请求；
# 新增 test_web_plans.py:PortBindingTests 字节格式断言（CRLF + GBK 可解码），旧文件上先红。
# 规则语义与 RULE_VERSION 未变。
# 1.8.1：修复权限修复工具链噪音——run_attrib / run_icacls 的 subprocess.run(text=True) 补
# encoding="utf-8", errors="replace"。中文 Windows 上 attrib/icacls 输出 GBK，UTF-8 模式解码
# 抛 UnicodeDecodeError（读取线程，不传播主流程、产品行为不变，但 stderr 刷堆栈）。规则语义与
# RULE_VERSION 未变；新增 tests/test_repair_seams.py 3 例（接线 + 中文路径行为级 + 变异已验证）。
# 1.8.0：新增 R6「移动完成后变空的目录一并删除」（move 收尾清扫资源根以外的空目录，
# 逐条写 rmdir 事务行）；撤销侧 rmdir 行由「不重放」改为「重建目录」，删掉的空目录可原样还原。
# 1.7.1：审计修复 10 项——repair 的 icacls 传参 / 账户名取不到 / 不跟随链接，/api/repair 补齐两项转发，
# copy 边界复查前移到 mkdir 之前，Web 请求来源防线（Host + Origin + 只收 JSON），进度槽加锁与淘汰口径统一，
# 非 Windows 回收站逐行失败，复制方式未填输出目录前置提示，--host 非本机一行报错。规则语义与 RULE_VERSION 未变。
# 1.7.0：P0-2 scandir 元数据复用 / P0-3 单次规划内 resolve 记忆化（规则语义与计划输出不变）；
# P1-2 服务端 per-plan 执行锁 + progress_key 幂等（同 plan 并发执行 409）。历次版本明细见 ROADMAP。
# 1.8.2：A1 执行及撤销边界保护；Windows CI 243 例，规则语义不变。
# 1.8.5：A4 真实重复子组、deep 哈希复用及硬链接估算。
# 1.8.4：A3 事务意图持久化及撤销身份校验。
# 1.8.3：A2 防重放、运行计划保留及重叠目录写任务互斥。
# 1.8.6：C1 惰性分页索引，规则及计划/报告格式不变。
# 1.8.7：C2 进度发布节流，不改变规则或终态契约。
# 1.8.8：C3 计划缓存条目预算第一切片。
# 1.8.9：C3 紧凑记录与路径字符串复用，外部格式不变。
# 1.8.10：工作台视觉与可访问性改造，规则不变。
# 1.8.11：紧凑预览、提前选择执行方式、重复明细索引。
# 1.8.12：复用去重哈希线程池及有界提交。
# 1.8.13：无写入 keep 的同路径预检去重。
# 1.8.14：有界预览 DOM、轻量摘要和服务端完整筛选。
# 1.8.15：D1 普通 Windows 枚举条目元数据复用。
# 1.8.16：依据连续 20 万文件基准校准默认缓存预算。
# 1.8.17：D3 残留目录祖先闭包短路。
# 1.8.18：展示统计目录级缓存及减少临时列表。
# 1.8.19：重复文件明细有界分页与跨页勾选。
# 1.8.20：辅助结果表格统一有界分页。
# 1.15.0：操作体验专项 + 整理效果可视化第一切片（规则语义、计划/报告格式与 RULE_VERSION 均未变）——
# 最近目录（配置新增 recent_roots，上限 8）；路径预检返回磁盘可用空间，计划载荷带目标盘可用空间；
# 整理效果统计（层级、含文件目录数、文件数守恒、同名处理、覆盖 0）；按资源包的整理前后目录树对照
# 端点 /api/plan/tree（从冻结计划映射派生，不在前端重推规则）；整理方式说明卡与重设计的执行确认；
# 路径分色/单击复制；跨页选择汇总；任务历史一级入口；「权限修复」更名「文件属性修复」。
# 1.16.0：整理预览专项收尾（规则语义、计划/报告格式与 RULE_VERSION 均未变）——树视图随「只看会变的 /
# 只看改名 / 只看原地不动」筛选联动（隐藏无关目录、保留层级）；同名处理详情块（来源、最终名、依据，
# 样例上限 50）；异常摘要条 + 异常卡片直达清单入口（异常清单仍只在诊断页维护一份）。
# 1.17.0：重复文件与恢复专项 + 目录树点选过滤（规则语义、计划/报告格式与 RULE_VERSION 均未变）——
# 重复文件：分组卡片头（文件名/大小/份数/可释放）、行动作标签、保留建议四选一（路径最短/最早/最新/指定目录优先，
# 只改建议与可删集合、不重新哈希、切换后清空勾选）、彻底删除标为高级；恢复：撤销前预检（dry-run，同一套校验、
# 不改盘）先展示能恢复/无需处理/无法恢复再确认，恢复中心（能力说明 + 历史动作：预检并撤销 / 打开目录 / 续跑 +
# 手动日志路径合并入口）；目录树点节点 → 对照表只看该目录直接包含的文件。
APP_VERSION = "1.17.0"
# v4：新增 R6——执行收尾清扫「移动完成后变空」的目录（不含资源根）；
# undo 对 rmdir 行改为重建目录（可还原）。R0–R5 语义未变。
# v3：R1 不再是终态（穿透后必须继续 R0-R4）；R5 增加「前缀无法区分时的路径短码兜底」；
# 单文件名分量硬上限 180 落实到 R5 与 clean_name 两处。
RULE_VERSION = "P0-R0-R5-R6-v5"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8766

INCOMPLETE_SUFFIXES = (
    ".crdownload",
    ".part",
    ".!qb",
    ".aria2",
    ".tmp",
    ".downloading",
    ".xltd",
    ".td",
    ".td.cfg",
    ".bc!",
    ".!ut",
)

REPORT_DIR_NAME = "理巢报告"
OUTPUT_DIR_PREFIX = "理巢输出_"
# 历史隔离区前缀：v1.3.0 起重复副本改走 Windows 回收站，旧隔离目录仍参与扫描跳过，避免被当成资源包。
QUARANTINE_DIR_PREFIX = "理巢隔离_"

CONFIG_FILE_NAME = "理巢配置.json"
# 路线图 P1「最小化本地配置」：只放上次的源目录、最近目录与端口。规则阈值、语义、排除编辑器一律不开放。
_CONFIG_LOCK = threading.Lock()
# 最近目录上限：首页只放一行可点的快捷入口，再多就得滚动，反而挡住源目录输入框。
RECENT_ROOTS_LIMIT = 8


@dataclass
class LocalConfig:
    selected_root: str = ""
    port: int = DEFAULT_PORT
    # v1.15.0：最近使用过的源目录（去重、最近在前）。selected_root 仍是「上一次」的权威字段，
    # recent_roots[0] 与它保持一致；老配置文件没有该字段时按空列表处理，不报错。
    recent_roots: list[str] = field(default_factory=list)


def config_path(base_dir: str | Path | None = None) -> Path:
    """与理巢报告、历史库同一口径：跟着启动目录走，不在被整理目录内另设位置。"""
    return (Path(base_dir).resolve() if base_dir else Path.cwd()) / CONFIG_FILE_NAME


def _clean_root(raw: str) -> str:
    return raw.strip().strip('"').strip("'").strip()


def _dedupe_roots(roots: list[str]) -> list[str]:
    """去重保序；大小写与分隔符差异按 Windows 口径视为同一目录（normcase + abspath）。"""
    seen: set[str] = set()
    result: list[str] = []
    for item in roots:
        cleaned = _clean_root(item)
        if not cleaned:
            continue
        key = os.path.normcase(os.path.abspath(cleaned))
        if key in seen:
            continue
        seen.add(key)
        result.append(cleaned)
    return result


def load_local_config(base_dir: str | Path | None = None) -> LocalConfig:
    """读取本地配置；文件不存在即默认值。字段损坏时显式报错，绝不静默回落（口径同 v1.4.0 的空路径修复）。"""
    path = config_path(base_dir)
    if not path.exists():
        return LocalConfig()
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
        raise ValueError(f"配置文件无法解析：{path}（{exc}）；删除该文件可恢复默认") from exc
    if not isinstance(data, dict):
        raise ValueError(f"配置文件必须是一个 JSON 对象：{path}")
    root = data.get("selected_root", "")
    port = data.get("port", DEFAULT_PORT)
    recent = data.get("recent_roots", [])
    if not isinstance(root, str):
        raise ValueError(f"配置文件的 selected_root 必须是字符串：{path}")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError(f"配置文件的 port 必须是 1–65535 的整数：{path}")
    if not isinstance(recent, list) or not all(isinstance(item, str) for item in recent):
        raise ValueError(f"配置文件的 recent_roots 必须是字符串数组：{path}")
    return LocalConfig(selected_root=_clean_root(root), port=port,
                       recent_roots=_dedupe_roots(recent)[:RECENT_ROOTS_LIMIT])


def save_local_config(config: LocalConfig, base_dir: str | Path | None = None) -> Path:
    """原子写回（临时文件 + replace），进程被杀也不会留下半个 JSON。"""
    path = config_path(base_dir)
    tmp = path.with_name(path.name + ".tmp")
    payload = {"selected_root": config.selected_root, "port": config.port,
               "recent_roots": _dedupe_roots(config.recent_roots)[:RECENT_ROOTS_LIMIT]}
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return path


def remember_selected_root(root: str, base_dir: str | Path | None = None) -> Path:
    """试运行/诊断/修复成功后写回「上次的源目录」，并把它提到最近目录首位；端口保持文件里的值。"""
    cleaned = _clean_root(root)
    if not cleaned:
        raise ValueError("不记录空源目录")
    with _CONFIG_LOCK:
        config = load_local_config(base_dir)
        recent = _dedupe_roots([cleaned, *config.recent_roots])[:RECENT_ROOTS_LIMIT]
        return save_local_config(replace(config, selected_root=cleaned, recent_roots=recent), base_dir)


def forget_recent_root(root: str, base_dir: str | Path | None = None) -> Path:
    """从最近目录里移除一项（首页的 × 按钮）。不动 selected_root：它只由成功操作刷新。"""
    cleaned = _clean_root(root)
    with _CONFIG_LOCK:
        config = load_local_config(base_dir)
        key = os.path.normcase(os.path.abspath(cleaned)) if cleaned else None
        recent = [item for item in config.recent_roots
                  if key is None or os.path.normcase(os.path.abspath(item)) != key]
        return save_local_config(replace(config, recent_roots=recent), base_dir)
