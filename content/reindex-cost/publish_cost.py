# usage: publish_cost.py FILE.json check | go [ids]     "check" only reads the site.
# Updates ACF text and Rank Math title/description of the listed cost pages. No backup files (owner's choice):
# the old text is kept in memory and put back if a page fails while it is being changed.
import sys,json,re,time,html,urllib.error
from html.parser import HTMLParser
sys.path.insert(0,'../backups/2026-12-22-casino-cleanup')
import lib
def call(meth,*a,**k):          # retry dropped connections and 5xx for reads only
    for t in range(6):
        try:
            r=lib.call(meth,*a,**k)
            if meth!='GET' or r[0]<500 or t==5: return r
        except (urllib.error.URLError,OSError):
            if meth!='GET' or t==5: raise
        time.sleep(6)
NO_OLD_TABLE={2588,2582}        # Acer and HP motherboard pages have no price table today
P={x['id']:x for x in json.load(open(sys.argv[1]))}
mode=sys.argv[2]; ids=[int(x) for x in sys.argv[3:]] or list(P); assert set(ids)<=set(P)
assert all(p['type'] in('repair-service','service-cost') and p['url'].startswith('https://www.nsslaptopservicecenter.com/'+('service-cost' if p['type']=='repair-service' else 'replacement-cost')+'/laptop-') for p in P.values())
ep=lambda p:f"/wp-json/wp/v2/{p['type']}/{p['id']}"
norm=lambda s:re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('–','-').replace('×','x')
money=lambda s:sorted(re.findall(r'₹[\d,]+',html.unescape(' '.join(re.findall(r'<table.*?</table>',s or '',re.S)))))
CK=lambda p:'estimated_time_&_cost_range_paragraph' if p['type']=='repair-service' else 'estimated_cost_paragraph'
def get(p):
    s,h,b,j=call('GET',ep(p)+'?context=edit'); assert s==200,s; return j
def seo(i):
    s,h,b,j=call('GET',f'/wp-json/wp-abilities/v1/abilities/rank-math/get-post-seo-meta/run?input[post_id]={i}'); return s,j
def fits(p,j):
    a=j['acf'] or {}; e=[]
    if j['link']!=p['url']: e.append(('link',j['link']))
    if j['status']!='publish': e.append(j['status'])
    miss=set(p['acf'])-set(a)
    if miss: e.append(('missing fields',sorted(miss)))
    if p['id'] not in NO_OLD_TABLE and money(a.get(CK(p)))!=money(p['acf'][CK(p)]): e.append(('prices differ',money(a.get(CK(p))),money(p['acf'][CK(p)])))
    return e
def put(p,acf):
    s,h,b,j=call('POST',ep(p),{'acf':acf}); assert s==200,('save',s,str(b)[:200]); return j
def meta(i,t,d):
    s,h,b,j=call('POST','/wp-json/rankmath/v1/updateMeta',{'objectType':'post','objectID':i,'meta':{'rank_math_title':t,'rank_math_description':d}}); assert s==200,('title',s,str(b)[:200])
def live(p):
    s,h,b,j=call('GET',p['url'].replace('https://www.nsslaptopservicecenter.com','')+f'?v={int(time.time())}',auth=False)
    b=b if isinstance(b,str) else b.decode('utf-8','replace'); N=norm(re.sub(r'<(script|style)\b.*?</\1>',' ',b,flags=re.S)); e=[]
    if s!=200: e.append(s)
    t=re.search(r'<title>(.*?)</title>',b,re.S); 
    if not t or norm(t[1])!=norm(p['rank_math_title']): e.append(('title',t and t[1]))
    d=re.search(r'<meta name="description" content="([^"]*)"',b)
    if not d or norm(d[1])!=norm(p['rank_math_description']): e.append('description')
    n=len(re.findall(r'<h1\b',b))
    if n!=1: e.append(('h1',n))
    for k,v in p['acf'].items():
        if isinstance(v,str) and v and norm(v)[:60] not in N: e.append(('not visible',k))
    for q in p['acf']['faq_repeater']:
        if norm(q['faq_question']) not in N: e.append(('faq',q['faq_question']))
    r=re.search(r'<meta name="robots" content="([^"]*)"',b)
    if not r or 'noindex' in r[1]: e.append(('robots',r and r[1]))
    if re.search(r'lbpub|casino',b,re.I): e.append('SPAM TEXT')
    f=[]
    for x in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',b,re.S):
        try: y=json.loads(x)
        except Exception: continue
        for z in (y if isinstance(y,list) else y.get('@graph',[y])):
            if isinstance(z,dict) and z.get('@type')=='FAQPage': f.append([norm(q.get('name')) for q in z.get('mainEntity',[])])
    if len(f)!=1 or f[0]!=[norm(q['faq_question']) for q in p['acf']['faq_repeater']]: e.append(('faq schema',len(f)))
    return e
ok=[];bad=[]
for i in ids:
    p=P[i]; j=get(p); e=fits(p,j)
    if mode=='check':
        (bad if e else ok).append(i); print(i,e or 'fits',flush=True); continue
    if mode=='live':
        e=live(p); (bad if e else ok).append(i); print(i,'PASS' if not e else ('CHECK',e),flush=True); continue
    assert mode=='go'
    if e: bad.append(i); print(i,'SKIPPED',e); continue
    old=j['acf']; keep={k:old.get(k) for k in p['acf']}
    try:
        put(p,p['acf']); new=get(p)
        ch=[k for k in old if k not in p['acf'] and new['acf'].get(k)!=old[k]]; assert not ch,('other fields changed',ch)
        meta(i,p['rank_math_title'],p['rank_math_description'])
        e=live(p)
    except Exception as x:
        try: put(p,keep); print(i,'FAILED and put back',repr(x)[:300])
        except Exception as y: print(i,'FAILED, PUT BACK ALSO FAILED',repr(x)[:300],repr(y)[:300])
        bad.append(i)
        if len(bad)>=3: print('STOPPED'); break
        continue
    (bad if e else ok).append(i); print(i,'PASS' if not e else ('CHECK',e),flush=True)
    if len(bad)>=3: print('STOPPED, 3 pages with problems'); break
    time.sleep(1)
print('OK',len(ok),'PROBLEMS',bad)
