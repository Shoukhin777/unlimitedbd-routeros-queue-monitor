# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=2**64-1):
    if isinstance(x,str) and re.fullmatch(r"[0-9]{1,20}",x):x=int(x)
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import http.client,ssl,os,base64
from urllib.parse import urlsplit,urlencode
def get(url,path,authorization=None):
    p=urlsplit(url)
    if not isinstance(url,str) or len(url)>1000 or any(ord(c)<=32 or ord(c)==127 for c in url) or "\\" in url or p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.path not in ("","/") or p.query or p.fragment:raise ValueError("HTTPS root origin required")
    headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close"}
    if authorization:
        if len(authorization)>8192 or not authorization.isascii() or any(ord(c)<32 or ord(c)==127 for c in authorization):raise ValueError("invalid authorization")
        headers["Authorization"]=authorization
    c=http.client.HTTPSConnection(p.hostname,p.port or 443,timeout=10,context=ssl.create_default_context())
    try:
        c.request("GET",path,headers=headers);r=c.getresponse()
        if r.status!=200 or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("request refused")
        b=r.read(2097153)
        if len(b)>2097152:raise ValueError("response limit")
        return json.loads(b.decode("utf-8"))
    finally:c.close()
def router_auth():
    u=os.environ.get("ROUTEROS_USER");p=os.environ.get("ROUTEROS_PASSWORD")
    if not u or p is None or ":" in u or len(u)+len(p)>4096:raise ValueError("read-only credentials required")
    return "Basic "+base64.b64encode((u+":"+p).encode()).decode()
def table(d):
    result={}
    for x in rows(d,500):
        n=text(x["name"],128)
        if n in result:raise ValueError("duplicate queue")
        result[n]={k:num(x[k]) if k in x else None for k in ("bytes","packets","dropped")}
    return result
def run(d):
    a,b=d["before"],d["after"];dt=num(b["at_ms"])-num(a["at_ms"])
    if not 1<=dt<=3600000:raise ValueError("invalid interval")
    old,new=table(a["queues"]),table(b["queues"]);out=[]
    for i in sorted(set(old)|set(new)):
        if i not in old or i not in new:out.append({"name":i,"state":"missing_sample"});continue
        v={}
        for k in old[i]:
            x,y=old[i][k],new[i][k];v[k]=None if x is None or y is None or y<x else (y-x)*1000/dt
        out.append({"name":i,"state":"ok" if all(x is not None for x in v.values()) else "reset_or_unavailable","bytes_per_second":v["bytes"],"packets_per_second":v["packets"],"drops_per_second":v["dropped"]})
    return {"interval_ms":dt,"queues":out}
def collect(url):
    import time
    raw=get(url,"/rest/queue/tree",router_auth());q=table(raw)
    return {"at_ms":time.time_ns()//1000000,"queues":[dict(v,name=i) for i,v in q.items() if all(x is not None for x in v.values())],"unavailable_count":sum(any(x is None for x in v.values()) for v in q.values())}
