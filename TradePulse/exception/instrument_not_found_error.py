class InstrumentNotFoundError(Exception):
    def __init__(self, instrument_id):
        self.instrument_id = instrument_id
        super().__init__(
            f"Unknown instrument {instrument_id}"
        )