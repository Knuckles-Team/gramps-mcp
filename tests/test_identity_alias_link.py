"""CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R006: a person's e-mail address joins the shared identity key node."""

from __future__ import annotations

import pytest
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.links import get_contract, key_node_id, normalize_key

from tests.link_harness import run_source, served_sources

pytestmark = pytest.mark.spec("CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R006")

CONTRACT = "identity-alias-links"


def _people_source():
    declaration = load_declaration("gramps_mcp")
    return next(s for s in declaration.sources if s.source_id == "gramps-people")


def _url(kind: str, path: str) -> dict:
    return {"type": kind, "path": path, "desc": "", "private": False}


def _person(handle: str, *urls: dict) -> dict:
    return {
        "handle": handle,
        "gramps_id": f"I{handle}",
        "gender": 1,
        "urls": list(urls),
    }


def test_the_people_source_declares_a_peer_edge() -> None:
    edges = _people_source().edges
    assert len(edges) == 1
    assert (edges[0].contract, edges[0].role) == (CONTRACT, "peer")
    assert edges[0].relationship == "hasLinkKey"
    assert edges[0].target_field == "urls[type=E-mail].path"


def test_the_email_entry_alone_mints_the_case_folded_key() -> None:
    run = run_source(
        _people_source(),
        [
            _person(
                "p1",
                _url("Web Home", "https://family.example.test/ada"),
                _url("E-mail", "mailto:Ada.Lovelace@Example.TEST"),
            ),
            _person("p2", _url("E-mail", "ada.lovelace@example.test")),
        ],
    )
    contract = get_contract(CONTRACT)
    key = normalize_key(contract, "ADA.LOVELACE@example.test")
    assert key.startswith("person:")
    assert "example" not in key and "ada" not in key
    edges = run.edges("hasLinkKey")
    assert len(edges) == 2
    assert {str(e.target) for e in edges} == {key_node_id(contract, key)}
    assert run.report.link_refusals == 0


def test_no_email_means_no_key() -> None:
    run = run_source(
        _people_source(),
        [
            _person("none"),
            _person("web", _url("Web Home", "https://family.example.test/ada")),
            _person("blank", _url("E-mail", "")),
        ],
    )
    assert run.edges("hasLinkKey") == []
    assert run.report.link_refusals == 0


def test_a_placeholder_email_is_refused_for_that_edge_only() -> None:
    run = run_source(
        _people_source(),
        [
            _person("good", _url("E-mail", "mailto:ada@example.test")),
            _person("bad", _url("E-mail", "mailto:not-an-address")),
        ],
    )
    assert run.report.state == "completed"
    assert len(run.edges("hasLinkKey")) == 1
    assert run.report.link_refusals == 1
    assert run.report.link_refusal_samples[0].record_id == "bad"


def test_the_address_itself_reaches_no_record_or_refusal() -> None:
    run = run_source(
        _people_source(),
        [_person("p1", _url("E-mail", "mailto:ada.lovelace@example.test"))],
    )
    assert "ada.lovelace" not in run.text()


def test_the_served_resource_carries_the_edge() -> None:
    served = served_sources("gramps_mcp")["gramps-people"]
    assert [(e.contract, e.role, e.target_field) for e in served.edges] == [
        (CONTRACT, "peer", "urls[type=E-mail].path")
    ]
    assert served_sources("gramps_mcp")["gramps-media"].edges[0].contract == (
        "source-citation-link"
    )
