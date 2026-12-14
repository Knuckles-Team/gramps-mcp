"""CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R005: a media object cites the web capture its path names through the shared key node."""

from __future__ import annotations

import pytest
from tests.link_harness import run_source
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.links import get_contract, key_node_id, normalize_key

pytestmark = pytest.mark.spec("CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R005")

CONTRACT = "source-citation-link"
PAGE = "https://Archive.example.test:443/records/1901-census/?utm_source=feed#top"


def _media_source():
    declaration = load_declaration("gramps_mcp")
    return next(s for s in declaration.sources if s.source_id == "gramps-media")


def _media(handle: str, path: object) -> dict:
    return {
        "handle": handle,
        "gramps_id": f"O{handle}",
        "path": path,
        "mime": "text/html",
    }


def test_the_media_source_declares_a_reference_edge() -> None:
    edges = _media_source().edges
    assert len(edges) == 1
    assert (edges[0].contract, edges[0].role) == (CONTRACT, "reference")
    assert edges[0].relationship == get_contract(CONTRACT).reference_relationship


def test_media_edge_mints_the_shared_key_through_the_contract() -> None:
    run = run_source(
        _media_source(),
        [
            _media("a1", PAGE),
            _media("a2", "https://archive.example.test/records/1901-census"),
        ],
    )
    contract = get_contract(CONTRACT)
    key = normalize_key(contract, "https://archive.example.test/records/1901-census")
    assert key.startswith("url:") and len(key) == len("url:") + 64
    edges = run.edges("citesCapture")
    assert len(edges) == 2
    assert {str(e.target) for e in edges} == {key_node_id(contract, key)}
    assert run.report.link_refusals == 0


def test_a_local_path_is_refused_for_that_edge_only() -> None:
    run = run_source(
        _media_source(),
        [_media("good", PAGE), _media("local", "photos/portrait-1901.jpg")],
    )
    assert run.report.state == "completed"
    assert len(run.edges("citesCapture")) == 1
    assert run.report.link_refusals == 1
    sample = run.report.link_refusal_samples[0]
    assert (sample.record_id, sample.code, sample.contract) == (
        "local",
        "LINK_KEY_INVALID",
        CONTRACT,
    )


def test_a_missing_path_emits_no_edge_and_no_refusal() -> None:
    run = run_source(_media_source(), [_media("none", ""), _media("gone", None)])
    assert run.edges("citesCapture") == []
    assert run.report.link_refusals == 0
