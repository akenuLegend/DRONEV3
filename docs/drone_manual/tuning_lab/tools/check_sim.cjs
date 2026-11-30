'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),S=require('../dist/sim.js'),P=require('../dist/parameters.js');
const fixtures=JSON.parse(fs.readFileSync(0,'utf8'));let parity=0,checks=0;
function close(a,b,tol=2e-10){if(Array.isArray(a)){assert.equal(a.length,b.length);a.forEach((x,i)=>close(x,b[i],tol));}else assert.ok(Math.abs(a-b)<=tol*Math.max(1,Math.abs(b)),`${a} != ${b}`);}
for(const f of fixtures){
  if(f.kind==='allocation'){const a=S.allocate(...f.input),b=f.expected;close(a.allocated,b.allocated);close(a.final,b.final);close(a.effective,b.effective);close(a.residual,b.residual);close(a.rpScale,b.rp_scale);}
  if(f.kind==='matrix')close(S.qmatrix(f.q),f.expected);
  if(f.kind==='geometry'){const a=S.geometry(...f.input);close(a.hSensor,f.expected.h_sensor);close(a.z,f.expected.z_measured);close(a.hBottom,f.expected.h_bottom);close(a.vRotation,f.expected.v_rotation);}
  if(f.kind==='flow')close(S.flowVelocity(...f.input),f.expected);
  if(f.kind==='angles')close(S.accelToAngles(...f.input),f.expected);
  if(f.kind==='collective')close(S.collective(...f.input),f.expected);
  if(f.kind==='attitude')close(S.attitudeStep(...f.input),f.expected);
  parity++;
}
function test(fn){fn();checks++;}
test(()=>{const r=S.qmatrix(S.qeuler(0,.1));assert.ok(S.mv(r,[0,0,1])[0]>0);const q=S.qmatrix(S.qeuler(.1,0));assert.ok(S.mv(q,[0,0,1])[1]<0);});
test(()=>{close(S.inverse(S.mix(1450,10,-20,5)),[1450,10,-20,5]);});
test(()=>{const o=new S.Observer(8,.1,1,0);assert.equal(o.update(1.02,0),'duplicate');close(o.z,1);assert.equal(o.update(1,.2),'gap');assert.equal(o.valid,false);assert.equal(o.update(1,.21),'gap');});
test(()=>{const w=new S.ResidualWindow();for(let i=0;i<5;i++)w.add(.1,.2,.004);const value=w.consume(.3,1,.4,3,.02,.8);close(value,.302);close(w.consume(value,0,0,3,.02,.8),value);});
test(()=>{const w=new S.ResidualWindow();w.add(.1,.2,.004,true);close(w.consume(.3,100,1,3,.02,.8),.2988);});
test(()=>assert.throws(()=>P.validate({mass:NaN})));
test(()=>assert.throws(()=>P.validate({sensorZ:-.14,bottomZ:-.1})));
test(()=>assert.throws(()=>P.validate({unknown:1})));
test(()=>assert.throws(()=>S.simulate(P.defaults,'invalid')));
const runs={};
for(const scenario of S.scenarios){
  const run=S.simulate(P.defaults,scenario);runs[scenario]=run;
  test(()=>{assert.equal(run.arm_allowed,false);assert.equal(run.source_kind,'synthetic');assert.equal(run.rows.length,1501);for(const row of run.rows){for(const key of['h','hEst','x','y','xEst','yEst'])assert.ok(Number.isFinite(row[key]));assert.ok(row.h>=S.HGROUND-1e-9);close(S.inverse(row.motors),row.effective);row.residual.forEach((x,i)=>close(x,row.effective[i]-row.request[i]));}});
}
test(()=>close(runs.hover.metrics.heightRms,S.simulate(P.defaults).metrics.heightRms,0));
for(const key of['kill','imu-loss'])test(()=>{const run=runs[key];for(const row of run.rows.filter(r=>r.t>=8)){assert.equal(row.mode,'SIM_FAULT_LATCH');close(row.motors,[1000,1000,1000,1000],0);close(row.applied,[1000,1000,1000,1000],0);}});
for(const key of['land','radio-loss','flow-loss','range-loss'])test(()=>{const run=runs[key],touch=run.rows.filter(r=>r.touchdown);assert.ok(touch.length>0);for(let i=1;i<touch.length;i++)for(let m=0;m<4;m++)assert.ok(touch[i].motors[m]<=touch[i-1].motors[m]+1e-10);assert.equal(run.events.filter(x=>x.mode==='SIM_LAND').length,1);});
test(()=>{const r=runs['flow-loss'].rows.find(r=>Math.abs(r.t-8.02)<1e-9);assert.equal(r.flowDataOK,false);});
test(()=>{const run=runs['flow-loss'],firstInvalid=run.rows.findIndex(r=>!r.odomValid);assert.ok(firstInvalid>=0);assert.ok(run.rows.slice(firstInvalid).every(r=>!r.odomValid));});
test(()=>{assert.ok(runs.wind.metrics.xyRms>runs.hover.metrics.xyRms*5);});
test(()=>{const run=S.simulate({...P.defaults,geometryBias:.04});assert.ok(run.metrics.heightEstimatorRms>.03);});
test(()=>{const run=S.simulate({...P.defaults,gyroBiasZ:.01});assert.ok(Math.abs(run.rows.at(-1).anglesEst[2]-run.rows.at(-1).angles[2])>.2);});
test(()=>{const run=S.simulate({...P.defaults,flowBiasX:1});assert.ok(run.metrics.estimatorXyRms>runs.hover.metrics.estimatorXyRms*10);});
test(()=>{const run=S.simulate({...P.defaults,initialVx:.3,xyPos:0});assert.ok(Math.abs(run.rows.find(r=>r.t===3).vx)<.15);});
test(()=>{const run=S.simulate({...P.defaults,mass:.9});assert.ok(run.metrics.heightRms>runs.hover.metrics.heightRms*3);});
test(()=>{for(const run of Object.values(runs))for(const row of run.rows){if(row.touchdown||row.faultLatched){assert.equal(row.azFeedback,null);assert.equal(row.controllerActive,false);}else{assert.ok(Number.isFinite(row.azFeedback));assert.equal(row.controllerActive,true);}}});
const actualText=fs.readFileSync(require('node:path').join(__dirname,'../dist/actual-config.js'),'utf8');const actual=JSON.parse(actualText.replace(/^window\.LabActualConfig\s*=\s*/,'').replace(/;\s*$/,''));
test(()=>{assert.equal(actual.arm_allowed,false);assert.ok(Object.values(actual.measurement_required).every(x=>x===null));assert.ok(Object.values(actual.arming_validation_flags).every(x=>x===false));});
process.stdout.write(JSON.stringify({status:'PASS',parity_cases:parity,behavior_checks:checks,parameter_count:P.params.length,scenarios:S.scenarios.length,hover_metrics:runs.hover.metrics,scenario_final_modes:Object.fromEntries(Object.entries(runs).map(([k,v])=>[k,v.rows.at(-1).mode]))}));
