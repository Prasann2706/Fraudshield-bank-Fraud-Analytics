"""
Build the Excel Analytics Workbook for FraudShield
"""
import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.drawing.image import Image as XLImage
import os

# Colors
NAVY   = '0D1B2A'
BLUE   = '1565C0'
LTBLUE = 'E3F2FD'
CYAN   = '00BCD4'
RED    = 'C62828'
LTRED  = 'FFEBEE'
GREEN  = '2E7D32'
LTGRN  = 'E8F5E9'
GOLD   = 'F57F17'
LTGOLD = 'FFF8E1'
WHITE  = 'FFFFFF'
GRAY   = 'F5F5F5'
DGRAY  = '37474F'

def hdr(cell, text, bg=NAVY, fg=WHITE, sz=12, bold=True, align='center'):
    cell.value = text
    cell.font = Font(name='Calibri', bold=bold, size=sz, color=fg)
    cell.fill = PatternFill('solid', fgColor=bg)
    cell.alignment = Alignment(horizontal=align, vertical='center', wrap_text=True)

def kpi_card(ws, row, col, label, value, bg, fg=WHITE):
    c1 = ws.cell(row, col); c2 = ws.cell(row+1, col); c3 = ws.cell(row+2, col)
    for c in [c1,c2,c3]:
        c.fill = PatternFill('solid', fgColor=bg)
    c1.value = label
    c1.font = Font(name='Calibri', size=9, bold=False, color='DDDDDD' if fg==WHITE else '555555')
    c1.alignment = Alignment(horizontal='center', vertical='center')
    c2.value = value
    c2.font = Font(name='Calibri', size=18, bold=True, color=fg)
    c2.alignment = Alignment(horizontal='center', vertical='center')
    thin = Border(
        left=Side(style='medium', color=WHITE),
        right=Side(style='medium', color=WHITE),
        top=Side(style='medium', color=WHITE),
        bottom=Side(style='medium', color=WHITE)
    )
    for c in [c1,c2,c3]:
        c.border = thin

wb = Workbook()

# ── Sheet 1: Executive Dashboard ──────────────────────────────
ws = wb.active
ws.title = '📊 Executive Dashboard'
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 2

# Title Banner
ws.merge_cells('B1:P3')
title_cell = ws['B1']
title_cell.value = '🏦  FRAUDSHIELD BANK ANALYTICS — EXECUTIVE DASHBOARD'
title_cell.font = Font(name='Calibri', size=20, bold=True, color=WHITE)
title_cell.fill = PatternFill('solid', fgColor=NAVY)
title_cell.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[1].height = 20
ws.row_dimensions[2].height = 20
ws.row_dimensions[3].height = 20

# Subtitle
ws.merge_cells('B4:P4')
sub = ws['B4']
sub.value = 'FY 2024  •  AI-Powered Fraud Detection & Risk Management'
sub.font = Font(name='Calibri', size=11, color=DGRAY, italic=True)
sub.fill = PatternFill('solid', fgColor='E8EAF6')
sub.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[4].height = 18

# KPI Cards row
ws.row_dimensions[6].height = 22
ws.row_dimensions[7].height = 35
ws.row_dimensions[8].height = 22
for col in range(2, 16):
    ws.column_dimensions[get_column_letter(col)].width = 12

kpis = [
    ('TOTAL TRANSACTIONS', '5,000', NAVY),
    ('TOTAL TXN VALUE', '$1.21M', BLUE),
    ('FRAUD DETECTED', '131', RED),
    ('FRAUD RATE', '2.62%', '8B0000'),
    ('FRAUD VALUE LOST', '$54.4K', 'BF360C'),
    ('LOAN DEFAULTS', '292', '6A1B9A'),
    ('AVG CREDIT SCORE', '679.6', GREEN),
    ('HIGH-RISK CUSTOMERS', '105', GOLD),
    ('AVG SATISFACTION', '7.15/10', '00838F'),
    ('TOTAL AUM', '$77.3M', '1B5E20'),
    ('CUSTOMERS', '5,000', DGRAY),
    ('AI MODEL AUC', '0.786', '880E4F'),
    ('DEFAULT RATE', '9.55%', 'AD1457'),
    ('ACTIVE ALERTS', '105', '4527A0'),
]
for i, (label, value, bg) in enumerate(kpis):
    col = 2 + i
    kpi_card(ws, 6, col, label, value, bg)

# Section header: Data Table
ws.row_dimensions[10].height = 20
ws.merge_cells('B10:P10')
sh = ws['B10']
sh.value = 'TRANSACTION SUMMARY BY CHANNEL'
sh.font = Font(name='Calibri', bold=True, size=11, color=WHITE)
sh.fill = PatternFill('solid', fgColor=BLUE)
sh.alignment = Alignment(horizontal='center', vertical='center')

# Load channel data
try:
    cdf = pd.read_csv('/home/claude/bank-fraud-analytics/data/processed/channel_summary.csv')
    ch_headers = ['Channel','Total Transactions','Fraud Cases','Fraud Rate (%)','Avg Transaction ($)']
    for ci, h in enumerate(ch_headers):
        c = ws.cell(11, 2+ci)
        hdr(c, h, bg='1565C0', sz=10)
    for ri, row in cdf.iterrows():
        r = 12 + ri
        ws.cell(r,2).value = row['channel']
        ws.cell(r,3).value = int(row['transactions'])
        ws.cell(r,4).value = int(row['fraud_cases'])
        ws.cell(r,5).value = round(row['fraud_rate'],2)
        ws.cell(r,6).value = round(row['avg_amount'],2)
        bg = LTRED if row['fraud_rate'] > 3 else (LTGOLD if row['fraud_rate'] > 2 else LTGRN)
        for ci in range(2, 7):
            c = ws.cell(r, ci)
            c.fill = PatternFill('solid', fgColor=bg)
            c.font = Font(name='Calibri', size=10)
            c.alignment = Alignment(horizontal='center')
            c.border = Border(bottom=Side(style='thin', color='CCCCCC'))
except: pass

ws.row_dimensions[11].height = 30
for r in range(12, 18):
    ws.row_dimensions[r].height = 22

# ── Sheet 2: Raw Data ──────────────────────────────────────
ws2 = wb.create_sheet('📋 Transaction Data')
ws2.sheet_view.showGridLines = False
df = pd.read_csv('/home/claude/bank-fraud-analytics/data/raw/bank_transactions.csv')
cols = ['customer_id','age','gender','state','account_type','credit_score',
        'account_balance','transaction_date','transaction_amount',
        'transaction_type','channel','merchant_category','is_fraud',
        'loan_status','satisfaction_score']

ws2.merge_cells('A1:O1')
t2 = ws2['A1']
t2.value = '📋  BANK TRANSACTION DATA — FY 2024'
t2.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
t2.fill = PatternFill('solid', fgColor=NAVY)
t2.alignment = Alignment(horizontal='center', vertical='center')
ws2.row_dimensions[1].height = 30

for ci, col_name in enumerate(cols, 1):
    c = ws2.cell(2, ci)
    hdr(c, col_name.replace('_',' ').title(), sz=9)
    ws2.column_dimensions[get_column_letter(ci)].width = 14

for ri, row in df[cols].head(200).iterrows():
    r = ri + 3
    for ci, col_name in enumerate(cols, 1):
        c = ws2.cell(r, ci)
        c.value = row[col_name]
        c.font = Font(name='Calibri', size=9)
        c.alignment = Alignment(horizontal='center')
        is_fraud_row = row['is_fraud'] == 1
        c.fill = PatternFill('solid', fgColor=LTRED if is_fraud_row else (WHITE if ri%2==0 else GRAY))

# ── Sheet 3: Monthly Trend ────────────────────────────────
ws3 = wb.create_sheet('📈 Monthly Trends')
ws3.sheet_view.showGridLines = False
ws3.merge_cells('A1:G1')
t3 = ws3['A1']
t3.value = '📈  MONTHLY FRAUD & TRANSACTION TRENDS — 2024'
t3.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
t3.fill = PatternFill('solid', fgColor=NAVY)
t3.alignment = Alignment(horizontal='center', vertical='center')
ws3.row_dimensions[1].height = 30

try:
    mdf = pd.read_csv('/home/claude/bank-fraud-analytics/data/processed/monthly_summary.csv')
    m_headers = ['Month','Transactions','Fraud Cases','Fraud Rate (%)','Txn Value ($)','Avg Credit Score']
    for ci, h in enumerate(m_headers, 1):
        c = ws3.cell(2, ci)
        hdr(c, h, sz=10)
        ws3.column_dimensions[get_column_letter(ci)].width = 16
    ws3.row_dimensions[2].height = 25
    for ri, row in mdf.iterrows():
        r = ri + 3
        vals = [row['month'], int(row['transactions']), int(row['fraud_cases']),
                round(row['fraud_rate'],2), round(row['txn_value'],2), round(row['avg_credit'],1)]
        for ci, v in enumerate(vals, 1):
            c = ws3.cell(r, ci)
            c.value = v
            c.font = Font(name='Calibri', size=10)
            c.alignment = Alignment(horizontal='center')
            c.fill = PatternFill('solid', fgColor=WHITE if ri%2==0 else GRAY)
            c.border = Border(bottom=Side(style='thin', color='DDDDDD'))
        ws3.row_dimensions[r].height = 18
    # Line Chart
    chart = LineChart()
    chart.title = "Monthly Fraud Cases"
    chart.style = 10
    chart.height = 10; chart.width = 18
    data = Reference(ws3, min_col=3, min_row=2, max_row=2+len(mdf))
    cats = Reference(ws3, min_col=1, min_row=3, max_row=2+len(mdf))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws3.add_chart(chart, 'A16')
except: pass

# ── Sheet 4: AI Model Results ────────────────────────────
ws4 = wb.create_sheet('🤖 AI Model Results')
ws4.sheet_view.showGridLines = False
ws4.merge_cells('A1:F1')
t4 = ws4['A1']
t4.value = '🤖  AI FRAUD DETECTION MODEL PERFORMANCE'
t4.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
t4.fill = PatternFill('solid', fgColor='880E4F')
t4.alignment = Alignment(horizontal='center', vertical='center')
ws4.row_dimensions[1].height = 30

model_data = [
    ['Model','AUC-ROC','Avg Precision','Status','Recommendation'],
    ['Random Forest','0.7261','0.0601','✅ Good','Production-ready for real-time scoring'],
    ['Gradient Boosting','0.7861','0.0771','⭐ Best','Deploy as primary model'],
    ['Logistic Regression','0.6343','0.0754','⚠️ Baseline','Use for explainability only'],
]
for ri, row in enumerate(model_data):
    r = ri + 3
    for ci, val in enumerate(row, 1):
        c = ws4.cell(r, ci)
        c.value = val
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws4.column_dimensions[get_column_letter(ci)].width = 22
        if ri == 0:
            c.font = Font(name='Calibri', bold=True, size=10, color=WHITE)
            c.fill = PatternFill('solid', fgColor='880E4F')
        elif 'Best' in str(val) or 'Gradient' in str(row[0]):
            c.font = Font(name='Calibri', size=10, bold=True)
            c.fill = PatternFill('solid', fgColor=LTGRN)
        else:
            c.font = Font(name='Calibri', size=10)
            c.fill = PatternFill('solid', fgColor=GRAY if ri%2==0 else WHITE)
        ws4.row_dimensions[r].height = 28

# Risk scoring headers
ws4.row_dimensions[8].height = 25
ws4.merge_cells('A8:F8')
rh = ws4['A8']
rh.value = 'RISK SCORE DISTRIBUTION'
rh.font = Font(name='Calibri', bold=True, size=11, color=WHITE)
rh.fill = PatternFill('solid', fgColor=BLUE)
rh.alignment = Alignment(horizontal='center', vertical='center')

try:
    sdf = pd.read_csv('/home/claude/bank-fraud-analytics/data/processed/scored_transactions.csv')
    risk_dist = sdf['risk_label'].value_counts().reset_index()
    risk_dist.columns = ['Risk Level','Count']
    risk_dist['Percentage'] = (risk_dist['Count']/len(sdf)*100).round(2)
    risk_colors_map = {'Low': LTGRN, 'Medium': LTGOLD, 'High': LTRED, 'Critical': 'FCE4EC'}
    r_headers = ['Risk Level','Count','Percentage (%)','Action Required']
    actions = {'Low':'No action needed','Medium':'Enhanced monitoring',
               'High':'Manual review required','Critical':'Immediate block'}
    for ci, h in enumerate(r_headers, 1):
        c = ws4.cell(9, ci)
        hdr(c, h, bg=DGRAY, sz=10)
        ws4.row_dimensions[9].height = 22
    for ri, row in risk_dist.iterrows():
        r = 10 + ri
        vals = [row['Risk Level'], int(row['Count']), f"{row['Percentage']}%",
                actions.get(row['Risk Level'],'Review')]
        bg = risk_colors_map.get(str(row['Risk Level']), WHITE)
        for ci, v in enumerate(vals, 1):
            c = ws4.cell(r, ci)
            c.value = v
            c.font = Font(name='Calibri', size=10)
            c.alignment = Alignment(horizontal='center')
            c.fill = PatternFill('solid', fgColor=bg)
            ws4.row_dimensions[r].height = 22
except: pass

# ── Sheet 5: State Analysis ───────────────────────────────
ws5 = wb.create_sheet('🗺️ State Analysis')
ws5.sheet_view.showGridLines = False
ws5.merge_cells('A1:F1')
t5 = ws5['A1']
t5.value = '🗺️  FRAUD EXPOSURE BY STATE — 2024'
t5.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
t5.fill = PatternFill('solid', fgColor=NAVY)
t5.alignment = Alignment(horizontal='center', vertical='center')
ws5.row_dimensions[1].height = 30

try:
    sdf2 = pd.read_csv('/home/claude/bank-fraud-analytics/data/processed/state_summary.csv')
    sdf2 = sdf2.sort_values('fraud_cases', ascending=False)
    s_headers = ['State','Customers','Fraud Cases','Total Txn Value ($)','Avg Credit Score','Risk Level']
    for ci, h in enumerate(s_headers, 1):
        c = ws5.cell(2, ci)
        hdr(c, h, sz=10)
        ws5.column_dimensions[get_column_letter(ci)].width = 18
    ws5.row_dimensions[2].height = 25
    for ri, row in sdf2.iterrows():
        r = ri + 3
        risk_lv = 'High' if row['fraud_cases'] > sdf2['fraud_cases'].quantile(0.75) else (
                  'Medium' if row['fraud_cases'] > sdf2['fraud_cases'].median() else 'Low')
        bg = LTRED if risk_lv=='High' else (LTGOLD if risk_lv=='Medium' else LTGRN)
        vals = [row['state'], int(row['customers']), int(row['fraud_cases']),
                f"${row['txn_value']:,.0f}", round(row['avg_credit'],1), risk_lv]
        for ci, v in enumerate(vals, 1):
            c = ws5.cell(r, ci)
            c.value = v
            c.font = Font(name='Calibri', size=10, bold=(ci==6))
            c.alignment = Alignment(horizontal='center')
            c.fill = PatternFill('solid', fgColor=bg)
            c.border = Border(bottom=Side(style='thin', color='CCCCCC'))
        ws5.row_dimensions[r].height = 20
    # Bar chart
    chart2 = BarChart()
    chart2.type = 'col'
    chart2.title = "Fraud Cases by State"
    chart2.style = 10
    chart2.height = 12; chart2.width = 20
    data2 = Reference(ws5, min_col=3, min_row=2, max_row=2+len(sdf2))
    cats2 = Reference(ws5, min_col=1, min_row=3, max_row=2+len(sdf2))
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    ws5.add_chart(chart2, 'A15')
except: pass

wb.save('/home/claude/bank-fraud-analytics/excel/FraudShield_Analytics.xlsx')
print("✅ Excel workbook saved: FraudShield_Analytics.xlsx")
