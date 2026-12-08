from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

VERTICAL_CONFIGS = {
    "mobility_delivery": {
        "label": "Ride-Hailing & Delivery (Glovo / Cabify / Bolt)",
        "segments": ["BCN - Eixample", "BCN - Ciutat Vella", "BCN - Sant Martí (22@)", "MAD - Centro", "MAD - Salamanca", "BCN - L'Hospitalet"],
        "windows": ["Weekday Lunch (13:00-15:00)", "Fri Dinner (20:00-22:30)", "Sat Night Peak (22:00-02:00)", "Rainy Commute Surge", "Tue Off-Peak (16:00-18:00)", "Sun Evening Orders"],
        "base_supply": 140,
        "aov_eur": 19.50,
        "take_rate": 0.24,
        "unit_incentive_eur": 2.80,
    },
    "travel_chauffeur": {
        "label": "Chauffeur & Travel Bookings (Blacklane / eDreams)",
        "segments": ["BCN Airport (BCN-T1) Corridor", "MAD Barajas (T4) Executive", "BCN Cruise Port Transfers", "Costa Brava Private Transfer", "Fira Barcelona Congress Route", "MAD Atocha Rail-Air Link"],
        "windows": ["Mon Morning Business Wave", "Thu Evening Exec Departures", "Sun Flight Arrival Wave", "Congress / Mobile World Peak", "Midweek Off-Peak", "Early Red-Eye (05:00-07:00)"],
        "base_supply": 55,
        "aov_eur": 72.00,
        "take_rate": 0.22,
        "unit_incentive_eur": 6.50,
    },
    "hospitality_stays": {
        "label": "Short-Term Stays & Hospitality (Airbnb Barcelona)",
        "segments": ["Eixample - Entire Home", "Ciutat Vella - Boutique", "Gràcia - Local Stays", "Sant Martí / Poblenou", "Sants-Montjuïc", "Barceloneta Beachfront"],
        "windows": ["Fri-Sun Weekend Peak", "Summer High Season", "Congress / Event Dates", "Midweek Corporate Stay", "Shoulder Season Thu-Sun", "Winter Off-Peak Mon-Wed"],
        "base_supply": 320,
        "aov_eur": 148.00,
        "take_rate": 0.15,
        "unit_incentive_eur": 8.00,
    },
    "tutoring_services": {
        "label": "1-on-1 Tutoring & Skills (Preply)",
        "segments": ["Business English (B2/C1)", "Spanish for Expats (A1-B1)", "Python & SQL Interview Prep", "German Relocation Prep", "IELTS / TOEFL Exam Prep", "Kids Math & Coding"],
        "windows": ["Weekday 18:00-21:00 CET", "US East Coast Evening Overlap", "Sunday Booking Surge", "Lunch Break 13:00-14:00", "Saturday Morning Slots", "Friday Late Afternoon"],
        "base_supply": 110,
        "aov_eur": 24.00,
        "take_rate": 0.25,
        "unit_incentive_eur": 3.20,
    },
}

def generate_marketplace_dataset(seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    rows = []

    for vertical_key, cfg in VERTICAL_CONFIGS.items():
        for seg in cfg["segments"]:
            for win in cfg["windows"]:
                # Simulate realistic micro-cell imbalances (Deficit vs Over-Subsidized vs Healthy vs Low Demand)
                regime = np.random.choice(
                    ["DEFICIT", "OVER_SUBSIDIZED", "HEALTHY", "LOW_DEMAND"],
                    p=[0.30, 0.22, 0.35, 0.13]
                )

                supply = int(cfg["base_supply"] * np.random.uniform(0.7, 1.3))

                if regime == "DEFICIT":
                    demand = int(supply * np.random.uniform(1.35, 1.85))
                    fulfillment_rate = np.random.uniform(0.68, 0.83)
                    incentive_mult = np.random.uniform(0.8, 1.2)
                elif regime == "OVER_SUBSIDIZED":
                    demand = int(supply * np.random.uniform(0.85, 1.05))
                    fulfillment_rate = np.random.uniform(0.95, 0.99)
                    incentive_mult = np.random.uniform(2.2, 3.1)  # Excessive bonus/promo burn
                elif regime == "HEALTHY":
                    demand = int(supply * np.random.uniform(0.95, 1.18))
                    fulfillment_rate = np.random.uniform(0.91, 0.97)
                    incentive_mult = np.random.uniform(0.6, 1.0)
                else:  # LOW_DEMAND
                    demand = int(supply * np.random.uniform(0.35, 0.60))
                    fulfillment_rate = np.random.uniform(0.88, 0.96)
                    incentive_mult = np.random.uniform(0.4, 0.8)

                fulfilled = min(supply, int(round(demand * fulfillment_rate)))
                unfulfilled = max(0, demand - fulfilled)
                aov = round(cfg["aov_eur"] * np.random.uniform(0.9, 1.15), 2)
                incentive_spend = round(fulfilled * cfg["unit_incentive_eur"] * incentive_mult, 2)

                rows.append({
                    "vertical": vertical_key,
                    "vertical_label": cfg["label"],
                    "market_segment": seg,
                    "time_window": win,
                    "available_supply": supply,
                    "demand_requests": demand,
                    "fulfilled_orders": fulfilled,
                    "unfulfilled_orders": unfulfilled,
                    "avg_order_value_eur": aov,
                    "take_rate_pct": cfg["take_rate"],
                    "incentive_spend_eur": incentive_spend,
                })

    df = pd.DataFrame(rows)
    out_path = DATA_DIR / "sample_marketplace.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} micro-cells across 4 consumer verticals -> {out_path}")
    return df

if __name__ == "__main__":
    generate_marketplace_dataset()