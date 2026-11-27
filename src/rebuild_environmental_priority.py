from pathlib import Path
import pandas as pd, numpy as np
p=Path('/mnt/data/GeoAI_Delivery_20261126'); o=Path('/mnt/data/GeoAI_Integrated_Update'); o.mkdir(exist_ok=True)
m=pd.read_csv(p/'Tehran_375_Master_RELEASE_QA.csv'); old=pd.read_csv('/mnt/data/EQI_Final_375_Neighborhoods.csv'); assert len(m)==len(old)==375 and m.code.is_unique and old.code.is_unique and set(m.code)==set(old.code)
x=m[['code','NAME_MAHAL','eqi_equal_union','eqi_entropy_union','pop_sum']].copy(); a=x.eqi_equal_union; b=x.eqi_entropy_union
for k,v in [('equal',a),('entropy',b)]:
 x['rank_'+k]=v.rank(ascending=False,method='min').astype(int); x['edi_'+k]=1-v
q=x.edi_equal.quantile([1/3,2/3]); x['disadvantage_class']=pd.cut(x.edi_equal,[-np.inf,*q,np.inf],labels=['Low','Moderate','High']).astype(str)
x['disadvantage_rank']=x.edi_equal.rank(ascending=False,method='min').astype(int); x['rank_diff_abs']=(x.rank_equal-x.rank_entropy).abs(); x['weight_sensitive']=x.rank_diff_abs>=69
# empirical quantile cutoffs, ties included
x['consensus_critical']=(a<=a.quantile(.1))&(b<=b.quantile(.1)); x['priority_status']=(a<=a.quantile(.25))&(b<=b.quantile(.25))&(x.pop_sum>=x.pop_sum.quantile(.75)); x['environmental_priority_level']=np.select([x.priority_status,x.consensus_critical],['High','Elevated'],default='Standard')
assert np.all(x.rank_equal==m.rank_equal_union) and np.all(x.rank_entropy==m.rank_entropy_union)
x.to_csv(o/'EQI_Environmental_Priority_UNION_QA.csv',index=False,encoding='utf-8-sig'); z=m.merge(x.drop(columns=['NAME_MAHAL','eqi_equal_union','eqi_entropy_union','pop_sum','rank_equal','rank_entropy','edi_equal','edi_entropy']),on='code',validate='one_to_one'); z.to_csv(o/'Tehran_375_Master_Integrated_QA.csv',index=False,encoding='utf-8-sig')
print(x.environmental_priority_level.value_counts(),x.disadvantage_class.value_counts(),x.consensus_critical.sum(),x.weight_sensitive.sum(),q.to_dict()); print('changes', (x.set_index('code').environmental_priority_level!=old.set_index('code').priority_level).sum())
meta=pd.read_csv(p/'Source_Metadata.csv'); meta.loc[meta.indicator=='NDVI',['date','limitation']]=['2026-02-20 (candidate)','Erfan temporal comparison favors February; original acquisition ID unverified; August date conflicts']; meta.to_csv(o/'Source_Metadata_UPDATED.csv',index=False)
