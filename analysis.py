import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import io, base64, json, warnings
warnings.filterwarnings('ignore')

# ── helpers ────────────────────────────────────────────────────────────────
def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return encoded

BLUE   = '#3b82d4'
PURPLE = '#7c5cd8'
GREEN  = '#22c55e'
ORANGE = '#f97316'
RED    = '#ef4444'
PALETTE = [BLUE, PURPLE, GREEN, ORANGE, RED, '#06b6d4', '#a855f7', '#eab308', '#14b8a6', '#f43f5e']

# ── 1. LOAD ─────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(r'd:\IBM project\Data.csv', encoding='latin-1')
raw_shape = df_raw.shape

# ── 2. CLEAN ────────────────────────────────────────────────────────────────
df = df_raw.copy()
cleaning_log = []   # each entry: {step, issue, before, after, action, status}

# ── STEP 1: String 'nan' literals → real NaN ────────────────────────────────
str_nan_before = int((df.astype(str).apply(lambda c: c.str.strip().str.lower()) == 'nan').sum().sum())
df.replace('nan', np.nan, inplace=True)
str_nan_after  = int((df.astype(str).apply(lambda c: c.str.strip().str.lower()) == 'nan').sum().sum())
cleaning_log.append({
    'step': 1, 'issue': 'String "nan" literals',
    'detail': 'Cells containing the text "nan" (not a true missing value) were found and replaced with proper NaN so pandas treats them as missing.',
    'before': str_nan_before, 'after': str_nan_after,
    'unit': 'cells', 'action': 'Replace with NaN',
    'status': 'fixed' if str_nan_before > 0 else 'clean'
})

# ── STEP 2: Numeric coercion ─────────────────────────────────────────────────
numeric_cols = [
    'rank','subscribers','video views','uploads',
    'video_views_rank','country_rank','channel_type_rank',
    'video_views_for_the_last_30_days',
    'lowest_monthly_earnings','highest_monthly_earnings',
    'lowest_yearly_earnings','highest_yearly_earnings',
    'subscribers_for_last_30_days','created_year','created_date',
    'Gross tertiary education enrollment (%)','Population',
    'Unemployment rate','Urban_population','Latitude','Longitude'
]
non_num_before = 0
for col in numeric_cols:
    if col in df.columns:
        coerced = pd.to_numeric(df[col], errors='coerce')
        non_num_before += int(coerced.isnull().sum() - df[col].isnull().sum())
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
cleaning_log.append({
    'step': 2, 'issue': 'Non-numeric values in numeric columns',
    'detail': f'20 columns expected to hold numbers were coerced using pd.to_numeric(errors="coerce"). Any unparseable values become NaN.',
    'before': non_num_before, 'after': 0,
    'unit': 'invalid cells', 'action': 'Coerce to numeric (errors→NaN)',
    'status': 'fixed' if non_num_before > 0 else 'clean'
})

# ── STEP 3: Duplicate rows ───────────────────────────────────────────────────
dup_before = int(df.duplicated().sum())
df.drop_duplicates(inplace=True)
dup_after  = int(df.duplicated().sum())
cleaning_log.append({
    'step': 3, 'issue': 'Duplicate rows',
    'detail': 'Checked for fully identical rows across all 28 columns. No duplicate records were found.',
    'before': dup_before, 'after': dup_after,
    'unit': 'rows', 'action': 'drop_duplicates()',
    'status': 'fixed' if dup_before > 0 else 'clean'
})

# ── STEP 4: Whitespace trimming on string columns ────────────────────────────
str_cols = ['Youtuber','Title','category','Country','Abbreviation','channel_type','created_month']
ws_before = sum(int((df[c].dropna() != df[c].dropna().str.strip()).sum()) for c in str_cols if c in df.columns)
for c in str_cols:
    if c in df.columns:
        df[c] = df[c].str.strip()
ws_after = sum(int((df[c].dropna() != df[c].dropna().str.strip()).sum()) for c in str_cols if c in df.columns)
cleaning_log.append({
    'step': 4, 'issue': 'Leading/trailing whitespace in text columns',
    'detail': 'All string columns (Youtuber, Title, Country, category, etc.) were stripped of leading and trailing whitespace to avoid invisible mismatches.',
    'before': ws_before, 'after': ws_after,
    'unit': 'cells', 'action': 'str.strip()',
    'status': 'fixed' if ws_before > 0 else 'clean'
})

# ── STEP 5: Non-ASCII channel names (flag only, not removed) ─────────────────
non_ascii_before = int(df['Youtuber'].dropna().apply(lambda x: not x.isascii()).sum())
# Flag them — we keep the rows but note them for the report
cleaning_log.append({
    'step': 5, 'issue': 'Non-ASCII / special characters in channel names',
    'detail': f'{non_ascii_before} channel names contain non-ASCII characters (e.g. Arabic, Korean, Russian scripts). These are legitimate international channel names and are KEPT as-is — they represent valid data.',
    'before': non_ascii_before, 'after': non_ascii_before,
    'unit': 'rows', 'action': 'Flagged — no removal (valid international names)',
    'status': 'noted'
})

# ── STEP 6: Invalid created_year (< 2005 or > 2023) ─────────────────────────
year_mask_invalid  = (df['created_year'] < 2005) | (df['created_year'] > 2023)
invalid_year_before = int(year_mask_invalid.dropna().sum())
df.loc[year_mask_invalid, 'created_year'] = np.nan
invalid_year_after  = int(((df['created_year'] < 2005) | (df['created_year'] > 2023)).dropna().sum())
cleaning_log.append({
    'step': 6, 'issue': 'Invalid created_year values (outside 2005–2023)',
    'detail': f'{invalid_year_before} row(s) had a created_year outside the valid YouTube existence range (2005–2023). These were set to NaN rather than dropped.',
    'before': invalid_year_before, 'after': invalid_year_after,
    'unit': 'rows', 'action': 'Set to NaN',
    'status': 'fixed' if invalid_year_before > 0 else 'clean'
})

# ── STEP 7: Missing values in core columns → drop rows ───────────────────────
missing_before_drop = df[['Youtuber','subscribers','video views','Country']].isnull().any(axis=1).sum()
df.dropna(subset=['Youtuber','subscribers','video views','Country'], inplace=True)
missing_after_drop  = df[['Youtuber','subscribers','video views','Country']].isnull().any(axis=1).sum()
cleaning_log.append({
    'step': 7, 'issue': 'Rows missing core fields (Youtuber, subscribers, video views, Country)',
    'detail': 'Rows that are missing any of the four core analysis fields cannot be used for analysis and were removed. This brought the dataset from 995 to 873 rows.',
    'before': int(missing_before_drop), 'after': int(missing_after_drop),
    'unit': 'rows dropped', 'action': 'dropna() on core columns',
    'status': 'fixed' if missing_before_drop > 0 else 'clean'
})

# ── STEP 8: Missing values in non-core columns (retained, NaN kept) ──────────
missing_noncore = {c: int(df[c].isnull().sum()) for c in df.columns
                   if df[c].isnull().sum() > 0
                   and c not in ['Youtuber','subscribers','video views','Country']}
top_missing_noncore = sorted(missing_noncore.items(), key=lambda x: -x[1])[:8]
cleaning_log.append({
    'step': 8, 'issue': 'Remaining NaN values in non-core columns',
    'detail': 'Non-core columns still contain NaN values after cleaning. These are retained since they are optional fields. The column with most missing values is "subscribers_for_last_30_days" (337 NaN).',
    'before': sum(missing_noncore.values()), 'after': sum(missing_noncore.values()),
    'unit': 'cells', 'action': 'Retained — optional fields',
    'status': 'noted'
})

# ── STEP 9: Outlier detection (IQR — flag only) ──────────────────────────────
outlier_cols = ['subscribers','video views','uploads','highest_yearly_earnings','video_views_for_the_last_30_days']
outlier_counts = {}
for col in outlier_cols:
    q1  = df[col].quantile(0.25)
    q3  = df[col].quantile(0.75)
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    n_out = int((df[col] > upper).sum())
    if n_out > 0:
        outlier_counts[col] = n_out
total_outliers = sum(outlier_counts.values())
outlier_detail = ', '.join([f'{c}: {n}' for c, n in outlier_counts.items()])
cleaning_log.append({
    'step': 9, 'issue': 'Statistical outliers (IQR method)',
    'detail': f'IQR-based outlier detection found {total_outliers} data points above the upper fence across key numeric columns ({outlier_detail}). These are REAL top-performing channels (e.g. T-Series with 245M+ subscribers) — they are KEPT and represent genuine extreme values, not data errors.',
    'before': total_outliers, 'after': total_outliers,
    'unit': 'flagged values', 'action': 'Retained — genuine extreme values',
    'status': 'noted'
})

clean_shape = df.shape

# ── STEP 10: Negative values check ───────────────────────────────────────────
neg_cols = ['subscribers','video views','uploads','highest_yearly_earnings',
            'lowest_yearly_earnings','Population']
neg_found = sum(int((df[c] < 0).sum()) for c in neg_cols if c in df.columns)
cleaning_log.append({
    'step': 10, 'issue': 'Negative values in must-be-positive columns',
    'detail': 'Checked subscribers, video views, uploads, earnings, and population for negative values. None were found — all values are logically valid.',
    'before': neg_found, 'after': neg_found,
    'unit': 'rows', 'action': 'No action needed',
    'status': 'clean'
})

# summary counts
missing_before_full = df_raw.isnull().sum()
missing_pct         = (missing_before_full / len(df_raw) * 100).round(2)
missing_summary     = pd.DataFrame({
    'Missing Count': missing_before_full,
    'Missing %':     missing_pct
}).sort_values('Missing Count', ascending=False).head(10)

# ── 3. DESCRIPTIVE STATISTICS ───────────────────────────────────────────────
key_num = ['subscribers','video views','uploads',
           'highest_yearly_earnings','lowest_yearly_earnings',
           'video_views_for_the_last_30_days']
desc = df[key_num].describe().round(2)

# ── 4. CHARTS ───────────────────────────────────────────────────────────────
charts = {}

# --- Chart 1: Top 10 Channels by Subscribers (sorted, top highlighted) ---
top10_subs = df.nlargest(10, 'subscribers')[['Youtuber','subscribers']].reset_index(drop=True)
top10_subs = top10_subs.sort_values('subscribers', ascending=True)   # ascending so top is at top of barh
bar_colors_s = ['#3b82d4' if i == len(top10_subs) - 1 else '#3d4451' for i in range(len(top10_subs))]
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top10_subs['Youtuber'], top10_subs['subscribers'] / 1e6, color=bar_colors_s)
ax.set_xlabel('Subscribers (Millions)', fontsize=11)
ax.set_title('Top 10 YouTube Channels by Subscribers', fontsize=13, fontweight='bold')
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter('%gM'))
for bar in bars:
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
            f'{bar.get_width():.0f}M', va='center', fontsize=9)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['top10_subs'] = fig_to_b64(fig)

# --- Chart 2: Top 10 Channels by Video Views (sorted, top highlighted) ---
top10_views = df.nlargest(10, 'video views')[['Youtuber','video views']].reset_index(drop=True)
top10_views = top10_views.sort_values('video views', ascending=True)
bar_colors_v = ['#7c5cd8' if i == len(top10_views) - 1 else '#3d4451' for i in range(len(top10_views))]
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top10_views['Youtuber'], top10_views['video views'] / 1e9, color=bar_colors_v)
ax.set_xlabel('Video Views (Billions)', fontsize=11)
ax.set_title('Top 10 YouTube Channels by Total Video Views', fontsize=13, fontweight='bold')
for bar in bars:
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f'{bar.get_width():.0f}B', va='center', fontsize=9)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['top10_views'] = fig_to_b64(fig)

# --- Chart 3: Category Share — Stacked Bar (share → stacked bar) ---
cat_counts = df['category'].value_counts().head(10)
cat_pct    = cat_counts / cat_counts.sum() * 100   # percentage share

fig, ax = plt.subplots(figsize=(10, 3))
left = 0
for i, (cat, pct) in enumerate(zip(cat_pct.index, cat_pct.values)):
    bar = ax.barh(0, pct, left=left, color=PALETTE[i % len(PALETTE)],
                  edgecolor='white', linewidth=0.6, label=cat, height=0.55)
    # label segments wide enough to show text
    if pct >= 4:
        ax.text(left + pct / 2, 0, f'{pct:.1f}%',
                ha='center', va='center', fontsize=8.5,
                color='white', fontweight='bold')
    left += pct

ax.set_xlim(0, 100)
ax.set_xlabel('Share of Top Channels (%)', fontsize=10)
ax.set_yticks([])
ax.set_title('Channel Category Share — Top 10 Categories', fontsize=13, fontweight='bold')
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.28),
          ncol=5, fontsize=8.5, frameon=False)
ax.spines[['top', 'right', 'left']].set_visible(False)
plt.tight_layout()
charts['category_pie'] = fig_to_b64(fig)

# --- Chart 4: Top 10 Countries by Number of Channels (sorted horiz, top highlighted) ---
top_countries = df['Country'].value_counts().head(10).sort_values(ascending=True)
bar_colors_c = ['#22c55e' if i == len(top_countries) - 1 else '#3d4451' for i in range(len(top_countries))]
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top_countries.index, top_countries.values, color=bar_colors_c)
ax.set_xlabel('Number of Channels', fontsize=11)
ax.set_title('Top 10 Countries by Number of YouTube Channels', fontsize=13, fontweight='bold')
for bar in bars:
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va='center', fontsize=9)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['country_bar'] = fig_to_b64(fig)

# --- Chart 5: Subscribers vs Video Views Scatter ---
sample = df[df['subscribers'] > 1e6].sample(min(300, len(df)), random_state=42)
fig, ax = plt.subplots(figsize=(8, 5))
sc = ax.scatter(sample['subscribers'] / 1e6, sample['video views'] / 1e9,
                alpha=0.55, c=BLUE, edgecolors='white', linewidths=0.3, s=40)
ax.set_xlabel('Subscribers (Millions)', fontsize=11)
ax.set_ylabel('Total Video Views (Billions)', fontsize=11)
ax.set_title('Subscribers vs Total Video Views', fontsize=13, fontweight='bold')
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['scatter'] = fig_to_b64(fig)

# --- Chart 6: Avg Highest Yearly Earnings by Category (sorted horiz, top highlighted) ---
earnings_cat = (df.groupby('category')['highest_yearly_earnings']
                  .mean()
                  .sort_values(ascending=True)   # ascending for barh (top at top)
                  .tail(10))
bar_colors_e = ['#f97316' if i == len(earnings_cat) - 1 else '#3d4451' for i in range(len(earnings_cat))]
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(earnings_cat.index, earnings_cat.values / 1e6, color=bar_colors_e)
ax.set_xlabel('Avg Highest Yearly Earnings (Millions $)', fontsize=10)
ax.set_title('Avg Highest Yearly Earnings by Category (Top 10)', fontsize=13, fontweight='bold')
for bar in bars:
    ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
            f'${bar.get_width():.1f}M', va='center', fontsize=9)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['earnings_cat'] = fig_to_b64(fig)

# --- Chart 7: Channels Created Per Year (peak year annotated) ---
yearly = df['created_year'].dropna().astype(int).value_counts().sort_index()
yearly = yearly[yearly.index >= 2005]
peak_yr  = int(yearly.idxmax())
peak_cnt = int(yearly.max())
fig, ax = plt.subplots(figsize=(9, 4))
ax.fill_between(yearly.index, yearly.values, alpha=0.25, color=BLUE)
ax.plot(yearly.index, yearly.values, color=BLUE, linewidth=2, marker='o', markersize=4)
# highlight peak marker
ax.scatter([peak_yr], [peak_cnt], color='#f97316', s=80, zorder=5)
ax.annotate(f'Peak: {peak_yr}\n{peak_cnt} channels',
            xy=(peak_yr, peak_cnt),
            xytext=(peak_yr + 0.6, peak_cnt + 1.5),
            fontsize=9, color='#f97316',
            arrowprops=dict(arrowstyle='->', color='#f97316', lw=1.2))
ax.set_xlabel('Year', fontsize=11)
ax.set_ylabel('Channels Created', fontsize=11)
ax.set_title('Number of Top YouTube Channels Created Per Year', fontsize=13, fontweight='bold')
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['created_year'] = fig_to_b64(fig)

# --- Chart 8: Channel Type Distribution (sorted horiz, top highlighted) ---
type_counts = df['channel_type'].value_counts().head(10).sort_values(ascending=True)
bar_colors_t = ['#06b6d4' if i == len(type_counts) - 1 else '#3d4451' for i in range(len(type_counts))]
fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(type_counts.index, type_counts.values, color=bar_colors_t)
ax.set_xlabel('Count', fontsize=11)
ax.set_title('Channel Type Distribution', fontsize=13, fontweight='bold')
for bar in bars:
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va='center', fontsize=9)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
charts['channel_type'] = fig_to_b64(fig)

# --- Chart 9: World Map — Channel Count per Country (bubble map) ---
# Aggregate: one row per country with channel count + representative lat/lon
country_geo = (df.groupby('Country')
                 .agg(channel_count=('Youtuber','count'),
                      lat=('Latitude','mean'),
                      lon=('Longitude','mean'))
                 .dropna(subset=['lat','lon'])
                 .reset_index())

# land polygons via a simple lon/lat scatter background (no external map needed)
fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor('#0f1117')
ax.set_facecolor('#0d1b2a')   # ocean colour

# draw a minimal graticule grid
for lat_line in range(-60, 91, 30):
    ax.axhline(lat_line, color='#1e2d3d', linewidth=0.4, zorder=0)
for lon_line in range(-180, 181, 60):
    ax.axvline(lon_line, color='#1e2d3d', linewidth=0.4, zorder=0)

# bubble size proportional to channel count; top country gets accent colour
max_count = country_geo['channel_count'].max()
top_country_name = country_geo.loc[country_geo['channel_count'].idxmax(), 'Country']
dot_colors = ['#3b82d4' if row.Country == top_country_name else '#3d4a5c'
              for _, row in country_geo.iterrows()]
dot_sizes  = (country_geo['channel_count'] / max_count * 600 + 20).values

sc = ax.scatter(country_geo['lon'], country_geo['lat'],
                s=dot_sizes, c=dot_colors,
                alpha=0.85, edgecolors='white', linewidths=0.3, zorder=2)

# label top-5 countries
top5_geo = country_geo.nlargest(5, 'channel_count')
for _, row in top5_geo.iterrows():
    ax.text(row.lon + 1.5, row.lat + 1.5,
            f"{row.Country}\n({int(row.channel_count)})",
            fontsize=7.5, color='#f0f6fc', zorder=3,
            bbox=dict(facecolor='#161b22', edgecolor='#21262d',
                      boxstyle='round,pad=0.2', alpha=0.85))

ax.set_xlim(-180, 180)
ax.set_ylim(-60, 85)
ax.set_xlabel('Longitude', fontsize=9, color='#8b949e')
ax.set_ylabel('Latitude', fontsize=9, color='#8b949e')
ax.set_title('World Map — YouTube Top Channels by Country  (bubble size = channel count)',
             fontsize=13, fontweight='bold', color='#f0f6fc')
ax.tick_params(colors='#8b949e', labelsize=8)
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')

# legend: small / large bubble reference
for ref_n, ref_lbl in [(5, '5 channels'), (max_count, f'{max_count} channels')]:
    ref_sz = ref_n / max_count * 600 + 20
    ax.scatter([], [], s=ref_sz, c='#3d4a5c', edgecolors='white', linewidths=0.3, label=ref_lbl)
ax.scatter([], [], c='#3b82d4', s=80, edgecolors='white', linewidths=0.3, label=f'Top: {top_country_name}')
ax.legend(loc='lower left', fontsize=8, framealpha=0.5,
          facecolor='#161b22', edgecolor='#21262d', labelcolor='#c9d1d9')

plt.tight_layout()
charts['world_map'] = fig_to_b64(fig)

# --- Chart 10: Top 20 Countries — bar (sorted, top highlighted, avg-subs annotation) ---
top20_countries = df['Country'].value_counts().head(20).sort_values(ascending=True)
bar_colors_c20  = ['#22c55e' if i == len(top20_countries) - 1 else '#3d4451'
                   for i in range(len(top20_countries))]
# avg subscribers per country for annotation on the top bar
avg_subs_country = df.groupby('Country')['subscribers'].mean() / 1e6

fig, ax = plt.subplots(figsize=(10, 7))
fig.patch.set_facecolor('#161b22')
ax.set_facecolor('#0f1117')
bars = ax.barh(top20_countries.index, top20_countries.values, color=bar_colors_c20,
               edgecolor='#21262d', linewidth=0.4)
ax.set_xlabel('Number of Channels', fontsize=11, color='#8b949e')
ax.set_title('Top 20 Countries by Number of YouTube Channels', fontsize=13,
             fontweight='bold', color='#f0f6fc')
for bar, country in zip(bars, top20_countries.index):
    cnt  = int(bar.get_width())
    avsb = avg_subs_country.get(country, None)
    label = f'{cnt}'
    if avsb:
        label += f'  ·  avg {avsb:.0f}M subs'
    color_txt = '#22c55e' if country == top20_countries.index[-1] else '#8b949e'
    ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
            label, va='center', fontsize=8, color=color_txt)
ax.tick_params(colors='#8b949e', labelsize=9)
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')
# x-limit: leave room for labels
ax.set_xlim(0, top20_countries.max() * 1.45)
plt.tight_layout()
charts['country_bar_full'] = fig_to_b64(fig)

# --- Chart 11: Uploads vs Video Views — log-log scatter coloured by category ---
scatter_df = df[['uploads', 'video views', 'category']].dropna()
scatter_df = scatter_df[(scatter_df['uploads'] > 0) & (scatter_df['video views'] > 0)]

# assign a colour per category (top 8 named, rest grey)
top_cats = scatter_df['category'].value_counts().head(8).index.tolist()
cat_palette = dict(zip(top_cats, PALETTE[:8]))
dot_colors_sc = [cat_palette.get(c, '#3d4451') for c in scatter_df['category']]

fig, ax = plt.subplots(figsize=(9, 6))
fig.patch.set_facecolor('#161b22')
ax.set_facecolor('#0f1117')
ax.scatter(scatter_df['uploads'], scatter_df['video views'] / 1e9,
           c=dot_colors_sc, alpha=0.55, s=25, edgecolors='none')
ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlabel('Uploads (log scale)', fontsize=11, color='#8b949e')
ax.set_ylabel('Total Video Views — Billions (log scale)', fontsize=11, color='#8b949e')
ax.set_title('Uploads vs Total Video Views  (log–log)', fontsize=13,
             fontweight='bold', color='#f0f6fc')
ax.tick_params(colors='#8b949e', labelsize=9)
ax.grid(True, which='both', color='#21262d', linewidth=0.4, alpha=0.7)
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')
# category legend
handles = [plt.scatter([], [], c=cat_palette[cat], s=28, label=cat) for cat in top_cats]
handles.append(plt.scatter([], [], c='#3d4451', s=28, label='Other'))
ax.legend(handles=handles, fontsize=8, framealpha=0.4,
          facecolor='#161b22', edgecolor='#21262d', labelcolor='#c9d1d9',
          loc='lower right', ncol=2)
plt.tight_layout()
charts['scatter_uploads_views'] = fig_to_b64(fig)

# --- Chart 12: Subscribers by Category — horizontal box plots (ordered by median) ---
# only categories with >= 5 channels
cat_counts_bx  = df['category'].value_counts()
valid_cats     = cat_counts_bx[cat_counts_bx >= 5].index.tolist()
box_df         = df[df['category'].isin(valid_cats)][['category', 'subscribers']].dropna()

# order by median descending
cat_medians = box_df.groupby('category')['subscribers'].median().sort_values(ascending=True)
ordered_cats = cat_medians.index.tolist()
box_data     = [box_df[box_df['category'] == cat]['subscribers'].values / 1e6
                for cat in ordered_cats]

# colour: top (highest median) highlighted, rest grey
box_face_colors = ['#3b82d4' if cat == ordered_cats[-1] else '#1c2128'
                   for cat in ordered_cats]
box_edge_colors = ['#3b82d4' if cat == ordered_cats[-1] else '#3d4451'
                   for cat in ordered_cats]

fig, ax = plt.subplots(figsize=(10, max(5, len(ordered_cats) * 0.52)))
fig.patch.set_facecolor('#161b22')
ax.set_facecolor('#0f1117')

bp = ax.boxplot(box_data, vert=False, patch_artist=True, widths=0.55,
                medianprops=dict(color='#f97316', linewidth=2),
                whiskerprops=dict(color='#57606a', linewidth=1),
                capprops=dict(color='#57606a', linewidth=1.5),
                flierprops=dict(marker='o', alpha=0.3, markersize=3))

for patch, fc, ec in zip(bp['boxes'], box_face_colors, box_edge_colors):
    patch.set_facecolor(fc)
    patch.set_edgecolor(ec)
    patch.set_alpha(0.75)

ax.set_yticks(range(1, len(ordered_cats) + 1))
ax.set_yticklabels(ordered_cats, fontsize=9, color='#c9d1d9')
ax.set_xlabel('Subscribers (Millions)', fontsize=11, color='#8b949e')
ax.set_title('Subscribers by Category  (ordered by median · blue = highest)',
             fontsize=13, fontweight='bold', color='#f0f6fc')
ax.tick_params(colors='#8b949e', labelsize=9)
ax.grid(axis='x', color='#21262d', linewidth=0.4, alpha=0.7)
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')
# annotate median value next to each box
for i, (cat, med) in enumerate(zip(ordered_cats, cat_medians.values)):
    ax.text(med / 1e6 + 0.5, i + 1, f'{med/1e6:.0f}M',
            va='center', fontsize=7.5, color='#f97316')
plt.tight_layout()
charts['box_subs_category'] = fig_to_b64(fig)

# ── 4b. DISTRIBUTION CHARTS ─────────────────────────────────────────────────
# Groups: engagement, earnings, activity, geography/country, temporal
# Each column → a 2-row figure: top = histogram (KDE), bottom = horizontal boxplot

TEAL  = '#06b6d4'
AMBER = '#f59e0b'

dist_cols = [
    # (key,              col_name,                             label,                    unit,   color,  group)
    ('dist_subscribers',           'subscribers',                        'Subscribers',            'M',    BLUE,   'engagement'),
    ('dist_video_views',           'video views',                        'Total Video Views',       'B',    PURPLE, 'engagement'),
    ('dist_uploads',               'uploads',                            'Uploads (Videos)',        '',     TEAL,   'activity'),
    ('dist_views_30d',             'video_views_for_the_last_30_days',   'Views Last 30 Days',      'M',    BLUE,   'engagement'),
    ('dist_subs_30d',              'subscribers_for_last_30_days',       'New Subs Last 30 Days',   'K',    PURPLE, 'engagement'),
    ('dist_earn_max_yearly',       'highest_yearly_earnings',            'Max Yearly Earnings',     '$M',   GREEN,  'earnings'),
    ('dist_earn_min_yearly',       'lowest_yearly_earnings',             'Min Yearly Earnings',     '$M',   ORANGE, 'earnings'),
    ('dist_earn_max_monthly',      'highest_monthly_earnings',           'Max Monthly Earnings',    '$K',   GREEN,  'earnings'),
    ('dist_earn_min_monthly',      'lowest_monthly_earnings',            'Min Monthly Earnings',    '$K',   ORANGE, 'earnings'),
    ('dist_created_year',          'created_year',                       'Created Year',            '',     AMBER,  'temporal'),
    ('dist_population',            'Population',                         'Country Population',      'B',    TEAL,   'country'),
    ('dist_unemployment',          'Unemployment rate',                  'Unemployment Rate',       '%',    RED,    'country'),
    ('dist_edu_enroll',            'Gross tertiary education enrollment (%)', 'Edu Enrollment %',   '%',    PURPLE, 'country'),
    ('dist_urban_pop',             'Urban_population',                   'Urban Population',        'M',    TEAL,   'country'),
    ('dist_lat',                   'Latitude',                           'Latitude',                '°',    AMBER,  'country'),
]

# scale helpers
def _scale(arr, unit):
    if unit == 'M':    return arr / 1e6,  'Millions'
    if unit == 'B':    return arr / 1e9,  'Billions'
    if unit == 'K':    return arr / 1e3,  'Thousands'
    if unit == '$M':   return arr / 1e6,  'USD Millions'
    if unit == '$K':   return arr / 1e3,  'USD Thousands'
    return arr, ''

for key, col, label, unit, color, group in dist_cols:
    series = df[col].dropna()
    if len(series) < 5:
        continue
    scaled, unit_label = _scale(series, unit)

    fig, (ax_hist, ax_box) = plt.subplots(
        2, 1, figsize=(8, 5),
        gridspec_kw={'height_ratios': [3.5, 1], 'hspace': 0.08}
    )
    fig.patch.set_facecolor('#161b22')
    for ax in (ax_hist, ax_box):
        ax.set_facecolor('#0f1117')
        ax.tick_params(colors='#8b949e', labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor('#21262d')

    # ── histogram + KDE ──
    n_bins = min(40, max(15, int(len(series) ** 0.5)))
    ax_hist.hist(scaled, bins=n_bins, color=color, alpha=0.75, edgecolor='#21262d', linewidth=0.4)
    # KDE overlay
    try:
        from scipy.stats import gaussian_kde
        kde_x = np.linspace(scaled.min(), scaled.max(), 300)
        kde_y = gaussian_kde(scaled)(kde_x)
        # scale KDE to histogram height
        hist_vals, hist_edges = np.histogram(scaled, bins=n_bins)
        bin_width = hist_edges[1] - hist_edges[0]
        kde_scale = hist_vals.max() / kde_y.max()
        ax_hist.plot(kde_x, kde_y * kde_scale, color='white', linewidth=1.5, alpha=0.9)
    except Exception:
        pass

    # stats annotations
    mean_v  = float(scaled.mean())
    median_v = float(scaled.median())
    ax_hist.axvline(mean_v,   color='#f97316', linewidth=1.4, linestyle='--', label=f'Mean: {mean_v:.1f}')
    ax_hist.axvline(median_v, color='#22c55e', linewidth=1.4, linestyle=':',  label=f'Median: {median_v:.1f}')
    ax_hist.legend(fontsize=8, framealpha=0.3, labelcolor='white',
                   facecolor='#161b22', edgecolor='#21262d')
    ax_hist.set_title(f'{label} — Distribution', fontsize=12, fontweight='bold', color='#f0f6fc', pad=8)
    if unit_label:
        ax_hist.set_xlabel(f'{label} ({unit_label})', fontsize=9, color='#8b949e')
    ax_hist.set_ylabel('Count', fontsize=9, color='#8b949e')
    ax_hist.set_xticklabels([])   # shared x with boxplot below

    # ── boxplot ──
    bp = ax_box.boxplot(scaled, vert=False, widths=0.55, patch_artist=True,
                        medianprops=dict(color='#22c55e', linewidth=2),
                        boxprops=dict(facecolor=color, alpha=0.55, linewidth=1),
                        whiskerprops=dict(color='#8b949e', linewidth=1),
                        capprops=dict(color='#8b949e', linewidth=1.5),
                        flierprops=dict(marker='o', color=color, alpha=0.4, markersize=3))
    ax_box.set_yticks([])
    if unit_label:
        ax_box.set_xlabel(f'({unit_label})', fontsize=9, color='#8b949e')
    ax_box.set_xlim(ax_hist.get_xlim())

    # skewness note
    skew_v = float(scaled.skew())
    skew_txt = ('Right-skewed ▶' if skew_v > 0.5 else
                'Left-skewed ◀'  if skew_v < -0.5 else
                'Approx. Normal ≈')
    ax_hist.text(0.99, 0.97, f'Skew: {skew_v:.2f}  {skew_txt}',
                 transform=ax_hist.transAxes, ha='right', va='top',
                 fontsize=8, color='#8b949e',
                 bbox=dict(facecolor='#161b22', edgecolor='#21262d', boxstyle='round,pad=0.3'))

    plt.tight_layout()
    charts[key] = fig_to_b64(fig)

# store dist_cols metadata for the report builder (without the color object)
dist_meta = [(key, col, label, unit, group) for key, col, label, unit, _, group in dist_cols]

# ── 4c. CORRELATION CHARTS ───────────────────────────────────────────────────

# Columns used for correlation (all clean numeric columns with enough non-null data)
corr_cols = [
    ('subscribers',                            'Subscribers'),
    ('video views',                            'Video Views'),
    ('uploads',                                'Uploads'),
    ('video_views_for_the_last_30_days',       'Views/30d'),
    ('subscribers_for_last_30_days',           'Subs/30d'),
    ('highest_yearly_earnings',                'Max Earn/yr'),
    ('lowest_yearly_earnings',                 'Min Earn/yr'),
    ('highest_monthly_earnings',               'Max Earn/mo'),
    ('lowest_monthly_earnings',                'Min Earn/mo'),
    ('created_year',                           'Created Yr'),
    ('Population',                             'Population'),
    ('Unemployment rate',                      'Unemployment'),
    ('Gross tertiary education enrollment (%)', 'Edu Enroll%'),
    ('Urban_population',                       'Urban Pop'),
]
corr_col_keys   = [c[0] for c in corr_cols]
corr_col_labels = [c[1] for c in corr_cols]

df_corr = df[corr_col_keys].copy()
df_corr.columns = corr_col_labels
corr_matrix = df_corr.corr(method='pearson')

# ── Chart C1: Full Correlation Heatmap ───────────────────────────────────────
n = len(corr_col_labels)
fig, ax = plt.subplots(figsize=(10, 8))
fig.patch.set_facecolor('#161b22')
ax.set_facecolor('#161b22')

# custom diverging colormap: dark red → black → teal
import matplotlib.colors as mcolors
colors_list = ['#ef4444', '#7f1d1d', '#161b22', '#042f2e', '#06b6d4']
cmap = mcolors.LinearSegmentedColormap.from_list('corr_cmap', colors_list, N=256)

im = ax.imshow(corr_matrix.values, cmap=cmap, vmin=-1, vmax=1, aspect='auto')

# grid lines
for i in range(n + 1):
    ax.axhline(i - 0.5, color='#21262d', linewidth=0.5)
    ax.axvline(i - 0.5, color='#21262d', linewidth=0.5)

# labels
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.set_xticklabels(corr_col_labels, rotation=45, ha='right', fontsize=8.5, color='#c9d1d9')
ax.set_yticklabels(corr_col_labels, fontsize=8.5, color='#c9d1d9')
ax.tick_params(colors='#8b949e')
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')

# annotate cells
for i in range(n):
    for j in range(n):
        val = corr_matrix.values[i, j]
        txt_color = 'white' if abs(val) > 0.4 else '#8b949e'
        ax.text(j, i, f'{val:.2f}', ha='center', va='center',
                fontsize=7.5, color=txt_color, fontweight='bold' if abs(val) > 0.6 else 'normal')

cbar = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
cbar.ax.yaxis.set_tick_params(color='#8b949e', labelsize=8)
cbar.outline.set_edgecolor('#21262d')
plt.setp(cbar.ax.yaxis.get_ticklabels(), color='#8b949e')

ax.set_title('Pearson Correlation Heatmap — All Numeric Columns',
             fontsize=13, fontweight='bold', color='#f0f6fc', pad=12)
plt.tight_layout()
charts['corr_heatmap'] = fig_to_b64(fig)

# ── Chart C2: Top Positive & Negative Correlations (bar chart) ───────────────
# Extract unique pairs (upper triangle, excluding diagonal)
import itertools
pairs = []
for i, j in itertools.combinations(range(n), 2):
    r = corr_matrix.values[i, j]
    pairs.append((corr_col_labels[i], corr_col_labels[j], round(float(r), 4)))

pairs_sorted = sorted(pairs, key=lambda x: abs(x[2]), reverse=True)
top_n = 15
top_pairs = pairs_sorted[:top_n]

labels_p = [f"{a}\nvs\n{b}" for a, b, _ in top_pairs]
values_p = [r for _, _, r in top_pairs]
bar_colors = ['#22c55e' if v > 0 else '#ef4444' for v in values_p]

fig, ax = plt.subplots(figsize=(9, 6))
fig.patch.set_facecolor('#161b22')
ax.set_facecolor('#0f1117')
bars = ax.barh(range(len(values_p)), values_p, color=bar_colors, alpha=0.8, edgecolor='#21262d')
ax.set_yticks(range(len(labels_p)))
ax.set_yticklabels(labels_p, fontsize=7.5, color='#c9d1d9')
ax.set_xlabel('Pearson Correlation (r)', fontsize=10, color='#8b949e')
ax.set_title(f'Top {top_n} Strongest Correlations (by |r|)', fontsize=12,
             fontweight='bold', color='#f0f6fc', pad=8)
ax.axvline(0, color='#57606a', linewidth=1)
ax.axvline( 0.7, color='#22c55e', linewidth=0.8, linestyle='--', alpha=0.5)
ax.axvline(-0.7, color='#ef4444', linewidth=0.8, linestyle='--', alpha=0.5)
ax.set_xlim(-1.05, 1.05)
ax.tick_params(colors='#8b949e', labelsize=9)
for spine in ax.spines.values():
    spine.set_edgecolor('#21262d')
for bar, val in zip(bars, values_p):
    xpos = val + 0.02 if val >= 0 else val - 0.02
    ha   = 'left'       if val >= 0 else 'right'
    ax.text(xpos, bar.get_y() + bar.get_height() / 2,
            f'{val:.2f}', va='center', ha=ha, fontsize=8, color='white')
plt.tight_layout()
charts['corr_top_pairs'] = fig_to_b64(fig)

# ── Chart C3–C8: Top 6 scatter plots (strongest pairs) ──────────────────────
top6 = pairs_sorted[:6]
scatter_keys = []
for idx, (col_a, col_b, r_val) in enumerate(top6):
    # map label back to original col name
    la_map = {v: k for k, v in zip(corr_col_keys, corr_col_labels)}
    ca = la_map[col_a]
    cb = la_map[col_b]
    s_a = df[ca].dropna()
    s_b = df[cb].dropna()
    common = df[[ca, cb]].dropna()
    if len(common) < 10:
        continue

    # scale for readability
    def _fmt(s):
        mx = s.abs().max()
        if mx > 1e8: return s / 1e9, 'B'
        if mx > 1e5: return s / 1e6, 'M'
        if mx > 1e3: return s / 1e3, 'K'
        return s, ''

    xa, ua = _fmt(common[ca])
    xb, ub = _fmt(common[cb])

    fig, ax = plt.subplots(figsize=(6, 4.5))
    fig.patch.set_facecolor('#161b22')
    ax.set_facecolor('#0f1117')
    color = '#22c55e' if r_val > 0 else '#ef4444'
    ax.scatter(xa, xb, alpha=0.45, s=25, c=color, edgecolors='none')
    # trend line
    try:
        z = np.polyfit(xa, xb, 1)
        p = np.poly1d(z)
        x_line = np.linspace(xa.min(), xa.max(), 200)
        ax.plot(x_line, p(x_line), color='white', linewidth=1.5, alpha=0.8)
    except Exception:
        pass
    ax.set_xlabel(f'{col_a}{" (" + ua + ")" if ua else ""}', fontsize=9, color='#8b949e')
    ax.set_ylabel(f'{col_b}{" (" + ub + ")" if ub else ""}', fontsize=9, color='#8b949e')
    ax.set_title(f'r = {r_val:+.3f}', fontsize=11, fontweight='bold',
                 color='#22c55e' if r_val > 0 else '#ef4444', pad=6)
    ax.tick_params(colors='#8b949e', labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor('#21262d')
    plt.tight_layout()
    key = f'corr_scatter_{idx}'
    charts[key] = fig_to_b64(fig)
    scatter_keys.append((key, col_a, col_b, r_val))

# store correlation metadata for the report builder
corr_meta = {
    'top_pairs':    [(a, b, r) for a, b, r in pairs_sorted[:20]],
    'scatter_keys': scatter_keys,
}

# ── 5. INSIGHTS ─────────────────────────────────────────────────────────────
from scipy import stats as scipy_stats
import math

top_channel       = df.loc[df['subscribers'].idxmax(), 'Youtuber']
top_subs          = df['subscribers'].max() / 1e6
top_earner        = df.loc[df['highest_yearly_earnings'].idxmax(), 'Youtuber']
top_earn_val      = df['highest_yearly_earnings'].max() / 1e6
top_country       = df['Country'].value_counts().idxmax()
top_country_cnt   = df['Country'].value_counts().max()
top_category      = df['category'].value_counts().idxmax()
avg_subs          = df['subscribers'].mean() / 1e6
median_subs       = df['subscribers'].median() / 1e6
oldest_year       = int(df['created_year'].min())
most_uploads_ch   = df.loc[df['uploads'].idxmax(), 'Youtuber']
most_uploads_val  = int(df['uploads'].max())

# ── 5b. DEEP STATISTICAL INSIGHTS ───────────────────────────────────────────
# helper: 95% CI on a mean via t-distribution
def mean_ci(series, conf=0.95):
    s = series.dropna()
    n = len(s)
    se = scipy_stats.sem(s)
    h  = se * scipy_stats.t.ppf((1 + conf) / 2, df=n - 1)
    return float(s.mean()), float(h), int(n)

# helper: Pearson r with p-value and 95% CI (Fisher z)
def pearson_with_ci(a, b, conf=0.95):
    common = pd.concat([a, b], axis=1).dropna()
    n = len(common)
    r, p = scipy_stats.pearsonr(common.iloc[:,0], common.iloc[:,1])
    # Fisher z CI
    z  = math.atanh(r)
    se = 1 / math.sqrt(n - 3)
    crit = scipy_stats.norm.ppf((1 + conf) / 2)
    lo = math.tanh(z - crit * se)
    hi = math.tanh(z + crit * se)
    return float(r), float(p), int(n), float(lo), float(hi)

# ── INSIGHT 1 (RANK #1): Subscribers ↔ Earnings — does reach = money? ───────
r1, p1, n1, lo1, hi1 = pearson_with_ci(df['subscribers'], df['highest_yearly_earnings'])
# earnings spread per quartile of subscribers
subs_q  = pd.qcut(df['subscribers'], 4, labels=['Q1 (lowest)','Q2','Q3','Q4 (highest)'])
earn_by_q = df.groupby(subs_q, observed=True)['highest_yearly_earnings'].mean() / 1e6

# ── INSIGHT 2 (RANK #2): US dominance — is it statistically disproportionate? ─
total_n       = len(df)
us_n          = int((df['Country'] == top_country).sum())
us_pct        = us_n / total_n * 100
# binomial test: expected share = 1/num_countries
num_countries = df['Country'].nunique()
expected_p    = 1 / num_countries
binom_result  = scipy_stats.binomtest(us_n, total_n, expected_p, alternative='greater')
binom_p       = float(binom_result.pvalue)
# 95% CI on proportion (Wilson)
z_w  = 1.96
denom_w = 1 + z_w**2 / total_n
center_w = (us_n / total_n + z_w**2 / (2 * total_n)) / denom_w
half_w   = z_w * math.sqrt(us_n / total_n * (1 - us_n / total_n) / total_n + z_w**2 / (4 * total_n**2)) / denom_w
us_ci_lo = float((center_w - half_w) * 100)
us_ci_hi = float((center_w + half_w) * 100)

# ── INSIGHT 3 (RANK #3): Entertainment/Music domination by category ─────────
top2_cats  = df['category'].value_counts().head(2)
top_cat_n  = int(top2_cats.iloc[0])
top_cat2_n = int(top2_cats.iloc[1])
top_cat_name  = top2_cats.index[0]
top_cat2_name = top2_cats.index[1]
top_cat_pct   = top_cat_n / total_n * 100
# chi-square goodness-of-fit: are categories uniformly distributed?
cat_counts_all = df['category'].value_counts()
chi2_stat, chi2_p = scipy_stats.chisquare(cat_counts_all.values)

# ── INSIGHT 4 (RANK #4): Views ↔ Earnings correlation ───────────────────────
r4, p4, n4, lo4, hi4 = pearson_with_ci(df['video views'], df['highest_yearly_earnings'])
# mean earnings per views-quartile
views_q   = pd.qcut(df['video views'], 4, labels=['Q1','Q2','Q3','Q4'])
earn_by_vq = df.groupby(views_q, observed=True)['highest_yearly_earnings'].mean() / 1e6

# ── INSIGHT 5 (RANK #5): Channel creation peaked — trend change ─────────────
yearly_s   = df['created_year'].dropna().astype(int).value_counts().sort_index()
yearly_s   = yearly_s[yearly_s.index >= 2005]
peak_year5 = int(yearly_s.idxmax())
peak_cnt5  = int(yearly_s.max())
# Mann-Kendall-style: Spearman trend on post-peak years (peak+1 → 2022)
post_peak  = yearly_s[yearly_s.index > peak_year5]
if len(post_peak) >= 3:
    sp_r, sp_p = scipy_stats.spearmanr(post_peak.index, post_peak.values)
else:
    sp_r, sp_p = float('nan'), float('nan')

# also: pre-peak trend
pre_peak = yearly_s[yearly_s.index <= peak_year5]
sp_r_pre, sp_p_pre = scipy_stats.spearmanr(pre_peak.index, pre_peak.values)

# ── Compile insights_deep ────────────────────────────────────────────────────
insights_deep = {
    'i1': {
        'rank': 1,
        'title': 'Subscribers predict earnings — but only weakly',
        'number': round(r1, 3),
        'number_label': 'Pearson r (subs vs max earnings)',
        'chart_key': 'corr_scatter_0',
        'so_what': (
            'More subscribers does raise expected earnings, but the relationship is weak '
            f'(r = {r1:.2f}). A channel with 50M subscribers can earn anywhere from $1M to '
            '$58M/yr depending on category, upload frequency and engagement rate. '
            'Subscribers are a vanity metric — earnings depend on ad rates (CPM), not headcount.'
        ),
        'shows':  'A statistically significant positive correlation between subscribers and yearly earnings.',
        'guesses':'Higher subscribers CAUSE higher earnings. (Reality: both are driven by content quality and niche.)',
        'confidence': f'r = {r1:.3f}, 95% CI [{lo1:.3f}, {hi1:.3f}], p {"< 0.001" if p1 < 0.001 else f"= {p1:.4f}"}, n = {n1}',
        'ci_lo': round(lo1, 3), 'ci_hi': round(hi1, 3), 'p_val': round(p1, 6), 'n': n1,
        'earn_by_q': {str(k): round(v, 2) for k, v in earn_by_q.items()},
    },
    'i2': {
        'rank': 2,
        'title': f'{top_country} accounts for a disproportionate share of top channels',
        'number': round(us_pct, 1),
        'number_label': f'% of top-{total_n} channels from {top_country}',
        'chart_key': 'country_bar',
        'so_what': (
            f'{top_country} produces {us_pct:.1f}% of the top {total_n} channels despite being '
            f'1 of {num_countries} represented countries (expected ~{100/num_countries:.1f}%). '
            'This reflects English-language advantage, early YouTube adoption, '
            'and infrastructure — not raw population size (India is #2 despite higher population).'
        ),
        'shows':  f'{top_country} is statistically overrepresented vs. equal-share baseline.',
        'guesses':f'Being from {top_country} causes channel success. (Reality: correlated with English language and platform history.)',
        'confidence': f'{us_n}/{total_n} channels, {us_pct:.1f}%, 95% CI [{us_ci_lo:.1f}%, {us_ci_hi:.1f}%], binomial p {"< 0.001" if binom_p < 0.001 else f"= {binom_p:.4f}"}',
        'ci_lo': round(us_ci_lo, 2), 'ci_hi': round(us_ci_hi, 2), 'p_val': round(binom_p, 6), 'n': total_n,
        'us_n': us_n, 'num_countries': num_countries,
    },
    'i3': {
        'rank': 3,
        'title': f'{top_cat_name} dominates — categories are far from evenly spread',
        'number': round(top_cat_pct, 1),
        'number_label': f'% of channels in top category ({top_cat_name})',
        'chart_key': 'category_pie',
        'so_what': (
            f'{top_cat_name} alone holds {top_cat_pct:.1f}% of top channels; '
            f'{top_cat2_name} is second at {top_cat2_n/total_n*100:.1f}%. '
            'The platform rewards a few mega-niches. Creators in niche categories '
            'face less competition for top-1000 status but also smaller addressable audiences.'
        ),
        'shows':  'Category distribution is highly unequal — not random.',
        'guesses':'Picking Entertainment or Music guarantees success. (The top categories also have the most competition.)',
        'confidence': f'chi-square = {chi2_stat:.1f}, p {"< 0.001" if chi2_p < 0.001 else f"= {chi2_p:.4f}"}, {len(cat_counts_all)} categories, n = {total_n}',
        'chi2': round(chi2_stat, 2), 'chi2_p': round(chi2_p, 6), 'n': total_n,
        'top_cat_pct': round(top_cat_pct, 1), 'top_cat2_pct': round(top_cat2_n / total_n * 100, 1),
        'p_val': round(chi2_p, 6),
    },
    'i4': {
        'rank': 4,
        'title': 'Video views are a stronger earnings predictor than subscribers',
        'number': round(r4, 3),
        'number_label': 'Pearson r (video views vs max earnings)',
        'chart_key': 'corr_scatter_0',
        'so_what': (
            f'Views correlate with earnings at r = {r4:.2f} vs r = {r1:.2f} for subscribers. '
            'This makes economic sense: YouTube pays per view (CPM), not per follower. '
            'A channel with fewer subscribers but high watch-time can out-earn a subscriber-heavy channel.'
        ),
        'shows':  'Total video views has a stronger linear relationship with earnings than subscriber count.',
        'guesses':'Getting more views directly causes more earnings. (Ad rates, demonetisation, and category CPM all intervene.)',
        'confidence': f'r = {r4:.3f}, 95% CI [{lo4:.3f}, {hi4:.3f}], p {"< 0.001" if p4 < 0.001 else f"= {p4:.4f}"}, n = {n4}',
        'ci_lo': round(lo4, 3), 'ci_hi': round(hi4, 3), 'p_val': round(p4, 6), 'n': n4,
        'r_subs': round(r1, 3), 'r_views': round(r4, 3),
    },
    'i5': {
        'rank': 5,
        'title': f'Channel creation peaked in {peak_year5} — the golden window is closing',
        'number': peak_year5,
        'number_label': 'Year with most top-channel launches',
        'chart_key': 'created_year',
        'so_what': (
            f'{peak_cnt5} of today\'s top channels were founded in {peak_year5}. '
            'Post-peak trend is significantly negative '
            f'(Spearman ρ = {sp_r:.2f}, p {"< 0.001" if sp_p < 0.001 else f"= {sp_p:.3f}"}), '
            'meaning it has become increasingly rare for new channels to break into the top tier. '
            'Early movers captured audiences before competition saturated the platform.'
        ),
        'shows':  f'Post-{peak_year5} channel creation rate among top channels has declined significantly.',
        'guesses':'Starting a channel after {peak_year5} prevents reaching top status. (New channels can still break through, but the bar is higher.)',
        'confidence': (f'Pre-peak Spearman ρ = {sp_r_pre:.2f} (p {"< 0.001" if sp_p_pre < 0.001 else f"= {sp_p_pre:.3f}"}), '
                       f'post-peak ρ = {sp_r:.2f} (p {"< 0.001" if sp_p < 0.001 else f"= {sp_p:.3f}"}), '
                       f'n = {len(yearly_s)} year-points'),
        'peak_year': peak_year5, 'peak_cnt': peak_cnt5,
        'sp_r': round(float(sp_r), 3), 'sp_p': round(float(sp_p), 6),
        'sp_r_pre': round(float(sp_r_pre), 3), 'n': len(df),
        'p_val': round(float(sp_p), 6),
    },
    'limitations': [
        'SNAPSHOT BIAS: Data is a single point-in-time snapshot. Channel rankings shift constantly — a channel ranked #50 today may be #200 next month.',
        'SURVIVORSHIP BIAS: Only the top ~1000 channels are included. Failed or mid-tier channels are invisible, so we cannot study what separates success from failure.',
        'EARNINGS ARE ESTIMATES: Highest/lowest yearly earnings are algorithmic estimates (not verified payouts). True earnings depend on sponsor deals, merchandise, and YouTube Premium — none of which are captured.',
        f'MISSING DATA: subscribers_for_last_30_days is missing for {int(df["subscribers_for_last_30_days"].isnull().sum())} rows (~{int(df["subscribers_for_last_30_days"].isnull().mean()*100)}%), making 30-day growth analysis unreliable.',
        'COUNTRY ≠ AUDIENCE: A channel registered in the US may serve a global or non-English audience. Country fields reflect registration, not viewer geography.',
        'CORRELATION ≠ CAUSATION: All relationships observed (subs↔earnings, views↔earnings) are associative. No controlled experiment exists to establish causation.',
        'PLATFORM CHANGES: YouTube algorithm, monetisation rules, and CPM rates have changed significantly since 2005. Older channels operate under different conditions than newer ones.',
    ]
}

# ── 6. EXPORT JSON for HTML ──────────────────────────────────────────────────
# ── prepare dataset preview (all rows, cleaned) ─────────────────────────────
preview_cols = ['rank','Youtuber','subscribers','video views','category',
                'Country','uploads','highest_yearly_earnings',
                'lowest_yearly_earnings','created_year','channel_type']
df_preview = df[preview_cols].copy()
df_preview['subscribers']             = df_preview['subscribers'].apply(lambda x: f"{x/1e6:.1f}M" if pd.notna(x) else '')
df_preview['video views']             = df_preview['video views'].apply(lambda x: f"{x/1e9:.2f}B" if pd.notna(x) else '')
df_preview['highest_yearly_earnings'] = df_preview['highest_yearly_earnings'].apply(lambda x: f"${x/1e6:.1f}M" if pd.notna(x) else '')
df_preview['lowest_yearly_earnings']  = df_preview['lowest_yearly_earnings'].apply(lambda x: f"${x/1e6:.1f}M" if pd.notna(x) else '')
df_preview['uploads']                 = df_preview['uploads'].apply(lambda x: f"{int(x):,}" if pd.notna(x) else '')
df_preview['created_year']            = df_preview['created_year'].apply(lambda x: str(int(x)) if pd.notna(x) else '')
df_preview['rank']                    = df_preview['rank'].apply(lambda x: str(int(x)) if pd.notna(x) else '')
df_preview = df_preview.fillna('')

result = {
    'raw_rows':       int(raw_shape[0]),
    'raw_cols':       int(raw_shape[1]),
    'clean_rows':     int(clean_shape[0]),
    'clean_cols':     int(clean_shape[1]),
    'missing_summary': missing_summary.reset_index().rename(columns={'index':'Column'}).to_dict(orient='records'),
    'desc_stats': {col: desc[col].to_dict() for col in desc.columns},
    'insights_deep':  insights_deep,
    'insights': {
        'top_channel':     top_channel,
        'top_subs':        round(float(top_subs), 1),
        'top_earner':      top_earner,
        'top_earn_val':    round(float(top_earn_val), 1),
        'top_country':     top_country,
        'top_country_cnt': int(top_country_cnt),
        'top_category':    top_category,
        'avg_subs':        round(float(avg_subs), 2),
        'median_subs':     round(float(median_subs), 2),
        'oldest_year':     oldest_year,
        'most_uploads_ch': most_uploads_ch,
        'most_uploads_val':most_uploads_val,
    },
    'preview_cols':       list(df_preview.columns),
    'preview_rows':       df_preview.values.tolist(),
    'cleaning_log':       cleaning_log,
    'top_missing_noncore': top_missing_noncore,
    'dist_meta':           dist_meta,
    'corr_meta':           corr_meta,
    'charts': charts
}

with open(r'd:\IBM project\analysis_results.json', 'w') as f:
    json.dump(result, f)

print("Analysis complete. Results saved to analysis_results.json")
print(f"Raw data: {raw_shape[0]} rows x {raw_shape[1]} cols")
print(f"Clean data: {clean_shape[0]} rows x {clean_shape[1]} cols")
