class Instrument:
    def __init__(self, instrument_id=0, symbol="",
                 company_name="", trading_status="Open"):
        self.instrument_id = instrument_id
        self.symbol = symbol
        self.company_name = company_name
        self.trading_status = trading_status

    @property
    def instrument_id(self):
        return self._instrument_id

    @instrument_id.setter
    def instrument_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid instrument ID")
        self._instrument_id = value

    @property
    def symbol(self):
        return self._symbol

    @symbol.setter
    def symbol(self, value):
        if not isinstance(value, str) or len(value.strip()) > 10:
            raise ValueError("Invalid symbol")
        self._symbol = value.strip().upper()

    @property
    def company_name(self):
        return self._company_name

    @company_name.setter
    def company_name(self, value):
        if not isinstance(value, str) or len(value) > 100:
            raise ValueError("Invalid company name")
        self._company_name = value.strip()

    @property
    def trading_status(self):
        return self._trading_status

    @trading_status.setter
    def trading_status(self, value):
        if value not in ("Open", "Suspended"):
            raise ValueError("Invalid trading status")
        self._trading_status = value

    def suspend(self):
        self.trading_status = "Suspended"

    def resume(self):
        self.trading_status = "Open"

    def __str__(self):
        return (
            f"{self.instrument_id} | {self.symbol} | "
            f"{self.company_name} | {self.trading_status}"
        )