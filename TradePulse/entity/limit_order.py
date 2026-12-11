from decimal import Decimal
from entity.order import Order


class LimitOrder(Order):
    def __init__(self, order_id=0, trader_id=0,
                 instrument_id=0, side="BUY",
                 price=1, quantity=1,
                 remaining_quantity=None,
                 submitted_at=None, status="Open"):

        super().__init__(
            order_id, trader_id, instrument_id,
            side, price, quantity,
            remaining_quantity, submitted_at, status
        )

    @property
    def order_type(self):
        return "Limit"

    def validate_price(self, value):
        price = Decimal(str(value))

        if not price.is_finite() or price <= 0:
            raise ValueError("Limit price must be positive")

        price = price.quantize(Decimal("0.0001"))

        if price <= 0 or price > Decimal("99999999.9999"):
            raise ValueError("Invalid limit price")

        return price

    def can_match(self, other):
        if not self.is_compatible(other):
            return False

        if other.price is None:
            return True

        if self.side == "BUY":
            return self.price >= other.price

        return self.price <= other.price

    def can_rest(self):
        return True