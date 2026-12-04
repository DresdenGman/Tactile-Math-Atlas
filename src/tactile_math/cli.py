"""One command rebuilds the set. ``tactile-math all``."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from .assemble import build
from .catalog import MODELS, by_id
from .generate import ROOT, generate
from .render import hero, hero_grid, render_model


def _cmd_generate(args) -> int:
    only = args.only.split(",") if args.only else None
    metas = generate(only, braille_code=args.braille_code)
    print(f"wrote {len(metas)} models")
    return 0


def _cmd_render(args) -> int:
    only = args.only.split(",") if args.only else None
    specs = [by_id(i) for i in only] if only else list(MODELS)
    code = getattr(args, "braille_code", "ueb")
    specs = [{**spec, "braille_code": code} for spec in specs]
    out = ROOT / "media" / "renders"
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for spec in specs:
        model = build(spec)
        dest = out / f"{spec['id']}.png"
        render_model(model, str(dest), view="beauty")
        render_model(model, str(out / f"{spec['id']}-top.png"), view="top")
        made.append((spec["title_print"].title(), str(out / f"{spec['id']}-top.png")))
        print(spec["id"])
    if not only:
        beauty = [(name, str(out / f"{spec['id']}.png")) for spec, (name, _) in zip(specs, made)]
        hero(beauty, str(out / "hero.png"))
        hero_grid(made, str(out / "hero-grid.png"))
        print("hero")
    return 0


def _cmd_validate(_args) -> int:
    # The pytest suite is the real check. This is a short local pass.
    root = ROOT
    missing = []
    for spec in MODELS:
        stl = root / "models" / "stl" / f"{spec['id']}.stl"
        if not stl.exists():
            missing.append(spec["id"])
    if missing:
        print("missing STL:", ", ".join(missing))
        return 1
    print(f"{len(MODELS)} STL files present")
    return 0


def _cmd_custom(args) -> int:
    from .geom import write_stl
    from .ticks import choose_ticks, uses_numeric_indicator

    words = {"cord": "cord", "beads": "line of beads", "hatch": "ladder of crossbars"}
    spec = {
        "id": args.id,
        "kind": "graph",
        "title_print": args.title,
        "title_braille": args.braille,
        "formula": f"y = {args.expr}",
        "summary": "A custom plate from tactile-math custom.",
        "math_note": "Generated from a typed expression. Same plate language as the curriculum set.",
        "xmin": args.xmin,
        "xmax": args.xmax,
        "ymin": args.ymin,
        "ymax": args.ymax,
        "isotropic": not args.stretch,
        "numeric_indicator": uses_numeric_indicator(args.xmin, args.xmax, args.ymin, args.ymax),
        "origin": True,
        "chain": False,
        "xticks": choose_ticks(args.xmin, args.xmax),
        "yticks": choose_ticks(args.ymin, args.ymax),
        "key": [],
        "points": [],
        "series": [{"expr": args.expr, "texture": args.texture, "name": "custom"}],
        "braille_code": args.braille_code,
    }
    if args.nemeth_label:
        spec["nemeth_label"] = args.nemeth_label
    model = build(spec)
    dest = Path(args.out)
    dest.mkdir(parents=True, exist_ok=True)
    write_stl(str(dest / f"{args.id}.stl"), model.manifold, args.id)
    script = (
        f"This is a custom plate. The large print reads {args.title}. "
        f"The braille reads: {args.braille}. The {words[args.texture]} is y equals {args.expr}. "
        "Scales and the window were chosen for this file. "
        "This plate is a prototype. It has not been tested with students.\n"
    )
    (dest / f"{args.id}.txt").write_text(script, encoding="utf-8")
    print(dest / f"{args.id}.stl")
    return 0


def _cmd_tags(_args) -> int:
    from .tags import write_tags

    manifest = write_tags(ROOT)
    sizes = [p["message_bytes"] for p in manifest["plates"]]
    print(f"wrote {len(sizes)} tags, {min(sizes)} to {max(sizes)} bytes (limit {manifest['max_message_bytes']})")
    return 0


def _cmd_all(args) -> int:
    code = _cmd_generate(args)
    if code:
        return code
    return _cmd_render(args)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tactile-math")
    sub = parser.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="STL, notes, scripts, tones")
    g.add_argument("--only", default="", help="comma-separated ids")
    g.add_argument(
        "--braille-code",
        default="ueb",
        choices=["ueb", "nemeth"],
        help="ueb is Grade 1, the default. nemeth is experimental and is not a certified transcription.",
    )
    g.set_defaults(func=_cmd_generate)

    r = sub.add_parser("render", help="beauty renders and the hero sheet")
    r.add_argument("--only", default="")
    r.add_argument("--braille-code", default="ueb", choices=["ueb", "nemeth"])
    r.set_defaults(func=_cmd_render)

    v = sub.add_parser("validate", help="check that every STL exists")
    v.set_defaults(func=_cmd_validate)

    t = sub.add_parser("tags", help="NFC tag messages and tags/manifest.json (Atlas tag v1)")
    t.set_defaults(func=_cmd_tags)

    c = sub.add_parser("custom", help="one plate from an expression")
    c.add_argument("--expr", required=True)
    c.add_argument("--title", required=True)
    c.add_argument("--braille", required=True)
    c.add_argument("--xmin", type=float, required=True)
    c.add_argument("--xmax", type=float, required=True)
    c.add_argument("--ymin", type=float, required=True)
    c.add_argument("--ymax", type=float, required=True)
    c.add_argument("--id", default="custom")
    c.add_argument("--out", default="models/custom")
    c.add_argument("--stretch", action="store_true")
    c.add_argument("--texture", default="cord", choices=["cord", "beads", "hatch"])
    c.add_argument("--braille-code", default="ueb", choices=["ueb", "nemeth"])
    c.add_argument(
        "--nemeth-label",
        default="",
        help="expression to place in Nemeth when --braille-code nemeth is set, for example 'y = x^2'",
    )
    c.set_defaults(func=_cmd_custom)

    a = sub.add_parser("all", help="generate, then render")
    a.add_argument("--only", default="")
    a.add_argument("--braille-code", default="ueb", choices=["ueb", "nemeth"])
    a.set_defaults(func=_cmd_all)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
