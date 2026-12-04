"""NFC tags for the plates: the "Atlas tag v1" format.

One NDEF message per plate or tile, two records:

1. A well-known URI record. A phone with no app opens it: the GitHub page of
   the plate's spoken tour, ``audio/scripts/<id>.txt``. GitHub Pages is off, so
   the address must not depend on it.
2. An NFC Forum external-type record, type ``dresdengman.github.io:tma1``,
   whose payload is the plate id in ASCII. Readers that know the format
   (the tag page, QuietFrame) use this record and ignore the address.

Nothing here has been written to a real tag or read by a real phone or reader.
Byte counts are computed by this module; NTAG capacities are datasheet values.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

EXTERNAL_TYPE = "dresdengman.github.io:tma1"
TOUR_URL = "https://github.com/DresdenGman/Tactile-Math-Atlas/blob/main/audio/scripts/{id}.txt"
ID_PATTERN = re.compile(r"^[a-z0-9_]{1,40}$")
SCHEMA_VERSION = 1

# NTAG213 has 144 bytes of user memory (NXP datasheet). The NDEF TLV needs a
# type byte, a one-byte length, and a terminator byte, which leaves 141. The
# limit used here keeps a further 4 bytes of margin.
NTAG213_USER_BYTES = 144
MAX_MESSAGE_BYTES = 137

# Sticker sizes (diameter, mm) that the placement check allows.
WINDOW_STICKER_MM = 12.0
UNDERSIDE_STICKER_MM = 22.0
TILE_STICKER_MM = 12.0
MIN_CLEARANCE_MM = 1.0

# NFC Forum URI record prefix codes (URI RTD, table 3). Only the ones a plate
# URL could use are listed; 0x00 means no abbreviation.
_URI_PREFIXES = [
    (0x04, "https://"),
    (0x02, "https://www."),
    (0x03, "http://"),
    (0x01, "http://www."),
]

_TNF_WELL_KNOWN = 0x01
_TNF_EXTERNAL = 0x04
_MB, _ME, _CF, _SR, _IL = 0x80, 0x40, 0x20, 0x10, 0x08


class TagError(ValueError):
    """The bytes are not an Atlas tag v1 message."""


@dataclass(frozen=True)
class Record:
    tnf: int
    type: bytes
    payload: bytes


@dataclass(frozen=True)
class AtlasTag:
    plate_id: str
    url: str


def tour_url(plate_id: str) -> str:
    _check_id(plate_id)
    return TOUR_URL.format(id=plate_id)


def _check_id(plate_id: str) -> None:
    if not isinstance(plate_id, str) or not ID_PATTERN.match(plate_id):
        raise TagError(f"plate id must match {ID_PATTERN.pattern}, got {plate_id!r}")


def _uri_payload(url: str) -> bytes:
    # Longest matching prefix wins, as the URI RTD intends.
    best = (0x00, "")
    for code, prefix in _URI_PREFIXES:
        if url.startswith(prefix) and len(prefix) > len(best[1]):
            best = (code, prefix)
    code, prefix = best
    return bytes([code]) + url[len(prefix):].encode("utf-8")


def _uri_from_payload(payload: bytes) -> str:
    if not payload:
        raise TagError("empty URI record")
    code = payload[0]
    prefixes = {c: p for c, p in _URI_PREFIXES}
    prefixes[0x00] = ""
    if code not in prefixes:
        raise TagError(f"URI prefix code {code:#04x} is not one a plate tag uses")
    try:
        rest = payload[1:].decode("utf-8")
    except UnicodeDecodeError as error:
        raise TagError("URI record is not UTF-8") from error
    return prefixes[code] + rest


def _record(tnf: int, rtype: bytes, payload: bytes, first: bool, last: bool) -> bytes:
    if len(payload) > 255 or len(rtype) > 255:
        raise TagError("record too long for a short record")
    header = tnf | _SR
    if first:
        header |= _MB
    if last:
        header |= _ME
    return bytes([header, len(rtype), len(payload)]) + rtype + payload


def encode_message(plate_id: str) -> bytes:
    """The NDEF message for one plate. Deterministic."""
    url = tour_url(plate_id)
    first = _record(_TNF_WELL_KNOWN, b"U", _uri_payload(url), True, False)
    second = _record(_TNF_EXTERNAL, EXTERNAL_TYPE.encode("ascii"), plate_id.encode("ascii"), False, True)
    message = first + second
    if len(message) > MAX_MESSAGE_BYTES:
        raise TagError(f"{plate_id}: {len(message)} bytes is over the {MAX_MESSAGE_BYTES}-byte limit")
    return message


def parse_records(data: bytes, max_records: int = 8) -> list[Record]:
    """Split an NDEF message into records. Bounds-checked; raises TagError only."""
    if not isinstance(data, (bytes, bytearray)):
        raise TagError("NDEF message must be bytes")
    data = bytes(data)
    if not data:
        raise TagError("empty message")
    records: list[Record] = []
    i = 0
    while i < len(data):
        if len(records) >= max_records:
            raise TagError("too many records")
        header = data[i]
        tnf = header & 0x07
        if header & _CF:
            raise TagError("chunked records are not used by plate tags")
        if bool(header & _MB) != (not records):
            raise TagError("message-begin flag is wrong")
        i += 1
        if i >= len(data):
            raise TagError("truncated record header")
        type_len = data[i]
        i += 1
        if header & _SR:
            if i >= len(data):
                raise TagError("truncated payload length")
            payload_len = data[i]
            i += 1
        else:
            if i + 4 > len(data):
                raise TagError("truncated payload length")
            payload_len = int.from_bytes(data[i:i + 4], "big")
            i += 4
        id_len = 0
        if header & _IL:
            if i >= len(data):
                raise TagError("truncated id length")
            id_len = data[i]
            i += 1
        end = i + type_len + id_len + payload_len
        if end > len(data):
            raise TagError("record runs past the end of the message")
        rtype = data[i:i + type_len]
        i += type_len + id_len
        payload = data[i:end]
        i = end
        records.append(Record(tnf, rtype, payload))
        if header & _ME:
            if i != len(data):
                raise TagError("bytes after the message-end record")
            return records
    raise TagError("no message-end record")


def decode_message(data: bytes) -> AtlasTag:
    """Read an Atlas tag v1 message. Raises TagError for anything else."""
    records = parse_records(data)
    plate_id = None
    url = ""
    for record in records:
        if record.tnf == _TNF_EXTERNAL and record.type.decode("ascii", "replace").lower() == EXTERNAL_TYPE:
            try:
                candidate = record.payload.decode("ascii")
            except UnicodeDecodeError as error:
                raise TagError("plate id is not ASCII") from error
            _check_id(candidate)
            if plate_id is not None and plate_id != candidate:
                raise TagError("two different plate ids")
            plate_id = candidate
        elif record.tnf == _TNF_WELL_KNOWN and record.type == b"U" and not url:
            url = _uri_from_payload(record.payload)
    if plate_id is None:
        raise TagError("no Atlas plate record")
    return AtlasTag(plate_id, url)


def _sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def placement(spec: dict) -> dict:
    """Where a sticker goes, with clearances computed from site/spec.json.

    Returns specification values, not measurements.
    """
    from .assemble import TILE, tile_pin_locals

    wx, wy, ws = spec["window"]
    wall = spec["window_wall"]
    opening = ws - 2 * wall
    cx, cy = wx + ws / 2, wy + ws / 2
    plate_w, plate_d = spec["plate_w"], spec["plate_d"]
    r = UNDERSIDE_STICKER_MM / 2
    # Dovetail sockets are cut into the left edge; tongues stick out on the
    # right. A socket reaches dovetail_depth into the plate and spans the
    # dovetail base plus clearance either side of each y.
    half = spec["dovetail_base"] / 2 + spec["dovetail_clearance"]
    socket_clear = min(
        _rect_circle_gap((0.0, y - half, spec["dovetail_depth"], y + half), (cx, cy), r)
        for y in spec["dovetail_ys"]
    )
    nx, ny, nw, nd = spec["notch"]
    notch_clear = _rect_circle_gap((nx, ny, nx + nw, ny + nd), (cx, cy), r)
    edge_clear = min(cx - r, plate_w - (cx + r), cy - r, plate_d - (cy + r))

    tw, td = TILE["w"], TILE["d"]
    tcx, tcy = 37.0, 26.0
    tr = TILE_STICKER_MM / 2
    obstacles = [(x, y, TILE["hole_r"]) for x, y in tile_pin_locals()] + [(42.0, 0.0, 3.4)]
    tile_clear = min(
        [math.hypot(tcx - x, tcy - y) - rad - tr for x, y, rad in obstacles]
        + [tcx - tr, tw - TILE["clip_tile"] - (tcx + tr), tcy - tr, td - TILE["clip_tile"] - (tcy + tr)]
    )
    return {
        "window": {
            "sticker_max_mm": WINDOW_STICKER_MM,
            "opening_mm": round(opening, 3),
            "side_clearance_mm": round((opening - WINDOW_STICKER_MM) / 2, 3),
            "centre_mm": [cx, cy],
            "face": "top, inside the label window",
        },
        "underside": {
            "sticker_max_mm": UNDERSIDE_STICKER_MM,
            "centre_mm": [cx, cy],
            "edge_clearance_mm": round(edge_clear, 3),
            "dovetail_socket_clearance_mm": round(socket_clear, 3),
            "notch_clearance_mm": round(notch_clear, 3),
            "face": "bottom, below the label window",
        },
        "tile_underside": {
            "sticker_max_mm": TILE_STICKER_MM,
            "centre_mm": [tcx, tcy],
            "clearance_mm": round(tile_clear, 3),
            "face": "bottom of the tile",
        },
    }


def _rect_circle_gap(rect, centre, radius):
    x0, y0, x1, y1 = rect
    cx, cy = centre
    dx = max(x0 - cx, 0.0, cx - x1)
    dy = max(y0 - cy, 0.0, cy - y1)
    return math.hypot(dx, dy) - radius


def build_manifest(root: Path) -> dict:
    from .catalog import MODELS
    from .spec import SPEC

    plates = []
    for model in MODELS:
        pid = model["id"]
        message = encode_message(pid)
        script = root / "audio" / "scripts" / f"{pid}.txt"
        narration = root / "audio" / "narration" / f"{pid}.wav"
        tone = root / "audio" / "sonify" / f"{pid}.wav"
        plates.append(
            {
                "id": pid,
                "title": model["title_print"],
                "kind": "tile" if model["kind"] == "tile" else "plate",
                "placement": "tile_underside" if model["kind"] == "tile" else "window_or_underside",
                "url": tour_url(pid),
                "message_hex": message.hex(),
                "message_bytes": len(message),
                "script": f"audio/scripts/{pid}.txt",
                "script_sha256": _sha256(script),
                "narration": f"audio/narration/{pid}.wav" if narration.exists() else None,
                "narration_sha256": _sha256(narration),
                "tone": f"audio/sonify/{pid}.wav" if tone.exists() else None,
                "tone_sha256": _sha256(tone),
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "format": "Atlas tag v1",
        "external_type": EXTERNAL_TYPE,
        "max_message_bytes": MAX_MESSAGE_BYTES,
        "ntag213_user_bytes": NTAG213_USER_BYTES,
        "placement": placement(SPEC),
        "notice": (
            "Generated by tactile-math tags. Not yet written to a real tag or read by a real phone, "
            "reader, or student. Sizes and capacities are specifications, not measurements."
        ),
        "plates": plates,
    }


def write_tags(root: Path) -> dict:
    manifest = build_manifest(root)
    out = root / "tags"
    ndef = out / "ndef"
    ndef.mkdir(parents=True, exist_ok=True)
    keep = set()
    for plate in manifest["plates"]:
        name = f"{plate['id']}.ndef"
        (ndef / name).write_bytes(bytes.fromhex(plate["message_hex"]))
        keep.add(name)
    for stale in ndef.glob("*.ndef"):
        if stale.name not in keep:
            stale.unlink()
    text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    (out / "manifest.json").write_text(text, encoding="utf-8")
    return manifest
