"""Ed25519 wire format and ticket rejection rules."""

from datetime import UTC, datetime
import json
from pathlib import Path
import uuid

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from hypermesh_ticket import (
    TICKET_VERSION,
    TicketClaims,
    TicketError,
    TicketNotReady,
    honor_ticket,
    issue_ticket,
    verify_ticket,
)

VECTOR = json.loads(Path(__file__).with_name("hm1-vector.json").read_text())
KEY = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(VECTOR["fixture_seed_hex"]))
NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_ed25519_ticket_verifies_and_issues_identical_bytes():
    claims = TicketClaims(
        lease_id=uuid.UUID(int=101),
        device_id=uuid.UUID(int=102),
        gateway_id=uuid.UUID(int=103),
        client_address="10.77.0.2/32",
        status="active",
        exp=datetime(2030, 1, 1, tzinfo=UTC),
        tenant_id=uuid.UUID(int=104),
        contract_id=uuid.UUID(int=105),
    )
    assert TICKET_VERSION == 1
    assert issue_ticket(claims, private_key=KEY) == VECTOR["token"]
    assert (
        verify_ticket(VECTOR["token"], gateway_id=claims.gateway_id, now=NOW, public_key=KEY.public_key())
        == claims
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"gateway_id": uuid.UUID(int=999)},
        {"now": datetime(2030, 1, 1, tzinfo=UTC)},
        {"revoked_lease_ids": [uuid.UUID(int=101)]},
        {"public_key": Ed25519PrivateKey.generate().public_key()},
    ],
)
def test_existing_wire_ticket_keeps_rejection_rules(kwargs):
    arguments = {"gateway_id": uuid.UUID(int=103), "now": NOW, "public_key": KEY.public_key()} | kwargs
    with pytest.raises(TicketError):
        verify_ticket(VECTOR["token"], **arguments)
    with pytest.raises(TicketNotReady):
        honor_ticket(VECTOR["token"], **arguments)


def test_future_wire_prefix_is_rejected():
    token = VECTOR["token"].replace("hm1.", "hm2.", 1)
    with pytest.raises(TicketError, match="malformed"):
        verify_ticket(token, gateway_id=uuid.UUID(int=103), now=NOW, public_key=KEY.public_key())


def test_marker_free_hmac_ticket_is_refused_with_legacy_environment(monkeypatch):
    monkeypatch.setenv("HYPERMESH_TICKET_HMAC_KEY", "fixture-only-hm1-signing-key")
    monkeypatch.setenv("HYPERMESH_TICKET_HMAC_ACCEPT_UNTIL", "2099-01-01T00:00:00Z")
    with pytest.raises(TicketError, match="unsupported ticket algorithm"):
        verify_ticket(
            VECTOR["legacy_hmac_token"],
            gateway_id=uuid.UUID(int=103),
            now=NOW,
            public_key=KEY.public_key(),
        )
