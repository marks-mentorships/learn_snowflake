#!/usr/bin/env python3
"""Write data/order_events.json: newline-delimited JSON order events for Stage 4.

Usage: python3 data/make_order_events.py [out_path]   (default: data/order_events.json)
The seed is fixed, so every run writes the same bytes.
"""
import datetime
import json
import random
import sys
from pathlib import Path

OUT = Path(__file__).parent / "order_events.json"
ORDERS = 40


def events(rng: random.Random) -> list[dict]:
    rows = []
    for order_id in range(1, ORDERS + 1):
        at = datetime.datetime(2018, 1, 1) + datetime.timedelta(
            days=rng.randrange(0, 330), seconds=rng.randrange(0, 86400)
        )
        steps = {
            2: ["placed", "shipped"],
            3: ["placed", "shipped", rng.choice(["completed"] * 4 + ["returned"])],
            4: ["placed", "shipped", "completed", "returned"],
        }[rng.choices([2, 3, 4], weights=[3, 5, 2])[0]]
        for step in steps:
            items = []
            if step == "placed":
                items = [
                    {
                        "sku": f"SKU-{rng.randrange(1, 1000):03d}",
                        "qty": rng.randint(1, 5),
                        "price": round(rng.uniform(2, 120), 2),
                    }
                    for _ in range(rng.randint(1, 3))
                ]
            rows.append({"order_id": order_id, "event": step, "at": at.strftime("%Y-%m-%dT%H:%M:%S+00:00"), "items": items})
            at += datetime.timedelta(hours=rng.randint(6, 96), minutes=rng.randrange(0, 60))
    return rows


def write(path: Path) -> list[dict]:
    rows = events(random.Random(42))
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return rows


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    rows = write(out)
    latest = {r["order_id"]: r["event"] for r in rows}
    print(f"events: {len(rows)}")
    print(f"item lines: {sum(len(r['items']) for r in rows)}")
    print(f"orders whose latest event is completed: {sum(e == 'completed' for e in latest.values())}")
