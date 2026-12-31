from __future__ import annotations

import csv
import hashlib
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from .planner import should_skip_path
from .rules import stable_key

CHUNK = 1024 * 1024
LEVELS = ("fast", "standard", "deep")
# 第一遍只做初筛；standard/fast 都会漏掉「首尾相同、中段不同」的文件，
# 所以默认再跑一遍全文件哈希复核（两阶段），把误判组剔出去。
PHASE1_METHOD = {"fast": "大小 + 文件名", "standard": "大小 + 首尾各 1MB 哈希", "deep": "大小 + 全文件 SHA-256"}
VERIFY_METHOD = "大小 + 全文件 SHA-256（内部签名）"


@dataclass
class DuplicateRow:
    duplicate_group_id: str
    path: str
    size: int
    mtime: float
    hash_method: str
    hash_value: str
    is_hardlink: bool
    suggested_keep: bool
    reason: str
    phase1_method: str = ""
    verify_method: str = ""
    verify_value: str = ""
    verified: bool = False
    conflict_note: str = ""
    file_identity: tuple[int, int] | None = None
    link_count: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DuplicateGroup:
    """按组汇总：只有 verified 组里的非保留项才允许删除。"""

    duplicate_group_id: str
    size: int
    verified: bool
    file_count: int
    keep_path: str
    deletable_paths: list[str]
    verified_hash: str
    reclaimable_bytes: int
    note: str

    def to_dict(self) -> dict:
        return asdict(self)


KEEP_POLICIES = ("shortest", "oldest", "newest", "prefer_root")
KEEP_POLICY_LABEL = {
    "shortest": "路径最短",
    "oldest": "修改时间最早",
    "newest": "修改时间最新",
    "prefer_root": "指定目录优先",
}


def _prefer_root_keys(prefer_root: str | None) -> tuple[str, ...]:
    """指定目录的两种写法都要认：用户填的（可能是符号链接路径）与解析后的真实路径（诊断行用的是后者）。"""
    if not prefer_root:
        return ()
    keys = {os.path.normcase(os.path.abspath(prefer_root))}
    try:
        keys.add(os.path.normcase(os.path.realpath(prefer_root)))
    except OSError:
        pass
    return tuple(keys)


def keep_sort_key(policy: str, prefer_root: str | None = None):
    """保留建议的排序键：返回给 sorted() 用的 key 函数。只是「建议」，删不删仍由用户逐个勾选。

    - shortest：路径最短（层级最少）， longstanding 默认；
    - oldest / newest：修改时间最早 / 最新；
    - prefer_root：落在指定目录（如收藏目录）下的优先，其次路径最短。
    """
    if policy not in KEEP_POLICIES:
        raise ValueError("保留建议策略必须是 shortest、oldest、newest 或 prefer_root")
    root_keys = _prefer_root_keys(prefer_root)

    def key_of(path, mtime: float = 0.0):
        text = str(path)
        probe = os.path.normcase(os.path.abspath(text))
        under_root = 0 if any(probe.startswith(key.rstrip(os.sep) + os.sep) for key in root_keys) else 1
        if policy == "oldest":
            return (under_root if policy == "prefer_root" else 0, mtime, text.casefold(), text)
        if policy == "newest":
            return (-mtime, text.casefold(), text)
        if policy == "prefer_root":
            return (under_root, len(Path(text).parts), text.casefold(), text)
        return (len(Path(text).parts), text.casefold(), text)

    return key_of


def detect_duplicates(
    root: str, level: str = "standard", workers: int = 4, verify: bool = True, progress=None,
    keep_policy: str = "shortest", keep_root: str | None = None,
) -> list[DuplicateRow]:
    """两阶段重复检测：第一遍按 level 初筛，第二遍默认对候选组做全文件哈希复核。

    `keep_policy` / `keep_root` 只影响「建议保留哪一份」的标记，不改变分组与可删判定口径。
    """
    if level not in LEVELS:
        raise ValueError("重复文件检测级别必须是 fast、standard 或 deep")
    if keep_policy not in KEEP_POLICIES:
        raise ValueError("保留建议策略必须是 shortest、oldest、newest 或 prefer_root")
    if keep_policy == "prefer_root" and not (keep_root or "").strip():
        raise ValueError("指定目录优先需要提供 keep_root")
    base = Path(root).resolve()
    if not base.is_dir():
        raise ValueError(f"目录不存在或不是文件夹: {base}")
    files = collect_files(base, progress)
    by_size: dict[int, list[Path]] = {}
    for path in files:
        try:
            by_size.setdefault(path.stat().st_size, []).append(path)
        except OSError:
            continue
    rows: list[DuplicateRow] = []
    group_index = 1
    sizes = sorted(by_size)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for number, size in enumerate(sizes, 1):
            if progress:
                progress(number, len(sizes), f"{size} 字节这一组")
            group = sorted(by_size[size], key=lambda p: stable_key(p, "file"))
            if len(group) < 2:
                if size == 0:
                    rows.append(_singleton_row(group[0], group_index))
                    group_index += 1
                continue
            for initial_hash, cluster in _clusters(group, level, workers, pool):
                if len(cluster) < 2:
                    continue
                confirmed, rejected, verified = _verify_cluster(cluster, level, workers, verify, initial_hash, pool)
                for verify_hash, members in confirmed:
                    rows.extend(_group_rows(members, size, level, f"dup-{group_index}", verify_hash, verified, "", keep_policy, keep_root))
                    group_index += 1
                if rejected:
                    rows.extend(
                        _group_rows(
                            rejected,
                            size,
                            level,
                            f"dup-{group_index}-recheck",
                            "",
                            False,
                            "复核剔除：初筛相同但全文哈希未形成重复组",
                            keep_policy,
                            keep_root,
                        )
                    )
                    group_index += 1
    return rows


def collect_files(base: Path, progress=None) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted((name for name in dirnames if not should_skip_path(Path(dirpath) / name)), key=str.casefold)
        filenames.sort(key=str.casefold)
        for name in filenames:
            path = Path(dirpath) / name
            if should_skip_path(path):
                continue
            try:
                if path.is_file():
                    files.append(path)
                    if progress:
                        progress(len(files), 0, name, "去重")
            except OSError:
                continue
    return files


def _singleton_row(path: Path, index: int) -> DuplicateRow:
    try:
        stat = path.stat()
        size, mtime = stat.st_size, stat.st_mtime
    except OSError:
        size, mtime = 0, 0.0
    return DuplicateRow(
        duplicate_group_id=f"zero-{index}",
        path=str(path),
        size=size,
        mtime=mtime,
        hash_method="size",
        hash_value="0",
        is_hardlink=False,
        suggested_keep=True,
        reason="0 字节文件，没有可删副本",
        phase1_method="大小",
        verify_method="不适用",
        verified=False,
        conflict_note="",
    )


def _clusters(group: list[Path], level: str, workers: int,
              pool: ThreadPoolExecutor | None = None) -> list[tuple[str, list[Path]]]:
    signatures: dict[str, list[Path]] = {}
    for path, value in _hash_map(group, level, workers, pool):
        signatures.setdefault(value, []).append(path)
    return [(value, sorted(paths, key=lambda p: stable_key(p, "file"))) for value, paths in sorted(signatures.items())]


def _verify_cluster(
    cluster: list[Path], level: str, workers: int, verify: bool, initial_hash: str,
    pool: ThreadPoolExecutor | None = None
) -> tuple[list[tuple[str, list[Path]]], list[Path], bool]:
    """保留每个独立的全文哈希重复组；仅剔除单例和读取失败项。"""
    if not verify:
        return [("", cluster)], [], False
    if level == "deep":
        return [(initial_hash, cluster)], [], True
    hashes: dict[str, list[Path]] = {}
    for path, value in _hash_map(cluster, "deep", workers, pool):
        hashes.setdefault(value, []).append(path)
    ordered = sorted(hashes.items(), key=lambda item: (-len(item[1]), min(stable_key(p, "file") for p in item[1])))
    confirmed = [(value, sorted(paths, key=lambda p: stable_key(p, "file")))
                 for value, paths in ordered if len(paths) >= 2 and not value.startswith("__error__")]
    rejected = sorted([p for value, paths in ordered if len(paths) < 2 or value.startswith("__error__")
                       for p in paths], key=lambda p: stable_key(p, "file"))
    return confirmed, rejected, True


def _group_rows(
    paths: list[Path],
    size: int,
    level: str,
    group_id: str,
    verify_hash: str,
    verified: bool,
    conflict_note: str,
    keep_policy: str = "shortest",
    keep_root: str | None = None,
) -> list[DuplicateRow]:
    keep = choose_keep(paths, keep_policy, keep_root) if paths else None
    if verified:
        reason, verify_method = "全文哈希一致，确认重复", VERIFY_METHOD
    elif conflict_note:
        reason, verify_method = "复核未通过，不参与删除", f"{VERIFY_METHOD}（不一致）"
    else:
        reason = f"未做第二遍复核，仅按{PHASE1_METHOD[level]}初筛（删除前仍会校验全文哈希）"
        verify_method = "未启用"
    rows: list[DuplicateRow] = []
    for path in paths:
        try:
            stat = path.stat()
            mtime = stat.st_mtime
            identity = (stat.st_dev, stat.st_ino) if stat.st_ino else None
            link_count = stat.st_nlink
        except OSError:
            mtime, identity, link_count = 0.0, None, 0
        rows.append(
            DuplicateRow(
                duplicate_group_id=group_id,
                path=str(path),
                size=size,
                mtime=mtime,
                hash_method=level,
                hash_value=verify_hash,
                is_hardlink=link_count > 1,
                file_identity=identity,
                link_count=link_count,
                suggested_keep=path == keep,
                reason=reason,
                phase1_method=PHASE1_METHOD[level],
                verify_method=verify_method,
                verify_value=verify_hash,
                verified=verified,
                conflict_note=conflict_note,
            )
        )
    return rows


def _hash_map(paths: list[Path], level: str, workers: int,
              pool: ThreadPoolExecutor | None = None) -> list[tuple[Path, str]]:
    """复用诊断级线程池，分批提交以限制 Future 数量；仍按原输入顺序返回。"""
    def one(path: Path) -> tuple[Path, str]:
        try:
            return path, file_signature(path, level)
        except OSError:
            return path, f"__error__{path}"

    def run(executor: ThreadPoolExecutor) -> list[tuple[Path, str]]:
        batch = max(16, min(512, max(1, workers) * 16))
        rows = []
        for start in range(0, len(paths), batch):
            rows.extend(executor.map(one, paths[start:start + batch]))
        return rows

    if pool is not None:
        return run(pool)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as owned:
        return run(owned)


def group_rows(rows: list[DuplicateRow]) -> list[DuplicateGroup]:
    """把行聚成组：可删集合 = 组内没被复核否决、且不是保留项的文件（删除时 executor 仍会重算全文哈希）。"""
    buckets: dict[str, list[DuplicateRow]] = {}
    for row in rows:
        buckets.setdefault(row.duplicate_group_id, []).append(row)
    groups: list[DuplicateGroup] = []
    for group_id in sorted(buckets):
        items = sorted(buckets[group_id], key=lambda r: (bool(r.conflict_note), not r.suggested_keep, r.path.casefold(), r.path))
        usable = [row for row in items if not row.conflict_note]
        rejected = not usable
        verified = bool(usable) and all(row.verified for row in usable)
        keep_row = usable[0] if usable else items[0]
        candidates = [row for row in usable if row is not keep_row and row.file_identity is not None
                      and keep_row.file_identity is not None and row.file_identity != keep_row.file_identity]
        deletable = [row.path for row in candidates]
        if rejected:
            # 复核剔除的组不是重复组：不标保留项，避免界面暗示「留住这个、删那个」
            for row in items:
                row.suggested_keep = False
        note = items[0].conflict_note
        if not note:
            if deletable and verified:
                note = "确认重复，可删除其余副本"
            elif deletable:
                note = "未做第二遍复核，可删除；删除前会校验全文哈希"
            else:
                note = "无可删副本"
        groups.append(
            DuplicateGroup(
                duplicate_group_id=group_id,
                size=keep_row.size,
                verified=verified,
                file_count=len(items),
                keep_path=keep_row.path,
                deletable_paths=deletable,
                verified_hash=keep_row.verify_value,
                reclaimable_bytes=sum(row.size for row in candidates if row.link_count == 1),
                note=note,
            )
        )
    return groups


def summarize(rows: list[DuplicateRow], *, groups: list[DuplicateGroup] | None = None) -> dict:
    if groups is None:
        groups = group_rows(rows)
    return {
        "files_reported": len(rows),
        "groups": len(groups),
        "confirmed_groups": sum(1 for group in groups if group.verified and group.deletable_paths),
        "recheck_rejected_groups": sum(1 for group in groups if not group.verified and "复核剔除" in group.note),
        "deletable_files": sum(len(group.deletable_paths) for group in groups),
        "reclaimable_bytes": sum(group.reclaimable_bytes for group in groups),
    }


def file_signature(path: Path, level: str) -> str:
    stat = path.stat()
    if level == "fast":
        return f"{stat.st_size}:{path.name.casefold()}"
    h = hashlib.sha256()
    h.update(str(stat.st_size).encode())
    with path.open("rb") as f:
        if level == "standard":
            h.update(f.read(CHUNK))
            if stat.st_size > CHUNK:
                f.seek(max(0, stat.st_size - CHUNK))
                h.update(f.read(CHUNK))
        else:
            while True:
                chunk = f.read(CHUNK)
                if not chunk:
                    break
                h.update(chunk)
    return h.hexdigest()


def full_sha256(path: Path) -> str:
    """内部 SHA-256(size 十进制字符串 + 全文件字节)，与 deep 同口径。"""
    h = hashlib.sha256()
    size = path.stat().st_size
    h.update(str(size).encode())
    with path.open("rb") as f:
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def is_hardlink(path: Path) -> bool:
    try:
        return path.stat().st_nlink > 1
    except Exception:
        return False


def choose_keep(paths: list[Path], policy: str = "shortest", prefer_root: str | None = None) -> Path:
    """按策略挑「建议保留」的一份；默认路径最短，与 v1.3 以来的口径一致。"""
    key_of = keep_sort_key(policy, prefer_root)
    mtimes: dict[str, float] = {}
    for path in paths:
        try:
            mtimes[str(path)] = path.stat().st_mtime
        except OSError:
            mtimes[str(path)] = 0.0
    return sorted(paths, key=lambda p: key_of(p, mtimes[str(p)]))[0]


def apply_keep_policy(rows: list[DuplicateRow], policy: str, prefer_root: str | None = None) -> list[DuplicateGroup]:
    """不重新哈希，只按新策略重算每组的「建议保留」并重建分组；勾选状态由调用方清空。"""
    key_of = keep_sort_key(policy, prefer_root)
    by_group: dict[str, list[DuplicateRow]] = {}
    for row in rows:
        by_group.setdefault(row.duplicate_group_id, []).append(row)
    for members in by_group.values():
        usable = [row for row in members if not row.conflict_note]
        keep = sorted(usable, key=lambda r: key_of(r.path, r.mtime))[0] if usable else None
        for row in members:
            row.suggested_keep = keep is not None and row.path == keep.path
    return group_rows(rows)


def write_duplicate_report(rows: list[DuplicateRow], csv_path: str | Path) -> Path:
    out = Path(csv_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()) if rows else list(DuplicateRow.__dataclass_fields__.keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))
    return out
