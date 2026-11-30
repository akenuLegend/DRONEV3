(function(root){
  'use strict';
  const P=typeof module!=='undefined'&&module.exports?require('./parameters.js'):root.LabParameters;
  const common={duration:20,faultAt:4};
  const lessons=[
    {id:'rate',name:'01 · Rate PID — chống nhiễu moment',scenario:'impulse',config:{...common,impulse:.04},keys:['kp_r','ki_r','kd_r','dTau','angle_r','rateImax'],signal:'roll',span:4,view:'front',example:{kp_r:100},exampleText:'Thử P roll: 55 → 100',instruction:'Một xung moment roll tác động trong 0.2 s. Đổi P, D từng lần và so đáp ứng A/B.',observe:'Quan sát độ nghiêng cực đại, thời gian trở về cân bằng và lệnh motor trái/phải. P mạnh hơn có thể chống nhiễu nhanh hơn nhưng cũng tăng dao động khi có trễ.',why:'Ở hover yên, sai số rate gần 0 nên đổi gain thường khó nhìn thấy. Xung moment tạo sai số để bộ PID phải phản ứng.'},
    {id:'height',name:'02 · Độ cao — bám bước lệnh',scenario:'step',config:common,keys:['zPos','zKp','zKi','hoverEst','kcEst','vzUp','accelZ','observerOmega'],signal:'height',span:8,view:'side',example:{zPos:1.6},exampleText:'Thử height P: 0.8 → 1.6',instruction:'Setpoint cao độ đáy tăng 8 cm tại t=4 s. Đổi position P sau khi vòng vận tốc đã ổn.',observe:'So thời gian đi từ 10% đến 90% bước lệnh, phần vượt lố và sai số còn lại. Nếu motor bị giới hạn, tăng gain không tạo thêm lực.',why:'h_sp ở bài hover cũng là cao độ khởi tạo. Bài bước lệnh giữ cùng trạng thái ban đầu rồi mới đổi target, vì vậy đáp ứng quá độ sẽ hiện rõ.'},
    {id:'xy',name:'03 · Giữ XY — chống gió ngang',scenario:'wind',config:{...common,duration:30},keys:['xyPos','xyKp','xyKi','tiltMax','accelXY','flowTau'],signal:'radius',span:16,view:'top',example:{xyKp:3},exampleText:'Thử velocity P: 1.5 → 3',instruction:'Gió ngang giả định bật tại t=4 s và giữ tới hết lượt. Đổi velocity P trước, rồi position P.',observe:'So quãng trôi lớn nhất, vận tốc và góc nghiêng bù gió. Giới hạn tilt làm giới hạn gia tốc ngang; tăng I không vượt được giới hạn đó.',why:'Drone giữ điểm bằng cách nghiêng để tạo lực ngang. Sơ đồ mặt bằng dùng thước đo và quỹ đạo thật, không phóng đại dịch chuyển.'},
    {id:'sensor',name:'04 · Flow bias — ước lượng khác thực tế',scenario:'hover',config:{duration:30},keys:['flowBiasX','flowBiasY','s01','s10','flowTau','gyroBiasZ'],signal:'estError',span:28,view:'top',example:{flowBiasX:1},exampleText:'Thử bias raw kênh 1: 0 → 1',instruction:'Giữ hover, thêm bias raw optical flow rồi so vị trí bộ điều khiển “tin” với vị trí thật trong model.',observe:'Đường ước lượng có thể vẫn gần mốc, trong khi drone thật trôi đi. Xem sai lệch estimate–truth; tăng PID không hiệu chuẩn được bias.',why:'Đây là lỗi quan sát, khác lỗi điều khiển. Bật “Ước lượng B” để thấy vì sao bộ điều khiển phản ứng sai.'},
    {id:'delay',name:'05 · Trễ actuator — đáp ứng chậm / rung',scenario:'impulse',config:{...common,impulse:.04},keys:['commandDelay','motorTau','pwmHz','kp_r','kd_r','pwmSlew'],signal:'roll',span:5,view:'front',example:{commandDelay:50},exampleText:'Thử delay: 10 → 50 ms',instruction:'Giữ cùng xung moment và gain, chỉ tăng trễ từ lệnh PWM tới lực motor.',observe:'So độ nghiêng, các lần đổi chiều và chênh lệch giữa final PWM với applied PWM. Đồ thị rate dùng trace 250 Hz.',why:'Bộ điều khiển ra lệnh ngay nhưng lực đẩy đáp ứng chậm. Gain hợp lý với độ trễ nhỏ có thể kém ổn định khi delay tăng.'},
    {id:'mass',name:'06 · Khối lượng — sai hover model',scenario:'hover',config:{duration:20},keys:['mass','hoverEst','kcEst','zKi','velocityImax','pwmMax'],signal:'height',span:18,view:'side',example:{mass:.85},exampleText:'Thử mass: 0.68 → 0.85 kg',instruction:'Giữ cùng thrust curve và c_hover controller, tăng khối lượng thật của model.',observe:'Xem cao độ tụt, collective tăng và tích phân z tích lũy. Nếu hết authority, drone không giữ được độ cao dù tăng gain.',why:'Thay mass không tự thay thrust curve hoặc hover feedforward. Đây là mismatch plant–controller; không phải thay giá trị rồi giả lập sẵn một đường cong.'},
    {id:'fault',name:'07 · Mất flow — phát hiện & LAND',scenario:'flow-loss',config:common,keys:['faultDuration','flowLoss','ageMax','gapMax','vzDown','pwmSlew'],signal:'height',span:12,view:'side',example:{flowLoss:200},exampleText:'Thử loss duration: 100 → 200 ms',instruction:'Flow báo xấu trong 1 s tại t=4 s. Đổi timeout, theo dõi mốc bắt đầu LAND.',observe:'Data BAD ngắt quyền XY ngay khi nhận. Timer quyết định LAND; flow trở lại không khôi phục displacement đã mất.',why:'Biểu đồ thời gian có marker lỗi và mode. Không dùng thay đổi timeout để che lỗi cảm biến.'},
    {id:'free',name:'08 · Tự chọn — toàn bộ tham số',scenario:'hover',config:{},keys:[],signal:'height',span:10,view:'perspective',example:null,instruction:'Chọn kịch bản và tham số theo mục đích kiểm tra. A giữ cấu hình tham chiếu của bài hiện tại.',observe:'Các thay đổi điều kiện thử được ghi riêng. So A/B là so hai lượt mô hình; không phải khuyến nghị chọn gain nào để bay.',why:'Nếu thấy ít thay đổi, kiểm tra tham số có được kích hoạt trong kịch bản đang chạy không, rồi xem đúng đại lượng chịu ảnh hưởng.'}
  ];
  const scenarioNames={hover:'Hover',step:'Bước cao độ',wind:'Gió ngang',impulse:'Xung moment roll','impulse-pitch':'Xung moment pitch','impulse-yaw':'Xung moment yaw','flow-loss':'Mất flow','range-loss':'Mất range','radio-loss':'Mất radio','imu-loss':'Lỗi IMU',kill:'KILL',land:'LAND'};
  const stimulusKeys=['faultAt','faultDuration','impulse','stepHeight','windX','windY','heightSp','initialVx','initialVy','xSp','ySp','yawSp'];
  const definitions={
    height:{label:'Cao độ đáy',unit:'cm',value:r=>r.h*100,estimate:r=>r.hEst*100,target:r=>r.hSp*100},
    roll:{label:'Roll · phải xuống dương',unit:'°',value:r=>r.angles[0]*180/Math.PI,estimate:r=>r.anglesEst[0]*180/Math.PI,target:r=>r.angleSp[0]*180/Math.PI},
    pitch:{label:'Pitch · mũi xuống dương',unit:'°',value:r=>r.angles[1]*180/Math.PI,estimate:r=>r.anglesEst[1]*180/Math.PI,target:r=>r.angleSp[1]*180/Math.PI},
    yaw:{label:'Yaw · CCW dương',unit:'°',value:r=>r.angles[2]*180/Math.PI,estimate:r=>r.anglesEst[2]*180/Math.PI,target:r=>r.angleSp[2]*180/Math.PI},
    rate0:{label:'Rate roll',unit:'rad/s',value:r=>r.omega[0],estimate:r=>(r.gyro||r.omega)[0],target:r=>r.rateSp[0],fast:true},
    rate1:{label:'Rate pitch',unit:'rad/s',value:r=>r.omega[1],estimate:r=>(r.gyro||r.omega)[1],target:r=>r.rateSp[1],fast:true},
    rate2:{label:'Rate yaw',unit:'rad/s',value:r=>r.omega[2],estimate:r=>(r.gyro||r.omega)[2],target:r=>r.rateSp[2],fast:true},
    radius:{label:'Khoảng cách tới điểm giữ',unit:'cm',value:(r,c)=>100*Math.hypot(r.x-c.xSp,r.y-c.ySp),estimate:(r,c)=>100*Math.hypot(r.xEst-c.xSp,r.yEst-c.ySp),target:()=>0},
    estError:{label:'Sai lệch vị trí estimate–truth',unit:'cm',value:r=>100*Math.hypot(r.x-r.xEst,r.y-r.yEst),target:()=>0},
    vz:{label:'Vận tốc đứng tại CG',unit:'m/s',value:r=>r.vz,estimate:r=>r.vzEst},
    collective:{label:'Collective cuối',unit:'µs',value:r=>r.effective[0],target:r=>r.request[0],fast:true},
    moment:{label:'Moment proxy roll cuối',unit:'µs',value:r=>r.effective[1],target:r=>r.request[1],fast:true}
  };
  const rms=a=>a.length?Math.sqrt(a.reduce((s,x)=>s+x*x,0)/a.length):null;
  function series(run,signal){return definitions[signal].fast?(run.fastRows||run.rows):run.rows;}
  function nearest(rows,t){if(!rows.length)return null;let lo=0,hi=rows.length-1;while(lo<hi){const mid=Math.floor((lo+hi)/2);if(rows[mid].t<t)lo=mid+1;else hi=mid;}return lo>0&&Math.abs(rows[lo-1].t-t)<Math.abs(rows[lo].t-t)?rows[lo-1]:rows[lo];}
  function windowFor(run,lesson){const event=run.scenario!=='hover';const start=event?run.cfg.faultAt:0;return{start,end:Math.min(run.cfg.duration,start+lesson.span),plotStart:Math.max(0,start-(event ? .5 : 0)),event};}
  function settling(rows,start,value,band,dwell=.5){if(!rows.length||rows.some(r=>!r.controllerActive||r.mode!=='SIM_LOCAL_HOLD'))return null;let last=-1;for(let i=0;i<rows.length;i++)if(Math.abs(value(rows[i]))>band)last=i;const first=rows[last+1];return first&&rows.at(-1).t-first.t>=dwell?Math.max(0,first.t-start):null;}
  function analyze(run,lesson,signal=lesson.signal){
    const w=windowFor(run,lesson),def=definitions[signal],rows=series(run,signal).filter(r=>r.t>=w.start&&r.t<=w.end),normal=run.rows.filter(r=>r.t>=w.start&&r.t<=w.end);
    if(!rows.length)return{window:w,cards:[],noEvent:true};
    const values=rows.map(r=>def.value(r,run.cfg)),peak=Math.max(...values.map(Math.abs));
    let cards=[];
    if(['roll','pitch','yaw','rate0','rate1','rate2'].includes(signal)){
      const axis={roll:0,pitch:1,yaw:2,rate0:0,rate1:1,rate2:2}[signal],peakAngle=Math.max(...normal.map(r=>Math.abs(r.angles[axis]*180/Math.PI))),rateRows=(run.fastRows||run.rows).filter(r=>r.t>=w.start&&r.t<=w.end);
      const settle=settling(normal,w.start,r=>r.angles[axis]*180/Math.PI,.25);
      cards=[{label:'Góc lệch lớn nhất',value:peakAngle,unit:'°',note:'Trong cửa sổ đáp ứng'},{label:'RMS sai số rate',value:rms(rateRows.map(r=>r.omega[axis]-r.rateSp[axis])),unit:'rad/s',note:'Rate 250 Hz, cùng cửa sổ'},{label:'Về vùng ±0.25°',value:settle,unit:'s',note:'Giữ tới cuối cửa sổ, ≥0.5 s'}];
    }else if(signal==='height'&&run.scenario==='step'){
      const before=nearest(run.rows,Math.max(0,w.start-.02)),target=normal[0]?.hSp,step=target-before.hSp,delta=target-before.h,valid=Math.abs(step)>.001&&Math.sign(delta)===Math.sign(step)&&Math.abs(delta)>.001,hold=normal.every(r=>r.mode==='SIM_LOCAL_HOLD');
      const progress=r=>(r.h-before.h)/delta;const t10=valid&&hold?normal.find(r=>progress(r)>=.1-1e-12):null,t90=t10?normal.find(r=>r.t>=t10.t&&progress(r)>=.9-1e-12):null;
      cards=[{label:'Thời gian 10% → 90%',value:t90?t90.t-t10.t:null,unit:'s',note:!hold?'Rời HOLD: không chấm đáp ứng step':valid?'Từ cao độ trước bước lệnh':'Bước không hợp lệ / target clamp'},{label:'Vượt lố sau bước',value:valid&&hold?Math.max(0,...normal.map(r=>(r.h-target)*Math.sign(step)))*100:null,unit:'cm',note:hold?'Phần vượt target, đúng dấu bước':'Rời HOLD trong cửa sổ'},{label:'RMS sai số cao độ',value:rms(normal.map(r=>(r.h-r.hSp)*100)),unit:'cm',note:hold?'Truth − target sau tác động':'Có mode ngoài HOLD; không kết luận ổn định'}];
    }else if(signal==='radius'||signal==='estError'){
      cards=[{label:'Trôi xa nhất',value:Math.max(...normal.map(r=>100*Math.hypot(r.x-run.cfg.xSp,r.y-run.cfg.ySp))),unit:'cm',note:'Vị trí thật so điểm giữ'},{label:'RMS sai lệch ước lượng',value:rms(normal.map(r=>100*Math.hypot(r.x-r.xEst,r.y-r.yEst))),unit:'cm',note:'Estimate − truth'},{label:'Tilt lớn nhất',value:Math.max(...normal.map(r=>r.tilt*180/Math.PI)),unit:'°',note:'Tổng góc của vector lực đẩy'}];
    }else{
      cards=[{label:'RMS sai số cao độ',value:rms(normal.map(r=>(r.h-r.hSp)*100)),unit:'cm',note:'Truth − target trong cửa sổ'},{label:'Lệch cao độ lớn nhất',value:Math.max(...normal.map(r=>Math.abs(r.h-r.hSp)*100)),unit:'cm',note:'Gồm cả quá độ / fault nếu có'},{label:'Cao độ cuối cửa sổ',value:normal.at(-1)?.h*100,unit:'cm',note:'Không chấm tốt/xấu khi LAND',neutral:true}];
    }
    const fast=(run.fastRows||run.rows).filter(r=>r.t>=w.start&&r.t<=w.end&&r.controllerActive);
    cards.push({label:'Lệnh bị giới hạn',value:fast.length?100*fast.filter(r=>r.limited).length/fast.length:null,unit:'%',note:'Tick rate đang active; trừ rounding'});
    return{window:w,cards,peak,rows:rows.length,noEvent:run.scenario!=='hover'&&run.cfg.faultAt>run.cfg.duration};
  }
  function compare(a,b,lesson,signal){
    const w=windowFor(b,lesson),def=definitions[signal],rows=series(b,signal).filter(r=>r.t>=w.start&&r.t<=w.end);let maxDelta=0,time=w.start;
    for(const row of rows){const ref=nearest(series(a,signal),row.t),delta=Math.abs(def.value(row,b.cfg)-def.value(ref,a.cfg));if(delta>maxDelta){maxDelta=delta;time=row.t;}}
    if(maxDelta<1e-9&&rows.length){let peak=-1;for(const row of rows){const v=Math.abs(def.value(row,b.cfg)-(def.target?def.target(row,b.cfg):0));if(v>peak){peak=v;time=row.t;}}}
    const changed=P.params.filter(d=>a.cfg[d.id]!==b.cfg[d.id]),conditions=changed.filter(d=>stimulusKeys.includes(d.id));
    return{maxDelta,time,changed,conditions,compatible:conditions.length===0};
  }
  function activation(id,run){const c=run.cfg,k=run.scenario;
    if(id==='gyroBiasZ')return'Chọn tín hiệu Yaw và bật Ước lượng B để thấy heading thật khác estimate.';
    if(['s00','s01','s10','s11'].includes(id)&&k==='hover'&&c.initialVx===0&&c.initialVy===0)return'Scale flow cần tịnh tiến để bộc lộ: chọn bài gió hoặc vận tốc ban đầu.';
    if(['windX','windY'].includes(id)&&k!=='wind')return'Chỉ tác động khi chọn kịch bản gió.';
    if(id==='impulse'&&!k.startsWith('impulse'))return'Chỉ tác động trong kịch bản xung moment.';
    if(id==='stepHeight'&&k!=='step')return'Chỉ tác động trong bước lệnh cao độ.';
    if(['voltageComp','voltageSlope'].includes(id)&&Math.abs(c.voltage-11.6)<1e-9)return'V đang bằng 11.6 V tham chiếu: slope voltage chưa tác động.';
    if(['faultDuration'].includes(id)&&!['flow-loss','range-loss'].includes(k))return'Chỉ đặt thời gian ngắt flow/range.';
    if(['awRate','awVelocity','pwmMax','rateImax','velocityImax'].includes(id)&&run.metrics.limitedFraction===0)return'Có thể ít ảnh hưởng khi chưa chạm giới hạn; xem I và residual.';
    if(id==='heightSp'&&k==='hover')return'Đồng thời đổi cao độ khởi tạo. Dùng bài bước lệnh để xem quá độ.';
    if(id==='stepHeight'&&Math.abs(Math.max(.8,Math.min(1,c.heightSp+c.stepHeight))-c.heightSp)<1e-9)return'Bước thực tế = 0 do Δh hoặc clamp 0.80–1.00 m.';
    return'';
  }
  const api={lessons,definitions,scenarioNames,stimulusKeys,series,nearest,windowFor,analyze,compare,activation};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.LabExperiments=api;
})(typeof globalThis!=='undefined'?globalThis:this);
