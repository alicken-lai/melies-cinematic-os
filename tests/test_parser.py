# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

from engine.src001 import parse_src001
from engine.src002 import find_topic_clusters, segment_src002

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "synthetic-src001.md"


def test_synthetic_rows_are_not_split_on_slashes() -> None:
    parsed = parse_src001(FIXTURE.read_text(encoding="utf-8"), file_sha256="synthetic", url=None)
    assert parsed["observed_rows"] == 3
    slash_rows = [row for row in parsed["rows"] if row["slash_group"]]
    assert len(slash_rows) == 1
    assert slash_rows[0]["slash_token_count"] == 2
    assert parsed["rows"][0]["name_en"] == "Push In"
    assert parsed["quarantine"]


def test_topic_cluster_is_not_a_style_start() -> None:
    lines = [
        "01-ANIME EMOTIONAL CINEMA — example",
        "02-NEON NOIR: SHADOW PROTOCOL — example",
    ]
    raw = [line.encode("utf-8") + b"\n" for line in lines]
    clusters = find_topic_clusters(lines, min_size=2)
    assert clusters == [[1, 2]]
    result = segment_src002(lines, raw, min_topic_cluster=2, check_expected=False)
    assert result["errors"] == []
    assert result["lines_accounted"] == 2
    assert result["style_segment_count"] == 0
    assert result["segments"][0]["kind"] == "topic_list"
