"""ShopSmart. Weekly sales are the UCI reference shop. Inventory is a separate sample exercise."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import samples, shell
from src.spec import SPEC

MENUS = [
    "Retail Dashboard",
    "Product Catalogue",
    "Sales Analytics",
    "Inventory Management",
    "Demand Forecast",
    "Stock Alerts",
    "Product Performance",
    "Seasonal Trends",
    "Store Comparison",
    "Reports",
    "Model Performance",
    "Settings",
]

SALES_LABEL = "UCI Online Retail, a UK online retailer in 2010–2011. Not a Gurugram shop."


def main() -> None:
    _seed_inventory()
    shell.launch(
        SPEC,
        [
            ("Retail Dashboard", dashboard),
            ("Product Catalogue", catalogue),
            ("Sales Analytics", analytics),
            ("Inventory Management", inventory),
            ("Demand Forecast", forecast),
            ("Stock Alerts", alerts),
            ("Product Performance", products),
            ("Seasonal Trends", seasons),
            ("Store Comparison", stores),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def sales() -> pd.DataFrame:
    frame = shell.load_csv("data/processed/reference_weekly_sales.csv")
    if "week" in frame.columns:
        frame["week"] = pd.to_datetime(frame["week"])
    return frame


def _seed_inventory() -> None:
    shell.ensure_table(
        "stock",
        {"sku": "TEXT", "product": "TEXT", "category": "TEXT", "stock": "REAL", "reorder_at": "REAL", "price": "REAL", "season": "TEXT", "data_origin": "TEXT"},
    )
    if shell.read_table("stock").empty:
        for row in samples.shop_inventory().to_dict("records"):
            shell.insert_row(
                "stock",
                {
                    "sku": row["sku"],
                    "product": row["product"],
                    "category": row["category"],
                    "stock": float(row["stock"]),
                    "reorder_at": float(row["reorder_at"]),
                    "price": float(row["price"]),
                    "season": row["season"],
                    "data_origin": row["data_origin"],
                },
            )


def stock() -> pd.DataFrame:
    return shell.read_table("stock")


def dashboard(spec: dict) -> None:
    frame = sales()
    st.warning(SALES_LABEL)
    if frame.empty:
        st.info("Weekly sales file not found.")
        return
    shell.kpis(
        [
            ("Weeks", str(len(frame))),
            ("Mean weekly units", f"{frame['units'].mean():,.0f}"),
            ("Sample stock lines", str(len(stock()))),
        ]
    )
    shell.line_chart(spec, frame, "week", "units", "Reference weekly units")


def catalogue(spec: dict) -> None:
    st.warning(samples.SHOP_LABEL)
    shell.show_table(stock(), file_name="shopsmart_catalogue.csv")
    upload = st.file_uploader("Import inventory CSV", type="csv")
    if upload is not None and st.button("Import"):
        incoming = pd.read_csv(upload)
        required = {"sku", "product", "category", "stock", "reorder_at", "price", "season"}
        if not required.issubset(incoming.columns):
            st.error("Need columns: " + ", ".join(sorted(required)))
        else:
            for row in incoming.to_dict("records"):
                shell.insert_row(
                    "stock",
                    {
                        "sku": str(row["sku"]),
                        "product": str(row["product"]),
                        "category": str(row["category"]),
                        "stock": float(row["stock"]),
                        "reorder_at": float(row["reorder_at"]),
                        "price": float(row["price"]),
                        "season": str(row["season"]),
                        "data_origin": "imported_sample_inventory",
                    },
                )
            st.success(f"Imported {len(incoming)} lines into the local stock table.")
    st.download_button("Export stock CSV", stock().to_csv(index=False).encode("utf-8"), "shopsmart_stock.csv", "text/csv")


def analytics(spec: dict) -> None:
    st.warning(SALES_LABEL)
    frame = sales()
    if frame.empty:
        return
    shell.kpis(
        [
            ("Total units", f"{frame['units'].sum():,.0f}"),
            ("Best week", f"{frame['units'].max():,.0f}"),
            ("Quietest week", f"{frame['units'].min():,.0f}"),
        ]
    )
    shell.line_chart(spec, frame, "week", "units", "Weekly units")
    shell.line_chart(spec, frame, "week", "invoices", "Weekly invoices")


def inventory(spec: dict) -> None:
    st.warning(samples.SHOP_LABEL)
    with st.form("add"):
        sku = st.text_input("SKU")
        product = st.text_input("Product")
        category = st.text_input("Category")
        amount = st.number_input("Stock", min_value=0.0, value=1.0)
        reorder = st.number_input("Reorder at", min_value=0.0, value=1.0)
        price = st.number_input("Price", min_value=0.0, value=10.0)
        season = st.selectbox("Season tag", ["All year", "Summer", "Monsoon", "Winter", "Term start"])
        if st.form_submit_button("Add product") and sku.strip():
            shell.insert_row(
                "stock",
                {
                    "sku": sku.strip(),
                    "product": product.strip(),
                    "category": category.strip(),
                    "stock": float(amount),
                    "reorder_at": float(reorder),
                    "price": float(price),
                    "season": season,
                    "data_origin": "sample_inventory_not_a_gurugram_shop",
                },
            )
            st.success("Saved in the local stock table.")
    shell.show_table(stock(), file_name="shopsmart_inventory.csv")


def forecast(spec: dict) -> None:
    st.warning(SALES_LABEL)
    metrics = shell.read_metrics()
    st.info(metrics.get("interpretation", "Check the test error before using a forecast."))
    frame = sales().sort_values("week")
    if frame.empty:
        return
    last = frame.iloc[-1]
    previous = frame.iloc[-2] if len(frame) > 1 else last
    row = {
        "units": float(last["units"]),
        "units_lag2": float(previous["units"]),
        "invoices": float(last["invoices"]),
        "month": int(last["week"].month),
    }
    try:
        predicted = shell.score_model("models/reference_weekly_units.joblib", row)
        shell.kpis(
            [
                ("Model next-week units", f"{predicted:,.0f}"),
                ("Latest week units", f"{float(last['units']):,.0f}"),
                ("Test MAE", f"{metrics.get('test_mae', float('nan')):,.0f}"),
            ]
        )
    except Exception as exc:
        st.error(f"The saved model could not score the latest week. {exc}")
    st.warning(metrics.get("limitation", ""))


def alerts(spec: dict) -> None:
    st.warning(samples.SHOP_LABEL)
    frame = stock()
    low = frame[frame["stock"] < frame["reorder_at"]]
    if low.empty:
        st.success("No sample line is under its reorder level.")
    else:
        shell.show_table(low, file_name="shopsmart_low_stock.csv")
    st.caption("These alerts use the sample inventory table. They do not use the UK sales forecast, which should not set a stock quantity.")


def products(spec: dict) -> None:
    st.warning(samples.SHOP_LABEL + " The UK file is weekly totals, not a product ranking.")
    frame = stock()
    if frame.empty:
        return
    frame = frame.copy()
    frame["stock_value"] = frame["stock"] * frame["price"]
    shell.bar_chart(spec, frame["product"], frame["stock_value"].round(0), "Sample stock value (quantity times price)")


def seasons(spec: dict) -> None:
    st.warning(SALES_LABEL)
    frame = sales()
    if frame.empty:
        return
    frame = frame.copy()
    frame["month"] = frame["week"].dt.month
    monthly = frame.groupby("month", as_index=False)["units"].mean()
    shell.bar_chart(spec, monthly["month"], monthly["units"].round(0), "Mean weekly units by month in the reference year")
    st.markdown("**Season tags on the sample inventory**")
    tags = stock()["season"].value_counts()
    shell.bar_chart(spec, tags.index, tags.values, "Sample products by season tag")


def stores(spec: dict) -> None:
    st.info("The reference file is one UK retailer. A second store appears only if you import another weekly CSV with columns week, units, invoices.")
    upload = st.file_uploader("Second weekly file", type="csv")
    if upload is None:
        shell.line_chart(spec, sales(), "week", "units", "The one reference series")
        return
    other = pd.read_csv(upload)
    if not {"week", "units"}.issubset(other.columns):
        st.error("Need week and units.")
        return
    other["week"] = pd.to_datetime(other["week"])
    other["series"] = "Imported file"
    base = sales()[["week", "units"]].copy()
    base["series"] = "UCI reference"
    both = pd.concat([base, other[["week", "units", "series"]]], ignore_index=True)
    shell.line_chart(spec, both, "week", "units", "Two series, kept labelled", "series")


def reports(spec: dict) -> None:
    frame = sales()
    lines = [
        SALES_LABEL,
        f"Weeks: {len(frame)}",
        samples.SHOP_LABEL,
        f"Sample stock lines: {len(stock())}",
        "Do not order stock from the reference forecast. On the test weeks the mean was closer.",
    ]
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Retail reference summary", lines, "shopsmart_report.pdf")
    st.download_button("Export weekly sales", frame.to_csv(index=False).encode("utf-8"), "shopsmart_weeks.csv", "text/csv")


def performance(spec: dict) -> None:
    shell.show_model_card()


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Weekly sales: data/processed/reference_weekly_sales.csv (UCI Online Retail).",
            "Sample inventory: database/local.db table stock.",
            "The saved forecast does not beat the historical mean on the held-out weeks.",
        ],
    )
