# Client Design Standard

Use this standard when building project-specific clients on top of the framework.

## Responsibilities

The framework owns:
- request execution
- config merging
- auth/default header application
- response wrapping and parsing

Your client owns:
- semantic method names
- request models
- response models
- API-specific paths and payload shapes

## Method Design

Use direct arguments for simple reads:

```python
def get_order(self, order_id: str, headers=None):
    return self.get(f"orders/{order_id}", headers=headers, response_model=OrderResponse)
```

Use request dataclasses for more complex writes:

```python
def create_order(self, request: CreateOrderRequest, headers=None):
    return self.post("orders", json=..., headers=headers, response_model=CreateOrderResponse)
```

## Model Naming

Use snake_case for Python attributes.

If the API uses different wire names, map them in dataclass metadata:

```python
first_name: str = field(metadata={"alias": "firstname"})
```

Keep wire-format names out of test assertions and caller-facing code.

## Headers and Auth

Put shared headers in `ClientConfig.defaults.headers`.

Pass one-off headers such as `request-id` directly to the client method call.

Use `AuthConfig` when auth is shared for the entire client. Keep request-specific
auth or cookies inside the concrete client method.
