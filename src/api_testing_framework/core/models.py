from __future__ import annotations

from dataclasses import MISSING, fields, is_dataclass
from types import NoneType, UnionType
from typing import Any, TypeVar, Union, get_args, get_origin, get_type_hints

ModelT = TypeVar("ModelT")


def parse_payload(model_type: type[ModelT] | Any, payload: Any) -> ModelT:
    """Parse raw payloads into declared response model types."""
    origin = get_origin(model_type)
    args = get_args(model_type)

    if model_type in {Any, object}:
        return payload

    if origin is list:
        if not isinstance(payload, list):
            raise TypeError("ApiResponse body must be a list for the declared response model.")
        item_type = args[0] if args else Any
        return [parse_payload(item_type, item) for item in payload]

    if origin is dict:
        if not isinstance(payload, dict):
            raise TypeError(
                "ApiResponse body must be a dictionary for the declared response model.",
            )
        key_type = args[0] if len(args) > 0 else Any
        value_type = args[1] if len(args) > 1 else Any
        return {
            parse_payload(key_type, key): parse_payload(value_type, value)
            for key, value in payload.items()
        }

    if origin in {UnionType, Union}:
        non_none_types = [arg for arg in args if arg is not NoneType]
        if payload is None and len(non_none_types) != len(args):
            return None
        for candidate in non_none_types:
            try:
                return parse_payload(candidate, payload)
            except (TypeError, ValueError):
                continue
        raise TypeError(f"Could not parse payload into any supported type for {model_type}.")

    if is_dataclass(model_type):
        return build_model(model_type, payload)

    return payload


def build_model(model_type: type[ModelT], payload: Any) -> ModelT:
    """Build a dataclass model from a dictionary payload.

    Dataclass fields may declare `metadata={"alias": "wire_name"}` to map
    external API names to Python-friendly attribute names.
    """
    if not is_dataclass(model_type):
        raise TypeError(f"{model_type.__name__} must be a dataclass type.")
    if not isinstance(payload, dict):
        raise TypeError("ApiResponse body must be a dictionary to build a model.")

    type_hints = get_type_hints(model_type)
    values: dict[str, Any] = {}
    for field in fields(model_type):
        payload_key = field.metadata.get("alias", field.name)
        if payload_key not in payload:
            if field.default is not MISSING:
                values[field.name] = field.default
                continue
            if field.default_factory is not MISSING:  # type: ignore[attr-defined]
                values[field.name] = field.default_factory()
                continue
            raise ValueError(f"Missing required field '{field.name}' for {model_type.__name__}.")
        value = payload[payload_key]
        field_type = type_hints.get(field.name, field.type)
        values[field.name] = parse_payload(field_type, value)
    return model_type(**values)
