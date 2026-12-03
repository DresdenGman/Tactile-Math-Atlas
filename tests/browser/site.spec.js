import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve("site");
const shotDir = path.join(root, "screenshots");
const a11yDir = path.join(root, "a11y");

test.beforeAll(() => {
  fs.mkdirSync(shotDir, { recursive: true });
  fs.mkdirSync(a11yDir, { recursive: true });
});

async function axe(page, name, reports) {
  const results = await new AxeBuilder({ page }).analyze();
  reports.push({
    page: name,
    url: page.url(),
    violationCount: results.violations.length,
    violations: results.violations.map((item) => ({
      id: item.id,
      impact: item.impact,
      help: item.help,
      nodes: item.nodes.length,
      targets: item.nodes.slice(0, 5).map((node) => node.target),
    })),
  });
  expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
}

test("gallery, generator, and listen have no axe violations", async ({ page }) => {
  const reports = [];
  await page.goto("/site/index.html");
  await page.getByRole("heading", { name: "Tactile Math Atlas" }).waitFor();
  await axe(page, "gallery", reports);
  await page.goto("/site/generate.html");
  await page.getByRole("button", { name: "Download STL" }).waitFor();
  await axe(page, "generate", reports);
  await page.goto("/site/listen.html");
  await page.getByRole("slider", { name: "Position along the curve" }).waitFor();
  await axe(page, "listen", reports);
  fs.writeFileSync(
    path.join(a11yDir, "axe-report.json"),
    JSON.stringify({ generatedBy: "tests/browser/site.spec.js", reports }, null, 2),
  );
});

test("generator downloads a watertight-sized STL", async ({ page }) => {
  await page.goto("/site/generate.html");
  await expect(page.getByText(/Whole-number x ticks/)).toBeVisible();
  const downloadPromise = page.waitForEvent("download", { timeout: 60000 });
  await page.getByRole("button", { name: "Download STL" }).click();
  const download = await downloadPromise;
  const file = path.join(shotDir, "downloaded.stl");
  await download.saveAs(file);
  const bytes = fs.statSync(file).size;
  const count = fs.readFileSync(file).readUInt32LE(80);
  expect(count).toBeGreaterThan(1000);
  expect(bytes).toBe(84 + count * 50);
  const plate = await page.evaluate(() => window.__lastPlate);
  expect(plate.status.endsWith("NoError")).toBe(true);
  expect(plate.volume).toBeGreaterThan(1000);
  expect(plate.triangles).toBe(count);
  await page.screenshot({ path: path.join(shotDir, "generate.png"), fullPage: true });
});

// The committed STLs are the Python generator's output. Both writers drop
// the same zero-area triangles, so a plate built only from + - * / and sqrt
// has the same triangle count in both. tests/test_browser_parity.py makes the
// full comparison; this checks the page itself, through the worker.
for (const id of ["riemann_left", "clt_pop"]) {
  test(`generator builds the ${id} AP plate like the Python STL`, async ({ page }) => {
    await page.goto(`/site/generate.html?plate=${id}`);
    await expect(page.locator("#plate")).toHaveValue(id);
    await expect(page.locator("#expr")).toBeDisabled();
    await expect(page.locator("#message")).toContainText("traced from the built solid", { timeout: 60000 });
    const downloadPromise = page.waitForEvent("download", { timeout: 60000 });
    await page.getByRole("button", { name: "Download STL" }).click();
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toBe(`${id}.stl`);
    const file = path.join(shotDir, `${id}.stl`);
    await download.saveAs(file);
    const count = fs.readFileSync(file).readUInt32LE(80);
    expect(fs.statSync(file).size).toBe(84 + count * 50);
    const committed = fs.readFileSync(path.resolve("models", "stl", `${id}.stl`)).readUInt32LE(80);
    expect(count).toBe(committed);
    const plate = await page.evaluate(() => window.__lastPlate);
    expect(plate.id).toBe(id);
    expect(plate.status.endsWith("NoError")).toBe(true);
    expect(plate.triangles).toBe(count);
    await page.screenshot({ path: path.join(shotDir, `generate-${id}.png`), fullPage: true });
    fs.unlinkSync(file);
  });
}

test("listen creates web audio nodes", async ({ page }) => {
  await page.goto("/site/listen.html");
  const slider = page.getByRole("slider", { name: "Position along the curve" });
  await slider.focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.locator("#readout")).toContainText("x =");
  await expect(page.locator("#readout")).toContainText("y =");
  const info = await page.evaluate(() => {
    const audio = window.__tactileAudio;
    return {
      state: audio.context.state,
      osc: audio.osc.constructor.name,
      harm: audio.osc2.constructor.name,
      noise: audio.noise.constructor.name,
      gains: audio.gains.map((node) => node.constructor.name),
    };
  });
  expect(info.osc).toBe("OscillatorNode");
  expect(info.harm).toBe("OscillatorNode");
  expect(info.noise).toBe("AudioBufferSourceNode");
  expect(info.gains).toContain("GainNode");
  fs.writeFileSync(path.join(a11yDir, "audio-nodes.json"), JSON.stringify(info, null, 2));
  await page.screenshot({ path: path.join(shotDir, "listen.png"), fullPage: true });
});
