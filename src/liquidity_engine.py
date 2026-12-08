from pathlib import Path
import duckdb
import pandas as pd
from src.generate_data import generate_marketplace_dataset

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "sample_marketplace.csv"
SQL_PATH = BASE_DIR / "sql" / "liquidity_unit_economics.sql"

def ensure_data() -> Path:
    if not DATA_PATH.exists():
        generate_marketplace_dataset()
    return DATA_PATH

def load_liquidity_mart(vertical: str | None = None) -> pd.DataFrame:
    csv_path = ensure_data()
    sql_template = SQL_PATH.read_text(encoding="utf-8")
    query = sql_template.replace("{{CSV_PATH}}", csv_path.as_posix())
    df = duckdb.query(query).to_df()
    if vertical and vertical != "ALL":
        df = df[df["vertical"] == vertical].reset_index(drop=True)
    return df

def simulate_intervention(
    df: pd.DataFrame,
    deficit_bonus_pct: float = 15.0,
    oversubsidized_cut_pct: float = 30.0,
    take_rate_delta_pct: float = 0.0,
) -> dict:
    """
    Simulate targeted Product & Ops interventions:
    1. Increase supply incentives in SUPPLY_DEFICIT cells (lifts supply & fulfillment with diminishing returns).
    2. Cut wasteful promo burn in OVER_SUBSIDIZED cells (preserves fulfillment while restoring margin).
    3. Adjust platform take-rate / service fee.
    """
    sim = df.copy()

    # Baseline totals
    base_gbv = sim["gross_booking_value_eur"].sum()
    base_net = sim["net_contribution_eur"].sum()
    base_fulfillment = sim["fulfilled_orders"].sum() / max(1, sim["demand_requests"].sum()) * 100

    # 1. Supply Deficit Intervention (elasticity: +10% bonus -> +6% supply up to demand cap)
    deficit_mask = sim["liquidity_quadrant"] == "SUPPLY_DEFICIT"
    supply_lift = 1.0 + (deficit_bonus_pct / 100.0) * 0.60
    new_supply = (sim.loc[deficit_mask, "available_supply"] * supply_lift).round().astype(int)
    new_fulfilled = new_supply.clip(upper=sim.loc[deficit_mask, "demand_requests"])

    sim.loc[deficit_mask, "fulfilled_orders"] = new_fulfilled
    sim.loc[deficit_mask, "incentive_spend_eur"] *= (1.0 + deficit_bonus_pct / 100.0)

    # 2. Over-Subsidized Margin Recovery (cut excess promos with minor 1.5% volume sensitivity)
    over_mask = sim["liquidity_quadrant"] == "OVER_SUBSIDIZED"
    sim.loc[over_mask, "incentive_spend_eur"] *= (1.0 - oversubsidized_cut_pct / 100.0)
    sim.loc[over_mask, "fulfilled_orders"] = (
        sim.loc[over_mask, "fulfilled_orders"] * (1.0 - (oversubsidized_cut_pct / 100.0) * 0.05)
    ).round().astype(int)

    # Recompute financials
    effective_take_rate = (sim["take_rate_pct"] + take_rate_delta_pct / 100.0).clip(lower=0.05, upper=0.45)
    avg_order_val = sim["gross_booking_value_eur"] / sim["fulfilled_orders"].replace(0, 1)
    sim["sim_gbv_eur"] = sim["fulfilled_orders"] * avg_order_val
    sim["sim_net_eur"] = (sim["sim_gbv_eur"] * effective_take_rate) - sim["incentive_spend_eur"]

    sim_gbv = sim["sim_gbv_eur"].sum()
    sim_net = sim["sim_net_eur"].sum()
    sim_fulfillment = sim["fulfilled_orders"].sum() / max(1, sim["demand_requests"].sum()) * 100

    return {
        "base_gbv_eur": round(base_gbv, 2),
        "sim_gbv_eur": round(sim_gbv, 2),
        "gbv_delta_eur": round(sim_gbv - base_gbv, 2),
        "base_net_eur": round(base_net, 2),
        "sim_net_eur": round(sim_net, 2),
        "net_delta_eur": round(sim_net - base_net, 2),
        "base_fulfillment_pct": round(base_fulfillment, 1),
        "sim_fulfillment_pct": round(sim_fulfillment, 1),
        "fulfillment_delta_pct": round(sim_fulfillment - base_fulfillment, 1),
    }