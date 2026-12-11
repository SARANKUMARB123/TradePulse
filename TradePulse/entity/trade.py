from decimal import Decimal
from datetime import datetime, timezone


class Trade:
    def __init__(self, trade_id=0, buy_order_id=0,
                 sell_order_id=0, instrument_id=0,
                 price=1, quantity=1, executed_at=None):

        self.trade_id = trade_id
        self.buy_order_id = buy_order_id
        self.sell_order_id = sell_order_id
        self.instrument_id = instrument_id
        self.price = price
        self.quantity = quantity
        self.executed_at = (
            executed_at or datetime.now(timezone.utc)
        )

    @property
    def trade_id(self):
        return self._trade_id

    @trade_id.setter
    def trade_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid trade ID")
        self._trade_id = value

    @property
    def buy_order_id(self):
        return self._buy_order_id

    @buy_order_id.setter
    def buy_order_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid buy order ID")

        if value and value == getattr(self, "_sell_order_id", 0):
            raise ValueError("Buy and sell orders must differ")

        self._buy_order_id = value

    @property
    def sell_order_id(self):
        return self._sell_order_id

    @sell_order_id.setter
    def sell_order_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid sell order ID")

        if value and value == self.buy_order_id:
            raise ValueError("Buy and sell orders must differ")

        self._sell_order_id = value

    @property
    def instrument_id(self):
        return self._instrument_id

    @instrument_id.setter
    def instrument_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid instrument ID")
        self._instrument_id = value

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        value = Decimal(str(value))

        if not value.is_finite() or value <= 0:
            raise ValueError("Trade price must be positive")

        self._price = value.quantize(Decimal("0.0001"))

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if type(value) is not int or value <= 0:
            raise ValueError("Trade quantity must be positive")
        self._quantity = value

    @property
    def executed_at(self):
        return self._executed_at

    @executed_at.setter
    def executed_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Invalid execution time")

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        self._executed_at = value.astimezone(timezone.utc)

    @property
    def total_value(self):
        return self.price * self.quantity

    def __str__(self):
        return (
            f"Trade {self.trade_id} | "
            f"BUY #{self.buy_order_id} | "
            f"SELL #{self.sell_order_id} | "
            f"Price: {self.price:.2f} | "
            f"Quantity: {self.quantity} | "
            f"Value: {self.total_value:.2f}"
        )