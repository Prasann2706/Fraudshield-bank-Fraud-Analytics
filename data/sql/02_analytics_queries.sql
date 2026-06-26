-- ============================================================
-- BANK ANALYTICS - KEY BUSINESS QUERIES
-- ============================================================

-- 1. FRAUD OVERVIEW SUMMARY
SELECT 
    COUNT(*) AS total_transactions,
    SUM(is_fraud) AS fraud_count,
    ROUND(SUM(is_fraud)*100.0/COUNT(*), 2) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN transaction_amount ELSE 0 END), 2) AS fraud_amount_lost
FROM transactions;

-- 2. FRAUD BY TRANSACTION TYPE
SELECT 
    transaction_type,
    COUNT(*) AS total,
    SUM(is_fraud) AS fraud_count,
    ROUND(AVG(is_fraud)*100, 2) AS fraud_rate_pct,
    ROUND(AVG(transaction_amount), 2) AS avg_txn_amount
FROM transactions
GROUP BY transaction_type
ORDER BY fraud_rate_pct DESC;

-- 3. HIGH-RISK CUSTOMERS (Credit Score < 550 + Fraud Activity)
SELECT 
    c.customer_id,
    c.credit_score,
    c.account_type,
    c.state,
    COUNT(t.transaction_id) AS txn_count,
    SUM(t.is_fraud) AS fraud_count,
    ROUND(SUM(t.transaction_amount), 2) AS total_spent,
    l.loan_status
FROM customers c
LEFT JOIN transactions t ON c.customer_id = t.customer_id
LEFT JOIN loans l ON c.customer_id = l.customer_id
WHERE c.credit_score < 550
GROUP BY c.customer_id, c.credit_score, c.account_type, c.state, l.loan_status
HAVING fraud_count > 0
ORDER BY fraud_count DESC
LIMIT 20;

-- 4. MONTHLY FRAUD TREND
SELECT 
    DATE_FORMAT(transaction_date, '%Y-%m') AS month,
    COUNT(*) AS total_txn,
    SUM(is_fraud) AS fraud_cases,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN transaction_amount ELSE 0 END), 2) AS fraud_value
FROM transactions
GROUP BY month
ORDER BY month;

-- 5. FRAUD BY CHANNEL
SELECT 
    channel,
    COUNT(*) AS transactions,
    SUM(is_fraud) AS fraud_count,
    ROUND(AVG(is_fraud)*100, 2) AS fraud_rate_pct,
    ROUND(AVG(transaction_amount), 2) AS avg_amount
FROM transactions
GROUP BY channel
ORDER BY fraud_rate_pct DESC;

-- 6. LOAN DEFAULT RISK SEGMENTATION
SELECT 
    CASE 
        WHEN c.credit_score >= 750 THEN 'Excellent (750+)'
        WHEN c.credit_score >= 670 THEN 'Good (670-749)'
        WHEN c.credit_score >= 580 THEN 'Fair (580-669)'
        ELSE 'Poor (<580)'
    END AS credit_tier,
    COUNT(*) AS customer_count,
    ROUND(AVG(l.loan_amount), 2) AS avg_loan,
    SUM(l.loan_default) AS defaults,
    ROUND(AVG(l.loan_default)*100, 2) AS default_rate_pct
FROM customers c
JOIN loans l ON c.customer_id = l.customer_id
WHERE l.loan_amount > 0
GROUP BY credit_tier
ORDER BY default_rate_pct DESC;

-- 7. TOP STATES BY FRAUD EXPOSURE
SELECT 
    c.state,
    COUNT(DISTINCT c.customer_id) AS customers,
    SUM(t.is_fraud) AS fraud_incidents,
    ROUND(SUM(CASE WHEN t.is_fraud=1 THEN t.transaction_amount ELSE 0 END),2) AS fraud_exposure,
    ROUND(AVG(c.credit_score),0) AS avg_credit_score
FROM customers c
JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY c.state
ORDER BY fraud_exposure DESC;

-- 8. CUSTOMER LIFETIME VALUE WITH RISK SCORE
SELECT 
    c.customer_id,
    c.account_type,
    c.credit_score,
    ROUND(c.account_balance, 2) AS balance,
    ROUND(SUM(t.transaction_amount), 2) AS lifetime_txn_value,
    COUNT(t.transaction_id) AS txn_count,
    SUM(t.is_fraud) AS fraud_incidents,
    ROUND(c.satisfaction_score, 1) AS satisfaction,
    CASE 
        WHEN SUM(t.is_fraud) = 0 AND c.credit_score > 700 THEN 'Low Risk'
        WHEN SUM(t.is_fraud) <= 1 AND c.credit_score > 580 THEN 'Medium Risk'
        ELSE 'High Risk'
    END AS risk_category
FROM customers c
JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.account_type, c.credit_score, c.account_balance, c.satisfaction_score
ORDER BY lifetime_txn_value DESC
LIMIT 50;
