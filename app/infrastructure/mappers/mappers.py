"""Conversión entre entidades de dominio y modelos ORM."""
from dataclasses import fields
from enum import Enum


def to_domain(entity_cls, model):
    """Modelo ORM -> entidad de dominio."""
    return entity_cls(**{f.name: getattr(model, f.name) for f in fields(entity_cls)})


def to_values(entity) -> dict:
    """Entidad de dominio -> dict de columnas (los Enum se guardan como texto)."""
    valores = {}
    for f in fields(entity):
        v = getattr(entity, f.name)
        valores[f.name] = v.value if isinstance(v, Enum) else v
    return valores


def to_model(model_cls, entity):
    """Entidad de dominio -> modelo ORM nuevo (sin id: lo asigna la BD)."""
    valores = to_values(entity)
    if valores.get("id") is None:
        valores.pop("id", None)
    return model_cls(**valores)
