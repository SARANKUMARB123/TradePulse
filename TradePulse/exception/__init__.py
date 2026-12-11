from .instrument_not_found_error import InstrumentNotFoundError
from .trading_halted_error import TradingHaltedError


class DatabaseError(Exception):
    pass