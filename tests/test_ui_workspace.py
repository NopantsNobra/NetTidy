"""UI contracts: keep behavior IDs, distinguish risk and preserve keyboard access."""
import unittest

from nesttidy.ui import INDEX_HTML


class WorkspaceVisualContractTests(unittest.TestCase):
    def test_semantic_regions_and_input_labels(self):
        for marker in ('aria-labelledby="workspaceTitle"', 'for="root"', 'for="mode"',
                       'for="output"', 'aria-live="polite"', 'aria-controls="panel-preview"',
                       'role="tabpanel"', 'aria-label="整理前后对照"'):
            self.assertIn(marker, INDEX_HTML)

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
