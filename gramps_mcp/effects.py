"""The effect of every operation, declared on the client methods.

The client modules are generated, so the declarations are applied here. A verb
does not say what a call does: the server changes data or gives out a token on
some GET requests, and only reads on some POST requests. These lists follow the
server's own handlers.
"""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from scion_sdk.mcp.destructive import destructive_operation

from gramps_mcp.api import Api
from gramps_mcp.api._operation_manifest import OPERATIONS
from gramps_mcp.gramps_models import Response

#: Operations that merge two records and delete one of them. The SDK serves
#: them only with the owner-approval flag.
MERGE_OPERATIONS: tuple[str, ...] = (
    "get_merge_citation",
    "get_merge_event",
    "get_merge_media",
    "get_merge_note",
    "get_merge_place",
    "get_merge_repository",
    "get_merge_source",
    "post_merge_family",
    "post_merge_person",
)

#: GET requests that change an account or start or complete a sign-in.
CHANGES_ON_GET: tuple[str, ...] = (
    "get_confirm_email",
    "get_oidccallbackresource",
    "get_oidccallbackresource_provider",
    "get_oidcloginresource",
)

#: GET requests whose answer holds a token or a setting that can be a secret.
SECRETS_ON_GET: tuple[str, ...] = (
    "get_config",
    "get_configs",
    "get_oidcconfigresource",
    "get_oidctokenexchangeresource",
    "get_token_create_owner",
    "get_tree_config",
)

#: POST requests that work only on the text sent with them.
READS_ON_POST: tuple[str, ...] = ("post_dna_match_parser", "post_translation")

_SERVED_VERB = "__http_method__"
_PASSWORD_KEY = "EMAIL_HOST_PASSWORD"


def _state(value: Any) -> str:
    return "set" if value else "not set"


def _setting_without_password(method: Callable[..., Response]) -> Callable[..., Any]:
    @functools.wraps(method)
    def read(self: Api, **kwargs: Any) -> Response:
        answer = method(self, **kwargs)
        if str(kwargs.get("key", "")).strip().upper() == _PASSWORD_KEY:
            answer.data = _state(answer.data)
        return answer

    return read


def _settings_without_password(method: Callable[..., Response]) -> Callable[..., Any]:
    @functools.wraps(method)
    def read(self: Api, **kwargs: Any) -> Response:
        answer = method(self, **kwargs)
        if isinstance(answer.data, dict) and _PASSWORD_KEY in answer.data:
            shown = _state(answer.data[_PASSWORD_KEY])
            answer.data = {**answer.data, _PASSWORD_KEY: shown}
        return answer

    return read


def _declare_effects() -> None:
    Api.get_config = _setting_without_password(Api.get_config)
    Api.get_configs = _settings_without_password(Api.get_configs)
    not_reads = {*MERGE_OPERATIONS, *CHANGES_ON_GET, *SECRETS_ON_GET}
    for operation in OPERATIONS:
        name = operation["method"]
        method = getattr(Api, name)
        if name in READS_ON_POST:
            setattr(method, _SERVED_VERB, "GET")
        elif name in not_reads:
            setattr(method, _SERVED_VERB, "POST")
            destructive_operation(method)
        elif operation["http"] != "GET":
            destructive_operation(method)


_declare_effects()
