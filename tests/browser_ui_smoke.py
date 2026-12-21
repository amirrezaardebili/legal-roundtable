"""Optional real Chrome/Chromium test of the offline synthetic planner UI."""
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
ASSERTIONS=r"""
(() => {
 const assert=(value,msg)=>{if(!value)throw Error(msg)};
 const $=id=>document.getElementById(id);
 const change=(id,value,event)=>{$(id).value=value;$(id).dispatchEvent(new Event(event,{bubbles:true}));};
 const policy=()=>JSON.parse($("policy").value);
 let result;
 try{
   const all=document.querySelectorAll("#roles input[type=checkbox]").length;
   assert(all>=30,"role inventory");assert(policy().only.length===all,"all selected");
   change("locale","fa","change");assert(document.documentElement.dir==="rtl","Persian RTL");
   assert($("title").textContent.includes("حقوقی"),"Persian title");
   change("locale","ar","change");assert(document.documentElement.dir==="rtl","Arabic RTL");
   change("locale","zh-CN","change");assert(document.documentElement.dir==="ltr","Chinese LTR");
   change("locale","hi","change");assert($("title").textContent.includes("कानूनी"),"Hindi title");
   change("locale","en","change");assert(document.documentElement.dir==="ltr","English LTR");
   change("search","legal_contract","input");
   const visible=document.querySelectorAll("#roles input").length;
   assert(visible>0&&visible<all,"search");
   $("disable").click();assert(policy().only.length===all-visible,"disable visible");
   $("enable").click();assert(policy().only.length===all,"enable visible");
   change("cap","2","input");assert(policy().max_participants===2,"budget");
   change("words","12","input");assert($("download").disabled,"invalid cap");
   change("words","120","input");assert(!$("download").disabled,"valid budget");
   assert(document.documentElement.scrollWidth<=innerWidth+1,"responsive width");
   result={ok:true,roles:all,locales:5,viewport:innerWidth};
 }catch(e){result={ok:false,error:e.message};}
 const out=document.createElement("pre");out.id="legal-smoke-result";out.textContent=JSON.stringify(result);document.body.append(out);
})();
"""


def main():
    chrome=os.environ.get("LEGAL_ROUNDTABLE_CHROME") or next((shutil.which(n) for n in ("chromium","chromium-browser","google-chrome") if shutil.which(n)),None)
    if not chrome:
        mac=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        chrome=str(mac) if mac.is_file() else None
    if not chrome:
        print("NOT VERIFIED: optional local Chrome/Chromium unavailable")
        return 3
    page=subprocess.run([sys.executable,"-B",str(ROOT/"legal-roundtable.py"),"ui"],capture_output=True,text=True,check=True,timeout=10).stdout
    digest=base64.b64encode(hashlib.sha256(ASSERTIONS.encode()).digest()).decode()
    page,count=re.subn(r"(script-src 'sha256-[^']+')",r"\1 'sha256-"+digest+"'",page,count=1)
    assert count==1
    page=page.replace("</body>","<script>"+ASSERTIONS+"</script></body>")
    with tempfile.TemporaryDirectory(prefix="legal-ui-smoke-") as tmp:
        root=Path(tmp).resolve()
        fixture=root/"fixture.html";fixture.write_text(page,encoding="utf-8")
        for width in (640,360):
            command=[chrome,"--headless","--disable-background-networking","--disable-sync","--no-first-run","--no-default-browser-check","--user-data-dir="+str(root/str(width)),"--window-size="+str(width)+",900","--virtual-time-budget=4000","--dump-dom",fixture.as_uri()]
            result=subprocess.run(command,capture_output=True,text=True,check=True,timeout=30)
            match=re.search(r'<pre id="legal-smoke-result">([^<]+)</pre>',result.stdout)
            if not match:
                raise AssertionError("Browser fixture did not produce evidence")
            data=json.loads(html.unescape(match.group(1)))
            if not data.get("ok"):
                raise AssertionError(data)
            print(json.dumps(data))
    return 0


if __name__=="__main__":
    sys.exit(main())
