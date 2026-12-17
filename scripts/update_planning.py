import csv, io, json, re, urllib.request
from pathlib import Path
BASE='https://docs.google.com/spreadsheets/d/e/2PACX-1vRTYluFo_WOc2ecG4dcbucgVvSbEIBpo9MPfRpdTtoOkUXgiakyPEBIQeu0pnR8fCzQHIezZcvM5H1K/pub?gid={gid}&single=true&output=csv'
GIDS=['1607361045','1930233167']
OUT=Path(__file__).resolve().parents[1]/'planning.json'
MONTHS='januari februari maart april mei juni juli augustus september oktober november december'.split()
def date_valid(s):
 s=s.strip().lower()
 return bool(re.search(r'\b\d{1,2}\s+(?:'+ '|'.join(MONTHS) +r')\s+20\d{2}\b',s)) or bool(re.fullmatch(r'\d{1,2}[-/]\d{1,2}[-/]20\d{2}',s))
items=[]
labels_all=[]
for gid in GIDS:
 req=urllib.request.Request(BASE.format(gid=gid),headers={'User-Agent':'Mozilla/5.0 KerkPlanner/1.0'})
 with urllib.request.urlopen(req,timeout=35) as response:
  text=response.read().decode('utf-8-sig')
 if text.lstrip().lower().startswith(('<!doctype','<html')):
  raise RuntimeError(f'Tabblad {gid} leverde HTML in plaats van CSV')
 data=list(csv.reader(io.StringIO(text)))
 header_idx=next((i for i,r in enumerate(data[:20]) if any('datum' in c.lower() for c in r) and any('soort dienst' in c.lower() for c in r)),None)
 if header_idx is None: raise RuntimeError(f'Tabblad {gid}: kolomkoppen Datum en Soort dienst niet gevonden')
 header=[x.strip() for x in data[header_idx]]
 top=data[header_idx-1] if header_idx>0 else []
 labels=[]
 for i,name in enumerate(header):
  label=name or (top[i].strip() if i<len(top) else '') or f'Kolom {i+1}'
  if label in labels: label=f'{label} ({i+1})'
  labels.append(label)
 for label in labels:
  if label not in labels_all: labels_all.append(label)
 date_idx=next(i for i,x in enumerate(header) if 'datum' in x.lower())
 count=0
 for raw in data[header_idx+1:]:
  if date_idx>=len(raw) or not date_valid(raw[date_idx]): continue
  item={label:(raw[i].strip() if i<len(raw) else '') for i,label in enumerate(labels)}
  item['Datum']=raw[date_idx].strip()
  items.append(item)
  count+=1
 if not count: raise RuntimeError(f'Tabblad {gid} bevat geen herkenbare diensten')
 print(f'Tabblad {gid}: {count} diensten')
# Remove only exact duplicate records, preserving multiple services on the same date.
unique=[]
seen=set()
for item in items:
 key=json.dumps(item,sort_keys=True,ensure_ascii=False)
 if key not in seen:
  unique.append(item)
  seen.add(key)
items=unique
OUT.write_text(json.dumps({'updatedAt':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'columns':labels_all,'diensten':items},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'{len(items)} diensten bijgewerkt')
