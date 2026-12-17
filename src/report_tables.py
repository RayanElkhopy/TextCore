"""Regenerate the numeric tables and selected case examples in the paper from results."""
from pathlib import Path
import numpy as np
import pandas as pd
p=Path('results')
s=pd.read_csv(p/'instance_summary.csv')
m=pd.read_csv(p/'corpus_manifest.csv')
d=pd.read_csv(p/'diacritics_deltas.csv')
m['variant']=m.instance.str.rsplit('__',n=1).str[1]
summary=s.groupby(['language','algorithm'])[['ratio','compress_us','decompress_us','throughput_mb_s']].median()
print('Input distribution (bytes):\n',m.groupby('variant').bytes.agg(['min','median','max','sum']))
print('Compression ratios (median):\n',summary.ratio.unstack())
print('Arabic time and throughput:\n',summary.loc['ar'])
print('Paired diacritics deltas:\n',d.groupby('algorithm')[['ratio_delta','output_delta']].median())
ar=s[s.language=='ar'].copy(); ar['iqr']=ar.compress_q3-ar.compress_q1
cols=[]
for alg,g in ar.groupby('algorithm'):
    cols.append((alg,g.iqr.median(),np.polyfit(np.log(g.input_bytes),np.log(g.compress_us),1)[0]))
print('Arabic within-instance IQR and descriptive log-log slope:\n',pd.DataFrame(cols,columns=['algorithm','median_iqr_us','slope']))
cases=ar.pivot(index=['instance','input_bytes'],columns='algorithm',values='output_bytes').sort_index(level='input_bytes')
print('Small, middle, large Arabic examples:\n',cases.iloc[[0,len(cases)//2,-1]])
print('Paired Wilcoxon tests with Holm correction:\n', pd.read_csv(p/'wilcoxon_holm.csv').to_string(index=False))
