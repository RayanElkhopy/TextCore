"""Generate paired real UTF-8 test instances from public open-source gettext catalogs."""
import gettext, pathlib, sys, re, hashlib, csv, unicodedata
folder=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/usr/share/locale/ar/LC_MESSAGES')
out=pathlib.Path('corpus');out.mkdir(exist_ok=True)
for old in out.glob('*.txt'): old.unlink()
manifest=[]
for p in sorted(folder.glob('*.mo')):
    try:
        g=gettext.GNUTranslations(p.open('rb'))
        pairs=[(k,v) for k,v in sorted(((k,v) for k,v in g._catalog.items() if isinstance(k,str) and k and isinstance(v,str)),key=lambda t:t[0]) if re.search(r'[A-Za-z]',k) and re.search(r'[\u0621-\u064A]',v)]
    except Exception: continue
    en='\n'.join(k.split('\x04')[-1] for k,v in pairs); ar='\n'.join(v for k,v in pairs)
    if min(len(en.encode()),len(ar.encode()))<2048: continue
    clean=''.join(c for c in ar if not (unicodedata.category(c)=='Mn' and '\u0600'<=c<='\u08ff'))
    name=re.sub(r'[^A-Za-z0-9._-]','_',p.stem)
    for lang,content in [('en',en),('ar',ar),('ar_nodiac',clean)]:
        data=content.encode(); path=out/f'{name}__{lang}.txt';path.write_bytes(data)
        manifest.append([path.stem,p.name,len(pairs),len(data),hashlib.sha256(data).hexdigest()])
    if sum(1 for x in manifest if x[0].endswith('__en'))>=25:break
if not manifest: raise SystemExit('No eligible catalogs; install Arabic translation packages first.')
pathlib.Path('results').mkdir(exist_ok=True)
with open('results/corpus_manifest.csv','w') as f:
    w=csv.writer(f);w.writerow(['instance','source_catalog','matched_messages','bytes','sha256']);w.writerows(manifest)
print(f'{len(manifest)//3} paired catalogs; {len(manifest)} text variants')
