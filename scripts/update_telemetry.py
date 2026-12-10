import os, json, urllib.request, datetime, html, collections, pathlib
USER = "AIRFORCE-SUBH-PANDEY"
TOKEN = os.environ["GITHUB_TOKEN"]
API = "https://api.github.com"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
def get(url):
    req=urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as res: return json.load(res)
profile=get(f"{API}/users/{USER}")
repos=[]
page=1
while True:
    batch=get(f"{API}/users/{USER}/repos?type=owner&per_page=100&page={page}")
    if not batch: break
    repos.extend([r for r in batch if not r.get("fork")])
    if len(batch)<100: break
    page+=1
languages=collections.Counter()
for r in repos:
    if r.get("language"): languages[r["language"]]+=1
    try:
        for lang, size in get(r["languages_url"]).items(): languages[lang]+=size
    except Exception: pass
now=datetime.datetime.now(datetime.timezone.utc)
start=now-datetime.timedelta(days=365)
query={"query":"query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}","variables":{"login":USER,"from":start.isoformat().replace("+00:00","Z"),"to":now.isoformat().replace("+00:00","Z")}}
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps(query).encode(),headers={**HEADERS,"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as res: data=json.load(res)
if data.get("errors"): raise RuntimeError(data["errors"])
cc=data["data"]["user"]["contributionsCollection"]
calendar=cc["contributionCalendar"]
days=[d for w in calendar["weeks"] for d in w["contributionDays"]]
weeks=[]
for i in range(0,len(days),7): weeks.append(sum(x["contributionCount"] for x in days[i:i+7]))
top=languages.most_common(5)
maxv=max(weeks or [1])
bars=[]
for i,v in enumerate(weeks):
    h=12+88*v/maxv
    x=90+i* (1020/max(1,len(weeks)-1))
    bars.append(f'<rect x="{x:.1f}" y="{430-h:.1f}" width="9" height="{h:.1f}" rx="3" fill="#78d8f2" opacity="{0.35+0.65*v/maxv:.2f}"/>')
lang_text=" · ".join(f"{html.escape(k)} ({v:,})" for k,v in top) or "No language data yet"
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="850" viewBox="0 0 1200 850"><defs><linearGradient id="b" x2="1" y2="1"><stop stop-color="#073c78"/><stop offset=".55" stop-color="#0872bd"/><stop offset="1" stop-color="#06172d"/></linearGradient><pattern id="g" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M34 0H0V34" fill="none" stroke="#d8f3ff" stroke-opacity=".12"/></pattern></defs><rect width="1200" height="850" fill="url(#b)"/><rect width="1200" height="850" fill="url(#g)"/><text x="64" y="62" fill="#f5d995" font-family="monospace" font-size="15" letter-spacing="5">05 / LIVE FLIGHT TELEMETRY</text><text x="64" y="130" fill="#fff" font-family="Arial" font-size="48" font-weight="800">LIVE FLIGHT TELEMETRY</text><text x="66" y="168" fill="#c7eaff" font-family="monospace" font-size="15" letter-spacing="3">PUBLIC GITHUB API / UPDATED {now.strftime("%Y-%m-%d %H:%M UTC")}</text><rect x="64" y="215" width="1072" height="180" rx="20" fill="#061b31" stroke="#a9e5ff"/><text x="100" y="262" fill="#f5d995" font-family="monospace" font-size="14" letter-spacing="3">MISSION METRICS / LAST 12 MONTHS</text><g fill="#fff" font-family="Arial" font-size="48" font-weight="bold"><text x="100" y="330">{cc["totalCommitContributions"]:,}</text><text x="410" y="330">{cc["totalPullRequestContributions"]:,}</text><text x="720" y="330">{profile.get("followers",0):,}</text><text x="980" y="330">{len(repos):,}</text></g><g fill="#c7eaff" font-family="monospace" font-size="13"><text x="100" y="365">COMMITS</text><text x="410" y="365">PULL REQUESTS</text><text x="720" y="365">FOLLOWERS</text><text x="980" y="365">PUBLIC REPOS</text></g><rect x="64" y="430" width="1072" height="185" rx="18" fill="#061b31" stroke="#9edfff"/><text x="94" y="465" fill="#f5d995" font-family="monospace" font-size="14" letter-spacing="3">CONTRIBUTION TEMPO / WEEKLY</text><path d="M90 560H1110" stroke="#b9eaff" stroke-opacity=".4"/>{''.join(bars)}<rect x="64" y="645" width="1072" height="130" rx="18" fill="#061b31" stroke="#9edfff"/><text x="94" y="685" fill="#f5d995" font-family="monospace" font-size="14" letter-spacing="3">TOP LANGUAGES / BY REPOSITORY BYTES</text><text x="94" y="735" fill="#eaf8ff" font-family="Arial" font-size="21">{lang_text}</text><text x="64" y="820" fill="#f5d995" font-family="monospace" font-size="13" letter-spacing="3">DATA SOURCE / GITHUB API · REFRESH / DAILY</text></svg>'''
pathlib.Path("assets").mkdir(exist_ok=True)
pathlib.Path("assets/airforce-06-telemetry.svg").write_text(svg,encoding="utf-8")
print(f"Generated telemetry: {len(repos)} repositories, {cc['totalCommitContributions']} commits, {cc['totalPullRequestContributions']} PR contributions, {profile.get('followers',0)} followers")
