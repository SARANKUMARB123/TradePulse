from decimal import Decimal


class Trader:
    def __init__(self, trader_id=0, first_name="",
                 last_name="", account_balance=0):
        self.trader_id = trader_id
        self.first_name = first_name
        self.last_name = last_name
        self.account_balance = account_balance

    @property
    def trader_id(self):
        return self._trader_id

    @trader_id.setter
    def trader_id(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Invalid trader ID")
        self._trader_id = value

    @property
    def first_name(self):
        return self._first_name

    @first_name.setter
    def first_name(self, value):
        if not isinstance(value, str) or len(value) > 50:
            raise ValueError("Invalid first name")
        self._first_name = value.strip()

    @property
    def last_name(self):
        return self._last_name

    @last_name.setter
    def last_name(self, value):
        if not isinstance(value, str) or len(value) > 50:
            raise ValueError("Invalid last name")
        self._last_name = value.strip()

    @property
    def account_balance(self):
        return self._account_balance

    @account_balance.setter
    def account_balance(self, value):
        value = Decimal(str(value))
        if not value.is_finite() or value < 0:
            raise ValueError("Invalid account balance")
        self._account_balance = value.quantize(Decimal("0.01"))

    def __str__(self):
        return (
            f"Trader {self.trader_id}: "
            f"{self.first_name} {self.last_name}, "
            f"Balance: {self.account_balance:.2f}"
        )