from collections import defaultdict
from itertools import count

from entity.trade import Trade
from entity.price_level import PriceLevel


class OrderBook:
    def __init__(self, instrument_id):
        self.instrument_id = instrument_id
        self.buy_orders = []
        self.sell_orders = []
        self.trades = []
        self._trade_ids = count(1)
        self._order_ids = set()

    def _sort_orders(self):
        self.buy_orders.sort(
            key=lambda order: (
                -order.price,
                order.submitted_at
            )
        )

        self.sell_orders.sort(
            key=lambda order: (
                order.price,
                order.submitted_at
            )
        )

    def submit(self, order):
        if order.instrument_id != self.instrument_id:
            raise ValueError("Incorrect instrument")

        if not order.is_active:
            raise ValueError("Order is not active")

        if order.order_id <= 0 or order.trader_id <= 0:
            raise ValueError("Invalid order or trader ID")

        if order.order_id in self._order_ids:
            raise ValueError("Duplicate order ID")

        self._order_ids.add(order.order_id)

        self._sort_orders()
        executed_trades = []

        opposite_orders = (
            self.sell_orders if order.side == "BUY"
            else self.buy_orders
        )

        while order.remaining_quantity > 0 and opposite_orders:
            resting_order = opposite_orders[0]

            if not resting_order.is_active:
                opposite_orders.pop(0)
                continue

            if not order.can_match(resting_order):
                break

            quantity = min(
                order.remaining_quantity,
                resting_order.remaining_quantity
            )

            price = resting_order.price

            buy_order = (
                order if order.side == "BUY"
                else resting_order
            )

            sell_order = (
                order if order.side == "SELL"
                else resting_order
            )

            trade = Trade(
                trade_id=next(self._trade_ids),
                buy_order_id=buy_order.order_id,
                sell_order_id=sell_order.order_id,
                instrument_id=self.instrument_id,
                price=price,
                quantity=quantity
            )

            order.fill(quantity)
            resting_order.fill(quantity)

            self.trades.append(trade)
            executed_trades.append(trade)

            if resting_order.remaining_quantity == 0:
                opposite_orders.pop(0)

        if order.remaining_quantity > 0:
            if order.can_rest():
                if order.side == "BUY":
                    self.buy_orders.append(order)
                else:
                    self.sell_orders.append(order)

                self._sort_orders()
            else:
                order.cancel()

        return executed_trades

    def cancel(self, order_id):
        for orders in (self.buy_orders, self.sell_orders):
            for order in orders:
                if order.order_id == order_id:
                    order.cancel()
                    orders.remove(order)
                    return True

        return False

    def get_price_levels(self):
        levels = defaultdict(int)

        for order in self.buy_orders + self.sell_orders:
            if order.is_active:
                key = (order.side, order.price)
                levels[key] += order.remaining_quantity

        return [
            PriceLevel(
                level_id=index,
                instrument_id=self.instrument_id,
                side=side,
                price=price,
                total_quantity=quantity
            )
            for index, ((side, price), quantity)
            in enumerate(levels.items(), start=1)
        ]

    def get_snapshot(self):
        self._sort_orders()

        best_bid = (
            self.buy_orders[0].price
            if self.buy_orders else None
        )

        best_ask = (
            self.sell_orders[0].price
            if self.sell_orders else None
        )

        spread = (
            best_ask - best_bid
            if best_bid is not None and best_ask is not None
            else None
        )

        return {
            "instrument_id": self.instrument_id,
            "best_bid": best_bid,
            "best_ask": best_ask,
            "spread": spread,
            "price_levels": self.get_price_levels()
        }