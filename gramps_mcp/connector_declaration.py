"""What Gramps provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Read and edit your family tree in a Gramps Web server: people, families, events, "
        "places, sources and media."
    ),
    asks=(
        "Who are the children and grandchildren of Maria Schmidt, and where were they born?",
        "Add a birth event in Leeds in 1921 for John Carter and cite the parish register.",
        "Which people in my tree have no sources attached?",
    ),
    example=ProfileExample(
        tool="gramps_get_people",
        arguments={},
        text="Returns the first page of people in your tree; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose='People',
            can_do='Find, read, add, edit, merge and delete people, with their relationships, timelines, living status and DNA matches.',
            tools=(
                'gramps_*_person',
                'gramps_get_people',
                'gramps_post_people',
                'gramps_get_person_*',
                'gramps_get_timeline_people',
                'gramps_get_living*',
                'gramps_get_relation*',
                'gramps_post_dna_match_parser',
            ),
        ),
        ProfilePurpose(
            purpose='Families',
            can_do='Manage families and read their timelines.',
            tools=(
                'gramps_*_family',
                'gramps_*_families',
                'gramps_get_family_timeline',
                'gramps_get_timeline_families',
            ),
        ),
        ProfilePurpose(
            purpose='Events and dates',
            can_do='Manage events such as births, marriages and deaths, work out event spans and look up holidays.',
            tools=(
                'gramps_*_event',
                'gramps_*_events',
                'gramps_get_event_span',
                'gramps_get_holiday*',
            ),
        ),
        ProfilePurpose(
            purpose='Places',
            can_do='Manage places and merge duplicates.',
            tools=(
                'gramps_*_place',
                'gramps_*_places',
            ),
        ),
        ProfilePurpose(
            purpose='Sources, citations and repositories',
            can_do='Manage the sources, citations and repositories that back your research, and merge duplicates.',
            tools=(
                'gramps_*_source',
                'gramps_*_sources',
                'gramps_*_citation',
                'gramps_*_citations',
                'gramps_*_repository',
                'gramps_*_repositories',
            ),
        ),
        ProfilePurpose(
            purpose='Notes',
            can_do='Read, write, merge and delete notes.',
            tools=(
                'gramps_*_note',
                'gramps_*_notes',
            ),
        ),
        ProfilePurpose(
            purpose='Media',
            can_do='Manage photos and documents, their files, archives, face detection and text recognition.',
            tools=(
                'gramps_*_media*',
            ),
        ),
        ProfilePurpose(
            purpose='Tags',
            can_do='Create, read, change and delete tags.',
            tools=(
                'gramps_*_tag',
                'gramps_*_tags',
            ),
        ),
        ProfilePurpose(
            purpose='Search and questions',
            can_do='Search the tree, rebuild the search index, read computed facts and ask questions in plain language.',
            tools=(
                'gramps_get_search',
                'gramps_post_search_index',
                'gramps_get_facts',
                'gramps_post_chat',
            ),
        ),
        ProfilePurpose(
            purpose='Batch changes and undo',
            can_do='Add or delete many objects at once, and read or undo recent changes.',
            tools=(
                'gramps_post_objects',
                'gramps_post_delete_objects',
                'gramps_post_delete_objects_by_handle',
                'gramps_get_transaction_history',
                'gramps_get_transactions_history',
                'gramps_get_transaction_undo',
                'gramps_post_transaction_undo',
                'gramps_post_transactions',
            ),
        ),
        ProfilePurpose(
            purpose='Import, export and reports',
            can_do='Import files, export the tree to other formats and generate reports.',
            tools=(
                'gramps_*_exporter*',
                'gramps_*_importer*',
                'gramps_*_report*',
            ),
        ),
        ProfilePurpose(
            purpose='Family trees',
            can_do='Create, update, enable, disable, repair and migrate whole family trees and their configuration.',
            tools=(
                'gramps_*_tree*',
            ),
        ),
        ProfilePurpose(
            purpose='Settings, types and names',
            can_do='Read and change server settings, researcher details, custom types, name formats, name groups and translations.',
            tools=(
                'gramps_get_config',
                'gramps_get_configs',
                'gramps_put_config',
                'gramps_delete_config',
                'gramps_*_type*',
                'gramps_*_name_group*',
                'gramps_get_name_formats',
                'gramps_*_translation*',
                'gramps_*_metadata*',
            ),
        ),
        ProfilePurpose(
            purpose='Filters, bookmarks and tasks',
            can_do='Manage saved filters and bookmarks and follow background tasks.',
            tools=(
                'gramps_*_filter*',
                'gramps_*_bookmark*',
                'gramps_get_task*',
            ),
        ),
        ProfilePurpose(
            purpose='Users and sign-in',
            can_do='Manage users, tokens, single sign-on, registration and password resets.',
            tools=(
                'gramps_*_user*',
                'gramps_*_token*',
                'gramps_*_oidc*',
                'gramps_*_password',
                'gramps_get_reset_password',
                'gramps_post_register',
                'gramps_post_verify',
                'gramps_get_confirm_email',
            ),
        ),
    ),
    settings=(
        ProfileSetting(
            name="GRAMPS_URL",
            required=True,
            meaning="Address of your Gramps Web server.",
            example="https://gramps.example.com",
        ),
        ProfileSetting(
            name="GRAMPS_USERNAME",
            required=False,
            meaning="Account name; set this and the password, or a token.",
        ),
        ProfileSetting(
            name="GRAMPS_PASSWORD",
            required=False,
            meaning="Password that goes with the account name.",
        ),
        ProfileSetting(
            name="GRAMPS_TOKEN",
            required=False,
            meaning="An access token to use instead of a username and password.",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Gramps",
    profile=PROFILE,
    dashboard=DashboardCard(widget_type="gramps", name="Gramps", category="Lifestyle", icon="trees", env_prefix="GRAMPS"),
)
