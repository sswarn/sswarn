#!/usr/bin/env python3
"""Generate public-facing profile graphics. No dependencies beyond Python."""
import argparse, collections, datetime as dt, html, json, math, os, pathlib, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from itertools import accumulate

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/live'
C='#00f5ff'; PURPLE='#d18bff'; MUTED='#9eafc6'; WHITE='#f1f5f9'
NAMES={'city':'3D Contribution City','calendar':'3D Contribution Calendar','metrics':'GitHub Metrics Dashboard','orb':'Animated Contribution Orbit','galaxy':'Contribution Galaxy','radar':'Programming Language Radar','timeline':'Developer Activity Timeline','streak':'GitHub Streak Dashboard','repositories':'Repository Analytics','clock':'Coding Activity Clock','milestones':'Engineering Milestones','opensource':'Public Contribution Activity','terminal':'Animated Developer Terminal'}

def esc(x):return html.escape(str(x),quote=True)
def api(path,token,payload=None):
    req=urllib.request.Request('https://api.github.com'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','Content-Type':'application/json','User-Agent':'sswarn-profile-generator'},method='GET' if payload is None else 'POST')
    with urllib.request.urlopen(req,timeout=30) as f:return json.load(f)

def fetch(user,token):
    q="""query($login:String!) { user(login:$login) { login followers { totalCount } following { totalCount }
      contributionsCollection { totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
      repositories(first:100, privacy:PUBLIC, ownerAffiliations:OWNER, orderBy:{field:UPDATED_AT,direction:DESC}) { totalCount pageInfo { hasNextPage } nodes { stargazerCount forkCount isFork primaryLanguage { name } } }
    } }"""
    data=api('/graphql',token,{'query':q,'variables':{'login':user}})
    if data.get('errors'):raise RuntimeError('GitHub GraphQL returned errors; previous graphics retained.')
    u=data['data']['user']
    if not u:raise RuntimeError('GitHub user not found')
    events=[]
    for page in range(1,4):
        arr=api('/users/'+urllib.parse.quote(user,safe='')+'/events/public?per_page=100&page='+str(page),token)
        if not isinstance(arr,list):raise RuntimeError('Public event response invalid')
        events.extend(arr)
        if len(arr)<100:break
    coll=u['contributionsCollection']
    return {'user':u['login'],'follow':u['followers']['totalCount'],'following':u['following']['totalCount'],'calendar':coll['contributionCalendar'],'commits':coll['totalCommitContributions'],'issues':coll['totalIssueContributions'],'prs':coll['totalPullRequestContributions'],'reviews':coll['totalPullRequestReviewContributions'],'repos':u['repositories']['nodes'],'repo_total':u['repositories']['totalCount'],'repo_partial':u['repositories']['pageInfo']['hasNextPage'],'event_times':[e['created_at'] for e in events]}

def text(x,y,s,size=16,color=WHITE,anchor='start',bold=False):
    return f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{esc(s)}</text>'
def rect(x,y,w,h,c,rx=5):return f'<rect x="{x}" y="{y}" width="{max(0,w)}" height="{max(0,h)}" rx="{rx}" fill="{c}"/>'
def line(x,y,x2,y2,c='#32465f',w=1):return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" />'
def circle(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def poly(points,c,stroke='none'):return '<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+f'" fill="{c}" stroke="{stroke}" stroke-width="1"/>'
def wrap(title,sub,body,h=300):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img"><title>{esc(title)}</title><rect x="1" y="1" width="898" height="{h-2}" rx="20" fill="#101226" stroke="#4b3b72"/>{text(28,37,title,24,WHITE,bold=True)}{text(28,58,sub,12,MUTED)}{line(28,72,872,72)}{body}{line(28,h-34,872,h-34)}{text(28,h-14,"SWARN SAH / GITHUB ACTIVITY",11,C,bold=True)}{text(872,h-14,"Public-facing data | refreshed by GitHub Actions",10,MUTED,"end")}</svg>'

def barrows(items,x=40,y=95,w=790,delta=29):
    if not items:return text(x,y+20,'No data available in the visible sample.',16,MUTED)
    mx=max(1,max(v for _,v in items));b=''
    for i,(name,v) in enumerate(items):
        yy=y+i*delta;b+=text(x,yy+14,name,13,MUTED)+rect(x+210,yy,w-270,16,'#19283e')+rect(x+210,yy,(w-270)*v/mx,16,C if i%2==0 else PURPLE)+text(x+w,yy+14,str(v),13,WHITE,'end',True)
    return b

def tiles(items):
    b=''
    for i,(k,v) in enumerate(items):
        x=32+(i%3)*280;y=88+(i//3)*89
        b+=rect(x,y,268,78,'#1a203c',9)+text(x+14,y+23,k,13,MUTED)+text(x+14,y+57,v,28,C if i%2==0 else PURPLE,bold=True)
    return b

def tower(x,y,h,w=10):
    return poly([(x,y-h),(x+w,y-h-5),(x+2*w,y-h),(x+w,y-h+5)],'#71d3e5' if h>3 else '#32465f')+poly([(x,y-h),(x+w,y-h+5),(x+w,y+5),(x,y)],'#1a7390' if h>3 else '#23354a')+poly([(x+w,y-h+5),(x+2*w,y-h),(x+2*w,y),(x+w,y+5)],'#5b53a5' if h>3 else '#1c2b3d')

def generate(d):
    weeks=d['calendar']['weeks']; days=sorted([v for w in weeks for v in w['contributionDays']],key=lambda a:a['date']); total=d['calendar']['totalContributions']; counts=[int(v['contributionCount']) for v in days]; peak=max(counts,default=0); active=sum(v>0 for v in counts); longest=cur=0
    for v in counts:
        cur=cur+1 if v>0 else 0; longest=max(longest,cur)
    current=0
    for v in reversed(counts[:-1] if counts and counts[-1]==0 else counts):
        if not v:break
        current+=1
    langs=collections.Counter((r.get('primaryLanguage') or {}).get('name') for r in d['repos']); langs.pop(None,None); lang=langs.most_common(7)
    scope='Up to 100 recently updated public owned repositories' if d['repo_partial'] else 'Public owned repositories'
    stamp=days[-1]['date'] if days else 'No calendar data'
    range_note=f'Calendar to {stamp} | {total} visible contributions'
    results={}
    b=''
    for i,w in enumerate(weeks):
        for j,v in enumerate(w['contributionDays']):
            val=v['contributionCount'];x=30+i*15+j*3;y=190+j*7+i*.35;b+=tower(x,y,3+54*math.sqrt(val/max(1,peak)),4.6)
    results['city']=wrap(NAMES['city'],range_note,b+text(32,247,'Tower height represents visible daily activity (square-root scale).',12,MUTED))
    monthly=collections.Counter()
    for v in days:monthly[v['date'][:7]]+=v['contributionCount']
    b='';mmax=max(monthly.values(),default=1) or 1
    for i,(month,v) in enumerate(monthly.items()):
        x=35+i*64;y=215;b+=tower(x,y,5+90*v/mmax,22)+text(x+22,240,month[5:],12,MUTED,'middle')+text(x+22,212-(5+90*v/mmax),v,11,WHITE,'middle')
    results['calendar']=wrap(NAMES['calendar'],'Monthly totals in the visible calendar | month labels in chronological order',b)
    results['metrics']=wrap(NAMES['metrics'],range_note,tiles([('Visible contributions',total),('Active days',active),('Public repositories',d['repo_total']),('Followers',d['follow']),('Following',d['following']),('Peak daily count',peak)]))
    b=''
    xs=[];ys=[]
    for i,w in enumerate(weeks):
        for j,v in enumerate(w['contributionDays']):
            x=38+i*15;y=102+j*18;val=v['contributionCount'];b+=rect(x,y,12,12,'#14243a' if not val else ['#164e63','#087e9f','#38bdf8','#a78bfa'][min(3,int(4*val/max(1,peak)))],2);xs.append(x+6);ys.append(y+6)
    if xs:
        pts=' '.join(f'{x},{y}' for x,y in zip(xs,ys))
        path='M'+' L'.join(f'{x} {y}' for x,y in zip(xs,ys))
        b+=f'<circle cx="0" cy="0" r="5" fill="#f5f3ff" stroke="{C}" stroke-width="2"><animateMotion path="{path}" dur="30s" repeatCount="indefinite"/></circle>'
    results['orb']=wrap(NAMES['orb'],'Original animated light-orb through the real contribution grid',b+text(38,244,'A moving light traces days; colour represents activity.',12,MUTED))
    b=''; cx=450;cy=172
    for i,v in enumerate(counts):
        angle=i*2.39996;rad=math.sqrt(i/max(1,len(counts)))*90
        if v:b+=circle(round(cx+math.cos(angle)*rad*2.8,2),round(cy+math.sin(angle)*rad,2),round(2+4*math.sqrt(v/max(1,peak)),2),C if i%2 else PURPLE)
    b+=circle(cx,cy,13,'#172b46')+text(cx,cy+4,total,11,WHITE,'middle',True)
    results['galaxy']=wrap(NAMES['galaxy'],'Each luminous node is one active day; size reflects contribution count',b)
    b='';n=max(3,len(lang));cx=450;cy=171;rad=74
    if lang:
        for i in range(1,4):
            b+=poly([(cx+rad*i/3*math.cos(-math.pi/2+j*2*math.pi/n),cy+rad*i/3*math.sin(-math.pi/2+j*2*math.pi/n)) for j in range(n)],'none','#344762')
        pts=[];mx=max(v for _,v in lang)
        for j in range(n):
            a=-math.pi/2+j*2*math.pi/n;name,v=lang[j] if j<len(lang) else ('',0)
            b+=line(cx,cy,cx+rad*math.cos(a),cy+rad*math.sin(a))
            pts.append((cx+rad*v/mx*math.cos(a),cy+rad*v/mx*math.sin(a)))
            b+=text(round(cx+(rad+22)*math.cos(a)),round(cy+(rad+19)*math.sin(a)+4),f'{name} {v}' if name else '',11,MUTED,'middle')
        b+=poly(pts,'#32658b',C)
    else:b=text(40,150,'No public repository language data available.',16,MUTED)
    results['radar']=wrap(NAMES['radar'],scope+' | counts by primary language',b,320)
    weekly=[sum(v['contributionCount'] for v in w['contributionDays']) for w in weeks];mx=max(weekly,default=1) or 1;b=''
    for y in (105,145,185,225):b+=line(45,y,850,y)
    for i,v in enumerate(weekly):
        x=46+i*(800/max(1,len(weekly)-1));y=225-115*v/mx
        if i:b+=line(px,py,x,y,C,2)
        b+=circle(x,y,2.2,PURPLE);px,py=x,y
    b+=text(45,250,'Earliest week',12,MUTED)+text(850,250,'Latest week',12,MUTED,'end')
    results['timeline']=wrap(NAMES['timeline'],'Visible weekly contribution totals | peak week '+str(mx if weekly and max(weekly)>0 else 0),b)
    results['streak']=wrap(NAMES['streak'],'Computed from visible days in fetched calendar; not lifetime streaks',tiles([('Current streak (days)',current),('Longest streak (days)',longest),('Active days',active),('Calendar contributions',total),('Peak daily count',peak),('Days in calendar',len(days))]))
    results['repositories']=wrap(NAMES['repositories'],scope,tiles([('Public repos',d['repo_total']),('Repos sampled',len(d['repos'])),('Stars (sample)',sum(r['stargazerCount'] for r in d['repos'])),('Forks received (sample)',sum(r['forkCount'] for r in d['repos'])),('Primary languages',len(langs)),('Owned forks (sample)',sum(bool(r['isFork']) for r in d['repos']))]))
    hrs=[0]*24
    for t in d['event_times']:hrs[dt.datetime.fromisoformat(t.replace('Z','+00:00')).hour]+=1
    b='';mx=max(hrs) or 1
    for i,v in enumerate(hrs):
        x=40+i*34;y=220;b+=rect(x,y-110*v/mx,23,110*v/mx,C if i%2==0 else PURPLE,2)
        if i%3==0:b+=text(x+10,243,f'{i:02}:00',10,MUTED,'middle')
    results['clock']=wrap(NAMES['clock'],f'UTC hour distribution | {len(d["event_times"])} recent public events sampled',b if d['event_times'] else text(40,150,'No recent public event timestamps available.',16,MUTED))
    results['milestones']=wrap(NAMES['milestones'],'Observed profile milestones — not official GitHub award badges',tiles([('Public repositories',d['repo_total']),('Followers',d['follow']),('Active calendar days',active),('Visible contributions',total),('Visible PRs',d['prs']),('Visible reviews',d['reviews'])]))
    results['opensource']=wrap(NAMES['opensource'],'Contribution types visible to the workflow token; calendar period',barrows([('Commits',d['commits']),('Issues',d['issues']),('Pull requests',d['prs']),('Pull request reviews',d['reviews'])],y=100,delta=37))
    b=rect(32,90,836,157,'#060c17',10)+text(53,118,'$ github-profile --public-summary',14,C,bold=True)+text(53,147,f'User: {d["user"]}  |  Public repositories: {d["repo_total"]}',16)+text(53,178,f'Visible contributions: {total}  |  Active days: {active}',16)+text(53,211,'Focus: AI / ML · software engineering · cloud',15,MUTED)+f'<rect x="53" y="226" width="10" height="14" fill="{C}"><animate attributeName="opacity" values="1;1;0;0;1" dur="1.2s" repeatCount="indefinite"/></rect>'
    results['terminal']=wrap(NAMES['terminal'],'Live public-facing developer summary | blinking cursor',b)
    return results

def fixture():
    first=dt.date(2025,1,1)
    days=[{'date':str(first+dt.timedelta(days=i)),'contributionCount':(i*7)%9 if i%5 else 0} for i in range(365)]
    return {'user':'DEMO FIXTURE','follow':12,'following':4,'calendar':{'weeks':[{'contributionDays':days[i:i+7]} for i in range(0,len(days),7)],'totalContributions':sum(v['contributionCount'] for v in days)},'commits':100,'issues':7,'prs':14,'reviews':8,'repos':[{'primaryLanguage':{'name':n},'stargazerCount':i,'forkCount':0,'isFork':False} for i,n in enumerate(['Python','Python','JavaScript','C#','HTML','Python'])],'repo_total':6,'repo_partial':False,'event_times':['2025-12-01T%02d:00:00Z'%(i%24) for i in range(65)]}

def main():
    a=argparse.ArgumentParser();a.add_argument('--demo',action='store_true');a.add_argument('--placeholder',action='store_true');a.add_argument('--out',type=pathlib.Path,default=OUT);args=a.parse_args()
    if args.demo and args.out.resolve()==OUT.resolve():a.error('Demo data must use a separate output directory')
    if args.placeholder:
        results={k:wrap(t,'Awaiting first successful GitHub Actions refresh',text(450,164,'Run the Profile Intelligence workflow to generate this graphic.',16,MUTED,'middle')) for k,t in NAMES.items()}
    else:
        d=fixture() if args.demo else fetch(os.environ.get('PROFILE_USER','sswarn'),os.environ['GITHUB_TOKEN'])
        results=generate(d)
        if args.demo:results={k:v.replace('SWARN SAH / GITHUB ACTIVITY','SYNTHETIC DEMO — NOT REAL GITHUB DATA') for k,v in results.items()}
    assert set(results)==set(NAMES)
    for s in results.values():ET.fromstring(s)
    args.out.mkdir(parents=True,exist_ok=True)
    for k,v in results.items():(args.out/(k+'.svg')).write_text(v,encoding='utf-8')
    print(f'Generated {len(results)} graphics')
if __name__=='__main__':main()
