from copy import deepcopy
from contextlib import nullcontext
from datetime import datetime, timezone
from itertools import count
from threading import RLock
from concurrent.futures import ThreadPoolExecutor

from entity import LimitOrder, Trade

from dao.order_book import OrderBook
from dao.i_trade_pulse_service import (
    ITradePulseService
)

from exception import (
    InstrumentNotFoundError,
    TradingHaltedError,
    DatabaseError
)


class TradePulseServiceImpl(ITradePulseService):

    connection = None

    def __init__(
        self, traders=None,
        instruments=None, repository=None
    ):

        self.repository = repository

        orders = []
        trades = []

        if repository is not None:

            (
                traders, instruments,
                orders, trades
            ) = repository.load_data()

        self.traders = {
            t.trader_id: t
            for t in (traders or [])
        }

        self.instruments = {
            i.instrument_id: i
            for i in (instruments or [])
        }

        self.books = {
            i: OrderBook(i)
            for i in self.instruments
        }

        self.locks = {
            i: RLock()
            for i in self.instruments
        }

        self.orders = {}
        self.reasons = {}
        self.notifications = []

        self._guard = RLock()

        self._order_ids = count(
            max(
                (o.order_id for o in orders),
                default=0
            ) + 1
        )

        self._trade_ids = count(
            max(
                (t.trade_id for t in trades),
                default=0
            ) + 1
        )

        for book in self.books.values():

            book._trade_ids = self._trade_ids

        for order in orders:

            self.orders[order.order_id] = order

            book = self.books[order.instrument_id]

            book._order_ids.add(order.order_id)

            if order.is_active and order.can_rest():

                target = (
                    book.buy_orders
                    if order.side == "BUY"
                    else book.sell_orders
                )

                target.append(order)

        for trade in trades:

            self.books[
                trade.instrument_id
            ].trades.append(trade)

        for book in self.books.values():

            book._sort_orders()

    def _book(self, instrument_id):

        if instrument_id not in self.books:

            raise InstrumentNotFoundError(
                instrument_id
            )

        return self.books[instrument_id]

    def _check_open(self, instrument_id):

        if self.instruments[
            instrument_id
        ].trading_status != "Open":

            raise TradingHaltedError(instrument_id)

    def _order(self, order_id):

        with self._guard:

            if order_id not in self.orders:

                raise ValueError(
                    f"Unknown order {order_id}"
                )

            return self.orders[order_id]

    def _transaction(self):

        if self.repository is None:
            return nullcontext(None)

        return self.repository.transaction()

    def _backup(self, instrument_id):

        if self.repository is None:
            return None

        with self._guard:

            orders = {
                k: v
                for k, v in self.orders.items()
                if v.instrument_id == instrument_id
            }

        book = self.books[instrument_id]

        return deepcopy((
            orders,
            book.buy_orders,
            book.sell_orders,
            book.trades,
            book._order_ids
        ))

    def _restore(self, instrument_id, backup):

        if backup is None:
            return

        orders, buys, sells, trades, ids = backup

        book = self.books[instrument_id]

        book.buy_orders = buys
        book.sell_orders = sells
        book.trades = trades
        book._order_ids = ids

        with self._guard:

            keys = [
                k for k, v in self.orders.items()
                if v.instrument_id == instrument_id
            ]

            for key in keys:
                del self.orders[key]

            self.orders.update(orders)

    def _save_levels(self, connection, instrument_id):

        if self.repository is not None:

            self.repository.save_price_levels(
                connection,
                instrument_id,
                self.books[
                    instrument_id
                ].get_price_levels()
            )

    def _persist_trades(
        self, connection, trades
    ):

        if self.repository is None:
            return

        for trade in trades:

            trade.trade_id = (
                self.repository.insert_trade(
                    connection, trade
                )
            )

            for order_id in (
                trade.buy_order_id,
                trade.sell_order_id
            ):

                self.repository.update_order(
                    connection,
                    self._order(order_id)
                )

    def _submit(self, order, connection):

        book = self._book(order.instrument_id)

        self._check_open(order.instrument_id)

        if order.trader_id not in self.traders:

            raise ValueError("Unknown trader")

        if order.order_id != 0 or order.status != "Open":

            raise ValueError("Expected a new open order")

        if self.repository is None:

            with self._guard:

                order.order_id = next(self._order_ids)

        else:

            order.order_id = (
                self.repository.insert_order(
                    connection, order
                )
            )

        with self._guard:

            self.orders[order.order_id] = order

        trades = book.submit(order)

        if self.repository is not None:

            self.repository.update_order(
                connection, order
            )

            self._persist_trades(
                connection, trades
            )

            self._save_levels(
                connection, order.instrument_id
            )

        return trades

    def submit_order(self, order):

        instrument_id = order.instrument_id

        self._book(instrument_id)

        with self.locks[instrument_id]:

            self._check_open(instrument_id)

            backup = self._backup(instrument_id)

            try:

                with self._transaction() as connection:

                    trades = self._submit(
                        order, connection
                    )

                return trades

            except Exception:

                self._restore(
                    instrument_id, backup
                )

                raise

    def cancel_order(self, order_id):

        order = self._order(order_id)

        instrument_id = order.instrument_id

        with self.locks[instrument_id]:

            backup = self._backup(instrument_id)

            try:

                with self._transaction() as connection:

                    result = self.books[
                        instrument_id
                    ].cancel(order_id)

                    if result and self.repository:

                        self.repository.update_order(
                            connection,
                            self._order(order_id)
                        )

                        self._save_levels(
                            connection, instrument_id
                        )

                return result

            except Exception:

                self._restore(
                    instrument_id, backup
                )

                raise

    def modify_order(
        self, order_id, new_price, new_quantity
    ):

        old = self._order(order_id)

        instrument_id = old.instrument_id

        with self.locks[instrument_id]:

            self._check_open(instrument_id)

            old = self._order(order_id)

            if not old.is_active or not old.can_rest():

                raise ValueError(
                    "Only active limit orders can be modified"
                )

            new = LimitOrder(
                0,
                old.trader_id,
                instrument_id,
                old.side,
                new_price,
                new_quantity
            )

            backup = self._backup(instrument_id)

            try:

                with self._transaction() as connection:

                    self.books[
                        instrument_id
                    ].cancel(order_id)

                    if self.repository:

                        self.repository.update_order(
                            connection, old
                        )

                    trades = self._submit(
                        new, connection
                    )

                return new, trades

            except Exception:

                self._restore(
                    instrument_id, backup
                )

                raise

    def match_orders(self, instrument_id):

        book = self._book(instrument_id)

        with self.locks[instrument_id]:

            self._check_open(instrument_id)

            backup = self._backup(instrument_id)

            trades = []

            try:

                with self._transaction() as connection:

                    book._sort_orders()

                    while (
                        book.buy_orders
                        and book.sell_orders
                    ):

                        buy = book.buy_orders[0]
                        sell = book.sell_orders[0]

                        if not buy.can_match(sell):
                            break

                        quantity = min(
                            buy.remaining_quantity,
                            sell.remaining_quantity
                        )

                        price = (
                            buy.price
                            if buy.submitted_at
                            <= sell.submitted_at
                            else sell.price
                        )

                        trade = Trade(
                            next(self._trade_ids),
                            buy.order_id,
                            sell.order_id,
                            instrument_id,
                            price,
                            quantity
                        )

                        buy.fill(quantity)
                        sell.fill(quantity)

                        book.trades.append(trade)
                        trades.append(trade)

                        if not buy.is_active:
                            book.buy_orders.pop(0)

                        if not sell.is_active:
                            book.sell_orders.pop(0)

                    self._persist_trades(
                        connection, trades
                    )

                    self._save_levels(
                        connection, instrument_id
                    )

                return trades

            except Exception:

                self._restore(
                    instrument_id, backup
                )

                raise

    def get_order_book_snapshot(self, instrument_id):

        book = self._book(instrument_id)

        with self.locks[instrument_id]:

            return deepcopy(
                book.get_snapshot()
            )

    def _change_status(
        self, instrument_id, status
    ):

        self._book(instrument_id)

        with self.locks[instrument_id]:

            instrument = self.instruments[
                instrument_id
            ]

            old_status = instrument.trading_status

            try:

                with self._transaction() as connection:

                    instrument.trading_status = status

                    if self.repository:

                        self.repository.update_instrument(
                            connection, instrument
                        )

            except Exception:

                instrument.trading_status = old_status

                raise

    def suspend_trading(self, instrument_id, reason):

        self._book(instrument_id)

        with self.locks[instrument_id]:

            self._change_status(
                instrument_id, "Suspended"
            )

            self.reasons[instrument_id] = reason

    def resume_trading(self, instrument_id):

        self._book(instrument_id)

        with self.locks[instrument_id]:

            self._change_status(
                instrument_id, "Open"
            )

            self.reasons.pop(instrument_id, None)

    def get_trade_history(
        self, instrument_id, since=None
    ):

        book = self._book(instrument_id)

        if since is not None:

            if since.tzinfo is None:

                since = since.replace(
                    tzinfo=timezone.utc
                )

            since = since.astimezone(timezone.utc)

        with self.locks[instrument_id]:

            if self.repository:

                return self.repository.get_trade_history(
                    instrument_id, since
                )

            return deepcopy([
                trade for trade in book.trades
                if since is None
                or trade.executed_at >= since
            ])

    def snapshots(self):

        with ThreadPoolExecutor(max_workers=4) as pool:

            return list(
                pool.map(
                    self.get_order_book_snapshot,
                    self.books
                )
            )

    def expire_day_orders(self):

        def expire(instrument_id):

            with self.locks[instrument_id]:

                book = self.books[instrument_id]

                ids = [
                    order.order_id
                    for order in
                    book.buy_orders + book.sell_orders
                ]

                return sum(
                    self.cancel_order(order_id)
                    for order_id in ids
                )

        with ThreadPoolExecutor(max_workers=4) as pool:

            return sum(
                pool.map(expire, self.books)
            )

    def notify(self, trade, side):

        order_id = (
            trade.buy_order_id
            if side == "BUY"
            else trade.sell_order_id
        )

        trader_id = self._order(order_id).trader_id

        with self._guard:

            self.notifications.append((
                trade.trade_id,
                side,
                trader_id
            ))