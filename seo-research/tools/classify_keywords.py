import json,re,collections as C
R=json.load(open('ac.json'))
rows=C.defaultdict(lambda:{'geos':set(),'best':99,'seeds':set()})
for q,g,s in R:
    for i,x in enumerate(s):
        r=rows[x];r['geos'].add(g);r['best']=min(r['best'],i+1);r['seeds'].add(q)
JUNK=re.compile(r'after (mbbs|md|internal|family|general|12th science)|near me|nyc|chicago|boston|san antonio|nutrition|psychology|black (women|students)|assam|odisha|tamilnadu|philippines|sri lanka|south africans|nigeria|meaning|fellowshipsguide|emergency medicine|surgery|pathology|dubai|texas|california|ontario|high school|grade 8|byu|reddit|karnataka|maharashtra|telangana|nsp|coimbatore|spsc|chennai|bangalore|delhi|kolkata|pune|hyderabad|ahmedabad|islamabad|lahore|karachi|rawalpindi|faisalabad|\bpdf\b|word doc|common app|college students|health science|teachers|kenyan|uganda|african|over \d\d|going back|weaker|unstop|kaist|free|\\blic\\b|post matric|yasasvi|aicte|\\bugc\\b|neet|\\bjee\\b|\\bsc st\\b|obc|minority|ntse|kvpy|inspire',re.I)
COUNTRIES={'pakistan':'PK','pakistani':'PK','india':'IN','indian':'IN','germany':'DE','uk':'GB','united kingdom':'GB','london':'GB','usa':'US','america':'US','canada':'CA','australia':'AU','turkey':'TR','turkiye':'TR','china':'CN','chinese':'CN','japan':'JP','italy':'IT','france':'FR','netherlands':'NL','sweden':'SE','norway':'NO','europe':'EU','hungary':'HU','saudi arabia':'SA','korea':'KR','singapore':'SG','malaysia':'MY','switzerland':'CH','denmark':'DK','finland':'FI','austria':'AT','ireland':'IE','spain':'ES','belgium':'BE'}
AUDIENCE=re.compile(r'for (pakistani|indian) students|(pakistani|indian) students|in pakistan|in india|pakistan$|india$')
def classify(k):
    k0=k.lower()
    out={'keyword':k}
    if JUNK.search(k0): 
        out.update(relevance='off-topic / not our supply',cat='',intent='',aud='',dest='',level='',page='',status='',cluster='')
        return out
    prog0=re.search(r'chevening|\\bdaad\\b|fulbright|commonwealth|gates cambridge|erasmus|turkiye burslari|stipendium|chinese government|\\bcsc\\b|\\bhec\\b|\\blums\\b|aga khan|\\bmext\\b|\\bgks\\b',k0)
    guide_sig=re.search(r'\\bcv\\b|resume|cover letter|essay|motivation letter|statement of purpose|\\bsop\\b|interview|sample|template|real or fake|scam|fake|how to (apply|write|get|find|prepare|check)|documents required|waiver',k0)
    # category
    if guide_sig and not prog0: cat='Guide topic'
    elif re.search(r'intern',k0): cat='Internship'
    elif re.search(r'\bjobs?\b|vacanc|professor|lecturer|postdoc|post doc|research assistant|research fellow|fresh graduates|graduate jobs|work in',k0): cat='Job'
    elif re.search(r'scholarship|fellowship|funded|bursar|burslari|erasmus|chevening|daad|fulbright|commonwealth|stipend|study abroad|phd (positions|opportunities)|grant',k0): cat='Scholarship'
    elif re.search(r'ielts|motivation|statement of purpose|essay|cv|resume|cover letter|how to|documents',k0): cat='Guide topic'
    else: cat='Other'
    lvl=''
    if re.search(r'undergrad|bachelor|after 12th|after fsc|\bbs\b',k0): lvl='Undergraduate'
    elif re.search(r'master|postgrad',k0): lvl="Master's"
    elif re.search(r'\bphd\b|doctoral',k0): lvl='PhD'
    elif re.search(r'postdoc',k0): lvl='Postdoc'
    aud=''
    if re.search(r'pakistani|in pakistan|pakistan',k0) and re.search(r'for pakistani|pakistani students|from pakistan|in pakistan',k0): aud='PK'
    if re.search(r'indian|for indian|india',k0) and re.search(r'for indian|indian students|from india',k0): aud='IN'
    dest=''
    for name,c in COUNTRIES.items():
        if re.search(r'(in|at|to study in) %s\b'%name,k0) and not re.search(r'for %s'%name,k0): dest=c;break
    if not dest:
        for name,c in COUNTRIES.items():
            if re.search(r'\b%s\b'%name,k0) and name not in('pakistan','pakistani','india','indian'): dest=c;break
    if re.search(r'^(how|what|is|can|why|which|when)\b|essay|motivation letter|statement of purpose|sample|template|requirements|eligibility|tips|acceptance rate|waiver|meaning',k0): intent='Informational'
    elif re.search(r'chevening|\bdaad\b|fulbright|commonwealth|gates|erasmus|turkiye burslari|stipendium|\bcsc\b|\bhec\b|\blums\b|aga khan|\bmext\b|\bgks\b',k0): intent='Navigational / named programme'
    elif re.search(r'deadline|apply|application|open|2027|2026',k0): intent='Apply / deadline (time-sensitive)'
    else: intent='Listing browse (commercial investigation)'
    year=re.search(r'20(2\d)',k0); yr=year.group(0) if year else ''
    # page assignment
    page='';status='';cluster=''
    prog=re.search(r'chevening|\bdaad\b|fulbright|commonwealth|gates cambridge|erasmus|turkiye burslari|stipendium|chinese government|\bcsc\b|\bhec\b|\blums\b|aga khan|\bmext\b|\bgks\b',k0)
    if cat=='Scholarship' and aud=='PK' and not prog: page,status,cluster='/scholarships-for-pakistani-students','PROPOSED (new hub)','Pakistani students'
    elif cat=='Scholarship' and aud=='IN' and not prog: page,status,cluster='/scholarships-for-indian-students','PROPOSED (new hub)','Indian students'
    elif re.search(r'ielts|toefl|moi|medium of instruction|english',k0) and cat in('Scholarship','Guide topic'):
        if 'waiver' in k0 or 'meaning' in k0 or re.search(r'^(how|what)',k0): page,status,cluster='/guides/language-tests-ielts-toefl-and-alternatives','EXISTS (guide)','Language tests'
        else: page,status,cluster='/scholarships-without-ielts','EXISTS (0 open listings, noindex)','No-IELTS scholarships'
    elif prog and cat in('Scholarship','Guide topic','Other'): page,status,cluster='/scholarships/<programme-evergreen-page>','EXISTS per cycle; PROPOSE evergreen URL','Named programmes'
    elif cat=='Scholarship' and lvl=='Undergraduate': page,status,cluster='/undergraduate-scholarships','EXISTS (7 open)','Undergraduate scholarships'
    elif cat=='Scholarship' and lvl=='PhD': page,status,cluster='/phd-scholarships','EXISTS (14 open)','PhD scholarships'
    elif cat=='Scholarship' and lvl=="Master's": page,status,cluster='/masters-scholarships','EXISTS (60 open)','Master\'s scholarships'
    elif cat=='Scholarship' and re.search(r'fully funded|full funded',k0): page,status,cluster='/fully-funded-scholarships','EXISTS (39 open)','Fully funded scholarships'
    elif cat=='Scholarship' and re.search(r'international students|international scholarships|study abroad|abroad',k0): page,status,cluster='/scholarships-for-international-students','EXISTS (25 open)','International students'
    elif cat=='Scholarship' and dest in('GB','DE','CN','TR','NL','FR','SE','JP','IT','CH','FI','AT','DK','NO','IE','ES','BE','CA','AU','US','HU'): page,status,cluster='/opportunities-in/<country> (split: scholarships vs jobs)','EXISTS (combined); PROPOSE scholarship-specific hubs where >=8 open','Scholarships by destination'
    elif cat=='Scholarship' and dest=='EU': page,status,cluster='/scholarships-in-europe','EXISTS (57 open)','Europe'
    elif cat=='Scholarship' and re.search(r'fellowship',k0): page,status,cluster='/postdoc-and-research-fellowships','PROPOSED (new hub)','Fellowships (research/postdoc)'
    elif cat=='Scholarship': page,status,cluster='/scholarships','EXISTS (74 open)','Scholarships (general)'
    elif cat=='Internship' and re.search(r'research|summer|undergraduate|stem',k0): page,status,cluster='/research-internships','EXISTS (32 open)','Research internships'
    elif cat=='Internship' and aud: page,status,cluster='/research-internships (audience section)','EXISTS; add PK/IN section','Internships for PK/IN students'
    elif cat=='Internship': page,status,cluster='(not our supply: remote/paid general internships)','DEFER','Generic internships'
    elif cat=='Job' and re.search(r'postdoc|post doc',k0): page,status,cluster='/postdoc-positions','PROPOSED (sub-hub of /jobs)','Postdoc positions'
    elif cat=='Job' and re.search(r'professor|lecturer|faculty',k0): page,status,cluster='/faculty-jobs','PROPOSED (sub-hub of /jobs)','Faculty / lecturer jobs'
    elif cat=='Job' and re.search(r'research assistant|research fellow',k0): page,status,cluster='/jobs (research staff section)','EXISTS; PROPOSE sub-hub if supply grows','Research staff jobs'
    elif cat=='Job' and re.search(r'fresh graduate|graduate jobs',k0): page,status,cluster='(not our supply: general graduate jobs)','DEFER','Graduate jobs (generic)'
    elif cat=='Job': page,status,cluster='/jobs','EXISTS (97 open incl. internships)','University jobs'
    elif cat=='Guide topic':
        m=[('real or fake|scam|fake','/guides/how-to-check-a-scholarship-is-real'),('essay|motivation','/guides/writing-a-motivation-letter-that-answers-the-question'),('cover letter','/guides/writing-a-cover-letter-for-academic-jobs'),('interview','/guides/preparing-for-a-scholarship-or-job-interview'),('ielts|waiver','/guides/language-tests-ielts-toefl-and-alternatives'),('motivation','/guides/writing-a-motivation-letter-that-answers-the-question'),('statement of purpose','/guides/writing-a-statement-of-purpose'),('cv|resume','/guides/how-to-write-a-cv-for-a-job-application'),('document','/guides/scholarship-document-checklist'),('how to apply','/guides (proposed: how-to-apply-for-scholarships-abroad)')]
        for pat,pg in m:
            if re.search(pat,k0): page=pg;break
        else: page='/guides (new guide needed)'
        status='EXISTS' if page.startswith('/guides/') else 'PROPOSED (new guide)';cluster='Guides'
    else: page,status,cluster='/ (none)','NONE',''
    out.update(relevance='core' if page and 'not our supply' not in page else 'adjacent / not our supply',cat=cat,intent=intent,aud=aud,dest=dest,level=lvl,year=yr,page=page,status=status,cluster=cluster)
    return out
data=[]
for k,v in rows.items():
    c=classify(k); c['geos']=','.join(sorted(v['geos'])); c['n_geos']=len(v['geos']); c['best_pos']=v['best']; c['seed']=sorted(v['seeds'])[0]
    data.append(c)
def prio(c):
    if c['relevance']!='core': return 'Defer'
    multi=c['n_geos']>=3; top=c['best_pos']<=5
    new='PROPOSED' in c['status']
    if c['cluster'] in('Pakistani students','Indian students','No-IELTS scholarships','Undergraduate scholarships') and multi: return 'P1'
    if multi and top and not new: return 'P1' if c['cluster'] in('Fully funded scholarships','Master\'s scholarships','PhD scholarships','Research internships','Named programmes','University jobs','International students') else 'P2'
    if new and multi: return 'P2'
    if multi: return 'P2'
    return 'P3'
for c in data: c['priority']=prio(c)
json.dump(data,open('kw.json','w'))
import collections
print(len(data),collections.Counter(c['relevance'] for c in data))
print(collections.Counter(c['priority'] for c in data))
print(collections.Counter(c['cluster'] for c in data if c['relevance']=='core').most_common(25))
