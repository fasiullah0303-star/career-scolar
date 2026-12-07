import re,json,sys,time,concurrent.futures as cf
import urllib.request,urllib.error,ssl
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):
        super().__init__();s.h1=[];s.h2=0;s.h3=0;s.cur=None;s.txt=[];s.skip=0;s.ld=[];s.inld=False;s.links=[];s.meta={};s.title='';s.int=False;s.canon=None;s.imgs=0;s.noalt=0;s.hre=[];s.intitle=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in('script','style'):
            s.skip+=1
            if t=='script' and a.get('type')=='application/ld+json': s.inld=True;s.ld.append('')
        if t=='title': s.intitle=True
        if t in('h1','h2','h3'): s.cur=t; 
        if t=='h1': s.h1.append('')
        if t=='h2': s.h2+=1
        if t=='h3': s.h3+=1
        if t=='meta':
            k=a.get('name') or a.get('property')
            if k: s.meta[k]=a.get('content','')
        if t=='link' and a.get('rel')=='canonical': s.canon=a.get('href')
        if t=='link' and a.get('rel')=='alternate' and a.get('hreflang'): s.hre.append(a.get('hreflang'))
        if t=='a' and a.get('href'): s.links.append(a['href'])
        if t=='img':
            s.imgs+=1
            if a.get('alt') is None: s.noalt+=1
    def handle_endtag(s,t):
        if t in('script','style'): s.skip-=1; s.inld=False
        if t=='title': s.intitle=False
        if t in('h1','h2','h3'): s.cur=None
    def handle_data(s,d):
        if s.inld: s.ld[-1]+=d; return
        if s.intitle: s.title+=d
        if s.skip: return
        if s.cur=='h1' and s.h1: s.h1[-1]+=d
        s.txt.append(d)
ctx=ssl.create_default_context()
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(*a,**k): return None
op=urllib.request.build_opener(NoRedir,urllib.request.HTTPSHandler(context=ctx))
def get(u):
    t=time.time()
    try:
        r=op.open(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; SEO-audit)','Accept-Encoding':'identity'}),timeout=30)
        body=r.read().decode('utf8','replace');code=r.status;loc=None;hd=dict(r.headers)
    except urllib.error.HTTPError as e:
        body=e.read().decode('utf8','replace');code=e.code;loc=e.headers.get('Location');hd=dict(e.headers)
    except Exception as e:
        return dict(url=u,err=str(e))
    p=P();p.feed(body)
    types=[]
    for l in p.ld:
        try:
            j=json.loads(l);g=j.get('@graph',[j]) if isinstance(j,dict) else j
            types+= [x.get('@type') for x in g]
        except Exception as ex: types.append('INVALID')
    text=' '.join(' '.join(p.txt).split())
    return dict(url=u,code=code,loc=loc,ms=round((time.time()-t)*1000),title=p.title.strip(),tlen=len(p.title.strip()),desc=p.meta.get('description',''),dlen=len(p.meta.get('description','')),canon=p.canon,robots=p.meta.get('robots'),xrobots=hd.get('x-robots-tag'),h1=[x.strip() for x in p.h1],h2=p.h2,h3=p.h3,words=len(text.split()),ld=types,hre=p.hre,og=p.meta.get('og:title'),imgs=p.imgs,noalt=p.noalt,links=p.links,cache=hd.get('cache-control'))
if __name__=='__main__':
    urls=[l.strip() for l in open(sys.argv[1]) if l.strip()]
    with cf.ThreadPoolExecutor(6) as ex: res=list(ex.map(get,urls))
    json.dump(res,open(sys.argv[2],'w'))
    print(len(res),'done')
