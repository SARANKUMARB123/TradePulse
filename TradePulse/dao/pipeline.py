from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from threading import Lock, Timer
from datetime import datetime, timezone


class Pipeline:

    def __init__(
        self, service, workers=4, capacity=1000
    ):

        if workers <= 0 or capacity < workers:

            raise ValueError("Invalid capacity")

        self.service = service

        self.queues = [
            Queue(capacity // workers)
            for _ in range(workers)
        ]

        self.pool = ThreadPoolExecutor(
            max_workers=workers
        )

        self.notifier = ThreadPoolExecutor(
            max_workers=4
        )

        self.lock = Lock()

        self.results = []
        self.errors = []
        self.recent_trades = []

        self.closed = False
        self.timer = None

        self.futures = [
            self.pool.submit(self._worker, queue)
            for queue in self.queues
        ]

    def submit(self, order):

        if self.closed:

            raise RuntimeError("Pipeline closed")

        index = (
            order.instrument_id % len(self.queues)
        )

        self.queues[index].put(order)

    def _worker(self, queue):

        while True:

            order = queue.get()

            try:

                if order is None:
                    return

                try:

                    trades = self.service.submit_order(
                        order
                    )

                    latency = (
                        datetime.now(timezone.utc)
                        - order.submitted_at
                    ).total_seconds() * 1000

                    with self.lock:

                        self.results.append((
                            order.order_id,
                            len(trades),
                            latency
                        ))

                        for trade in trades:

                            self.recent_trades.append(
                                (trade, latency)
                            )

                        self.recent_trades = (
                            self.recent_trades[-5:]
                        )

                    for trade in trades:

                        for side in ("BUY", "SELL"):

                            self.notifier.submit(
                                self.service.notify,
                                trade,
                                side
                            )

                except Exception as error:

                    with self.lock:

                        self.errors.append(str(error))

            finally:

                queue.task_done()

    def schedule_expiry(self, seconds):

        if self.timer is not None:

            raise RuntimeError(
                "Expiry already scheduled"
            )

        self.timer = Timer(
            seconds,
            self.service.expire_day_orders
        )

        self.timer.start()

    def close(self):

        if self.closed:
            return

        self.closed = True

        if self.timer:

            self.timer.cancel()
            self.timer.join()

        for queue in self.queues:

            queue.put(None)

        self.pool.shutdown(wait=True)

        self.notifier.shutdown(wait=True)