import unittest

from unittest.mock import MagicMock

from entity import Trader, Instrument, LimitOrder

from dao.trade_pulse_service_impl import (
    TradePulseServiceImpl
)

from exception import (
    InstrumentNotFoundError,
    TradingHaltedError
)


class TestService(unittest.TestCase):

    def setUp(self):

        self.service = TradePulseServiceImpl(
            [Trader(1), Trader(2)],
            [Instrument(1)]
        )

    def test_unknown_instrument(self):

        with self.assertRaisesRegex(
            InstrumentNotFoundError, "999"
        ):

            self.service.submit_order(
                LimitOrder(0, 1, 999)
            )

    def test_halted(self):

        self.service.suspend_trading(1, "Test")

        with self.assertRaisesRegex(
            TradingHaltedError, "1"
        ):

            self.service.submit_order(
                LimitOrder(0, 1, 1)
            )

    def test_resume(self):

        self.service.suspend_trading(1, "Test")
        self.service.resume_trading(1)

        self.assertEqual(
            self.service.submit_order(
                LimitOrder(0, 1, 1)
            ),
            []
        )

    def test_cancel(self):

        order = LimitOrder(0, 1, 1)

        self.service.submit_order(order)

        self.assertTrue(
            self.service.cancel_order(order.order_id)
        )

        self.assertEqual(
            order.status, "Cancelled"
        )

    def test_modify(self):

        order = LimitOrder(0, 1, 1)

        self.service.submit_order(order)

        new, _ = self.service.modify_order(
            order.order_id, 100, 10
        )

        self.assertEqual(
            order.status, "Cancelled"
        )

        self.assertEqual(new.quantity, 10)

    def test_history(self):

        self.service.submit_order(
            LimitOrder(0, 1, 1, "SELL", 100, 10)
        )

        self.service.submit_order(
            LimitOrder(0, 2, 1, "BUY", 105, 10)
        )

        self.assertEqual(
            len(self.service.get_trade_history(1)),
            1
        )

    def test_mock_repository_cancel(self):

        repository = MagicMock()

        repository.load_data.return_value = (
            [Trader(1)],
            [Instrument(1)],
            [],
            []
        )

        repository.insert_order.return_value = 100

        service = TradePulseServiceImpl(
            repository=repository
        )

        order = LimitOrder(0, 1, 1)

        service.submit_order(order)

        repository.update_order.reset_mock()

        self.assertTrue(
            service.cancel_order(100)
        )

        repository.update_order.assert_called_once()

        self.assertEqual(
            order.status, "Cancelled"
        )


if __name__ == "__main__":

    unittest.main()