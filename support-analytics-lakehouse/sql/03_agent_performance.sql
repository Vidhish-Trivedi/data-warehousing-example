-- Agent productivity and SLA performance

SELECT
  a.agent_name,
  a.team,
  COUNT(*)                                 AS tickets_handled,
  ROUND(AVG(f.resolution_time_minutes), 1) AS avg_resolution_minutes,
  ROUND(
    (SUM(f.sla_met_flag)::numeric / COUNT(*)) * 100,
    2
  ) AS sla_compliance_pct
FROM dw.fact_support_ticket f
JOIN dw.dim_agent a
  ON a.agent_key = f.agent_key
GROUP BY a.agent_name, a.team
HAVING COUNT(*) > 50
ORDER BY sla_compliance_pct DESC, tickets_handled DESC;
