# Reproduce the team lifetime scheduler census

Run in a checkout containing the pinned evidence commit with Node.js. This is a read-only analysis of a **derived JSON catalog**, not an APK, original native executable, Unity simulation, or instruction replay. SHA binding, classification, positive assertions and deliberately altered fixtures are separate. The Git object test enforces the known catalog blob; the analyzer also rejects a mismatched reported source hash. No network request or installation is part of the checker. Original input includes only declared metadata/filtered matched edges; missing edges and engine state cannot be inferred.

1. Save the single JavaScript block below to a temporary file named `audit-life.cjs`.
2. Run the shell commands below in order. A fresh checkout may not contain the research commit; use an authorized checkout which does. Results: 8 static assertions passed; 6 deliberately incorrect metadata variants rejected. Neither count is a gameplay trial. The accompanying JSON contains the checked catalog rows.

```sh
R=b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f
P=knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json
[ "$(git rev-parse "$R:$P")" = 067514266643ce88bd1957ca2c3a7a871f59f6b7 ] && git show "$R:$P" | node audit-life.cjs
```

```javascript
function auditCatalog(c) {
  const selected = ["AIHP","GRais","TD","cess","fdis"];
  if (c.source_native_sha256 !== "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e" || c.source_metadata_sha256 !== "cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36")
    throw Error("Unexpected catalog source identity");
  const owner = Object.fromEntries(selected.map(n => {
    const matches=c.classes.filter(k=>k.class===n);
    if(matches.length!==1) throw Error("Ambiguous or absent owner "+n);
    return [n,matches[0]];
  }));
  const methodName=m => m.declaration.slice(0,m.declaration.indexOf("(")).trim().split(/\s+/).pop();
  const declared={}; const regs=[];const callbacks=[];
  for(const [className,k] of Object.entries(owner)) {
    declared[className]={method_count:k.methods.length,
      declarations_matching_teardown:k.methods.map(methodName).filter(n=>["OnEnable","OnDisable","OnDestroy"].includes(n)),
      declared_fields_of_coroutine_handle_type:k.fields_generated_metadata.filter(f=>/\b(?:Coroutine|IEnumerator)\s+\S+;/.test(f))};
    for (const m of k.methods) for(const [site,target] of m.named_direct_edges){
      const names=c.symbols[target]||[];
      const reg=names.find(n=>n.startsWith("UnityEngine.MonoBehaviour :: ") && /\b(StartCoroutine|InvokeRepeating)\(/.test(n));
      if(!reg) continue;
      const literals=[...new Set(m.string_references.map(pair=>pair[1]).filter(n=>["s1","kii1","kii2","rell","jus","bujis","bujiss","runse","fua","Updates"].includes(n)))].sort();
      regs.push({owner:className,method:methodName(m),site,operation:reg.includes("StartCoroutine(")?"StartCoroutine(string)":"InvokeRepeating",method_scope_literal_candidates:literals});
    }
  }
  for(const k of c.classes) {
    const match=k.class.match(/^(AIHP|GRais|TD)\.<(\w+)>d__\d+$/);
    if(!match) continue;
    const mover=k.methods.filter(m=>methodName(m)==="MoveNext");
    if(mover.length!==1) throw Error("Bad iterator "+k.class);
    callbacks.push({owner:match[1],name:match[2],declaration:k.class,move_next_rva:mover[0].rva,
      capture_fields:k.fields_generated_metadata.filter(f=>!f.includes("<>1__state") && !f.includes("<>2__current") && !f.includes("<>4__this")),
      owner_reference:k.fields_generated_metadata.some(f=>f.includes(match[1]+" <>4__this;"))});
  }
  const cancelAliasInFilteredCatalog=Object.values(c.symbols).some(names=>names.some(n=>n.startsWith("UnityEngine.MonoBehaviour :: ") && /\b(?:CancelInvoke|StopCoroutine|StopAllCoroutines)\(/.test(n)));
  return {scope:"derived metadata and filtered named direct edges; not runtime",
    native_sha256:c.source_native_sha256,metadata_sha256:c.source_metadata_sha256,
    owner_declarations:declared,scheduler_registration_sites:regs,iterator_layouts:callbacks,
    cancellation_symbol_present_in_filtered_catalog:cancelAliasInFilteredCatalog};
}

function check(q) {
  const checkRows=[];
  const check=(name,value)=>{if(!value) throw Error(name); checkRows.push(name);};
  const values=Object.values(q.owner_declarations), regs=q.scheduler_registration_sites, it=q.iterator_layouts;
  check("51 catalog declarations across five specified owners",values.reduce((a,x)=>a+x.method_count,0)===51);
  check("No OnEnable/OnDisable/OnDestroy declaration or explicitly typed coroutine-handle field in the five records",values.every(x=>!x.declarations_matching_teardown.length&&!x.declared_fields_of_coroutine_handle_type.length));
  check("Distinct string-coroutine and repeating-invoke registrations",regs.filter(x=>x.operation==="StartCoroutine(string)").length===8 && regs.filter(x=>x.operation==="InvokeRepeating").length===2);
  check("Updates timer name collides on two different owners",regs.filter(x=>x.operation==="InvokeRepeating"&&x.method_scope_literal_candidates.includes("Updates")).map(x=>x.owner).sort().join(",")==="GRais,fdis");
  check("Same s1 name on two distinct owners with distinct original resume entries",it.filter(x=>x.name==="s1").map(x=>x.owner+":"+x.move_next_rva).sort().join(",")==="AIHP:0x59e3b8,GRais:0xcf8274");
  check("Ten distinct iterator bodies hold the declaring component reference",it.length===10&&new Set(it.map(x=>x.move_next_rva)).size===10&&it.every(x=>x.owner_reference));
  check("Exactly one of ten iterator layouts captures a further field: retirement roster index",it.filter(x=>x.capture_fields.length===0).length===9&&it.find(x=>x.owner==="AIHP"&&x.name==="s1")?.capture_fields.join(",")==="private int <ids>5__2; // 0x14");
  check("No cancellation target alias in filtered catalog: absence cannot test app-wide cancellation",q.cancellation_symbol_present_in_filtered_catalog===false);
  return checkRows;
}

function controls(c, audit, check){
  // Alter only in-memory copies of derived metadata; verify that missing/conflicting evidence fails.
  const subset=()=>({...c,classes:c.classes.filter(x=>["AIHP","GRais","TD","cess","fdis"].includes(x.class)||/^(AIHP|GRais|TD)\.</.test(x.class)).map(x=>({...x,methods:x.methods.map(m=>({...m})),fields_generated_metadata:[...x.fields_generated_metadata]})),symbols:{...c.symbols}});
  const probes=[
    ["wrong native source",d=>{d.source_native_sha256="wrong";}],
    ["new actor-captured token cannot silently pass",d=>{d.classes.find(x=>x.class==="GRais.<s1>d__46").fields_generated_metadata.push("fixture token");}],
    ["missing sibling s1 cannot silently pass",d=>{d.classes=d.classes.filter(x=>x.class!=="AIHP.<s1>d__19");}],
    ["new cancellation alias invalidates absence premise",d=>{d.symbols["synthetic"]=["UnityEngine.MonoBehaviour :: public void CancelInvoke() { }"];}],
    ["teardown declaration invalidates absence premise",d=>{d.classes.find(k=>k.class==="fdis").methods[0].declaration="private void OnDisable() { }";}],
    ["missing actor timer cannot silently pass",d=>{d.classes.find(k=>k.class==="GRais").methods.find(m=>m.declaration.includes(" Start(")).named_direct_edges=[];}]
  ];
  for(const [label,change] of probes){const d=subset();change(d);let failed=false;try{check(audit(d));}catch(_){failed=true;}if(!failed)throw Error("Failed mutation control: "+label);}
  return probes.map(x=>x[0]);
}

const doc=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const q=auditCatalog(doc);
console.log(JSON.stringify({census:q, static_checks:check(q), mutation_controls_rejected:controls(doc,auditCatalog,check)},null,2));
```
