"""Every operation is served with the effect that it has on the server."""

import json
import secrets
from unittest.mock import MagicMock, patch

import pytest
import requests
from scion_sdk.connector import build_server

from gramps_mcp.api import Api
from gramps_mcp.api._operation_manifest import OPERATIONS
from gramps_mcp.effects import (
    CHANGES_ON_GET,
    MERGE_OPERATIONS,
    READS_ON_POST,
    SECRETS_ON_GET,
)


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R024
@pytest.mark.spec("CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R024")
@pytest.mark.asyncio
async def test_every_operation_is_served_with_its_effect():
    """The hints follow what the server does, not the HTTP verb."""
    _, mcp = build_server(
        "gramps_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )
    served = {tool.name: tool for tool in await mcp.list_tools()}
    assert {"get_confirm_email", "get_oidccallbackresource"} <= set(CHANGES_ON_GET)
    assert {"get_token_create_owner", "get_configs"} <= set(SECRETS_ON_GET)
    listed = {*CHANGES_ON_GET, *SECRETS_ON_GET, *MERGE_OPERATIONS}
    for operation in OPERATIONS:
        name = operation["method"]
        hints = served[f"gramps_{name}"].annotations
        destructive = name in listed or (
            operation["http"] != "GET" and name not in READS_ON_POST
        )
        assert hints.destructive_hint is destructive, name
        assert hints.read_only_hint is not destructive, name
    for name in MERGE_OPERATIONS:
        assert served[f"gramps_{name}"].meta["owner_approval_required"] is True, name


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R025
@pytest.mark.spec("CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R025")
@pytest.mark.parametrize("stored", [True, False])
def test_the_mail_password_is_not_shown(stored):
    """One setting and all settings say only whether the password is set."""
    password = secrets.token_hex(12) if stored else ""
    settings = {"EMAIL_HOST": "mail.example.invalid", "EMAIL_HOST_PASSWORD": password}

    def answer(method, url, **_):
        key = url.rstrip("/").rsplit("/", 1)[-1]
        response = requests.Response()
        response.status_code = 200
        response.headers["Content-Type"] = "application/json"
        body = settings if key == "config" else settings[key.strip().upper()]
        response._content = json.dumps(body).encode()
        return response

    profile = MagicMock()
    profile.configure_requests_session.side_effect = lambda session: session
    api = Api(
        url="https://service.example.invalid",
        token=secrets.token_hex(16),
        tls_profile=profile,
    )
    shown = "set" if stored else "not set"
    with patch.object(api._session, "request", side_effect=answer):
        assert api.get_configs().data == {
            "EMAIL_HOST": "mail.example.invalid",
            "EMAIL_HOST_PASSWORD": shown,
        }
        for key in ("EMAIL_HOST_PASSWORD", "email_host_password"):
            read = api.get_config(key=key)
            assert read.data == shown
            assert not stored or password not in read.model_dump_json()
        assert api.get_config(key="EMAIL_HOST").data == "mail.example.invalid"
