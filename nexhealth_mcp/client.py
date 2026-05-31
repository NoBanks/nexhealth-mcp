"""NexHealth API client for the MCP server."""

from __future__ import annotations

import os
from typing import Any

import httpx

BASE_URL = os.getenv("NEXHEALTH_API_BASE", "https://nexhealth.info/api/v2")


class NexHealthAPIError(Exception):
    """Raised when the NexHealth API returns an error."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"NexHealth API error ({status_code}): {message}")


class NexHealthClient:
    """Async client for the NexHealth Synchronizer API."""

    def __init__(self, api_key: str, subdomain: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.subdomain = subdomain
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=60.0,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request to the NexHealth API."""
        url = f"{self.base_url}{path}"
        request_params = {**(params or {}), "subdomain": self.subdomain}

        response = await self._client.request(
            method=method,
            url=url,
            params=request_params,
            json=json,
        )

        if not response.is_success:
            try:
                error_body = response.json()
                error_message = error_body.get("error", response.text)
            except Exception:
                error_message = response.text

            raise NexHealthAPIError(response.status_code, error_message)

        return response.json()

    # Appointments

    async def list_appointments(
        self,
        start_time: str | None = None,
        end_time: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """List appointments."""
        params: dict[str, Any] = {"limit": limit}
        if start_time:
            params["start_time"] = start_time
        if end_time:
            params["end_time"] = end_time
        return await self._request("GET", "/appointments", params=params)

    async def get_appointment(self, id: int) -> dict[str, Any]:
        """Get a single appointment by ID."""
        return await self._request("GET", f"/appointments/{id}")

    async def book_appointment(
        self,
        patient_id: int,
        provider_id: int,
        operatory_id: int,
        start_time: str,
        appointment_type_id: int,
    ) -> dict[str, Any]:
        """Book a new appointment."""
        return await self._request(
            "POST",
            "/appointments",
            json={
                "patient_id": patient_id,
                "provider_id": provider_id,
                "operatory_id": operatory_id,
                "start_time": start_time,
                "appointment_type_id": appointment_type_id,
            },
        )

    async def cancel_appointment(
        self,
        id: int,
        cancellation_reason: str | None = None,
    ) -> dict[str, Any]:
        """Cancel an appointment."""
        json_data: dict[str, Any] = {}
        if cancellation_reason:
            json_data["cancellation_reason"] = cancellation_reason
        return await self._request("DELETE", f"/appointments/{id}", json=json_data if json_data else None)

    # Patients

    async def list_patients(
        self,
        limit: int = 50,
        search: str | None = None,
    ) -> dict[str, Any]:
        """List patients."""
        params: dict[str, Any] = {"limit": limit}
        if search:
            params["search"] = search
        return await self._request("GET", "/patients", params=params)

    async def get_patient(self, id: int) -> dict[str, Any]:
        """Get a single patient by ID."""
        return await self._request("GET", f"/patients/{id}")

    # Providers

    async def list_providers(self, limit: int = 50) -> dict[str, Any]:
        """List providers."""
        return await self._request("GET", "/providers", params={"limit": limit})

    # Locations

    async def list_locations(self) -> dict[str, Any]:
        """List locations."""
        return await self._request("GET", "/locations")
