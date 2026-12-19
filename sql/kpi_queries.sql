-- q1_wait_by_department
SELECT department,
       COUNT(*)                    AS visits,
       ROUND(AVG(wait_minutes), 1) AS avg_wait_min
FROM appointments
WHERE status = 'Completed' AND bad_wait_flag = 0
GROUP BY department
ORDER BY avg_wait_min DESC;

-- q2_wait_by_month
SELECT STRFTIME('%Y-%m', scheduled_time) AS month,
       COUNT(*)                          AS visits,
       ROUND(AVG(wait_minutes), 1)       AS avg_wait_min
FROM appointments
WHERE status = 'Completed' AND bad_wait_flag = 0
GROUP BY month
ORDER BY month;

-- q3_no_show_rate_by_department
SELECT department,
       COUNT(*) AS appointments,
       ROUND(100.0 * SUM(CASE WHEN status = 'No-Show'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS no_show_pct,
       ROUND(100.0 * SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancelled_pct
FROM appointments
GROUP BY department
ORDER BY no_show_pct DESC;

-- q4_readmission_overall
SELECT COUNT(*) AS admissions,
       SUM(is_readmission_30d) AS readmissions_30d,
       ROUND(100.0 * SUM(is_readmission_30d) / COUNT(*), 2) AS readmission_rate_pct
FROM admissions;

-- q5_readmission_by_month
SELECT admit_month,
       COUNT(*) AS admissions,
       SUM(is_readmission_30d) AS readmissions,
       ROUND(100.0 * SUM(is_readmission_30d) / COUNT(*), 2) AS rate_pct
FROM admissions
GROUP BY admit_month
ORDER BY admit_month;

-- q6_wait_by_age_band
SELECT p.age_band,
       COUNT(*)                      AS visits,
       ROUND(AVG(a.wait_minutes), 1) AS avg_wait_min
FROM appointments a
JOIN patients p ON a.patient_key = p.patient_key
WHERE a.status = 'Completed' AND a.bad_wait_flag = 0
GROUP BY p.age_band
ORDER BY p.age_band;

-- q7_billing_by_status
SELECT payment_status,
       COUNT(*)                 AS bills,
       ROUND(SUM(amount), 2)    AS total_amount,
       SUM(amount_missing)      AS bills_missing_amount
FROM billing
GROUP BY payment_status
ORDER BY total_amount DESC;

