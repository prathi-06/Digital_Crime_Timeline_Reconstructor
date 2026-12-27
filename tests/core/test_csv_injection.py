"""Tests for CSV formula-injection neutralization in Timesketch and manifest exports."""

from __future__ import annotations

import csv
import io

import pytest

from eval.records import Snapshot
from export.timesketch import csv_text, manifest_csv, sanitize_csv_cell


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("=1+1", "'=1+1"),
        ("+cmd", "'+cmd"),
        ("-2", "'-2"),
        ("@SUM(A1)", "'@SUM(A1)"),
        ("\tcmd", "'\tcmd"),
        ("\rcmd", "'\rcmd"),
        ("normal text", "normal text"),
        ("", ""),
        (None, None),
        (3, 3),
    ],
)
def test_sanitize_csv_cell(raw, expected):
    assert sanitize_csv_cell(raw) == expected


def _build_snapshot_with_messages(payloads):
    t0 = "2026-10-12T10:00:00+00:00"
    t1 = "2026-10-12T10:00:01+00:00"
    sources = [dict(source_id="=src_evil", case_id="case_1")]
    events = []
    intervals = []
    for idx, (ev_id, msg) in enumerate(payloads):
        events.append(
            dict(
                event_id=ev_id,
                source_id="=src_evil",
                message=msg,
                best_utc=t0,
                earliest_utc=t0,
                latest_utc=t1,
                clock_status="anchor_verified",
                time_basis="corrected",
            )
        )
        intervals.append(
            dict(
                event_id=ev_id,
                candidate_id=f"c{idx}",
                stage="final",
                earliest_utc=t0,
                latest_utc=t1,
            )
        )
    return Snapshot(
        dict(
            sources=sources,
            events=events,
            event_intervals=intervals,
        )
    )


def test_csv_text_and_manifest_csv_sanitize_formula_cells():
    cases = [
        ("ev_eq", "=1+1"),
        ("ev_plus", "+cmd"),
        ("ev_minus", "-2"),
        ("ev_at", "@SUM(A1)"),
        ("ev_tab", "\tleading tab"),
        ("ev_norm", "normal text"),
        ("ev_empty", ""),
        ("@ev_id", "normal message"),
    ]
    db = _build_snapshot_with_messages(cases)
    ids = [ev_id for ev_id, _ in cases]

    ts_rows = {
        r["event_id"]: r for r in csv.DictReader(io.StringIO(csv_text(db, ids)))
    }
    assert ts_rows["ev_eq"]["message"] == "'=1+1"
    assert ts_rows["ev_plus"]["message"] == "'+cmd"
    assert ts_rows["ev_minus"]["message"] == "'-2"
    assert ts_rows["ev_at"]["message"] == "'@SUM(A1)"
    assert ts_rows["ev_tab"]["message"] == "'\tleading tab"
    assert ts_rows["ev_norm"]["message"] == "normal text"
    assert ts_rows["ev_empty"]["message"] == ""
    assert "'@ev_id" in ts_rows
    assert ts_rows["ev_eq"]["source_id"] == "'=src_evil"
    # Datetime columns stay untouched
    assert ts_rows["ev_eq"]["datetime"] == "2026-10-12T10:00:00+00:00"
    assert ts_rows["ev_eq"]["earliest_utc"] == "2026-10-12T10:00:00+00:00"
    assert ts_rows["ev_eq"]["latest_utc"] == "2026-10-12T10:00:01+00:00"

    mf_rows = {
        r["event_id"]: r for r in csv.DictReader(io.StringIO(manifest_csv(db, ids)))
    }
    assert "'@ev_id" in mf_rows
    assert mf_rows["ev_eq"]["source_id"] == "'=src_evil"
    assert mf_rows["ev_eq"]["candidate_count"] == "1"
