"""Write the plates, the notes, the scripts, and the tone files."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from .assemble import build
from .braille import LETTERS
from .nemeth import signs_for_spec
from .catalog import MODELS, by_id
from .geom import write_stl
from .narration import SCRIPTS
from .notes import render_note
from .plan import draw_plan
from .sonify import write_tracks
from .spec import public_spec

ROOT = Path(__file__).resolve().parents[2]


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def export_model(spec: dict, root: Path, plans: bool = True) -> dict:
    model = build(spec)
    stl_dir = root / "models" / "stl"
    meta_dir = root / "models" / "meta"
    note_dir = root / "models" / "notes"
    script_dir = root / "audio" / "scripts"
    wav_dir = root / "audio" / "narration"
    tone_dir = root / "audio" / "sonify"
    plan_dir = root / "media" / "plans"
    for folder in (stl_dir, meta_dir, note_dir, script_dir, wav_dir, tone_dir, plan_dir):
        folder.mkdir(parents=True, exist_ok=True)

    stl_path = stl_dir / f"{model.id}.stl"
    write_stl(str(stl_path), model.manifold, model.id)
    if plans:
        draw_plan(model, str(plan_dir / f"{model.id}.png"))

    script = SCRIPTS[model.id]
    script_path = script_dir / f"{model.id}.txt"
    script_path.write_text(script, encoding="utf-8")
    narr_path = wav_dir / f"{model.id}.wav"
    _speak(script_path, narr_path)

    tone_path = None
    if model.tracks:
        tone_path = tone_dir / f"{model.id}.wav"
        write_tracks(model.tracks, str(tone_path))

    note = render_note(model.meta)
    (note_dir / f"{model.id}.md").write_text(note, encoding="utf-8")

    meta = dict(model.meta)
    meta["dots"] = model.dots
    meta["stl"] = _rel(stl_path)
    meta["script"] = _rel(script_path)
    meta["narration_wav"] = _rel(narr_path) if narr_path.exists() else None
    meta["sonify_wav"] = _rel(tone_path) if tone_path else None
    meta["note"] = _rel(note_dir / f"{model.id}.md")
    (meta_dir / f"{model.id}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def _speak(script: Path, dest: Path) -> None:
    exe = shutil.which("espeak-ng")
    if not exe:
        # Keep a committed recording rather than truncating it on a machine
        # without eSpeak NG. A new plate simply has no narration file.
        return
    subprocess.run(
        [exe, "-v", "en-us", "-s", "148", "-g", "3", "-w", str(dest), "-f", str(script)],
        check=True,
        capture_output=True,
    )


def write_site_data(root: Path, metas: list[dict]) -> None:
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    payload = public_spec()
    payload["letters"] = {ch: list(dots) for ch, dots in LETTERS.items()}
    # Default for the browser generator. A Nemeth choice is opt-in and experimental.
    payload["braille_code"] = "ueb"
    payload["nemeth"] = signs_for_spec()
    (site / "spec.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    public = []
    for meta in metas:
        public.append(
            {
                "id": meta["id"],
                "title": meta["title_print"],
                "braille": meta["title_braille"],
                "formula": meta.get("formula", ""),
                "summary": meta.get("summary", ""),
                "kind": meta["kind"],
                "chain": meta.get("chain", False),
                "stl": "../" + meta["stl"],
                "render": f"../media/renders/{meta['id']}.png",
                "narration": "../" + meta["script"],
                "audio": ("../" + meta["narration_wav"]) if meta.get("narration_wav") else None,
                "sonify": ("../" + meta["sonify_wav"]) if meta.get("sonify_wav") else None,
            }
        )
    (site / "models.json").write_text(json.dumps(public, indent=2), encoding="utf-8")
    # A readable parameter dump, generated so it cannot drift from the catalog.
    (root / "config").mkdir(exist_ok=True)
    dump = []
    for spec in MODELS:
        clean = {k: v for k, v in spec.items()}
        dump.append(clean)
    (root / "config" / "models.json").write_text(json.dumps(dump, indent=2), encoding="utf-8")


def generate(only: list[str] | None = None, root: Path | None = None, braille_code: str = "ueb") -> list[dict]:
    root = root or ROOT
    if braille_code not in ("ueb", "nemeth"):
        raise ValueError(f"braille code must be ueb or nemeth, got {braille_code!r}")
    specs = [by_id(i) for i in only] if only else list(MODELS)
    specs = [{**spec, "braille_code": braille_code} for spec in specs]
    metas = [export_model(spec, root) for spec in specs]
    if not only:
        write_site_data(root, metas)
    return metas
