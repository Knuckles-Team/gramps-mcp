from unittest.mock import MagicMock

import pytest


@pytest.fixture
def mock_api_client():
    client = MagicMock()
    client.get_system_status.return_value = {"status": "OK"}
    return client


@pytest.fixture(autouse=True)
def _tenant_pseudonymization_key(monkeypatch):
    """Identity link keys need the tenant's pseudonymization key."""
    monkeypatch.setenv("PERSISTENCE_IDENTITY_HMAC_KEY_REF", "env://TEST_IDENTITY_HMAC")
    monkeypatch.setenv("TEST_IDENTITY_HMAC", "test-tenant-key-for-link-digests")
