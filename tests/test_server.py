"""Smoke tests for nexhealth-mcp."""

import os
from unittest.mock import patch

import pytest

from nexhealth_mcp.schemas import (
    ListAppointmentsInput,
    GetAppointmentInput,
    BookAppointmentInput,
    CancelAppointmentInput,
    ListPatientsInput,
    GetPatientInput,
    ListProvidersInput,
    ListLocationsInput,
)
from nexhealth_mcp.server import _check_write_enabled, list_tools
from nexhealth_mcp.client import NexHealthClient, NexHealthAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("NEXHEALTH_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"list_appointments", "get_appointment", "book_appointment", "cancel_appointment", "list_patients", "get_patient", "list_providers", "list_locations"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 10


def test_list_appointments_default():
    inp = ListAppointmentsInput()
    assert inp.limit == 50


def test_get_appointment_valid():
    assert GetAppointmentInput(id=42).id == 42


def test_book_appointment_valid():
    inp = BookAppointmentInput(patient_id=1, provider_id=2, operatory_id=3, start_time="2026-06-01T10:00:00Z", appointment_type_id=4)
    assert inp.patient_id == 1


def test_cancel_appointment_valid():
    inp = CancelAppointmentInput(id=99)
    assert inp.id == 99


def test_list_patients_default():
    assert ListPatientsInput().limit == 50


def test_get_patient_valid():
    assert GetPatientInput(id=12).id == 12


def test_list_providers_default():
    assert ListProvidersInput().limit == 50


def test_list_locations_empty():
    assert ListLocationsInput() is not None


def test_write_gate_disabled_default():
    enabled, err = _check_write_enabled()
    assert enabled is False
    assert err == "write_disabled"


def test_write_gate_enables_with_env():
    with patch.dict(os.environ, {"NEXHEALTH_ALLOW_WRITE": "true"}):
        enabled, err = _check_write_enabled()
        assert enabled is True


def test_client_with_credentials():
    client = NexHealthClient(api_key="test-key", subdomain="testsub")
    assert client is not None


def test_nexhealth_api_error_carries_status_code():
    err = NexHealthAPIError(status_code=403, message="forbidden")
    assert err.status_code == 403
