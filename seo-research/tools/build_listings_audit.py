import json,re,html,itertools,collections as C
from urllib.parse import urljoin,urlparse
from datetime import date
R=json.load(open('live.json'));pages=json.load(open('listing_html.json'))
seed={x['slug']:x for x in json.load(open('/home/user/career-scolar/seed/opportunities.json'))}
site='https://scholarcareer.com';TODAY=date(2026,12,7)
byurl={r['url']:r for r in R}
# inbound graph
inb=C.defaultdict(set)
for r in R:
    for l in r['links']:
        u=urljoin(r['url'],l).split('#')[0];p=urlparse(u)
        if p.netloc!='scholarcareer.com':continue
        u=site+p.path
        if u!=r['url']: inb[u].add(r['url'])
def text(h):
    h=re.sub(r'<(script|style).*?</\1>','',h,flags=re.S);h=re.sub(r'<[^>]+>',' ',h);return ' '.join(html.unescape(h).split())
def art(h):
    m=re.search(r'<article class="doc">(.*?)</article>',h,re.S);return text(m.group(1)) if m else ''
def sh(t,n=6):
    w=t.split();return {' '.join(w[i:i+n]) for i in range(len(w)-n+1)}
L=[u for u in byurl if re.match(r'https://scholarcareer.com/(scholarships|jobs)/[^/]+$',u)]
S={u:sh(art(pages[u])) for u in L}
best={}
for a,b in itertools.combinations(L,2):
    j=len(S[a]&S[b])/max(1,len(S[a]|S[b]))
    for x,y in((a,b),(b,a)):
        if j>best.get(x,(0,''))[0]: best[x]=(j,y)
CTRY={'GB':'the UK','DE':'Germany','NL':'the Netherlands','FR':'France','CH':'Switzerland','JP':'Japan','SE':'Sweden','FI':'Finland','US':'the USA','IT':'Italy','CN':'China','AT':'Austria','HK':'Hong Kong','CA':'Canada','DK':'Denmark','NO':'Norway','AU':'Australia','IE':'Ireland','BE':'Belgium','ES':'Spain','SG':'Singapore','TW':'Taiwan','CZ':'Czechia','HU':'Hungary','TR':'Türkiye','PK':'Pakistan','IN':'India'}
LV={'masters':"Master's",'ms':"Master's",'mphil':'MPhil','phd':'PhD','undergrad':"Bachelor's",'bs':"Bachelor's",'postdoc':'Postdoc'}
def level(x):
    ls=x.get('education_levels') or []
    for k in ('phd','masters','ms','mphil','undergrad','bs','postdoc'):
        if k in ls: return LV[k]
    return ''
def short(t):
    t=re.sub(r'\s*\([^)]*\)\s*$','',t).strip();return t
def propose(x,cur_title):
    t=x['title'];c=CTRY.get(x.get('country_code'),'')
    if x['kind']=='scholarship':
        fund='Fully Funded ' if 'fully_funded' in (x.get('funding_types') or []) else ''
        lv=level(x)
        pieces=[t]
        has_sch=re.search(r'scholarship|fellowship|bursar|grant|programme|program|stipend|award|studentship',t,re.I)
        tail=' – '.join(p for p in [ (fund+lv+(' ' if lv else '')+('Scholarship' if not has_sch else '')).strip(), ('in '+c) if c and c.lower().replace('the ','') not in t.lower() else '' ] if p)
        cand=t+(' | '+tail if tail else '')
    else:
        org=x['organization'];segs=[s.strip() for s in org.split(',')]
        uni=next((s for s in segs if re.search(r'universit|institute|eth|college|kit|cern|riken|academia|epfl|kth|ku leuven|hzdr|psi|oist|aalto',s,re.I)),segs[-1])
        cand=t if uni.lower() in t.lower() else f'{t} – {uni}'
        if x.get('job_category')=='internship' and c and c.lower().replace('the ','') not in cand.lower(): cand+=f', {c}'
    if len(cand)<=60: return cand,''
    # too long: try dropping brand tail pieces progressively
    base=short(t)
    for opt in (cand.split(' | ')[0],base):
        if len(opt)<=60: return opt,'tail dropped to fit 60 chars; consider hand-written meta_title'
    return t[:59].rsplit(' ',1)[0]+'…','needs hand-written meta_title (name too long for 60 chars)'
rows=[]
for u in sorted(L):
    r=byurl[u];slug=u.rsplit('/',1)[1];x=seed.get(slug)
    issues=[];recs=[]
    in_seed=bool(x)
    kind='Scholarship' if '/scholarships/' in u else ('Research internship' if (x and x.get('job_category')=='internship') else 'University job')
    t=r['title'];d=r['desc']
    t_trunc=t.endswith('…');d_trunc=d.endswith('…')
    if t_trunc: issues.append('Title truncated mid-phrase');
    brand=t.endswith('| Scholar Career')
    d_explicit=bool(x and x.get('meta_description'))
    if x and not d_explicit: issues.append('No hand-written meta description (fallback = first 158 chars of summary)')
    if d_trunc: issues.append('Meta description cut with an ellipsis')
    if d.startswith(("Master's scholarship from","Bachelor's scholarship from","PhD scholarship from")) or re.search(r' at .+ in .+\. Apply by',d): issues.append('Templated description pattern')
    if kind=='Scholarship' and not re.search(r'scholarship|fellowship|bursar|grant|funded|studentship|stipend|award|erasmus|programme|program',t,re.I): issues.append('Title lacks a "scholarship"-type word')
    ctry=CTRY.get(x.get('country_code'),'') if x else ''
    if ctry and ctry.lower().replace('the ','') not in (t+d).lower(): issues.append('Country not in title or description')
    ld=r['ld'] or []
    jp='JobPosting' in ld
    jp_issue=''
    if jp:
        cat=(x or {}).get('job_category','')
        prog=re.search(r'summer|fellowship|scholars program|school|programme|program|internship|amgen|utrip|utsip',x['title'] if x else u,re.I) if x else None
        if cat=='internship' or (prog and cat!='faculty' and cat!='postdoc' and cat!='technical'):
            jp_issue='REMOVE JobPosting: student programme / fellowship / internship, not an employment vacancy'
        elif cat in('postdoc','faculty','technical','administration','research_software','other'):
            jp_issue='Keep (genuine vacancy); add directApply/identifier, validate'
        else: jp_issue='Review'
        issues.append('JobPosting: '+jp_issue) if jp_issue.startswith('REMOVE') else None
    if kind!='Scholarship' and not jp and x and x.get('job_category') in('postdoc','faculty','technical','administration','research_software') and not x.get('published_date'):
        recs.append('Eligible for JobPosting once a verified datePosted is recorded')
    dl=(x or {}).get('deadline_date')
    days=None;exp=''
    if dl:
        days=(date.fromisoformat(dl)-TODAY).days
        exp='expired' if days<0 else ('<=14 days' if days<=14 else ('15-30 days' if days<=30 else ('31-60 days' if days<=60 else '>60 days')))
    else: exp='no fixed deadline'
    if days is not None and days<=45: issues.append(f'Deadline in {days} days: page deleted by default auto-expiry; indexed URL will 404')
    bj,bpartner=best.get(u,(0,''))
    if bj>=0.5: issues.append(f'Near-duplicate of {bpartner.rsplit("/",1)[1]} ({bj:.0%} shingle overlap)')
    inbound=len(inb[u])
    if inbound<=3: issues.append(f'Few internal links in ({inbound})')
    if r['words']<760: issues.append('Short page (<760 words incl. template)')
    ptitle,ptnote=propose(x,t) if x else ('','not in seed: review in admin')
    dom=urlparse(x['official_source_url']).netloc.replace('www.','') if x else ''
    same=bool(x and x['official_source_url']==x['application_url'])
    hubs=[]
    if x:
        lvk=level(x)
        if x['kind']=='scholarship':
            hubs.append({"Master's":'/masters-scholarships','PhD':'/phd-scholarships',"Bachelor's":'/undergraduate-scholarships'}.get(lvk,''))
            if 'fully_funded' in (x.get('funding_types') or []): hubs.append('/fully-funded-scholarships')
            if x.get('international_eligible')=='yes': hubs.append('/scholarships-for-international-students')
        else:
            hubs.append('/research-internships' if x.get('job_category')=='internship' else '/jobs')
        hubs=[h for h in hubs if h]
    rows.append(dict(url=u,type=kind,country=ctry or '',category=(x or {}).get('job_category',''),deadline=dl or '',deadline_bucket=exp,days_left=days if days is not None else '',
        title_now=t,title_len=r['tlen'],title_truncated='yes' if t_trunc else '',title_has_brand='yes' if brand else '',
        title_draft=ptitle,title_note=ptnote,
        desc_now=d,desc_len=r['dlen'],desc_source='hand-written' if d_explicit else ('fallback (summary)' if x else '?'),desc_truncated='yes' if d_trunc else '',
        h1=(r['h1'] or [''])[0],h2=r['h2'],words=r['words'],jsonld=', '.join(str(i) for i in ld),jobposting_action=jp_issue,
        internal_links_in=inbound,max_similarity=round(bj,2),most_similar=bpartner.rsplit('/',1)[1] if bj>=0.35 else '',
        official_domain=dom,official_equals_apply='yes' if same else '',verification=(x or {}).get('verification_status',''),
        hubs_to_link=' ; '.join(hubs),issues=' | '.join(i for i in issues if i),recommendations=' | '.join(recs),
        priority=('P1' if any(k in ' '.join(issues) for k in('JobPosting','Title truncated','deleted')) else ('P2' if issues else 'OK'))))
json.dump(rows,open('listings_audit.json','w'))
print(len(rows));print(C.Counter(r['priority'] for r in rows))
for k in ['title_truncated','desc_truncated']: print(k,sum(1 for r in rows if r[k]))
print('desc source',C.Counter(r['desc_source'] for r in rows))
print('deadline buckets',C.Counter(r['deadline_bucket'] for r in rows))
print('jobposting actions',C.Counter(r['jobposting_action'] for r in rows if r['jobposting_action']))
print('near dup >=0.5',sum(1 for r in rows if r['max_similarity']>=0.5))
print('not in seed',[r['url'].rsplit('/',1)[1] for r in rows if 'not in seed' in r['title_note']])
for r in rows[:6]: print(r['title_now'],'=>',r['title_draft'],'|',r['title_note'])
