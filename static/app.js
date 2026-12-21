const el=id=>document.getElementById(id);
const example=`def add_item(item, items=[]):
    items.append(item)
    return items

def calculate(expression):
    try:
        return eval(expression)
    except:
        return None

def check(value):
    if value == None:
        return "empty"
    return value
`;
let report=null,filename="sample.py";
const make=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
function updateSource(){el("linecount").textContent=el("code").value.split("\n").length+" lines";el("sourceLabel").textContent=filename;}
function setSource(source,name){el("code").value=source;filename=name;updateSource();}
setSource(example,filename);
el("sample").onclick=()=>setSource(example,"sample.py");
el("code").oninput=updateSource;
el("file").onchange=async()=>{const f=el("file").files[0];if(!f)return;try{if(f.size>120000)throw Error("File is too large.");const source=await f.text();if(source.length>30000)throw Error("Use source with at most 30,000 characters.");setSource(source,f.name);el("msg").textContent="File loaded locally."; }catch(e){el("msg").textContent=e.message}finally{el("file").value=""}};
el("ai").onchange=()=>{el("model").disabled=!el("ai").checked};
el("copy").onclick=async()=>{try{await navigator.clipboard.writeText(el("tests").textContent);el("msg").textContent="Test skeleton copied."}catch{el("msg").textContent="Clipboard unavailable; select and copy the test text."}};
function findings(){
  const target=el("findings");target.replaceChildren();
  if(!report)return;
  const items=report.findings.filter(f=>el("severity").value==="all"||el("severity").value===f.severity);
  if(!items.length)target.append(make("p",report.findings.length?"No findings match this filter.":"No configured rules flagged this code. This does not prove correctness.","muted"));
  for(const f of items){const card=make("div",undefined,"finding"),span=make("span",f.severity,"sev "+f.severity),title=make("b",f.title+" · Line "+f.line),p=make("p",f.suggestion);card.append(span,title,p);target.append(card)}
}
el("severity").onchange=findings;
function render(data){
  report=data;el("count").textContent=data.findings.length;el("high").textContent=data.findings.filter(f=>f.severity==="high").length;el("complex").textContent=data.valid?data.complexity:"—";el("valid").textContent=data.valid?"Parsed":"Syntax error";el("export").disabled=false;el("severity").value="all";findings();
  el("examples").replaceChildren();for(const ex of data.similar_examples||[]){const card=make("article",undefined,"example"),head=make("div",undefined,"panelhead");head.append(make("b",ex.category),make("span",Math.round(ex.similarity*100)+"% similarity","tag"));card.append(head,make("p",ex.source_region,"muted"),make("pre",ex.example),make("p",ex.advice));el("examples").append(card)}
  if(!el("examples").children.length)el("examples").append(make("p","No similar examples available.","muted"));
  el("tests").textContent=data.test_template||"No top-level function skeletons available.";
  el("aiout").textContent=data.ai_review||"No generative review in this result.";el("aistatus").textContent=data.ai_status||"Historical report (source and AI response are not saved).";
}
function download(name,content){const link=document.createElement("a");const url=URL.createObjectURL(new Blob([content],{type:"application/json"}));link.href=url;link.download=name;link.click();URL.revokeObjectURL(url)}
el("export").onclick=()=>{if(report)download("codelens-review.json",JSON.stringify(report,null,2));};
async function run(){
  if(!el("code").value.trim()){el("msg").textContent="Enter Python source first.";return}
  el("run").disabled=true;el("msg").textContent="Reviewing…";
  try{
    const r=await fetch("/api/review",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:el("code").value,use_ai:el("ai").checked,model:el("model").value,save_report:el("save").checked,label:filename.slice(0,120)})});
    if(!r.ok)throw Error("Review failed. Check source and local model name.");render(await r.json());el("msg").textContent="Analysis complete. Inspect findings before applying changes.";if(el("save").checked)await loadHistory();
  }catch(e){el("msg").textContent=e.message}finally{el("run").disabled=false}
}
el("run").onclick=run;
async function loadHistory(){
  const root=el("history");try{const r=await fetch("/api/history");if(!r.ok)throw Error("History unavailable.");const items=await r.json();root.replaceChildren();if(!items.length){root.append(make("p","No saved reviews. Enable Save report locally during a review.","muted"));return}
    for(const item of items){const row=make("div",undefined,"historyrow"),desc=make("div"),actions=make("div",undefined,"actions");desc.append(make("b",item.label),make("small",new Date(item.created).toLocaleString()+" · "+item.findings.length+" findings"));const view=make("button","View","secondary");view.onclick=()=>{render(item);el("msg").textContent="Viewing saved report; source editor is unchanged.";window.scrollTo({top:0,behavior:"smooth"})};const remove=make("button","Delete","secondary");remove.onclick=async()=>{try{const res=await fetch("/api/history/"+item.id,{method:"DELETE"});if(!res.ok)throw Error("Delete failed.");await loadHistory()}catch(e){el("msg").textContent=e.message}};actions.append(view,remove);row.append(desc,actions);root.append(row)}
  }catch(e){root.replaceChildren(make("p",e.message,"muted"))}
}
el("reload").onclick=loadHistory;loadHistory();
