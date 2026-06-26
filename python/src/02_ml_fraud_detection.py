"""
Bank Fraud Analytics - AI/ML Fraud Detection Model
FraudShield Analytics Platform
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (classification_report, confusion_matrix,
                             roc_auc_score, roc_curve, precision_recall_curve,
                             average_precision_score)
import warnings
warnings.filterwarnings('ignore')

DARK = '#0D1117'; CARD = '#161B22'; ACCENT = '#00D4FF'
DANGER = '#FF4757'; SUCCESS = '#2ECC71'; WARN = '#FFB347'; TEXT = '#E6EDF3'; MUTED = '#8B949E'

plt.rcParams.update({'figure.facecolor': DARK,'axes.facecolor': CARD,
    'axes.edgecolor':'#30363D','axes.labelcolor':TEXT,'xtick.color':MUTED,
    'ytick.color':MUTED,'text.color':TEXT,'grid.color':'#21262D','grid.linewidth':0.5})

df = pd.read_csv('/home/claude/bank-fraud-analytics/data/raw/bank_transactions.csv')

# Feature Engineering
le = LabelEncoder()
cat_cols = ['gender','state','account_type','transaction_type','channel','merchant_category','loan_status']
df_ml = df.copy()
for col in cat_cols:
    df_ml[col+'_enc'] = le.fit_transform(df_ml[col].astype(str))

df_ml['transaction_date'] = pd.to_datetime(df_ml['transaction_date'])
df_ml['day_of_week'] = df_ml['transaction_date'].dt.dayofweek
df_ml['month_num'] = df_ml['transaction_date'].dt.month
df_ml['amount_to_balance_ratio'] = df_ml['transaction_amount'] / (df_ml['account_balance'] + 1)
df_ml['high_amount_flag'] = (df_ml['transaction_amount'] > 500).astype(int)
df_ml['low_credit_flag'] = (df_ml['credit_score'] < 580).astype(int)

features = ['age','credit_score','account_balance','transaction_amount','satisfaction_score',
            'loan_amount','day_of_week','month_num','amount_to_balance_ratio',
            'high_amount_flag','low_credit_flag'] + [c+'_enc' for c in cat_cols]

X = df_ml[features].fillna(0)
y = df_ml['is_fraud']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc = scaler.transform(X_test)

# Train models
models = {
    'Random Forest': RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
    'Logistic Regression': LogisticRegression(class_weight='balanced', max_iter=500, random_state=42)
}

results = {}
for name, model in models.items():
    if name == 'Logistic Regression':
        model.fit(X_train_sc, y_train)
        y_prob = model.predict_proba(X_test_sc)[:, 1]
    else:
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_prob)
    ap = average_precision_score(y_test, y_prob)
    results[name] = {'model': model, 'y_prob': y_prob, 'auc': auc, 'ap': ap}
    print(f"  {name:25s}  AUC={auc:.4f}  AP={ap:.4f}")

best_name = max(results, key=lambda k: results[k]['auc'])
best = results[best_name]
print(f"\n  ✅ Best Model: {best_name} (AUC={best['auc']:.4f})")

# Score all data
rf = results['Random Forest']['model']
df_ml['fraud_risk_score'] = rf.predict_proba(X[features].fillna(0))[:, 1]
df_ml['risk_label'] = pd.cut(df_ml['fraud_risk_score'],
    bins=[0, 0.2, 0.5, 0.75, 1.0], labels=['Low','Medium','High','Critical'])

# Save scored data
out_cols = ['customer_id','transaction_date','transaction_amount','transaction_type',
            'channel','credit_score','is_fraud','fraud_risk_score','risk_label']
df_ml[out_cols].to_csv('/home/claude/bank-fraud-analytics/data/processed/scored_transactions.csv', index=False)

# ── Visualization ──────────────────────────────────────────
fig = plt.figure(figsize=(18, 12), facecolor=DARK)
fig.suptitle('🤖  AI Fraud Detection — Model Performance Dashboard',
             fontsize=18, fontweight='bold', color=TEXT, y=0.98)
gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)

# ROC Curves
ax1 = fig.add_subplot(gs[0, 0])
colors_m = [ACCENT, WARN, SUCCESS]
for (name, res), col in zip(results.items(), colors_m):
    fpr, tpr, _ = roc_curve(y_test, res['y_prob'])
    ax1.plot(fpr, tpr, color=col, lw=2, label=f"{name} (AUC={res['auc']:.3f})")
ax1.plot([0,1],[0,1], color=MUTED, linestyle='--', lw=1)
ax1.fill_between(fpr, tpr, alpha=0.1, color=ACCENT)
ax1.set_title('ROC Curves - All Models', fontweight='bold', color=TEXT)
ax1.set_xlabel('False Positive Rate'); ax1.set_ylabel('True Positive Rate')
ax1.legend(fontsize=7.5); ax1.grid(alpha=0.3)

# Confusion Matrix
ax2 = fig.add_subplot(gs[0, 1])
y_pred = (best['y_prob'] > 0.35).astype(int)
cm = confusion_matrix(y_test, y_pred)
im = ax2.imshow(cm, cmap='Blues', aspect='auto')
ax2.set_xticks([0,1]); ax2.set_yticks([0,1])
ax2.set_xticklabels(['Predicted\nLegit','Predicted\nFraud'])
ax2.set_yticklabels(['Actual\nLegit','Actual\nFraud'])
for i in range(2):
    for j in range(2):
        color = DARK if cm[i,j] > cm.max()/2 else TEXT
        ax2.text(j, i, str(cm[i,j]), ha='center', va='center',
                 fontsize=18, fontweight='bold', color=color)
ax2.set_title(f'Confusion Matrix\n({best_name})', fontweight='bold', color=TEXT)

# Feature Importance
ax3 = fig.add_subplot(gs[0, 2])
rf_model = results['Random Forest']['model']
fi = pd.Series(rf_model.feature_importances_, index=features).sort_values(ascending=True).tail(10)
bar_colors = [DANGER if i >= len(fi)-3 else ACCENT for i in range(len(fi))]
ax3.barh(fi.index, fi.values, color=bar_colors, edgecolor='none', height=0.7)
ax3.set_title('Top 10 Feature Importances\n(Random Forest)', fontweight='bold', color=TEXT)
ax3.set_xlabel('Importance Score'); ax3.grid(axis='x', alpha=0.3)

# Precision-Recall Curve
ax4 = fig.add_subplot(gs[1, 0])
prec, rec, _ = precision_recall_curve(y_test, best['y_prob'])
ax4.fill_between(rec, prec, alpha=0.2, color=ACCENT)
ax4.plot(rec, prec, color=ACCENT, lw=2.5)
ax4.axhline(y_test.mean(), color=DANGER, linestyle='--', lw=1.5, label=f'Baseline ({y_test.mean():.2%})')
ax4.set_title(f'Precision-Recall Curve\n(AP={best["ap"]:.3f})', fontweight='bold', color=TEXT)
ax4.set_xlabel('Recall'); ax4.set_ylabel('Precision')
ax4.legend(fontsize=8); ax4.grid(alpha=0.3)

# Risk Score Distribution
ax5 = fig.add_subplot(gs[1, 1])
fraud_scores = df_ml[df_ml['is_fraud']==1]['fraud_risk_score']
legit_scores = df_ml[df_ml['is_fraud']==0]['fraud_risk_score']
ax5.hist(legit_scores, bins=40, alpha=0.7, color=ACCENT, label='Legitimate', density=True)
ax5.hist(fraud_scores, bins=40, alpha=0.8, color=DANGER, label='Fraud', density=True)
ax5.axvline(0.35, color=WARN, linestyle='--', lw=2, label='Decision Threshold (0.35)')
ax5.set_title('Fraud Risk Score Distribution', fontweight='bold', color=TEXT)
ax5.set_xlabel('Risk Score'); ax5.set_ylabel('Density')
ax5.legend(fontsize=8); ax5.grid(alpha=0.3)

# Model Comparison Bar
ax6 = fig.add_subplot(gs[1, 2])
model_names = list(results.keys())
aucs = [results[k]['auc'] for k in model_names]
aps = [results[k]['ap'] for k in model_names]
x = np.arange(len(model_names))
w = 0.35
ax6.bar(x - w/2, aucs, w, color=ACCENT, label='AUC-ROC', edgecolor='none')
ax6.bar(x + w/2, aps, w, color=WARN, label='Avg Precision', edgecolor='none')
for i, (a, p) in enumerate(zip(aucs, aps)):
    ax6.text(i-w/2, a+0.005, f'{a:.3f}', ha='center', fontsize=8, color=TEXT)
    ax6.text(i+w/2, p+0.005, f'{p:.3f}', ha='center', fontsize=8, color=TEXT)
ax6.set_xticks(x)
short = ['RF','GBM','LR']
ax6.set_xticklabels(short)
ax6.set_ylim(0, 1.05)
ax6.set_title('Model Comparison\nAUC vs Avg Precision', fontweight='bold', color=TEXT)
ax6.legend(fontsize=8); ax6.grid(axis='y', alpha=0.3)

plt.savefig('/home/claude/bank-fraud-analytics/data/processed/ml_model_results.png',
            dpi=150, bbox_inches='tight', facecolor=DARK)
plt.close()
print("✅ ML model results saved")
