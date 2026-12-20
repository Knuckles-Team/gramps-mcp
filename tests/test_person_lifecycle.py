"""The person's account lifecycle on the genealogy server.

Rows R021-R023 of the connector-content family: exact find, a bounded-role
ensure with no exposed password, and a role switch that disables without
deleting. Every HTTP interaction is mocked at the session boundary; no test
reaches a live service and no fixture carries a real credential.
"""

import json
import logging
import secrets
from unittest.mock import MagicMock, patch

import pytest
import requests
from fastmcp import Client, FastMCP
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.method_tools import register_method_tools

from gramps_mcp.api import Api

EMAIL = "person-one@example.test"


def _profile() -> MagicMock:
    profile = MagicMock()
    profile.configure_requests_session.side_effect = lambda session: session
    return profile


def _response(status: int = 200, body: bytes = b"{}") -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response._content = body
    response.headers["Content-Type"] = "application/json"
    return response


class _Server:
    """A mocked genealogy server: scripted responses, every request recorded."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, str, dict]] = []
        self.script: list[requests.Response] = []

    def queue(self, status: int, body: bytes) -> None:
        self.script.append(_response(status, body))

    def handle(self, method: str, url: str, **kwargs) -> requests.Response:
        self.requests.append((method, url, kwargs))
        return self.script.pop(0)

    @property
    def writes(self) -> list[tuple[str, str, dict]]:
        return [
            recorded
            for recorded in self.requests
            if recorded[0] in {"POST", "PUT", "PATCH", "DELETE"}
        ]


@pytest.fixture
def server() -> _Server:
    return _Server()


@pytest.fixture
def api_token() -> str:
    """The service token of one test, generated at run time."""
    return secrets.token_hex(16)


@pytest.fixture
def client(server: _Server, api_token: str):
    api = Api(
        url="https://service.example.invalid",
        token=api_token,
        tls_profile=_profile(),
    )
    with patch.object(api._session, "request", side_effect=server.handle):
        yield api


class ServedLifecycle:
    """The lifecycle methods as the served surface carries them."""

    find_user = Api.find_user
    ensure_user = Api.ensure_user
    set_user_role = Api.set_user_role


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R021
def test_find_user_matches_exactly_and_refuses_ambiguity(client, server):
    """An exact e-mail in another letter case returns the user, a fragment
    returns found false, and two users with one e-mail refuse the lookup."""
    password = secrets.token_hex(16)
    pwhash = secrets.token_hex(16)
    reset_token = secrets.token_hex(16)
    users = [
        {
            "name": "person-one",
            "email": "Person-One@Example.TEST",
            "full_name": "Person One",
            "role": 1,
            "tree": "tree-one",
            "password": password,
            "pwhash": pwhash,
            "reset_token": reset_token,
        },
        {
            "name": "person-two",
            "email": "person-two@example.test",
            "role": 3,
            "tree": "tree-two",
        },
    ]
    server.queue(200, json.dumps(users).encode())
    result = client.find_user(email="person-one@EXAMPLE.test")
    assert result.found is True
    assert result.user.user_name == "person-one"
    assert result.user.role == "member"
    assert result.user.role_number == 1
    assert result.user.tree == "tree-one"
    assert result.user.is_disabled is False
    dumped = result.model_dump_json()
    assert password not in dumped
    assert pwhash not in dumped
    assert reset_token not in dumped

    server.queue(200, json.dumps(users).encode())
    fragment = client.find_user(email="person-one")
    assert fragment.found is False

    server.queue(200, json.dumps(users).encode())
    by_name = client.find_user(user_name="PERSON-ONE")
    assert by_name.found is True
    assert by_name.user.user_name == "person-one"

    ambiguous = [
        *users,
        {"name": "person-one-alt", "email": EMAIL, "role": 0, "tree": "tree-one"},
    ]
    server.queue(200, json.dumps(ambiguous).encode())
    with pytest.raises(RefusalError) as refused:
        client.find_user(email=EMAIL)
    assert refused.value.reason == "USER_LOOKUP_AMBIGUOUS"

    before = len(server.requests)
    with pytest.raises(RefusalError) as refused:
        client.find_user()
    assert refused.value.reason == "INVALID_INPUT"
    with pytest.raises(RefusalError) as refused:
        client.find_user(email=EMAIL, user_name="person-one")
    assert refused.value.reason == "INVALID_INPUT"
    assert len(server.requests) == before


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022
def test_ensure_user_creates_once_and_never_exposes_a_password(
    client, server, caplog
):
    """The recorded create request holds a generated password; the result,
    the log and the request record hold none; a second call reports unchanged
    and sends no write; owner refuses."""
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="gramps_mcp.api.api_client_base")
    server.queue(200, b"[]")
    server.queue(200, json.dumps([{"name": "Tree One", "id": "tree-one"}]).encode())
    server.queue(201, b"")
    result = client.ensure_user(
        user_name="person-one",
        email=EMAIL,
        full_name="Person One",
        tree="tree-one",
    )
    assert result.status == "created"
    assert result.user.user_name == "person-one"
    assert result.user.role == "member"
    assert result.user.role_number == 1

    posted = [recorded for recorded in server.requests if recorded[0] == "POST"]
    assert len(posted) == 1
    body = posted[0][2]["json"]
    password = body["password"]
    assert len(password) >= 20
    assert body["role"] == 1
    assert body["tree"] == "tree-one"
    assert body["email"] == EMAIL

    dumped = result.model_dump_json()
    assert password not in dumped
    assert password not in caplog.text
    for method, url, kwargs in server.requests:
        assert password not in url
        assert password not in json.dumps(kwargs.get("params") or {})
        assert password not in json.dumps(kwargs.get("headers") or {})

    created = {
        "name": "person-one",
        "email": EMAIL,
        "full_name": "Person One",
        "role": 1,
        "tree": "tree-one",
    }
    server.queue(200, json.dumps([created]).encode())
    writes_before = len(server.writes)
    second = client.ensure_user(
        user_name="person-one",
        email=EMAIL,
        full_name="Person One",
        tree="tree-one",
    )
    assert second.status == "unchanged"
    assert len(server.writes) == writes_before

    requests_before = len(server.requests)
    for forbidden in ("owner", "administrator"):
        with pytest.raises(RefusalError) as refused:
            client.ensure_user(
                user_name="person-one",
                email=EMAIL,
                full_name="Person One",
                tree="tree-one",
                role=forbidden,
            )
        assert refused.value.reason == "ROLE_NOT_ALLOWED"
    assert len(server.requests) == requests_before

    server.queue(200, b"[]")
    server.queue(200, b"[]")
    with pytest.raises(RefusalError) as refused:
        client.ensure_user(
            user_name="person-one",
            email=EMAIL,
            full_name="Person One",
            tree="tree-ghost",
        )
    assert refused.value.reason == "TREE_NOT_FOUND"
    assert len(server.writes) == writes_before


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023
def test_set_user_role_disables_idempotently_and_refuses_owner_and_administrator(
    client, server
):
    """A role change to disabled sends one write and a repeat sends none;
    administrator refuses; the result names the previous role."""
    member = {
        "name": "person-one",
        "email": EMAIL,
        "full_name": "Person One",
        "role": 1,
        "tree": "tree-one",
    }
    server.queue(200, json.dumps(member).encode())
    server.queue(200, b"")
    result = client.set_user_role(user_name="person-one", role="disabled")
    assert result.status == "changed"
    assert result.previous_role == "member"
    assert result.role == "disabled"
    assert server.writes[0][2]["json"] == {"role": -1}
    assert len(server.writes) == 1

    disabled = {**member, "role": -1}
    server.queue(200, json.dumps(disabled).encode())
    again = client.set_user_role(user_name="person-one", role="disabled")
    assert again.status == "unchanged"
    assert len(server.writes) == 1

    requests_before = len(server.requests)
    for forbidden in ("owner", "administrator"):
        with pytest.raises(RefusalError) as refused:
            client.set_user_role(user_name="person-one", role=forbidden)
        assert refused.value.reason == "ROLE_NOT_ALLOWED"
    assert len(server.requests) == requests_before

    server.queue(404, b"")
    with pytest.raises(RefusalError) as refused:
        client.set_user_role(user_name="person-gone", role="member")
    assert refused.value.reason == "USER_NOT_FOUND"


# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R022
# spec: CONN-GRAMPS-MCP-CONNECTOR-CONTENT-R023
async def test_unapproved_write_tools_change_nothing():
    """The served write tools ask first: an unapproved call is refused and
    changes nothing upstream, while an approved call and every read proceed."""
    upstream = MagicMock()
    upstream.ensure_user.return_value = {"status": "created"}
    upstream.set_user_role.return_value = {"status": "changed"}
    upstream.find_user.return_value = {"found": True}
    mcp = FastMCP("gramps-lifecycle-test")
    register_method_tools(mcp, ServedLifecycle, lambda: upstream, prefix="gramps")
    async with Client(mcp) as served:
        unapproved = await served.call_tool(
            "gramps_ensure_user",
            {
                "user_name": "person-one",
                "email": EMAIL,
                "full_name": "Person One",
                "tree": "tree-one",
            },
        )
        assert unapproved.data["cancelled"] is True
        assert upstream.ensure_user.called is False

        unapproved_role = await served.call_tool(
            "gramps_set_user_role",
            {"user_name": "person-one", "role": "disabled"},
        )
        assert unapproved_role.data["cancelled"] is True
        assert upstream.set_user_role.called is False

        approved = await served.call_tool(
            "gramps_ensure_user",
            {
                "user_name": "person-one",
                "email": EMAIL,
                "full_name": "Person One",
                "tree": "tree-one",
                "confirm": True,
            },
        )
        assert upstream.ensure_user.called is True
        assert approved.data["status"] == "created"

        read = await served.call_tool("gramps_find_user", {"email": EMAIL})
        assert upstream.find_user.called is True
        assert read.data["found"] is True
