import json,sys,html
src,dst=sys.argv[1:3]
n=0
with open(src,encoding='utf8') as fi,open(dst,'w',encoding='utf8') as fo:
 for line in fi:
  r=json.loads(line)
  bg=r.get('definitions_bg') or []
  en=r.get('definitions_en') or []
  meanings=[]
  if bg: meanings.append('<br/>'.join(html.escape(x) for x in bg[:8]))
  if en: meanings.append('<br/><small>EN: '+ '; '.join(html.escape(x) for x in en[:5])+'</small>')
  if not meanings: continue
  word=r.get('base_word','')
  forms=r.get('derivative_forms') or [word]
  # preserve input order, limit unusually long inflection arrays
  obj={'base_word':word,'id':str(n+1),'meaning':'<br/>'.join(meanings),'derivative_forms':forms}
  fo.write(json.dumps(obj,ensure_ascii=False)+'\n');n+=1
print('Prepared entries:',n)
if n<39000: raise SystemExit('Too few entries')
