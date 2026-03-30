class ApiClientError(Exception):
    """Base exception for framework-specific client failures."""


class RequestExecutionError(ApiClientError):
    """Raised when the underlying HTTP client cannot complete a request."""
