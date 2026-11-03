"""Simulated broker adapter. This package has no network code and cannot reach a real account."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

LIVE_TRADING_ENABLED = False


class KillSwitchEngaged(RuntimeError):
    pass


@dataclass(frozen=True)
class OrderRequest:
    client_order_id: str
    instrument_id: str
    quantity: float


@dataclass(frozen=True)
class OrderResult:
    client_order_id: str
    status: str
    filled_quantity: float = 0.0
    price: float = 0.0


class BrokerAdapter(Protocol):
    def submit(self, order: OrderRequest) -> OrderResult: ...

    def positions(self) -> dict[str, float]: ...

    def cash(self) -> float: ...


class SimulatedBroker:
    """Fills at a given price. The same client order id never fills twice, also across restarts."""

    def __init__(self, cash: float, prices: dict[str, float], journal: Path | None = None) -> None:
        self._cash = cash
        self._prices = prices
        self._journal = journal
        self._positions: dict[str, float] = {}
        self._results: dict[str, OrderResult] = {}
        self._killed = False
        if journal is not None and journal.exists():
            for line in journal.read_text().splitlines():
                self._apply(OrderRequest(**json.loads(line)["order"]), OrderResult(**json.loads(line)["result"]))

    def _apply(self, order: OrderRequest, result: OrderResult) -> None:
        self._results[order.client_order_id] = result
        if result.status == "filled":
            self._cash -= result.filled_quantity * result.price
            self._positions[order.instrument_id] = self._positions.get(order.instrument_id, 0.0) + result.filled_quantity

    def _evaluate(self, order: OrderRequest) -> OrderResult:
        if order.instrument_id not in self._prices:
            return OrderResult(order.client_order_id, "rejected_unknown_instrument")
        held = self._positions.get(order.instrument_id, 0.0)
        if held + order.quantity < 0.0:
            return OrderResult(order.client_order_id, "rejected_short")
        price = self._prices[order.instrument_id]
        if order.quantity * price > self._cash:
            return OrderResult(order.client_order_id, "rejected_insufficient_cash")
        return OrderResult(order.client_order_id, "filled", order.quantity, price)

    def submit(self, order: OrderRequest) -> OrderResult:
        if self._killed:
            raise KillSwitchEngaged("kill switch is engaged, no orders are accepted")
        if order.client_order_id in self._results:
            return self._results[order.client_order_id]
        result = self._evaluate(order)
        self._apply(order, result)
        if self._journal is not None:
            with self._journal.open("a") as handle:
                handle.write(json.dumps({"order": asdict(order), "result": asdict(result)}) + "\n")
        return result

    def engage_kill_switch(self) -> None:
        self._killed = True

    def positions(self) -> dict[str, float]:
        return dict(self._positions)

    def cash(self) -> float:
        return self._cash

    def reconcile(self, expected: dict[str, float]) -> dict[str, float]:
        """Expected minus actual per instrument, leaving out those that match."""
        keys = set(expected) | set(self._positions)
        differences = {key: expected.get(key, 0.0) - self._positions.get(key, 0.0) for key in keys}
        return {key: value for key, value in differences.items() if value != 0.0}
