from random import Random
from threading import Thread, Event

from entity import LimitOrder


class OrderProducer(Thread):

    def __init__(
        self, trader_id, instrument_ids,
        pipeline, interval=0.2
    ):

        super().__init__()

        self.trader_id = trader_id
        self.instrument_ids = list(instrument_ids)
        self.pipeline = pipeline
        self.interval = interval

        self.stop_event = Event()
        self.random = Random(trader_id)

    def run(self):

        while not self.stop_event.is_set():

            r = self.random

            order = LimitOrder(
                0,
                self.trader_id,
                r.choice(self.instrument_ids),
                r.choice(["BUY", "SELL"]),
                r.randint(95, 105),
                r.randint(1, 20)
            )

            self.pipeline.submit(order)

            self.stop_event.wait(self.interval)

    def stop(self):

        self.stop_event.set()