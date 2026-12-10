import os,json,urllib.request,datetime,html,collections,pathlib
U="AIRFORCE-SUBH-PANDEY"; T=os.environ["GITHUB_TOKEN"]; A="https://api.github.com"
H={"Authorization":f"Bearer {T}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
O=pathlib.Path("assets"); O.mkdir(exist_ok=True)
def get(url):
 q=urllib.request.Request(url,headers=H)
 with urllib.request.urlopen(q,timeout=35) as r:return json.load(r)
def gql(q,v):
 b=json.dumps({"query":q,"variables":v}).encode()
 req=urllib.request.Request("https://api.github.com/graphql",data=b,headers={**H,"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=35) as r:d=json.load(r)
 if d.get("errors"):raise RuntimeError(d["errors"])
 return d["data"]
def e(x):return html.escape(str(x or ""),quote=True)
def tx(x,y,s,size=18,color="#F4F8FF",font="Arial",weight="400",extra=""):
 return f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" font-weight="{weight}" {extra}>{e(s)}</text>'
def lab(x,y,s):return tx(x,y,s,13,"#F4D68A","monospace","400",'letter-spacing="4"')
def card(x,y,w,h):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#061B35" fill-opacity=".94" stroke="#A8E5FF" stroke-opacity=".8"/>'
def base(w,h,a="#00308F",b="#07182F",c="#5ABBEA"):
 return f'''<defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".5" stop-color="{c}"/><stop offset="1" stop-color="{b}"/></linearGradient><pattern id="grid" width="38" height="38" patternUnits="userSpaceOnUse"><path d="M38 0H0V38" fill="none" stroke="#D8F3FF" stroke-opacity=".15"/></pattern></defs><rect width="{w}" height="{h}" fill="url(#sky)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'''
def radar(cx,cy,r=90):
 return f'<g transform="translate({cx} {cy})" fill="none" stroke="#BCEBFF"><circle r="{r}"/><circle r="{r*.67}"/><circle r="{r*.34}"/><path d="M-{r+10} 0H{r+10}M0 -{r+10}V{r+10}"/><path d="M0 0L{r*.8} -{r*.6}A{r} {r} 0 0 1 {r*.8} {r*.6}Z" fill="#8BE4FF" fill-opacity=".3" stroke="none"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite"/></path><circle r="5" fill="#FFE6A0"><animate attributeName="r" values="4;8;4" dur="2s" repeatCount="indefinite"/></circle></g>'
def put(n,s):(O/n).write_text(s,encoding="utf-8")
p=get(f"{A}/users/{U}")
rs=[]; pg=1
while True:
 batch=get(f"{A}/users/{U}/repos?type=owner&per_page=100&sort=updated&page={pg}")
 rs += [x for x in batch if not x.get("fork")]
 if len(batch)<100:break
 pg+=1
rs.sort(key=lambda x:x.get("pushed_at") or "",reverse=True)
langs=collections.Counter(); docs={}
for r in rs:
 try:langs.update(get(r["languages_url"]))
 except Exception:pass
 try:
  req=urllib.request.Request(f'{A}/repos/{U}/{r["name"]}/readme',headers={**H,"Accept":"application/vnd.github.raw+json"})
  with urllib.request.urlopen(req,timeout=15) as z:docs[r["name"]]=z.read(10000).decode("utf-8","replace")
 except Exception:docs[r["name"]]=""
pins=[]
try:
 q="query($l:String!){user(login:$l){pinnedItems(first:8,types:REPOSITORY){nodes{... on Repository{name isFork}}}}}"
 nodes=gql(q,{"l":U})["user"]["pinnedItems"]["nodes"]
 names=[x["name"] for x in nodes if x and not x.get("isFork")]
 pins=[r for n in names for r in rs if r["name"]==n]
except Exception:pins=[]
projects=pins or rs[:8]
custom={"omnimathsolver":"A browser mathematics workbench for symbolic algebra, calculus, matrices and interactive graphing.","ultimate-game-arcade":"A mobile-friendly retro arcade bringing classic mini-games together in a lightweight browser experience.","neon_run":"A rhythm-synced 3D perspective runner with ghost racing, daily challenges and procedural audio.","cgpacalculator":"An academic marks studio for SGPA/CGPA targets, assessment formulas, PDF parsing and cross-device sync.","thehubofwebs":"A project operations hub for organizing repositories, inspecting code and launching live previews.","expenses":"A calendar-led expense tracker with daily limits, category logging, summaries and offline persistence.","snake-server":"A multiplayer Snake server experiment for shared sessions and real-time game rooms.","taskflow.py":"A Python task and priority organizer for turning daily work into a structured queue."}
now=datetime.datetime.now(datetime.timezone.utc); start=now-datetime.timedelta(days=365)
q="query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"
cc=gql(q,{"l":U,"f":start.isoformat().replace("+00:00","Z"),"t":now.isoformat().replace("+00:00","Z")})["user"]["contributionsCollection"]
days=[d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]; daily={d["date"]:d["contributionCount"] for d in days}
streak=0; longest=run=0
for d in days:
 run=run+1 if d["contributionCount"] else 0; longest=max(longest,run)
cur=now.date()
if daily.get(cur.isoformat(),0)==0:cur-=datetime.timedelta(days=1)
while daily.get(cur.isoformat(),0)>0:streak+=1;cur-=datetime.timedelta(days=1)
top=langs.most_common(7); bio=p.get("bio") or "Independent student developer building useful, interactive software."; loc=p.get("location") or "Location not listed"
# Hero: delta-wing jet silhouette and original generic roundel.
hero=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="700" viewBox="0 0 1200 700">{base(1200,700)}
<circle cx="930" cy="175" r="92" fill="#F5DDA5" opacity=".85"/><path d="M0 430Q220 335 430 430T850 410T1200 395V700H0Z" fill="#06294D" opacity=".65"/><path d="M0 540Q280 450 530 540T1000 500T1200 485V700H0Z" fill="#03182F" opacity=".7"/>
<g transform="translate(820 265)" fill="#071A31" stroke="#C4E9FF" stroke-width="2"><path d="M-225 8L-52 -16L-12 -142L18 -146L12 -22L208 4L228 18L16 32L-5 118L-29 122L-56 34L-225 20Z"/><path d="M-58 -12L-170 -95L-112 -10M42 4L162 -72L128 12" fill="#0A2E52"/></g>
<path d="M585 345Q760 220 1085 180" fill="none" stroke="#FFE6A0" stroke-width="2" stroke-dasharray="7 13"><animate attributeName="stroke-dashoffset" from="0" to="-120" dur="6s" repeatCount="indefinite"/></path>
<g transform="translate(1050 520)"><circle r="62" fill="none" stroke="#F3D58F" stroke-width="12"/><circle r="44" fill="none" stroke="#EAF7FF" stroke-width="10"/><circle r="26" fill="none" stroke="#8CD7F4" stroke-width="10"/><circle r="9" fill="#F3D58F"/></g>
{lab(64,62,"PERSONAL FLIGHT DOSSIER / INDIA / ENGINEERING")}{tx(64,160,"PERSONAL FLIGHT DOSSIER",56,"#FFFFFF","Arial","800")}{tx(68,210,"COMPUTER SCIENCE / AI & MACHINE LEARNING",20,"#D8F2FF","monospace","400",'letter-spacing="3"')}{tx(68,254,"THINK CLEAR. BUILD PRECISELY. AIM HIGH.",20)}
{card(64,310,590,125)}{lab(94,350,"FLIGHT PROFILE")}{tx(94,388,loc,21)}{tx(94,418,bio[:72],15,"#C8E8FA")}
<path d="M64 570H1136" stroke="#F3D58F"/>{lab(64,610,"DISCIPLINE / PRECISION / PURPOSE")}<a href="#hangar"><rect x="810" y="590" width="326" height="64" rx="32" fill="#F4D68A"/>{tx(973,630,"ENTER THE HANGAR  ›",18,"#08264A","Arial","700",'text-anchor="middle"')}</a></svg>'''
put("airforce-01-identity.svg",hero)
# Technical arsenal from measured public repository languages and README-detected tools.
tiles=[]
for i,(name,size) in enumerate(top[:8] or [("Python",0),("JavaScript",0),("HTML",0),("CSS",0)]):
 x=64+(i%4)*274;y=225+(i//4)*135
 tiles.append(card(x,y,244,105)+tx(x+122,y+48,name.upper(),18,"#F4D68A","monospace","700",'text-anchor="middle"')+tx(x+122,y+78,f"{size:,} bytes",12,"#D3ECFA","monospace","400",'text-anchor="middle"'))
readme_blob="\n".join(docs.values()).lower(); tools=["Git","GitHub","Linux"]
for t in ["Firebase","Pyodide","SymPy","MathJax","HTML5 Canvas","Web Audio API"]:
 if t.lower() in readme_blob:tools.append(t)
tools=tools[:8]; tooltiles=[]
for i,t in enumerate(tools):
 x=64+(i%4)*274;y=530+(i//4)*95
 tooltiles.append(card(x,y,244,72)+tx(x+122,y+44,t.upper(),15,"#FFFFFF","monospace","700",'text-anchor="middle"'))
sec=" · ".join(x for x in ["HTTPS","client-side data handling","credential hygiene","local storage"] if x.lower() in readme_blob) or "secure-by-design habits · client-side data handling · credential hygiene"
systems=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="820" viewBox="0 0 1200 820">{base(1200,820,"#0871B9","#00308F","#65BDE7")}{lab(64,62,"02 / FLIGHT SYSTEMS")}{tx(64,122,"TECHNICAL ARSENAL",46,"#FFFFFF","Arial","800")}{tx(66,160,"LIVE INVENTORY / DETECTED FROM PUBLIC REPOSITORIES",14,"#D7F0FF","monospace","400",'letter-spacing="2"')}{lab(64,205,"01 / PROGRAMMING LANGUAGES — REPOSITORY BYTE COUNTS")}{"".join(tiles)}{lab(64,500,"02 / TOOLS & WORKSHOP")}{"".join(tooltiles)}{card(64,690,1072,88)}{lab(94,725,"03 / SECURITY & ENGINEERING PRACTICE")}{tx(94,758,sec[:100],16,"#EAF7FF")}</svg>'''
put("airforce-03-systems.svg",systems)
# Hangar from pinned repos (or latest public repos); custom-written summaries for known builds.
pc=[]
for i,r in enumerate(projects[:8]):
 x=64+(i%2)*562;y=205+(i//2)*238;n=r["name"];title=n.replace("-"," ").replace("_"," ").replace(".py","").title()
 desc=custom.get(n) or r.get("description") or "A public software build; open its repository for source and documentation."
 words=desc.split();lines=[];line=""
 for z in words:
  if len(line)+len(z)+1>52 and line:lines.append(line);line=z
  else:line=(line+" "+z).strip()
 if line:lines.append(line)
 d="".join(tx(x+30,y+130+j*26,l,15,"#D6ECFA") for j,l in enumerate(lines[:3]))
 pc.append(card(x,y,510,205)+lab(x+30,y+40,f"{i+1:02d} / {(r.get('language') or 'MULTI').upper()}")+tx(x+30,y+88,title[:28],24,"#FFFFFF","Arial","700")+d+tx(x+30,y+184,"OPEN REPOSITORY  ↗",13,"#F4D68A","monospace","700") + f'<a href="{e(r["html_url"])}"><rect x="{x}" y="{y}" width="510" height="205" rx="20" fill="transparent"/></a>')
hh=max(760,205+((min(8,len(projects))+1)//2)*238+100)
hang=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{hh}" viewBox="0 0 1200 {hh}">{base(1200,hh,"#0870B6","#061A37","#53B7E8")}{lab(64,62,"03 / ENGINEERING HANGAR")}{tx(64,128,"THE HANGAR",48,"#FFFFFF","Arial","800")}{tx(66,165,"PINNED PROJECTS / PUBLIC REPOSITORIES / SELECTED BUILDS",14,"#D7F0FF","monospace","400",'letter-spacing="2"')}{"".join(pc)}<path d="M64 {hh-78}H1136" stroke="#F4D68A"/>{lab(64,hh-38,"IDEAS TAXI / BUILDS TAKE OFF / ITERATION NEVER STOPS")}</svg>'''
put("airforce-04-hangar.svg",hang)
# Flight log panel
flight=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="560" viewBox="0 0 1200 560">{base(1200,560,"#064A9C","#06152D","#257DC1")}{lab(64,62,"04 / FLIGHT RECORD")}{tx(64,128,"GITHUB FLIGHT LOG",48,"#FFFFFF","Arial","800")}{tx(66,168,"SOURCE CODE / CONTRIBUTION RECORD / OPEN CHANNEL",14,"#D7F0FF","monospace","400",'letter-spacing="3"')}{card(64,215,1072,190)}{lab(100,260,"MISSION METRICS / PUBLIC PROFILE")}{tx(100,315,f"{len(rs)} PUBLIC REPOSITORIES",26,"#FFFFFF","Arial","700")}{tx(100,352,f"{p.get('followers',0)} FOLLOWERS  /  {sum(r.get('stargazers_count',0) for r in rs)} REPOSITORY STARS",16,"#CBE9FA","monospace")}{radar(930,310,88)}{card(64,440,510,90)}{card(626,440,510,90)}<a href="https://github.com/{U}?tab=repositories">{tx(100,495,"OPEN REPOSITORY INVENTORY  ↗",18,"#F4D68A","monospace","700")}</a><a href="https://github.com/{U}">{tx(662,495,"VIEW CONTRIBUTION RECORD  ↗",18,"#F4D68A","monospace","700")}</a></svg>'''
put("airforce-05-flightlog.svg",flight)
# Telemetry includes contribution counts, streaks, PRs, followers, repos, languages.
wk=cc["contributionCalendar"]["weeks"]; totals=[sum(x["contributionCount"] for x in w["contributionDays"]) for w in wk]; mx=max(totals or [1])
bars="".join(f'<rect x="{82+i*(1036/max(1,len(totals)-1)):.1f}" y="{525-(12+75*v/mx):.1f}" width="8" height="{12+75*v/mx:.1f}" rx="3" fill="#8BE4FF" opacity="{.35+.65*v/mx:.2f}"/>' for i,v in enumerate(totals))
toptext=" · ".join(f"{k} {v:,}" for k,v in top[:5]) or "No language data"
updated_label="GITHUB API / UPDATED "+now.strftime("%Y-%m-%d %H:%M UTC")
tele=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="850" viewBox="0 0 1200 850">{base(1200,850,"#00308F","#07162F","#278DD0")}{lab(64,62,"05 / LIVE FLIGHT TELEMETRY")}{tx(64,128,"LIVE FLIGHT TELEMETRY",48,"#FFFFFF","Arial","800")}{tx(66,168,updated_label,14,"#D7F0FF","monospace","400",'letter-spacing="2"')}{card(64,215,1072,180)}{lab(100,260,"MISSION METRICS / LAST 12 MONTHS")}{tx(100,330,f"{cc['totalCommitContributions']:,}",46,"#FFFFFF","Arial","800")}{tx(360,330,f"{cc['totalPullRequestContributions']:,}",46,"#FFFFFF","Arial","800")}{tx(620,330,f"{cc['contributionCalendar']['totalContributions']:,}",46,"#FFFFFF","Arial","800")}{tx(880,330,f"{p.get('followers',0):,}",46,"#FFFFFF","Arial","800")}{tx(100,365,"COMMITS",13,"#CDEBFA","monospace")}{tx(360,365,"PULL REQUESTS",13,"#CDEBFA","monospace")}{tx(620,365,"CONTRIBUTIONS",13,"#CDEBFA","monospace")}{tx(880,365,"FOLLOWERS",13,"#CDEBFA","monospace")}{card(64,425,1072,180)}{lab(94,465,"CONTRIBUTION TEMPO / WEEKLY")}<path d="M80 530H1120" stroke="#B8E8FF" stroke-opacity=".4"/>{bars}{card(64,635,510,145)}{card(626,635,510,145)}{lab(94,675,"STREAK CONTROL")}{tx(94,730,f"{streak} DAYS",34,"#FFFFFF","Arial","800")}{tx(94,758,f"LONGEST {longest} DAYS",14,"#F4D68A","monospace")}{lab(656,675,"TOP LANGUAGES / REPOSITORY BYTES")}{tx(656,725,toptext[:54],16,"#EAF7FF")}{tx(656,753,toptext[54:108],14,"#CDEBFA")}{tx(64,825,"DATA SOURCE / GITHUB API  ·  AUTOMATED DAILY REFRESH",13,"#F4D68A","monospace","400",'letter-spacing="3"')}</svg>'''
put("airforce-06-telemetry.svg",tele)
# LinkedIn button uses the public website field if it is a LinkedIn profile; otherwise links to LinkedIn.
li=p.get("blog") or "https://www.linkedin.com/"
if "linkedin.com" not in li.lower():li="https://www.linkedin.com/"
contact=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="380" viewBox="0 0 1200 380">{base(1200,380,"#075DA5","#06182F","#55B9E8")}{lab(64,62,"06 / RADIO TRANSMISSION")}{tx(64,122,"OPEN CHANNEL",44,"#FFFFFF","Arial","800")}<a href="https://github.com/{U}">{card(64,165,510,125)}<circle cx="125" cy="227" r="27" fill="#F4D68A"/>{tx(178,239,"GITHUB",30,"#FFFFFF","Arial","800",'letter-spacing="4"')}</a><a href="{e(li)}">{card(626,165,510,125)}<circle cx="687" cy="227" r="27" fill="#F4D68A"/>{tx(740,239,"LINKEDIN",30,"#FFFFFF","Arial","800",'letter-spacing="4"')}</a>{tx(64,345,"AVIATION INSPIRED, NOT AN OFFICIAL INDIAN AIR FORCE ACCOUNT",13,"#F4D68A","monospace","400",'letter-spacing="2"')}</svg>'''
put("airforce-07-contact.svg",contact)
print(f"Refreshed profile SVGs: {len(rs)} public repositories, {len(pins)} pinned repositories, {len(top)} languages, {streak}-day streak.")
