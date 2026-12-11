from entity import (
    Trader,
    Instrument,
    LimitOrder,
    MarketOrder,
    Trade
)

from util.db_connection import DBConnection


class SQLRepository:

    def transaction(self):

        return DBConnection.transaction()

    def load_data(self):

        with self.transaction() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT TraderID, FirstName,
                       LastName, AccountBalance
                FROM dbo.Trader
            """)

            traders = [
                Trader(*row)
                for row in cursor.fetchall()
            ]

            cursor.execute("""
                SELECT InstrumentID, Symbol,
                       CompanyName, TradingStatus
                FROM dbo.Instrument
            """)

            instruments = [
                Instrument(*row)
                for row in cursor.fetchall()
            ]

            cursor.execute("""
                SELECT OrderID, TraderID,
                       InstrumentID, Side,
                       OrderType, Price, Quantity,
                       RemainingQuantity,
                       SubmittedAt, Status
                FROM dbo.[Order]
                ORDER BY SubmittedAt, OrderID
            """)

            orders = []

            for row in cursor.fetchall():

                if row[4].lower() == "limit":

                    order = LimitOrder(
                        row[0], row[1], row[2],
                        row[3], row[5], row[6],
                        row[7], row[8], row[9]
                    )

                else:

                    order = MarketOrder(
                        row[0], row[1], row[2],
                        row[3], row[6],
                        row[7], row[8], row[9]
                    )

                orders.append(order)

            cursor.execute("""
                SELECT TradeID, BuyOrderID,
                       SellOrderID, InstrumentID,
                       Price, Quantity, ExecutedAt
                FROM dbo.Trade
                ORDER BY ExecutedAt, TradeID
            """)

            trades = [
                Trade(*row)
                for row in cursor.fetchall()
            ]

        return traders, instruments, orders, trades

    def insert_order(self, connection, order):

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO dbo.[Order]
            (
                TraderID, InstrumentID,
                Side, OrderType, Price,
                Quantity, RemainingQuantity,
                SubmittedAt, Status
            )
            OUTPUT INSERTED.OrderID
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            order.trader_id,
            order.instrument_id,
            order.side,
            order.order_type,
            order.price,
            order.quantity,
            order.remaining_quantity,
            order.submitted_at.replace(tzinfo=None),
            order.status
        )

        return cursor.fetchone()[0]

    def update_order(self, connection, order):

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE dbo.[Order]
            SET RemainingQuantity = ?,
                Status = ?
            WHERE OrderID = ?
        """,
            order.remaining_quantity,
            order.status,
            order.order_id
        )

        if cursor.rowcount != 1:
            raise ValueError("Order update failed")

    def insert_trade(self, connection, trade):

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO dbo.Trade
            (
                BuyOrderID, SellOrderID,
                InstrumentID, Price,
                Quantity, ExecutedAt
            )
            OUTPUT INSERTED.TradeID
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            trade.buy_order_id,
            trade.sell_order_id,
            trade.instrument_id,
            trade.price,
            trade.quantity,
            trade.executed_at.replace(tzinfo=None)
        )

        return cursor.fetchone()[0]

    def save_price_levels(
        self, connection, instrument_id, levels
    ):

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM dbo.PriceLevel
            WHERE InstrumentID = ?
        """, instrument_id)

        values = [
            (
                level.instrument_id,
                level.side,
                level.price,
                level.total_quantity
            )
            for level in levels
        ]

        if values:

            cursor.executemany("""
                INSERT INTO dbo.PriceLevel
                (
                    InstrumentID, Side,
                    Price, TotalQuantity
                )
                VALUES (?, ?, ?, ?)
            """, values)

    def update_instrument(
        self, connection, instrument
    ):

        connection.cursor().execute("""
            UPDATE dbo.Instrument
            SET TradingStatus = ?
            WHERE InstrumentID = ?
        """,
            instrument.trading_status,
            instrument.instrument_id
        )

    def get_trade_history(
        self, instrument_id, since=None
    ):

        with self.transaction() as connection:

            cursor = connection.cursor()

            if since is None:

                cursor.execute("""
                    SELECT TradeID, BuyOrderID,
                           SellOrderID, InstrumentID,
                           Price, Quantity, ExecutedAt
                    FROM dbo.Trade
                    WHERE InstrumentID = ?
                    ORDER BY ExecutedAt, TradeID
                """, instrument_id)

            else:

                cursor.execute("""
                    SELECT TradeID, BuyOrderID,
                           SellOrderID, InstrumentID,
                           Price, Quantity, ExecutedAt
                    FROM dbo.Trade
                    WHERE InstrumentID = ?
                    AND ExecutedAt >= ?
                    ORDER BY ExecutedAt, TradeID
                """,
                    instrument_id,
                    since.replace(tzinfo=None)
                )

            return [
                Trade(*row)
                for row in cursor.fetchall()
            ]