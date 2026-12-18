"""Explicit effect declarations on the served person-lifecycle tools.

The branch adds one read and two writes. This test builds the connector
offline, enumerates the tools it really serves and checks each touched tool
against the explicit table below. A write must carry the SDK's explicit
destructive declaration; a read must stay read-only. The in-tool ``confirm``
argument remains only the second approval layer.
"""

from __future__ import annotations

import asyncio

from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive

from gramps_mcp.api import Api

PACKAGE = "gramps_mcp"

#: Every lifecycle tool this branch adds or changes, by served name:
#: (effect class, Api method). The table is explicit; the test never relies
#: on a tool-name token to decide an effect.
EFFECTS: dict[str, tuple[str, str]] = {
    "gramps_find_user": ("read", "find_user"),
    "gramps_ensure_user": ("write", "ensure_user"),
    "gramps_set_user_role": ("write", "set_user_role"),
}


def _served_tools() -> dict[str, object]:
    """The tools the connector serves, from one offline server build."""

    async def _listed() -> dict[str, object]:
        _, mcp = build_server(
            PACKAGE,
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R021
# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022
# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023
def test_touched_lifecycle_tools_carry_their_declared_effect() -> None:
    served = _served_tools()
    assert set(EFFECTS) == {
        "gramps_find_user",
        "gramps_ensure_user",
        "gramps_set_user_role",
    }

    for name, (effect, method_name) in sorted(EFFECTS.items()):
        assert name in served
        annotations = served[name].annotations
        assert annotations is not None
        if effect == "read":
            assert annotations.read_only_hint is True
            assert annotations.destructive_hint is False
            assert is_declared_destructive(getattr(Api, method_name)) is False
        else:
            assert annotations.read_only_hint is False
            assert annotations.destructive_hint is True
            assert is_declared_destructive(getattr(Api, method_name)) is True

    assert served["gramps_find_user"].annotations.read_only_hint is True
    assert served["gramps_ensure_user"].annotations.destructive_hint is True
    assert is_declared_destructive(Api.ensure_user) is True
    assert served["gramps_set_user_role"].annotations.destructive_hint is True
    assert is_declared_destructive(Api.set_user_role) is True
