// The tag page with a simulated Web NFC reader. Acceptance criteria C1-C7 and B3.
// No real tag or phone is involved; this checks the page's own behaviour.
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve("site");
const manifest = JSON.parse(fs.readFileSync(path.resolve("tags/manifest.json"), "utf8"));
const EXT = "dresdengman.github.io:tma1";

// A fake NDEFReader. Tests call window.__nfc.tap(records) to "hold" a tag.
const fakeNfc = () => {
  const readers = [];
  window.__nfc = {
    writes: [],
    scans: 0,
    readOnly: 0,
    tap(records) {
      const message = {
        records: records.map((r) => ({
          recordType: r.recordType,
          data: new DataView(new TextEncoder().encode(r.text).buffer),
        })),
      };
      for (const reader of readers) reader.dispatchEvent(Object.assign(new Event("reading"), { message }));
    },
  };
  window.__played = [];
  HTMLMediaElement.prototype.play = function play() {
    window.__played.push(this.getAttribute("src"));
    return Promise.resolve();
  };
  window.NDEFReader = class extends EventTarget {
    async scan() { window.__nfc.scans += 1; readers.push(this); }
    async write(message) {
      window.__nfc.writes.push(message.records.map((r) => ({
        recordType: r.recordType,
        data: typeof r.data === "string" ? r.data : Array.from(r.data),
      })));
    }
    async makeReadOnly() { window.__nfc.readOnly += 1; }
  };
};

const noNfc = () => {
  delete window.NDEFReader;
  window.__played = [];
  HTMLMediaElement.prototype.play = function play() {
    window.__played.push(this.getAttribute("src"));
    return Promise.resolve();
  };
};

async function axeClean(page) {
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
}

async function open(page, init, query = "") {
  await page.addInitScript(init);
  await page.goto(`/site/tag.html${query}`);
  await expect(page.locator("body")).toHaveAttribute("data-ready", "true");
}

// Independent re-encoding of the records a page hands to Web NFC, using the
// NFC Forum short-record layout and the "https://" URI prefix code (0x04).
function encodeNdef(records) {
  const out = [];
  records.forEach((r, i) => {
    let tnf;
    let type;
    let payload;
    if (r.recordType === "url") {
      tnf = 0x01;
      type = Buffer.from("U");
      payload = r.data.startsWith("https://")
        ? Buffer.concat([Buffer.from([0x04]), Buffer.from(r.data.slice(8), "utf8")])
        : Buffer.concat([Buffer.from([0x00]), Buffer.from(r.data, "utf8")]);
    } else {
      tnf = 0x04;
      type = Buffer.from(r.recordType, "ascii");
      payload = Buffer.from(r.data);
    }
    let header = tnf | 0x10;
    if (i === 0) header |= 0x80;
    if (i === records.length - 1) header |= 0x40;
    out.push(Buffer.from([header, type.length, payload.length]), type, payload);
  });
  return Buffer.concat(out).toString("hex");
}

const tagFor = (id) => {
  const plate = manifest.plates.find((p) => p.id === id);
  return [
    { recordType: "url", text: plate.url },
    { recordType: EXT, text: id },
  ];
};

test("scan plays the narration then the tone, and the page passes axe", async ({ page }) => {
  await open(page, fakeNfc);
  await axeClean(page);
  await page.getByRole("button", { name: "Scan a plate" }).click();
  await expect.poll(() => page.evaluate(() => window.__nfc.scans)).toBe(1);
  await page.evaluate((records) => window.__nfc.tap(records), tagFor("linear"));
  await expect(page.locator("#live")).toContainText("Plate: linear");
  await expect(page.locator("#now")).toHaveAttribute("data-state", "playing");
  await expect(page.locator("#now")).toContainText("LINEAR: spoken tour");
  expect(await page.evaluate(() => window.__played)).toEqual(["../audio/narration/linear.wav"]);
  await axeClean(page);
  // The narration ends: the tone follows.
  await page.evaluate(() => document.getElementById("player").dispatchEvent(new Event("ended")));
  expect(await page.evaluate(() => window.__played)).toEqual([
    "../audio/narration/linear.wav",
    "../audio/sonify/linear.wav",
  ]);
  await page.screenshot({ path: path.join(root, "screenshots", "tag.png"), fullPage: true });
});

test("same plate within three seconds is ignored, another plate switches, stop stops", async ({ page }) => {
  await open(page, fakeNfc);
  await page.getByRole("button", { name: "Scan a plate" }).click();
  await expect.poll(() => page.evaluate(() => window.__nfc.scans)).toBe(1);
  await page.evaluate((records) => window.__nfc.tap(records), tagFor("linear"));
  await page.evaluate((records) => window.__nfc.tap(records), tagFor("linear"));
  expect(await page.evaluate(() => window.__played.length)).toBe(1);
  await page.evaluate((records) => window.__nfc.tap(records), tagFor("polar_rose"));
  await expect(page.locator("#now")).toContainText("ROSE");
  expect(await page.evaluate(() => window.__played.at(-1))).toBe("../audio/narration/polar_rose.wav");
  await page.getByRole("button", { name: "Stop" }).click();
  await expect(page.locator("#now")).toHaveAttribute("data-state", "idle");
  await expect(page.locator("#player")).not.toHaveAttribute("src", /./);
});

test("unknown, malformed, and hostile tags are refused without touching the page", async ({ page }) => {
  await open(page, fakeNfc);
  await page.getByRole("button", { name: "Scan a plate" }).click();
  await expect.poll(() => page.evaluate(() => window.__nfc.scans)).toBe(1);
  const quiet = () => page.evaluate(() => {
    document.getElementById("live").textContent = "";
    document.getElementById("alert").textContent = "";
    return document.querySelector("main").innerHTML;
  });
  const before = await quiet();
  const cases = [
    [{ recordType: EXT, text: "not_a_plate" }],
    [{ recordType: EXT, text: "<img src=x onerror=alert(1)>" }],
    [{ recordType: "url", text: "https://example.com/linear.txt" }],
    [{ recordType: "text", text: "linear" }],
    [],
  ];
  for (const records of cases) {
    await page.evaluate(() => { document.getElementById("alert").textContent = ""; });
    await page.evaluate((r) => window.__nfc.tap(r), records);
    await expect(page.locator("#alert")).toHaveText("This tag is not a Tactile Math Atlas plate.");
  }
  expect(await page.evaluate(() => window.__played.length)).toBe(0);
  expect(await quiet()).toBe(before);
  expect(await page.locator("img").count()).toBe(0);
  await axeClean(page);
});

test("write hands Web NFC the manifest records and never locks the tag", async ({ page }) => {
  await open(page, fakeNfc, "?plate=clt_n30");
  await expect(page.locator("#write-plate")).toHaveValue("clt_n30");
  await page.getByRole("button", { name: "Write tag" }).click();
  await expect(page.locator("#live")).toContainText("Done. The tag now names thirty draws.");
  const writes = await page.evaluate(() => window.__nfc.writes);
  const plate = manifest.plates.find((p) => p.id === "clt_n30");
  expect(writes).toEqual([[
    { recordType: "url", data: plate.url },
    { recordType: EXT, data: Array.from(Buffer.from("clt_n30", "ascii")) },
  ]]);
  // B3: the records the page writes are, byte for byte, the manifest message.
  expect(encodeNdef(writes[0])).toBe(plate.message_hex);
  expect(await page.evaluate(() => window.__nfc.readOnly)).toBe(0);
  await axeClean(page);
  const source = fs.readFileSync(path.join(root, "tag.js"), "utf8");
  expect(source).not.toContain("makeReadOnly");
});

test("without Web NFC the page says so and still plays a chosen plate", async ({ page }) => {
  await open(page, noNfc, "?plate=integral");
  await expect(page.locator("#support")).toContainText("cannot read tags from a web page");
  await expect(page.getByRole("button", { name: "Scan a plate" })).toBeDisabled();
  await expect(page.getByRole("button", { name: "Write tag" })).toBeDisabled();
  await expect(page.locator("#plate")).toHaveValue("integral");
  await page.getByRole("button", { name: "Play its tour" }).click();
  await expect(page.locator("#now")).toContainText("INTEGRAL: spoken tour");
  await axeClean(page);
});

test("narrow screen, keyboard, and links from the other pages", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await open(page, fakeNfc);
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(0);
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await expect(page.locator(":focus")).toBeVisible();
  await expect(page.locator("#untested")).toContainText("Untested");
  for (const other of ["index.html", "generate.html", "listen.html"]) {
    await page.goto(`/site/${other}`);
    await expect(page.getByRole("navigation", { name: "Site" }).getByRole("link", { name: "Tags" })).toHaveAttribute("href", "tag.html");
  }
});
