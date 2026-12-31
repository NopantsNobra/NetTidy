"""UI contracts: keep behavior IDs, distinguish risk and preserve keyboard access."""
import unittest

from nesttidy.ui import INDEX_HTML


class WorkspaceVisualContractTests(unittest.TestCase):
    def test_semantic_regions_and_input_labels(self):
        for marker in ('aria-labelledby="workspaceTitle"', 'for="root"', 'for="mode"',
                       'for="output"', 'aria-live="polite"', 'aria-controls="panel-preview"',
                       'role="tabpanel"', 'aria-label="整理前后对照"'):
            self.assertIn(marker, INDEX_HTML)

    def test_v115_operation_experience_contracts(self):
        """v1.15.0：最近目录、整理方式说明卡、整理效果、目录树对照、路径复制、历史入口、术语。"""
        for marker in ('id="recentRoots"', 'data-recent=', 'data-forget=', 'forgetRecent(',
                       'id="modeCard"', 'renderModeCard(', 'target_free_bytes', 'free_bytes',
                       'id="outcome"', 'renderOutcome(', '覆盖已有文件', '文件数量',
                       'id="viewSwitch"', 'data-view="tree"', 'setView(', 'renderTree(', '/api/plan/tree',
                       'data-copy=', 'fallbackCopy(', 'id="historyLink"', 'openHistory(', 'id="historyTitle"',
                       '查看已选清单', '清空跨页选择', '跨页累计', 'showSelectedList(', 'clearSelection(',
                       '文件属性修复', '执行所选属性修复', 'Zone.Identifier（网络来源标记）'):
            self.assertIn(marker, INDEX_HTML, marker)
        # 「权限修复」作为页签/面板名已退役，避免被当成 NTFS 权限工具；解释段里允许出现该词
        self.assertNotIn('<b>权限修复</b>', INDEX_HTML)
        self.assertNotIn('<h2>权限修复</h2>', INDEX_HTML)
        # 做种/媒体库警示必须出现在原地整理的确认里
        self.assertIn('正在做种', INDEX_HTML)
        self.assertIn('媒体库', INDEX_HTML)

    def test_v116_preview_finishing_contracts(self):
        """v1.16.0：树视图随筛选联动、同名处理块、异常摘要条与异常卡片直达入口。"""
        for marker in ('renamed_samples', 'renderRenamedBlock(', 'id="renamedBlock"', '只看改名',
                       'issue_summary', 'renderIssueStrip(', 'id="issueStrip"', 'openIssues(', 'id="issuesTitle"',
                       "issueCard.classList.add('clickable')", 'nodeSame', 'tree-note-filter',
                       '仅显示有文件换位置的目录', '仅显示有文件改名的目录'):
            self.assertIn(marker, INDEX_HTML, marker)

    def test_v117_duplicate_and_recovery_contracts(self):
        """v1.17.0：保留建议、分组卡片、撤销前预检、恢复中心、续跑入口、目录树点选过滤。"""
        for marker in ('id="keepPolicy"', 'id="keepRoot"', 'applyKeepPolicy(', '/api/duplicates/keep-policy',
                       '建议保留', 'row-action', '打开保留项位置', '高级：彻底删除（不可撤销）',
                       '/api/undo-preview', '撤销前预检', '可恢复：', '无法恢复：',
                       'id="recoveryCenter"', 'recovery-legend', 'data-history-resume', 'resumeTask(', '预检并撤销',
                       'data-dir=', 'setDirFilter(', "chip.id='dirChip'", 'dirFilter', '只看目录'):
            self.assertIn(marker, INDEX_HTML, marker)

    def test_keyboard_and_risk_feedback(self):
        for marker in ('button:focus-visible', 'prefers-reduced-motion:reduce',
                       'aria-pressed', 't.tabIndex = on ? 0 : -1',
                       'if(opts.danger) noBtn.focus()', "if(e.key==='Tab')",
                       "btn.classList.toggle('danger', !isCopy && !planExecuted)",
                       "confirmText:'确认原地整理', danger:true"):
            self.assertIn(marker, INDEX_HTML)

    def test_narrow_controls_keep_touch_targets(self):
        self.assertIn("input:not([type=checkbox]),select,button{min-height:44px}", INDEX_HTML)
        self.assertIn(".preview-nav input[type=number]{min-height:44px}", INDEX_HTML)

    def test_placeholder_and_disabled_text_use_contrast_tokens(self):
        self.assertIn("--placeholder: #63746d", INDEX_HTML)
        self.assertIn("--disabled-ink: #53645c", INDEX_HTML)
        self.assertIn("input[type=text]::placeholder{color:var(--placeholder)}", INDEX_HTML)
        self.assertIn("button:disabled{background:#e3e9e6;color:var(--disabled-ink)", INDEX_HTML)

    def test_workspace_flow_and_copy_destination_state(self):
        for marker in ('class="workspace-flow"', 'class="flow-node source-node"',
                       'class="flow-node process-node"', 'class="flow-node destination-node"',
                       'aria-describedby="outputHint"', "function updateWorkspaceMode()",
                       "output.disabled = !copying", "原地整理会直接在源目录内调整文件位置",
                       "整理后的文件将复制到这里，源目录内容保持不变"):
            self.assertIn(marker, INDEX_HTML)
        self.assertIn("grid-template-columns:minmax(0,1.35fr) 26px minmax(220px,1fr) 26px minmax(220px,1fr)", INDEX_HTML)
        self.assertIn("@media(max-width:1050px){.workspace-flow{grid-template-columns:minmax(0,1fr);", INDEX_HTML)

    def test_large_preview_keeps_bounded_scroll_and_pagination(self):
        for marker in ('max-height:60vh', 'overflow:auto', '.scrollbox th{position:sticky',
                       'min-width:800px;table-layout:fixed', '/api/plan/rows', 'PREVIEW_PAGE = 80',
                       'limit:PREVIEW_PAGE'):
            self.assertIn(marker, INDEX_HTML)

    def test_execution_choice_precedes_first_plan_and_idle_progress_is_compact(self):
        self.assertLess(INDEX_HTML.index('id="execMode"'), INDEX_HTML.index('onclick="makePlan()"'))
        self.assertEqual(INDEX_HTML.count('id="execMode"'), 1)
        self.assertIn('.task-progress.idle{display:none}', INDEX_HTML)
        self.assertIn("fill.closest('.task-progress')", INDEX_HTML)

    def test_duplicate_render_uses_single_group_index(self):
        self.assertIn("api('/api/duplicates/groups'", INDEX_HTML)
        self.assertIn("api('/api/duplicates/rows'", INDEX_HTML)
        self.assertNotIn('data.rows.filter(r=>r.duplicate_group_id===g.duplicate_group_id)', INDEX_HTML)

    def test_preview_has_bounded_pages_and_stale_request_guard(self):
        for marker in ('GROUP_OPTIONS = 100', "view:'summary'", 'filter:kind',
                       'request!==previewRequest', 'id="pageNext"', 'id="groupSelect"'):
            self.assertIn(marker, INDEX_HTML)
        self.assertNotIn('g.rows = g.rows.concat', INDEX_HTML)

    def test_duplicate_page_bounds_and_selection_independence(self):
        for marker in ('const DUP_PAGE=80', 'limit:DUP_PAGE',
                       'dupState.selected', 'view:\'paged\'', '源目录已改变，请重新诊断重复文件',
                       '删除本组已选副本', '全选本页可删副本'):
            self.assertIn(marker, INDEX_HTML)
        self.assertNotIn("scope.querySelectorAll('.delbox:checked')", INDEX_HTML)

    def test_readonly_result_tables_are_bounded(self):
        for marker in ('const RESULT_PAGE=80', 'rows.slice(offset,offset+RESULT_PAGE)',
                       "mountPagedRows('folders'", "mountPagedRows('issues'",
                       "mountPagedRows('dupResult'", "mountPagedTable('repairResult'",
                       "mountPagedTable('execResult'", "mountPagedRows(fromHistory?'historyUndoResult':'execResult'",
                       "mountPagedRows('history'", '仅加载 '):
            self.assertIn(marker, INDEX_HTML)
        self.assertNotIn('v.folders.map(', INDEX_HTML)
        self.assertNotIn('plan.issues.map(', INDEX_HTML)
