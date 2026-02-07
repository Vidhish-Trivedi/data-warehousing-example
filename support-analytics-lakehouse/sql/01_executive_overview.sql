-- Executive overview: monthly KPIs

SELECT
  d.year,
  d.month,
  COUNT(*)                                 AS total_tickets,
  ROUND(AVG(f.resolution_time_minutes), 1) AS avg_resolution_minutes,
  ROUND(
    (SUM(f.sla_met_flag)::numeric / COUNT(*)) * 100,
    2
  ) AS sla_compliance_pct
FROM dw.fact_support_ticket f
JOIN dw.dim_date d
  ON d.date_key = f.date_key
GROUP BY d.year, d.month
ORDER BY d.year DESC, d.month DESC;
