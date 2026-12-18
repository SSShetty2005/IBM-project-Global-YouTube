import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv(r'd:\IBM project\Data.csv', encoding='latin-1')
df.replace('nan', np.nan, inplace=True)

results = {}

# 1. Shape
results['raw_rows'] = int(df.shape[0])
results['raw_cols'] = int(df.shape[1])
results['columns']  = list(df.columns)

# 2. String 'nan' remnants (already replaced, but check original)
df_orig = pd.read_csv(r'd:\IBM project\Data.csv', encoding='latin-1')
string_nan_counts = {}
for col in df_orig.columns:
    cnt = (df_orig[col].astype(str).str.strip().str.lower() == 'nan').sum()
    if cnt > 0:
        string_nan_counts[col] = int(cnt)
results['string_nan'] = string_nan_counts

# 3. True missing values (NaN)
true_missing = df.isnull().sum()
results['true_missing'] = {k: int(v) for k, v in true_missing.items() if v > 0}

# 4. Duplicate rows
dup_count = int(df.duplicated().sum())
results['duplicate_rows'] = dup_count

# 5. Duplicate channel names
dup_names = int(df['Youtuber'].duplicated().sum()) if 'Youtuber' in df.columns else 0
results['duplicate_youtuber_names'] = dup_names

# 6. Numeric columns — check for non-numeric values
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
non_numeric = {}
for col in numeric_cols:
    if col in df.columns:
        coerced = pd.to_numeric(df[col], errors='coerce')
        bad = int(coerced.isnull().sum() - df[col].isnull().sum())
        if bad > 0:
            non_numeric[col] = bad
results['non_numeric_values'] = non_numeric

# 7. Outliers — IQR method on key numeric columns
df_num = df.copy()
for col in numeric_cols:
    if col in df_num.columns:
        df_num[col] = pd.to_numeric(df_num[col], errors='coerce')

outlier_summary = {}
key_num_cols = ['subscribers','video views','uploads','highest_yearly_earnings','video_views_for_the_last_30_days']
for col in key_num_cols:
    if col in df_num.columns:
        q1  = df_num[col].quantile(0.25)
        q3  = df_num[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        out_low  = int((df_num[col] < lower).sum())
        out_high = int((df_num[col] > upper).sum())
        outlier_summary[col] = {
            'q1': round(float(q1),2), 'q3': round(float(q3),2),
            'iqr': round(float(iqr),2),
            'lower_fence': round(float(lower),2),
            'upper_fence': round(float(upper),2),
            'outliers_low': out_low, 'outliers_high': out_high,
            'total_outliers': out_low + out_high
        }
results['outliers'] = outlier_summary

# 8. Negative values in columns that must be positive
negative_check = {}
must_positive = ['subscribers','video views','uploads','highest_yearly_earnings','lowest_yearly_earnings',
                 'highest_monthly_earnings','lowest_monthly_earnings','Population','Urban_population']
for col in must_positive:
    if col in df_num.columns:
        neg = int((df_num[col] < 0).sum())
        if neg > 0:
            negative_check[col] = neg
results['negative_values'] = negative_check

# 9. Inconsistent earnings (lowest > highest)
df_num['lowest_yearly_earnings']  = pd.to_numeric(df_num['lowest_yearly_earnings'],  errors='coerce')
df_num['highest_yearly_earnings'] = pd.to_numeric(df_num['highest_yearly_earnings'], errors='coerce')
earn_inconsistent = int(((df_num['lowest_yearly_earnings'] > df_num['highest_yearly_earnings'])).sum())
results['earnings_inconsistent'] = earn_inconsistent

# 10. created_year — valid range check
df_num['created_year'] = pd.to_numeric(df_num['created_year'], errors='coerce')
invalid_year = int(((df_num['created_year'] < 2005) | (df_num['created_year'] > 2023)).dropna().sum())
results['invalid_created_year'] = invalid_year
year_dist = df_num['created_year'].dropna().astype(int).value_counts().sort_index()
results['created_year_dist'] = {str(k): int(v) for k, v in year_dist.items()}

# 11. Whitespace / special chars in Youtuber names
if 'Youtuber' in df.columns:
    leading_trailing = int(df['Youtuber'].dropna().apply(lambda x: x != x.strip()).sum())
    results['youtuber_whitespace'] = leading_trailing

# 12. Category & channel_type — unique values
results['unique_categories']    = sorted(df['category'].dropna().unique().tolist())
results['unique_channel_types'] = sorted(df['channel_type'].dropna().unique().tolist())

# 13. Country — missing / unknown
results['missing_country'] = int(df['Country'].isnull().sum())
results['unique_countries'] = int(df['Country'].nunique())

# 14. Subscribers = 0
zero_subs = int((pd.to_numeric(df['subscribers'], errors='coerce') == 0).sum())
results['zero_subscribers'] = zero_subs

# 15. Sample of rows with Youtuber containing non-ASCII (special chars)
if 'Youtuber' in df.columns:
    non_ascii = df['Youtuber'].dropna().apply(lambda x: not x.isascii())
    results['non_ascii_names'] = int(non_ascii.sum())
    results['non_ascii_examples'] = df.loc[non_ascii, 'Youtuber'].head(5).tolist()

with open(r'd:\IBM project\diagnose_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("Diagnosis complete.")
print(json.dumps({k: v for k, v in results.items() if k not in ['columns','created_year_dist','unique_categories','unique_channel_types']}, indent=2, ensure_ascii=False))
