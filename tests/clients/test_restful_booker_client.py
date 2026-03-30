"""Runnable demo tests for the sample Restful Booker client.

These tests are intentionally instructional:
- `setup_method` acts like a before-each
- each test creates no extra fixtures
- each test calls a client method and asserts on the returned response
"""

from http import HTTPStatus

import respx
from httpx import Response

from api_testing_framework import ClientFactory

from .restful_booker_client import (
    RESTFUL_BOOKER_DEMO_CONFIG,
    BookingDates,
    CreateBookingRequest,
    CreateBookingResponse,
    CreateTokenRequest,
    CreateTokenResponse,
    GetBookingResponse,
    RestfulBookerClient,
    to_wire_payload,
)


class TestRestfulBookerClient:
    """Visible usage examples for building and calling a concrete client."""

    def setup_method(self) -> None:
        """Create a fresh concrete client before each test."""
        self.client = ClientFactory.create(RestfulBookerClient, config=RESTFUL_BOOKER_DEMO_CONFIG)

    @respx.mock
    def test_get_booking_returns_typed_response_body(self) -> None:
        """Simple read methods take direct args and return typed bodies."""
        booking_response = GetBookingResponse(
            first_name="Sarah",
            last_name="Connor",
            total_price=250,
            deposit_paid=True,
            booking_dates=BookingDates(check_in="2026-04-01", check_out="2026-04-04"),
            additional_needs="Breakfast",
        )
        route = respx.get("https://restful-booker.herokuapp.com/booking/1").mock(
            return_value=Response(HTTPStatus.OK, json=to_wire_payload(booking_response)),
        )

        response = self.client.get_booking(1, headers={"request-id": "req-123"})

        assert route.called is True
        assert route.calls.last.request.headers["x-test-suite"] == "framework-demo"
        assert route.calls.last.request.headers["request-id"] == "req-123"
        assert response.is_successful is True
        assert response.status_code == HTTPStatus.OK
        assert isinstance(response.body, GetBookingResponse)
        assert response.body.first_name == "Sarah"
        assert response.body.booking_dates.check_out == "2026-04-04"

    @respx.mock
    def test_shared_default_headers_and_per_call_headers_are_combined(self) -> None:
        """Shared defaults remain applied while one-off headers are injected per call."""
        route = respx.get("https://restful-booker.herokuapp.com/booking/7").mock(
            return_value=Response(
                HTTPStatus.OK,
                json=to_wire_payload(
                    GetBookingResponse(
                        first_name="Morgan",
                        last_name="Reed",
                        total_price=150,
                        deposit_paid=False,
                        booking_dates=BookingDates(
                            check_in="2026-06-01",
                            check_out="2026-06-02",
                        ),
                    ),
                ),
            ),
        )

        response = self.client.get_booking(7, headers={"request-id": "req-700"})

        assert route.called is True
        assert route.calls.last.request.headers["accept"] == "application/json"
        assert route.calls.last.request.headers["x-test-suite"] == "framework-demo"
        assert route.calls.last.request.headers["request-id"] == "req-700"
        assert response.is_successful is True
        assert response.body.first_name == "Morgan"

    @respx.mock
    def test_create_booking_accepts_typed_request_and_returns_typed_response(self) -> None:
        """Write methods accept request objects and return typed response contracts."""
        booking_response = GetBookingResponse(
            first_name="Taylor",
            last_name="Mills",
            total_price=300,
            deposit_paid=True,
            booking_dates=BookingDates(check_in="2026-05-01", check_out="2026-05-04"),
            additional_needs="Breakfast",
        )
        create_booking_response = CreateBookingResponse(
            booking_id=2,
            booking=booking_response,
        )
        route = respx.post("https://restful-booker.herokuapp.com/booking").mock(
            return_value=Response(HTTPStatus.OK, json=to_wire_payload(create_booking_response)),
        )

        response = self.client.create_booking(
            CreateBookingRequest(
                first_name="Taylor",
                last_name="Mills",
                total_price=300,
                deposit_paid=True,
                check_in="2026-05-01",
                check_out="2026-05-04",
                additional_needs="Breakfast",
            ),
            headers={"request-id": "req-create-1"},
        )

        assert route.called is True
        assert route.calls.last.request.headers["request-id"] == "req-create-1"
        assert response.is_successful is True
        assert response.status_code == HTTPStatus.OK
        assert response.body.booking_id == 2
        assert response.body.booking.first_name == "Taylor"

    @respx.mock
    def test_create_token_returns_typed_auth_contract(self) -> None:
        """Auth-style methods still return the same `ApiResponse[T]` contract."""
        token_response = CreateTokenResponse(token="abc123token")
        route = respx.post("https://restful-booker.herokuapp.com/auth").mock(
            return_value=Response(HTTPStatus.OK, json=to_wire_payload(token_response)),
        )

        response = self.client.create_token(
            CreateTokenRequest(username="admin", password="password123"),
        )

        assert route.called is True
        assert response.is_successful is True
        assert response.body.token == "abc123token"
