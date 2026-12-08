WITH cell_metrics AS (
    SELECT
        vertical,
        vertical_label,
        market_segment,
        time_window,
        available_supply,
        demand_requests,
        take_rate_pct,
        fulfilled_orders,
        unfulfilled_orders,
        ROUND(100.0 * fulfilled_orders / NULLIF(demand_requests, 0), 1) AS fulfillment_rate_pct,
        ROUND(1.0 * available_supply / NULLIF(demand_requests, 0), 2) AS supply_demand_ratio,
        ROUND(fulfilled_orders * avg_order_value_eur, 2) AS gross_booking_value_eur,
        ROUND(fulfilled_orders * avg_order_value_eur * take_rate_pct, 2) AS gross_take_revenue_eur,
        incentive_spend_eur,
        ROUND((fulfilled_orders * avg_order_value_eur * take_rate_pct) - incentive_spend_eur, 2) AS net_contribution_eur,
        ROUND(unfulfilled_orders * avg_order_value_eur * take_rate_pct, 2) AS lost_revenue_opportunity_eur
    FROM '{{CSV_PATH}}'
)
SELECT
    *,
    CASE
        WHEN fulfillment_rate_pct < 85.0 AND supply_demand_ratio < 0.85 THEN 'SUPPLY_DEFICIT'
        WHEN net_contribution_eur < 0 AND fulfillment_rate_pct >= 90.0 THEN 'OVER_SUBSIDIZED'
        WHEN supply_demand_ratio > 1.50 AND fulfillment_rate_pct >= 85.0 THEN 'LOW_DEMAND'
        ELSE 'HEALTHY_LIQUIDITY'
    END AS liquidity_quadrant
FROM cell_metrics
ORDER BY lost_revenue_opportunity_eur DESC;