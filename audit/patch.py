import base64,gzip,hashlib,json,re,subprocess
from pathlib import Path
src=Path("index.html").read_bytes()
assert hashlib.sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()=="82a6ef86cc18aa77e167948a3474e8914b23f3ca","Unexpected base file"
html=src.decode("utf-8")
pattern=r'(<noframes\b[^>]*\bid=["\']scripture-city-source["\'][^>]*>)(.*?)(</noframes>)'
m=re.search(pattern,html,re.S)
assert m
city=json.loads(gzip.decompress(base64.b64decode(m[2])))
assert hashlib.sha256(city.encode()).hexdigest()=="170ce488c0888a4b4025309e8513389490ff6842e1149385ae4d3b8fb3920aa4"
def swap(a,b,n=1):
 global city
 assert city.count(a)==n,(a[:120],city.count(a),n)
 city=city.replace(a,b)
swap("function revealReader(){if(worldUiReady&&(worldMenuOpen||sceneFullscreenActive||worldLayoutActive()||state.walkMode||worldTravelPending||worldTravelIntent)){openWorldMenu('read');return;}if(matchMedia('(max-width:960px)').matches){setMobileDrawer('reader',true);}}","function revealReader(){/* Navigation updates the reader without forcing a modal or mobile drawer. The explicit Read button opens it. */if(worldMenuOpen){syncWorldMenu();return;}if(!worldLayoutActive()&&!sceneFullscreenActive&&!state.walkMode&&!matchMedia('(max-width:960px)').matches)alignReadingAnchor();}")
swap("sceneReaderOverride=null","sceneReaderOverride=false",3)
swap("card.hidden=!eligible||sceneReaderOverride===false","card.hidden=!eligible||sceneReaderOverride!==true")
swap("if(opened){openWorldMenu('read');syncWorldMenu();}return opened;","if(opened){syncWorldMenu();}return opened;")
swap("function pickScene(x,y){if(state.walkMode)return inspectAt(x,y);return activatePick(renderer.pick(x,y));}","function pickScene(x,y){if(state.walkMode)return false;return activatePick(renderer.pick(x,y));}")
swap("if(hit&&activeSceneKey===sceneKey())pickScene(e.clientX,e.clientY)","if(hit&&activeSceneKey===sceneKey()&&!state.walkMode){const now=performance.now(),prev=canvas.__lastSceneTap;if(prev&&now-prev.t<350&&Math.hypot(e.clientX-prev.x,e.clientY-prev.y)<24){canvas.__lastSceneTap=null;pickScene(e.clientX,e.clientY);}else canvas.__lastSceneTap={t:now,x:e.clientX,y:e.clientY};}")
swap("if(e.key==='Escape'){clearTimeout(searchTimer);","if(e.key==='Escape'){if(!$('scene-reading').hidden){sceneReaderOverride=false;syncSceneReader();$('city-canvas').focus({preventScroll:true});e.preventDefault();return;}clearTimeout(searchTimer);")
swap("$('scene-reading-hide').onclick=()=>{sceneReaderOverride=false;syncSceneReader()}","$('scene-reading-hide').onclick=()=>{sceneReaderOverride=false;syncSceneReader();$('city-canvas').focus({preventScroll:true})}")
swap("Select a figure or reference exhibit to explore.","Double-tap or double-click a figure or reference exhibit to explore; in walking mode use Inspect.")
css=Path("audit/immersive.css").read_text().rstrip("\n")
js=Path("audit/immersive.js").read_text().rstrip("\n")
assert city.count("</head>")==1 and city.count("</body>")==1
city=city.replace("</head>",css+"</head>").replace("</body>",js+"</body>")
assert hashlib.sha256(city.encode()).hexdigest()=="a561d0e53ddea9cfc202fb0e451cd71a3e52a5deae6ce959452b8b2fc8905b76"
encoded=base64.b64encode(gzip.compress(json.dumps(city,ensure_ascii=False,separators=(",",":")).encode(),compresslevel=9,mtime=0)).decode()
result=html[:m.start(2)]+encoded+html[m.end(2):]
result=result.replace("<title>THE HOLY BIBLE</title>","<title>THE HOLY BIBLE</title>\n<!-- Round 15: opt-in reader, uninterrupted world travel, deliberate exhibit selection, accessible clean-view controls. Scripture and other compressed modules unchanged. -->",1)
out=Path("audit-output");out.mkdir(exist_ok=True)
(out/"Holy_Bible_Round15_Immersive.html").write_text(result)
def payloads(h):
 return {m[1]:m[2] for m in re.finditer(r'<noframes\b[^>]*\bid=["\']([^"\']+)["\'][^>]*>(.*?)</noframes>',h,re.S)}
old,new=payloads(html),payloads(result)
assert old.keys()==new.keys()
assert [k for k in old if old[k]!=new[k]]==["scripture-city-source"]
counts={}
for k,v in new.items():
 if v.strip().startswith("H4sI"):
  raw=gzip.decompress(base64.b64decode(v.strip()))
  if k.startswith("scripture-city-book-cache-"):
   data=json.loads(raw)
   counts[k]=len(data["chapters"])
  elif k=="bible-gz-data":
   header,body=raw.split(b"\n",1)
   index=json.loads(header);book_total=chapter_total=verse_total=0
   for entry in index:
    name,start,end=entry[:3];data=json.loads(body[start:end]);book_total+=1;chapter_total+=len(data);verse_total+=sum(len(verses) for verses in data.values())
   assert (book_total,chapter_total,verse_total)==(66,1189,31102)
  elif k not in ("complete-study-code","xref63-gz"):
   json.loads(raw)
assert len(counts)==66 and sum(counts.values())==1189,(len(counts),sum(counts.values()))
report={"source_blob":"82a6ef86cc18aa77e167948a3474e8914b23f3ca","embedded_payloads":len(old),"unchanged_payloads":len(old)-1,"book_caches":len(counts),"cached_chapters":sum(counts.values()),"scripture_books":book_total,"scripture_chapters":chapter_total,"scripture_verses":verse_total,"city_sha256":hashlib.sha256(city.encode()).hexdigest(),"output_sha256":hashlib.sha256(result.encode()).hexdigest()}
(out/"static.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
