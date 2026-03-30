from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any, TypeVar

import httpx

from api_testing_framework.core.config import ClientConfig
from api_testing_framework.core.exceptions import RequestExecutionError
from api_testing_framework.core.response import ApiResponse

LOGGER = logging.getLogger(__name__)
BodyT = TypeVar("BodyT")


class BaseClient:
    """Shared synchronous HTTP client for API-specific client classes.

    Create concrete clients by inheriting from `BaseClient` and adding semantic
    methods like `get_booking(...)` or `search(...)`. This class is intended
    to be subclassed rather than used directly in normal test suites.
    """

    base_path = ""

    def __init__(
        self,
        config: ClientConfig,
        *,
        client: httpx.Client | None = None,
    ) -> None:
        """Initialize a client with explicit runtime configuration.

        Parameters:
        - `config`: Full runtime configuration for the client
        - `client`: Optional pre-built `httpx.Client` used as an advanced override
        """

        if not config.base_url:
            raise ValueError("ClientConfig.base_url is required.")

        resolved_base_path = config.base_path or self.base_path
        self.config = ClientConfig(
            base_url=config.base_url,
            base_path=resolved_base_path,
            timeout=config.timeout,
            verify_ssl=config.verify_ssl,
            follow_redirects=config.follow_redirects,
            enable_logging=config.enable_logging,
            proxy=config.proxy,
            defaults=config.defaults,
            auth=config.auth,
            transport=config.transport,
        )

        self._client = client or httpx.Client(
            timeout=self.config.timeout,
            verify=self.config.verify_ssl,
            follow_redirects=self.config.follow_redirects,
            proxy=self.config.proxy,
            transport=self.config.transport,
            auth=self.config.auth.to_httpx_auth() if self.config.auth is not None else None,
        )

    @property
    def base_url(self) -> str:
        """Return the normalized base URL without a trailing slash."""
        return self.config.base_url.rstrip("/")

    @property
    def path(self) -> str:
        """Return the client root URL including any configured base path."""
        base_path = self.config.base_path.strip("/")
        if not base_path:
            return self.base_url
        return f"{self.base_url}/{base_path}"

    def close(self) -> None:
        """Close the underlying HTTP client if explicit cleanup is needed."""
        self._client.close()

    def __enter__(self) -> "BaseClient":
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def get(
        self,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send a `GET` request and parse the response into `ApiResponse[T]`."""
        return self.request(
            "GET",
            resource,
            params=params,
            headers=headers,
            cookies=cookies,
            response_model=response_model,
        )

    def post(
        self,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send a `POST` request and parse the response into `ApiResponse[T]`."""
        return self.request(
            "POST",
            resource,
            params=params,
            json=json,
            data=data,
            files=files,
            headers=headers,
            cookies=cookies,
            response_model=response_model,
        )

    def put(
        self,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send a `PUT` request and parse the response into `ApiResponse[T]`."""
        return self.request(
            "PUT",
            resource,
            params=params,
            json=json,
            data=data,
            files=files,
            headers=headers,
            cookies=cookies,
            response_model=response_model,
        )

    def patch(
        self,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send a `PATCH` request and parse the response into `ApiResponse[T]`."""
        return self.request(
            "PATCH",
            resource,
            params=params,
            json=json,
            data=data,
            files=files,
            headers=headers,
            cookies=cookies,
            response_model=response_model,
        )

    def delete(
        self,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send a `DELETE` request and parse the response into `ApiResponse[T]`."""
        return self.request(
            "DELETE",
            resource,
            params=params,
            headers=headers,
            cookies=cookies,
            response_model=response_model,
        )

    def request(
        self,
        method: str,
        resource: str = "",
        *,
        params: Mapping[str, str | int | float] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        response_model: type[BodyT] | Any | None = None,
    ) -> ApiResponse[BodyT | Any]:
        """Send an HTTP request and return a structured `ApiResponse`.

        Parameters:
        - `method`: HTTP method name, for example `GET` or `POST`
        - `resource`: Path relative to the client's base URL or base path
        - `params`: Per-request query parameters
        - `json`: JSON payload for request bodies
        - `data`: Form or raw body payload
        - `files`: File payload passed through to `httpx`
        - `headers`: Per-request headers overriding defaults
        - `cookies`: Per-request cookies merged with configured defaults
        """

        request_url = self._build_url(resource)
        request_headers = self.config.merged_headers(headers)
        request_params = self.config.merged_query_params(params)
        request_cookies = self.config.merged_cookies(cookies)

        if request_cookies:
            request_headers["Cookie"] = self._build_cookie_header(request_cookies)

        if self.config.enable_logging:
            LOGGER.info("Request %s %s params=%s", method.upper(), request_url, request_params)

        try:
            response = self._client.request(
                method=method.upper(),
                url=request_url,
                params=request_params or None,
                json=json,
                data=data,
                files=files,
                headers=request_headers,
            )
        except httpx.HTTPError as exc:
            raise RequestExecutionError(
                f"Request failed for {method.upper()} {request_url}: {exc}",
            ) from exc

        wrapped = ApiResponse.from_httpx(response, body_model=response_model)

        if self.config.enable_logging:
            LOGGER.info("Response %s %s", wrapped.status_code, wrapped.url)

        return wrapped

    def _build_url(self, resource: str) -> str:
        """Build a full request URL from the client root and a resource path."""
        resource = resource.strip("/")
        if not resource:
            return self.path
        return f"{self.path}/{resource}"

    @staticmethod
    def _build_cookie_header(cookies: Mapping[str, str]) -> str:
        """Serialize cookies into a standard `Cookie` header value."""
        return "; ".join(f"{name}={value}" for name, value in cookies.items())
