import unittest

from concurrent.futures import ThreadPoolExecutor

from entity import Trader, Instrument, LimitOrder

from dao.trade_pulse_service_impl import (
    TradePulseServiceImpl
)

from dao.pipeline import Pipeline


class TestConcurrency(unittest.TestCase):

    def test_no_oversell(self):

        service = TradePulseServiceImpl(
            [Trader(1), Trader(2)],
            [Instrument(1)]
        )

        sell = LimitOrder(
            0, 1, 1, "SELL", 100, 50
        )

        service.submit_order(sell)

        def buy(_):

            return service.submit_order(
                LimitOrder(
                    0, 2, 1, "BUY", 100, 1
                )
            )

        with ThreadPoolExecutor(
            max_workers=8
        ) as pool:

            list(pool.map(buy, range(100)))

        trades = service.get_trade_history(1)

        self.assertEqual(
            sum(t.quantity for t in trades),
            50
        )

        self.assertEqual(
            sell.remaining_quantity, 0
        )

        self.assertEqual(
            service.expire_day_orders(),
            50
        )

    def test_pipeline_notifications(self):

        service = TradePulseServiceImpl(
            [Trader(1), Trader(2)],
            [Instrument(1)]
        )

        pipeline = Pipeline(service)

        try:

            pipeline.submit(
                LimitOrder(
                    0, 1, 1, "SELL", 100, 10
                )
            )

            pipeline.submit(
                LimitOrder(
                    0, 2, 1, "BUY", 100, 10
                )
            )

        finally:

            pipeline.close()

        self.assertFalse(pipeline.errors)

        self.assertEqual(
            len(service.notifications), 2
        )

        self.assertEqual(
            len(pipeline.results), 2
        )


if __name__ == "__main__":

    unittest.main()