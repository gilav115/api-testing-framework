import pytest

from api_testing_framework import BaseClient, ClientConfig, ClientFactory


class OrdersClient(BaseClient):
    def get_order(self, order_id: str):
        return self.get(f"orders/{order_id}")


def test_infra_factory_requires_explicit_config() -> None:
    with pytest.raises(TypeError):
        ClientFactory.create(OrdersClient)  # type: ignore[call-arg]


def test_infra_factory_builds_concrete_runtime_client() -> None:
    client = ClientFactory.create(
        OrdersClient,
        config=ClientConfig(base_url="https://api.example.test"),
    )

    assert client.base_url == "https://api.example.test"


def test_infra_factory_builds_custom_concrete_client() -> None:
    client = ClientFactory.create(
        OrdersClient,
        config=ClientConfig(base_url="https://api.example.test"),
    )

    assert client.path == "https://api.example.test"
