import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
from pathlib import Path
df=pd.read_csv('results/raw.csv')
df['language']=df.instance.str.split('__').str[-1]
df['ratio']=df.output_bytes/df.input_bytes
df['throughput_mb_s']=df.input_bytes/df.compress_us
keys=['instance','language','algorithm']
med=df.groupby(keys,as_index=False).agg(input_bytes=('input_bytes','first'),output_bytes=('output_bytes','first'),ratio=('ratio','median'),compress_us=('compress_us','median'),decompress_us=('decompress_us','median'),compress_q1=('compress_us',lambda x:x.quantile(.25)),compress_q3=('compress_us',lambda x:x.quantile(.75)),throughput_mb_s=('throughput_mb_s','median'))
med.to_csv('results/instance_summary.csv',index=False)
overall=med.groupby(['language','algorithm'])[['ratio','compress_us','decompress_us','throughput_mb_s']].median()
overall.to_csv('results/overall.csv')
rows=[]
for lang,group in med.groupby('language'):
    for metric in ['ratio','compress_us']:
        pivot=group.pivot(index='instance',columns='algorithm',values=metric)
        for a,b in [('BZIP2','DEFLATE'),('RLE','DEFLATE'),('BZIP2','RLE')]:
            d=pivot[a]-pivot[b]
            p=1 if (d==0).all() else wilcoxon(d).pvalue
            rows.append([lang,metric,a,b,len(d),p])
pd.DataFrame(rows,columns=['language','metric','a','b','paired_n','p_unadjusted']).to_csv('results/wilcoxon_exploratory.csv',index=False)
colors=['#2563eb','#0f766e','#a16207']
for metric, y, file in [('ratio','Compressed / original (lower is better)','ratio'),('throughput_mb_s','Compression throughput (MB/s)','throughput')]:
    fig,ax=plt.subplots(figsize=(8,4.5));overall[metric].unstack().plot.bar(ax=ax,color=colors)
    ax.set_ylabel(y);ax.set_xlabel('Language variant');ax.tick_params(axis='x',rotation=0);ax.grid(axis='y',alpha=.25);fig.tight_layout();fig.savefig(f'results/{file}.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5))
for a,g in med[med.language=='ar'].groupby('algorithm'):ax.scatter(g.input_bytes,g.compress_us,label=a,s=23,alpha=.7)
ax.set(xscale='log',yscale='log',xlabel='Arabic input size (bytes)',ylabel='Median compression time (µs)');ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig('results/scaling.png',dpi=180);plt.close(fig)
print(overall.round(3))
