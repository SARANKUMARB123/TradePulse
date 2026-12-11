from abc import ABC, abstractmethod


class ITradePulseService(ABC):

    @abstractmethod
    def submit_order(self, order):
        pass

    @abstractmethod
    def cancel_order(self, order_id):
        pass

    @abstractmethod
    def modify_order(
        self, order_id, new_price, new_quantity
    ):
        pass

    @abstractmethod
    def match_orders(self, instrument_id):
        pass

    @abstractmethod
    def get_order_book_snapshot(self, instrument_id):
        pass

    @abstractmethod
    def suspend_trading(self, instrument_id, reason):
        pass

    @abstractmethod
    def resume_trading(self, instrument_id):
        pass

    @abstractmethod
    def get_trade_history(
        self, instrument_id, since=None
    ):
        pass