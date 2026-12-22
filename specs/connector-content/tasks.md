# CONN-GRAMPS-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R002 Object writes carry a body.
- [x] T003 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R003 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [ ] T004 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R004 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T005 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R005 Name the media source edge to the web-capture key node, the ontology property, and bind the tests.
- [ ] T006 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R006 Name the people source peer edge to the identity key node and bind the tests.
- [x] T007 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R021 Serve `gramps_find_user`: exact case-folded lookup by e-mail or user name.
- [x] T008 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022 Serve `gramps_ensure_user`: bounded role, named tree, generated unexposed password, idempotent.
- [x] T009 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023 Serve `gramps_set_user_role`: disable and bounded role change, idempotent.
- [x] T010 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R024 Declare the effect of every operation and bind the test.
- [x] T011 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R025 Replace the mail password in the settings and bind the test.
- [ ] T012 [US1] CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R026 Correct the verbs of the eight operations in the bundled description, regenerate and bind the test against the server's route table.
