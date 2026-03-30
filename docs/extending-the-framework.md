# Extending The Framework

## Create a Project Client

Subclass `BaseClient` and add methods that describe the target API in business terms.

```python
from api_testing_framework import BaseClient


class OrdersClient(BaseClient):
    def get_order(self, order_id: str):
        return self.get(f"orders/{order_id}")
```

That is the basic extension pattern:
- inherit from `BaseClient`
- expose semantic methods
- return `ApiResponse[T]`
- keep assertions outside the client

In other words:
- the framework owns transport and response handling
- your client owns API-specific behavior and contracts

## Configure Construction

Use `ClientFactory.create(...)` with explicit `ClientConfig`.

```python
from api_testing_framework import ClientConfig, ClientFactory, RequestDefaults

client = ClientFactory.create(
    OrdersClient,
    config=ClientConfig(
        base_url="https://api.example.test",
        defaults=RequestDefaults(headers={"Accept": "application/json"}),
    ),
)
```

## Constructor Expectations

`BaseClient` expects a full `ClientConfig`.

This keeps the runtime API narrower and makes configuration easier to document and review.

Advanced `httpx.Client` injection is still supported, but only as an escape hatch.

## Testing Guidance

- Keep client behavior functional
- Assert in pytest tests only
- Use `HTTPStatus` constants
- Keep demo clients and mocks in `tests/`, not in `src/`
- Prefer `tests/clients/` for visible instructional examples
- Use snake_case names in Python request/response models
- Map API wire names inside the client or response model metadata

The visible repo example is the client under `tests/clients/`. That is the
reference shape teams should copy into their own project.

For explicit client authoring rules, see `docs/client-design-standard.md`.
