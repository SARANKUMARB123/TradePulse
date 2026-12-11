from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone


def get_orders_by_status(orders, status):

    return [
        order for order in orders
        if order.status == status
    ]


def get_order_count_by_side(orders):

    return dict(
        Counter(order.side for order in orders)
    )


def get_illiquid_instruments(
    instruments, last_trade_time, threshold
):

    cutoff = datetime.now(timezone.utc) - threshold

    return [
        instrument for instrument in instruments
        if instrument.instrument_id not in last_trade_time
        or last_trade_time[
            instrument.instrument_id
        ] < cutoff
    ]


@dataclass(frozen=True)
class Volume:

    instrument_id: int
    symbol: str
    quantity: int


def get_top_volume_instruments(
    instruments, trades, top_n
):

    if top_n < 0:

        raise ValueError("Invalid top_n")

    totals = Counter()

    for trade in trades:

        totals[trade.instrument_id] += trade.quantity

    result = [
        Volume(
            instrument.instrument_id,
            instrument.symbol,
            totals[instrument.instrument_id]
        )
        for instrument in instruments
        if totals[instrument.instrument_id] > 0
    ]

    return sorted(
        result,
        key=lambda v: (
            -v.quantity,
            v.instrument_id
        )
    )[:top_n]