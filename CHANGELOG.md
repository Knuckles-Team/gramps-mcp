# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.4.1] - 2026-12-22

### Security
- Every tool that changes something, signs somebody in or gives out a token or a setting is served as destructive, whatever HTTP method the server uses for it. Every other tool is served as a read.
- Every merge tool needs the owner's approval.
- `gramps_get_config` and `gramps_get_configs` never show the mail password. They say only whether it is set.

### Added
- `gramps_find_user`, `gramps_ensure_user` and `gramps_set_user_role`.

### Changed
- The wheel installs only the package `gramps_mcp`.
- Require scion-sdk 0.17.1.

This number is above 2.4.0. That version, published in November, held older code.

## [2.3.10] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.3.8] - 2026-11-06

### Fixed
- Serve create, update and delete for the ten object types and send the JSON body on every write operation.

## [2.3.7] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [2.3.5] - 2026-10-27

### Added
- Add the packaged Gramps development skill and spec-delivery Pages dashboard.

## [2.3.4] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [2.3.3] - 2026-10-23

### Changed
- Requires `agent-connector-sdk>=0.4.1`; data sources are declared in code (`connector_sources`).

## [0.1.0] - 2026-06-22

### Added

- Serve the person's account lifecycle: `gramps_find_user` for the exact
  case-folded lookup by e-mail or user name, `gramps_ensure_user` for a
  bounded-role account whose generated password is never returned, logged or
  audited, and `gramps_set_user_role` for a role change or disable that never
  deletes the account.

### Changed

- Adopted Agent Utilities 1.27.1 current MCP, AgentConfig, TLS-profile, agent-runtime,
  and mandatory full epistemic-graph contracts.
- Regenerated all 147 OpenAPI operations with authority-neutral paths, current action
  resolution, and blocking-call isolation.
- Consolidated three overlapping skills into `gramps-genealogy-operations` with
  living-person privacy, evidence, and write-safety guidance.
- Reworked README, MkDocs, runtime examples, and container deployment around
  reference-only portable configuration.

### Security

- Enforced absolute HTTPS, fixed request authority, encoded path parameters, disabled
  redirects, bounded retries/pagination/responses, sanitized authentication errors, and
  AgentConfig-resolved TLS trust without a boolean bypass.
- Removed environment-specific identities, endpoints, image ownership, model settings,
  filesystem paths, and checked-in credential placeholders.
- Container builds now install the checked-out source, run as an unprivileged user,
  and replace the retired curl-to-shell debug image with the single reviewed build.
- Removed the direct fail-open genealogy/media graph writers; provider presets remain
  inactive inputs for centrally compiled and approved signed GraphOS synchronization.

### Added
- Initial release.
- Modular subfolders for API wrappers (`api/`) and action-routed MCP tools (`mcp/`).
- Material-theme mkdocs documentation site (7 standard pages).
- Full pre-commit quality gate and flat `tests/` structure.
