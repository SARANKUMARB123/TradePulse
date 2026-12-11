from decimal import Decimal


class PriceLevel:
    def __init__(self, level_id=0, instrument_id=0,
                 side="BUY", price=1, total_quantity=1):

        self.level_id = level_id
        self.instrument_id = instrument_id
        self.side = side
        self.price = price
        self.total_quantity = total_quantity

    @property
    def level_id(self):
        return self._level_id

    @level_id.setter
    def level_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid level ID")
        self._level_id = value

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
            raise ValueError("Invalid side")

        self._side = value

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        value = Decimal(str(value))

        if not value.is_finite() or value <= 0:
            raise ValueError("Invalid price level")

        self._price = value.quantize(Decimal("0.0001"))

    @property
    def total_quantity(self):
        return self._total_quantity

    @total_quantity.setter
    def total_quantity(self, value):
        if type(value) is not int or value <= 0:
            raise ValueError("Total quantity must be positive")

        self._total_quantity = value

    def __str__(self):
        return (
            f"{self.side} | Price: {self.price:.2f} | "
            f"Total quantity: {self.total_quantity}"
        )