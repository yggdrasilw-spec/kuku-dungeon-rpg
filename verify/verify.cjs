// くくダンジョンRPG 画像版 検証: 全画面遷移・バトル・宝箱・クリア・コンソール/404/スクロール確認
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.join(__dirname, "..");
const OUT = __dirname;
const MIME = { ".html": "text/html; charset=utf-8", ".webp": "image/webp", ".png": "image/png", ".md": "text/plain", ".ogg": "audio/ogg" };

const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent(req.url.split("?")[0]);
  const file = path.join(ROOT, urlPath === "/" ? "index.html" : urlPath);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404); res.end("not found"); return;
  }
  res.writeHead(200, { "Content-Type": MIME[path.extname(file)] || "application/octet-stream" });
  if (req.method === "HEAD") { res.end(); return; }
  fs.createReadStream(file).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const consoleErrors = [], pageErrors = [], badResponses = [], img404 = [];
  page.on("console", m => { if (m.type() === "error") consoleErrors.push(m.text()); });
  page.on("pageerror", e => pageErrors.push(String(e)));
  page.on("response", r => {
    if (r.status() >= 400) {
      badResponses.push(`${r.status()} ${r.request().method()} ${r.url().replace(base, "")}`);
      if (r.request().resourceType() === "image") img404.push(r.url());
    }
  });
  const log = [];
  const shot = async name => { await page.screenshot({ path: path.join(OUT, name + ".png") }); log.push("shot " + name); };
  const scrollCheck = async label => {
    const v = await page.evaluate(() => ({
      sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
      iw: innerWidth, ih: innerHeight,
      active: document.querySelector(".screen.active")?.id,
    }));
    log.push(`scroll ${label}: ${JSON.stringify(v)} ${v.sw <= v.iw && v.sh <= v.ih ? "OK" : "OVERFLOW"}`);
    return v;
  };
  const answer = async (correct = true) => {
    const q = await page.textContent("#question-text");
    const m = q.match(/(\d+)\s*×\s*(\d+)/);
    const ans = Number(m[1]) * Number(m[2]);
    const btns = page.locator("#choices-grid .choice-btn:not(:disabled)");
    const n = await btns.count();
    for (let i = 0; i < n; i++) {
      const t = (await btns.nth(i).textContent()).replace(/^\d/, "").trim();
      if ((Number(t) === ans) === correct) { await btns.nth(i).click(); return ans; }
    }
    throw new Error("choice not found correct=" + correct);
  };

  // 初期表示（タイトル）の転送量
  const t0 = Date.now();
  await page.goto(base, { waitUntil: "load" });
  await page.waitForTimeout(600);
  const perf = await page.evaluate(() => performance.getEntriesByType("resource")
    .map(r => ({ name: r.name.split("/").pop(), kb: Math.round(r.transferSize / 1024) })));
  log.push(`initial load ${Date.now() - t0}ms resources=${JSON.stringify(perf)} totalKB=${perf.reduce((a, r) => a + r.kb, 0)}`);
  await shot("01-title"); await scrollCheck("title");

  await page.click("#btn-start", { force: true });
  await page.waitForTimeout(900);
  await shot("02-home"); await scrollCheck("home");
  const perfHome = await page.evaluate(() => performance.getEntriesByType("resource")
    .reduce((a, r) => a + r.transferSize, 0));
  log.push(`transfer through home: ${Math.round(perfHome/1024)}KB`);

  // 1のだん準備
  await page.locator(".dungeon-card").first().click();
  await page.waitForTimeout(700);
  await shot("03-prep-dan1"); await scrollCheck("prep");

  // あがりみち開始 → 誤答 → 九九表 → たしかめストップ
  await page.locator(".course-btn").first().click();
  await page.waitForTimeout(1000);
  await shot("04-battle-mob"); await scrollCheck("battle");
  await answer(false); await page.waitForTimeout(350);
  await shot("05-battle-wrong");
  await page.click("#btn-kuku-toggle"); await page.waitForTimeout(400);
  await shot("06-battle-kuku");
  await page.click("#btn-kuku-close"); await page.waitForTimeout(200);
  // 誤選択を続けて5回でストップ（q1残り誤答2回→消去法正解→q2誤答2回）
  await answer(false); await page.waitForTimeout(250);
  await answer(false); await page.waitForTimeout(250);
  await answer(true); await page.waitForTimeout(1000);
  await answer(false); await page.waitForTimeout(250);
  await answer(false); await page.waitForTimeout(600);
  const stopOpen = await page.evaluate(() => document.getElementById("modal-stop").classList.contains("open"));
  log.push("stop modal open: " + stopOpen);
  await shot("07-stop-modal");
  await page.waitForTimeout(3200);
  await page.click("#btn-stop-resume"); await page.waitForTimeout(400);
  // 残りを全問正解してクリア → 宝箱
  for (let i = 0; i < 12; i++) {
    const active = await page.evaluate(() => document.querySelector(".screen.active")?.id);
    if (active === "screen-result") break;
    await answer(true); await page.waitForTimeout(950);
  }
  await page.waitForTimeout(600);
  await shot("08-result-chest"); await scrollCheck("result");
  const chestBtn = page.locator(".chest-btn").first();
  if (await chestBtn.count()) { await chestBtn.click({ force: true }); await page.waitForTimeout(700); await shot("09-chest-open"); }

  // 強いセーブを注入してボス戦・紋章・金装備を確認
  await page.evaluate(() => {
    const items = {}; for (let d = 1; d <= 9; d++) items[d] = { weapon: 6, stone: 4, charm: 4 };
    localStorage.setItem("kuku_dungeon_rpg_v1", JSON.stringify({
      badges: [1, 2, 5, 3, 4, 6, 7, 8], items, bestBossTurns: { 1: 3 }, bestMaxDamage: {}, totalRuns: 20, pendingChests: [], stopCount: 1,
    }));
  });
  await page.reload({ waitUntil: "load" }); await page.waitForTimeout(500);
  await page.click("#btn-start", { force: true }); await page.waitForTimeout(900);
  await shot("10-home-strong");
  // 9のだん（最後のカード）準備→ボス
  await page.locator(".dungeon-card").last().click(); await page.waitForTimeout(700);
  await shot("11-prep-dan9-gold");
  await page.locator(".course-btn.boss-course").click(); await page.waitForTimeout(1100);
  await shot("12-battle-boss9"); await scrollCheck("boss");
  await answer(true); await page.waitForTimeout(420);
  await shot("13-battle-attack-fx");
  for (let i = 0; i < 12; i++) {
    const active = await page.evaluate(() => document.querySelector(".screen.active")?.id);
    if (active === "screen-result") break;
    await page.waitForTimeout(700);
    const act2 = await page.evaluate(() => document.querySelector(".screen.active")?.id);
    if (act2 === "screen-result") break;
    await answer(true);
  }
  await page.waitForTimeout(800);
  await shot("14-result-boss-clear"); await scrollCheck("boss-result");
  const chests = page.locator(".chest-btn");
  const nc = await chests.count();
  log.push("result chests: " + nc);
  for (let i = 0; i < nc; i++) { await chests.first().click({ force: true }); await page.waitForTimeout(500); }
  await shot("15-result-chests-open");

  // 全段の背景・敵が読み込めるか（画像404チェック兼用）
  const assetCheck = await page.evaluate(async () => {
    const paths = [];
    for (let d = 1; d <= 9; d++) paths.push(`assets/bg/bg_dungeon${d}.webp`, `assets/emblem/emblem_dan${d}.webp`, `assets/extra/key_dan${d}.webp`, `assets/hero/hero_weapon_dan${d}.webp`);
    const results = await Promise.all(paths.map(p => fetch(p, { method: "HEAD" }).then(r => [p, r.status]).catch(() => [p, 0])));
    return results.filter(([, s]) => s !== 200);
  });
  log.push("asset HEAD failures: " + JSON.stringify(assetCheck));

  const audioState = await page.evaluate(() => window.__kukuAudio ? window.__kukuAudio.getState() : null);
  log.push("audio state: " + JSON.stringify(audioState));
  // 音源ファイルの存在確認（404チェック）
  const audioCheck = await page.evaluate(async () => {
    const names = ["bgm_home","bgm_battle","bgm_boss","bgm_result","sfx_decide","sfx_correct","sfx_wrong","sfx_slash","sfx_magic","sfx_damage","sfx_defeat","sfx_chest","sfx_levelup","sfx_item","sfx_stop","sfx_boss"];
    const results = await Promise.all(names.map(n => fetch(`assets/audio/${n}.ogg`, { method: "HEAD" }).then(r => [n, r.status]).catch(() => [n, 0])));
    return results.filter(([, st]) => st !== 200);
  });
  log.push("audio HEAD failures: " + JSON.stringify(audioCheck));
  log.push("consoleErrors: " + JSON.stringify(consoleErrors));
  log.push("pageErrors: " + JSON.stringify(pageErrors));
  log.push("img404: " + JSON.stringify(img404));
  log.push("badResponses(all): " + JSON.stringify(badResponses));
  console.log(log.join("\n"));
  await browser.close(); server.close();
})().catch(e => { console.error("VERIFY FAILED", e); process.exit(1); });
