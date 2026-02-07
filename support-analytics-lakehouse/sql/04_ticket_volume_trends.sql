-- Ticket volume trends over time

SELECT
  d.calendar_date,
  COUNT(*) AS ticket_volume
FROM dw.fact_support_ticket f
JOIN dw.dim_date d
  ON d.date_key = f.date_key
GROUP BY d.calendar_date
ORDER BY d.calendar_date;
