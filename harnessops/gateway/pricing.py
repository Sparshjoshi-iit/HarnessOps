"""Dated price table for cost accounting."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    effective: str
    input_per_mtok: float
    output_per_mtok: float


class PriceTable:
    def __init__(self, prices: dict[str, Price]) -> None:
        self._prices = dict(prices)

    def cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        price = self._prices[model]
        return (
            input_tokens / 1_000_000 * price.input_per_mtok
            + output_tokens / 1_000_000 * price.output_per_mtok
        )
