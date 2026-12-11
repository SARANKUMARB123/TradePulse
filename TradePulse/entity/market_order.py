from entity.order import Order


class MarketOrder(Order):
    def __init__(self, order_id=0, trader_id=0,
                 instrument_id=0, side="BUY",
                 quantity=1, remaining_quantity=None,
                 submitted_at=None, status="Open"):

        super().__init__(
            order_id, trader_id, instrument_id,
            side, None, quantity,
            remaining_quantity, submitted_at, status
        )

    @property
    def order_type(self):
        return "Market"

    def validate_price(self, value):
        if value is not None:
            raise ValueError("Market order cannot have a limit price")
        return None

    def can_match(self, other):
        return (
            self.is_compatible(other)
            and other.price is not None
        )

    def can_rest(self):
        return False