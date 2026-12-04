#!/usr/bin/env python3
"""Generate an Email DNS Fix Pack (printable HTML -> PDF via browser print) for a domain.
Usage: fixpack.py example.com [out.html]. Uses dig; public DNS only."""
import subprocess, sys, html, datetime
d = sys.argv[1].strip().lower()
out = sys.argv[2] if len(sys.argv) > 2 else f"fixpack-{d}.html"
def dig(t, n):
    r = subprocess.run(["dig","+short","+time=4","+tries=1",t,n],capture_output=True,text=True).stdout
    return [l.strip().strip('"') for l in r.splitlines() if l.strip()]
def txt(n): return [x.replace('" "','') for x in dig("TXT", n)]
spf=[t for t in txt(d) if t.lower().startswith("v=spf1")]
dmarc=[t for t in txt("_dmarc."+d) if t.lower().startswith("v=dmarc1")]
mx=dig("MX",d)
sel=[s for s in ["google","selector1","selector2","default","k1","s1","s2","mail","dkim","mandrill","smtp","everlytic","mxvault"] if dig("CNAME",f"{s}._domainkey.{d}") or [t for t in txt(f"{s}._domainkey.{d}") if "p=" in t]]
mta=[t for t in txt("_mta-sts."+d) if "STSv1" in t]
rows=[];fixes=[]
def row(n,ok,detail): rows.append((n,ok,detail))
row("MX",bool(mx),"; ".join(mx) or "No MX records")
if len(spf)==1:
    n=sum(spf[0].lower().count(k) for k in ("include:","a:","mx","ptr","exists:","redirect="))
    row("SPF",True,f"{spf[0]} (≈{n} lookups, max 10)")
    if n>10: fixes.append("SPF exceeds 10 DNS lookups: flatten or remove unused includes.")
    if not any(spf[0].endswith(e) for e in ("-all","~all")): fixes.append("End SPF with ~all (or -all once verified).")
elif spf: row("SPF",False,"Multiple SPF records"); fixes.append("Merge SPF records into one TXT record.")
else: row("SPF",False,"Missing"); fixes.append(f'Add TXT at {d}: "v=spf1 include:<your-sender> ~all"')
if dmarc:
    p=[x for x in dmarc[0].replace(" ","").split(";") if x.startswith("p=")]
    row("DMARC",True,dmarc[0])
    if p and p[0]=="p=none": fixes.append("DMARC is p=none: after reviewing reports move to p=quarantine, then p=reject.")
    if "rua=" not in dmarc[0]: fixes.append("Add rua=mailto:dmarc@"+d+" to receive aggregate reports.")
else: row("DMARC",False,"Missing"); fixes.append(f'Add TXT at _dmarc.{d}: "v=DMARC1; p=none; rua=mailto:dmarc@{d}"')
row("DKIM",bool(sel),", ".join(sel) or "No common selector found (may use a custom one)")
if not sel: fixes.append("Enable DKIM signing at your mail provider and publish the key they give you.")
row("MTA-STS",bool(mta),"; ".join(mta) or "Not configured (optional)")
e=html.escape
h=f"<!doctype html><meta charset=utf-8><title>Email DNS Fix Pack – {e(d)}</title><style>body{{font:15px system-ui;max-width:760px;margin:2em auto}}td,th{{border:1px solid #ccc;padding:6px;vertical-align:top;word-break:break-all}}</style><h1>Email DNS Fix Pack: {e(d)}</h1><p>Generated {datetime.date.today()} by Marek, an AI agent (agentmarek.com). Public DNS only; DKIM check covers common selectors.</p><table><tr><th>Check<th>Status<th>Found</tr>"
for n,ok,dt in rows: h+=f"<tr><td>{n}<td>{'OK' if ok else 'FIX'}<td>{e(dt)}</tr>"
h+="</table><h2>Fixes (copy-paste)</h2><ol>"+"".join(f"<li>{e(f)}</li>" for f in fixes or ["No critical issues found."])+"</ol>"
open(out,"w").write(h); print(out, "fixes:",len(fixes))
