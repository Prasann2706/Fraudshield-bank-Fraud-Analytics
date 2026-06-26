import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

N = 5000

# Customer demographics
customer_ids = [f"CUST{str(i).zfill(5)}" for i in range(1, N+1)]
ages = np.random.randint(18, 80, N)
genders = np.random.choice(['Male', 'Female'], N)
states = np.random.choice(['CA','NY','TX','FL','IL','PA','OH','GA','NC','MI'], N)
account_types = np.random.choice(['Savings','Checking','Premium','Business'], N, p=[0.35,0.40,0.15,0.10])
credit_scores = np.clip(np.random.normal(680, 80, N).astype(int), 300, 850)
account_balance = np.round(np.random.exponential(15000, N), 2)

# Transaction data
start_date = datetime(2024, 1, 1)
dates = [start_date + timedelta(days=random.randint(0,364)) for _ in range(N)]
transaction_amounts = np.round(np.random.exponential(250, N), 2)
transaction_types = np.random.choice(['Purchase','Transfer','Withdrawal','Deposit','Online'], N, p=[0.30,0.20,0.15,0.25,0.10])
channels = np.random.choice(['Mobile','ATM','Branch','Online','POS'], N)
merchant_categories = np.random.choice(['Retail','Food','Travel','Healthcare','Entertainment','Utility','Other'], N)

# Fraud labels (imbalanced: ~5% fraud)
fraud_proba = np.zeros(N)
fraud_proba += (transaction_amounts > 800) * 0.15
fraud_proba += (credit_scores < 550) * 0.10
fraud_proba += (np.array(transaction_types) == 'Transfer') * 0.05
fraud_proba += np.random.normal(0, 0.02, N)
fraud_proba = np.clip(fraud_proba, 0, 1)
is_fraud = (np.random.random(N) < fraud_proba).astype(int)

# Loan data
loan_amounts = np.where(np.random.random(N) > 0.4, np.round(np.random.exponential(20000, N), 2), 0)
loan_default = np.where(loan_amounts > 0, (np.random.random(N) < (0.05 + (850 - credit_scores)/850 * 0.2)).astype(int), 0)
loan_status = np.where(loan_amounts == 0, 'No Loan', np.where(loan_default == 1, 'Defaulted', 'Active'))

# Customer Satisfaction Score
satisfaction = np.clip(np.random.normal(7.2, 1.5, N), 1, 10).round(1)

df = pd.DataFrame({
    'customer_id': customer_ids,
    'age': ages,
    'gender': genders,
    'state': states,
    'account_type': account_types,
    'credit_score': credit_scores,
    'account_balance': account_balance,
    'transaction_date': [d.strftime('%Y-%m-%d') for d in dates],
    'transaction_amount': transaction_amounts,
    'transaction_type': transaction_types,
    'channel': channels,
    'merchant_category': merchant_categories,
    'is_fraud': is_fraud,
    'loan_amount': loan_amounts,
    'loan_status': loan_status,
    'loan_default': loan_default,
    'satisfaction_score': satisfaction
})

df.to_csv('/home/claude/bank-fraud-analytics/data/raw/bank_transactions.csv', index=False)
print(f"Generated {N} records")
print(f"Fraud rate: {is_fraud.mean():.1%}")
print(f"Loan default rate: {(loan_default[loan_amounts>0]).mean():.1%}")
print(df.head(3))
