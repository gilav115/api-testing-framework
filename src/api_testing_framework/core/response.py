from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Generic, Mapping, TypeVar

import httpx

from api_testing_framework.core.models import parse_payload

BodyT = TypeVar("BodyT")

@dataclass(frozen=True, slots=True)
class ApiResponse(Generic[BodyT]):
    """Normalized HTTP response returned by all client methods.

    Fields:
    - `status_code`: Numeric HTTP status code
    - `headers`: Response headers as a plain dictionary
    - `body`: Parsed JSON payload or raw text fallback
    - `text`: Raw response body as text
    - `url`: Final request URL
    - `method`: HTTP method used for the request
    """

    status_code: int
    headers: Mapping[str, str]
    body: BodyT
    text: str
    url: str
    method: str

    @property
    def is_successful(self) -> bool:
        """Return `True` when the response status code is in the 2xx range."""
        return 200 <= self.status_code < 300

    @property
    def ok(self) -> bool:
        """Alias for `is_successful`."""
        return self.is_successful

    def json(self) -> BodyT:
        """Return the parsed response body."""
        return self.body

    @classmethod
    def from_httpx(
        cls,
        response: httpx.Response,
        *,
        body_model: type[BodyT] | Any | None = None,
    ) -> "ApiResponse[BodyT | Any]":
        """Build an `ApiResponse` from a low-level `httpx.Response`."""
        text = response.text
        try:
            parsed_body = response.json()
        except (json.JSONDecodeError, ValueError):
            parsed_body = text

        body = parse_payload(body_model, parsed_body) if body_model is not None else parsed_body

        return cls(
            status_code=response.status_code,
            headers=dict(response.headers),
            body=body,
            text=text,
            url=str(response.request.url),
            method=response.request.method,
        )
