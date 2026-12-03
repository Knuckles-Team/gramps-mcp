"""Public Gramps client package.

MCP and agent runtimes are explicit console entry points; importing the package never
starts or probes optional runtime surfaces.
"""

from gramps_mcp.api import Api, GrampsApiBase

__all__ = ["Api", "GrampsApiBase"]

from scion_sdk.connector import Connector

from gramps_mcp.auth import get_client

#: Operations the SDK refuses to serve unless they declare the owner-approval
#: flag (SCION-SCM-R003.3): every non-read method whose name holds the
#: ``merge`` token.
OWNER_APPROVAL_OPERATIONS: tuple[str, ...] = (
    "post_merge_family",
    "post_merge_person",
)

connector = Connector(
    verbose_targets=(
        {
            "client_cls": Api,
            "get_client": get_client,
            "manifest": [
                {"method": method, "owner_approval_required": True}
                for method in OWNER_APPROVAL_OPERATIONS
            ],
        },
    ),
    instructions="Gramps MCP Server — genealogy (people, families, events, places, sources, citations, media, notes, repositories, tags). Genealogy records are sensitive; use the governed typed surface.",
)

__all__ = ["connector"]
