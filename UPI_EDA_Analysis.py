"""
UPI Transaction Pulse — Python EDA Script
Nirma University B.Tech Data Analytics Project
Author: [Your Name]
Data: RBI/NPCI UPI public statistics (Apr 2019 – Dec 2024)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# ── Style setup ───────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family':      'DejaVu Sans',
    'axes.spines.top':  False,
    'axes.spines.right':False,
    'axes.grid':        True,
    'grid.alpha':       0.25,
    'grid.linestyle':   '--',
    'figure.facecolor': 'white',
    'axes.facecolor':   'white',
})
BLUE   = '#1A56DB'
GREEN  = '#0E9F6E'
RED    = '#C0392B'
ORANGE = '#F97316'
PURPLE = '#7C3AED'
GREY   = '#8B98A4'

# ── Load data ─────────────────────────────────────────────────────────────────
print("Loading datasets...")
m = pd.read_csv("monthly_upi_volumes.csv",    parse_dates=['month'])
b = pd.read_csv("bank_wise_upi.csv",          parse_dates=['month'])
s = pd.read_csv("state_wise_upi.csv",         parse_dates=['month'])
a = pd.read_csv("upi_apps_comparison.csv",    parse_dates=['month'])
f = pd.read_csv("festival_impact.csv")

print(f"  Monthly:  {m.shape}")
print(f"  Banks:    {b.shape}")
print(f"  States:   {s.shape}")
print(f"  Apps:     {a.shape}")
print(f"  Festival: {f.shape}")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Overview: Volume, Value, Growth
# ══════════════════════════════════════════════════════════════════════════════
fig1, axes = plt.subplots(2, 2, figsize=(16, 10))
fig1.suptitle("UPI Transaction Pulse — India Overview (2019–2024)", 
              fontsize=16, fontweight='bold', y=1.01)

# 1a: Transaction volume
ax = axes[0, 0]
ax.fill_between(m['month'], m['transactions_mn'], alpha=0.15, color=BLUE)
ax.plot(m['month'], m['transactions_mn'], color=BLUE, linewidth=2.5)
ax.axvspan(pd.Timestamp('2020-04'), pd.Timestamp('2020-06'), 
           alpha=0.12, color=RED, label='COVID dip')
ax.set_title('Monthly Transactions (Million)', fontweight='bold')
ax.set_ylabel('Transactions (Million)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'{x:,.0f}M'))
ax.legend(fontsize=9)

# 1b: Transaction value
ax = axes[0, 1]
ax.fill_between(m['month'], m['value_lakh_cr'], alpha=0.15, color=GREEN)
ax.plot(m['month'], m['value_lakh_cr'], color=GREEN, linewidth=2.5)
ax.set_title('Monthly Transaction Value (₹ Lakh Crore)', fontweight='bold')
ax.set_ylabel('₹ Lakh Crore')

# 1c: YoY growth
ax = axes[1, 0]
yoy = m['yoy_growth_pct'].dropna()
months_yoy = m.loc[yoy.index, 'month']
colors_yoy = [GREEN if v > 0 else RED for v in yoy]
ax.bar(months_yoy, yoy.values, color=colors_yoy, width=20, alpha=0.8)
ax.axhline(0, color=GREY, linewidth=0.8)
ax.set_title('Year-on-Year Growth % (Transactions)', fontweight='bold')
ax.yaxis.set_major_formatter(mtick.PercentFormatter())

# 1d: Avg transaction value
ax = axes[1, 1]
ax.plot(m['month'], m['avg_txn_value'], color=ORANGE, linewidth=2.5)
ax.fill_between(m['month'], m['avg_txn_value'], alpha=0.1, color=ORANGE)
ax.set_title('Average Transaction Value (₹)', fontweight='bold')
ax.set_ylabel('₹ per transaction')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'₹{x:,.0f}'))

fig1.tight_layout()
fig1.savefig('fig1_overview.png', dpi=150, bbox_inches='tight')
print("✅ Saved: fig1_overview.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Bank Market Share Analysis
# ══════════════════════════════════════════════════════════════════════════════
fig2, axes = plt.subplots(2, 2, figsize=(16, 10))
fig2.suptitle("Bank-wise UPI Market Share Analysis (2019–2024)", 
              fontsize=16, fontweight='bold', y=1.01)

top6 = ['HDFC Bank', 'ICICI Bank', 'Kotak Mahindra Bank', 
        'Axis Bank', 'State Bank of India', 'IndusInd Bank']
colors6 = [BLUE, GREEN, ORANGE, PURPLE, RED, '#0891B2']

# 2a: Share trend
ax = axes[0, 0]
for bank, color in zip(top6, colors6):
    bdf = b[b['bank_name'] == bank].set_index('month')['market_share_pct']
    ax.plot(bdf.index, bdf.values, color=color, linewidth=2, label=bank.replace(' Bank','').replace(' Mahindra',''))
ax.set_title('Market Share Trend — Top 6 Banks', fontweight='bold')
ax.set_ylabel('Market Share %')
ax.legend(fontsize=8, loc='right')
ax.yaxis.set_major_formatter(mtick.PercentFormatter())

# 2b: Dec 2024 pie
ax = axes[0, 1]
b_latest = b[b['month'] == b['month'].max()].sort_values('market_share_pct', ascending=False)
wedge_colors = [BLUE, GREEN, GREY, ORANGE, PURPLE, '#0891B2', '#D97706', RED, '#A3A3A3','#737373','#525252','#404040']
ax.pie(b_latest['market_share_pct'], labels=[n.replace(' Bank','').replace(' Mahindra','') 
       for n in b_latest['bank_name']], autopct='%1.1f%%', 
       colors=wedge_colors[:len(b_latest)], startangle=90,
       textprops={'fontsize': 8})
ax.set_title('Dec 2024 — Market Share Distribution', fontweight='bold')

# 2c: Private vs PSU
priv = ['HDFC Bank','ICICI Bank','Kotak Mahindra Bank','Axis Bank','IndusInd Bank','YES Bank']
psu  = ['State Bank of India','Bank of Baroda','Punjab National Bank','Canara Bank','Union Bank']
b['category'] = b['bank_name'].apply(lambda x: 'Private' if x in priv else ('PSU' if x in psu else 'Others'))
cat_monthly = b.groupby(['month','category'])['market_share_pct'].sum().reset_index()
ax = axes[1, 0]
for cat, color in [('Private', BLUE), ('PSU', RED), ('Others', GREY)]:
    data = cat_monthly[cat_monthly['category']==cat]
    ax.plot(data['month'], data['market_share_pct'], color=color, linewidth=2, label=cat)
    ax.fill_between(data['month'], data['market_share_pct'], alpha=0.08, color=color)
ax.set_title('Private vs PSU vs Others — Market Share', fontweight='bold')
ax.legend()
ax.yaxis.set_major_formatter(mtick.PercentFormatter())

# 2d: CAGR ranking
ax = axes[1, 1]
cagr = {}
for bank in b['bank_name'].unique():
    bdf = b[b['bank_name']==bank].sort_values('month')
    st, en = bdf['transactions_mn'].iloc[0], bdf['transactions_mn'].iloc[-1]
    cagr[bank] = ((en/st)**(1/5)-1)*100
cagr_s = pd.Series(cagr).sort_values()
bar_colors = [GREEN if v > 60 else (BLUE if v > 0 else RED) for v in cagr_s.values]
bars = ax.barh([n.replace(' Bank','').replace(' Mahindra','').replace('State Bank of India','SBI') 
                for n in cagr_s.index], cagr_s.values, color=bar_colors, alpha=0.85)
ax.axvline(0, color=GREY, linewidth=0.8)
ax.set_title('5-Year Transaction CAGR by Bank', fontweight='bold')
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
for bar, val in zip(bars, cagr_s.values):
    ax.text(val + 1, bar.get_y() + bar.get_height()/2, f'{val:.0f}%', 
            va='center', fontsize=9, color='#333')

fig2.tight_layout()
fig2.savefig('fig2_banks.png', dpi=150, bbox_inches='tight')
print("✅ Saved: fig2_banks.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — App Ecosystem + Festival Impact
# ══════════════════════════════════════════════════════════════════════════════
fig3, axes = plt.subplots(2, 2, figsize=(16, 10))
fig3.suptitle("App Ecosystem & Festival Impact Analysis", 
              fontsize=16, fontweight='bold', y=1.01)

top4_apps = ['PhonePe','Google Pay','WhatsApp Pay','Amazon Pay']
app_colors = [PURPLE, '#0891B2', GREEN, ORANGE]

# 3a: App trend
ax = axes[0, 0]
for app, color in zip(top4_apps, app_colors):
    adf = a[a['app_name']==app].set_index('month')['market_share_pct']
    ax.plot(adf.index, adf.values, color=color, linewidth=2, label=app)
ax.set_title('UPI App Market Share Trend', fontweight='bold')
ax.legend(fontsize=9)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())

# 3b: App pie 2024
ax = axes[0, 1]
a_latest = a[a['month']==a['month'].max()].sort_values('market_share_pct', ascending=False)
ax.pie(a_latest['market_share_pct'], labels=a_latest['app_name'],
       autopct='%1.1f%%', colors=[PURPLE,'#0891B2',GREEN,ORANGE,BLUE,GREY,'#A3A3A3'],
       startangle=90, textprops={'fontsize':9})
ax.set_title('App Share — Dec 2024', fontweight='bold')

# 3c: Festival lift
ax = axes[1, 0]
f_avg = f.groupby('festival')['txn_lift_pct'].mean().sort_values(ascending=True)
colors_f = [ORANGE if v > 15 else (BLUE if v > 8 else GREY) for v in f_avg.values]
bars = ax.barh(f_avg.index, f_avg.values, color=colors_f, alpha=0.85)
ax.set_title('Average Transaction Lift % — Festivals', fontweight='bold')
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
for bar, val in zip(bars, f_avg.values):
    ax.text(val + 0.2, bar.get_y()+bar.get_height()/2, f'+{val:.1f}%', va='center', fontsize=9)

# 3d: Seasonal heatmap
ax = axes[1, 1]
m['month_num'] = m['month'].dt.month
m['year_num']  = m['month'].dt.year
pivot_heat = m.pivot_table(values='transactions_mn', index='year_num', columns='month_num')
pivot_heat.columns = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
sns.heatmap(pivot_heat, ax=ax, cmap='Blues', fmt='.0f', annot=True,
            linewidths=0.5, cbar_kws={'label':'Txns (Million)'}, annot_kws={'size':8})
ax.set_title('Seasonal Heatmap — Txns (Million) by Year & Month', fontweight='bold')
ax.set_xlabel('')
ax.set_ylabel('Year')

fig3.tight_layout()
fig3.savefig('fig3_apps_festival.png', dpi=150, bbox_inches='tight')
print("✅ Saved: fig3_apps_festival.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 4 — State-wise Analysis
# ══════════════════════════════════════════════════════════════════════════════
fig4, axes = plt.subplots(1, 2, figsize=(16, 8))
fig4.suptitle("State-wise UPI Adoption — Dec 2024", 
              fontsize=16, fontweight='bold')

s_latest = s[s['month'] == s['month'].max()].sort_values('transactions_mn', ascending=True)

# 4a: Transaction volume
ax = axes[0]
bar_colors = [BLUE if v > 80 else (BLUE+'88' if v > 65 else (BLUE+'44' if v > 50 else '#BFDBFE'))
              for v in s_latest['digital_adoption_pct']]
ax.barh(s_latest['state'], s_latest['transactions_mn'], color=bar_colors, alpha=0.9)
ax.set_title('Transactions per Month (Million)', fontweight='bold')
ax.set_xlabel('Transactions (Million)')
for i, (val, state) in enumerate(zip(s_latest['transactions_mn'], s_latest['state'])):
    ax.text(val + 10, i, f'{val:,.0f}M', va='center', fontsize=8, color='#333')

# 4b: Digital adoption
ax = axes[1]
adp_colors = [GREEN if v > 80 else (GREEN+'88' if v > 65 else (GREEN+'44' if v > 50 else RED+'88'))
              for v in s_latest['digital_adoption_pct']]
ax.barh(s_latest['state'], s_latest['digital_adoption_pct'], color=adp_colors, alpha=0.9)
ax.axvline(70, color=ORANGE, linestyle='--', linewidth=1.5, label='70% threshold')
ax.set_title('Digital Adoption % (UPI users/population)', fontweight='bold')
ax.set_xlabel('Adoption %')
ax.legend(fontsize=9)
ax.xaxis.set_major_formatter(mtick.PercentFormatter())

fig4.tight_layout()
fig4.savefig('fig4_states.png', dpi=150, bbox_inches='tight')
print("✅ Saved: fig4_states.png")

# ══════════════════════════════════════════════════════════════════════════════
# PRINT SUMMARY STATS
# ══════════════════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("  UPI TRANSACTION PULSE — EDA SUMMARY")
print("="*60)
print(f"\n📊 OVERVIEW")
print(f"   Period          : {m['month'].min().strftime('%b %Y')} → {m['month'].max().strftime('%b %Y')}")
print(f"   Total months    : {len(m)}")
print(f"   Apr 2019 volume : {m.iloc[0]['transactions_mn']:,.0f} Million")
print(f"   Dec 2024 volume : {m.iloc[-1]['transactions_mn']:,.0f} Million")
print(f"   5Y growth       : {m.iloc[-1]['transactions_mn']/m.iloc[0]['transactions_mn']:.1f}x")

print(f"\n🏦 BANKS")
b_dec24 = b[b['month'] == b['month'].max()].sort_values('market_share_pct', ascending=False)
for _, row in b_dec24.head(5).iterrows():
    print(f"   {row['bank_name']:<28}: {row['market_share_pct']:.1f}%")

print(f"\n📱 APPS (Dec 2024)")
a_dec24 = a[a['month'] == a['month'].max()].sort_values('market_share_pct', ascending=False)
for _, row in a_dec24.head(4).iterrows():
    print(f"   {row['app_name']:<20}: {row['market_share_pct']:.1f}%")

print(f"\n🪔 FESTIVALS")
for fest, lift in f.groupby('festival')['txn_lift_pct'].mean().sort_values(ascending=False).items():
    print(f"   {fest:<30}: +{lift:.1f}% lift")

print("\n✅ All 4 figures saved as PNG files.")
print("   Open fig1_overview.png, fig2_banks.png, fig3_apps_festival.png, fig4_states.png")
print("\n💡 HOW TO USE WITH POWER BI:")
print("   1. Open UPI_Transaction_Pulse_PowerBI.xlsx in Power BI Desktop")
print("   2. Get Data → Excel → select all sheets")
print("   3. Use 'month' column as date axis across all tables")
print("   4. Create relationships: Monthly[month] → Bank[month] → Apps[month]")
print("   5. PBI Summary sheet = pre-joined flat table ready for visuals")
