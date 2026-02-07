-- SLA compliance by team, issue, and customer plan

SELECT
  d.year,
  d.month,
  a.team,
  i.issue_type,
  c.plan,
  COUNT(*)              AS total_tickets,
  SUM(f.sla_met_flag)   AS sla_met_tickets,
  ROUND(
    (SUM(f.sla_met_flag)::numeric / COUNT(*)) * 100,
    2
  ) AS sla_compliance_pct
FROM dw.fact_support_ticket f
JOIN dw.dim_date d     ON d.date_key = f.date_key
JOIN dw.dim_agent a    ON a.agent_key = f.agent_key
JOIN dw.dim_issue i    ON i.issue_key = f.issue_key
JOIN dw.dim_customer c ON c.customer_key = f.customer_key
GROUP BY d.year, d.month, a.team, i.issue_type, c.plan
ORDER BY d.year DESC, d.month DESC, sla_compliance_pct ASC;
