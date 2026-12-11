class TradingHaltedError(Exception):
    def __init__(self, instrument_id):
        self.instrument_id = instrument_id
        super().__init__(
            f"Trading halted for instrument {instrument_id}"
        )