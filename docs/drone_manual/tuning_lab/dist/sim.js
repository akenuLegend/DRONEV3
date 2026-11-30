(function(root){
  'use strict';
  const G=9.81, DEG=Math.PI/180, DT=.001, STOP=1000, HGROUND=.025, VREF=11.6, MREF=.68;
  const P=typeof module!=='undefined'&&module.exports?require('./parameters.js'):root.LabParameters;
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  const norm=v=>Math.hypot(...v), add=(a,b)=>a.map((x,i)=>x+b[i]), scale=(a,s)=>a.map(x=>x*s);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const mv=(r,v)=>r.map(row=>row.reduce((s,x,i)=>s+x*v[i],0));
  const transpose=r=>r[0].map((_,i)=>r.map(row=>row[i]));
  const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
  const cap=(v,max)=>norm(v)>max?scale(v,max/norm(v)):v.slice();
  const slew=(value,previous,step)=>previous+clamp(value-previous,-step,step);
  const vslew=(v,previous,step)=>add(previous,cap(v.map((x,i)=>x-previous[i]),step));
  function qmul(a,b){const[w,x,y,z]=a,[s,u,v,t]=b;return[w*s-x*u-y*v-z*t,w*u+x*s+y*t-z*v,w*v-x*t+y*s+z*u,w*t+x*v-y*u+z*s];}
  function qnormal(q){const n=norm(q);if(!Number.isFinite(n)||n<1e-12)throw Error('Quaternion không hợp lệ');return scale(q,1/n);}
  function qeuler(phi=0,theta=0,psi=0){return qmul(qmul([Math.cos(psi/2),0,0,Math.sin(psi/2)],[Math.cos(theta/2),0,Math.sin(theta/2),0]),[Math.cos(phi/2),Math.sin(phi/2),0,0]);}
  function qmatrix(q){const[w,x,y,z]=qnormal(q);return[[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]];}
  function euler(q){const r=qmatrix(q);return[Math.atan2(r[2][1],r[2][2]),Math.asin(clamp(-r[2][0],-1,1)),Math.atan2(r[1][0],r[0][0])];}
  function qstep(q,w,dt){return qnormal(add(q,scale(qmul(q,[0,...w]),.5*dt)));}
  function attitudeStep(q,gyro,accel,dt,gain,weight){const n=norm(accel);if(n<1e-12)throw Error('Accel không hợp lệ');const gb=mv(transpose(qmatrix(q)),[0,0,1]);const correction=scale(cross(scale(accel,1/n),gb),gain*clamp(weight,0,1));return qstep(q,add(gyro,correction),dt);}
  function geometry(range,q,sensor,bottom,omega){const r=qmatrix(q),hSensor=range*r[2][2],z=hSensor-mv(r,sensor)[2];return{hSensor,z,hBottom:z+mv(r,bottom)[2],vRotation:mv(r,cross(omega,bottom))[2]};}
  function flowVelocity(raw,bias,s,k,omega,sensor,height,yaw){const u=s.map(row=>row.reduce((a,x,j)=>a+x*(raw[j]-bias[j])*.01,0)),kr=k.map(row=>row.reduce((a,x,j)=>a+x*omega[j],0)),lever=cross(omega,sensor);const vb=u.map((x,i)=>height*(x-kr[i])-lever[i]);return[Math.cos(yaw)*vb[0]-Math.sin(yaw)*vb[1],Math.sin(yaw)*vb[0]+Math.cos(yaw)*vb[1]];}
  function accelToAngles(af,al,az){const a=G+az;if(a<=0)throw Error('Gia tốc ngoài model');return[-Math.atan2(al,Math.hypot(a,af)),Math.atan2(af,a)];}
  function anglesToAccel(roll,pitch,az){const a=G+az;return[a*Math.tan(pitch),-a*Math.tan(roll)/Math.cos(pitch)];}
  function collective(hover,kc,az,ct){return hover+kc*((G+az)/ct-G);}
  function collectiveAccel(hover,kc,effective,ct){return ct*(G+(effective-hover)/kc)-G;}
  function mix(c,r,p,y){return[c+r-p+y,c-r-p-y,c-r+p+y,c+r+p-y];}
  function inverse(m){const[a,b,c,d]=m;return[(a+b+c+d)/4,(a-b-c+d)/4,(-a-b+c+d)/4,(a-b+c-d)/4];}
  function allocate(c,r,p,y,lo,hi,previous=null,slewRate=null,dt=null){
    if(hi<=lo)throw Error('Bounds motor không hợp lệ');
    let rp=[r-p,-r-p,-r+p,r+p];const width=hi-lo,span=Math.max(...rp)-Math.min(...rp),rpScale=span>0?Math.min(1,width/span):1;rp=scale(rp,rpScale);
    const signs=[1,-1,1,-1];let ymin=-Infinity,ymax=Infinity;
    for(let i=0;i<4;i++)for(let j=0;j<i;j++){const a=rp[i]-rp[j],b=signs[i]-signs[j];if(b){const bounds=[(-width-a)/b,(width-a)/b].sort((a,b)=>a-b);ymin=Math.max(ymin,bounds[0]);ymax=Math.min(ymax,bounds[1]);}}
    const ya=clamp(y,ymin,ymax),offsets=rp.map((x,i)=>x+signs[i]*ya),ca=clamp(c,Math.max(...offsets.map(x=>lo-x)),Math.min(...offsets.map(x=>hi-x)));
    const allocated=offsets.map(x=>ca+x);let final=allocated.map(x=>clamp(Math.round(x),lo,hi));
    if(previous){if(!(dt>0)||!(slewRate>=0))throw Error('Slew dt/rate không hợp lệ');final=final.map((x,i)=>clamp(slew(x,previous[i],slewRate*dt),lo,hi));}
    const effective=inverse(final),requested=[c,r,p,y];return{allocated,final,effective,residual:effective.map((x,i)=>x-requested[i]),rpScale};
  }
  class Observer{
    constructor(omega,gap,z,t=0){this.omega=omega;this.gap=gap;this.z=z;this.v=0;this.t=t;this.valid=true;}
    update(z,t){const dt=t-this.t;if(dt<=0)return'duplicate';if(dt>this.gap||!this.valid){this.valid=false;return'gap';}const pred=this.z+this.v*dt,res=z-pred,lam=Math.exp(-this.omega*dt);this.z=pred+(1-lam*lam)*res;this.v+=(1-lam)**2/dt*res;this.t=t;return'updated';}
    predict(t){return[this.z+this.v*(t-this.t),this.v];}
  }
  function awStep(i,ki,error,kaw,effective,request,dt,imax,allow=true){return clamp(i+((allow?ki*error:0)+kaw*(effective-request))*dt,-imax,imax);}
  class ResidualWindow{
    constructor(){this.sum=0;this.loss=false;}
    add(feedback,held,dt,loss=false){this.sum+=(feedback-held)*dt;this.loss||=loss;}
    consume(i,ki,error,kaw,dt,imax,allow=true){const out=clamp(i+((allow&&!this.loss)?ki*error*dt:0)+kaw*this.sum,-imax,imax);this.sum=0;this.loss=false;return out;}
  }
  function rng(seed){let state=seed>>>0,spare=null;const uniform=()=>{state=(1664525*state+1013904223)>>>0;return(state+.5)/4294967296;};return()=>{if(spare!==null){const x=spare;spare=null;return x;}const a=Math.sqrt(-2*Math.log(uniform())),b=2*Math.PI*uniform();spare=a*Math.sin(b);return a*Math.cos(b);};}
  const scenarios=['hover','step','wind','impulse','impulse-pitch','impulse-yaw','flow-loss','range-loss','radio-loss','imu-loss','kill','land'];
  function simulate(input,scenario='hover',seed=20261003){
    const cfg=P.validate(input);if(!scenarios.includes(scenario))throw Error('Kịch bản không hợp lệ');
    const random=rng(seed),events=[],rows=[],fastRows=[],sensor=[cfg.sensorX,cfg.sensorY,cfg.sensorZ],sensorEst=[cfg.sensorX,cfg.sensorY,cfg.sensorZ+cfg.geometryBias],bottom=[0,0,cfg.bottomZ];
    const initialZ=cfg.heightSp-cfg.bottomZ,plant={q:qeuler(),omega:[0,0,0],pos:[0,0,initialZ],vel:[cfg.initialVx,cfg.initialVy,0],accel:[0,0,0]};
    let qEst=qeuler(),gyro=[0,0,0],eEst=[0,0,0],velocity=[cfg.initialVx,cfg.initialVy],position=[0,0],filteredBody=[cfg.initialVx,cfg.initialVy],lastV=null,lastFlow=null,odomValid=true,uncertainty=0;
    const observer=new Observer(cfg.observerOmega,cfg.gapMax/1000,initialZ,-DT), windows=[new ResidualWindow(),new ResidualWindow(),new ResidualWindow()];
    let heightEst=cfg.heightSp,vzEst=0,lastRange=0,flowBad=0,baroZ=initialZ,baroOffset=-.08,baroRaw=initialZ+.08,baroAligned=0,lastBaro=0,rangePrimary=true,fallbackObserver=null;
    let mode='SIM_LOCAL_HOLD',reason='Hover khởi tạo giả định; origin W=(0,0) đã capture một lần.',landFirst=null,landTarget=null,touchdown=false,faultLatched=false;
    let targetHeight=cfg.heightSp,angleSp=[0,0,cfg.yawSp*DEG],rateSp=[0,0,0],previousGyro=[0,0,0],deriv=[0,0,0],rateI=[0,0,0],velocityI=[0,0,0],velSp=[0,0,0],vzBottomSp=0,velError=[0,0,0],accRaw=[0,0,0],accAccepted=[0,0,0];
    let request=[cfg.hoverEst,0,0,0],output=allocate(...request,cfg.pwmMin,cfg.pwmMax),final=output.final.slice(),pwm=final.slice(),applied=final.slice(),force=[MREF*G/4,MREF*G/4,MREF*G/4,MREF*G/4];
    let azFeedback=0,rpLoss=false,limited=false,totalLimited=0,rateTicks=0,lastSample=0,lastSampleValid=false,latestFlowFrameOK=false,acceptedSamples=0,rejectedSamples=0,integralsPeak=[0,0,0],sensorQueue=[],actQueue=[],sensorCursor=0,actCursor=0,nextSensor=0,nextPwm=0,nextBaro=0,eventActivated=false;
    const bTrue=cfg.plantHover+cfg.voltageSlope*(VREF-cfg.voltage),hoverEst=cfg.hoverEst+cfg.voltageComp*(VREF-cfg.voltage),kTrue=cfg.thrustSlope/4,baseForce=MREF*G/4,armXY=cfg.arm/Math.SQRT2;
    const coords=[[armXY,armXY],[armXY,-armXY],[-armXY,-armXY],[-armXY,armXY]].map(v=>[v[0]-cfg.cgX,v[1]-cfg.cgY,0]);
    const kTrueFlow=[[0,.42,0],[.38,0,0]],sEst=[[cfg.s00,cfg.s01],[cfg.s10,cfg.s11]],kEst=[[cfg.k00,cfg.k01,cfg.k02],[cfg.k10,cfg.k11,cfg.k12]];
    const logEvent=(t,newMode,message)=>events.push({t,mode:newMode,message});
    logEvent(0,mode,reason);
    function land(t,why){if(mode==='SIM_LAND'||touchdown||faultLatched)return;mode='SIM_LAND';landFirst=t;landTarget=heightEst;reason=why;logEvent(t,mode,why);}
    function kill(t,why){if(faultLatched)return;mode='SIM_FAULT_LATCH';faultLatched=true;reason=why;final=[STOP,STOP,STOP,STOP];pwm=final.slice();applied=final.slice();actQueue=[];actCursor=0;rateI=[0,0,0];velocityI=[0,0,0];logEvent(t,mode,why);}
    const count=Math.round(cfg.duration/DT);
    for(let n=0;n<=count;n++){
      const t=n*DT,rTrue=qmatrix(plant.q),ctEst=qmatrix(qEst)[2][2],ea=euler(plant.q),hTrue=plant.pos[2]+mv(rTrue,bottom)[2];
      const active=t>=cfg.faultAt&&t<cfg.faultAt+cfg.faultDuration;
      if(!eventActivated&&t>=cfg.faultAt&&scenario!=='hover'){
        eventActivated=true;
        if(scenario==='step'){targetHeight=clamp(cfg.heightSp+cfg.stepHeight,.8,1);logEvent(t,mode,'Bước setpoint cao độ → '+targetHeight.toFixed(2)+' m.');}
        else if(scenario==='land'||scenario==='radio-loss')land(t,scenario==='land'?'Lệnh LAND mô phỏng.':'Radio loss mô phỏng → LAND, không giữ lệnh cũ.');
        else if(scenario==='kill'||scenario==='imu-loss')kill(t,scenario==='kill'?'KILL mô phỏng: stop tức thì, bypass slew, latch.':'IMU fault mô phỏng: stop tức thì, latch.');
        else logEvent(t,mode,({wind:'Bật gia tốc gió ngang.',impulse:'Bắt đầu xung moment roll 0.2 s.','impulse-pitch':'Bắt đầu xung moment pitch 0.2 s.','impulse-yaw':'Bắt đầu xung moment yaw 0.2 s.','flow-loss':'Ngắt frame flow synthetic.','range-loss':'Ngắt range synthetic.'})[scenario]);
      }
      // One new IMU sample at 1 kHz. Specific force includes actual dynamics.
      gyro=plant.omega.map((x,i)=>x+[cfg.gyroBiasX,cfg.gyroBiasY,cfg.gyroBiasZ][i]+cfg.gyroNoise*random());
      const specific=mv(transpose(rTrue),add(plant.accel,[0,0,G])).map((x,i)=>x+([cfg.accelBiasX,cfg.accelBiasY,0][i])+cfg.accelNoise*random());
      if(!faultLatched){const magnitude=norm(specific),weight=clamp(1-Math.abs(magnitude-G)/cfg.accNormGate,0,1);qEst=magnitude<1e-9?qstep(qEst,gyro,DT):attitudeStep(qEst,gyro,specific,DT,cfg.attGain,weight);}eEst=euler(qEst);
      if(t+1e-9>=nextSensor){
        nextSensor+=1/cfg.sensorHz;
        const sensorZ=plant.pos[2]+mv(rTrue,sensor)[2],range=sensorZ/rTrue[2][2]+cfg.rangeBias+cfg.rangeNoise*random(),bodyV=mv(transpose(rTrue),plant.vel),lever=cross(plant.omega,sensor);
        const optical=[(bodyV[0]+lever[0])/Math.max(.01,sensorZ),(bodyV[1]+lever[1])/Math.max(.01,sensorZ)].map((x,i)=>x+kTrueFlow[i].reduce((s,k,j)=>s+k*plant.omega[j],0));
        const raw=[-optical[1]/.9/.01,optical[0]/1.1/.01].map((x,i)=>x+[cfg.flowBiasX,cfg.flowBiasY][i]+cfg.flowNoise*random());
        sensorQueue.push({sample:t,receive:t+cfg.latency/1000,q:qEst.slice(),omega:gyro.slice(),range,raw,rangeOK:!(scenario==='range-loss'&&active),flowOK:!(scenario==='flow-loss'&&active)});
      }
      while(sensorCursor<sensorQueue.length&&sensorQueue[sensorCursor].receive<=t+1e-9){
        const f=sensorQueue[sensorCursor++],age=t-f.sample,ct=qmatrix(f.q)[2][2],geo=geometry(f.range,f.q,sensorEst,bottom,f.omega);
        const primaryBefore=rangePrimary,rangeOK=f.rangeOK&&age<=cfg.ageMax/1000&&f.range>=cfg.rangeMin&&f.range<=cfg.rangeMax&&ct>=Math.cos(cfg.rangeTiltGate*DEG)&&Math.abs(geo.z-observer.predict(f.sample)[0])<=cfg.rangeInnovation;
        lastSample=f.sample;lastSampleValid=rangeOK;
        if(rangeOK&&observer.valid){const result=observer.update(geo.z,f.sample);if(result==='updated'){lastRange=f.sample;acceptedSamples++;}else if(result==='gap'){rejectedSamples++;land(t,'Gap range vượt integration budget; dùng baro để LAND.');}rangePrimary=result!=='gap';}
        else{rejectedSamples++;rangePrimary=false;}
        const flowOK=rangeOK&&f.flowOK;latestFlowFrameOK=flowOK;
        if(flowOK){
          const vWorld=flowVelocity(f.raw,[0,0],sEst,kEst,f.omega,sensorEst,geo.hSensor,euler(f.q)[2]),yaw=euler(f.q)[2],vBody=[Math.cos(yaw)*vWorld[0]+Math.sin(yaw)*vWorld[1],-Math.sin(yaw)*vWorld[0]+Math.cos(yaw)*vWorld[1]];
          const sampleDt=lastFlow===null?1/cfg.sensorHz:f.sample-lastFlow;
          if(sampleDt>0){
            const alpha=1-Math.exp(-sampleDt/cfg.flowTau);filteredBody=filteredBody.map((x,i)=>x+alpha*(vBody[i]-x));velocity=[Math.cos(yaw)*filteredBody[0]-Math.sin(yaw)*filteredBody[1],Math.sin(yaw)*filteredBody[0]+Math.cos(yaw)*filteredBody[1]];
            if(lastV!==null&&odomValid){if(sampleDt>cfg.gapMax/1000){odomValid=false;land(t,'Gap flow: displacement chưa quan sát; origin cũ không tự reacquire.');}else{position=position.map((x,i)=>x+.5*(lastV[i]+velocity[i])*sampleDt);uncertainty+=cfg.flowBiasBound*sampleDt;}}
            lastV=velocity.slice();lastFlow=f.sample;
          }
        }
        if(primaryBefore&&!rangePrimary&&mode!=='SIM_LAND'&&!faultLatched){/* health policy below owns elapsed time */}
      }
      if(t+1e-9>=nextBaro){
        const dtBaro=t-lastBaro;nextBaro+=.04;lastBaro=t;baroRaw=plant.pos[2]+.08+cfg.baroDrift*t+cfg.baroNoise*random();
        if(rangePrimary&&t-lastRange<=cfg.coast/1000&&Math.abs(observer.v)<.25){const alpha=1-Math.exp(-Math.max(0,dtBaro)/cfg.baroAlignTau);baroOffset+=alpha*(observer.predict(t)[0]-baroRaw-baroOffset);baroAligned++;}baroZ=baroRaw+baroOffset;
        if(fallbackObserver)fallbackObserver.update(baroZ,t);
      }
      const rangeAge=t-lastRange,flowAge=lastFlow===null?t:t-lastFlow,flowDataOK=latestFlowFrameOK&&lastFlow!==null&&flowAge<=cfg.ageMax/1000&&lastSampleValid;
      flowBad=flowDataOK?0:flowBad+DT;
      const rangeHealthy=observer.valid&&rangeAge<=cfg.coast/1000;
      if(rangeHealthy){[heightEst,vzEst]=observer.predict(t);heightEst+=mv(qmatrix(qEst),bottom)[2];}
      else{
        if(!fallbackObserver){fallbackObserver=new Observer(Math.min(5,cfg.observerOmega),.2,baroZ,t);fallbackObserver.v=observer.v;}
        [heightEst,vzEst]=fallbackObserver.predict(t);heightEst+=mv(qmatrix(qEst),bottom)[2];rangePrimary=false;
        if(baroAligned>=10)land(t,'Range hết coast budget → baro aligned offset frozen, LAND tạm.');else kill(t,'Height mất và baro chưa đủ confidence; fatal stop mô phỏng.');
      }
      if(flowBad>=cfg.flowLoss/1000)land(t,'Flow data mất đủ duration → level và LAND.');
      if(uncertainty>cfg.uncertaintyMax)land(t,'Uncertainty local vượt bias budget → LAND.');
      if(norm(position)>cfg.localRadius)land(t,'Radius estimate vượt budget local → LAND; không phải geofence thật.');
      if(qmatrix(qEst)[2][2]<Math.cos(30*DEG))kill(t,'Tilt vượt envelope teaching 30° → fatal stop mô phỏng.');
      // Outer PI 50 Hz consumes 250 Hz residual windows exactly once.
      if(n%20===0&&!faultLatched&&!touchdown){
        const outerDt=.02;
        for(let i=0;i<3;i++)velocityI[i]=windows[i].consume(velocityI[i],i===2?cfg.zKi:cfg.xyKi,velError[i],cfg.awVelocity,outerDt,cfg.velocityImax,i===2||flowDataOK&&odomValid&&mode==='SIM_LOCAL_HOLD');
        if(mode==='SIM_LAND'){landTarget=Math.max(HGROUND,(landTarget===null?heightEst:landTarget)-cfg.vzDown*outerDt);targetHeight=landTarget;}
        const requestedVelocity=mode==='SIM_LOCAL_HOLD'?cap([cfg.xyPos*(cfg.xSp-position[0]),cfg.xyPos*(cfg.ySp-position[1])],cfg.vxyMax):[0,0];
        const xySp=vslew(requestedVelocity,velSp.slice(0,2),cfg.accelXY*outerDt);
        const bottomRotation=mv(qmatrix(qEst),cross(gyro,bottom))[2];vzBottomSp=slew(clamp(cfg.zPos*(targetHeight-heightEst),-cfg.vzDown,cfg.vzUp),vzBottomSp,cfg.accelZ*outerDt);
        velSp=[...xySp,vzBottomSp-bottomRotation];velError=[velSp[0]-velocity[0],velSp[1]-velocity[1],velSp[2]-vzEst];
        accRaw=velError.map((x,i)=>(i===2?cfg.zKp:cfg.xyKp)*x+velocityI[i]);
        if(mode!=='SIM_LOCAL_HOLD'||!flowDataOK||!odomValid){accRaw[0]=0;accRaw[1]=0;velocityI[0]=0;velocityI[1]=0;}
        const xyAccepted=vslew(cap(accRaw.slice(0,2),cfg.accelXY),accAccepted.slice(0,2),cfg.accelSlew*outerDt),azAccepted=slew(clamp(accRaw[2],-cfg.accelZ,cfg.accelZ),accAccepted[2],cfg.accelSlew*outerDt);accAccepted=[...xyAccepted,azAccepted];
        const yaw=eEst[2],af=Math.cos(yaw)*xyAccepted[0]+Math.sin(yaw)*xyAccepted[1],al=-Math.sin(yaw)*xyAccepted[0]+Math.cos(yaw)*xyAccepted[1];let [roll,pitch]=accelToAngles(af,al,azAccepted);
        const totalTilt=Math.acos(clamp(Math.cos(roll)*Math.cos(pitch),-1,1));
        if(totalTilt>cfg.tiltMax*DEG){const factor=Math.tan(cfg.tiltMax*DEG)/Math.max(1e-12,Math.hypot(af,al)/(G+azAccepted));[roll,pitch]=accelToAngles(af*factor,al*factor,azAccepted);}
        const rp=vslew([roll,pitch],angleSp.slice(0,2),cfg.tiltSlew*DEG*outerDt);angleSp=[...rp,cfg.yawSp*DEG];
        // Convex thrust-vector cone recheck after angle slew (both axes move).
        if(Math.cos(angleSp[0])*Math.cos(angleSp[1])<Math.cos(cfg.tiltMax*DEG)){const f=cfg.tiltMax*DEG/Math.hypot(angleSp[0],angleSp[1]);angleSp[0]*=f;angleSp[1]*=f;}
      }
      if(n%4===0){
        const rateDt=.004;limited=false;
        if(faultLatched){final=[STOP,STOP,STOP,STOP];request=[STOP,0,0,0];}
        else if(touchdown){final=final.map(x=>Math.max(STOP,x-cfg.pwmSlew*rateDt));request=[STOP,0,0,0];rateI=[0,0,0];velocityI=[0,0,0];}
        else{
          rateTicks++;const rTarget=angleSp.map((a,i)=>clamp(cfg[['angle_r','angle_p','angle_y'][i]]*wrap(a-eEst[i]),-cfg.rateMax,cfg.rateMax));rateSp=rateSp.map((x,i)=>slew(rTarget[i],x,cfg.rateSlew*rateDt));
          const alpha=1-Math.exp(-rateDt/cfg.dTau);deriv=deriv.map((x,i)=>x+alpha*((gyro[i]-previousGyro[i])/rateDt-x));previousGyro=gyro.slice();
          const error=rateSp.map((x,i)=>x-gyro[i]),moments=error.map((x,i)=>cfg[['kp_r','kp_p','kp_y'][i]]*x+rateI[i]-cfg[['kd_r','kd_p','kd_y'][i]]*deriv[i]);
          request=[collective(hoverEst,cfg.kcEst,accAccepted[2],Math.max(.1,qmatrix(qEst)[2][2])),...moments];output=allocate(...request,cfg.pwmMin,cfg.pwmMax,final,cfg.pwmSlew,rateDt);
          const quantum=1e6/(65536*cfg.pwmHz),lower=Math.ceil(cfg.pwmMin/quantum)*quantum,upper=Math.floor(cfg.pwmMax/quantum)*quantum;
          final=output.final.map(x=>clamp(Math.round(x/quantum)*quantum,lower,upper));output.effective=inverse(final);output.residual=output.effective.map((x,i)=>x-request[i]);
          const quantizationTolerance=.5+.5*quantum+1e-9;
          rpLoss=[0,1,2].some(i=>Math.abs(output.residual[i])>quantizationTolerance);limited=output.residual.some(x=>Math.abs(x)>quantizationTolerance);if(limited)totalLimited++;
          rateI=rateI.map((x,i)=>awStep(x,cfg[['ki_r','ki_p','ki_y'][i]],error[i],cfg.awRate,output.effective[i+1],request[i+1],rateDt,cfg.rateImax,true));
          azFeedback=collectiveAccel(hoverEst,cfg.kcEst,output.effective[0],qmatrix(qEst)[2][2]);
          const [afb,alb]=anglesToAccel(angleSp[0],angleSp[1],azFeedback),yaw=eEst[2],feedback=[Math.cos(yaw)*afb-Math.sin(yaw)*alb,Math.sin(yaw)*afb+Math.cos(yaw)*alb,azFeedback];
          for(let i=0;i<3;i++)windows[i].add(feedback[i],accRaw[i],rateDt,i===2?Math.abs(output.residual[0])>quantizationTolerance:rpLoss||!flowDataOK||!odomValid);
          integralsPeak=integralsPeak.map((x,i)=>Math.max(x,Math.abs(rateI[i])));
        }
      }
      if(t+1e-9>=nextPwm){
        nextPwm+=1/cfg.pwmHz;
        // Cadence latch of the duty-quantized final command; applied delay is separate.
        pwm=final.slice();
        actQueue.push({t:t+cfg.commandDelay/1000,pulse:pwm.slice()});
      }
      while(actCursor<actQueue.length&&actQueue[actCursor].t<=t+1e-9)applied=actQueue[actCursor++].pulse;
      if(faultLatched){applied=[STOP,STOP,STOP,STOP];}
      const targetForce=applied.map(x=>x<=STOP?0:Math.max(0,baseForce+kTrue*(x-bTrue))),fm=1-Math.exp(-DT/cfg.motorTau);force=force.map((x,i)=>x+fm*(targetForce[i]-x));
      const totalForce=force.reduce((s,x)=>s+x,0),thrustW=mv(rTrue,[0,0,totalForce/cfg.mass]),wind=scenario==='wind'&&t>=cfg.faultAt?[cfg.windX,cfg.windY,0]:[0,0,0];
      plant.accel=thrustW.map((x,i)=>x-(i===2?G:0)-cfg.linearDrag*plant.vel[i]+wind[i]);
      const torque=[0,0,0];for(let i=0;i<4;i++){torque[0]+=coords[i][1]*force[i];torque[1]-=coords[i][0]*force[i];torque[2]+=[1,-1,1,-1][i]*cfg.yawArm*force[i];}
      if(scenario.startsWith('impulse')&&t>=cfg.faultAt&&t<cfg.faultAt+.2)torque[scenario==='impulse-pitch'?1:scenario==='impulse-yaw'?2:0]+=cfg.impulse;
      const inertia=[cfg.ix,cfg.iy,cfg.iz],gyroscopic=cross(plant.omega,plant.omega.map((x,i)=>x*inertia[i]));
      const omegaDot=torque.map((x,i)=>(x-gyroscopic[i])/inertia[i]-cfg.angularDrag*plant.omega[i]);
      if(n%4===0){
        const eff=inverse(final);fastRows.push({t,mode,angles:ea,anglesEst:eEst.slice(),angleSp:angleSp.slice(),omega:plant.omega.slice(),gyro:gyro.slice(),rateSp:rateSp.slice(),request:request.slice(),effective:eff,residual:eff.map((x,i)=>x-request[i]),motors:final.slice(),applied:applied.slice(),force:force.slice(),rateI:rateI.slice(),controllerActive:!faultLatched&&!touchdown,limited});
      }
      if(n%20===0){
        const eff=inverse(final),trueTilt=Math.acos(clamp(rTrue[2][2],-1,1));
        rows.push({t,mode,reason,h:hTrue,hEst:heightEst,hSp:targetHeight,z:plant.pos[2],vz:plant.vel[2],vzEst,x:plant.pos[0],y:plant.pos[1],xEst:position[0],yEst:position[1],vx:plant.vel[0],vy:plant.vel[1],vxEst:velocity[0],vyEst:velocity[1],angles:ea,anglesEst:eEst.slice(),angleSp:angleSp.slice(),omega:plant.omega.slice(),rateSp:rateSp.slice(),q:plant.q.slice(),qEst:qEst.slice(),request:request.slice(),effective:eff,residual:eff.map((x,i)=>x-request[i]),motors:final.slice(),applied:applied.slice(),force:force.slice(),rateI:rateI.slice(),velocityI:velocityI.slice(),accRaw:accRaw.slice(),accAccepted:accAccepted.slice(),controllerActive:!faultLatched&&!touchdown,azFeedback:!faultLatched&&!touchdown?azFeedback:null,rangeAge,flowAge,sampleAge:t-lastSample,flowDataOK,rangeHealthy,odomValid,uncertainty,tilt:trueTilt,rpLoss,heightSource:rangeHealthy?'range':'baro fallback',touchdown,faultLatched});
      }
      if(n===count)break;
      plant.vel=add(plant.vel,scale(plant.accel,DT));plant.pos=add(plant.pos,scale(plant.vel,DT));plant.omega=add(plant.omega,scale(omegaDot,DT));plant.q=qstep(plant.q,plant.omega,DT);
      const nextBottom=plant.pos[2]+mv(qmatrix(plant.q),bottom)[2];
      if(nextBottom<=HGROUND){
        plant.pos[2]+=HGROUND-nextBottom;plant.vel=[0,0,0];plant.omega=scale(plant.omega,.95);
        if(!touchdown){touchdown=true;if(!faultLatched){mode='SIM_TOUCHDOWN';reason='Contact sàn trong plant giả định: motor chỉ giảm, PID/mixer tắt.';logEvent(t+DT,mode,reason);}else logEvent(t+DT,mode,'Plant chạm sàn sau fatal stop; không mô phỏng va đập/phá hủy.');}
      }
      if(!Number.isFinite(norm(plant.pos))||norm(plant.omega)>500)throw Error('Plant ngoài miền số; giảm demand/gain hoặc tăng quán tính.');
    }
    const steady=rows.filter(r=>r.t>=2),rms=values=>Math.sqrt(values.reduce((s,x)=>s+x*x,0)/Math.max(1,values.length)),p95=values=>values.slice().sort((a,b)=>a-b)[Math.floor((values.length-1)*.95)]||0;
    const heightError=steady.map(r=>r.h-r.hSp),radius=steady.map(r=>Math.hypot(r.x-cfg.xSp,r.y-cfg.ySp)),estError=steady.map(r=>Math.hypot(r.x-r.xEst,r.y-r.yEst));
    const metrics={heightRms:rms(heightError),heightP95:p95(heightError.map(Math.abs)),xyRms:rms(radius),xyP95:p95(radius),estimatorXyRms:rms(estError),heightEstimatorRms:rms(steady.map(r=>r.h-r.hEst)),limitedFraction:totalLimited/rateTicks,maxTilt:Math.max(...rows.map(r=>r.tilt))/DEG,maxRateI:Math.max(...integralsPeak),maxHeight:Math.max(...rows.map(r=>r.h)),window:[2,cfg.duration],sampleCount:steady.length,acceptedSamples,rejectedSamples};
    return{schema:'drone_tuning_sim_v1',simulator_version:'1.1',source_kind:'synthetic',design_version:'1.0',arm_allowed:false,seed,scenario,cfg,rows,fastRows,events,metrics,limitations:['educational uncalibrated local plant','hover initialized after synthetic liftoff','teaching fault modes; no production ARM/parser/touchdown detection','no anchor/history replay','no electrical/thermal/ESC validation']};
  }
  const api={G,DEG,STOP,HGROUND,DT,scenarios,clamp,cross,mv,transpose,qmul,qnormal,qeuler,qmatrix,euler,qstep,attitudeStep,geometry,flowVelocity,accelToAngles,anglesToAccel,collective,collectiveAccel,mix,inverse,allocate,Observer,awStep,ResidualWindow,simulate};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.DroneSim=api;
})(typeof globalThis!=='undefined'?globalThis:this);
