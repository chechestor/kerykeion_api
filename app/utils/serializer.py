"""Utilities for serializing kerykeion objects to JSON-friendly dicts.
These functions should be extended to map real kerykeion model objects into API payloads.
"""
def to_dict(obj):
    # naive fallback
    try:
        return obj.to_dict()
    except Exception:
        return str(obj)
