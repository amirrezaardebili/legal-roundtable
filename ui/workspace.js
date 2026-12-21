"use strict";
const roles = ROLE_CATALOG;
const t = {
 "en":["Legal review planner","Plan independent reviews. No agents or models run here.","Language","Draft and research assistance only. A qualified lawyer must review conclusions. No filing, advice, model call or external sharing.","Planned coverage","Select reviewers","Search reviewers","Enable visible","Disable visible","Restore all","Call budget guidance","Maximum participants","Words per opinion","Challenge rounds (ceiling)","Local policy preview","Export the policy and run the offline CLI or approved host. No execution from this page.","Download policy JSON","Total roles","Enabled","Planned","Deferred","Recorded","Maximum specialist calls","Invalid budget; use whole numbers within bounds.","No execution; role availability unknown.","Scope and research","Legal documents","Disputes and procedure","Legal specialties","Professional safety","Legal publishing","Academic and defense"],
 "fa":["برنامه‌ریز بررسی حقوقی","بررسی مستقل را برنامه‌ریزی کنید. هیچ ایجنت یا مدلی از این صفحه اجرا نمی‌شود.","زبان","فقط کمک به پژوهش و پیش‌نویس؛ بررسی وکیل واجد صلاحیت الزامی است. بدون ثبت رسمی، مشاوره نهایی، فراخوانی مدل یا ارسال خارجی.","پوشش برنامه‌ریزی‌شده","انتخاب متخصصان","جست‌وجوی متخصص","فعال‌سازی موارد قابل مشاهده","غیرفعال‌سازی موارد قابل مشاهده","فعال‌سازی همه","راهنمای بودجه فراخوانی","حداکثر متخصصان","کلمه برای هر نظر","سقف دورهای نقد","پیش‌نمایش تنظیمات محلی","تنظیمات را دانلود کرده و در ابزار محلی یا میزبان مجاز به کار ببرید. اجرای میزگرد از این صفحه ممکن نیست.","دانلود تنظیمات JSON","کل نقش‌ها","فعال","برنامه‌ریزی‌شده","به تعویق افتاده","ثبت‌شده","سقف فراخوانی متخصصان","بودجه نامعتبر؛ اعداد صحیح در محدوده وارد کنید.","هیچ اجرایی انجام نشده؛ دسترسی نقش‌ها نامشخص است.","محدوده و پژوهش","اسناد حقوقی","اختلافات و آیین دادرسی","تخصص‌های حقوقی","ایمنی حرفه‌ای","نشر حقوقی","دانشگاه و دفاع"],
 "ar":["مخطط المراجعة القانونية","خطط للمراجعات المستقلة. لا يعمل أي وكيل أو نموذج هنا.","اللغة","مساعدة في البحث والمسودات فقط. تجب مراجعة محامٍ مؤهل. لا إيداع أو نصيحة نهائية أو استدعاء نموذج أو مشاركة خارجية.","التغطية المخططة","اختيار المراجعين","بحث المراجعين","تفعيل الظاهر","تعطيل الظاهر","استعادة الكل","ميزانية الاستدعاء","الحد الأقصى للمشاركين","كلمات لكل رأي","سقف جولات النقد","معاينة السياسة المحلية","صدّر السياسة واستخدم الأداة المحلية أو المضيف المعتمد. لا تنفيذ من هذه الصفحة.","تنزيل سياسة JSON","كل الأدوار","المفعلة","المخططة","المؤجلة","المسجلة","الحد الأقصى للاستدعاءات","ميزانية غير صالحة؛ استخدم أعدادًا صحيحة ضمن الحدود.","لا تنفيذ؛ توافر الأدوار غير معروف.","النطاق والبحث","الوثائق القانونية","المنازعات والإجراءات","التخصصات القانونية","السلامة المهنية","النشر القانوني","الأكاديميا والدفاع"],
 "zh-CN":["法律审查规划器","规划独立审查。此处不会运行代理或模型。","语言","仅用于研究和草稿辅助。结论须由合格律师审查。不会提交文件、提供最终建议、调用模型或对外分享。","计划覆盖范围","选择审查员","搜索审查员","启用可见项","禁用可见项","恢复全部","调用预算指南","最多参与者","每项意见字数","质疑轮数上限","本地策略预览","导出策略并使用离线 CLI 或已批准的宿主。此页面不执行任务。","下载策略 JSON","全部角色","已启用","已计划","延期","已记录","专家调用上限","预算无效，请输入范围内的整数。","未执行；角色可用性未知。","范围与研究","法律文件","争议与程序","法律专业","职业安全","法律出版","学术与答辩"],
 "hi":["कानूनी समीक्षा योजनाकार","स्वतंत्र समीक्षा की योजना बनाएं। यहाँ कोई एजेंट या मॉडल नहीं चलता।","भाषा","केवल शोध और मसौदा सहायता। योग्य वकील की समीक्षा आवश्यक है। कोई दाखिला, अंतिम सलाह, मॉडल कॉल या बाहरी साझाकरण नहीं।","नियोजित कवरेज","समीक्षक चुनें","समीक्षक खोजें","दिख रहे सक्रिय करें","दिख रहे निष्क्रिय करें","सभी पुनर्स्थापित करें","कॉल बजट मार्गदर्शन","अधिकतम प्रतिभागी","प्रति राय शब्द","आलोचना दौर की सीमा","स्थानीय नीति पूर्वावलोकन","नीति डाउनलोड करें और ऑफलाइन CLI या स्वीकृत होस्ट का उपयोग करें। इस पृष्ठ से निष्पादन नहीं।","नीति JSON डाउनलोड करें","कुल भूमिकाएँ","सक्रिय","नियोजित","स्थगित","दर्ज","विशेषज्ञ कॉल की सीमा","अमान्य बजट; सीमा में पूर्णांक दें।","कोई निष्पादन नहीं; भूमिका उपलब्धता अज्ञात है।","दायरा और शोध","कानूनी दस्तावेज़","विवाद और प्रक्रिया","कानूनी विशेषज्ञता","पेशेवर सुरक्षा","कानूनी प्रकाशन","शैक्षणिक और बचाव"]
};
const ids=["title","subtitle","language","notice","coverage-title","roles-title","search-label","enable","disable","reset","budget-title","cap-label","words-label","rounds-label","policy-title","policy-note","download"];
const teams=["Scope and research","Legal documents","Disputes and procedure","Legal specialties","Professional safety","Legal publishing","Academic and defense"];
const $=id=>document.getElementById(id);
let locale="en", enabled=new Set(roles.map(x=>x.id));
$("cap").max=String(roles.length);$("cap").value=String(roles.length);
function node(tag,text,cls){const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e;}
function visible(){const q=$("search").value.toLowerCase();return roles.filter(r=>(r.id+" "+r.name+" "+r.team+" "+t[locale][25+teams.indexOf(r.team)]).toLowerCase().includes(q));}
function policy(){
 const nums=["cap","words","rounds"].map(id=>$(id).valueAsNumber);
 if(!nums.every(Number.isInteger)||nums[0]<0||nums[0]>roles.length||nums[1]<25||nums[1]>1000||nums[2]<0||nums[2]>2)return null;
 return {only:roles.filter(r=>enabled.has(r.id)).map(r=>r.id),max_participants:nums[0],max_words:nums[1],challenge_rounds:nums[2]};
}
function refresh(){
 const words=t[locale], p=policy(), planned=p?Math.min(p.only.length,p.max_participants):0;
 $("metrics").replaceChildren();
 for(const [i,value] of [[17,roles.length],[18,enabled.size],[19,p?planned:"—"],[20,p?enabled.size-planned:"—"],[21,0]]){
  const m=node("div","","metric");m.append(node("strong",String(value)),node("span",words[i]));$("metrics").append(m);
 }
 $("policy").value=p?JSON.stringify(p,null,2):"";
 $("download").disabled=!p;
 $("budget-note").textContent=p?words[22]+": "+(planned*(1+p.challenge_rounds)):"";
 $("status").textContent=p?words[24]:words[23];
}
function renderRoles(){
 $("roles").replaceChildren();
 for(const r of visible()){
  const label=node("label","","role"), check=document.createElement("input");check.type="checkbox";check.checked=enabled.has(r.id);
  check.addEventListener("change",()=>{check.checked?enabled.add(r.id):enabled.delete(r.id);refresh();});
  const description=node("div",r.name);description.append(node("small",t[locale][25+teams.indexOf(r.team)]+" · "+r.id));
  label.append(check,description);$("roles").append(label);
 }
}
function translate(){document.documentElement.lang=locale;document.documentElement.dir=["fa","ar"].includes(locale)?"rtl":"ltr";ids.forEach((id,i)=>$(id).textContent=t[locale][i]);renderRoles();refresh();}
$("locale").addEventListener("change",()=>{locale=$("locale").value;translate();});
$("search").addEventListener("input",renderRoles);
$("enable").addEventListener("click",()=>{visible().forEach(r=>enabled.add(r.id));renderRoles();refresh();});
$("disable").addEventListener("click",()=>{visible().forEach(r=>enabled.delete(r.id));renderRoles();refresh();});
$("reset").addEventListener("click",()=>{enabled=new Set(roles.map(r=>r.id));renderRoles();refresh();});
["cap","words","rounds"].forEach(id=>$(id).addEventListener("input",refresh));
$("download").addEventListener("click",()=>{const p=policy();if(!p)return;const url=URL.createObjectURL(new Blob([JSON.stringify(p,null,2)+"\n"],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="legal-roundtable-policy.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),0);});
translate();
