import json,re,html,collections,sys,importlib,glob
name=sys.argv[1]; mods=sys.argv[2].split(',')
from head import P,S,DL,ND,GG,PN,TH
for m in mods: importlib.import_module(m)
st=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t))).strip()
body=lambda x:st(' '.join(list(x.get('edits',{}).values())+[x.get(k,'') for k in('introduction_paragraph','problem_fixed_heading','problem_fixed_paragraph','why_choose_heading','why_choose_paragraph')]+[f['faq_question']+' '+f['faq_answer'] for f in x.get('faqs',[])]))
out=[dict(id=p['id'],row=p['row'],url=f"{S}/service/laptop-repair/{p['path']}/",kind='acf',rank_math_title=p['title'],rank_math_description=p['desc'],introduction_paragraph=''.join(f'<p>{t}</p>' for t in p['intro']),problem_fixed_heading=p['ph'],problem_fixed_paragraph='<ul>'+''.join(f'<li><strong>{k}:</strong> {v}</li>' for k,v in p['prob'])+'</ul>',why_choose_heading=p['wh'],why_choose_paragraph='<ul>'+''.join(f'<li>{w}</li>' for w in p['why'])+'</ul>',faqs=[dict(faq_question=q,faq_answer=v) for q,v in p['faq']]) for p in P]
B='/mnt/project-files/'
files=[B+f for f in('reindex-publish/pages-30.json','reindex-batch4/pages-next30.json','reindex-batch5/pages-map1.json','reindex-batch6/pages-map2a.json')]+[f for f in glob.glob(B+'reindex-batch7/pages-*.json') if f!=B+f'reindex-batch7/pages-{name}.json']
old=sum((json.load(open(f)) for f in files),[])
sh=lambda t:(lambda w:{tuple(w[i:i+6]) for i in range(len(w)-5)})(re.findall(r'\w+',t.lower()))
OS=set().union(*(sh(body(o)) for o in old));SH=[sh(body(x)) for x in out];Q=[];LK=set();n=0
OQ={f['faq_question'] for o in old for f in o.get('faqs',[])};OT={o.get('rank_math_title') for o in old}
cnt=collections.Counter(s for q in SH for s in q)
phone={'faridabad':DL,'delhi':DL,'ghaziabad':ND,'noida':ND,'gurugram':GG,'pune':PN,'mumbai':PN,'thane':TH}
for i,x in enumerate(out):
  u=100*len([s for s in SH[i] if cnt[s]==1 and s not in OS])/len(SH[i]);b=body(x);l=re.findall(r'href=\\?"([^"\\]+)',json.dumps(x));LK|=set(l);tl,dl=len(x['rank_math_title']),len(x['rank_math_description']);fl=[]
  c=x['url'].rstrip('/').split('/')[-2]
  if tl>62:fl.append('TITLE')
  if not 135<=dl<=160:fl.append('DESC')
  if u<85:fl.append('UNIQ')
  if re.search(r'—|9 years|certified|guarantee',b+x['rank_math_title']+x['rank_math_description'],re.I):fl.append('WORD')
  if phone[c] not in b or [p for p in phone.values() if p!=phone[c] and p in b]:fl.append('PHONE')
  if len(x['faqs'])!=6:fl.append('FAQ')
  if not re.search('warranty|cover',b):fl.append('WARR')
  if len(l)<2 or x['url'] in l:fl.append('LINKS')
  if x['rank_math_title'] in OT:fl.append('DUPT')
  Q+=[f['faq_question'] for f in x['faqs']];n+=bool(fl)
  print(x['id'],x['url'].split('repair/')[1],len(b.split()),round(u),tl,dl,len(l),fl if fl else '')
print('flagged',n,'dupQ',[q for q,c in collections.Counter(Q).items() if c>1 or q in OQ],'titles',len({x['rank_math_title'] for x in out}),len(out),'ids',len({x['id'] for x in out}))
json.dump(out,open(f'pages-{name}.json','w'),ensure_ascii=False,indent=1);print(json.dumps([k.replace(S,'') for k in sorted(LK)]))
exec(open(B+'reindex-batch4/make_schema.py').read().split("CITY=")[0])
PR={'faridabad':None,'ghaziabad':'noida','noida':'noida','gurugram':'gurugram','pune':'pune','mumbai':'dadar','thane':'thane'}
NM={'gt-road':'GT Road','fc-road':'FC Road','laptop-repair-service-in-dlf-cyber-city':'DLF Cyber City','laptop-repair-service-in-udyog-vihar-phase1':'Udyog Vihar Phase 1','pokhran-road-no-1':'Pokhran Road No. 1','pokhran-road-no-2':'Pokhran Road No. 2','sector-93a':'Sector 93A','sector-93b':'Sector 93B'}
SC=[]
for x in out:
  c,l=x['url'].rstrip('/').split('/')[-2:];C=c.title();l=NM.get(l,re.sub('-mumbai$','',l).replace('-',' ').title().replace('Dlf','DLF'))
  SC.append(dict(id=x['id'],service={"@context":"https://schema.org","@type":"Service","@id":x['url']+"#service","name":f"Laptop repair in {l}, {C}","serviceType":"Laptop repair","description":x['rank_math_description'],"url":x['url'],"areaServed":{"@type":"Place","name":f"{l}, {C}","containedInPlace":{"@type":"City","name":C}},"provider":prov(PR[c])}))
json.dump(SC,open(f'service-schema-{name}.json','w'),ensure_ascii=False,indent=1)
