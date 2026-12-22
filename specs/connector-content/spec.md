# CONN-GRAMPS-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.home.gramps-mcp — gramps-mcp

Owner: gramps-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `gramps-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `gramps-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### Edge Cases

- If `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.

## Requirements

- **FR-001**: Default content. Rows: `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: The connector serves a person's account lifecycle: exact find, a bounded-role ensure with no exposed password, and a role switch that disables without deleting. Rows: `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R021`, `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022`, `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001`.

## Overlap check

Considered: the other connectors that hold people, media or documents of their own system. None of them serves the genealogy server, whose API, users and record identifiers are its own, so this connector does.

## Cross-connector use cases

The Gramps media records join with the classes other fleet connectors serve through the shared web-capture key node of the source-citation-link contract. Each competency question joins this connector's classes with the classes served by at least two other fleet connectors.

### CQ-1 Which genealogy media objects cite a page that archivebox-api has snapshotted and that a rendered-page connector has captured?

- Join keys: the web-capture key `url:{digest}` minted by the contract's normalizer from each connector's own address field
- OWL: MediaAsset citesCapture core:citesCapture, a sub-property over the shared key node; the snapshot and rendered-page classes carry the key as anchor
- SHACL: every MediaAsset edge targets exactly one key node whose key is a url digest
- UQL: SELECT ?m ?c WHERE { ?m a core:MediaFile ; core:citesCapture ?c . ?c core:hasLinkKey ?k }

### CQ-2 Which web captures are cited by more than one genealogy media object and by a search result served by another connector?

- Join keys: the web-capture key shared by MediaAsset, SearchResult and the capture records
- OWL: MediaAsset citesCapture and SearchResult citesCapture reach the same key node
- SHACL: a MediaAsset holds at most one citesCapture edge per distinct address it records
- UQL: SELECT ?c (COUNT(?m) AS ?n) WHERE { ?m core:citesCapture ?c } GROUP BY ?c

### CQ-3 Which media types of genealogy media objects cite captures that archivebox-api holds and a document connector also references?

- Join keys: the web-capture key, joined to the media mime type
- OWL: MediaAsset mime over the citesCapture key; the capture and document classes reach the same key node
- SHACL: mime is one string drawn from the Gramps media record; the key node carries the contract and the key only
- UQL: SELECT ?t ?c WHERE { ?m core:citesCapture ?c ; ?mime ?t }

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R021`, `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022`, `CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023` | [plan.md](plan.md) | `tests/test_person_lifecycle.py::test_find_user_matches_exactly_and_refuses_ambiguity` | [test-spec.md](test-spec.md) |
