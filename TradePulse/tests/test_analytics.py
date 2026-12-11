import unittest

from datetime import timedelta

from entity import Instrument, Trade, LimitOrder

from dao.analytics import (
    get_orders_by_status,
    get_order_count_by_side,
    get_illiquid_instruments,
    get_top_volume_instruments
)


class TestAnalytics(unittest.TestCase):

    def test_empty(self):

        self.assertEqual(
            get_orders_by_status([], "Open"),
            []
        )

        self.assertEqual(
            get_order_count_by_side([]),
            {}
        )

        self.assertEqual(
            get_top_volume_instruments([], [], 5),
            []
        )

    def test_filter(self):

        orders = [
            LimitOrder(),
            LimitOrder()
        ]

        orders[0].cancel()

        self.assertEqual(
            len(get_orders_by_status(
                orders, "Cancelled"
            )),
            1
        )

    def test_count(self):

        orders = [
            LimitOrder(side="BUY"),
            LimitOrder(side="SELL"),
            LimitOrder(side="BUY")
        ]

        self.assertEqual(
            get_order_count_by_side(orders),
            {"BUY": 2, "SELL": 1}
        )

    def test_illiquid(self):

        result = get_illiquid_instruments(
            [Instrument(1)],
            {},
            timedelta(minutes=5)
        )

        self.assertEqual(len(result), 1)

    def test_volume_ties(self):

        instruments = [
            Instrument(2),
            Instrument(1)
        ]

        trades = [
            Trade(instrument_id=1, quantity=10),
            Trade(instrument_id=2, quantity=10)
        ]

        result = get_top_volume_instruments(
            instruments, trades, 2
        )

        self.assertEqual(
            [v.instrument_id for v in result],
            [1, 2]
        )


if __name__ == "__main__":

    unittest.main()