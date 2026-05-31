"""Pydantic schemas for NexHealth MCP server."""

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class ListAppointmentsInput(BaseModel):
    """Input schema for list_appointments tool."""

    model_config = {"extra": "forbid"}

    start_time: Annotated[Optional[str], Field(description="Start time filter (ISO 8601 format)")] = None
    end_time: Annotated[Optional[str], Field(description="End time filter (ISO 8601 format)")] = None
    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of appointments to return")] = 50


class GetAppointmentInput(BaseModel):
    """Input schema for get_appointment tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="Appointment ID")]


class BookAppointmentInput(BaseModel):
    """Input schema for book_appointment tool."""

    model_config = {"extra": "forbid"}

    patient_id: Annotated[int, Field(gt=0, description="Patient ID")]
    provider_id: Annotated[int, Field(gt=0, description="Provider ID")]
    operatory_id: Annotated[int, Field(gt=0, description="Operatory ID")]
    start_time: Annotated[str, Field(description="Appointment start time (ISO 8601 format)")]
    appointment_type_id: Annotated[int, Field(gt=0, description="Appointment type ID")]


class CancelAppointmentInput(BaseModel):
    """Input schema for cancel_appointment tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="Appointment ID")]
    cancellation_reason: Annotated[Optional[str], Field(description="Reason for cancellation")] = None


class ListPatientsInput(BaseModel):
    """Input schema for list_patients tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of patients to return")] = 50
    search: Annotated[Optional[str], Field(description="Search query for patient name or email")] = None


class GetPatientInput(BaseModel):
    """Input schema for get_patient tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="Patient ID")]


class ListProvidersInput(BaseModel):
    """Input schema for list_providers tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of providers to return")] = 50


class ListLocationsInput(BaseModel):
    """Input schema for list_locations tool."""

    model_config = {"extra": "forbid"}
    pass
