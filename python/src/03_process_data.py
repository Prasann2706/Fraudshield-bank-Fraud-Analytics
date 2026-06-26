"""
Bank Fraud Analytics - Data Processing & KPI Computation
"""
import pandas as pd
import numpy as np

df = pd.read_csv('/home/claude/bank-fraud-analytics/data/raw/bank_transactions.csv')
scored = pd.read_csv('/home/claude/bank-fraud-analytics/data/processed/scored_transactions.csv')
df['transaction_date'] = pd.to_datetime(df['transaction_date'])
df['month'] = df['transaction_date'].dt.strftime('%Y-%m')
df['quarter'] = df['transaction_date'].dt.to_period('Q').astype(str)

# KPI Summary
kpi = {
    'total_transactions': len(df),
    'total_txn_value': round(df['transaction_amount'].sum(), 2),
    'fraud_count': int(df['is_fraud'].sum()),
    'fraud_rate_pct': round(df['is_fraud'].mean() * 100, 2),
    'fraud_value': round(df[df['is_fraud']==1]['transaction_amount'].sum(), 2),
    'avg_credit_score': round(df['credit_score'].mean(), 1),
    'total_customers': df['customer_id'].nunique(),
    'loan_defaults': int(df['loan_default'].sum()),
    'loan_default_rate': round(df[df['loan_amount']>0]['loan_default'].mean()*100, 2),
    'avg_satisfaction': round(df['satisfaction_score'].mean(), 2),
    'high_risk_customers': int((scored['risk_label'].isin(['High','Critical'])).sum()),
    'total_balance': round(df['account_balance'].sum(), 2)
}
pd.DataFrame([kpi]).to_csv('/home/claude/bank-fraud-analytics/data/processed/kpi_summary.csv', index=False)

# Monthly summary
monthly = df.groupby('month').agg(
    transactions=('is_fraud','count'),
    fraud_cases=('is_fraud','sum'),
    txn_value=('transaction_amount','sum'),
    fraud_value=('transaction_amount', lambda x: x[df.loc[x.index,'is_fraud']==1].sum()),
    avg_credit=('credit_score','mean')
).reset_index()
monthly['fraud_rate'] = monthly['fraud_cases'] / monthly['transactions'] * 100
monthly.to_csv('/home/claude/bank-fraud-analytics/data/processed/monthly_summary.csv', index=False)

# Channel summary
channel = df.groupby('channel').agg(
    transactions=('is_fraud','count'),
    fraud_cases=('is_fraud','sum'),
    avg_amount=('transaction_amount','mean')
).reset_index()
channel['fraud_rate'] = channel['fraud_cases'] / channel['transactions'] * 100
channel.to_csv('/home/claude/bank-fraud-analytics/data/processed/channel_summary.csv', index=False)

# State summary
state_s = df.groupby('state').agg(
    customers=('customer_id','nunique'),
    fraud_cases=('is_fraud','sum'),
    txn_value=('transaction_amount','sum'),
    avg_credit=('credit_score','mean')
).reset_index()
state_s.to_csv('/home/claude/bank-fraud-analytics/data/processed/state_summary.csv', index=False)

print("✅ All processed data files saved")
for k, v in kpi.items():
    print(f"   {k:30s}: {v:>15,}" if isinstance(v, (int, float)) else f"   {k}: {v}")
