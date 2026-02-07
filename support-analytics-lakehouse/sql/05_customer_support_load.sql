-- Customers generating the highest support load

SELECT
  c.customer_name,
  c.plan,
  c.industry,
  COUNT(*)                                 AS ticket_count,
  ROUND(AVG(f.resolution_time_minutes), 1) AS avg_resolution_minutes,
  ROUND(
    (SUM(f.sla_met_flag)::numeric / COUNT(*)) * 100,
    2
  ) AS sla_compliance_pct
FROM dw.fact_support_ticket f
JOIN dw.dim_customer c
  ON c.customer_key = f.customer_key
GROUP BY c.customer_name, c.plan, c.industry
HAVING COUNT(*) > 20
ORDER BY ticket_count DESC;
