from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

import httpx


@dataclass(frozen=True, slots=True)
class AuthConfig:
    """Authentication configuration applied by the shared HTTP client.

    Use `bearer(...)` for token-based APIs and `basic(...)` for username/password
    authentication.
    """

    scheme: str
    token: str | None = None
    username: str | None = None
    password: str | None = None

    @classmethod
    def bearer(cls, token: str) -> "AuthConfig":
        return cls(scheme="bearer", token=token)

    @classmethod
    def basic(cls, username: str, password: str) -> "AuthConfig":
        return cls(scheme="basic", username=username, password=password)

    def to_httpx_auth(self) -> httpx.Auth | None:
        if self.scheme == "basic" and self.username is not None and self.password is not None:
            return httpx.BasicAuth(self.username, self.password)
        return None

    def to_headers(self) -> dict[str, str]:
        if self.scheme == "bearer" and self.token is not None:
            return {"Authorization": f"Bearer {self.token}"}
        return {}


@dataclass(frozen=True, slots=True)
class RequestDefaults:
    """Default request values merged into every request.

    `headers` are merged first and can be overridden per call.
    `query_params` are appended to every request unless replaced by the same key.
    `cookies` are converted into the outgoing `Cookie` header.
    """

    headers: dict[str, str] = field(default_factory=dict)
    query_params: dict[str, str | int | float] = field(default_factory=dict)
    cookies: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ClientConfig:
    """Runtime configuration for a concrete API client.

    Parameters:
    - `base_url`: Root URL of the target API, for example `https://api.example.com`
    - `base_path`: Optional path prefix added before every resource path
    - `timeout`: Request timeout in seconds
    - `verify_ssl`: Whether TLS certificates are verified
    - `follow_redirects`: Whether redirects are followed automatically
    - `enable_logging`: Enables framework request and response logs
    - `proxy`: Optional outbound proxy URL
    - `defaults`: Default headers, query params, and cookies applied to every request
    - `auth`: Shared authentication configuration
    - `transport`: Optional transport override, mainly for tests
    """

    base_url: str
    base_path: str = ""
    timeout: float = 30.0
    verify_ssl: bool = True
    follow_redirects: bool = True
    enable_logging: bool = True
    proxy: str | None = None
    defaults: RequestDefaults = field(default_factory=RequestDefaults)
    auth: AuthConfig | None = None
    transport: httpx.BaseTransport | None = None

    def merged_headers(self, headers: Mapping[str, str] | None = None) -> dict[str, str]:
        """Merge default, auth-derived, and per-request headers."""
        merged = dict(self.defaults.headers)
        if self.auth is not None:
            merged.update(self.auth.to_headers())
        if headers:
            merged.update(headers)
        return merged

    def merged_query_params(
        self,
        params: Mapping[str, str | int | float] | None = None,
    ) -> dict[str, str | int | float]:
        """Merge default and per-request query parameters."""
        merged = dict(self.defaults.query_params)
        if params:
            merged.update(params)
        return merged

    def merged_cookies(self, cookies: Mapping[str, str] | None = None) -> dict[str, str]:
        """Merge default and per-request cookies."""
        merged = dict(self.defaults.cookies)
        if cookies:
            merged.update(cookies)
        return merged
