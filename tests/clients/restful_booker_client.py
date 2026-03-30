"""Demo client and models used as the repo's concrete usage example."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass
from typing import Any

from api_testing_framework import BaseClient, ClientConfig, RequestDefaults
from api_testing_framework.core.response import ApiResponse

RESTFUL_BOOKER_DEMO_CONFIG = ClientConfig(
    base_url="https://restful-booker.herokuapp.com",
    defaults=RequestDefaults(
        headers={
            "Accept": "application/json",
            "x-test-suite": "framework-demo",
        },
    ),
)


@dataclass(frozen=True, slots=True)
class BookingDates:
    """Typed date range exposed in Python-friendly naming."""

    check_in: str = field(metadata={"alias": "checkin"})
    check_out: str = field(metadata={"alias": "checkout"})


@dataclass(frozen=True, slots=True)
class CreateTokenRequest:
    """Request object for the demo auth call."""

    username: str
    password: str


@dataclass(frozen=True, slots=True)
class CreateTokenResponse:
    """Response object returned by the demo auth call."""

    token: str


@dataclass(frozen=True, slots=True)
class GetBookingResponse:
    """Typed booking response using snake_case Python field names."""

    first_name: str = field(metadata={"alias": "firstname"})
    last_name: str = field(metadata={"alias": "lastname"})
    total_price: int = field(metadata={"alias": "totalprice"})
    deposit_paid: bool = field(metadata={"alias": "depositpaid"})
    booking_dates: BookingDates = field(metadata={"alias": "bookingdates"})
    additional_needs: str | None = field(default=None, metadata={"alias": "additionalneeds"})


@dataclass(frozen=True, slots=True)
class CreateBookingRequest:
    """Request object for creating a booking."""

    first_name: str
    last_name: str
    total_price: int
    deposit_paid: bool
    check_in: str
    check_out: str
    additional_needs: str | None = None


@dataclass(frozen=True, slots=True)
class CreateBookingResponse:
    """Response object returned by `create_booking(...)`."""

    booking_id: int = field(metadata={"alias": "bookingid"})
    booking: GetBookingResponse


class RestfulBookerClient(BaseClient):
    """Demo client that shows how framework users can wrap a real API.

    This class lives in `tests/clients/` on purpose so `src/` remains framework
    only. Teams can copy this shape for their own client classes.
    """

    def create_token(
        self,
        request: CreateTokenRequest,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse[CreateTokenResponse]:
        """Create an authentication token."""
        return self.post(
            "auth",
            json={
                "username": request.username,
                "password": request.password,
            },
            headers=self._json_headers(headers),
            response_model=CreateTokenResponse,
        )

    def get_booking(
        self,
        booking_id: int,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse[GetBookingResponse]:
        """Fetch one booking by id."""
        return self.get(
            f"booking/{booking_id}",
            headers=headers,
            response_model=GetBookingResponse,
        )

    def create_booking(
        self,
        request: CreateBookingRequest,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse[CreateBookingResponse]:
        """Create a booking from a typed request object."""
        payload = {
            "firstname": request.first_name,
            "lastname": request.last_name,
            "totalprice": request.total_price,
            "depositpaid": request.deposit_paid,
            "bookingdates": {
                "checkin": request.check_in,
                "checkout": request.check_out,
            },
            **(
                {"additionalneeds": request.additional_needs}
                if request.additional_needs is not None
                else {}
            ),
        }
        return self.post(
            "booking",
            json=payload,
            headers=self._json_headers(headers),
            response_model=CreateBookingResponse,
        )

    @staticmethod
    def _json_headers(headers: Mapping[str, str] | None = None) -> dict[str, str]:
        """Merge JSON defaults with optional per-call headers."""
        merged = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if headers:
            merged.update(headers)
        return merged


def to_wire_payload(value: Any) -> Any:
    """Serialize demo dataclass objects back to API wire-format keys."""
    if is_dataclass(value):
        payload: dict[str, Any] = {}
        for item in fields(value):
            wire_name = item.metadata.get("alias", item.name)
            payload[wire_name] = to_wire_payload(getattr(value, item.name))
        return payload
    if isinstance(value, list):
        return [to_wire_payload(item) for item in value]
    if isinstance(value, dict):
        return {key: to_wire_payload(item) for key, item in value.items()}
    return value
