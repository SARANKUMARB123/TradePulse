from entity import (
    Trader,
    Instrument,
    Order,
    LimitOrder,
    MarketOrder,
    Trade,
    PriceLevel
)

from dao.order_book import OrderBook


def heading(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main():
    heading("TRADEPULSE - SPRINT 2 DOMAIN DEMONSTRATION")

    heading("1. DEFAULT CONSTRUCTORS")

    print(Trader())
    print(Instrument())
    print(LimitOrder())
    print(MarketOrder())
    print(Trade())
    print(PriceLevel())

    heading("2. TRADER AND INSTRUMENT")

    trader1 = Trader(1, "Arun", "Kumar", 500000)
    trader2 = Trader(2, "Priya", "Sharma", 750000)

    instrument = Instrument(
        1, "TCS", "Tata Consultancy Services"
    )

    print(trader1)
    print(trader2)
    print(instrument)

    heading("3. ENCAPSULATION")

    trader1.account_balance = 600000
    print("Updated balance:", trader1.account_balance)

    instrument.suspend()
    print("Suspended:", instrument.trading_status)

    instrument.resume()
    print("Resumed:", instrument.trading_status)

    heading("4. ABSTRACTION")

    try:
        Order()
    except TypeError:
        print("Abstract Order class cannot be instantiated.")

    heading("5. LIMIT ORDER MATCHING")

    book = OrderBook(instrument.instrument_id)

    sell_order = LimitOrder(
        1, 2, 1, "SELL", 105, 60
    )

    buy_order = LimitOrder(
        2, 1, 1, "BUY", 110, 100
    )

    print("Submitting SELL order:")
    print(sell_order)
    book.submit(sell_order)

    print("\nSubmitting BUY order:")
    print(buy_order)

    trades = book.submit(buy_order)

    for trade in trades:
        print(trade)

    print("\nOrder status after matching:")
    print(buy_order)
    print(sell_order)

    heading("6. MARKET ORDER MATCHING")

    market_order = MarketOrder(
        3, 2, 1, "SELL", 20
    )

    print(market_order)

    for trade in book.submit(market_order):
        print(trade)

    print("Market order status:", market_order.status)

    heading("7. NON-CROSSING ORDERS")

    new_sell = LimitOrder(
        4, 2, 1, "SELL", 120, 50
    )

    trades = book.submit(new_sell)

    print("Trades generated:", len(trades))
    print(new_sell)

    heading("8. ORDER BOOK SNAPSHOT")

    snapshot = book.get_snapshot()

    print("Best Bid:", snapshot["best_bid"])
    print("Best Ask:", snapshot["best_ask"])
    print("Spread:", snapshot["spread"])

    heading("9. PRICE LEVEL AGGREGATION")

    for level in snapshot["price_levels"]:
        print(level)

    heading("10. POLYMORPHISM")

    resting = LimitOrder(
        10, 2, 1, "SELL", 100, 10
    )

    mixed_orders = [
        LimitOrder(11, 1, 1, "BUY", 90, 10),
        LimitOrder(12, 1, 1, "BUY", 110, 10),
        MarketOrder(13, 1, 1, "BUY", 10)
    ]

    for order in mixed_orders:
        print(
            order.order_type,
            "| Can match:",
            order.can_match(resting)
        )

    heading("11. PRICE-TIME PRIORITY")

    fifo_book = OrderBook(1)

    first = LimitOrder(20, 1, 1, "SELL", 100, 10)
    second = LimitOrder(21, 2, 1, "SELL", 100, 10)

    fifo_book.submit(first)
    fifo_book.submit(second)

    incoming = MarketOrder(22, 1, 1, "BUY", 10)

    for trade in fifo_book.submit(incoming):
        print(trade)

    print("First order:", first.status)
    print("Second order:", second.status)

    heading("12. VALIDATION TESTS")

    invalid_cases = [
        ("Negative balance",
         lambda: Trader(1, "Test", "User", -500)),

        ("Invalid side",
         lambda: LimitOrder(side="HOLD")),

        ("Zero quantity",
         lambda: LimitOrder(quantity=0)),

        ("Negative price",
         lambda: LimitOrder(price=-100)),

        ("Invalid trading status",
         lambda: Instrument(trading_status="Wrong"))
    ]

    for name, action in invalid_cases:
        try:
            action()
            print(name, "- FAILED")
        except ValueError as error:
            print(name, "- PASSED:", error)

    heading("13. DEMONSTRATION SUMMARY")

    print("Total trades in main book:", len(book.trades))
    print("Total BUY orders:", len(book.buy_orders))
    print("Total SELL orders:", len(book.sell_orders))
    print("Sprint 2 domain demonstration completed.")


if __name__ == "__main__":
    main()