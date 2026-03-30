from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar

if TYPE_CHECKING:
    from api_testing_framework.core.base_client import BaseClient

ClientT = TypeVar("ClientT", bound="BaseClient")
