"""v1.17.0 重复文件与恢复专项的后端契约。

守住三件事：
1. 保留建议只是「建议」：四种策略只改变哪一份被标成保留项与随之而来的可删集合，不自动删除任何东西；
   切换策略不重新哈希，且旧勾选必须由前端清空（可删集合已变）。
2. 撤销前预检与真正撤销共用同一套校验，但预检不删、不建、不移动任何东西，也不收走日志；
   结果三分类（可恢复 / 无需处理 / 无法恢复）必须与逐条结果一致。
3. 目录树点节点过滤对照表：`/api/plan/rows` 的 dir 过滤按「整理前直接位于该目录下」判定，不读盘。
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from nesttidy import web
from nesttidy.duplicate import KEEP_POLICIES, apply_keep_policy, detect_duplicates, group_rows
from nesttidy.executor import execute_plan
from nesttidy.planner import build_plan
from nesttidy.recovery import undo_transaction
from nesttidy.web import DuplicateView, _undo_summary


def _post(port: int, path: str, body: dict) -> tuple[int, dict]:
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as exc:
        return exc.code, json.load(exc)


def _dup_fixture(base: Path) -> Path:
    """两份内容相同、路径与时间都不同的副本：收藏/很深/x.bin（新）与 临时/x.bin（旧）。"""
    (base / "收藏" / "很深").mkdir(parents=True)
    (base / "临时").mkdir()
    for rel in ("收藏/很深/x.bin", "临时/x.bin"):
        (base / rel).write_text("same", encoding="utf-8")
    os.utime(base / "临时" / "x.bin", (1_000, 1_000))
    os.utime(base / "收藏" / "很深" / "x.bin", (2_000, 2_000))
    return base


class KeepPolicyTests(unittest.TestCase):
    def test_each_policy_picks_the_expected_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _dup_fixture(Path(tmp).resolve())
            cases = {
                "shortest": "临时/x.bin",
                "oldest": "临时/x.bin",
                "newest": "收藏/很深/x.bin",
            }
            for policy, expected in cases.items():
                rows = detect_duplicates(str(root), "deep", keep_policy=policy)
                keeps = [r.path for r in rows if r.suggested_keep]
                self.assertEqual([Path(p).relative_to(root).as_posix() for p in keeps], [expected], policy)
            rows = detect_duplicates(str(root), "deep", keep_policy="prefer_root", keep_root=str(root / "收藏"))
            keeps = [Path(r.path).relative_to(root).as_posix() for r in rows if r.suggested_keep]
            self.assertEqual(keeps, ["收藏/很深/x.bin"])

    def test_prefer_root_accepts_unresolved_spelling_of_the_same_dir(self) -> None:
        """诊断行用的是 resolve() 后的真实路径；用户填的可能是符号链接/未解析路径，两种写法要认成同一目录。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = _dup_fixture(Path(tmp).resolve())
            spelling = os.path.join(tmp, "收藏")        # 未 resolve 的写法
            rows = detect_duplicates(str(root), "deep", keep_policy="prefer_root", keep_root=spelling)
            keeps = [Path(r.path).relative_to(root).as_posix() for r in rows if r.suggested_keep]
            self.assertEqual(keeps, ["收藏/很深/x.bin"])

    def test_apply_keep_policy_rebuilds_groups_without_rehashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _dup_fixture(Path(tmp).resolve())
            rows = detect_duplicates(str(root), "deep")           # 默认 shortest
            self.assertEqual(Path(group_rows(rows)[0].keep_path).relative_to(root).as_posix(), "临时/x.bin")
            groups = apply_keep_policy(rows, "prefer_root", str(root / "收藏"))
            self.assertEqual(Path(groups[0].keep_path).relative_to(root).as_posix(), "收藏/很深/x.bin")
            self.assertEqual([Path(p).relative_to(root).as_posix() for p in groups[0].deletable_paths], ["临时/x.bin"])
            groups = apply_keep_policy(rows, "newest")
            self.assertEqual(Path(groups[0].keep_path).relative_to(root).as_posix(), "收藏/很深/x.bin")

    def test_invalid_policy_and_missing_root_are_explicit_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _dup_fixture(Path(tmp).resolve())
            with self.assertRaises(ValueError):
                detect_duplicates(str(root), "deep", keep_policy="closest")
            with self.assertRaises(ValueError):
                detect_duplicates(str(root), "deep", keep_policy="prefer_root", keep_root="")
            rows = detect_duplicates(str(root), "deep")
            view = DuplicateView(str(root), rows, group_rows(rows))
            with self.assertRaises(ValueError):
                view.apply_keep_policy("prefer_root", "")
            self.assertEqual(len(KEEP_POLICIES), 4)

    def test_policy_endpoint_recomputes_eligible_set(self) -> None:
        import threading

        with tempfile.TemporaryDirectory() as tmp:
            root = _dup_fixture(Path(tmp).resolve())
            rows = detect_duplicates(str(root), "deep")
            view = DuplicateView(str(root), rows, group_rows(rows))
            diagnosis_id = web.DIAGNOSES.put(view)
            server = web.create_server("127.0.0.1", 0)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                status, data = _post(port, "/api/duplicates/keep-policy", {"diagnosis_id": diagnosis_id, "policy": "prefer_root", "keep_root": str(root / "收藏")})
                self.assertEqual(status, 200)
                self.assertEqual(data["keep_policy"], "prefer_root")
                self.assertEqual(data["stats"]["deletable_files"], 1)
                self.assertEqual([Path(key).relative_to(root).as_posix() for key in view.eligible], ["临时/x.bin"])   # 保留收藏副本，可删的是临时副本
                self.assertEqual(_post(port, "/api/duplicates/keep-policy", {"diagnosis_id": diagnosis_id, "policy": "oldest"})[0], 200)
                self.assertEqual(_post(port, "/api/duplicates/keep-policy", {"diagnosis_id": "missing", "policy": "oldest"})[0], 400)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)


class UndoPreviewTests(unittest.TestCase):
    def _moved_fixture(self, base: Path, *, register: bool = False) -> tuple[object, Path]:
        """建夹具 → 冻结计划 →（可选）先登记计划再执行，行分页按计划映射派生、不读盘。"""
        resource = base / "下载" / "R"
        (resource / "外壳" / "内层").mkdir(parents=True, exist_ok=True)
        (resource / "外壳" / "内层" / "a.txt").write_text("x", encoding="utf-8")
        plan = build_plan(str(base / "下载"), "batch")
        if register:
            web.PLANS.clear()
            web.PLANS.put(plan)
        log = base / "task" / "transaction_log.jsonl"
        execute_plan(plan, "move", confirm_move=True, transaction_log=str(log))
        return plan, log

    def _snapshot(self, base: Path) -> list[tuple[str, bytes | None]]:
        items = []
        for path in sorted(base.rglob("*")):
            items.append((str(path.relative_to(base)), path.read_bytes() if path.is_file() else None))
        return items

    def test_preview_reports_restorable_without_touching_disk(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            _, log = self._moved_fixture(base)
            before = self._snapshot(base)
            rows = undo_transaction(str(log), dry_run=True)
            summary = _undo_summary(rows)
            self.assertEqual((summary["restorable"], summary["already"], summary["blocked"]), (3, 0, 0))
            self.assertTrue(all(row.status == "ok" and row.message.startswith("将") for row in rows))
            self.assertEqual(self._snapshot(base), before)          # 预检不删、不建、不移动
            self.assertTrue(log.exists())                              # 预检不收走日志
            real = undo_transaction(str(log))
            self.assertTrue(all(row.status == "ok" for row in real))
            self.assertTrue((base / "下载" / "R" / "外壳" / "内层" / "a.txt").exists())
            self.assertFalse(log.exists())                             # 真撤销全部到位后才收走日志

    def test_blocked_rows_are_counted_with_reasons(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            _, log = self._moved_fixture(base)
            (base / "下载" / "R" / "外壳" / "内层").mkdir(parents=True)
            (base / "下载" / "R" / "外壳" / "内层" / "a.txt").write_text("occupied", encoding="utf-8")   # 原路径被占用
            summary = _undo_summary(undo_transaction(str(log), dry_run=True))
            self.assertEqual(summary["blocked"], 1)
            self.assertEqual(summary["restorable"], 2)
            self.assertTrue(any("原路径" in item["message"] for item in summary["blocked_reasons"]))

    def test_preview_endpoint_and_dir_filtered_rows(self) -> None:
        import threading

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            plan, log = self._moved_fixture(base, register=True)   # 冻结计划先登记，再执行
            plan_id = plan.plan_id
            server = web.create_server("127.0.0.1", 0)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                status, data = _post(port, "/api/undo-preview", {"transaction_log": str(log)})
                self.assertEqual(status, 200)
                self.assertEqual(data["summary"]["restorable"], 3)
                self.assertEqual(len(data["rows"]), 3)
                self.assertEqual(_post(port, "/api/undo-preview", {"transaction_log": ""})[0], 400)
                # 目录过滤：只看「内层」直接包含的文件
                package = str(base / "下载" / "R")
                status, page = _post(port, "/api/plan/rows", {"plan_id": plan_id, "root": package, "offset": 0, "limit": 80})
                self.assertEqual(page["total"], 1)
                status, page = _post(port, "/api/plan/rows", {"plan_id": plan_id, "root": package, "offset": 0, "limit": 80, "dir": "外壳/内层"})
                self.assertEqual((page["total"], page["dir"]), (1, "外壳/内层"))
                status, page = _post(port, "/api/plan/rows", {"plan_id": plan_id, "root": package, "offset": 0, "limit": 80, "dir": "外壳"})
                self.assertEqual(page["total"], 0)          # 子目录里的文件不算「直接位于」
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
