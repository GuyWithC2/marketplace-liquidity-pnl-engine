import json
import requests
import pandas as pd

OLLAMA_URL = "http://localhost:11434/api/generate"

def generate_product_ops_memo(df: pd.DataFrame, model: str = "llama3.2") -> str:
    deficits = df[df["liquidity_quadrant"] == "SUPPLY_DEFICIT"].head(3)
    oversub = df[df["liquidity_quadrant"] == "OVER_SUBSIDIZED"].head(2)

    if deficits.empty and oversub.empty:
        return "All marketplace micro-cells are within healthy liquidity and margin thresholds. Zero LLM tokens spent."

    payload = {
        "top_supply_deficits": deficits[
            ["vertical", "market_segment", "time_window", "fulfillment_rate_pct", "supply_demand_ratio", "lost_revenue_opportunity_eur"]
        ].to_dict(orient="records"),
        "top_margin_leaks": oversub[
            ["vertical", "market_segment", "time_window", "fulfillment_rate_pct", "incentive_spend_eur", "net_contribution_eur"]
        ].to_dict(orient="records"),
    }

    prompt = f"""
You are a Senior Marketplace Product Operations Lead.
Analyze these SQL-verified marketplace bottlenecks:

{json.dumps(payload, indent=2)}

Write a crisp, executive Product & Ops Action Memo (under 200 words) with:
1. **Priority Liquidity Bottlenecks**: Which segments/windows are losing the most revenue and why.
2. **Margin Recovery Actions**: Where to cut over-subsidized incentive burn immediately.
3. **Product & Ops Recommendations**: Specific levers (shift/slot multipliers, dynamic pricing, onboarding reallocation, and EU/Spain compliance guardrails).
Use only the exact figures provided above.
"""

    try:
        r = requests.post(OLLAMA_URL, json={"model": model, "prompt": prompt, "stream": False}, timeout=25)
        r.raise_for_status()
        return r.json().get("response", "").strip()
    except Exception:
        lines = ["**[Offline Fallback — Local Ollama Not Running]**\n", "**Top Revenue-Losing Supply Deficits:**"]
        for _, row in deficits.iterrows():
            lines.append(
                f"- **{row['market_segment']} ({row['time_window']})**: Fulfillment {row['fulfillment_rate_pct']}% "
                f"(S/D Ratio: {row['supply_demand_ratio']}) → **€{row['lost_revenue_opportunity_eur']:,.2f}** lost take-rate revenue."
            )
        if not oversub.empty:
            lines.append("\n**Top Over-Subsidized Margin Leaks:**")
            for _, row in oversub.iterrows():
                lines.append(
                    f"- **{row['market_segment']} ({row['time_window']})**: Net margin **€{row['net_contribution_eur']:,.2f}** "
                    f"(Incentive burn: €{row['incentive_spend_eur']:,.2f}) — reduce promo multiplier."
                )
        return "\n".join(lines)