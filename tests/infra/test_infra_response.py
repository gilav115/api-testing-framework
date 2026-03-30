from dataclasses import dataclass, field
from http import HTTPStatus

import httpx
import pytest

from api_testing_framework import ApiResponse


@dataclass(frozen=True, slots=True)
class DemoDates:
    check_in: str = field(metadata={"alias": "checkin"})
    check_out: str = field(metadata={"alias": "checkout"})


@dataclass(frozen=True, slots=True)
class DemoBookingResponse:
    first_name: str = field(metadata={"alias": "firstname"})
    last_name: str = field(metadata={"alias": "lastname"})
    total_price: int = field(metadata={"alias": "totalprice"})
    deposit_paid: bool = field(metadata={"alias": "depositpaid"})
    booking_dates: DemoDates = field(metadata={"alias": "bookingdates"})
    additional_needs: str | None = field(default=None, metadata={"alias": "additionalneeds"})


@dataclass(frozen=True, slots=True)
class DemoBookingSummaryResponse:
    bookingid: int
    first_name: str | None = field(default=None, metadata={"alias": "firstname"})


def _build_response(*, status_code: int, body: str, content_type: str) -> httpx.Response:
    request = httpx.Request("GET", "https://restful-booker.herokuapp.com/booking/1")
    return httpx.Response(
        status_code,
        content=body.encode("utf-8"),
        headers={"content-type": content_type},
        request=request,
    )


def test_infra_response_parses_json_payloads() -> None:
    response = ApiResponse.from_httpx(
        _build_response(
            status_code=HTTPStatus.OK,
            body='{"id": 1, "firstname": "Sarah"}',
            content_type="application/json",
        ),
    )

    assert response.body == {"id": 1, "firstname": "Sarah"}
    assert response.is_successful is True


def test_infra_response_falls_back_to_text_for_non_json_payloads() -> None:
    response = ApiResponse.from_httpx(
        _build_response(
            status_code=HTTPStatus.NOT_FOUND,
            body="not found",
            content_type="text/plain",
        ),
    )

    assert response.body == "not found"
    assert response.is_successful is False


def test_infra_response_parses_typed_model_body_when_declared() -> None:
    response = ApiResponse.from_httpx(
        _build_response(
            status_code=HTTPStatus.OK,
            body=(
                '{"firstname": "Sarah", "lastname": "Connor", "totalprice": 250, '
                '"depositpaid": true, "bookingdates": {'
                '"checkin": "2026-04-01", "checkout": "2026-04-04"}, '
                '"additionalneeds": "Breakfast"}'
            ),
            content_type="application/json",
        ),
        body_model=DemoBookingResponse,
    )

    assert response.body.first_name == "Sarah"
    assert response.body.booking_dates.check_in == "2026-04-01"


def test_infra_response_raises_for_invalid_payload_shape_when_typed_model_is_declared() -> None:
    response = _build_response(
        status_code=HTTPStatus.OK,
        body='["not", "an", "object"]',
        content_type="application/json",
    )

    with pytest.raises(TypeError):
        ApiResponse.from_httpx(response, body_model=DemoBookingResponse)


def test_infra_response_parses_typed_list_body_when_declared() -> None:
    response = ApiResponse.from_httpx(
        _build_response(
            status_code=HTTPStatus.OK,
            body='[{"bookingid": 1, "firstname": "Sarah"}]',
            content_type="application/json",
        ),
        body_model=list[DemoBookingSummaryResponse],
    )

    assert response.body[0].bookingid == 1
    assert response.body[0].first_name == "Sarah"
