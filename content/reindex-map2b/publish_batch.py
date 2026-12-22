# usage: publish_batch.py NAME check | go [ids]    "check" only reads. Reuses publish.py from the earlier batch. No backup files (owner's choice).
import sys,json,time,urllib.error
import publish as m
_c=m.call
def call(meth,*a,**k):          # retry dropped connections for reads only
    for t in range(8):
        try: return _c(meth,*a,**k)
        except (urllib.error.URLError,OSError):
            if meth!='GET' or t==7: raise
            time.sleep(8)
m.call=call; m.DEFER=None
name,mode=sys.argv[1:3]
m.P={x['id']:x for x in json.load(open(f'pages-{name}.json'))}
m.SC={x['id']:x['service'] for x in json.load(open(f'service-schema-{name}.json'))}
assert m.P and set(m.P)==set(m.SC) and all(p['kind']=='acf' for p in m.P.values())
ids=[int(x) for x in sys.argv[3:]] or list(m.P); ok=[]; bad=[]
assert set(ids)<=set(m.P)
if mode=='check':
    for i in ids:
        j=m.post(i); p=m.P[i]; miss=(set(m.F)|{'faq_repeater'})-set(j['acf'] or {}); good=j['link']==p['url'] and j['status']=='publish' and not miss
        (ok if good else bad).append(i); print(i,'fits' if good else ('PROBLEM',j['link'],j['status'],miss),'| old faqs',len(j['acf'].get('faq_repeater') or []),flush=True)
elif mode=='go':
    for i in ids:
        r=m.run(i); (ok if r else bad).append(i)
        if len(bad)>=3: print('STOPPED, 3 pages with problems'); break
print('OK',len(ok),'PROBLEMS',bad)
