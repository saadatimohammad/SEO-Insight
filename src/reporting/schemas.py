"""Small, shared definitions for reporting; independent of SEO calculations."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Column:
    key: str
    title: str
    kind: str = 'text'  # text, url, percent, integer, decimal
    width: Optional[float] = None


@dataclass(frozen=True)
class Sheet:
    name: str
    columns: tuple[Column, ...]
