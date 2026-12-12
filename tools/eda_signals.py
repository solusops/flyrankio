import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import pandas as pd, numpy as np
pd.set_option('display.width', 200)
df = pd.read_csv('ml-track/data/raw/content_refresh_anonymized.csv')
df['is_declining'] = (df['trend_direction'].astype(str).str.lower() == 'down').astype(int)
print('rows', len(df), 'declining rate', df['is_declining'].mean().round(4))
print('\n-- days_since_last_update buckets vs declining --')
bins = [-1, 30, 90, 180, 365, 10**9]
labels = ['0-30','31-90','91-180','181-365','366+']
df['stale_bucket'] = pd.cut(df['days_since_last_update'], bins=bins, labels=labels)
print(df.groupby('stale_bucket', observed=True).agg(n=('is_declining','size'), declining_rate=('is_declining','mean'), median_impressions=('impressions_90d','median')).round(4).to_string())
print('\n-- impressions_90d volume tiers vs declining --')
bins2 = [-1, 0, 99, 299, 2999, 29999, 10**12]
labels2 = ['0','1-99','100-299','300-2999','3000-29999','30000+']
df['vol_bucket'] = pd.cut(df['impressions_90d'], bins=bins2, labels=labels2)
print(df.groupby('vol_bucket', observed=True).agg(n=('is_declining','size'), declining_rate=('is_declining','mean'), median_ctr=('ctr','median')).round(4).to_string())
print('\n-- CTR by position_tier (impressions>=100) --')
v = df[df['impressions_90d'] >= 100]
print(v.groupby('position_tier').agg(n=('ctr','size'), mean_ctr=('ctr','mean'), median_ctr=('ctr','median'), declining_rate=('is_declining','mean')).round(4).to_string())
print('\n-- avg_position=0 rows', int((df['avg_position']==0).sum()))
print('-- search_volume corr impressions (all / impr>0) --')
print(df['search_volume'].corr(df['impressions_90d']), df[df['impressions_90d']>0]['search_volume'].corr(df[df['impressions_90d']>0]['impressions_90d']))
print('\n-- word_count median by trend_direction --')
print(df.groupby('trend_direction')['word_count'].median().round(0).to_string())
print('\n-- content_age_days vs declining (age tiers) --')
print(df.groupby('age_tier', observed=True).agg(n=('is_declining','size'), declining_rate=('is_declining','mean')).round(4).to_string() if 'age_tier' in df else 'no age_tier')
print('\n-- days_with_impressions buckets vs declining --')
df['dwi_bucket'] = pd.cut(df['days_with_impressions'], bins=[-1,0,7,30,60,90], labels=['0','1-7','8-30','31-60','61-90'])
print(df.groupby('dwi_bucket', observed=True).agg(n=('is_declining','size'), declining_rate=('is_declining','mean')).round(4).to_string())
print('\n-- clients', df['client_id'].nunique(), 'content_types', df['content_type'].value_counts(dropna=False).to_dict())
print('-- missing word_count by content_type --')
print(df.groupby('content_type')['word_count'].apply(lambda s: s.isna().mean()).round(3).to_string())
print('-- measurable opportunity', int(((df['impressions_90d']>=100)&(df['sessions_90d']>0)).sum()))
