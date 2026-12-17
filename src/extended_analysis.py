import pandas as pd
from pathlib import Path
p=Path('results')
d=pd.read_csv(p/'instance_summary.csv')
d['catalog']=d.instance.str.rsplit('__',n=1).str[0]
m=pd.read_csv(p/'corpus_manifest.csv')
m['catalog']=m.instance.str.rsplit('__',n=1).str[0]
m['language']=m.instance.str.rsplit('__',n=1).str[1]
a=m.pivot(index='catalog',columns='language',values='bytes')
print('size ranges',m.groupby('language').bytes.agg(['min','median','max']).to_string())
print('changed',sum(a.ar!=a.ar_nodiac),'removed bytes',sum(a.ar-a.ar_nodiac),'total ar',sum(a.ar))
r=d.pivot(index=['catalog','language'],columns='algorithm',values='ratio')
print('BZIP2 ratio wins', (r.BZIP2<r.DEFLATE).groupby('language').sum().to_string())
w=d.pivot(index=['catalog','algorithm'],columns='language',values=['ratio','output_bytes'])
delta=pd.DataFrame({'ratio_delta':w['ratio'].ar_nodiac-w['ratio'].ar,'output_delta':w['output_bytes'].ar_nodiac-w['output_bytes'].ar}).reset_index()
delta.to_csv(p/'diacritics_deltas.csv',index=False)
print(delta.groupby('algorithm')[['ratio_delta','output_delta']].median().to_string())
print(d[d.language.eq('ar')].sort_values('input_bytes').groupby('algorithm').head(1)[['catalog','algorithm','input_bytes','output_bytes','ratio']].to_string(index=False))
print(d[d.language.eq('ar')].sort_values('input_bytes').groupby('algorithm').tail(1)[['catalog','algorithm','input_bytes','output_bytes','ratio']].to_string(index=False))
t=pd.read_csv(p/'wilcoxon_exploratory.csv').sort_values('p_unadjusted')
t['p_holm']=(t.p_unadjusted*(len(t)-pd.Series(range(len(t)),index=t.index))).cummax().clip(upper=1)
t.to_csv(p/'wilcoxon_holm.csv',index=False)
print(t[(t.a=='BZIP2')&(t.b=='DEFLATE')].to_string(index=False))
