(function(root){
  'use strict';
  const groups = [
    ['mission','01 · Bài thử & setpoint','DESIGN §1, §6'],
    ['rate','02 · Rate PID · SI','DESIGN §6.4'],
    ['outer','03 · Tư thế, độ cao & XY','DESIGN §6.1–6.3'],
    ['limits','04 · Giới hạn & anti-windup','DESIGN §6–7'],
    ['plant','05 · Plant & lực đẩy giả định','Chương 2, 9–10'],
    ['imu','06 · IMU & attitude filter','DESIGN §3, §4.2'],
    ['height','07 · Range, geometry & observer','DESIGN §4.3, §5.2'],
    ['flow','08 · Optical flow & odometry','DESIGN §4.4, §5.3'],
    ['timing','09 · Timing, PWM & lỗi','DESIGN §4.1, §7–9']
  ];
  const params=[];
  function p(group,id,label,symbol,unit,min,max,step,value,note){params.push({group,id,label,symbol,unit,min,max,step,value,note});}
  p('mission','duration','Thời lượng','T','s',10,60,1,30,'KPI trên trang dùng cửa sổ bài thử; metrics toàn lượt trong JSON dùng [2,T] s.');
  p('mission','heightSp','Cao độ đáy mục tiêu','h_sp','m',.8,1,.01,.9,'Miền setpoint DESIGN; không phải dung sai.');
  p('mission','stepHeight','Bước cao độ','Δh','m',-.1,.1,.01,.08,'Kịch bản bước lệnh tại t_fault; target vẫn trong 0.80–1.00 m.');
  p('mission','xSp','Điểm giữ x','x_sp','m',-.5,.5,.01,0,'W cố định; không reset origin khi giữ điểm.');
  p('mission','ySp','Điểm giữ y','y_sp','m',-.5,.5,.01,0,'+y trái theo heading tại ARM giả định.');
  p('mission','yawSp','Heading mục tiêu','ψ_sp','°',-25,25,1,0,'+yaw CCW nhìn từ trên; không có anchor tuyệt đối.');
  p('mission','initialVx','Vận tốc ban đầu x','v_x0','m/s',-.5,.5,.01,0,'Khởi tạo tại hover sau liftoff giả định.');
  p('mission','initialVy','Vận tốc ban đầu y','v_y0','m/s',-.5,.5,.01,0,'Ước lượng bắt đầu từ vận tốc này, p=(0,0).');
  p('mission','windX','Gia tốc gió x','a_wx','m/s²',-1,1,.02,.35,'Chỉ bật trong kịch bản gió; thêm vào plant thật.');
  p('mission','windY','Gia tốc gió y','a_wy','m/s²',-1,1,.02,-.15,'Gió giả định theo bước; không phải tốc độ gió m/s.');
  p('mission','impulse','Xung moment thử','τ_ext','N·m',-.06,.06,.002,.02,'Tác động trong 0.2 s; trục roll/pitch/yaw theo kịch bản xung moment đã chọn.');
  for(let axis=0;axis<3;axis++){
    const a=['r','p','y'][axis],name=['roll','pitch','yaw'][axis];
    p('rate','kp_'+a,'P '+name,'Kp_'+a,'µs/(rad/s)',0,180,1,axis===2?60:55,'Gain nội bộ SI; không sao chép gain degrees legacy.');
    p('rate','ki_'+a,'I '+name,'Ki_'+a,'µs/rad',0,90,1,axis===2?6:12,'I lưu trực tiếp theo µs, update sau final allocation.');
    p('rate','kd_'+a,'D '+name,'Kd_'+a,'µs/(rad/s²)',0,8,.05,axis===2?.6:.8,'D trên measurement; đổi D làm thay đổi noise/lag.');
    p('rate','angle_'+a,'Angle P '+name,'K_angle_'+a,'1/s',0,10,.1,axis===2?2:3.5,'Euler error/body-rate approximation trong envelope gần level.');
  }
  p('rate','dTau','Lọc D','τ_D','s',.002,.08,.002,.012,'LPF 1−exp(−dt/τ); tau nhỏ tăng nhiễu D.');
  p('outer','zPos','Height position P','K_pos_z','1/s',0,3,.05,.8,'Position I=0; sai số theo cao độ đáy.');
  p('outer','zKp','Z velocity P','K_vp_z','1/s',0,10,.1,3,'Inner PI dùng vz_CG; có bù velocity quay điểm đáy.');
  p('outer','zKi','Z velocity I','K_vi_z','1/s²',0,6,.1,1.1,'I contribution theo m/s², residual tích lũy 250 Hz.');
  p('outer','xyPos','XY position P','K_pos_xy','1/s',0,3,.05,.4,'p_sp trong W; I vị trí=0.');
  p('outer','xyKp','XY velocity P','K_vp_xy','1/s',0,8,.1,1.5,'Hãm vận tốc trước khi tăng position P.');
  p('outer','xyKi','XY velocity I','K_vi_xy','1/s²',0,4,.05,.25,'Ki bị chặn khi mất PR/collective authority.');
  p('outer','hoverEst','Hover ước tính','c_hover_est','µs',1250,1650,1,1420,'Model controller tại V_ref; không phải hover đã đo.');
  p('outer','kcEst','Slope ước tính','k_c_est','µs/(m/s²)',15,80,.5,42.5,'Collective mapping quanh hover, không boost toàn pulse.');
  p('outer','voltageComp','Bù voltage controller','b_V','µs/V',0,70,1,22,'c_hover_est(V)=c_hover_ref+b_V(V_ref−V); mô hình giả định.');
  p('limits','tiltMax','Tổng tilt tối đa','tilt_max','°',1,12,.5,5,'Giới hạn cone tổng, không cap riêng hai góc. >5° mở rộng thử mô hình.');
  p('limits','tiltSlew','Slew attitude setpoint','d_angle_max','°/s',5,100,1,25,'Áp dụng sau cone cap; không đổi pose thật trực tiếp.');
  p('limits','vxyMax','Vận tốc XY tối đa','v_xy_max','m/s',.05,1,.05,.35,'Norm cap của vector XY.');
  p('limits','vzUp','Vận tốc lên tối đa','v_z_up','m/s',.05,.7,.01,.25,'Cap bất đối xứng up/down.');
  p('limits','vzDown','Vận tốc xuống tối đa','v_z_down','m/s',.05,.7,.01,.2,'LAND dùng profile descent giả định.');
  p('limits','accelXY','Gia tốc XY tối đa','a_xy_max','m/s²',.1,2,.05,.8,'Norm cap trước chuyển acceleration→angles.');
  p('limits','accelZ','Gia tốc z tối đa','a_z_max','m/s²',.1,4,.1,1.8,'A=g+a_z luôn dương trong miền UI.');
  p('limits','accelSlew','Slew acceleration request','jerk_max','m/s³',.2,15,.2,4,'Cả z và norm XY; có residual về raw request.');
  p('limits','rateMax','Rate tối đa','ω_sp_max','rad/s',.2,3,.1,1.2,'Body-rate setpoint bound gần level.');
  p('limits','rateSlew','Slew rate setpoint','d_ω_sp_max','rad/s²',.5,20,.5,8,'Không phải angular acceleration feedforward.');
  p('limits','rateImax','Giới hạn I rate','I_u_max','µs',0,120,1,45,'Bound từng trục, đóng gói I contribution.');
  p('limits','velocityImax','Giới hạn I velocity','I_a_max','m/s²',0,2,.05,.65,'Bound acceleration integral từng trục.');
  p('limits','awRate','Back-calculation rate','K_aw_rate','1/s',0,30,.5,8,'Feedback từ inverse final motors, sau round/clamp/slew.');
  p('limits','awVelocity','Back-calculation velocity','K_aw_v','1/s',0,15,.25,3,'ResidualWindow consume một lần mỗi outer tick.');
  p('plant','mass','Khối lượng thật của model','m','kg',.3,1.4,.01,.68,'Đổi m nhưng giữ thrust curve: hover thật thay đổi.');
  p('plant','arm','CG đến motor','l','m',.08,.3,.005,.17,'Khung X đối xứng; tọa độ (±l/√2,±l/√2).');
  p('plant','ix','Quán tính roll','Jx','kg·m²',.003,.04,.001,.009,'Rigid-body Iωdot=τ−ω×Iω.');
  p('plant','iy','Quán tính pitch','Jy','kg·m²',.003,.04,.001,.01,'Không suy từ ảnh hoặc mass.');
  p('plant','iz','Quán tính yaw','Jz','kg·m²',.004,.06,.001,.016,'Yaw reaction torque phụ thuộc yaw arm.');
  p('plant','yawArm','Reaction torque / lực','k_yaw','m',.005,.05,.001,.018,'CW tạo yaw CCW trên khung, M1/M3 dấu +.');
  p('plant','plantHover','Điểm hover tham chiếu plant','c_ref_true','µs',1300,1550,1,1420,'Thrust=0.68·g+slope·(c−c_ref), tại V_ref.');
  p('plant','thrustSlope','Slope tổng lực thật','dT/dc','N/µs',.008,.03,.0005,.016,'Mỗi motor slope=1/4 tổng; F_i không âm. Tuyến tính cục bộ.');
  p('plant','voltage','Điện áp plateau giả định','V','V',9.8,12.6,.1,11.6,'Không chọn chemistry/cell thực; chỉ kiểm model voltage.');
  p('plant','voltageSlope','Hover shift thật theo voltage','b_V_true','µs/V',0,70,1,22,'V_ref=11.6 V; không mô phỏng điện hóa pin.');
  p('plant','motorTau','Lag lực motor','τ_motor','s',.005,.12,.005,.025,'First-order force lag sau PWM và command delay.');
  p('plant','linearDrag','Damping tịnh tiến','d_v','1/s',0,2,.05,.3,'Gia tốc drag=−d_v*v.');
  p('plant','angularDrag','Damping quay','d_ω','1/s',0,3,.05,.5,'τ_drag_i=−J_i*d_ω*ω_i.');
  p('plant','cgX','Lệch CG so với tâm motor x','δCG_x','m',-.025,.025,.001,0,'Mỗi lever motor trừ offset; controller trim/FF vẫn 0.');
  p('plant','cgY','Lệch CG so với tâm motor y','δCG_y','m',-.025,.025,.001,0,'Lệch CG sinh moment thật theo tổng lực.');
  p('imu','gyroNoise','Nhiễu gyro','σ_gyro','rad/s',0,.04,.001,.002,'Gaussian seed cố định, không phải noise đã đo.');
  p('imu','gyroBiasX','Bias gyro còn lại x','b_gyro_x','rad/s',-.02,.02,.001,0,'Bias residual sau calibration, không học airborne.');
  p('imu','gyroBiasY','Bias gyro còn lại y','b_gyro_y','rad/s',-.02,.02,.001,0,'Cùng corrected gyro dùng AHRS, PID, flow.');
  p('imu','gyroBiasZ','Bias gyro còn lại z','b_gyro_z','rad/s',-.02,.02,.001,0,'Gravity không quan sát yaw; thay bias sẽ gây yaw drift.');
  p('imu','accelNoise','Nhiễu specific force','σ_acc','m/s²',0,.6,.02,.05,'Specific force gồm thrust/drag/wind; không dùng gravity giả hoàn hảo.');
  p('imu','accelBiasX','Bias accel x còn lại','b_acc_x','m/s²',-.3,.3,.01,0,'Proper rotation R_BS đúng; sai bias làm attitude error.');
  p('imu','accelBiasY','Bias accel y còn lại','b_acc_y','m/s²',-.3,.3,.01,0,'Mô hình chỉ residual, không mô phỏng fixture sáu mặt.');
  p('imu','attGain','Correction attitude','k_att','1/s',0,5,.1,.5,'Quaternion complementary filter; tăng nhanh có thể đuổi theo acceleration.');
  p('imu','accNormGate','Gate norm specific force','Δ|f|','m/s²',.1,2,.05,.5,'w_acc tuyến tính giảm theo |norm(f)−g|; không đủ chứng minh không maneuver.');
  p('height','sensorX','Sensor lever x','r_Sx','m',-.08,.08,.005,0,'Tọa độ optical origin từ CG, B FLU.');
  p('height','sensorY','Sensor lever y','r_Sy','m',-.08,.08,.005,0,'Dùng cả geometry và ω×r flow compensation.');
  p('height','sensorZ','Sensor lever z','r_Sz','m',-.14,0,.005,-.07,'Sensor và bottom là hai datum khác nhau.');
  p('height','bottomZ','Điểm đáy từ CG','r_bottom_z','m',-.22,-.1,.005,-.15,'Sensor phải ở trên bottom, ground clearance giả định 0.025 m.');
  p('height','geometryBias','Sai calibration lever sensor z','Δr_Sz_est','m',-.06,.06,.002,0,'Ước lượng dùng r_Sz+Δ; plant giữ r_Sz thật.');
  p('height','rangeNoise','Nhiễu range','σ_range','m',0,.04,.001,.003,'Range slant từ optical origin tới sàn phẳng.');
  p('height','rangeBias','Bias range chưa sửa','b_range','m',-.06,.06,.002,0,'Bias phép đo slant, không tự được observer loại bỏ.');
  p('height','observerOmega','Bandwidth observer z','ω_z','1/s',1,30,.5,8,'Alpha-beta ở CG; update new sample với sample dt.');
  p('height','rangeInnovation','Gate innovation range','innovation_max','m',.03,.5,.01,.25,'So z_measured với prediction tại sample time.');
  p('height','rangeMin','Range tối thiểu model','range_min','m',.01,.3,.01,.04,'Giới hạn synthetic; không claim spec MTF thực.');
  p('height','rangeMax','Range tối đa model','range_max','m',1.2,4,.1,3,'Đo spec thật theo exact variant trước triển khai.');
  p('height','rangeTiltGate','Gate tilt cảm biến','tilt_gate','°',8,30,1,20,'Vượt gate thì reject range/flow, không tilt-correct vô hạn.');
  p('height','baroNoise','Nhiễu baro fallback','σ_baro','m',0,.1,.005,.015,'Baro synthetic ở CG, chỉ align khi range primary.');
  p('height','baroDrift','Bias baro trôi','b_dot_baro','m/s',-.01,.01,.001,.001,'Offset frozen khi range mất; fallback là LAND tạm.');
  p('height','baroAlignTau','Baro alignment','τ_align','s',.2,8,.2,2,'Từng sample baro mới, chỉ range ổn định.');
  p('flow','flowNoise','Nhiễu flow raw','σ_flow_raw','cm/s @ 1 m',0,3,.1,.15,'Raw dựng từ true velocity/height/rotation; hai axes độc lập.');
  p('flow','flowBiasX','Bias raw residual kênh 1','b_raw_1','cm/s @ 1 m',-2,2,.05,0,'Scale S_flow riêng; không chữa scale bằng static bias.');
  p('flow','flowBiasY','Bias raw residual kênh 2','b_raw_2','cm/s @ 1 m',-2,2,.05,0,'Bias gây drift local, không thêm anchor giả.');
  p('flow','s00','S_flow [0,0]','S00','1',-2,2,.05,0,'True synthetic S=[[0,1.1],[-0.9,0]]; estimated map chỉnh tại đây.');
  p('flow','s01','S_flow [0,1]','S01','1',-2,2,.05,1.1,'S là signed map/scale, raw*0.01 đổi sang optical rate.');
  p('flow','s10','S_flow [1,0]','S10','1',-2,2,.05,-.9,'Map từ image axes sang B trước/trái.');
  p('flow','s11','S_flow [1,1]','S11','1',-2,2,.05,0,'S ước tính có thể singular để quan sát lỗi calibration.');
  for(let i=0;i<2;i++) for(let j=0;j<3;j++) p('flow','k'+i+j,'K_rot ['+i+','+j+']','K'+i+j,'1',-.8,.8,.02,(i===0&&j===1)?.42:(i===1&&j===0)?.38:0,'True K=[[0,0.42,0],[0.38,0,0]]; fit quay tại optical origin.');
  p('flow','flowTau','LPF velocity sample mới','τ_v','s',.005,.2,.005,.025,'α=1−exp(−dt/τ_v), trước xoay Rz về W.');
  p('flow','flowBiasBound','Bias bound để báo uncertainty','b_v_bound','m/s',0,.03,.001,.004,'Chỉ báo budget; không sửa true drift.');
  p('flow','localRadius','Radius budget ước lượng','p_max','m',.1,2,.05,.8,'Chỉ giám sát p_est; không geofence độc lập.');
  p('flow','uncertaintyMax','Budget tích lũy bias','B_p_max','m',.03,.5,.01,.2,'B_p+=bias_bound*dt; budget quá thì LAND.');
  p('timing','sensorHz','Tốc độ range/flow mới','f_mtf','Hz',20,100,5,50,'Range và flow chung frame, clocks observer/odom riêng.');
  p('timing','latency','Latency cảm biến','t_delay','ms',0,80,2,16,'Dùng history attitude/sample-time; queue mẫu có timestamp.');
  p('timing','ageMax','Sample age gate','age_max','ms',20,120,5,80,'Tuổi theo t_sample, không t_publish.');
  p('timing','gapMax','Integration gap tối đa','gap_max','ms',40,200,5,100,'Gap lớn invalid XY; fresh flow không nối displacement mất.');
  p('timing','flowLoss','Flow loss duration','t_flow_loss','ms',40,200,10,100,'Timer sức khỏe độc lập eligibility; LAND sau mất flow.');
  p('timing','coast','Height coast trước fallback','t_coast','ms',20,160,5,80,'Range mất quá coast → baro có confidence thì LAND.');
  p('timing','faultAt','Thời điểm tác động/lỗi','t_fault','s',3,20,.5,8,'Dùng trong mọi kịch bản ngoài hover; duration có thể kết thúc trước sự kiện.');
  p('timing','faultDuration','Thời gian mất sensor','Δt_fault','s',.04,5,.02,1,'Flow/range loss; recovery không tự phục hồi origin.');
  p('timing','pwmHz','Tần số PWM','f_pwm','Hz',50,400,10,200,'Controller rate250Hz, PWM cadence tách biệt. Không xác nhận ESC thật.');
  p('timing','commandDelay','Delay actuator thêm','t_act','ms',0,60,2,10,'Sau latch PWM, trước first-order motor lag.');
  p('timing','pwmSlew','Slew motor cuối','dm/dt','µs/s',200,8000,100,2500,'Slew theo dt_rate; KILL bypass slew.');
  p('timing','pwmMin','Airborne motor lower bound','L','µs',1020,1250,5,1080,'Khác stop=1000 µs. Touchdown được xuống dưới L.');
  p('timing','pwmMax','Motor upper bound','U','µs',1500,1950,5,1850,'Allocator ưu tiên RP→yaw→collective.');
  const defaults=Object.fromEntries(params.map(x=>[x.id,x.value]));
  function validate(values){
    const result={...defaults};
    for(const [id,value] of Object.entries(values||{})){
      const definition=params.find(x=>x.id===id);
      if(!definition) throw Error('Tham số không được hỗ trợ: '+id);
      if(typeof value!=='number'||!Number.isFinite(value)||value<definition.min||value>definition.max) throw Error('Giá trị ngoài miền mô phỏng: '+id);
      result[id]=value;
    }
    if(result.sensorZ<=result.bottomZ)throw Error('Optical origin phải ở trên điểm đáy trong model này.');
    return result;
  }
  const api={groups,params,defaults,validate};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.LabParameters=api;
})(typeof globalThis!=='undefined'?globalThis:this);
