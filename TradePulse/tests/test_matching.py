import unittest
from decimal import Decimal

from entity import LimitOrder, MarketOrder
from dao.order_book import OrderBook


class TestMatching(unittest.TestCase):

    def setUp(self):
        self.book = OrderBook(1)

    def test_crossing_orders(self):
        sell = LimitOrder(1, 1, 1, "SELL", 100, 10)
        buy = LimitOrder(2, 2, 1, "BUY", 110, 10)

        self.book.submit(sell)
        trades = self.book.submit(buy)

        self.assertEqual(len(trades), 1)
        self.assertEqual(trades[0].price, Decimal("100"))
        self.assertEqual(trades[0].quantity, 10)

    def test_non_crossing_orders(self):
        sell = LimitOrder(1, 1, 1, "SELL", 110, 10)
        buy = LimitOrder(2, 2, 1, "BUY", 100, 10)

        self.book.submit(sell)
        trades = self.book.submit(buy)

        self.assertEqual(len(trades), 0)
        self.assertEqual(buy.status, "Open")
        self.assertEqual(sell.status, "Open")

    def test_partial_matching(self):
        sell = LimitOrder(1, 1, 1, "SELL", 100, 10)
        buy = LimitOrder(2, 2, 1, "BUY", 100, 20)

        self.book.submit(sell)
        self.book.submit(buy)

        self.assertEqual(buy.remaining_quantity, 10)
        self.assertEqual(buy.status, "PartiallyFilled")
        self.assertEqual(sell.status, "Filled")

    def test_fifo(self):
        first = LimitOrder(1, 1, 1, "SELL", 100, 10)
        second = LimitOrder(2, 2, 1, "SELL", 100, 10)

        self.book.submit(first)
        self.book.submit(second)

        buy = MarketOrder(3, 3, 1, "BUY", 10)
        trades = self.book.submit(buy)

        self.assertEqual(trades[0].sell_order_id, 1)
        self.assertEqual(first.status, "Filled")
        self.assertEqual(second.status, "Open")

    def test_best_price_priority(self):
        self.book.submit(
            LimitOrder(1, 1, 1, "SELL", 110, 10)
        )

        self.book.submit(
            LimitOrder(2, 2, 1, "SELL", 100, 10)
        )

        trades = self.book.submit(
            MarketOrder(3, 3, 1, "BUY", 10)
        )

        self.assertEqual(trades[0].sell_order_id, 2)

    def test_market_order_without_liquidity(self):
        order = MarketOrder(1, 1, 1, "BUY", 10)

        trades = self.book.submit(order)

        self.assertEqual(len(trades), 0)
        self.assertEqual(order.status, "Cancelled")
        self.assertEqual(len(self.book.buy_orders), 0)

    def test_cancel_order(self):
        order = LimitOrder(1, 1, 1, "BUY", 100, 10)

        self.book.submit(order)

        self.assertTrue(self.book.cancel(1))
        self.assertEqual(order.status, "Cancelled")
        self.assertFalse(self.book.cancel(1))

    def test_price_levels(self):
        self.book.submit(
            LimitOrder(1, 1, 1, "BUY", 100, 10)
        )

        self.book.submit(
            LimitOrder(2, 2, 1, "BUY", 100, 20)
        )

        levels = self.book.get_price_levels()

        self.assertEqual(len(levels), 1)
        self.assertEqual(levels[0].total_quantity, 30)

    def test_empty_snapshot(self):
        snapshot = self.book.get_snapshot()

        self.assertIsNone(snapshot["best_bid"])
        self.assertIsNone(snapshot["best_ask"])

    def test_duplicate_order(self):
        order = LimitOrder(1, 1, 1, "BUY", 100, 10)

        self.book.submit(order)

        with self.assertRaises(ValueError):
            self.book.submit(order)


if __name__ == "__main__":
    unittest.main()