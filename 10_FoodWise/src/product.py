"""FoodWise. Menu, sales, waste, and stock are a labelled sample canteen, not school sales."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from src import samples, shell
from src.spec import SPEC

MENUS = [
    "Food Operations Dashboard",
    "Daily Menu",
    "Sales and Consumption",
    "Food Waste Tracker",
    "Demand Forecast",
    "Inventory Management",
    "Menu Analytics",
    "Waste Reduction",
    "Trends",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    _seed()
    shell.launch(
        SPEC,
        [
            ("Food Operations Dashboard", dashboard),
            ("Daily Menu", menu_page),
            ("Sales and Consumption", sales_page),
            ("Food Waste Tracker", waste_page),
            ("Demand Forecast", forecast),
            ("Inventory Management", inventory_page),
            ("Menu Analytics", analytics),
            ("Waste Reduction", reduction),
            ("Trends", trends),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def _seed() -> None:
    shell.ensure_table("menu_items", {"item": "TEXT", "meal": "TEXT", "veg": "TEXT", "data_origin": "TEXT"})
    shell.ensure_table(
        "consumption",
        {"day": "TEXT", "item": "TEXT", "prepared": "INTEGER", "served": "INTEGER", "waste_portions": "INTEGER", "data_origin": "TEXT"},
    )
    shell.ensure_table("inventory", {"item": "TEXT", "unit": "TEXT", "stock": "REAL", "reorder_at": "REAL", "data_origin": "TEXT"})
    demo = samples.canteen_demonstration()
    if shell.read_table("menu_items").empty:
        for row in demo["menu"].to_dict("records"):
            shell.insert_row("menu_items", {"item": row["item"], "meal": row["meal"], "veg": row["veg"], "data_origin": row["data_origin"]})
    if shell.read_table("consumption").empty:
        for row in demo["sales"].to_dict("records"):
            shell.insert_row(
                "consumption",
                {
                    "day": str(pd.to_datetime(row["day"]).date()),
                    "item": row["item"],
                    "prepared": int(row["prepared"]),
                    "served": int(row["served"]),
                    "waste_portions": int(row["waste_portions"]),
                    "data_origin": row["data_origin"],
                },
            )
    if shell.read_table("inventory").empty:
        for row in demo["inventory"].to_dict("records"):
            shell.insert_row(
                "inventory",
                {
                    "item": row["item"],
                    "unit": row["unit"],
                    "stock": float(row["stock"]),
                    "reorder_at": float(row["reorder_at"]),
                    "data_origin": row["data_origin"],
                },
            )


def sales() -> pd.DataFrame:
    frame = shell.read_table("consumption")
    if not frame.empty:
        frame["day"] = pd.to_datetime(frame["day"])
    return frame


def dashboard(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    frame = sales()
    shell.kpis(
        [
            ("Menu items", str(len(shell.read_table("menu_items")))),
            ("Served portions", f"{int(frame['served'].sum())}"),
            ("Waste portions", f"{int(frame['waste_portions'].sum())}"),
            ("Low-stock lines", str((shell.read_table("inventory")["stock"] < shell.read_table("inventory")["reorder_at"]).sum())),
        ]
    )
    daily = frame.groupby("day", as_index=False)["served"].sum()
    shell.line_chart(spec, daily, "day", "served", "Sample portions served by day")


def menu_page(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    with st.form("add_item"):
        item = st.text_input("Dish")
        meal = st.selectbox("Meal", ["Breakfast", "Lunch", "Snack"])
        veg = st.selectbox("Vegetarian", ["yes", "no"])
        if st.form_submit_button("Add to menu") and item.strip():
            shell.insert_row("menu_items", {"item": item.strip(), "meal": meal, "veg": veg, "data_origin": "sample_canteen_not_school_sales"})
            st.success("Added to the local menu table.")
    shell.show_table(shell.read_table("menu_items"), file_name="foodwise_menu.csv")


def sales_page(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    frame = sales()
    item = st.selectbox("Dish", ["All"] + sorted(frame["item"].unique()))
    if item != "All":
        frame = frame[frame["item"] == item]
    shell.show_table(frame.sort_values("day", ascending=False), file_name="foodwise_sales.csv")
    with st.form("add_sale"):
        day = st.date_input("Day")
        dish = st.text_input("Dish name")
        prepared = st.number_input("Prepared", min_value=0, value=40)
        served = st.number_input("Served", min_value=0, value=30)
        if st.form_submit_button("Save a record") and dish.strip():
            shell.insert_row(
                "consumption",
                {
                    "day": str(day),
                    "item": dish.strip(),
                    "prepared": int(prepared),
                    "served": int(served),
                    "waste_portions": max(int(prepared) - int(served), 0),
                    "data_origin": "sample_canteen_not_school_sales",
                },
            )
            st.success("Saved in the local database.")


def waste_page(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    frame = sales()
    by_item = frame.groupby("item", as_index=False)["waste_portions"].sum().sort_values("waste_portions", ascending=False)
    shell.bar_chart(spec, by_item["item"], by_item["waste_portions"], "Sample waste portions by dish")
    shell.show_table(by_item, file_name="foodwise_waste.csv")


def forecast(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL + " Do not order real food from this forecast.")
    frame = sales().sort_values(["item", "day"])
    item = st.selectbox("Dish", sorted(frame["item"].unique()))
    one = frame[frame["item"] == item].copy()
    one["next_served"] = one["served"].shift(-1)
    usable = one.dropna()
    if len(usable) < 8:
        st.info("Not enough sample days for this dish.")
        return
    cut = int(len(usable) * 0.8)
    train, test = usable.iloc[:cut], usable.iloc[cut:]
    model = LinearRegression().fit(train[["served"]], train["next_served"])
    predicted = model.predict(test[["served"]])
    baseline = [train["next_served"].mean()] * len(test)
    shell.kpis(
        [
            ("Test MAE", f"{mean_absolute_error(test['next_served'], predicted):.2f}"),
            ("Mean baseline MAE", f"{mean_absolute_error(test['next_served'], baseline):.2f}"),
        ]
    )
    shell.line_chart(spec, one, "day", "served", f"Sample served portions — {item}")


def inventory_page(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    stock = shell.read_table("inventory")
    low = stock[stock["stock"] < stock["reorder_at"]]
    if low.empty:
        st.success("No sample line is below its reorder level.")
    else:
        st.error("Sample lines below the reorder level")
        shell.show_table(low, file_name="foodwise_low_stock.csv")
    with st.form("stock"):
        item = st.text_input("Item")
        unit = st.text_input("Unit", value="kg")
        amount = st.number_input("Stock", min_value=0.0, value=1.0)
        reorder = st.number_input("Reorder at", min_value=0.0, value=1.0)
        if st.form_submit_button("Add stock line") and item.strip():
            shell.insert_row(
                "inventory",
                {"item": item.strip(), "unit": unit, "stock": float(amount), "reorder_at": float(reorder), "data_origin": "sample_canteen_not_school_sales"},
            )
            st.success("Saved.")
    shell.show_table(stock, file_name="foodwise_inventory.csv")


def analytics(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    frame = sales()
    totals = frame.groupby("item", as_index=False)["served"].sum().sort_values("served", ascending=False)
    shell.bar_chart(spec, totals["item"], totals["served"], "Sample portions served")
    menu = shell.read_table("menu_items")
    shell.show_table(menu, file_name="foodwise_menu_analytics.csv")


def reduction(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    frame = sales()
    totals = frame.groupby("item")[["prepared", "waste_portions"]].sum()
    totals["waste_share"] = (totals["waste_portions"] / totals["prepared"].replace(0, pd.NA)).round(3)
    totals = totals.sort_values("waste_share", ascending=False)
    st.markdown("Prepare closer to the served amount for the dish with the highest waste share in this sample.")
    shell.show_table(totals.reset_index(), file_name="foodwise_waste_share.csv")
    st.caption("This suggestion follows the sample arithmetic. It is not a change to a real canteen.")


def trends(spec: dict) -> None:
    st.warning(samples.CANTEEN_LABEL)
    daily = sales().groupby("day", as_index=False)[["served", "waste_portions"]].sum()
    shell.line_chart(spec, daily, "day", "waste_portions", "Sample waste portions by day")
    shell.line_chart(spec, daily, "day", "served", "Sample served portions by day")


def reports(spec: dict) -> None:
    frame = sales()
    lines = [
        samples.CANTEEN_LABEL,
        f"Consumption rows: {len(frame)}",
        f"Served: {int(frame['served'].sum())}",
        f"Waste portions: {int(frame['waste_portions'].sum())}",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Sample canteen summary", lines, "foodwise_report.pdf")
    shell.show_table(frame, file_name="foodwise_report.csv")


def performance(spec: dict) -> None:
    st.info("There is no saved city or school model. The forecast page fits a one-feature regression on the sample series and shows its MAE beside the mean baseline.")
    st.caption(samples.CANTEEN_LABEL)


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Sample rows live in database/local.db after the first launch.",
            "CSV copies: data/sample/sample_menu.csv, sample_consumption.csv, sample_inventory.csv",
            "Do not describe these figures as the school canteen.",
        ],
    )
