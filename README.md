# Gramps

[Pages](https://knuckles-team.github.io/gramps-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=gramps-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/gramps-mcp)](https://pypi.org/project/gramps-mcp/) [![License](https://img.shields.io/pypi/l/gramps-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/gramps-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/gramps-mcp/actions/workflows/connector.yml)

Read and edit your family tree in a Gramps Web server: people, families, events, places, sources and media.

## What you can ask

- Who are the children and grandchildren of Maria Schmidt, and where were they born?
- Add a birth event in Leeds in 1921 for John Carter and cite the parish register.
- Which people in my tree have no sources attached?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Gramps tools")`. Arbora serves this connector as the fleet server `gramps-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `gramps-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install gramps-mcp
GRAMPS_URL=https://gramps.example.com gramps-mcp --transport stdio
```

## Example

Returns the first page of people in your tree; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "gramps-mcp",
        "tool": "gramps_get_people",
        "arguments": {},
    },
)
```

## Tools by purpose

175 tools; 95 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| People | Find, read, add, edit, merge and delete people, with their relationships, timelines, living status and DNA matches. | `gramps_delete_person`, `gramps_post_dna_match_parser`, `gramps_post_merge_person`, `gramps_post_people`, `gramps_put_person` |
| Families | Manage families and read their timelines. | `gramps_delete_family`, `gramps_post_families`, `gramps_post_merge_family`, `gramps_put_family` |
| Events and dates | Manage events such as births, marriages and deaths, work out event spans and look up holidays. | `gramps_delete_event`, `gramps_post_events`, `gramps_put_event` |
| Places | Manage places and merge duplicates. | `gramps_delete_place`, `gramps_post_places`, `gramps_put_place` |
| Sources, citations and repositories | Manage the sources, citations and repositories that back your research, and merge duplicates. | `gramps_delete_citation`, `gramps_delete_repository`, `gramps_delete_source`, `gramps_post_citations`, `gramps_post_repositories`, `gramps_post_sources`, `gramps_put_citation`, `gramps_put_repository`, `gramps_put_source` |
| Notes | Read, write, merge and delete notes. | `gramps_delete_note`, `gramps_post_notes`, `gramps_put_note` |
| Media | Manage photos and documents, their files, archives, face detection and text recognition. | `gramps_delete_media_object`, `gramps_post_media_archive`, `gramps_post_media_archive_upload_zip`, `gramps_post_media_objects`, `gramps_post_media_ocr`, `gramps_put_media_file`, `gramps_put_media_object` |
| Tags | Create, read, change and delete tags. | `gramps_delete_tag`, `gramps_post_tags`, `gramps_put_tag` |
| Search and questions | Search the tree, rebuild the search index, read computed facts and ask questions in plain language. | `gramps_post_chat`, `gramps_post_search_index` |
| Batch changes and undo | Add or delete many objects at once, and read or undo recent changes. | `gramps_post_delete_objects`, `gramps_post_delete_objects_by_handle`, `gramps_post_objects`, `gramps_post_transaction_undo`, `gramps_post_transactions` |
| Import, export and reports | Import files, export the tree to other formats and generate reports. | `gramps_post_exporter_file`, `gramps_post_importer_file`, `gramps_post_report_file` |
| Family trees | Create, update, enable, disable, repair and migrate whole family trees and their configuration. | `gramps_post_disable_tree`, `gramps_post_enable_tree`, `gramps_post_migrate_tree`, `gramps_post_repair_tree`, `gramps_post_trees`, `gramps_put_tree`, `gramps_put_tree_config` |
| Settings, types and names | Read and change server settings, researcher details, custom types, name formats, name groups and translations. | `gramps_delete_config`, `gramps_post_get_name_group`, `gramps_post_name_groups`, `gramps_post_set_name_group`, `gramps_post_translation`, `gramps_put_config`, `gramps_put_metadata_researcher` |
| Filters, bookmarks and tasks | Manage saved filters and bookmarks and follow background tasks. | `gramps_delete_bookmark_edit`, `gramps_delete_filter`, `gramps_post_filters_namespace`, `gramps_put_bookmark_edit`, `gramps_put_filters_namespace` |
| Users and sign-in | Manage users, tokens, single sign-on, registration and password resets. | `gramps_delete_user`, `gramps_post_change_password`, `gramps_post_oidcbackchannellogoutresource`, `gramps_post_register`, `gramps_post_reset_password`, `gramps_post_token`, `gramps_post_token_create_owner`, `gramps_post_token_refresh`, `gramps_post_trigger_reset_password`, `gramps_post_user`, `gramps_post_user_create_owner`, `gramps_post_users`, `gramps_post_verify`, `gramps_put_user` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `GRAMPS_URL` | yes | Address of your Gramps Web server. |
| `GRAMPS_USERNAME` | no | Account name; set this and the password, or a token. |
| `GRAMPS_PASSWORD` | no | Password that goes with the account name. |
| `GRAMPS_TOKEN` | no | An access token to use instead of a username and password. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
