from __future__ import annotations

from api_testing_framework.core.config import ClientConfig
from api_testing_framework.core.types import ClientT


class ClientFactory:
    """Create fully configured concrete client instances."""

    @classmethod
    def create(
        cls,
        client_class: type[ClientT],
        *,
        config: ClientConfig,
    ) -> ClientT:
        """Create a concrete client instance.

        Parameters:
        - `client_class`: Concrete client type to instantiate
        - `config`: Explicit client configuration for the target runtime environment

        The factory stays intentionally small. It wires configuration into the
        requested client class and keeps environment presets and mocks out of
        the runtime package.
        """
        return client_class(config=config)
