"""Atlas tag v1: format, manifest freshness, placement. Acceptance criteria B1-B8."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import pytest

from tactile_math import tags
from tactile_math.catalog import MODELS
from tactile_math.spec import SPEC

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "tags" / "manifest.json").read_text(encoding="utf-8"))

# Pinned in QuietFrame too (tests/test_tactile.py). Change both or neither.
LINEAR_GOLDEN = (
    "91014d55046769746875622e636f6d2f4472657364656e476d616e2f54616374696c652d4d6174682d41746c61732f"
    "626c6f622f6d61696e2f617564696f2f736372697074732f6c696e6561722e747874541a066472657364656e676d61"
    "6e2e6769746875622e696f3a746d61316c696e656172"
)


def test_external_type_is_pinned():
    assert tags.EXTERNAL_TYPE == "dresdengman.github.io:tma1"
    assert MANIFEST["external_type"] == tags.EXTERNAL_TYPE


def test_linear_golden_vector():
    assert tags.encode_message("linear").hex() == LINEAR_GOLDEN


def test_every_model_has_a_tag_that_fits_ntag213():
    ids = [m["id"] for m in MODELS]
    assert len(ids) == 31
    assert [p["id"] for p in MANIFEST["plates"]] == ids
    for pid in ids:
        message = tags.encode_message(pid)
        assert len(message) <= tags.MAX_MESSAGE_BYTES
        # TLV type + one-byte length + terminator must still fit the user memory.
        assert len(message) + 3 <= tags.NTAG213_USER_BYTES


def test_two_records_in_order():
    for pid in (m["id"] for m in MODELS):
        records = tags.parse_records(tags.encode_message(pid))
        assert len(records) == 2
        assert (records[0].tnf, records[0].type) == (0x01, b"U")
        assert (records[1].tnf, records[1].type) == (0x04, tags.EXTERNAL_TYPE.encode())
        assert records[1].payload == pid.encode()


def test_round_trip_and_determinism():
    for pid in (m["id"] for m in MODELS):
        message = tags.encode_message(pid)
        assert message == tags.encode_message(pid)
        decoded = tags.decode_message(message)
        assert decoded.plate_id == pid
        assert decoded.url == tags.tour_url(pid)


def test_committed_files_match_a_fresh_build(tmp_path):
    fresh = tags.build_manifest(ROOT)
    assert fresh == MANIFEST
    for plate in MANIFEST["plates"]:
        raw = (ROOT / "tags" / "ndef" / f"{plate['id']}.ndef").read_bytes()
        assert raw.hex() == plate["message_hex"]
        assert len(raw) == plate["message_bytes"]
    assert sorted(p.stem for p in (ROOT / "tags" / "ndef").glob("*.ndef")) == sorted(p["id"] for p in MANIFEST["plates"])


def test_hashes_match_the_files():
    for plate in MANIFEST["plates"]:
        for key in ("script", "narration", "tone"):
            path = plate[key]
            if path is None:
                assert plate[f"{key}_sha256"] is None
                continue
            digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            assert digest == plate[f"{key}_sha256"], path


def test_url_targets_exist_without_pages():
    prefix = "https://github.com/DresdenGman/Tactile-Math-Atlas/blob/main/"
    for plate in MANIFEST["plates"]:
        assert plate["url"].startswith(prefix)
        assert (ROOT / plate["url"][len(prefix):]).is_file()


def test_ids_are_safe():
    for plate in MANIFEST["plates"]:
        assert tags.ID_PATTERN.match(plate["id"])
    for bad in ["", "Linear", "../x", "a" * 41, "lin ear", "<b>"]:
        with pytest.raises(tags.TagError):
            tags.encode_message(bad)


def test_placement_clears_everything():
    place = tags.placement(SPEC)
    window = place["window"]
    assert window["opening_mm"] == pytest.approx(SPEC["window"][2] - 2 * SPEC["window_wall"])
    assert window["side_clearance_mm"] >= tags.MIN_CLEARANCE_MM
    under = place["underside"]
    for key in ("edge_clearance_mm", "dovetail_socket_clearance_mm", "notch_clearance_mm"):
        assert under[key] >= tags.MIN_CLEARANCE_MM - 1e-9, key
    # Centred below the window.
    x, y, s = SPEC["window"]
    assert under["centre_mm"] == [x + s / 2, y + s / 2]
    assert place["tile_underside"]["clearance_mm"] >= tags.MIN_CLEARANCE_MM


def test_decoder_rejects_other_messages():
    url_only = tags._record(0x01, b"U", tags._uri_payload("https://example.com/x"), True, True)
    with pytest.raises(tags.TagError):
        tags.decode_message(url_only)
    bad_id = tags._record(0x04, tags.EXTERNAL_TYPE.encode(), b"<script>", True, True)
    with pytest.raises(tags.TagError):
        tags.decode_message(bad_id)
    unknown_type = tags._record(0x04, b"example.com:x", b"linear", True, True)
    with pytest.raises(tags.TagError):
        tags.decode_message(unknown_type)


def test_decoder_never_raises_anything_but_tagerror():
    rng = random.Random(20261204)
    seeds = [tags.encode_message(m["id"]) for m in MODELS]
    for case in range(20000):
        if case % 2:
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 160)))
        else:
            data = bytearray(rng.choice(seeds))
            for _ in range(rng.randrange(1, 6)):
                op = rng.randrange(3)
                if op == 0 and data:
                    data[rng.randrange(len(data))] = rng.randrange(256)
                elif op == 1 and data:
                    del data[rng.randrange(len(data))]
                else:
                    data.insert(rng.randrange(len(data) + 1), rng.randrange(256))
            data = bytes(data)
        try:
            result = tags.decode_message(data)
        except tags.TagError:
            continue
        assert tags.ID_PATTERN.match(result.plate_id)

