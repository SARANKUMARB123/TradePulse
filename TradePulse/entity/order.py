from abc import ABC, abstractmethod
from datetime import datetime, timezone
from decimal import Decimal


class Order(ABC):
    def __init__(self, order_id=0, trader_id=0,
                 instrument_id=0, side="BUY",
                 price=None, quantity=1,
                 remaining_quantity=None,
                 submitted_at=None, status="Open"):

        self.order_id = order_id
        self.trader_id = trader_id
        self.instrument_id = instrument_id
        self.side = side
        self.price = price
        self.quantity = quantity

        self.remaining_quantity = (
            quantity if remaining_quantity is None
            else remaining_quantity
        )

        self.submitted_at = (
            submitted_at or datetime.now(timezone.utc)
        )
        self.status = status

    @property
    def order_id(self):
        return self._order_id

    @order_id.setter
    def order_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid order ID")
        self._order_id = value

    @property
    def trader_id(self):
        return self._trader_id

    @trader_id.setter
    def trader_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid trader ID")
        self._trader_id = value

    @property
    def instrument_id(self):
        return self._instrument_id

    @instrument_id.setter
    def instrument_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid instrument ID")
        self._instrument_id = value

    @property
    def side(self):
        return self._side

    @side.setter
    def side(self, value):
        value = str(value).upper()
        if value not in ("BUY", "SELL"):
            raise ValueError("Invalid order side")
        self._side = value

    @property
    @abstractmethod
    def order_type(self):
        pass

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = self.validate_price(value)

    @abstractmethod
    def validate_price(self, value):
        pass

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if type(value) is not int or value <= 0:
            raise ValueError("Quantity must be positive")

        if hasattr(self, "_remaining_quantity"):
            if value != self._quantity:
                raise ValueError("Replace the order to change quantity")

        self._quantity = value

    @property
    def remaining_quantity(self):
        return self._remaining_quantity

    @remaining_quantity.setter
    def remaining_quantity(self, value):
        if type(value) is not int:
            raise ValueError("Remaining quantity must be an integer")

        if not 0 <= value <= self.quantity:
            raise ValueError("Invalid remaining quantity")

        self._remaining_quantity = value

        if hasattr(self, "_status") and self._status != "Cancelled":
            if value == 0:
                self._status = "Filled"
            elif value == self.quantity:
                self._status = "Open"
            else:
                self._status = "PartiallyFilled"

    @property
    def submitted_at(self):
        return self._submitted_at

    @submitted_at.setter
    def submitted_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Invalid submission time")

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        self._submitted_at = value.astimezone(timezone.utc)

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        remaining = self.remaining_quantity

        valid = (
            (value == "Open" and remaining == self.quantity)
            or (value == "PartiallyFilled"
                and 0 < remaining < self.quantity)
            or (value == "Filled" and remaining == 0)
            or (value == "Cancelled" and remaining > 0)
        )

        if not valid:
            raise ValueError("Invalid order status")

        self._status = value

    @property
    def is_active(self):
        return self.status in ("Open", "PartiallyFilled")

    def is_compatible(self, other):
        return (
            self.is_active
            and other.is_active
            and self.instrument_id == other.instrument_id
            and self.side != other.side
        )

    @abstractmethod
    def can_match(self, other):
        pass

    @abstractmethod
    def can_rest(self):
        pass

    def fill(self, quantity):
        if not self.is_active:
            raise ValueError("Order is not active")

        if type(quantity) is not int or not (
            0 < quantity <= self.remaining_quantity
        ):
            raise ValueError("Invalid fill quantity")

        self.remaining_quantity -= quantity

    def cancel(self):
        if not self.is_active:
            return False

        self.status = "Cancelled"
        return True

    def __str__(self):
        return (
            f"Order {self.order_id} | {self.order_type} | "
            f"{self.side} | Price: {self.price} | "
            f"Remaining: {self.remaining_quantity}/"
            f"{self.quantity} | {self.status}"
        )