// S0 only: dimensionless Gaussian distance patterns, not EEG or a physiological forward model.
export function analyze(m, layout, width, artifact) {
  const layouts={ear:["EL","ER"],hybrid:["FL","FR","EL","ER"],scalp:["FL","FR","CL","CR","RL","RR"],all:["FL","FR","CL","CR","RL","RR","EL","ER"]};
  if(!Object.hasOwn(layouts,layout)||![35,60,95].includes(width)||![0,0.5,1,2].includes(artifact)) throw Error("Unsupported scenario");
  const f=m.coordinate_frame;
  if(m.schema_version!=="0.1.0"||m.origin!=="SYNTHETIC_NONHUMAN_HEADFORM"||m.evidence_tier!=="S0"||m.status!=="UNVALIDATED_NONWEARABLE_CONCEPT"||m.units!=="mm"||f?.handedness!=="right"||f.x!=="+right"||f.y!=="+anterior"||f.z!=="+superior"||f.origin!=="ellipsoid center") throw Error("Unsupported synthetic frame");
  const e=m.electrical_contract;
  if(e?.skin_connection!=="PROHIBITED_IN_THIS_CONCEPT"||e.amplifier_reference!=="UNSPECIFIED"||e.amplifier_bias!=="UNSPECIFIED"||e.channel_count!=="NOT_ESTABLISHED") throw Error("Electrical contract changed");
  const g=m.geometry;
  const finite=(n,lo,hi)=>typeof n==="number"&&Number.isFinite(n)&&n>=lo&&n<=hi;
  if(!Array.isArray(g.radii_mm)||g.radii_mm.length!==3||!g.radii_mm.every(v=>finite(v,50,150))||!finite(g.ear_center_x_mm,g.radii_mm[0]+0.001,140)||!finite(g.ear_center_y_mm,-80,80)||!finite(g.ear_center_z_mm,-70,60)) throw Error("Invalid geometry");
  const [rx,ry,rz]=g.radii_mm, sites={};
  if(!Array.isArray(m.scalp_sites)||m.scalp_sites.length!==6||!Array.isArray(m.ear_sites)||m.ear_sites.length!==2) throw Error("Unexpected site count");
  for(const s of m.scalp_sites){
    if(!layouts.scalp.includes(s.id)||Object.hasOwn(sites,s.id)||s.status!=="NOMINAL"||!finite(s.polar_deg,1,150)||!finite(s.azimuth_deg,0,359.9999)) throw Error("Invalid scalp site");
    const t=s.polar_deg*Math.PI/180,a=s.azimuth_deg*Math.PI/180;
    sites[s.id]=[rx*Math.sin(t)*Math.cos(a),ry*Math.sin(t)*Math.sin(a),rz*Math.cos(t)];
  }
  for(const s of m.ear_sites){
    if(!layouts.ear.includes(s.id)||Object.hasOwn(sites,s.id)||s.status!=="NOMINAL"||s.side!==(s.id==="EL"?-1:1)) throw Error("Invalid ear site");
    sites[s.id]=[s.side*g.ear_center_x_mm,g.ear_center_y_mm,g.ear_center_z_mm];
  }
  // Arbitrary latent patterns in the fictional ellipsoid, NOT dipoles or cortical regions.
  const sources=[["A",[-.40,.35,.42]],["B",[.40,.35,.42]],["C",[-.30,-.35,.48]],["D",[.30,-.35,.48]]].map(([id,p])=>({id,point:p.map((v,i)=>v*[rx,ry,rz][i])}));
  const nuisance=[0,.85*ry,.12*rz];
  const ids=layouts[layout], dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
  const kernel=(p,q)=>Math.exp(-(dist(p,q)**2)/(2*width**2));
  const center=x=>{const avg=x.reduce((a,b)=>a+b,0)/x.length;return x.map(v=>v-avg)};
  const norm=x=>Math.hypot(...x), dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
  const response=sources.map(s=>center(ids.map(id=>kernel(sites[id],s.point))));
  const nuisanceResponse=center(ids.map(id=>kernel(sites[id],nuisance))).map(v=>v*artifact);
  const pairs=[];
  for(let i=0;i<sources.length;i++)for(let j=i+1;j<sources.length;j++){
    const a=response[i],b=response[j],den=norm(a)*norm(b);
    pairs.push({pair:sources[i].id+sources[j].id,cosine:den>1e-12?Math.max(-1,Math.min(1,dot(a,b)/den)):null,separation:norm(a.map((v,k)=>v-b[k]))});
  }
  return {origin:m.origin,evidence_tier:"S0",model:"gaussian-distance-fiction-v1",layout,width_mm:width,nuisance_scale:artifact,projection:"arithmetic mean removal; mathematical only, not amplifier reference",ids,sites,sources,response,nuisanceResponse,pairs,maximum_centered_dimension:ids.length-1};
}
