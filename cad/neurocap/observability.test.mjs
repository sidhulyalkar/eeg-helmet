import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {analyze} from "./observability.mjs";
const raw=readFileSync(new URL("./manifest.json",import.meta.url),"utf8");
const manifest=JSON.parse(raw);
for(const layout of ["ear","hybrid","scalp","all"])for(const width of [35,60,95])for(const artifact of [0,.5,1,2]){
 test([layout,width,artifact].join("/"),()=>{
  const a=analyze(manifest,layout,width,artifact);
  assert.deepEqual(a,analyze(manifest,layout,width,artifact));
  assert.equal(a.evidence_tier,"S0");
  assert.equal(a.maximum_centered_dimension,a.ids.length-1);
  assert.equal(a.response.length,4);
  for(const row of a.response){assert.equal(row.length,a.ids.length);assert.ok(row.every(Number.isFinite));assert.ok(Math.abs(row.reduce((x,y)=>x+y,0))<1e-12)}
  assert.ok(Math.abs(a.nuisanceResponse.reduce((x,y)=>x+y,0))<1e-12);
  if(artifact===0)assert.ok(a.nuisanceResponse.every(v=>v===0));
  assert.equal(a.pairs.length,6);
  for(const p of a.pairs){assert.ok(Number.isFinite(p.separation)&&p.separation>=0);assert.ok(p.cosine===null||Math.abs(p.cosine)<=1)}
 });
}
test("two-site centered patterns cannot span more than one direction",()=>{
 const a=analyze(manifest,"ear",60,1);
 assert.equal(a.maximum_centered_dimension,1);
 assert.ok(a.pairs.every(p=>p.cosine===null||Math.abs(Math.abs(p.cosine)-1)<1e-10));
});
test("nuisance control does not silently modify the clean response",()=>{
 const a=analyze(manifest,"hybrid",60,.5),b=analyze(manifest,"hybrid",60,2);
 assert.deepEqual(a.response,b.response);assert.deepEqual(a.pairs,b.pairs);
 assert.deepEqual(a.nuisanceResponse.map(v=>v*4),b.nuisanceResponse);
});
test("scalp positions satisfy the declared ellipsoid",()=>{
 const a=analyze(manifest,"all",60,1);
 for(const id of ["FL","FR","CL","CR","RL","RR"])assert.ok(Math.abs(a.sites[id].reduce((sum,v,i)=>sum+(v/manifest.geometry.radii_mm[i])**2,0)-1)<1e-12);
});
for(const [name,mutate] of Object.entries({
 evidence:m=>m.evidence_tier="S3",origin:m=>m.origin="HUMAN_SCAN",units:m=>m.units="cm",
 frame:m=>m.coordinate_frame.z="+inferior",nonfinite:m=>m.geometry.radii_mm[0]=NaN,
 duplicate:m=>m.scalp_sites[0].id="FR",earSide:m=>m.ear_sites[0].side=1,
 contact:m=>m.electrical_contract.skin_connection="PERMITTED",
 reference:m=>m.electrical_contract.amplifier_reference="EL",
 measured:m=>m.scalp_sites[0].status="MEASURED"
})){test("reject "+name,()=>{const m=JSON.parse(raw);mutate(m);assert.throws(()=>analyze(m,"all",60,1))})}
test("reject arbitrary scenarios",()=>{for(const args of [["unknown",60,1],["all",0,1],["all",60,NaN]])assert.throws(()=>analyze(manifest,...args))});
