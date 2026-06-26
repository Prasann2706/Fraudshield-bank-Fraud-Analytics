-- ============================================================
-- BANK FRAUD & RISK ANALYTICS - DATABASE SCHEMA
-- Project: FraudShield Analytics Platform
-- Author: Analytics Team
-- Date: 2024
-- ============================================================

CREATE DATABASE IF NOT EXISTS bank_analytics;
USE bank_analytics;

-- Customers table
CREATE TABLE customers (
    customer_id     VARCHAR(10) PRIMARY KEY,
    age             INT,
    gender          VARCHAR(10),
    state           VARCHAR(5),
    account_type    VARCHAR(20),
    credit_score    INT,
    account_balance DECIMAL(12,2),
    satisfaction_score DECIMAL(3,1),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Transactions table
CREATE TABLE transactions (
    transaction_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id         VARCHAR(10),
    transaction_date    DATE,
    transaction_amount  DECIMAL(12,2),
    transaction_type    VARCHAR(20),
    channel             VARCHAR(20),
    merchant_category   VARCHAR(30),
    is_fraud            TINYINT(1) DEFAULT 0,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Loans table
CREATE TABLE loans (
    loan_id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id     VARCHAR(10),
    loan_amount     DECIMAL(12,2),
    loan_status     VARCHAR(20),
    loan_default    TINYINT(1) DEFAULT 0,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Fraud alerts table
CREATE TABLE fraud_alerts (
    alert_id            BIGINT AUTO_INCREMENT PRIMARY KEY,
    transaction_id      BIGINT,
    alert_date          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    risk_score          DECIMAL(5,4),
    alert_type          VARCHAR(50),
    status              VARCHAR(20) DEFAULT 'OPEN'
);
