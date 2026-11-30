'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const P=require('../dist/parameters.js'),S=require('../dist/sim.js'),E=require('../dist/experiments.js');
const checks=[],examples=[];
function test(name,fn){fn();checks.push(name);}
const lesson=id=>E.lessons.find(x=>x.id===id);
for(const l of E.lessons.filter(x=>x.example))test('guided_response_'+l.id,()=>{
  const a=S.simulate({...P.defaults,...l.config},l.scenario),b=S.simulate({...a.cfg,...l.example},l.scenario),c=E.compare(a,b,l,l.signal);
  assert.ok(c.maxDelta>.0001,`${l.id}: invisible change`);assert.equal(c.changed.length,1);assert.ok(c.time>=E.windowFor(b,l).start);
  assert.ok(E.analyze(b,l).cards.every(x=>x.value===null||Number.isFinite(x.value)));
  examples.push({lesson:l.id,signal:l.signal,max_delta:c.maxDelta,unit:E.definitions[l.signal].unit,time:c.time});
});
test('fast_trace_250_hz_and_normal_50_hz',()=>{const r=S.simulate({...P.defaults,duration:10});assert.equal(r.fastRows.length,2501);assert.equal(r.rows.length,501);for(let i=1;i<r.fastRows.length;i++)assert.ok(Math.abs(r.fastRows[i].t-r.fastRows[i-1].t-.004)<1e-10);});
test('zero_acceleration_freefall_remains_finite',()=>{const r=S.simulate({...P.defaults,duration:10,accelNoise:0,mass:1.4,plantHover:1550});for(const row of r.rows)assert.ok([...row.q,...row.qEst,row.h,row.hEst].every(Number.isFinite));});
test('kill_command_instant_force_coasts',()=>{const r=S.simulate({...P.defaults,duration:10,faultAt:4},'kill'),rows=r.fastRows.filter(x=>x.t>=4),a=rows[0],b=rows[1];assert.deepEqual(a.motors,[1000,1000,1000,1000]);assert.deepEqual(a.applied,a.motors);assert.ok(a.force.every(x=>x>0));for(let i=0;i<4;i++)assert.ok(Math.abs(b.force[i]/a.force[i]-Math.exp(-.004/r.cfg.motorTau))<1e-10);});
for(const [scenario,axis]of[['impulse',0],['impulse-pitch',1],['impulse-yaw',2]])test('positive_axis_'+scenario,()=>{const r=S.simulate({...P.defaults,duration:10,faultAt:4,impulse:.04},scenario);assert.ok(E.nearest(r.fastRows,4.02).omega[axis]>.01);});
test('zero_step_with_estimator_error_is_not_a_step',()=>{const r=S.simulate({...P.defaults,duration:10,faultAt:4,heightSp:1,stepHeight:.08,geometryBias:.04},'step'),m=E.analyze(r,lesson('height'));assert.equal(m.cards[0].value,null);assert.equal(m.cards[1].value,null);});
test('known_answer_step_metrics_and_active_tick_denominator',()=>{
  const normal=[{t:3.98,h:1,hSp:1},{t:4,h:1,hSp:2},{t:4.2,h:1.1,hSp:2},{t:4.8,h:1.9,hSp:2},{t:5,h:2.1,hSp:2}].map(r=>({...r,mode:'SIM_LOCAL_HOLD'}));
  const r={cfg:{faultAt:4,duration:5},scenario:'step',rows:normal,fastRows:[{t:4,controllerActive:true,limited:true},{t:4.004,controllerActive:true,limited:false},{t:4.008,controllerActive:false,limited:true}]};
  const m=E.analyze(r,lesson('height'));assert.ok(Math.abs(m.cards[0].value-.6)<1e-12);assert.ok(Math.abs(m.cards[1].value-10)<1e-12);assert.equal(m.cards[3].value,50);
  r.rows.at(-1).mode='SIM_LAND';assert.equal(E.analyze(r,lesson('height')).cards[0].value,null);assert.equal(E.analyze(r,lesson('height')).cards[1].value,null);
  r.fastRows.forEach(x=>x.controllerActive=false);assert.equal(E.analyze(r,lesson('height')).cards[3].value,null);
});
test('settle_rejects_land_even_when_controller_active',()=>{const r=S.simulate({...P.defaults,duration:10,faultAt:4},'land');assert.equal(E.analyze(r,lesson('rate'),'roll').cards[2].value,null);});
test('event_outside_duration_has_no_response_kpi',()=>{const r=S.simulate({...P.defaults,duration:10,faultAt:20},'impulse');const m=E.analyze(r,lesson('rate'));assert.equal(m.noEvent,true);assert.equal(m.cards.length,0);});
test('changed_stimulus_is_flagged_as_different_conditions',()=>{const a=S.simulate({...P.defaults,duration:10,faultAt:4},'impulse'),b=S.simulate({...a.cfg,impulse:.04},'impulse');assert.equal(E.compare(a,b,lesson('rate'),'roll').compatible,false);});
const report={status:'PASS',checks:checks.length,cases:checks,examples};fs.writeFileSync(path.join(__dirname,'../artifacts/experiment_checks.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
