"use strict";
const node=id=>document.getElementById(id);
const db=JSON.parse(node("data").textContent);
const esc=v=>String(v??"–").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const link=(url,label)=>'<a href="'+esc(url)+'">'+esc(label)+'</a>';
const value=x=>esc(typeof x==="object"&&x!==null?JSON.stringify(x):x);
const rowMap=new Map(db.rows.map(r=>[r.id,r]));
const jump=(id,text)=>link("#"+encodeURIComponent(id),text);
const cases={}, keywords={}, pageSize=35;
let offset=0, selected=[];
const field=(k,v)=>'<div><b>'+esc(k)+'</b> '+value(v)+'</div>';
function table(rows) {
  if(!rows.length) return "";
  const heads=[...new Set(rows.flatMap(r=>Object.keys(r)))];
  return '<div class="table"><table><thead><tr>'+heads.map(h=>'<th>'+esc(h)+'</th>').join("")+'</tr></thead><tbody>'+
    rows.map(r=>'<tr>'+heads.map(h=>'<td>'+value(r[h])+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
}
for(const [k,r] of Object.entries(db.recipes)){
  cases[k]=[...new Set(r.rows.flatMap(x=>Object.entries(x).filter(([f])=>/^(use_id|package_id|case_id)/.test(f)).map(([,v])=>v)))];
  keywords[k]=cases[k].join(" ").toLowerCase();
}
for(const s of db.sections)node("chapter").add(new Option(s.section+" ("+s.total+")",s.section));
const lowered=v=>String(v).toLowerCase().replaceAll("−","-").replace(/\s+/g," ");
const search=db.rows.map(r=>lowered([r.section,r.text,r.printed,r.id,r.kind,r.category,r.plot,db.items[r.id].caption,
  db.items[r.id].headers,db.items[r.id].stub,r.table?"Tabelle "+r.table:"",r.figure?"Abbildung "+r.figure:"",
  ...r.checks.flatMap(c=>[c.key,c.value,db.metrics[c.key].label])].join(" ")));
function matches(r,f) {
  if(!f)return true;
  if(f==="Offen")return !r.closed;
  if(f==="Abweichend")return r.discrepancy;
  if(f==="Nachgerechnet")return r.status.endsWith("nachgerechnet");
  if(f==="Ohne Bezug")return !r.plot&&!r.checks.length;
  if(f==="Mit Bezug")return r.plot||r.checks.length;
  return r.area===f;
}
function list(){
  node("list").innerHTML=selected.slice(offset,offset+pageSize).map(r=>'<a class="item '+(r.discrepancy?"bad":r.closed?"done":"")+
    '" href="#'+encodeURIComponent(r.id)+'"><small>'+esc(r.section.slice(0,55))+' · S. '+esc(r.page)+'</small><strong>'+
    esc((r.table?"Tab. "+r.table+" · "+r.row+"/"+r.col+"　":"")+r.printed.slice(0,72))+'</strong><small>'+esc(r.status)+'</small></a>').join("");
  node("prev").disabled=!offset;
  node("next").disabled=offset+pageSize>=selected.length;
  node("amount").textContent=(selected.length?offset+1:0)+"–"+Math.min(offset+pageSize,selected.length)+" / "+selected.length;
  node("list").scrollTop=0;
}
function filter(){
  const q=lowered(node("q").value.trim()),ch=node("chapter").value, f=node("filter").value;
  selected=db.rows.filter((r,i)=>(!ch||r.section===ch)&&matches(r,f)&&
    (search[i].includes(q)||r.checks.some(c=>keywords[c.key]?.includes(q))));
  offset=0;list();
  if(!selected.length) node("detail").innerHTML="<h2>Keine Fundstelle</h2><p>Abschnitt auf fehlenden Inhalt prüfen oder den Filter ändern. Alle Rechenwege stehen im CSV-Verzeichnis.</p>";
  else detail(selected[0].id);
}
function casesFor(key){
  const u=(cases[key]||[]).filter(id=>Object.hasOwn(db.uses,id)).map(id=>db.uses[id]);
  const ids=new Set(u.map(r=>r.series));
  const sources=db.inputs.filter(r=>ids.has(r.series)||r.series===db.recipes[key].series||r.filename===db.recipes[key].series);
  const links=u.map(r=>'<li>'+esc(r.use_id)+" → "+esc(r.package_id)+'　'+esc(r.source_path)+'　'+
    link("../"+r.points,"Punkte")+' · '+link("../"+r.graphic,"Grafik")+
    '<br><code>'+esc(r.formula||r.reason)+'</code></li>');
  return table(sources)+(links.length?'<details><summary>Einzelfälle, Originalformeln und Ausfälle ('+u.length+')</summary><ul>'+links.join("")+'</ul></details>':"");
}
function check(c) {
  const k=c.key,rec=db.recipes[k],m=db.metrics[k];
  let out='<section><h2>'+esc(m.label)+'</h2><code>'+esc(k)+'</code>'+
    '<div class="twice"><div><small>GELESEN</small><h3>'+esc(c.printed)+'</h3></div><div><small>GERECHNET</small><h3>'+esc(c.display)+' '+esc(c.unit)+'</h3></div></div>'+
    field("Druckvergleich",c.comparison)+field("Vor Rundung",c.value)+field("Druck minus Rechnung",c.difference)+
    field("Rechentiefe",c.level)+(c.note?field("Hinweis",c.note):"")+(c.condition?field("Aussage prüfen",c.condition):"")+
    '<h3>Selbst nachrechnen</h3><p>'+esc(rec?.rule||m.rule)+'</p>'+field("Quelle",m.source)+
    '<nav>'+link("../"+m.target+(m.table?"#"+encodeURIComponent(m.row):"#"+encodeURIComponent(k)),"Tabelle oder Kennzahl")+
    (m.evidence?.startsWith("digital/")?link("../"+m.evidence,"Grunddaten"):"")+link("../digital/inputs.csv","Archivbindungen")+'</nav>';
  if(rec){
    if(rec.direct!==undefined)out+=field("Unabhängige Rechnung",rec.direct);
    out+='<p>'+esc(rec.check)+'</p>'+field("Funktion",rec.function)+
      '<nav>'+link(db.files[k],"Einzelwerte als CSV")+' '+link("rechenwege.json","Rechenwege als JSON")+'</nav>'+
      '<details open><summary>Operanden · '+rec.rows.length+' Zeilen</summary>'+table(rec.rows.slice(0,60))+
      (rec.rows.length>60?"<p>Auszug. Die CSV enthält sämtliche Zeilen.</p>":"")+'</details>'+casesFor(k);
  } else out+='<p class="notice">Der Export enthält keinen separaten Einzelrechner für diesen Wert. Original und Regel kontrollieren.</p>';
  out+='<pre>uv run --locked python scripts/export_thesis.py --inspect "$ausgabe" --key '+esc("'"+k.replaceAll("'","'\\''")+"'")+'</pre>';
  return out+'<h3>Alle Verwendungen</h3>'+db.groups[k].map(uid=>jump(uid,rowMap.get(uid).section+" · "+rowMap.get(uid).printed)).join(" · ")+'</section>';
}
function image(path,title){
  return path?'<div><b>'+esc(title)+'</b><a href="../'+esc(path)+'"><img alt="'+esc(title)+'" src="../'+esc(path)+'"></a></div>':"<p>Keine auslesbare Abbildung.</p>";
}
function detail(id){
  const r=rowMap.get(id);
  if(!r){
    node("detail").innerHTML='<small>'+esc(db.status.revision)+'</small><h2>Vom Satz zu den Einzelwerten</h2><p>Links einen Eintrag wählen. Die Suche erfasst auch Methodennamen, Fälle und Kennungen. Zu jeder Kennzahl führen Links zurück zu ihren Verwendungen.</p><h3>Drei Beispiele zum Nachrechnen</h3>'+
      ["white_ordinary.200.Ref.median_e64","window_delta.200.AR1.negative","h1.rank.before"].map(k=>db.groups[k]?.length?"<p>"+jump(db.groups[k][0],db.metrics[k].label)+"</p>":"").join("")+
      '<h3>Was bleibt offen?</h3><p>Zahlengleichheit allein erlaubt keine Zuordnung. Aussagegrenzen, Abbildungen und die Vollständigkeit des Texts brauchen eine Sichtprüfung. Ein fehlender Vorteil belegt keine Gleichwertigkeit.</p>'+
      table(Object.entries(db.status.coverage).map(([k,v])=>({Bereich:k,Erfasst:v.total,Zugeordnet:v.assigned,Abgeschlossen:v.closed,Offen:v.open})))+
      '<h3>Dokumente</h3>'+table(Object.values(db.status.sources))+field("Nur Überschrift",db.status.empty_sections)+field("Sichtprüfung offen",db.status.visual_open+" / "+db.status.sections)+field("Archivkopie",db.status.archive_copies)+'<p>'+db.status.warnings.map(esc).join("<br>")+'</p>';return;
  }
  const i=db.items[id];
  let out='<small>'+esc(r.id)+' · '+esc(r.category)+' · PDF '+esc(r.page)+'</small><h2>'+esc(r.section)+'</h2>'+
    '<b class="badge">'+esc(r.status)+'</b><blockquote>'+esc(r.text)+'</blockquote>'+
    (r.table?field("Tabelle",i.caption)+field("Zeile "+r.row,i.stub)+field("Spalte "+r.col,i.headers)+field("Zeileninhalt",i.row_values):"")+
    field("Lesestelle",i.printed)+field("PDF-Zuordnung",i.pdf_state)+(i.pdf_text?'<details><summary>Layouttext</summary><pre>'+esc(i.pdf_text)+'</pre></details>':"");
  if(r.kind==="figure"||r.kind==="illustration"){
    const f=db.figures[r.plot];
    out+='<div class="twice">'+image(i.image,"Word")+(f?image(f.target.replace(/\.pdf$/,".png"),"Nachrechnung"):"")+'</div>'+
      (i.pdf_image?link("../"+i.pdf_image,"PDF-Seite prüfen"):"");
    if(f)out+="<p>"+esc(f.rule)+"</p>"+field("Daten",f.source)+field("Teilbilder",r.panels)+field("Erzeugung","uv run --locked python scripts/export_thesis.py --input \"$eingaben\" --output \"$neuer_ordner\"")+table([db.images[id]])+
      '<nav>'+link("../"+f.evidence,"Plotdaten")+link("../"+f.target,"Vektor-PDF")+link("../digital/faelle.html","Originale")+"</nav>";
    out+="<p>Für jedes Teilbild Reihen, Ausschlüsse und Blocknummern abgleichen. Achsen, Einheit, logarithmische Skalen, Legende, sichtbare Spitzen und unterbrochene Kurven prüfen. Bildrechte dokumentieren.</p>";
  }
  if(i.pdf_image&&r.kind!=="figure")out+='<p>'+link("../"+i.pdf_image,"PDF-Seite prüfen")+'</p>';
  out+=r.checks.map(check).join("");
  if(!r.checks.length&&!r.plot)out+='<p class="notice">Kontext in der Quelle lesen. Fachlichen Schlüssel und Beleg zuordnen oder die Ausnahme begründen. Bei Aussagen über alle Fälle den Nenner und jedes Gegenbeispiel dokumentieren.</p>';
  if(r.decision)out+=field("Prüfvermerk",r.decision);
  out+=field("Kontextanker",r.anchor);
  node("detail").innerHTML=out;node("detail").scrollTop=0;
}
for(const id of ["q","chapter","filter"])node(id).addEventListener("input",filter);
node("next").onclick=()=>{offset+=pageSize;list();};
node("prev").onclick=()=>{offset=Math.max(0,offset-pageSize);list();};
function fromHash(){detail(decodeURIComponent(location.hash.slice(1)));}
window.addEventListener("hashchange",fromHash);
filter();fromHash();
