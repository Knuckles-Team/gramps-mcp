---
name: gramps-accounts
skill_type: skill
description: >-
  Manage Gramps Web users, tokens, OIDC sign-in and each user's bookmarks. Do NOT use for
  tasks outside the gramps-mcp connector.
license: MIT
tags: [gramps, mcp]
metadata:
  author: Knuckles-Team
  version: '1.0.0'
---

# Gramps accounts and sign-in

Use the typed tools of the `gramps-mcp` connector: one tool per upstream API operation, named `gramps_<operation>`. Each tool takes typed parameters; there is no `action` or `params_json` routing.

## Steps

1. Identify the account or token task and call `gramps_get_users` (no parameters).
   Verify the target `user_name` appears in the list.
2. Read one account with `gramps_get_user` (`user_name`).
   Verify the role and the account match the request, without echoing email or secrets.
3. For sign-in diagnosis call `gramps_get_oidcconfigresource` (no parameters).
   Verify the provider configuration is returned.
4. For a change, state it to the operator and get approval, and call `gramps_put_user` (`body`, `user_name`) or `gramps_post_user` (`body`, `user_name`).
   Verify by re-reading with `gramps_get_user`.
   For the account lifecycle prefer the composites: `gramps_find_user` for the exact lookup, `gramps_ensure_user` to create at a bounded role, and `gramps_set_user_role` to change the role or disable without deleting. Their destructive effect declaration is the owner-approval gate; `confirm=true` is only the second layer and never carries the approval itself.
5. For removal, call `gramps_delete_user` (`confirm`, `user_name`) only with approval and `confirm=true`.
   Verify `gramps_get_users` no longer lists it.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| HTTP 401 or 403 from any tool | `GRAMPS_TOKEN` or `GRAMPS_USERNAME` and `GRAMPS_PASSWORD` missing or expired, or the account role is too low for a write | Set valid credentials for the `gramps-mcp` server, then call `gramps_get_metadata` to confirm the session works; ask the operator for an editor-role account before any write |
| User not found | Wrong `user_name` or different tree | List with `gramps_get_users` and copy the exact `user_name` |
| Delete refused | `confirm=true` missing | Ask the operator for approval and pass `confirm=true` |

## Where the data lives

- **gramps-people** (`GRAMPS_URL`): holds Person; read with `gramps_get_people`.
- **gramps-families** (`GRAMPS_URL`): holds Family; read with `gramps_get_families`.
- **gramps-events** (`GRAMPS_URL`): holds Event; read with `gramps_get_events`.
- **gramps-places** (`GRAMPS_URL`): holds Place; read with `gramps_get_places`.
- **gramps-sources** (`GRAMPS_URL`): holds Source; read with `gramps_get_sources`.
- **gramps-media** (`GRAMPS_URL`): holds MediaAsset; read with `gramps_get_media_objects`.

## Workflows (tool-use contracts)

Each workflow is a tool-use contract in the connector ontology. Run the steps in order; read before you write.

### `gramps-manage-bookmark`

1. `gramps_get_bookmark` (`namespace`) - Get bookmark.
2. `gramps_get_bookmarks` (no parameters) - Get bookmarks.
3. `gramps_put_bookmark_edit` (`body`, `handle`, `namespace`) - Put bookmark edit.
4. `gramps_delete_bookmark_edit` (`confirm`, `handle`, `namespace`) - Delete bookmark edit. (destructive: ask the operator first)

### `gramps-manage-user`

1. `gramps_get_user` (`user_name`) - Get user.
2. `gramps_get_users` (no parameters) - Get users.
3. `gramps_find_user` (`email`, `user_name`) - Find exactly one user by e-mail or user name; returns at most one user with name, role, tree and disabled flag, and no password or reset token.
4. `gramps_get_confirm_email` (no parameters) - Get confirm email.
5. `gramps_get_reset_password` (no parameters) - Get reset password.
6. `gramps_post_change_password` (`body`, `user_name`) - Post change password.
7. `gramps_post_register` (`body`, `user_name`) - Post register.
8. `gramps_post_reset_password` (`body`) - Post reset password.
9. `gramps_post_trigger_reset_password` (`body`, `user_name`) - Post trigger reset password.
10. `gramps_post_user` (`body`, `user_name`) - Post user.
11. `gramps_post_user_create_owner` (`body`, `user_name`) - Post user create owner.
12. `gramps_post_users` (`body`) - Post users.
13. `gramps_post_verify` (`body`, `tree_id`) - Post verify.
14. `gramps_put_user` (`body`, `user_name`) - Put user.
15. `gramps_ensure_user` (`confirm`, `email`, `full_name`, `role`, `tree`, `user_name`) - Ensure the account exists at a bounded role (guest, member, contributor, editor); an existing user at the role reports unchanged; the generated password is never exposed. (destructive: ask the operator first)
16. `gramps_set_user_role` (`confirm`, `role`, `user_name`) - Set the role or disable the account (`disabled` keeps the account and refuses every sign-in) without deleting it. (destructive: ask the operator first)
17. `gramps_delete_user` (`confirm`, `user_name`) - Delete user. (destructive: ask the operator first)

### `gramps-manage-oidc`

1. `gramps_get_oidccallbackresource` (no parameters) - Get oidccallbackresource.
2. `gramps_get_oidccallbackresource_provider` (`provider_id`) - Get oidccallbackresource provider.
3. `gramps_get_oidcconfigresource` (no parameters) - Get oidcconfigresource.
4. `gramps_get_oidcloginresource` (no parameters) - Get oidcloginresource.
5. `gramps_get_oidclogoutresource` (no parameters) - Get oidclogoutresource.
6. `gramps_post_oidcbackchannellogoutresource` (`body`) - Post oidcbackchannellogoutresource.

### `gramps-manage-token`

1. `gramps_get_oidctokenexchangeresource` (no parameters) - Get oidctokenexchangeresource.
2. `gramps_get_token_create_owner` (no parameters) - Get token create owner.
3. `gramps_post_token` (`body`) - Post token.
4. `gramps_post_token_create_owner` (`body`) - Post token create owner.
5. `gramps_post_token_refresh` (`body`) - Post token refresh.

## Guardrails

- Read before you write: every change starts from the read steps of its contract.
- Genealogy records can describe living people: never publish or export living persons' details without operator approval.
- Never print or log the Gramps token, username or password.
- Identify records by Gramps handle or id and confirm the record exists before changing, merging or deleting it.
- Report a tool refusal or HTTP error as it is; never retry past a refusal or invent a result.
