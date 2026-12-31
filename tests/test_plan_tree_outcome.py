"""v1.15.0 整理效果统计与目录树对照的后端契约。

两条口径必须守住：
1. 整理效果（层级 / 含文件目录数 / 文件数 / 同名处理 / 覆盖）全部从冻结计划的映射派生，
   文件数前后必须相等——这是「整理不改内容」的硬保证，不能靠前端凑数；
2. 目录树对照只按资源包给出「整理前 / 整理后」的目录清单与计数，超过上限要显式标注 truncated，
   而不是悄悄少给；不属于该计划的资源包必须拒绝。
"""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from nesttidy import web
from nesttidy.planner import build_plan
from nesttidy.reports import outcome_stats, package_tree, plan_display_stats


def _fixture(base: Path) -> Path:
    """两包：A 四层套娃 + 两个单文件同名目录；B 剧集两层 + 字幕子目录。"""
    a = base / "下载" / "电影A"
    (a / "网盘" / "解压后" / "正文").mkdir(parents=True)
    (a / "网盘" / "解压后" / "正文" / "01.mp4").write_text("v1", encoding="utf-8")
    (a / "花絮").mkdir()
    (a / "花絮" / "cover.jpg").write_text("c", encoding="utf-8")
    b = base / "下载" / "剧集B"
    (b / "Season 1" / "subs").mkdir(parents=True)
    (b / "Season 1" / "ep01.mkv").write_text("e", encoding="utf-8")
    (b / "Season 1" / "subs" / "ep01.srt").write_text("s", encoding="utf-8")
    return base / "下载"


class OutcomeStatsTests(unittest.TestCase):
    def test_files_are_conserved_and_depth_dirs_follow_mappings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_plan(str(_fixture(Path(tmp))), "batch")
            outcome = plan_display_stats(plan)["readable"]["outcome"]
            self.assertEqual(outcome["files"], len(plan.mappings))
            self.assertEqual((outcome["files"], outcome["overwrites"]), (4, 0))
            # 两个包的最深层级：整理前 3（网盘/解压后/正文），整理后文件最多落在包根下一层
            self.assertEqual(outcome["depth_before"], 3)
            self.assertLess(outcome["depth_after"], outcome["depth_before"])
            # 含文件的目录只数映射里出现过的目录；整理前至少包含每个套娃层
            self.assertGreaterEqual(outcome["dirs_before"], 4)
            self.assertLess(outcome["dirs_after"], outcome["dirs_before"])
            self.assertIn("源目录整理前后", outcome["note"])   # move 模式的说明口径

    def test_copy_mode_explains_that_source_stays_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _fixture(base)
            plan = build_plan(str(root), "batch", str(base / "out"))
            outcome = plan_display_stats(plan)["readable"]["outcome"]
            self.assertIn("源目录本身不会被改动", outcome["note"])
            self.assertEqual(outcome["files"], len(plan.mappings))
            self.assertEqual(outcome["folders_removed"], 0)   # copy 不清源目录空壳

    def test_dir_counts_match_independent_recomputation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = _fixture(base)
            plan = build_plan(str(root), "batch")
            roots = list(plan.resource_roots)

            def rel_dirs(path: str, base_dir: str) -> set[str]:
                rel = Path(path).relative_to(base_dir)
                return {str(rel.parent).replace("/", "\\") if str(rel.parent) != "." else ""}

            before: set[str] = set()
            after: set[str] = set()
            for mapping in plan.mappings:
                pkg = next(r for r in roots if Path(mapping.original_path).is_relative_to(Path(r)))
                before |= rel_dirs(mapping.original_path, pkg)
                after |= rel_dirs(mapping.planned_target_path, pkg)
            outcome = outcome_stats(plan)
            self.assertEqual(outcome["dirs_before"], len(before))
            self.assertEqual(outcome["dirs_after"], len(after))


class PackageTreeTests(unittest.TestCase):
    def test_tree_lists_before_and_after_directories_with_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = _fixture(base)
            plan = build_plan(str(root), "batch")
            package_b = str(root / "剧集B")
            tree = package_tree(plan, package_b)
            self.assertEqual((tree["files"], tree["files_after"]), (2, 2))
            self.assertEqual(tree["mode"], "move")
            before_paths = {d["path"]: d for d in tree["before"]["dirs"]}
            after_paths = {d["path"]: d for d in tree["after"]["dirs"]}
            subs_dir = os.path.join("Season 1", "subs")   # package_tree 的 path 字段用系统分隔符
            self.assertIn(subs_dir, before_paths)
            self.assertEqual(before_paths[subs_dir]["moving"], 1)   # 字幕会被提走，目录因此变空
            self.assertTrue(any(d.get("arriving") for d in after_paths.values()))
            self.assertTrue(tree["show_names"])   # 小包附文件名
            self.assertEqual(tree["before"]["truncated"], False)

    def test_tree_truncates_explicitly_and_rejects_foreign_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _fixture(Path(tmp).resolve())
            plan = build_plan(str(root), "batch")
            package_a = str(root / "电影A")
            tree = package_tree(plan, package_a, limit=1)
            self.assertEqual(len(tree["before"]["dirs"]), 1)
            self.assertTrue(tree["before"]["truncated"])
            self.assertEqual(tree["before"]["total"], 2)
            with self.assertRaises(ValueError):
                package_tree(plan, str(root / "不属于计划"))
            with self.assertRaises(ValueError):
                package_tree(plan, "")

    def test_copy_mode_tree_reads_after_side_from_output_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = _fixture(base)
            plan = build_plan(str(root), "batch", str(base / "out"))
            tree = package_tree(plan, str(root / "电影A"))
            self.assertEqual(tree["mode"], "copy")
            self.assertEqual(tree["output_root"], str(base / "out"))
            self.assertEqual(tree["files"], tree["files_after"])


class RenamedAndIssueSummaryTests(unittest.TestCase):
    """v1.16.0：同名处理样例与异常摘要——都从冻结计划派生，供预览页直接解释「改成了什么名」「哪里要注意」。"""

    def _r5_fixture(self, base: Path) -> Path:
        resource = base / "srcC" / "R"
        for rel in ("分叉一/cover.jpg", "分叉二/cover.jpg", "合集/外壳/内层/deep.txt", "说明.txt", "未完成.part"):
            target = resource / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("x", encoding="utf-8")
        return base / "srcC"

    def test_renamed_samples_explain_source_and_final_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_plan(str(self._r5_fixture(Path(tmp).resolve())), "batch")
            view = plan_display_stats(plan)["readable"]
            self.assertEqual(view["counts"]["renamed"], 2)
            samples = view["renamed_samples"]
            self.assertEqual(len(samples), 2)
            self.assertEqual({s["before"].replace(os.sep, "/") for s in samples}, {"分叉一/cover.jpg", "分叉二/cover.jpg"})
            self.assertEqual({s["after"].replace(os.sep, "/") for s in samples}, {"分叉一-cover.jpg", "分叉二-cover.jpg"})
            self.assertTrue(all(s["root_name"] == "R" for s in samples))
            self.assertTrue(all(s["why"] for s in samples))
            self.assertTrue(all(s["trace"].startswith("R5") for s in samples))

    def test_renamed_samples_are_bounded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            resource = base / "many" / "R"
            for index in range(60):
                (resource / f"分支{index:02d}").mkdir(parents=True)
                (resource / f"分支{index:02d}" / "cover.jpg").write_text("x", encoding="utf-8")
            plan = build_plan(str(base / "many"), "batch")
            view = plan_display_stats(plan)["readable"]
            self.assertEqual(view["counts"]["renamed"], 60)
            self.assertEqual(len(view["renamed_samples"]), 50)   # RENAMED_SAMPLE_LIMIT；其余去对照表「只看改名」

    def test_issue_summary_counts_every_issue_by_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_plan(str(self._r5_fixture(Path(tmp).resolve())), "batch")
            view = plan_display_stats(plan)["readable"]
            summary = {item["code"]: item["count"] for item in view["issue_summary"]}
            self.assertEqual(summary.get("DOWNLOAD_IN_PROGRESS"), 1)
            self.assertEqual(sum(summary.values()), len(plan.issues))
            self.assertEqual(view["cards"][6]["label"], "异常项")
            self.assertEqual(view["cards"][6]["value"], len(plan.issues))

    def test_tree_dirs_carry_renamed_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._r5_fixture(Path(tmp).resolve())
            plan = build_plan(str(root), "batch")
            tree = package_tree(plan, str(root / "R"))
            before = {d["path"]: d for d in tree["before"]["dirs"]}
            self.assertEqual(sum(d.get("renamed", 0) for d in before.values()), 2)
            after_root = next(d for d in tree["after"]["dirs"] if d["path"] == "")
            self.assertEqual(after_root["renamed"], 2)


class PlanTreeEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        web.PLANS.clear()

    def test_tree_endpoint_uses_frozen_plan_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _fixture(Path(tmp).resolve())
            plan = build_plan(str(root), "batch")
            plan_id = web.PLANS.put(plan)
            tree = web.PLANS.tree(plan_id, str(root / "剧集B"), 2000)
            self.assertEqual(tree["files"], 2)
            with self.assertRaises(ValueError):
                web.PLANS.tree(plan_id, str(root / "剧集B" / "不存在"), 2000)
            with self.assertRaises(ValueError):
                web.PLANS.tree("missing-id", str(root / "剧集B"), 2000)


if __name__ == "__main__":
    unittest.main()
