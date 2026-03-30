# Architecture

## Overview

This repository is designed as a framework core for REST API testing projects.

- `core/` contains the reusable HTTP client implementation
- `factories/` contains the public runtime creation entrypoint
- `tests/` demonstrates pytest patterns built on top of the library

The package code is intentionally focused:
- `BaseClient` handles request execution
- `ClientConfig` defines runtime behavior
- `ApiResponse[T]` wraps parsed responses
- `ClientFactory` creates concrete clients

## Design Rules

- Runtime client code is functional only
- Assertion logic belongs in tests
- Client methods should be semantic and domain-oriented
- Factory usage should be simple and explicit
- `BaseClient` is a parent class, not the default end-user client
- demo clients belong in tests, not in the runtime package

Framework responsibility:
- execute requests
- apply configuration defaults
- merge auth and headers
- wrap and parse responses

User responsibility:
- define concrete clients
- define request/response contracts
- write the tests that use those clients

## Runtime Flow

1. `ClientFactory.create(...)` builds a configured concrete client
2. A client method prepares the request details
3. `BaseClient` executes the request and returns `ApiResponse[T]`
4. Tests assert on `status_code`, `body`, headers, or side effects

Because the client does not retain request or response state, every call is
independent and the returned response object is the only thing callers need to
work with after execution.

## Construction Guidance

### Custom clients

Custom clients require explicit configuration:

```python
config = ClientConfig(base_url="https://api.example.test")
client = ClientFactory.create(OrdersClient, config=config)
```

### Demo clients

Demo clients are test-support code and should not leak into the runtime package.

The standard repo shape is:
- framework code in `src/`
- instructional client code in `tests/clients/`
- infrastructure coverage in `tests/infra/`

For concrete client authoring rules, see `docs/client-design-standard.md`.
