// b12 Stage 5 (section 24): MANDATORY research-agent journey.
//
// Runs against the same real workspace-enabled server as
// workspace.spec.js / research.spec.js (real API, real SQLite,
// fixed upstream fixtures). Journey: create project -> agent tab
// -> create plan (approved) -> execute -> state with tasks ->
// integrated report -> second plan -> stop -> resume -> completed
// state re-displayed. HTTP semantics of the plan API itself are
// covered by tests/test_b12_stage1_http.py.
const { test, expect } = require('@playwright/test');

test.setTimeout(120_000);

let workspaceEnabled = false;

test.beforeAll(async ({ request }) => {
  const home = await request.get('/');
  const html = await home.text();
  workspaceEnabled = html.includes('name="glm-workspace" content="1"');
});

test.beforeEach(async () => {
  test.skip(!workspaceEnabled, 'workspace not enabled on this server');
});

test('agent journey: plan, execute, state, report, stop, resume', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('#workspace-section')).toBeVisible();

  await page.fill('#ws-new-project-title', 'エージェントジャーニー');
  await page.click('#ws-create-project');
  await expect(page.locator('#ws-project-select')).toContainText('エージェントジャーニー');

  await page.click('[data-ws-tab="agent"]');
  await expect(page.locator('#ws-panel')).toContainText('研究エージェント');

  // plan 1: create (approved) -> execute -> state -> report
  await page.fill('#ws-panel input[placeholder="研究質問を入力（エージェント）"]',
    'On the origin of species');
  await page.fill('#ws-panel input[placeholder="対象図書館（カンマ区切り）"]',
    'internet-archive');
  await page.click('#ws-panel button:text("計画を作成")');
  await expect(page.locator('#ws-status')).toContainText('計画を作成しました');
  await expect(page.locator('#ws-panel')).toContainText('実行状態:');

  await page.click('#ws-panel button:text("実行")');
  await expect(page.locator('#ws-status')).toContainText('実行しました: 状態');
  await expect(page.locator('#ws-panel')).toContainText('実行状態: completed');

  await page.click('#ws-panel button:text("状態を表示")');
  await expect(page.locator('#ws-panel')).toContainText('タスク:');

  await page.click('#ws-panel button:text("統合レポートを表示")');
  await expect(page.locator('#ws-panel')).toContainText('統合レポート');
  await expect(page.locator('#ws-panel')).toContainText('結論:');

  // plan 2: create -> stop (not running) -> resume (runs to completion)
  await page.fill('#ws-panel input[placeholder="研究質問を入力（エージェント）"]',
    'On the origin of species');
  await page.fill('#ws-panel input[placeholder="対象図書館（カンマ区切り）"]',
    'internet-archive');
  await page.click('#ws-panel button:text("計画を作成")');
  await expect(page.locator('#ws-status')).toContainText('計画を作成しました');

  await page.locator('#ws-panel button:text("停止")').last().click();
  await expect(page.locator('#ws-status')).toContainText('停止');

  await page.locator('#ws-panel button:text("再開")').last().click();
  await expect(page.locator('#ws-status')).toContainText('再開しました: 状態 completed');
  await expect(page.locator('#ws-panel')).toContainText('実行状態: completed');

  // settings tab renders server data location + privacy notes
  await page.click('[data-ws-tab="settings"]');
  await expect(page.locator('#ws-panel')).toContainText('データ保存場所:');
  await expect(page.locator('#ws-panel')).toContainText('プライバシー:');
});
