import math
from dataclasses import dataclass
from typing import Any


@dataclass
class Pagina:
    items: list[Any]
    total: int
    pagina: int
    limite: int

    @property
    def total_paginas(self) -> int:
        return math.ceil(self.total / self.limite) if self.total else 0
