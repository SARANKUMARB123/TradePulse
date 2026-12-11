import unittest
from decimal import Decimal

from entity import (
    Trader,
    Instrument,
    Order,
    LimitOrder,
    MarketOrder,
    Trade,
    PriceLevel
)


class TestEntities(unittest.TestCase):

    def test_default_trader(self):
        self.assertEqual(Trader().trader_id, 0)

    def test_trader_balance(self):
        trader = Trader(1, "Arun", "Kumar", 500)
        self.assertEqual(
            trader.account_balance,
            Decimal("500.00")
        )

    def test_negative_balance(self):
        with self.assertRaisesRegex(
            ValueError, "Invalid account balance"
        ):
            Trader(account_balance=-100)

    def test_instrument_symbol(self):
        instrument = Instrument(symbol="tcs")
        self.assertEqual(instrument.symbol, "TCS")

    def test_suspend_instrument(self):
        instrument = Instrument()
        instrument.suspend()
        self.assertEqual(
            instrument.trading_status, "Suspended"
        )

    def test_resume_instrument(self):
        instrument = Instrument()
        instrument.suspend()
        instrument.resume()
        self.assertEqual(
            instrument.trading_status, "Open"
        )

    def test_abstract_order(self):
        with self.assertRaises(TypeError):
            Order()

    def test_invalid_quantity(self):
        for quantity in (0, -1, -100, 1.5, True):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    LimitOrder(quantity=quantity)

    def test_invalid_price(self):
        with self.assertRaises(ValueError):
            LimitOrder(price=-100)

    def test_invalid_side(self):
        with self.assertRaises(ValueError):
            LimitOrder(side="HOLD")

    def test_market_order_price(self):
        self.assertIsNone(MarketOrder().price)

    def test_partial_fill(self):
        order = LimitOrder(quantity=100)
        order.fill(40)

        self.assertEqual(order.remaining_quantity, 60)
        self.assertEqual(order.status, "PartiallyFilled")

    def test_complete_fill(self):
        order = LimitOrder(quantity=100)
        order.fill(100)

        self.assertEqual(order.remaining_quantity, 0)
        self.assertEqual(order.status, "Filled")

    def test_overfill(self):
        order = LimitOrder(quantity=10)

        with self.assertRaises(ValueError):
            order.fill(20)

    def test_trade_value(self):
        trade = Trade(price=100, quantity=10)
        self.assertEqual(trade.total_value, Decimal("1000"))

    def test_price_level(self):
        level = PriceLevel(
            price=100, total_quantity=50
        )
        self.assertEqual(level.total_quantity, 50)


if __name__ == "__main__":
    unittest.main()