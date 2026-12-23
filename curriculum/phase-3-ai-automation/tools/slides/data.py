"""Figures for the slides, computed from the reference workbook at build time.

Nothing on a slide that describes the Ready Delight data is typed by hand:
it is read from resources/ready-delight-workbook/*.csv here.
"""
import csv
import os

WB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "resources", "ready-delight-workbook"))
TABS = ["Products", "Customers", "Orders", "Order_Items", "Suppliers", "Inventory_Log"]
NUMERIC = {"unit_price", "unit_cost", "stock_on_hand", "reorder_level", "lead_time_days", "quantity",
           "line_total", "subtotal", "discount", "delivery_fee", "total", "change"}


def load(tab):
    with open(os.path.join(WB, f"{tab}.csv"), encoding="utf-8") as fh:
        return [{k: (int(v) if k in NUMERIC and v != "" else v) for k, v in r.items()} for r in csv.DictReader(fh)]


ROWS = {t: load(t) for t in TABS}
COLUMNS = {t: list(ROWS[t][0].keys()) for t in TABS}
PRODUCTS = ROWS["Products"]

for p in PRODUCTS:
    p["stock_value"] = p["stock_on_hand"] * p["unit_price"]
    p["low"] = p["stock_on_hand"] < p["reorder_level"]

LOW = [p for p in PRODUCTS if p["low"]]
TOTAL_STOCK_VALUE = sum(p["stock_value"] for p in PRODUCTS)
TOP_VALUE = max(PRODUCTS, key=lambda p: p["stock_value"])
LOWEST_STOCK = min(PRODUCTS, key=lambda p: p["stock_on_hand"])
# The text-comparison bug: what a Filter flags if both sides stay strings ("9" > "15")
STRING_FLAGGED = [p for p in PRODUCTS if str(p["stock_on_hand"]) < str(p["reorder_level"])]


def naira(n):
    return f"₦{n:,.0f}"


if __name__ == "__main__":
    print({t: len(r) for t, r in ROWS.items()})
    print("low:", [(p["product_id"], p["stock_on_hand"], p["reorder_level"]) for p in LOW])
    print("total stock value:", naira(TOTAL_STOCK_VALUE), "top:", TOP_VALUE["name"], naira(TOP_VALUE["stock_value"]))
    print("lowest stock:", LOWEST_STOCK["product_id"], LOWEST_STOCK["stock_on_hand"], "/", LOWEST_STOCK["reorder_level"])
    print("string-compare flags:", [(p["product_id"], p["stock_on_hand"], p["reorder_level"]) for p in STRING_FLAGGED])
