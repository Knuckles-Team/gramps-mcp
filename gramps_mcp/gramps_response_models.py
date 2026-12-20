#!/usr/bin/python
"""Pydantic response models for Gramps API payloads.

Gramps objects (people, families, events, …) are returned as JSON dicts and
wrapped by :class:`gramps_mcp.gramps_models.Response`. This lightweight
model is a convenience for the auth ``/api/token/`` exchange response.

The account-lifecycle models derive from :class:`SecretSafeModel`, whose
validator drops every credential-named field from the input mapping, so a
password or reset token never reaches a tool result.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

_SECRET_NAMES = frozenset(
    {
        "token",
        "secret",
        "password",
        "passwd",
        "pwhash",
        "password_hash",
        "authorization",
        "private_key",
        "secret_key",
        "api_key",
        "apikey",
        "access_key",
    }
)
_SECRET_SUFFIXES = (
    "_token",
    "_secret",
    "_password",
    "_passwd",
    "_private_key",
    "_secret_key",
    "_api_key",
    "_access_key",
)


def is_secret_field(name: object) -> bool:
    """True when a field name holds a credential (token, secret, password, key)."""
    lowered = str(name).strip().lower()
    return lowered in _SECRET_NAMES or lowered.endswith(_SECRET_SUFFIXES)


class SecretSafeModel(BaseModel):
    """Base of the account-lifecycle response models.

    A credential field never reaches a tool result: this validator drops
    every secret-named key from the input mapping before the model is built.
    """

    model_config = ConfigDict(extra="allow")

    @model_validator(mode="before")
    @classmethod
    def _drop_secret_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        return {key: value for key, value in data.items() if not is_secret_field(key)}


class UserAccount(SecretSafeModel):
    """One user as the account-lifecycle tools return it.

    It carries the user name, the role as a name and a number, the tree and
    whether the user is disabled — and nothing else: no password, no reset
    token, no e-mail address.
    """

    user_name: str | None = Field(default=None, description="The user name.")
    role: str | None = Field(default=None, description="The role name.")
    role_number: int | None = Field(default=None, description="The role number.")
    tree: str | None = Field(default=None, description="The tree the user belongs to.")
    is_disabled: bool = Field(
        default=False, description="Whether the user holds the disabled role."
    )


class UserFound(SecretSafeModel):
    """The answer of one exact user lookup: at most one user, or found false."""

    found: bool = Field(default=False, description="Whether a user matched.")
    user: UserAccount | None = Field(default=None, description="The matched user.")


class UserEnsured(SecretSafeModel):
    """The answer of one ensure-user call.

    ``status`` is ``created`` when the call created the user and ``unchanged``
    when the user already existed at the requested role in the tree.
    """

    status: str = Field(default="", description="created or unchanged.")
    user: UserAccount | None = Field(default=None, description="The user.")


class UserRoleSet(SecretSafeModel):
    """The answer of one role change.

    ``status`` is ``changed`` or ``unchanged``; ``previous_role`` names the
    role the user held before the call, so a concurrent change shows.
    """

    status: str = Field(default="", description="changed or unchanged.")
    user_name: str | None = Field(default=None, description="The user name.")
    previous_role: str | None = Field(
        default=None, description="The role name before the call."
    )
    role: str | None = Field(default=None, description="The requested role name.")
