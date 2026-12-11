import unittest
from time import perf_counter, sleep

from entity import Trader, Instrument, LimitOrder
from dao.trade_pulse_service_impl import TradePulseServiceImpl
from dao.pipeline import Pipeline


class TestLatency(unittest.TestCase):

    def test_order_processing_latency(self):

        traders = [
            Trader(1, "Test", "Trader", 1000000)
        ]

        instruments = [
            Instrument(i, f"S{i}", f"Company {i}")
            for i in range(1, 21)
        ]

        service = TradePulseServiceImpl(
            traders, instruments
        )

        pipeline = Pipeline(service)

        total_orders = 2000
        target_rate = 1000

        start = perf_counter()

        try:

            for i in range(total_orders):

                target_time = start + i / target_rate

                delay = target_time - perf_counter()

                if delay > 0:
                    sleep(delay)

                order = LimitOrder(
                    0,
                    1,
                    (i // 2) % 20 + 1,
                    "BUY" if i % 2 == 0 else "SELL",
                    100,
                    10
                )

                pipeline.submit(order)

            submission_time = perf_counter() - start

        finally:

            pipeline.close()

        elapsed = perf_counter() - start

        self.assertEqual(len(pipeline.errors), 0)

        self.assertEqual(
            len(pipeline.results), total_orders
        )

        latencies = [
            result[2] for result in pipeline.results
        ]

        maximum = max(latencies)
        average = sum(latencies) / len(latencies)

        print("\n--- PERFORMANCE REPORT ---")

        print("Total orders:", total_orders)

        print("Instruments:", len(instruments))

        print(
            f"Submission rate: "
            f"{total_orders / submission_time:.2f} orders/sec"
        )

        print(
            f"Throughput: "
            f"{total_orders / elapsed:.2f} orders/sec"
        )

        print(f"Average latency: {average:.3f} ms")

        print(f"Maximum latency: {maximum:.3f} ms")

        print(f"Execution time: {elapsed:.3f} seconds")

        print("Errors:", len(pipeline.errors))

        self.assertLess(
            maximum,
            200,
            "Order processing exceeded 200 ms"
        )


if __name__ == "__main__":
    unittest.main()