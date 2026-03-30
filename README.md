# API Testing Framework

This project provides a complete framework core for REST API testing in Python.

The framework supplies the base client and all supporting runtime components
needed to build robust API tests:
- request execution
- URL construction
- default header/query/cookie merging
- auth support
- typed response wrapping
- response parsing
- concrete client construction

As a framework user, you only need to define your own concrete client classes,
their methods, and any request/response dataclasses you want to expose. The
framework takes care of everything else.

The package in `src/` contains framework code only. A demo client is included
under `tests/clients/` to demonstrate usage and capabilities without mixing
demo code into the shipped runtime package.

## Design Rules

- Runtime clients are functional only.
- Runtime clients are stateless between calls.
- Assertions belong in pytest tests.
- Concrete clients expose domain methods.
- Configuration is explicit and typed.
- Factory usage is explicit for all clients.

## Public API

- `BaseClient`
- `ApiResponse`
- `AuthConfig`
- `ClientConfig`
- `RequestDefaults`
- `ClientFactory`
- `RequestExecutionError`

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Start here after install:

1. [restful_booker_client.py](/Users/user/projects/api-testing-framework/tests/clients/restful_booker_client.py)
2. [test_restful_booker_client.py](/Users/user/projects/api-testing-framework/tests/clients/test_restful_booker_client.py)
3. [base_client.py](/Users/user/projects/api-testing-framework/src/api_testing_framework/core/base_client.py)
4. [client-design-standard.md](/Users/user/projects/api-testing-framework/docs/client-design-standard.md)

## What The Framework Gives You

- `BaseClient` for shared REST request execution
- `ClientFactory` for creating configured concrete clients
- `ApiResponse[T]` for typed response handling
- `ClientConfig`, `RequestDefaults`, and `AuthConfig` for runtime configuration
- parsing support that turns API responses into Python response objects

## What You Implement

You implement only:
- your own concrete client class
- the methods that represent your API actions
- the request and response dataclasses that define your client contract

The explicit authoring rules live in
[client-design-standard.md](/Users/user/projects/api-testing-framework/docs/client-design-standard.md).

## Standard Usage

Use a concrete client built in your project or in your tests, not `BaseClient`,
in normal test code.

```python
from http import HTTPStatus

from api_testing_framework import (
    ClientFactory,
    ClientConfig,
    BaseClient,
)


class OrdersClient(BaseClient):
    def get_order(self, order_id: str, headers=None):
        return self.get(f"orders/{order_id}", headers=headers)


client = ClientFactory.create(
    OrdersClient,
    config=ClientConfig(base_url="https://api.example.test"),
)
response = client.get_order("ORD-1", headers={"request-id": "req-100"})

assert response.is_successful
assert response.status_code == HTTPStatus.OK
print(response.body)
```

That is the normal workflow:

1. define a concrete client
2. create it through `ClientFactory`
3. call a semantic method
4. work with the returned `ApiResponse[T]`

## Custom Client Usage

Use `BaseClient` only as a parent class.

```python
from api_testing_framework import BaseClient, ClientConfig, ClientFactory


class OrdersClient(BaseClient):
    def get_order(self, order_id: str, headers=None):
        return self.get(f"orders/{order_id}")


config = ClientConfig(base_url="https://api.example.test")
client = ClientFactory.create(OrdersClient, config=config)
response = client.get_order("ORD-123", headers={"request-id": "req-200"})
print(response.status_code)
```

## Construction Model

### `ClientFactory.create(...)`

Primary entrypoint for building concrete clients.

- Always provide an explicit `ClientConfig`
- Keep demo clients and test mocks out of the runtime package

## Response Workflow

Every semantic client method returns `ApiResponse[TBody]`.

Available fields:

- `status_code`: numeric HTTP status
- `headers`: response headers
- `body`: parsed response body, typed when the client method declares a response model
- `text`: raw response text
- `url`: request URL
- `method`: request method
- `is_successful`: convenience success flag for 2xx responses

Typical usage:

```python
from api_testing_framework import BaseClient, ClientConfig, ClientFactory


class OrdersClient(BaseClient):
    def get_order(self, order_id: str):
        return self.get(f"orders/{order_id}")


client = ClientFactory.create(OrdersClient, config=ClientConfig(base_url="https://api.example.test"))
response = client.get_order("ORD-1")
result = response.body
```

Concrete client methods define the contract through:
- method name
- method parameters
- typed `response.body`

The client itself does not retain the last request or last response.

That means the response object is the full post-call interaction surface.

## Configuration

### `ClientConfig`

Main runtime configuration object.

- `base_url`: Required API root URL
- `base_path`: Optional shared path prefix applied to every request
- `timeout`: Request timeout in seconds
- `verify_ssl`: Enables or disables TLS verification
- `follow_redirects`: Controls automatic redirect handling
- `enable_logging`: Enables framework request and response logs
- `proxy`: Optional proxy URL
- `defaults`: Shared request defaults for headers, query params, and cookies
- `auth`: Shared authentication strategy
- `transport`: Optional transport override, mainly for infra testing

In normal project code, this should be the single source of runtime configuration.

Use `defaults.headers` for shared headers and pass one-off headers such as
`request-id` directly to the client method call.

### `RequestDefaults`

Shared request values applied to every request.

- `headers`: Default headers
- `query_params`: Default query parameters
- `cookies`: Default cookies

### `AuthConfig`

Shared authentication configuration.

- `AuthConfig.bearer(token)`
- `AuthConfig.basic(username, password)`

## Demo Client

The repository includes one demo/reference client in the test suite:

- [restful_booker_client.py](/Users/user/projects/api-testing-framework/tests/clients/restful_booker_client.py)
- [test_restful_booker_client.py](/Users/user/projects/api-testing-framework/tests/clients/test_restful_booker_client.py)

The demo client exists only to show:
- how to declare a concrete client on top of `BaseClient`
- how to model request and response contracts
- how a test creates and uses a client
- how callers interact with `response.is_successful` and typed `response.body`
- how shared default headers and per-call headers work together

It is not part of the framework runtime package.

## Repository Layout

- `src/api_testing_framework/core/`: transport, config, response, exceptions
- `src/api_testing_framework/factories/`: public client creation API
- `tests/infra/`: infrastructure coverage for config, factory, and response behavior
- `tests/clients/`: visible demo client and runnable client usage tests
- `docs/`: architecture and extension guidance

## Documentation

- `docs/architecture.md`
- `docs/client-design-standard.md`
- `docs/extending-the-framework.md`
