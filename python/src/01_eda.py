"""
Bank Fraud Analytics - Exploratory Data Analysis
FraudShield Analytics Platform
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ── Style ──────────────────────────────────────────────────
DARK = '#0D1117'
CARD = '#161B22'
ACCENT = '#00D4FF'
DANGER = '#FF4757'
SUCCESS = '#2ECC71'
WARN = '#FFB347'
TEXT = '#E6EDF3'
MUTED = '#8B949E'

plt.rcParams.update({
    'figure.facecolor': DARK,
    'axes.facecolor': CARD,
    'axes.edgecolor': '#30363D',
    'axes.labelcolor': TEXT,
    'xtick.color': MUTED,
    'ytick.color': MUTED,
    'text.color': TEXT,
    'font.family': 'sans-serif',
    'grid.color': '#21262D',
    'grid.linewidth': 0.5
})

df = pd.read_csv('/home/claude/bank-fraud-analytics/data/raw/bank_transactions.csv')
df['transaction_date'] = pd.to_datetime(df['transaction_date'])
df['month'] = df['transaction_date'].dt.to_period('M')

print("=" * 55)
print("  FRAUDSHIELD ANALYTICS - EDA SUMMARY")
print("=" * 55)
print(f"  Total Records    : {len(df):,}")
print(f"  Fraud Cases      : {df['is_fraud'].sum():,} ({df['is_fraud'].mean():.1%})")
print(f"  Total Txn Value  : ${df['transaction_amount'].sum():,.0f}")
print(f"  Fraud Value      : ${df[df['is_fraud']==1]['transaction_amount'].sum():,.0f}")
print(f"  Loan Defaults    : {df['loan_default'].sum():,}")
print("=" * 55)

fig, axes = plt.subplots(2, 3, figsize=(18, 11))
fig.patch.set_facecolor(DARK)
fig.suptitle('🏦  FraudShield Bank Analytics — Exploratory Dashboard',
             fontsize=18, fontweight='bold', color=TEXT, y=0.98)

# 1. Fraud by Transaction Type
ax = axes[0, 0]
fraud_by_type = df.groupby('transaction_type')['is_fraud'].agg(['sum','count'])
fraud_by_type['rate'] = fraud_by_type['sum'] / fraud_by_type['count'] * 100
fraud_by_type = fraud_by_type.sort_values('rate', ascending=True)
colors = [DANGER if r > 5 else WARN if r > 3 else ACCENT for r in fraud_by_type['rate']]
bars = ax.barh(fraud_by_type.index, fraud_by_type['rate'], color=colors, edgecolor='none', height=0.6)
for bar, val in zip(bars, fraud_by_type['rate']):
    ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
            f'{val:.1f}%', va='center', fontsize=9, color=TEXT)
ax.set_title('Fraud Rate by Transaction Type', fontweight='bold', color=TEXT)
ax.set_xlabel('Fraud Rate (%)')
ax.grid(axis='x', alpha=0.3)
ax.set_xlim(0, max(fraud_by_type['rate'])*1.3)

# 2. Credit Score Distribution
ax = axes[0, 1]
fraud_scores = df[df['is_fraud']==1]['credit_score']
legit_scores = df[df['is_fraud']==0]['credit_score']
ax.hist(legit_scores, bins=40, alpha=0.7, color=ACCENT, label='Legitimate', edgecolor='none')
ax.hist(fraud_scores, bins=40, alpha=0.85, color=DANGER, label='Fraud', edgecolor='none')
ax.axvline(fraud_scores.mean(), color=DANGER, linestyle='--', lw=2, label=f'Fraud Avg: {fraud_scores.mean():.0f}')
ax.axvline(legit_scores.mean(), color=ACCENT, linestyle='--', lw=2, label=f'Legit Avg: {legit_scores.mean():.0f}')
ax.set_title('Credit Score: Fraud vs Legitimate', fontweight='bold', color=TEXT)
ax.set_xlabel('Credit Score')
ax.set_ylabel('Count')
ax.legend(fontsize=8)
ax.grid(alpha=0.3)

# 3. Monthly Fraud Trend
ax = axes[0, 2]
monthly = df.groupby('month').agg(total=('is_fraud','count'), fraud=('is_fraud','sum')).reset_index()
monthly['month_str'] = monthly['month'].astype(str).str[-5:]
ax.fill_between(range(len(monthly)), monthly['fraud'], alpha=0.3, color=DANGER)
ax.plot(range(len(monthly)), monthly['fraud'], color=DANGER, lw=2.5, marker='o', ms=5)
ax.set_xticks(range(len(monthly)))
ax.set_xticklabels(monthly['month_str'], rotation=45, fontsize=8)
ax.set_title('Monthly Fraud Case Trend (2024)', fontweight='bold', color=TEXT)
ax.set_ylabel('Fraud Cases')
ax.grid(alpha=0.3)

# 4. Fraud by Channel
ax = axes[1, 0]
channel_fraud = df.groupby('channel')['is_fraud'].mean().sort_values(ascending=False) * 100
wedge_colors = [DANGER, WARN, ACCENT, SUCCESS, '#9B59B6']
wedges, texts, autotexts = ax.pie(channel_fraud.values, labels=channel_fraud.index,
                                   autopct='%1.1f%%', colors=wedge_colors,
                                   startangle=140, pctdistance=0.75,
                                   wedgeprops=dict(width=0.6, edgecolor=DARK))
for at in autotexts:
    at.set_color(DARK)
    at.set_fontsize(8)
    at.set_fontweight('bold')
ax.set_title('Fraud Distribution by Channel', fontweight='bold', color=TEXT)

# 5. Loan Default by Credit Tier
ax = axes[1, 1]
loans = df[df['loan_amount'] > 0].copy()
bins = [0, 580, 670, 750, 851]
labels_t = ['Poor\n(<580)', 'Fair\n(580-669)', 'Good\n(670-749)', 'Excellent\n(750+)']
loans['tier'] = pd.cut(loans['credit_score'], bins=bins, labels=labels_t)
tier_default = loans.groupby('tier', observed=True)['loan_default'].mean() * 100
tier_colors = [DANGER, WARN, ACCENT, SUCCESS]
bars = ax.bar(tier_default.index, tier_default.values, color=tier_colors, edgecolor='none', width=0.6)
for bar, val in zip(bars, tier_default.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%', ha='center', fontsize=10, fontweight='bold', color=TEXT)
ax.set_title('Loan Default Rate by Credit Tier', fontweight='bold', color=TEXT)
ax.set_ylabel('Default Rate (%)')
ax.grid(axis='y', alpha=0.3)

# 6. Transaction Amount Distribution
ax = axes[1, 2]
ax.hist(df[df['transaction_amount']<2000]['transaction_amount'], bins=60,
        color=ACCENT, edgecolor='none', alpha=0.8)
avg_fraud = df[df['is_fraud']==1]['transaction_amount'].mean()
ax.axvline(avg_fraud, color=DANGER, linestyle='--', lw=2.5, label=f'Fraud Avg: ${avg_fraud:.0f}')
ax.axvline(df['transaction_amount'].mean(), color=SUCCESS, linestyle='--', lw=2.5,
           label=f'Overall Avg: ${df["transaction_amount"].mean():.0f}')
ax.set_title('Transaction Amount Distribution', fontweight='bold', color=TEXT)
ax.set_xlabel('Amount ($)')
ax.set_ylabel('Frequency')
ax.legend(fontsize=8)
ax.grid(alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig('/home/claude/bank-fraud-analytics/data/processed/eda_charts.png',
            dpi=150, bbox_inches='tight', facecolor=DARK)
plt.close()
print("\n✅ EDA charts saved")
