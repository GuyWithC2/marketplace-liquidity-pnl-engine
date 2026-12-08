# marketplace-liquidity-pnl-engine

> A generalized **Two-Sided Marketplace Liquidity, Unit Economics & Product Operations Simulator** built with **DuckDB SQL, Python, Streamlit, and Local Ollama**—calibrated on **Inside Airbnb Barcelona** and **NYC TLC** open benchmarks.

## Business Problem Solved
Two-sided marketplaces lose money in two ways when managing supply and demand with platform-wide averages:
1. **Localized Supply Deficits (`SUPPLY_DEFICIT`):** Specific zones/categories and peak time windows drop below 85% fulfillment, causing unfulfilled orders and buyer churn.
2. **Blanket Promo Burn (`OVER_SUBSIDIZED`):** Over-incentivizing already liquid segments destroys net contribution margin.

This engine partitions any marketplace into granular **`Segment × Time Window`** micro-cells across four consumer verticals:
- **Ride-Hailing & Delivery** *(Glovo, Cabify, Bolt)*
- **Chauffeur & Travel Bookings** *(Blacklane, eDreams ODIGEO)*
- **Short-Term Stays & Hospitality** *(Airbnb Barcelona)*
- **1-on-1 Tutoring & Skills** *(Preply)*

## Quick Start

```bash
git clone https://github.com
cd marketplace-liquidity-pnl-engine
python -m venv venv
# Windows: venv\Scripts\activate | Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

# Generate calibrated multi-vertical dataset (or run python -m src.fetch_open_data for live Airbnb/TLC CSVs)
python -m src.generate_data

# Launch interactive Product & Ops dashboard
streamlit run app.py
```

## Key Limitations & Real-World Guardrails
- **Elasticity & Inter-Temporal Cannibalization:** Peak-hour bonuses can shift provider hours from off-peak windows rather than adding net new supply.
- **Regulatory Constraints (Spain / EU):** Under Spain's *Ley Rider*, delivery platforms cannot mandate shifts for independent contractors; incentives must operate as optional dynamic multipliers or via 3PL fleet partners.
- **Cold-Start Noise:** Low-volume micro-cells require minimum sample thresholds before automated pricing changes.