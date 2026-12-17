import csv, io, json, re, urllib.request
from pathlib import Path
URL='https://docs.google.com/spreadsheets/d/e/2PACX-1vRTYluFo_WOc2ecG4dcbucgVvSbEIBpo9MPfRpdTtoOkUXgiakyPEBIQeu0pnR8fCzQHIezZcvM5H1K/pub?gid=1607361045&single=true&output=csv'
OUT=Path(__file__).resolve().parents[1]/'planning.json'
MONTHS='januari februari maart april mei juni juli augustus september oktober november december'.split()
def date_valid(s):
 s=s.strip().lower()
 return bool(re.search(r'\b\d{1,2}\s+(?:'+ '|'.join(MONTHS) +r')\s+20\d{2}\b',s)) or bool(re.fullmatch(r'\d{1,2}[-/]\d{1,2}[-/]20\d{2}',s))
req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0 KerkPlanner/1.0'})
with urllib.request.urlopen(req,timeout=35) as response:
 text=response.read().decode('utf-8-sig')
if text.lstrip().lower().startswith('<!doctype') or text.lstrip().lower().startswith('<html'):
 raise RuntimeError('Google leverde HTML in plaats van CSV')
data=list(csv.reader(io.StringIO(text)))
# Published sheet has a category row above the functional header row.
header_idx=next((i for i,r in enumerate(data[:15]) if any('datum' in c.lower() for c in r) and any('soort dienst' in c.lower() for c in r)),None)
if header_idx is None: raise RuntimeError('Kolomkoppen Datum en Soort dienst niet gevonden')
header=[x.strip() for x in data[header_idx]]
if header_idx>0:
 top=data[header_idx-1]
else: top=[]
labels=[]
for i,name in enumerate(header):
 label=name or (top[i].strip() if i<len(top) else '') or f'Kolom {i+1}'
 if label in labels: label=f'{label} ({i+1})'
 labels.append(label)
date_idx=next(i for i,x in enumerate(header) if 'datum' in x.lower())
items=[]
for raw in data[header_idx+1:]:
 if date_idx>=len(raw) or not date_valid(raw[date_idx]): continue
 item={label:(raw[i].strip() if i<len(raw) else '') for i,label in enumerate(labels)}
 item['Datum']=raw[date_idx].strip()
 items.append(item)
if not items: raise RuntimeError('Geen geldige diensten gevonden; bestaande planning blijft behouden')
OUT.write_text(json.dumps({'updatedAt':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'columns':labels,'diensten':items},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'{len(items)} diensten bijgewerkt')
