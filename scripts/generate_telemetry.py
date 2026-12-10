# Aircraft silhouette refinement: clear formation jets and runway flypasts.
import os,json,urllib.request,datetime,html,pathlib,re,collections
U="AIRFORCE-SUBH-PANDEY";T=os.environ["GITHUB_TOKEN"];API="https://api.github.com";H={"Authorization":f"Bearer {T}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
A=pathlib.Path("assets");L=A/"light";D=pathlib.Path("docs")
for p in (A,L,D):p.mkdir(parents=True,exist_ok=True)
def get(url):
 q=urllib.request.Request(url,headers=H)
 with urllib.request.urlopen(q,timeout=45) as r:return json.load(r)
def gql(q,v):
 q=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":v}).encode(),headers={**H,"Content-Type":"application/json"})
 with urllib.request.urlopen(q,timeout=45) as r:d=json.load(r)
 if d.get("errors"):raise RuntimeError(d["errors"])
 return d["data"]
def put(p,s):p.write_text(s,encoding="utf-8")
def e(s):return html.escape(str(s or ""),quote=True)
def md(n):
 q=urllib.request.Request(f"{API}/repos/{U}/{n}/readme",headers={**H,"Accept":"application/vnd.github.raw+json"})
 try:
  with urllib.request.urlopen(q,timeout=20) as r:return r.read(30000).decode("utf-8","replace")
 except Exception:return ""
def summary(s,fallback):
 out=[]
 for x in (s or "").splitlines():
  x=x.strip()
  if not x or x.startswith(("#","-","*",">","|","[","!")):continue
  x=" ".join(x.replace("**","").replace("__","").split())
  if len(x)>25:out.append(x)
  if len(" ".join(out))>180:break
 return (" ".join(out) or fallback or "A software build; explore its source and documentation.")[:180]
def colors(light):
 return ("#EAF4FF","#B5D9F5","#D8EBFA","#F7FBFF","#102B4A","#315B7B","#9A6B0A","#3678A8") if light else ("#00308F","#287DB8","#06152D","#061B35","#F5FAFF","#C8E7FA","#E8C872","#A8E5FF")
def start(w,h,title,light=False):
 a,b,c,d,ink,muted,gold,line=colors(light)
 return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="100%" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}"><title>{e(title)}</title><defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient><linearGradient id="panel"><stop stop-color="{d}"/><stop offset="1" stop-color="{c}"/></linearGradient><pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="{line}" stroke-opacity=".18"/></pattern><style>
text{{font-family:Arial,Helvetica,sans-serif}}.mono{{font-family:monospace;letter-spacing:3px}}.ink{{fill:{ink}}}.muted{{fill:{muted}}}.gold{{fill:{gold}}}.panel{{fill:url(#panel);stroke:{line};stroke-opacity:.8}}
@keyframes rise{{from{{opacity:0;transform:translateY(15px)}}to{{opacity:1;transform:translateY(0)}}}}@keyframes spin{{to{{transform:rotate(360deg)}}}}@keyframes pulse{{50%{{opacity:.3;transform:scale(1.15)}}}}@keyframes drift{{50%{{transform:translateX(20px)}}}}@keyframes twinkle{{50%{{opacity:.18}}}}@keyframes scan{{to{{transform:translateY(150px);opacity:0}}}}@keyframes type{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0)}}}}
.enter{{animation:rise .7s both}}.sweep{{transform-origin:center;animation:spin 8s linear infinite}}.pulse{{transform-origin:center;animation:pulse 3s ease-in-out infinite}}.drift{{animation:drift 12s ease-in-out infinite}}.twinkle{{animation:twinkle 2.4s ease-in-out infinite}}.scan{{animation:scan 4s linear infinite}}.type{{animation:type 3.2s steps(36,end) .3s both}}
@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style></defs><rect width="{w}" height="{h}" fill="url(#sky)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'''
def t(x,y,s,size=18,cl="ink",weight=400,extra=""):
 m=re.search(r'\bclass="([^"]*)"',extra)
 if m:
  cl=" ".join(dict.fromkeys((cl+" "+m.group(1)).split()))
  extra=extra[:m.start()]+extra[m.end():]
 return f'<text x="{x}" y="{y}" class="{cl}" font-size="{size}" font-weight="{weight}" {extra}>{e(s)}</text>'
def l(x,y,s):return t(x,y,s,13,"mono gold")
def b(x,y,w,h):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" class="panel"/>'
def radar(x,y,r=100):return f'<g transform="translate({x} {y})" fill="none" stroke="#9ADFFF"><circle r="{r}"/><circle r="{r*.68}"/><circle r="{r*.35}"/><path d="M-{r+8} 0H{r+8}M0 -{r+8}V{r+8}"/><path d="M0 0L{r*.9} -{r*.4}A{r} {r} 0 0 1 {r*.9} {r*.4}Z" fill="#83DFFF" fill-opacity=".3" stroke="none" class="sweep"/><circle cx="35" cy="-26" r="4" fill="#E8C872" class="pulse"/></g>'
profile=get(f"{API}/users/{U}");repos=[];page=1
while True:
 batch=get(f"{API}/users/{U}/repos?type=owner&per_page=100&sort=updated&page={page}")
 repos += [r for r in batch if not r.get("fork") and r.get("size",0)>0 and r["name"]!=U]
 if len(batch)<100:break
 page+=1
repos.sort(key=lambda x:x.get("pushed_at") or "",reverse=True);pinned=[]
try:
 q="query($l:String!){user(login:$l){pinnedItems(first:12,types:REPOSITORY){nodes{... on Repository{name isFork}}}}}"
 pinned=[x["name"] for x in gql(q,{"l":U})["user"]["pinnedItems"]["nodes"] if x and not x.get("isFork")]
except Exception:pass
by={r["name"]:r for r in repos};chosen=[by[n] for n in pinned if n in by][:8] or repos[:8]
lang=collections.Counter()
for r in repos:
 try:lang.update(get(r["languages_url"]))
 except Exception:pass
projects=[]
for r in chosen:
 projects.append({"name":r["name"],"title":r["name"].replace("-"," ").replace("_"," ").replace(".py","").title(),"url":r["html_url"],"description":summary(md(r["name"]),r.get("description")),"language":r.get("language") or "MULTI","tech":[r.get("language") or "MULTI"],"role":"APPLICATION / SOFTWARE"})
now=datetime.datetime.now(datetime.timezone.utc);since=now-datetime.timedelta(days=365)
q="query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){followers{totalCount} contributionsCollection(from:$f,to:$t){totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"
u=gql(q,{"l":U,"f":since.isoformat().replace("+00:00","Z"),"t":now.isoformat().replace("+00:00","Z")})["user"];cc=u["contributionsCollection"];weeks=cc["contributionCalendar"]["weeks"];days=[d for w in weeks for d in w["contributionDays"]];daily={d["date"]:d["contributionCount"] for d in days}
streak=run=longest=0
for d in days:run=run+1 if d["contributionCount"] else 0;longest=max(longest,run)
cur=now.date()
if daily.get(cur.isoformat(),0)==0:cur-=datetime.timedelta(days=1)
while daily.get(cur.isoformat(),0)>0:streak+=1;cur-=datetime.timedelta(days=1)
top=[{"name":k,"bytes":v} for k,v in lang.most_common(8)]
tele={"updated_at":now.isoformat(),"total_contributions":cc["contributionCalendar"]["totalContributions"],"commits":cc["totalCommitContributions"],"pull_requests":cc["totalPullRequestContributions"],"followers":u["followers"]["totalCount"],"current_streak":streak,"longest_streak":longest,"top_languages":top,"contribution_weeks":[[{"date":d["date"],"count":d["contributionCount"]} for d in w["contributionDays"]] for w in weeks],"projects":projects,"repositories_count":len(repos)}
tele["additional_repositories"]=[{"name":r["name"],"url":r["html_url"],"description":summary(md(r["name"]),r.get("description"))} for r in repos if r["name"] not in {p["name"] for p in projects}]
def hero(light=False):
 s=start(1200,680,"Personal flight dossier",light)
 s+='<g opacity=".96"><path d="M690 320 Q850 200 1125 100" fill="none" stroke="#E8C872" stroke-width="2" stroke-dasharray="4 16" opacity=".55"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="6s" repeatCount="indefinite"/></path><g><animateMotion dur="11s" repeatCount="indefinite" path="M735 300 Q890 170 1125 95"/><g transform="rotate(58) scale(2.15)" fill="#F5FAFF" stroke="#06172F" stroke-width=".8"><path d="M0 -17 C-2 -13 -2 -7 -2 3 L-12 10 L-12 13 L-2 9 L0 17 L2 9 L12 13 L12 10 L2 3 C2 -7 2 -13 0 -17Z"/><path d="M0 -10L0 8" fill="none" stroke="#83CFF2" stroke-width="1.4"/><path d="M0 -13Q-3 -8 0 -5Q3 -8 0 -13Z" fill="#83CFF2" stroke="none"/></g></g><g><animateMotion dur="11s" begin="-3.5s" repeatCount="indefinite" path="M790 365 Q945 235 1180 160"/><g transform="rotate(58) scale(1.05)" fill="#D9F2FF" stroke="#06172F" stroke-width="1"><path d="M0 -17 C-2 -13 -2 -7 -2 3 L-12 10 L-12 13 L-2 9 L0 17 L2 9 L12 13 L12 10 L2 3 C2 -7 2 -13 0 -17Z"/><path d="M0 -10L0 8" stroke="#83CFF2" stroke-width="1.2"/></g></g><g><animateMotion dur="11s" begin="-7s" repeatCount="indefinite" path="M840 390 Q995 260 1230 185"/><g transform="rotate(58) scale(.82)" fill="#E8C872" stroke="#06172F" stroke-width="1"><path d="M0 -17 C-2 -13 -2 -7 -2 3 L-12 10 L-12 13 L-2 9 L0 17 L2 9 L12 13 L12 10 L2 3 C2 -7 2 -13 0 -17Z"/></g></g></g><g transform="translate(1065 490)" class="pulse"><animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" additive="sum" dur="35s" repeatCount="indefinite"/><circle r="48" fill="none" stroke="#E8C872" stroke-width="8"/><circle r="34" fill="none" stroke="#F5FAFF" stroke-width="8"/><circle r="20" fill="none" stroke="#83CFF2" stroke-width="8"/></g>'
 s+=l(64,62,"PERSONAL FLIGHT DOSSIER / ENGINEERING")+t(64,155,"PERSONAL FLIGHT",52,"ink",800)+t(64,215,"DOSSIER",52,"ink",800)+t(68,264,"SOFTWARE DEVELOPER / BACKEND /",16,"mono muted")+t(68,291,"SECURITY TOOLING / APPLIED AI",16,"mono muted")+t(68,340,"BREAK. LEARN. REBUILD. AIM HIGH.",22,"ink",700,'class="type ink"')+t(68,376,"DISCIPLINE. PRECISION. PURPOSE.",16,"gold",700,'class="mono gold"')
 s+=b(64,410,1072,118)+l(92,446,"FLIGHT PROFILE")+t(92,480,"Bengaluru, India",20)+t(92,510,"CSE '30 @ PES University",20)+f'<rect x="64" y="560" width="1072" height="96" rx="20" fill="{colors(light)[1]}" stroke="{colors(light)[6]}" stroke-opacity=".65"/>'+l(92,615,"NABHAH SPRISHAM DEEPTAM")+f'<rect x="790" y="575" width="320" height="66" rx="33" fill="{colors(light)[6]}"/>'+t(950,617,"ENTER THE HANGAR  ↘",18,"",800,'fill="#09264A" text-anchor="middle"')+"</svg>"
 return s
def briefing(light=False):
 return start(1200,590,"01 Mission briefing",light)+l(64,62,"01 / MISSION BRIEFING")+t(64,130,"DISCIPLINE. PRECISION. PURPOSE.",42,"ink",800)+b(64,190,680,300)+l(96,238,"THE BRIEF")+t(96,292,"Build in public. Learn by shipping.",25)+t(96,342,"Backend systems, thoughtful frontends,",19,"muted")+t(96,376,"security tooling and applied AI.",19,"muted")+t(96,438,"PROTOTYPE / TEST / ITERATE / DOCUMENT",13,"gold",700,'class="mono gold"')+b(780,190,356,300)+radar(958,325,112)+t(958,458,"ADAPTABILITY",13,"gold",700,'text-anchor="middle"')+t(958,482,"TEAMWORK · RESPONSIBILITY",12,"muted",400,'text-anchor="middle"')+l(64,550,"BUILD WITH CLARITY / OWN THE OUTCOME")+"</svg>"
def arsenal(light=False):
 s=start(1200,760,"02 Technical arsenal",light)+l(64,60,"02 / FLIGHT SYSTEMS")+t(64,122,"TECHNICAL ARSENAL",44,"ink",800)
 groups=[("LANGUAGES",["Python","C","SQL","HTML5","JavaScript"]),("SECURITY",["OpenSSL","Keycloak","Let's Encrypt","nginx"]),("TOOLS",["Git","Docker","pytest","Linux","Bash","FastAPI","GitHub"]),("AI / ML",["LangGraph","Ollama"])]
 pos=[(64,170,520),(616,170,520),(64,445,520),(616,445,520)]
 for gi,(name,items) in enumerate(groups):
  x,y,w=pos[gi];s+=b(x,y,w,240)+l(x+24,y+38,name);cols=4 if gi==2 else (3 if len(items)>4 else 2)
  for i,item in enumerate(items):
   xx=x+22+(i%cols)*((w-54)/cols);yy=y+70+(i//cols)*75;delay=(gi*5+i)*.1
   s+=f'<g class="enter" style="animation-delay:{delay:.2f}s">{b(xx,yy,(w-70)/cols,58)}<g transform="translate({xx+18} {yy+29}) rotate(90) scale(.9)" fill="#78E3B0"><path d="M0 -11 C-2 -8 -2 -3 -2 2 L-8 6 L-8 8 L-2 6 L0 11 L2 6 L8 8 L8 6 L2 2 C2 -3 2 -8 0 -11Z"/></g>'+t(xx+32,yy+36,item,15,"ink",700)+f'<circle cx="{xx+(w-70)/cols-14}" cy="{yy+29}" r="8" fill="none" stroke="#E8C872" stroke-width="2" stroke-dasharray="50" stroke-dashoffset="50"><animate attributeName="stroke-dashoffset" from="50" to="8" dur=".9s" begin="{delay:.2f}s" fill="freeze"/></circle></g>'
  s+=f'<g transform="translate({x+w-28} {y+28}) rotate(90) scale(1.15)" fill="#78E3B0"><path d="M0 -11 C-2 -8 -2 -3 -2 2 L-8 6 L-8 8 L-2 6 L0 11 L2 6 L8 8 L8 6 L2 2 C2 -3 2 -8 0 -11Z"/></g>'
 return s+t(600,735,"KNOWN STACK ONLY / NO INFERRED PROFICIENCY SCORES",12,"gold",700,'class="mono gold" text-anchor="middle"')+"</svg>"
def project_svg(pr,i,light=False):
 p=colors(light);s=start(600,260,pr["title"],light)+b(8,8,584,244)+f'<path d="M26 70V26H70M530 26H574V70M26 190V234H70M530 234H574V190" fill="none" stroke="{p[6]}" stroke-width="2.5" class="pulse"/>'
 s+=l(34,48,f'{i:02d} / {pr["role"]}')+t(34,98,pr["title"][:34],26,"ink",800)
 words=pr["description"].split();lines=[];line=""
 for word in words:
  if len(line)+len(word)+1>64 and line:lines.append(line);line=word
  else:line=(line+" "+word).strip()
 if line:lines.append(line)
 for j,line in enumerate(lines[:2]):s+=t(34,137+j*24,line,15,"muted")
 s+=t(34,211," / ".join(pr["tech"]).upper(),12,"gold",700,'class="mono gold"')+'<path d="M500 206h35m-10 -10l10 10l-10 10" fill="none" stroke="'+p[6]+'" stroke-width="2.5"><animateTransform attributeName="transform" type="translate" values="0 0;7 0;0 0" dur="1.5s" repeatCount="indefinite"/></path><path d="M12 24H588" stroke="#BCEBFF" class="scan"/>'
 return s+"</svg>"
def flightlog(light=False):
 return start(1200,520,"04 GitHub flight log",light)+l(64,60,"04 / FLIGHT RECORD")+t(64,122,"GITHUB FLIGHT LOG",44,"ink",800)+b(64,160,500,290)+radar(315,302,112)+b(610,160,526,128)+l(650,205,"CODE & REPOSITORIES")+t(650,250,"OPEN THE HANGAR  ↗",19,"gold",700)+b(610,322,526,128)+l(650,366,"CONTRIBUTION RECORD")+t(650,411,"VIEW FLIGHT TELEMETRY  ↗",19,"gold",700)+l(64,488,"ALTITUDE / HEADING / POSITION — VISUAL INSTRUMENTATION")+'<g transform="translate(1080 480)"><circle r="25" fill="none" stroke="#E8C872" stroke-width="2"/><path d="M0 -19V19M-19 0H19" stroke="#9ADFFF"/><path d="M0 -17L7 7L0 3L-7 7Z" fill="#E8C872"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/></path></g>'+"</svg>"
def telemetry_svg(light=False):
 s=start(1200,740,"Live flight telemetry",light)+l(64,60,"05 / LIVE FLIGHT TELEMETRY")+t(64,120,"LIVE FLIGHT TELEMETRY",44,"ink",800)+t(1108,430,"LIVE API / UPDATED "+now.strftime("%d %b %Y · %H:%M UTC"),11,"muted",400,'text-anchor="end" class="mono muted"')+f'<circle cx="1090" cy="90" r="28" fill="none" stroke="#E8C872" stroke-width="4" stroke-dasharray="176" stroke-dashoffset="176"><animate attributeName="stroke-dashoffset" from="176" to="{176*(1-min(streak,365)/365):.1f}" dur="1.8s" fill="freeze"/></circle>'
 vals=[("PUBLIC CONTRIBUTIONS",tele["total_contributions"]),("CURRENT STREAK",streak),("LONGEST STREAK",longest),("COMMITS",tele["commits"]),("PULL REQUESTS",tele["pull_requests"]),("FOLLOWERS",tele["followers"])]
 for i,(name,val) in enumerate(vals):
  x=64+(i%3)*366;y=150+(i//3)*112;s+=b(x,y,338,92)+l(x+20,y+31,name)+t(x+20,y+73,f"{val:,}",30,"ink",800)
 s+=b(64,390,1072,250)+l(92,430,"CONTRIBUTION ACTIVITY / LAST 52 WEEKS")
 for wi,week in enumerate(weeks[-52:]):
  for di,day in enumerate(week["contributionDays"]):
   c=day["contributionCount"];op=.14 if not c else min(.95,.28+c*.12);x=96+wi*19;y=458+di*22
   s+=f'<rect x="{x}" y="{y}" width="13" height="13" rx="3" fill="#79D5F4" opacity="{op:.2f}"><animate attributeName="opacity" values="{op:.2f};{min(1,op+.15):.2f};{op:.2f}" dur="4s" begin="{wi%10*.1:.1f}s" repeatCount="indefinite"/></rect>'
 s+=l(64,686,"TOP LANGUAGES / REPOSITORY BYTE COUNTS")
 for i,item in enumerate(top[:6]):
  x=64+i*180;w=140*item["bytes"]/max([z["bytes"] for z in top] or [1]);s+=t(x,716,item["name"],13,"ink",700)+f'<rect x="{x}" y="725" width="140" height="7" rx="3" fill="#153B61" opacity=".6"/><rect x="{x}" y="725" width="{w:.1f}" height="7" rx="3" fill="#E8C872"><animate attributeName="width" from="0" to="{w:.1f}" dur="1.2s" fill="freeze"/></rect>'
 return s+"</svg>"
def contact_card(title,url,light=False):
 p=colors(light);ink=p[4];gold=p[6];line=p[7]
 s=start(760,164,title+" contact card",light)
 s+=f'<rect x="5" y="5" width="750" height="154" rx="27" fill="#06152D" fill-opacity=".94" stroke="{line}" stroke-width="2"/>'
 s+=f'<path d="M28 26H732" stroke="{line}" stroke-opacity=".22"/><path d="M28 138H732" stroke="{line}" stroke-opacity=".18"/>'
 s+=f'<circle cx="100" cy="82" r="52" fill="none" stroke="{gold}" stroke-width="2" stroke-opacity=".75"/><circle cx="100" cy="82" r="39" fill="{line}" fill-opacity=".12" stroke="{line}" stroke-opacity=".55"/>'
 if title=="GITHUB":
  s+=f'<g transform="translate(100 82)" fill="{ink}"><circle r="25"/><path d="M-19 -14L-24 -29L-8 -23L8 -23L24 -29L19 -14" fill="{ink}"/><path d="M-12 18Q-20 25 -16 34Q-6 37 -5 26L-5 18M12 18Q20 25 16 34Q6 37 5 26L5 18" fill="{ink}"/><path d="M-11 -3Q-11 -14 0 -14Q11 -14 11 -3V10Q11 17 0 17Q-11 17 -11 10Z" fill="#06152D"/><circle cx="-5" cy="-4" r="2.3" fill="{ink}"/><circle cx="5" cy="-4" r="2.3" fill="{ink}"/></g>'
  sub="SOURCE CODE  /  PROJECTS  /  OPEN BUILDS"
 else:
  s+=f'<rect x="70" y="52" width="60" height="60" rx="9" fill="{line}"/><text x="100" y="99" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="42" font-weight="800" fill="#06152D">in</text>'
  sub="PROFESSIONAL NETWORK  /  CONNECT &amp; COLLABORATE"
 s+=t(190,78,title,30,"ink",800,'letter-spacing="5"')
 s+=f'<text x="192" y="111" fill="{p[5]}" font-family="monospace" font-size="12" letter-spacing="2">{sub}</text>'
 s+=f'<circle cx="690" cy="82" r="25" fill="{gold}" fill-opacity=".14" stroke="{gold}" stroke-opacity=".7"/><path d="M678 82H700M691 73L700 82L691 91" fill="none" stroke="{gold}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
 return s+"</svg>"
def contact_footer(light=False):
 p=colors(light)
 s=start(1200,116,"Air Force inspired closing motto and profile disclaimer",light)
 s+=f'<rect x="4" y="4" width="1192" height="108" rx="22" fill="#06152D" fill-opacity=".94" stroke="{p[7]}" stroke-width="2"/>'
 s+=f'<path d="M34 28H1166" stroke="{p[7]}" stroke-opacity=".4"/>'
 s+=t(52,67,"NABHAH SPRISHAM DEEPTAM",18,"gold",700,'letter-spacing="4"')
 s+=t(52,91,"AVIATION INSPIRED  /  NOT AN OFFICIAL INDIAN AIR FORCE ACCOUNT",11,"muted",600,'letter-spacing="1.5"')
 s+=f'<path d="M1105 56L1135 56M1124 45L1135 56L1124 67" fill="none" stroke="{p[6]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
 return s+"</svg>"

for light,folder in [(False,A),(True,L)]:
 for name,fn in [("hero",hero),("briefing",briefing),("arsenal",arsenal),("flightlog",flightlog),("telemetry",telemetry_svg)]:
  put(folder/(name+".svg"),fn(light))
 put(folder/"hangar.svg",start(1200,220,"03 The hangar",light)+l(64,65,"03 / ENGINEERING HANGAR")+t(64,135,"THE HANGAR",48,"ink",800)+t(66,178,"NUMBERED BUILDS / README SUMMARIES / SELECTED PUBLIC WORK",14,"mono muted")+"</svg>")
 put(folder/"contact-github.svg",contact_card("GITHUB","https://github.com/"+U,light))
 put(folder/"contact-linkedin.svg",contact_card("LINKEDIN","https://www.linkedin.com/in/sai-hiren-075669451",light))
 put(folder/"contact-footer.svg",contact_footer(light))
 for i,pr in enumerate(projects,1):
  slug=re.sub("[^a-z0-9]+","-",pr["name"].lower()).strip("-")
  put(folder/f"project-{slug}.svg",project_svg(pr,i,light));pr["asset"]=f"project-{slug}.svg"
 put(folder/"nav-briefing.svg",start(210,54,"BRIEFING",light)+b(2,2,206,50)+t(105,34,"BRIEFING",13,"gold",700,'text-anchor="middle" class="mono gold"')+"</svg>")
 put(folder/"nav-arsenal.svg",start(210,54,"ARSENAL",light)+b(2,2,206,50)+t(105,34,"ARSENAL",13,"gold",700,'text-anchor="middle" class="mono gold"')+"</svg>")
 put(folder/"nav-hangar.svg",start(210,54,"HANGAR",light)+b(2,2,206,50)+t(105,34,"HANGAR",13,"gold",700,'text-anchor="middle" class="mono gold"')+"</svg>")
 put(folder/"nav-flightlog.svg",start(210,54,"FLIGHT LOG",light)+b(2,2,206,50)+t(105,34,"FLIGHT LOG",13,"gold",700,'text-anchor="middle" class="mono gold"')+"</svg>")
 put(folder/"nav-contact.svg",start(210,54,"CONTACT",light)+b(2,2,206,50)+t(105,34,"CONTACT",13,"gold",700,'text-anchor="middle" class="mono gold"')+"</svg>")
for folder in (A,L):
 for name in ["hangar.svg","nav-briefing.svg","nav-arsenal.svg","nav-hangar.svg","nav-flightlog.svg","nav-contact.svg"]:
  path=folder/name
  content=path.read_text(encoding="utf-8")
  if "<animate" not in content:
   content=content.replace("</svg>", '<circle cx="188" cy="27" r="4" fill="#E8C872"><animate attributeName="opacity" values="1;.2;1" dur="1.7s" repeatCount="indefinite"/></circle></svg>')
   put(path,content)
divider=start(1200,92,"Runway divider")+'<path d="M20 58H1180" stroke="#D5EDFF" stroke-opacity=".4" stroke-width="2"/><path d="M20 58H1180" stroke="#E8C872" stroke-width="4" stroke-dasharray="22 26"><animate attributeName="stroke-dashoffset" from="0" to="-96" dur="3s" repeatCount="indefinite"/></path><g><animateMotion dur="6s" repeatCount="indefinite" path="M -90 45 C 260 34 850 34 1290 45"/><g transform="rotate(90) scale(1.65)" fill="#F5FAFF" stroke="#06152D" stroke-width=".8"><path d="M0 -17 C-2 -13 -2 -7 -2 3 L-12 10 L-12 13 L-2 9 L0 17 L2 9 L12 13 L12 10 L2 3 C2 -7 2 -13 0 -17Z"/><path d="M0 -10L0 8" fill="none" stroke="#83CFF2" stroke-width="1.2"/><path d="M0 -13Q-3 -8 0 -5Q3 -8 0 -13Z" fill="#83CFF2" stroke="none"/></g></g><path d="M20 72H1180" stroke="#A8E5FF" stroke-opacity=".28" stroke-width="1"/></svg>'
put(A/"runway.svg",divider);put(L/"runway.svg",divider.replace("#00308F","#EAF4FF"))
tele["projects"]=projects;put(D/"telemetry.json",json.dumps(tele,indent=2))
print(f"Generated {len(repos)} non-empty repositories, {len(projects)} project cards, telemetry.")

# Refresh profile visuals and cockpit telemetry on this workflow dispatch.
