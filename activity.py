"""Public GitHub profile metrics. No personal access token required."""
import collections, datetime, html, json, os, pathlib, urllib.request

query = """query {
 user(login:"ORAM15"){
  contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } }
  repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){
   totalCount nodes { name languages(first:50,orderBy:{field:SIZE,direction:DESC}) { edges {size node{name}} } }
  }
 }
}"""
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query}).encode(),
    headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"], "Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError(result["errors"])
user=result["data"]["user"]
repos=user["repositories"]
assert len(repos["nodes"])==repos["totalCount"]
sizes=collections.Counter()
for repo in repos["nodes"]:
    if repo["name"].lower()=="oram15":
        continue
    for edge in repo["languages"]["edges"]:
        sizes[edge["node"]["name"]]+=edge["size"]
weeks=user["contributionsCollection"]["contributionCalendar"]["weeks"]
today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
days=[d for w in weeks for d in w["contributionDays"] if d["date"]<=today][-90:]
assert len(days)==90 and sum(sizes.values())>0
counts=[d["contributionCount"] for d in days]
run=best=0
for n in counts:
    run=run+1 if n else 0
    best=max(run,best)
s=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="335" viewBox="0 0 900 335"><rect width="900" height="335" rx="18" fill="#0C192A"/>']
def text(x,y,value,size=17,color="#D9E7F7"):
    s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>')
def bar(x,y,width,height,color):
    s.append(f'<rect x="{x}" y="{y}" width="{width:.2f}" height="{height}" rx="3" fill="{color}"/>')
a="#5CEAD3"
text(32,35,"PUBLIC ACTIVITY   /   90 DAYS",16,a)
text(754,35,days[-1]["date"],16,"#B8AEFF")
for i,(n,label) in enumerate([(sum(counts),"Contributions"),(sum(x>0 for x in counts),"Active days"),(run,"Day streak"),(best,"Best streak (days)")]):
    text(32+i*217,85,n,36,"#FFFFFF")
    text(32+i*217,110,label)
for i,n in enumerate(counts):
    h=5+round(52*(n/max(1,max(counts)))**0.5)
    bar(32+i*9.3,187-h,6.6,h,a if n else "#31455D")
text(32,225,"LANGUAGES   /   PUBLIC SOURCE BYTES",16,"#B8AEFF")
for i,(name,n) in enumerate(sizes.most_common(4)):
    x=32+i*213
    pct=n/sum(sizes.values())
    text(x,263,name,16)
    text(x+130,263,f"{pct:.1%}",16,a)
    bar(x,279,184,9,"#31455D")
    bar(x,279,184*pct,9,"#B8AEFF")
text(32,317,"Top four by size across owned public repositories, excluding forks and this profile.",14,"#A1B5C9")
pathlib.Path("assets/activity.svg").write_text("".join(s)+"</svg>\n")
