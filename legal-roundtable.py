#!/usr/bin/env python3
"""Legal Roundtable: local metadata validation and report planning, not legal advice."""
import argparse
from datetime import date
import hashlib
import base64
import json
from pathlib import Path
import re
import os
import ntpath
import stat
import sys
from urllib.parse import urlsplit, parse_qsl

ROOT = Path(__file__).resolve().parent
MAX_INPUT = 1024 * 1024
ID = re.compile(r"[a-z][a-z0-9_-]{0,63}")
METRICS = ("input_tokens", "output_tokens", "total_tokens")
PURPOSES = {"research", "article", "magazine", "contract", "litigation", "defense", "document", "comparative"}
KINDS = {"legislation", "regulation", "case", "treaty", "secondary"}
ALLOWED_DATA = {"synthetic", "public_sanitized"}
CALENDARS = {"Gregorian", "Solar Hijri", "Islamic Hijri", "Hebrew", "Japanese era"}
SENSITIVE = {".git",".ssh",".aws",".azure",".kube",".codex",".claude",".gemini",".cursor",".grok",".config","credentials","secrets","auth.json","credentials.json","credentials.yml","secrets.json","secrets.yml","id_rsa","id_ed25519"}



class Invalid(ValueError):
    pass


def require(condition):
    if not condition:
        raise Invalid("Invalid input")


def keys(obj, allowed, required=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(allowed))


def text(value, n=2000):
    return isinstance(value, str) and 0 < len(value.strip()) <= n and not any(ord(c)<32 and c not in "\n\t\r" for c in value)


def identifier(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def iso(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def unique(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result)
        result[k]=v
    return result


def nonfinite(_):
    raise Invalid("Invalid constant")


def load_bytes(data):
    require(len(data)<=MAX_INPUT)
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)


def unsafe_link(path):
    try:
        info=path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400))


def lexical_path(value):
    """Check spelling before any caller-controlled filesystem inspection."""
    raw=os.fspath(value)
    require(isinstance(raw,str) and bool(raw) and not any(ord(c)<32 for c in raw))
    logical=raw.replace(chr(92),"/")
    require(not logical.startswith("//"))
    drive,tail=ntpath.splitdrive(raw)
    if drive:
        require(os.name=="nt" and re.fullmatch(r"[A-Za-z]:",drive) and tail.startswith(("/",chr(92))))
    else:
        require(":" not in raw)
    if os.name!="nt":
        require(chr(92) not in raw)
    components=logical[2:].split("/") if drive else logical.split("/")
    for part in components:
        folded=part.casefold()
        require(part!=".." and folded not in SENSITIVE and not folded.startswith(".env")
                and not folded.endswith((".pem",".key",".p12",".pfx")) and ":" not in part)
        if os.name=="nt" and part:
            require(not part.endswith((" ",".")) and not re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?",folded))
    return Path(raw)


def checked_path(value):
    path=lexical_path(value)
    absolute=lexical_path(str(path.absolute()))
    for p in reversed([absolute,*absolute.parents]):
        require(not unsafe_link(p))
    return path


def read_json(path=None, optional=False):
    if path:
        path=checked_path(path)
        require(path.suffix.lower()==".json" and path.is_file())
        with path.open("rb") as f:
            data=f.read(MAX_INPUT+1)
    elif optional and sys.stdin.isatty():
        return {}
    else:
        data=sys.stdin.buffer.read(MAX_INPUT+1)
        if optional and not data.strip():
            return {}
    return load_bytes(data)


def load_catalog():
    data=load_bytes((ROOT/"legal_roundtable/roles.json").read_bytes())
    require(isinstance(data,list) and bool(data))
    require(len({r["id"] for r in data})==len(data))
    for r in data:
        keys(r,("id","name","team","remit"),("id","name","team","remit"))
        require(identifier(r["id"]) and r["id"].startswith("legal_") and all(text(r[k]) for k in ("name","team","remit")))
    return data


ROLES=load_catalog()
ROLE_IDS=[r["id"] for r in ROLES]


def load_registry(path=None):
    data=read_json(path) if path else load_bytes((ROOT/"legal_roundtable/registry.json").read_bytes())
    require(isinstance(data,dict) and 1<=len(data)<=100)
    for name,p in data.items():
        require(identifier(name))
        keys(p,("label","calendar","hierarchy","sources","synthetic"),("label","calendar","hierarchy","sources","synthetic"))
        require(type(p["synthetic"]) is bool and p["calendar"] in CALENDARS)
        require(all(text(p[k],1000) for k in ("label","calendar","hierarchy")) and isinstance(p["sources"],list) and 1<=len(p["sources"])<=100)
        seen=set()
        for s in p["sources"]:
            keys(s,("id","host","kind","primary"),("id","host","kind","primary"))
            require(identifier(s["id"]) and s["id"] not in seen and isinstance(s["host"],str) and
                re.fullmatch(r"[a-z0-9.-]+\.[a-z]+",s["host"]) is not None and isinstance(s["kind"],list)
                and bool(s["kind"]) and all(k in KINDS for k in s["kind"]) and type(s["primary"]) is bool)
            seen.add(s["id"])
    return data


def plan(policy=None):
    if policy is None:
        policy={}
    keys(policy,("only","disable","max_participants","max_words","challenge_rounds"))
    def role_list(k, default):
        v=policy.get(k,default)
        require(isinstance(v,list) and len(v)<=len(ROLE_IDS) and all(r in ROLE_IDS for r in v) and len(set(v))==len(v))
        return v
    only=role_list("only",ROLE_IDS)
    disabled=set(role_list("disable",[]))
    enabled=[r for r in only if r not in disabled]
    def integer(k,default,lo,hi):
        v=policy.get(k,default)
        require(type(v) is int and lo<=v<=hi)
        return v
    cap=integer("max_participants",len(ROLE_IDS),0,len(ROLE_IDS))
    words=integer("max_words",120,25,1000)
    rounds=integer("challenge_rounds",0,0,2)
    planned=enabled[:cap]
    return {"execution":"not_attempted","availability":"unknown","policy":{"only":only,"disable":sorted(disabled),"max_participants":cap,"max_words":words,"challenge_rounds":rounds},
        "counts":{"total":len(ROLE_IDS),"enabled":len(enabled),"planned":len(planned),"recorded":0,"disabled":len(ROLE_IDS)-len(enabled),"budget_deferred":len(enabled)-len(planned)},
        "planned_order":planned,"roster":[{"id":r["id"],"team":r["team"],"name":r["name"],"state":"planned" if r["id"] in planned else "budget_deferred" if r["id"] in enabled else "disabled"} for r in ROLES],
        "budget":{"max_specialist_calls":len(planned)*(1+rounds),"max_words_per_opinion":words,"challenge_rounds":rounds},
        "note":"Planning only; no model, network, provider, dispatch, response or vote. Explicit owner budget approval and verified host availability required before a real council."}


SCOPE_FIELDS=("jurisdiction","forum","governing_law","as_of","event_date","calendar","purpose","audience","issue","data_class")
SOURCE_FIELDS=("id","registry_source","kind","title","url","pinpoint","published","valid_from","valid_until","checked_on","status","review","weight","adverse","excerpt")
CLAIM_FIELDS=("id","kind","text","citations")


def url_matches(value,host):
    if not text(value,1000):
        return False
    try:
        u=urlsplit(value)
        return (u.scheme=="https" and u.hostname in (host,"www."+host) and u.username is None and u.password is None
                and u.port in (None,443) and not any(k.lower() in ("token","key","password","secret","api_key","access_token") for k,_ in parse_qsl(u.query)))
    except ValueError:
        return False


def assess(doc,registry):
    keys(doc,("scope","policy","sources","claims","responses","draft"))
    scope=doc.get("scope",{})
    keys(scope,(*SCOPE_FIELDS,"event_original","as_of_original","facts","assumptions"))
    issues=[]
    # Deny private or unspecified data before reading or echoing report content.
    if scope.get("data_class") not in ALLOWED_DATA:
        return {"status":"HOLD","issues":["DATA_SCOPE_NOT_APPROVED"],"lawyer_review_required":True,"authenticity_verified":False,"redacted":True}
    for k in SCOPE_FIELDS:
        if not text(scope.get(k),1000):
            issues.append("SCOPE_REQUIRED:"+k)
    profile=registry.get(scope.get("jurisdiction")) if isinstance(scope.get("jurisdiction"),str) else None
    if profile is None:
        issues.append("JURISDICTION_UNKNOWN")
    if scope.get("purpose") not in PURPOSES:
        issues.append("PURPOSE_UNKNOWN")
    if profile and profile["synthetic"] != (scope.get("data_class")=="synthetic"):
        issues.append("SYNTHETIC_SCOPE_MISMATCH")
    as_of,event=iso(scope.get("as_of")),iso(scope.get("event_date"))
    if not as_of or not event or as_of>date.today():
        issues.append("DATE_OR_CALENDAR_UNVERIFIED")
    if event and as_of and event>as_of:
        issues.append("EVENT_AFTER_AS_OF")
    calendar=scope.get("calendar")
    if calendar not in CALENDARS or (profile and calendar not in ("Gregorian",profile["calendar"])):
        issues.append("CALENDAR_UNSUPPORTED_OR_MISMATCH")
    if calendar!="Gregorian" and not all(text(scope.get(k),100) for k in ("event_original","as_of_original")):
        issues.append("LOCAL_CALENDAR_ORIGINAL_REQUIRED")
    for field in ("facts","assumptions"):
        if field in scope:
            require(isinstance(scope[field],list) and len(scope[field])<=50 and all(text(v,1000) for v in scope[field]))
    refs={s["id"]:s for s in profile["sources"]} if profile else {}
    sources=doc.get("sources",[])
    claims=doc.get("claims",[])
    require(isinstance(sources,list) and len(sources)<=100 and isinstance(claims,list) and len(claims)<=100)
    source_map={}
    for s in sources:
        keys(s,SOURCE_FIELDS,("id",))
        sid=s["id"]
        require(identifier(sid) and sid not in source_map)
        ref=refs.get(s.get("registry_source")) if isinstance(s.get("registry_source"),str) else None
        kind=s.get("kind")
        official=bool(ref and kind in ref["kind"] and url_matches(s.get("url"),ref["host"]))
        if not official:
            issues.append("SOURCE_NOT_IN_REGISTRY:"+sid)
        if any(not text(s.get(k),2000) for k in ("title","pinpoint","excerpt")):
            issues.append("CITATION_INCOMPLETE:"+sid)
        if s.get("review")!="human_asserted":
            issues.append("CITATION_UNVERIFIED:"+sid)
        if s.get("status")!="applicable_asserted":
            issues.append("AUTHORITY_STATUS_UNKNOWN_OR_ADVERSE:"+sid)
        published,start,checked=iso(s.get("published")),iso(s.get("valid_from")),iso(s.get("checked_on"))
        if "valid_until" not in s:
            issues.append("VALID_UNTIL_UNKNOWN:"+sid)
        end=iso(s.get("valid_until")) if s.get("valid_until") is not None else None
        if (not all((published,start,checked,as_of,event)) or
            (s.get("valid_until") is not None and not end) or
            (as_of and (published and published>as_of or start and start>as_of or end and end<as_of or checked and checked<as_of)) or
            (event and (start and start>event or end and end<event)) or
            checked and checked>date.today() or published and checked and checked<published or start and end and start>end):
            issues.append("AUTHORITY_TIME_MISMATCH:"+sid)
        if kind=="case":
            if s.get("adverse")!="checked_none_reported":
                issues.append("ADVERSE_TREATMENT_UNKNOWN_OR_PRESENT:"+sid)
            if s.get("weight") not in ("binding_asserted","persuasive_asserted"):
                issues.append("COURT_WEIGHT_UNKNOWN:"+sid)
        elif s.get("adverse")!="not_applicable" or s.get("weight")!="not_applicable":
            issues.append("ADVERSE_OR_WEIGHT_UNRESOLVED:"+sid)
        source_map[sid]=(s,bool(official and ref["primary"] and kind!="secondary"))
    if not claims:
        issues.append("NO_CLAIMS")
    seen=set()
    for c in claims:
        keys(c,CLAIM_FIELDS,("id","kind","text","citations"))
        cid=c["id"]
        require(identifier(cid) and cid not in seen and c["kind"] in ("legal","factual","academic") and text(c["text"],2000))
        seen.add(cid)
        citations=c["citations"]
        require(isinstance(citations,list) and len(citations)<=30)
        primary=False; supporting=False; cited=set()
        for ref in citations:
            keys(ref,("source","relation"),("source","relation"))
            sid,relation=ref["source"],ref["relation"]
            require(identifier(sid) and relation in ("supports","contradicts","context"))
            if (sid,relation) in cited:
                issues.append("DUPLICATE_CITATION:"+cid)
            cited.add((sid,relation))
            if relation=="contradicts":
                issues.append("CONTRADICTION_REQUIRES_REVIEW:"+cid)
            if sid not in source_map:
                issues.append("CITATION_MISSING_SOURCE:"+cid)
            elif relation=="supports":
                supporting=True
                primary=primary or source_map[sid][1]
        if not supporting:
            issues.append("NO_SUPPORT:"+cid)
        if c["kind"]=="legal" and not primary:
            issues.append("PRIMARY_REQUIRED:"+cid)
    draft=doc.get("draft",{})
    keys(draft,("status","text"))
    if draft.get("status")!="draft" or not text(draft.get("text"),16000):
        issues.append("DRAFT_REVIEW_REQUIRED")
    return {"status":"HOLD" if issues else "REVIEW_REQUIRED","issues":sorted(set(issues)),
            "lawyer_review_required":True,"authenticity_verified":False,"redacted":False,
            "note":"Metadata consistency only. No source fetched or legal conclusion verified. Qualified local lawyer must verify authority, applicability, adverse treatment, claims and draft; no final advice, filing, contact or publication."}


def recorded(doc,roster):
    rows=doc.get("responses",[])
    require(isinstance(rows,list) and len(rows)<=len(ROLE_IDS)*3+1)
    selected=set(roster["planned_order"])
    rounds=roster["policy"]["challenge_rounds"]
    seen=set(); result=[]
    for r in rows:
        keys(r,("role","stage","status","text","usage"),("role","stage","status"))
        role,stage,status=r["role"],r["stage"],r["status"]
        require(role in selected and stage in ["independent"]+[f"challenge-{i}" for i in range(1,rounds+1)] and (role,stage) not in seen and status in ("received","failed"))
        seen.add((role,stage))
        require("text" not in r or text(r["text"],2000))
        require(status!="received" or text(r.get("text"),2000))
        usage=r.get("usage",{})
        keys(usage,METRICS)
        require(all(type(v) is int and 0<=v<=10**12 for v in usage.values()))
        if "total_tokens" in usage:
            subtotal=sum(usage.get(k,0) for k in ("input_tokens","output_tokens"))
            require(usage["total_tokens"]>=subtotal)
            if all(k in usage for k in METRICS):
                require(usage["total_tokens"]==subtotal)
        result.append({**r,"usage":usage})
    received={(r["role"],r["stage"]) for r in result if r["status"]=="received"}
    for r in result:
        if r["stage"]!="independent":
            require((r["role"],"independent") in received)
            require(all((r["role"],f"challenge-{n}") in received for n in range(1,int(r["stage"][-1]))))
    return result


def report(doc,registry):
    assessment=assess(doc,registry)
    if assessment["redacted"]:
        return assessment
    roster=plan(doc.get("policy"))
    rows=recorded(doc,roster)
    initial=[r for r in rows if r["stage"]=="independent"]
    usage={}
    for key in METRICS:
        values=[r["usage"][key] for r in rows if key in r["usage"]]
        usage[key]={"known_subtotal":sum(values) if values else None,"known_records":len(values),
                    "all_recorded_total":sum(values) if values and len(values)==len(rows) else None}
    return {**assessment,"scope":doc["scope"],"plan":roster,"coverage":{"planned":len(roster["planned_order"]),
            "recorded":len(initial),"received":sum(r["status"]=="received" for r in initial),"failed":sum(r["status"]=="failed" for r in initial),
            "not_recorded":len(roster["planned_order"])-len(initial),
            "status":"supplied_initial_complete" if len(initial)==len(roster["planned_order"]) and len(initial)>0 and all(r["status"]=="received" for r in initial) else "incomplete"},
            "usage":usage,"sources":doc.get("sources",[]),"claims":doc.get("claims",[]),"responses":rows,"draft":doc.get("draft",{}),
            "record_provenance":"Supplied records only, not independently verified. Synthetic records are not real responses."}


def markdown(data):
    # Quote arbitrary user-provided fields as indented JSON to avoid active
    # Markdown/HTML links, images or injected headings when rendered.
    safe=lambda value:"\n".join("    "+line for line in json.dumps(value,ensure_ascii=True,indent=2).splitlines())
    lines=["# Legal Roundtable — DRAFT", "", f"Gate status: **{data['status']}**",
           "", "Qualified lawyer review required. No legal conclusion or authenticity verified."]
    for name in ("issues","scope","coverage","usage","sources","claims","responses","draft"):
        if name in data:
            lines+=["",f"## {name.capitalize()}","",safe(data[name])]
    return "\n".join(lines)+"\n"


def ui():
    template=(ROOT/"ui/workspace.html").read_text(encoding="utf-8")
    css=(ROOT/"ui/workspace.css").read_text(encoding="utf-8")
    script=(ROOT/"ui/workspace.js").read_text(encoding="utf-8")
    # Public trusted role text is serialized as JSON and never parsed as HTML.
    script=script.replace("ROLE_CATALOG",json.dumps(ROLES,ensure_ascii=True).replace("<","\\u003c"))
    hash64=lambda s:base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
    csp=f"default-src 'none'; script-src 'sha256-{hash64(script)}'; style-src 'sha256-{hash64(css)}'; connect-src 'none'; img-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
    return template.replace("{{CSP}}",csp).replace("{{CSS}}",css).replace("{{JS}}",script)


def deliver(value,path=None):
    if path is None:
        sys.stdout.write(value)
    else:
        # Explicit fresh file only, never overwrite or follow redirecting ancestors.
        path=checked_path(path)
        require(path.suffix.lower() in (".json",".md",".html") and not path.exists() and path.parent.is_dir())
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w",encoding="utf-8") as out:
            out.write(value)
        print("Created new local output; review before sharing.")


def main():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for command in ("plan","validate","report"):
        p=sub.add_parser(command)
        p.add_argument("--input",help="explicit JSON fixture; stdin by default")
        if command!="plan":
            p.add_argument("--registry",help="explicit reviewed jurisdiction registry JSON")
        if command=="report":
            p.add_argument("--format",choices=("json","markdown"),default="json")
            p.add_argument("--output")
    p=sub.add_parser("ui")
    p.add_argument("--output")
    args=parser.parse_args()
    try:
        if args.command=="ui":
            deliver(ui(),args.output)
            return 0
        value=read_json(args.input,optional=args.command=="plan")
        if args.command=="plan":
            result=plan(value)
        else:
            registry=load_registry(args.registry)
            if args.command=="validate":
                result=assess(value,registry)
                if not result["redacted"]:
                    recorded(value,plan(value.get("policy")))
            else:
                result=report(value,registry)
        content=markdown(result) if getattr(args,"format",None)=="markdown" else json.dumps(result,ensure_ascii=True,indent=2)+"\n"
        deliver(content,getattr(args,"output",None))
        return 10 if result.get("status")=="HOLD" else 0
    except (OSError,ValueError,TypeError,KeyError,RecursionError,UnicodeError):
        print("Refused: invalid/bounded input or unsafe output. No data transmitted.",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
