from datetime import datetime, timedelta
import os
import sys
from time import monotonic, sleep

from entity import LimitOrder, MarketOrder

from dao.sql_repository import SQLRepository

from dao.trade_pulse_service_impl import (
    TradePulseServiceImpl
)

from dao.pipeline import Pipeline
from dao.order_producer import OrderProducer

from exception import (
    InstrumentNotFoundError,
    TradingHaltedError,
    DatabaseError
)


def display_dashboard(service, pipeline, state):
    print("\n" + "=" * 65)
    print("TRADEPULSE LIVE DASHBOARD")
    print("=" * 65)

    print(
        f"{'Symbol':<12}"
        f"{'Best Bid':>15}"
        f"{'Best Ask':>15}"
        f"{'Depth':>10}"
    )

    for snapshot in service.snapshots():

        instrument = service.instruments[
            snapshot["instrument_id"]
        ]

        bid = snapshot["best_bid"]
        ask = snapshot["best_ask"]

        depth = sum(
            level.total_quantity
            for level in snapshot["price_levels"]
        )

        print(
            f"{instrument.symbol:<12}"
            f"{str(bid):>15}"
            f"{str(ask):>15}"
            f"{depth:>10}"
        )

    with pipeline.lock:

        count = sum(
            row[1] for row in pipeline.results
        )

        recent = list(
            pipeline.recent_trades
        )

        processed = len(pipeline.results)

    now = monotonic()

    rate = (
        (count - state["count"])
        / max(now - state["time"], 0.000001)
    )

    state["count"] = count
    state["time"] = now

    print(f"\nTrades/sec: {rate:.2f}")
    print("Processed orders:", processed)

    print("\nRecent pipeline trades:")

    for trade, latency in recent:

        print(
            trade,
            f"| Latency: {latency:.3f} ms"
        )



def view_live_dashboard(service, pipeline, state):
    # Windows console: Q returns to the menu without stopping trading.
    if sys.platform != "win32" or not sys.stdin.isatty():
        display_dashboard(service, pipeline, state)
        input("Press Enter to return to menu...")
        return
    import msvcrt
    while True:
        os.system("cls")
        display_dashboard(service, pipeline, state)
        print("\nPress Q to return to the menu.", flush=True)
        deadline = monotonic() + 5
        while monotonic() < deadline:
            if msvcrt.kbhit():
                key = msvcrt.getch()
                if key.lower() == b"q":
                    return
                if key in (b"\x00", b"\xe0"):
                    msvcrt.getch()
            sleep(0.1)


def show_menu():

    print("\n" + "=" * 45)
    print("TRADEPULSE TRADING SYSTEM")
    print("=" * 45)

    print("1. Submit order")
    print("2. Cancel order")
    print("3. Modify order")
    print("4. Order book snapshot")
    print("5. Suspend trading")
    print("6. Resume trading")
    print("7. Trade history")
    print("8. Match orders")
    print("9. List instruments and traders")
    print("10. Expire day orders")
    print("11. View live dashboard")
    print("12. View dashboard snapshot")
    print("0. Exit")


def show_trades(trades):

    if not trades:

        print("No trades executed.")

    for trade in trades:

        print(trade)


def main():

    try:

        repository = SQLRepository()

        service = TradePulseServiceImpl(
            repository=repository
        )

    except Exception as error:

        print("Startup failed:", error)
        return

    print("Connected to TradePulseDB")

    print("Traders loaded:", len(service.traders))
    print("Instruments loaded:", len(service.instruments))

    if not service.traders or not service.instruments:

        print("Insert sample data before starting.")
        return

    pipeline = Pipeline(service)

    producers = []

    start = input(
        "Start simulated trading? (y/n): "
    ).strip().lower()

    if start == "y":

        for trader_id in service.traders:

            producer = OrderProducer(
                trader_id,
                service.instruments,
                pipeline,
                interval=5.0
            )

            producers.append(producer)

            producer.start()

    # Schedule expiry for the next 3:30 PM local time.

    now = datetime.now()

    expiry = now.replace(
        hour=15,
        minute=30,
        second=0,
        microsecond=0
    )

    if expiry <= now:

        expiry += timedelta(days=1)

    pipeline.schedule_expiry(
        (expiry - now).total_seconds()
    )

    state = {"count": 0, "time": monotonic()}

    try:

        while True:

            show_menu()

            try:

                choice = input(
                    "Enter choice: "
                ).strip()

                if choice == "1":

                    trader_id = int(
                        input("Trader ID: ")
                    )

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    side = input(
                        "Side (BUY/SELL): "
                    ).strip().upper()

                    order_type = input(
                        "Type (LIMIT/MARKET): "
                    ).strip().upper()

                    quantity = int(
                        input("Quantity: ")
                    )

                    if order_type == "LIMIT":

                        price = input("Price: ")

                        order = LimitOrder(
                            0, trader_id,
                            instrument_id, side,
                            price, quantity
                        )

                    elif order_type == "MARKET":

                        order = MarketOrder(
                            0, trader_id,
                            instrument_id, side,
                            quantity
                        )

                    else:

                        raise ValueError(
                            "Invalid order type"
                        )

                    trades = service.submit_order(
                        order
                    )

                    print("Order submitted:", order)

                    show_trades(trades)

                    for trade in trades:

                        for side in ("BUY", "SELL"):

                            pipeline.notifier.submit(
                                service.notify,
                                trade,
                                side
                            )

                elif choice == "2":

                    order_id = int(
                        input("Order ID: ")
                    )

                    print(
                        "Cancelled:",
                        service.cancel_order(order_id)
                    )

                elif choice == "3":

                    order_id = int(
                        input("Order ID: ")
                    )

                    price = input("New price: ")

                    quantity = int(
                        input("New quantity: ")
                    )

                    order, trades = service.modify_order(
                        order_id, price, quantity
                    )

                    print("Replacement:", order)

                    show_trades(trades)

                elif choice == "4":

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    snapshot = (
                        service.get_order_book_snapshot(
                            instrument_id
                        )
                    )

                    print(
                        "Best bid:",
                        snapshot["best_bid"]
                    )

                    print(
                        "Best ask:",
                        snapshot["best_ask"]
                    )

                    print(
                        "Spread:",
                        snapshot["spread"]
                    )

                    for level in snapshot["price_levels"]:

                        print(level)

                elif choice == "5":

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    reason = input("Reason: ")

                    service.suspend_trading(
                        instrument_id, reason
                    )

                    print("Trading suspended.")

                elif choice == "6":

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    service.resume_trading(
                        instrument_id
                    )

                    print("Trading resumed.")

                elif choice == "7":

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    trades = service.get_trade_history(
                        instrument_id
                    )

                    show_trades(trades)

                elif choice == "8":

                    instrument_id = int(
                        input("Instrument ID: ")
                    )

                    show_trades(
                        service.match_orders(
                            instrument_id
                        )
                    )

                elif choice == "9":

                    print("\nTRADERS")

                    for trader in service.traders.values():

                        print(trader)

                    print("\nINSTRUMENTS")

                    for instrument in (
                        service.instruments.values()
                    ):

                        print(instrument)

                elif choice == "10":

                    print(
                        "Expired orders:",
                        service.expire_day_orders()
                    )

                elif choice == "11":
                    view_live_dashboard(service, pipeline, state)

                elif choice == "12":
                    display_dashboard(service, pipeline, state)
                    input("Press Enter to return to menu...")

                elif choice == "0":

                    print("Closing TradePulse...")
                    break

                else:

                    print("Invalid menu option.")

            except (
                ValueError,
                InstrumentNotFoundError,
                TradingHaltedError,
                DatabaseError
            ) as error:

                print("Error:", error)

            except Exception as error:

                print("Operation failed:", error)

    except (KeyboardInterrupt, EOFError):

        print("\nApplication interrupted.")

    finally:

        print("Stopping producers and draining pending orders. Please wait...")

        for producer in producers:

            producer.stop()

        for producer in producers:

            producer.join()

        pipeline.close()

        print("TradePulse shutdown completed.")


if __name__ == "__main__":

    main()