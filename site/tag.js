// Plate tags: read and write "Atlas tag v1" with Web NFC, and play a plate's tour.
// The list of tags is tags/manifest.json, written by `tactile-math tags`.

export const EXTERNAL_TYPE = "dresdengman.github.io:tma1";
const ID_PATTERN = /^[a-z0-9_]{1,40}$/;
const TOUR_URL = /^https:\/\/github\.com\/DresdenGman\/Tactile-Math-Atlas\/blob\/main\/audio\/scripts\/([a-z0-9_]{1,40})\.txt$/;
const REPEAT_MS = 3000;
const MAX_PAYLOAD = 64;
const NOT_A_PLATE = "This tag is not a Tactile Math Atlas plate.";

const $ = (id) => document.getElementById(id);
const state = { plates: new Map(), current: null, lastId: null, lastAt: 0, queue: [], reader: null, scanAbort: null };

function say(text) {
  // Clear first so the same sentence twice is announced twice.
  $("live").textContent = "";
  requestAnimationFrame(() => { $("live").textContent = text; });
}

function warn(text) {
  $("alert").textContent = "";
  requestAnimationFrame(() => { $("alert").textContent = text; });
}

function setNow(text, playing) {
  $("now").textContent = text;
  $("now").dataset.state = playing ? "playing" : "idle";
}

function ascii(data) {
  if (!data) return null;
  const view = data instanceof DataView ? data : new DataView(data.buffer ?? data);
  if (view.byteLength === 0 || view.byteLength > MAX_PAYLOAD) return null;
  let text = "";
  for (let i = 0; i < view.byteLength; i += 1) {
    const code = view.getUint8(i);
    if (code > 0x7e || code < 0x20) return null;
    text += String.fromCharCode(code);
  }
  return text;
}

// Returns a known plate id, or null. Never returns tag text that is not in the manifest.
export function plateFromRecords(records, known) {
  let fromUrl = null;
  for (const record of records || []) {
    const type = String(record.recordType || "").toLowerCase();
    if (type === EXTERNAL_TYPE) {
      const id = ascii(record.data);
      if (id && ID_PATTERN.test(id) && known.has(id)) return id;
      return null;
    }
    if (type === "url" && fromUrl === null) {
      const text = new TextDecoder().decode(record.data ?? new Uint8Array());
      const match = TOUR_URL.exec(text);
      if (match && known.has(match[1])) fromUrl = match[1];
    }
  }
  return fromUrl;
}

function stop(announce = true) {
  const player = $("player");
  state.queue = [];
  player.pause();
  player.removeAttribute("src");
  player.load();
  const was = state.current;
  state.current = null;
  setNow("Nothing playing.", false);
  if (announce && was) say("Stopped.");
}

function playNext() {
  const player = $("player");
  const next = state.queue.shift();
  if (!next) {
    if (state.current) say(`Finished ${state.current.title.toLowerCase()}.`);
    state.current = null;
    setNow("Nothing playing.", false);
    return;
  }
  player.src = next.src;
  setNow(`${state.current.title}: ${next.label}.`, true);
  const started = player.play();
  if (started && started.catch) started.catch(() => warn("The phone did not start the sound. Press Play its tour."));
}

function playPlate(id, how) {
  const plate = state.plates.get(id);
  if (!plate) {
    warn(NOT_A_PLATE);
    return;
  }
  stop(false);
  state.current = plate;
  state.queue = [];
  if (plate.narration) state.queue.push({ src: `../${plate.narration}`, label: "spoken tour" });
  if (plate.tone) state.queue.push({ src: `../${plate.tone}`, label: "tone" });
  say(`${how} ${plate.title.toLowerCase()}. Playing the spoken tour, then the tone.`);
  $("plate").value = id;
  playNext();
}

function onTag(records) {
  const id = plateFromRecords(records, state.plates);
  if (!id) {
    warn(NOT_A_PLATE);
    return;
  }
  const now = performance.now();
  if (id === state.lastId && now - state.lastAt < REPEAT_MS) return;
  state.lastId = id;
  state.lastAt = now;
  playPlate(id, "Plate:");
}

async function scan() {
  if (!("NDEFReader" in window)) return;
  try {
    if (state.scanAbort) state.scanAbort.abort();
    state.scanAbort = new AbortController();
    const reader = new NDEFReader();
    state.reader = reader;
    reader.addEventListener("reading", (event) => onTag(event.message && event.message.records));
    reader.addEventListener("readingerror", () => warn(NOT_A_PLATE));
    await reader.scan({ signal: state.scanAbort.signal });
    say("Scanning. Hold the phone to a plate's label window.");
    $("scan").textContent = "Scanning…";
  } catch (error) {
    warn(error && error.name === "NotAllowedError"
      ? "The phone did not allow NFC. Allow it for this page and press Scan again."
      : "Scanning could not start on this phone.");
  }
}

async function write() {
  const id = $("write-plate").value;
  const plate = state.plates.get(id);
  if (!plate || !("NDEFReader" in window)) return;
  try {
    const writer = new NDEFReader();
    say(`Hold a tag to the phone to write ${plate.title.toLowerCase()}.`);
    await writer.write({
      records: [
        { recordType: "url", data: plate.url },
        { recordType: EXTERNAL_TYPE, data: new TextEncoder().encode(plate.id) },
      ],
    });
    say(`Done. The tag now names ${plate.title.toLowerCase()}.`);
  } catch (error) {
    warn("The tag was not written. Hold it still against the phone and press Write tag again.");
  }
}

function fillSelect(select, plates) {
  for (const plate of plates) {
    const option = document.createElement("option");
    option.value = plate.id;
    option.textContent = `${plate.title.charAt(0)}${plate.title.slice(1).toLowerCase()}${plate.kind === "tile" ? " (tile)" : ""}`;
    select.append(option);
  }
}

async function init() {
  const supported = "NDEFReader" in window;
  $("support").textContent = supported
    ? "This browser can read and write tags."
    : "This browser cannot read tags from a web page. That needs Chrome on Android. You can still choose a plate below. On iPhone, holding the phone to a tag opens the plate's tour as text.";
  $("scan").disabled = !supported;
  $("write").disabled = !supported;

  const response = await fetch("../tags/manifest.json");
  const manifest = await response.json();
  if (manifest.external_type !== EXTERNAL_TYPE) throw new Error("tag format mismatch");
  for (const plate of manifest.plates) state.plates.set(plate.id, plate);
  fillSelect($("plate"), manifest.plates);
  fillSelect($("write-plate"), manifest.plates);

  const wanted = new URLSearchParams(location.search).get("plate");
  if (wanted && state.plates.has(wanted)) {
    $("plate").value = wanted;
    $("write-plate").value = wanted;
  }

  $("player").addEventListener("ended", playNext);
  $("scan").addEventListener("click", scan);
  $("stop").addEventListener("click", () => stop(true));
  $("play").addEventListener("click", () => playPlate($("plate").value, "Chosen:"));
  $("write").addEventListener("click", write);
  document.body.dataset.ready = "true";
}

init().catch(() => warn("The plate list did not load."));
