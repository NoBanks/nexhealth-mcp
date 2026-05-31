"""NexHealth MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import NexHealthClient, NexHealthAPIError
from .schemas import (
    ListAppointmentsInput,
    GetAppointmentInput,
    BookAppointmentInput,
    CancelAppointmentInput,
    ListPatientsInput,
    GetPatientInput,
    ListProvidersInput,
    ListLocationsInput,
)


APP_NAME = "nexhealth-mcp"
server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("NEXHEALTH_ALLOW_WRITE", "false")
    if enabled.lower() != "true":
        return False, "write_disabled"
    return True, None


def _get_client() -> NexHealthClient:
    api_key = os.environ.get("NEXHEALTH_API_KEY")
    subdomain = os.environ.get("NEXHEALTH_SUBDOMAIN")
    base_url = os.environ.get("NEXHEALTH_API_BASE", "https://nexhealth.info/api/v2")
    if not api_key:
        raise ValueError("NEXHEALTH_API_KEY environment variable is required")
    if not subdomain:
        raise ValueError("NEXHEALTH_SUBDOMAIN environment variable is required")
    return NexHealthClient(api_key=api_key, subdomain=subdomain, base_url=base_url)


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="list_appointments", description="List appointments on the operator's NexHealth practice. Used by an AI receptionist agent that needs to see the calendar.", inputSchema={"type": "object", "properties": {"start_time": {"type": "string"}, "end_time": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="get_appointment", description="Get full metadata for a single appointment by id.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="book_appointment", description="Book a new appointment for a patient. Gated by NEXHEALTH_ALLOW_WRITE=true because every booking shows up on a real provider's calendar.", inputSchema={"type": "object", "properties": {"patient_id": {"type": "integer", "minimum": 1}, "provider_id": {"type": "integer", "minimum": 1}, "operatory_id": {"type": "integer", "minimum": 1}, "start_time": {"type": "string"}, "appointment_type_id": {"type": "integer", "minimum": 1}}, "required": ["patient_id", "provider_id", "operatory_id", "start_time", "appointment_type_id"]}),
        Tool(name="cancel_appointment", description="Cancel an existing appointment. Gated by NEXHEALTH_ALLOW_WRITE=true.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}, "cancellation_reason": {"type": "string"}}, "required": ["id"]}),
        Tool(name="list_patients", description="List patients on the operator's NexHealth practice.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}, "search": {"type": "string"}}, "required": []}),
        Tool(name="get_patient", description="Get full metadata for a single patient by id.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="list_providers", description="List providers (doctors / dentists) on the operator's practice.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_locations", description="List locations on the operator's NexHealth practice.", inputSchema={"type": "object", "properties": {}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = _get_client()
    try:
        if name == "list_appointments":
            validated = ListAppointmentsInput(**arguments)
            result = await client.list_appointments(start_time=validated.start_time, end_time=validated.end_time, limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_appointment":
            validated = GetAppointmentInput(**arguments)
            result = await client.get_appointment(id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "book_appointment":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "NEXHEALTH_ALLOW_WRITE must be set to 'true' to enable appointment booking."}))]
            validated = BookAppointmentInput(**arguments)
            result = await client.book_appointment(
                patient_id=validated.patient_id,
                provider_id=validated.provider_id,
                operatory_id=validated.operatory_id,
                start_time=validated.start_time,
                appointment_type_id=validated.appointment_type_id,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "cancel_appointment":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "NEXHEALTH_ALLOW_WRITE must be set to 'true' to enable appointment cancellation."}))]
            validated = CancelAppointmentInput(**arguments)
            result = await client.cancel_appointment(id=validated.id, cancellation_reason=validated.cancellation_reason)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_patients":
            validated = ListPatientsInput(**arguments)
            result = await client.list_patients(limit=validated.limit, search=validated.search)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_patient":
            validated = GetPatientInput(**arguments)
            result = await client.get_patient(id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_providers":
            validated = ListProvidersInput(**arguments)
            result = await client.list_providers(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_locations":
            _ = ListLocationsInput(**arguments)
            result = await client.list_locations()
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except NexHealthAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "nexhealth_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
