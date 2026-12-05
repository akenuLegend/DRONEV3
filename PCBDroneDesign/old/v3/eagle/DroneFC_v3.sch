<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE eagle SYSTEM "eagle.dtd">
<eagle version="9.6.2">
<drawing>
<settings><setting alwaysvectorfont="no"/><setting verticaltext="up"/></settings>
<grid distance="0.1" unitdist="inch" unit="inch" style="lines" multiple="1" display="no" altdistance="0.01" altunitdist="inch" altunit="inch"/>
<layers>
<layer number="1" name="Top" color="4" fill="1" visible="yes" active="yes"/>
<layer number="2" name="Route2" color="1" fill="1" visible="yes" active="yes"/>
<layer number="3" name="Route3" color="1" fill="1" visible="yes" active="yes"/>
<layer number="4" name="Route4" color="1" fill="1" visible="yes" active="yes"/>
<layer number="5" name="Route5" color="1" fill="1" visible="yes" active="yes"/>
<layer number="6" name="Route6" color="1" fill="1" visible="yes" active="yes"/>
<layer number="7" name="Route7" color="1" fill="1" visible="yes" active="yes"/>
<layer number="8" name="Route8" color="1" fill="1" visible="yes" active="yes"/>
<layer number="9" name="Route9" color="1" fill="1" visible="yes" active="yes"/>
<layer number="10" name="Route10" color="1" fill="1" visible="yes" active="yes"/>
<layer number="11" name="Route11" color="1" fill="1" visible="yes" active="yes"/>
<layer number="12" name="Route12" color="1" fill="1" visible="yes" active="yes"/>
<layer number="13" name="Route13" color="1" fill="1" visible="yes" active="yes"/>
<layer number="14" name="Route14" color="1" fill="1" visible="yes" active="yes"/>
<layer number="15" name="Route15" color="1" fill="1" visible="yes" active="yes"/>
<layer number="16" name="Bottom" color="1" fill="1" visible="yes" active="yes"/>
<layer number="17" name="Pads" color="2" fill="1" visible="yes" active="yes"/>
<layer number="18" name="Vias" color="2" fill="1" visible="yes" active="yes"/>
<layer number="19" name="Unrouted" color="6" fill="1" visible="yes" active="yes"/>
<layer number="20" name="Dimension" color="15" fill="1" visible="yes" active="yes"/>
<layer number="21" name="tPlace" color="7" fill="1" visible="yes" active="yes"/>
<layer number="22" name="bPlace" color="7" fill="1" visible="yes" active="yes"/>
<layer number="25" name="tNames" color="7" fill="1" visible="yes" active="yes"/>
<layer number="26" name="bNames" color="7" fill="1" visible="yes" active="yes"/>
<layer number="27" name="tValues" color="7" fill="1" visible="yes" active="yes"/>
<layer number="28" name="bValues" color="7" fill="1" visible="yes" active="yes"/>
<layer number="29" name="tStop" color="7" fill="1" visible="yes" active="yes"/>
<layer number="30" name="bStop" color="7" fill="1" visible="yes" active="yes"/>
<layer number="31" name="tCream" color="7" fill="1" visible="yes" active="yes"/>
<layer number="32" name="bCream" color="7" fill="1" visible="yes" active="yes"/>
<layer number="39" name="tKeepout" color="4" fill="1" visible="yes" active="yes"/>
<layer number="40" name="bKeepout" color="1" fill="1" visible="yes" active="yes"/>
<layer number="41" name="tRestrict" color="4" fill="1" visible="yes" active="yes"/>
<layer number="42" name="bRestrict" color="1" fill="1" visible="yes" active="yes"/>
<layer number="43" name="vRestrict" color="2" fill="1" visible="yes" active="yes"/>
<layer number="44" name="Drills" color="7" fill="1" visible="yes" active="yes"/>
<layer number="45" name="Holes" color="7" fill="1" visible="yes" active="yes"/>
<layer number="46" name="Milling" color="3" fill="1" visible="yes" active="yes"/>
<layer number="47" name="Measures" color="7" fill="1" visible="yes" active="yes"/>
<layer number="48" name="Document" color="7" fill="1" visible="yes" active="yes"/>
<layer number="49" name="Reference" color="7" fill="1" visible="yes" active="yes"/>
<layer number="51" name="tDocu" color="7" fill="1" visible="yes" active="yes"/>
<layer number="52" name="bDocu" color="7" fill="1" visible="yes" active="yes"/>
<layer number="91" name="Nets" color="2" fill="1" visible="yes" active="yes"/>
<layer number="92" name="Busses" color="1" fill="1" visible="yes" active="yes"/>
<layer number="93" name="Pins" color="2" fill="1" visible="yes" active="yes"/>
<layer number="94" name="Symbols" color="4" fill="1" visible="yes" active="yes"/>
<layer number="95" name="Names" color="7" fill="1" visible="yes" active="yes"/>
<layer number="96" name="Values" color="7" fill="1" visible="yes" active="yes"/>
<layer number="97" name="Info" color="7" fill="1" visible="yes" active="yes"/>
<layer number="98" name="Guide" color="6" fill="1" visible="yes" active="yes"/>
</layers>
<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">
<libraries><library name="DroneFC">
<packages>
<package name="U1_ESP32S3_DEVKITC1_2x22">
<description>ESP32-S3-DevKitC-1 44 chan, 2 rao cai 1x22, anten huong mui drone</description>
<pad name="J1-1" x="0" y="-0" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-2" x="0" y="-2.54" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-3" x="0" y="-5.08" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-4" x="0" y="-7.62" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-5" x="0" y="-10.16" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-6" x="0" y="-12.7" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-7" x="0" y="-15.24" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-8" x="0" y="-17.78" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-9" x="0" y="-20.32" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-10" x="0" y="-22.86" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-11" x="0" y="-25.4" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-12" x="0" y="-27.94" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-13" x="0" y="-30.48" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-14" x="0" y="-33.02" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-15" x="0" y="-35.56" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-16" x="0" y="-38.1" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-17" x="0" y="-40.64" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-18" x="0" y="-43.18" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-19" x="0" y="-45.72" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-20" x="0" y="-48.26" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-21" x="0" y="-50.8" drill="1" diameter="1.8" shape="round"/>
<pad name="J1-22" x="0" y="-53.34" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-1" x="22.86" y="-0" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-2" x="22.86" y="-2.54" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-3" x="22.86" y="-5.08" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-4" x="22.86" y="-7.62" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-5" x="22.86" y="-10.16" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-6" x="22.86" y="-12.7" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-7" x="22.86" y="-15.24" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-8" x="22.86" y="-17.78" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-9" x="22.86" y="-20.32" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-10" x="22.86" y="-22.86" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-11" x="22.86" y="-25.4" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-12" x="22.86" y="-27.94" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-13" x="22.86" y="-30.48" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-14" x="22.86" y="-33.02" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-15" x="22.86" y="-35.56" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-16" x="22.86" y="-38.1" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-17" x="22.86" y="-40.64" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-18" x="22.86" y="-43.18" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-19" x="22.86" y="-45.72" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-20" x="22.86" y="-48.26" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-21" x="22.86" y="-50.8" drill="1" diameter="1.8" shape="round"/>
<pad name="J3-22" x="22.86" y="-53.34" drill="1" diameter="1.8" shape="round"/>
<wire x1="-1.27" y1="1.27" x2="1.27" y2="1.27" width="0.15" layer="21"/>
<wire x1="1.27" y1="1.27" x2="1.27" y2="-54.61" width="0.15" layer="21"/>
<wire x1="1.27" y1="-54.61" x2="-1.27" y2="-54.61" width="0.15" layer="21"/>
<wire x1="-1.27" y1="-54.61" x2="-1.27" y2="1.27" width="0.15" layer="21"/>
<wire x1="21.59" y1="1.27" x2="24.13" y2="1.27" width="0.15" layer="21"/>
<wire x1="24.13" y1="1.27" x2="24.13" y2="-54.61" width="0.15" layer="21"/>
<wire x1="24.13" y1="-54.61" x2="21.59" y2="-54.61" width="0.15" layer="21"/>
<wire x1="21.59" y1="-54.61" x2="21.59" y2="1.27" width="0.15" layer="21"/>
<wire x1="-1.27" y1="1.4" x2="24.13" y2="1.4" width="0.1" layer="51"/>
<wire x1="24.13" y1="1.4" x2="24.13" y2="-61.34" width="0.1" layer="51"/>
<wire x1="24.13" y1="-61.34" x2="-1.27" y2="-61.34" width="0.1" layer="51"/>
<wire x1="-1.27" y1="-61.34" x2="-1.27" y2="1.4" width="0.1" layer="51"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="U2_GY521_1x8">
<description>GY-521 cam rao cai 1x8, hang chan ben trai, chip huong len, VCC o tren</description>
<pad name="1" x="0" y="-0" drill="1" diameter="1.9" shape="round"/>
<pad name="2" x="0" y="-2.54" drill="1" diameter="1.9" shape="round"/>
<pad name="3" x="0" y="-5.08" drill="1" diameter="1.9" shape="round"/>
<pad name="4" x="0" y="-7.62" drill="1" diameter="1.9" shape="round"/>
<pad name="5" x="0" y="-10.16" drill="1" diameter="1.9" shape="round"/>
<pad name="6" x="0" y="-12.7" drill="1" diameter="1.9" shape="round"/>
<pad name="7" x="0" y="-15.24" drill="1" diameter="1.9" shape="round"/>
<pad name="8" x="0" y="-17.78" drill="1" diameter="1.9" shape="round"/>
<wire x1="-1.27" y1="1.24" x2="14.29" y2="1.24" width="0.1" layer="51"/>
<wire x1="14.29" y1="1.24" x2="14.29" y2="-19.02" width="0.1" layer="51"/>
<wire x1="14.29" y1="-19.02" x2="-1.27" y2="-19.02" width="0.1" layer="51"/>
<wire x1="-1.27" y1="-19.02" x2="-1.27" y2="1.24" width="0.1" layer="51"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="U3_OLED_1x4">
<description>OLED 0.96 inch I2C, rao cai 1x4, hang chan o mep tren</description>
<pad name="1" x="0" y="-0" drill="1" diameter="1.9" shape="round"/>
<pad name="2" x="2.54" y="-0" drill="1" diameter="1.9" shape="round"/>
<pad name="3" x="5.08" y="-0" drill="1" diameter="1.9" shape="round"/>
<pad name="4" x="7.62" y="-0" drill="1" diameter="1.9" shape="round"/>
<wire x1="-9.84" y1="1.45" x2="17.46" y2="1.45" width="0.1" layer="51"/>
<wire x1="17.46" y1="1.45" x2="17.46" y2="-26.35" width="0.1" layer="51"/>
<wire x1="17.46" y1="-26.35" x2="-9.84" y2="-26.35" width="0.1" layer="51"/>
<wire x1="-9.84" y1="-26.35" x2="-9.84" y2="1.45" width="0.1" layer="51"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="J3_WIRE_1x4">
<description>Lo han day toi MicoAir MTF-01P (UART1)</description>
<pad name="1" x="0" y="-0" drill="1" diameter="2" shape="round"/>
<pad name="2" x="0" y="-2.54" drill="1" diameter="2" shape="round"/>
<pad name="3" x="0" y="-5.08" drill="1" diameter="2" shape="round"/>
<pad name="4" x="0" y="-7.62" drill="1" diameter="2" shape="round"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="J4_WIRE_1x4">
<description>Lo han day toi BMP388/BMP390 (I2C1)</description>
<pad name="1" x="0" y="-0" drill="1" diameter="2" shape="round"/>
<pad name="2" x="2.54" y="-0" drill="1" diameter="2" shape="round"/>
<pad name="3" x="5.08" y="-0" drill="1" diameter="2" shape="round"/>
<pad name="4" x="7.62" y="-0" drill="1" diameter="2" shape="round"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="J2_TB350_8">
<description>4 domino 2 chan 3.5 mm ghep lien: S va G cho M3 M2 M4 M1</description>
<pad name="1" x="0" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="2" x="3.5" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="3" x="7" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="4" x="10.5" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="5" x="14" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="6" x="17.5" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="7" x="21" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="8" x="24.5" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<wire x1="-1.75" y1="3.6" x2="26.25" y2="3.6" width="0.15" layer="21"/>
<wire x1="26.25" y1="3.6" x2="26.25" y2="-4" width="0.15" layer="21"/>
<wire x1="26.25" y1="-4" x2="-1.75" y2="-4" width="0.15" layer="21"/>
<wire x1="-1.75" y1="-4" x2="-1.75" y2="3.6" width="0.15" layer="21"/>
<wire x1="5.25" y1="3.6" x2="5.25" y2="-4" width="0.15" layer="21"/>
<wire x1="12.25" y1="3.6" x2="12.25" y2="-4" width="0.15" layer="21"/>
<wire x1="19.25" y1="3.6" x2="19.25" y2="-4" width="0.15" layer="21"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="J1_TB350_2">
<description>Nguon 5 V vao (tu mach ha ap / UBEC)</description>
<pad name="1" x="0" y="-0" drill="1.3" diameter="2.4" shape="round"/>
<pad name="2" x="0" y="-3.5" drill="1.3" diameter="2.4" shape="round"/>
<wire x1="-3.8" y1="1.75" x2="3.4" y2="1.75" width="0.15" layer="21"/>
<wire x1="3.4" y1="1.75" x2="3.4" y2="-5.25" width="0.15" layer="21"/>
<wire x1="3.4" y1="-5.25" x2="-3.8" y2="-5.25" width="0.15" layer="21"/>
<wire x1="-3.8" y1="-5.25" x2="-3.8" y2="1.75" width="0.15" layer="21"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="D1_LED3MM">
<description>LED bao nguon 5 V</description>
<pad name="1" x="0" y="-0" drill="0.9" diameter="1.8" shape="round"/>
<pad name="2" x="2.54" y="-0" drill="0.9" diameter="1.8" shape="round"/>
<circle x="1.27" y="-0" radius="1.7" width="0.15" layer="21"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="U4_SOT223">
<description>On ap 3.3 V cho OLED va BMP388</description>
<smd name="3" x="2.3" y="-3.15" dx="1.5" dy="2" layer="1" roundness="100"/>
<smd name="2" x="-0" y="-3.15" dx="1.5" dy="2" layer="1" roundness="100"/>
<smd name="1" x="-2.3" y="-3.15" dx="1.5" dy="2" layer="1" roundness="100"/>
<smd name="4" x="-0" y="3.15" dx="3.8" dy="2" layer="1" roundness="100"/>
<wire x1="3.3" y1="1.8" x2="-3.3" y2="1.8" width="0.15" layer="21"/>
<wire x1="-3.3" y1="1.8" x2="-3.3" y2="-1.8" width="0.15" layer="21"/>
<wire x1="-3.3" y1="-1.8" x2="3.3" y2="-1.8" width="0.15" layer="21"/>
<wire x1="3.3" y1="-1.8" x2="3.3" y2="1.8" width="0.15" layer="21"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="C2_C1206">
<description>Tu vao AMS1117</description>
<smd name="1" x="-0" y="-0" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<smd name="2" x="-0" y="3" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="C3_C1206">
<description>Tu ra AMS1117</description>
<smd name="1" x="-0" y="-0" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<smd name="2" x="-0" y="3" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="C1_C1206">
<description>Tu loc nguon 5 V vao</description>
<smd name="1" x="-0" y="-0" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<smd name="2" x="-0" y="3" dx="1.8" dy="1.4" layer="1" roundness="100"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="C4_C1206">
<description>Tu loc canh chan 5V cua ESP32</description>
<smd name="1" x="-0" y="-0" dx="1.8" dy="1.3" layer="1" roundness="100"/>
<smd name="2" x="-0" y="-2.54" dx="1.8" dy="1.3" layer="1" roundness="100"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
<package name="R1_R1206">
<description>Dien tro LED bao nguon</description>
<smd name="1" x="-0" y="-0" dx="1.4" dy="1.8" layer="1" roundness="100"/>
<smd name="2" x="-3.2" y="-0" dx="1.4" dy="1.8" layer="1" roundness="100"/>
<text x="0" y="1.5" size="1" layer="25">&gt;NAME</text>
</package>
</packages>
<symbols>
<symbol name="U1_SYM">
<wire x1="-7.62" y1="29.21" x2="7.62" y2="29.21" width="0.254" layer="94"/>
<wire x1="7.62" y1="29.21" x2="7.62" y2="-29.21" width="0.254" layer="94"/>
<wire x1="7.62" y1="-29.21" x2="-7.62" y2="-29.21" width="0.254" layer="94"/>
<wire x1="-7.62" y1="-29.21" x2="-7.62" y2="29.21" width="0.254" layer="94"/>
<text x="-7.62" y="30.21" size="1.778" layer="95">&gt;NAME</text>
<text x="-7.62" y="-32.01" size="1.778" layer="96">&gt;VALUE</text>
<pin name="3V3@J1-1" x="-12.7" y="26.67" length="middle" direction="pas" rot="R0"/>
<pin name="3V3@J1-2" x="-12.7" y="24.13" length="middle" direction="pas" rot="R0"/>
<pin name="RST@J1-3" x="-12.7" y="21.59" length="middle" direction="pas" rot="R0"/>
<pin name="IO4@J1-4" x="-12.7" y="19.05" length="middle" direction="pas" rot="R0"/>
<pin name="IO5@J1-5" x="-12.7" y="16.51" length="middle" direction="pas" rot="R0"/>
<pin name="IO6@J1-6" x="-12.7" y="13.97" length="middle" direction="pas" rot="R0"/>
<pin name="IO7@J1-7" x="-12.7" y="11.43" length="middle" direction="pas" rot="R0"/>
<pin name="IO15@J1-8" x="-12.7" y="8.89" length="middle" direction="pas" rot="R0"/>
<pin name="IO16@J1-9" x="-12.7" y="6.35" length="middle" direction="pas" rot="R0"/>
<pin name="IO17@J1-10" x="-12.7" y="3.81" length="middle" direction="pas" rot="R0"/>
<pin name="IO18@J1-11" x="-12.7" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="IO8@J1-12" x="-12.7" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="IO3@J1-13" x="-12.7" y="-3.81" length="middle" direction="pas" rot="R0"/>
<pin name="IO46@J1-14" x="-12.7" y="-6.35" length="middle" direction="pas" rot="R0"/>
<pin name="IO9@J1-15" x="-12.7" y="-8.89" length="middle" direction="pas" rot="R0"/>
<pin name="IO10@J1-16" x="-12.7" y="-11.43" length="middle" direction="pas" rot="R0"/>
<pin name="IO11@J1-17" x="-12.7" y="-13.97" length="middle" direction="pas" rot="R0"/>
<pin name="IO12@J1-18" x="-12.7" y="-16.51" length="middle" direction="pas" rot="R0"/>
<pin name="IO13@J1-19" x="-12.7" y="-19.05" length="middle" direction="pas" rot="R0"/>
<pin name="IO14@J1-20" x="-12.7" y="-21.59" length="middle" direction="pas" rot="R0"/>
<pin name="5V@J1-21" x="-12.7" y="-24.13" length="middle" direction="pas" rot="R0"/>
<pin name="G@J1-22" x="-12.7" y="-26.67" length="middle" direction="pas" rot="R0"/>
<pin name="G@J3-1" x="12.7" y="26.67" length="middle" direction="pas" rot="R180"/>
<pin name="TX@J3-2" x="12.7" y="24.13" length="middle" direction="pas" rot="R180"/>
<pin name="RX@J3-3" x="12.7" y="21.59" length="middle" direction="pas" rot="R180"/>
<pin name="IO1@J3-4" x="12.7" y="19.05" length="middle" direction="pas" rot="R180"/>
<pin name="IO2@J3-5" x="12.7" y="16.51" length="middle" direction="pas" rot="R180"/>
<pin name="IO42@J3-6" x="12.7" y="13.97" length="middle" direction="pas" rot="R180"/>
<pin name="IO41@J3-7" x="12.7" y="11.43" length="middle" direction="pas" rot="R180"/>
<pin name="IO40@J3-8" x="12.7" y="8.89" length="middle" direction="pas" rot="R180"/>
<pin name="IO39@J3-9" x="12.7" y="6.35" length="middle" direction="pas" rot="R180"/>
<pin name="IO38@J3-10" x="12.7" y="3.81" length="middle" direction="pas" rot="R180"/>
<pin name="IO37@J3-11" x="12.7" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="IO36@J3-12" x="12.7" y="-1.27" length="middle" direction="pas" rot="R180"/>
<pin name="IO35@J3-13" x="12.7" y="-3.81" length="middle" direction="pas" rot="R180"/>
<pin name="IO0@J3-14" x="12.7" y="-6.35" length="middle" direction="pas" rot="R180"/>
<pin name="IO45@J3-15" x="12.7" y="-8.89" length="middle" direction="pas" rot="R180"/>
<pin name="IO48@J3-16" x="12.7" y="-11.43" length="middle" direction="pas" rot="R180"/>
<pin name="IO47@J3-17" x="12.7" y="-13.97" length="middle" direction="pas" rot="R180"/>
<pin name="IO21@J3-18" x="12.7" y="-16.51" length="middle" direction="pas" rot="R180"/>
<pin name="IO20@J3-19" x="12.7" y="-19.05" length="middle" direction="pas" rot="R180"/>
<pin name="IO19@J3-20" x="12.7" y="-21.59" length="middle" direction="pas" rot="R180"/>
<pin name="G@J3-21" x="12.7" y="-24.13" length="middle" direction="pas" rot="R180"/>
<pin name="G@J3-22" x="12.7" y="-26.67" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="U2_SYM">
<wire x1="-5.08" y1="6.35" x2="5.08" y2="6.35" width="0.254" layer="94"/>
<wire x1="5.08" y1="6.35" x2="5.08" y2="-6.35" width="0.254" layer="94"/>
<wire x1="5.08" y1="-6.35" x2="-5.08" y2="-6.35" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-6.35" x2="-5.08" y2="6.35" width="0.254" layer="94"/>
<text x="-5.08" y="7.35" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-9.15" size="1.778" layer="96">&gt;VALUE</text>
<pin name="VCC@1" x="-10.16" y="3.81" length="middle" direction="pas" rot="R0"/>
<pin name="GND@2" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="SCL@3" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="SDA@4" x="-10.16" y="-3.81" length="middle" direction="pas" rot="R0"/>
<pin name="XDA@5" x="10.16" y="3.81" length="middle" direction="pas" rot="R180"/>
<pin name="XCL@6" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="AD0@7" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
<pin name="INT@8" x="10.16" y="-3.81" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="U3_SYM">
<wire x1="-5.08" y1="3.81" x2="5.08" y2="3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="3.81" x2="5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="-3.81" x2="-5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-3.81" x2="-5.08" y2="3.81" width="0.254" layer="94"/>
<text x="-5.08" y="4.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-6.61" size="1.778" layer="96">&gt;VALUE</text>
<pin name="VCC@1" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="GND@2" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="SCL@3" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="SDA@4" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="J3_SYM">
<wire x1="-5.08" y1="3.81" x2="5.08" y2="3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="3.81" x2="5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="-3.81" x2="-5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-3.81" x2="-5.08" y2="3.81" width="0.254" layer="94"/>
<text x="-5.08" y="4.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-6.61" size="1.778" layer="96">&gt;VALUE</text>
<pin name="TXD@1" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="RXD@2" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="5V@3" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="GND@4" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="J4_SYM">
<wire x1="-5.08" y1="3.81" x2="5.08" y2="3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="3.81" x2="5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="-3.81" x2="-5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-3.81" x2="-5.08" y2="3.81" width="0.254" layer="94"/>
<text x="-5.08" y="4.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-6.61" size="1.778" layer="96">&gt;VALUE</text>
<pin name="SCL@1" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="SDA@2" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="3V3@3" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="GND@4" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="U4_SYM">
<wire x1="-5.08" y1="3.81" x2="5.08" y2="3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="3.81" x2="5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="5.08" y1="-3.81" x2="-5.08" y2="-3.81" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-3.81" x2="-5.08" y2="3.81" width="0.254" layer="94"/>
<text x="-5.08" y="4.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-6.61" size="1.778" layer="96">&gt;VALUE</text>
<pin name="VIN@3" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="VOUT@2" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="GND@1" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="TAB@4" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="J1_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="GND@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="+5V@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="J2_SYM">
<wire x1="-5.08" y1="6.35" x2="5.08" y2="6.35" width="0.254" layer="94"/>
<wire x1="5.08" y1="6.35" x2="5.08" y2="-6.35" width="0.254" layer="94"/>
<wire x1="5.08" y1="-6.35" x2="-5.08" y2="-6.35" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-6.35" x2="-5.08" y2="6.35" width="0.254" layer="94"/>
<text x="-5.08" y="7.35" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-9.15" size="1.778" layer="96">&gt;VALUE</text>
<pin name="M3_S@1" x="-10.16" y="3.81" length="middle" direction="pas" rot="R0"/>
<pin name="M3_G@2" x="-10.16" y="1.27" length="middle" direction="pas" rot="R0"/>
<pin name="M2_S@3" x="-10.16" y="-1.27" length="middle" direction="pas" rot="R0"/>
<pin name="M2_G@4" x="-10.16" y="-3.81" length="middle" direction="pas" rot="R0"/>
<pin name="M4_S@5" x="10.16" y="3.81" length="middle" direction="pas" rot="R180"/>
<pin name="M4_G@6" x="10.16" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="M1_S@7" x="10.16" y="-1.27" length="middle" direction="pas" rot="R180"/>
<pin name="M1_G@8" x="10.16" y="-3.81" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="D1_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="A@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="K@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="R1_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="2@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="C1_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="2@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="C2_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="2@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="C3_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="2@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="C4_SYM">
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="5.08" y1="-2.54" x2="-5.08" y2="-2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="-5.08" y2="2.54" width="0.254" layer="94"/>
<text x="-5.08" y="3.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-5.08" y="-5.34" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1@1" x="-10.16" y="0" length="middle" direction="pas" rot="R0"/>
<pin name="2@2" x="10.16" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
</symbols><devicesets>
<deviceset name="U1_DEV" prefix="U"><description>ESP32-S3-DevKitC-1 44 chan, 2 rao cai 1x22, anten huong mui drone</description><gates><gate name="G$1" symbol="U1_SYM" x="0" y="0"/></gates><devices><device name="" package="U1_ESP32S3_DEVKITC1_2x22"><connects><connect gate="G$1" pin="3V3@J1-1" pad="J1-1"/><connect gate="G$1" pin="3V3@J1-2" pad="J1-2"/><connect gate="G$1" pin="RST@J1-3" pad="J1-3"/><connect gate="G$1" pin="IO4@J1-4" pad="J1-4"/><connect gate="G$1" pin="IO5@J1-5" pad="J1-5"/><connect gate="G$1" pin="IO6@J1-6" pad="J1-6"/><connect gate="G$1" pin="IO7@J1-7" pad="J1-7"/><connect gate="G$1" pin="IO15@J1-8" pad="J1-8"/><connect gate="G$1" pin="IO16@J1-9" pad="J1-9"/><connect gate="G$1" pin="IO17@J1-10" pad="J1-10"/><connect gate="G$1" pin="IO18@J1-11" pad="J1-11"/><connect gate="G$1" pin="IO8@J1-12" pad="J1-12"/><connect gate="G$1" pin="IO3@J1-13" pad="J1-13"/><connect gate="G$1" pin="IO46@J1-14" pad="J1-14"/><connect gate="G$1" pin="IO9@J1-15" pad="J1-15"/><connect gate="G$1" pin="IO10@J1-16" pad="J1-16"/><connect gate="G$1" pin="IO11@J1-17" pad="J1-17"/><connect gate="G$1" pin="IO12@J1-18" pad="J1-18"/><connect gate="G$1" pin="IO13@J1-19" pad="J1-19"/><connect gate="G$1" pin="IO14@J1-20" pad="J1-20"/><connect gate="G$1" pin="5V@J1-21" pad="J1-21"/><connect gate="G$1" pin="G@J1-22" pad="J1-22"/><connect gate="G$1" pin="G@J3-1" pad="J3-1"/><connect gate="G$1" pin="TX@J3-2" pad="J3-2"/><connect gate="G$1" pin="RX@J3-3" pad="J3-3"/><connect gate="G$1" pin="IO1@J3-4" pad="J3-4"/><connect gate="G$1" pin="IO2@J3-5" pad="J3-5"/><connect gate="G$1" pin="IO42@J3-6" pad="J3-6"/><connect gate="G$1" pin="IO41@J3-7" pad="J3-7"/><connect gate="G$1" pin="IO40@J3-8" pad="J3-8"/><connect gate="G$1" pin="IO39@J3-9" pad="J3-9"/><connect gate="G$1" pin="IO38@J3-10" pad="J3-10"/><connect gate="G$1" pin="IO37@J3-11" pad="J3-11"/><connect gate="G$1" pin="IO36@J3-12" pad="J3-12"/><connect gate="G$1" pin="IO35@J3-13" pad="J3-13"/><connect gate="G$1" pin="IO0@J3-14" pad="J3-14"/><connect gate="G$1" pin="IO45@J3-15" pad="J3-15"/><connect gate="G$1" pin="IO48@J3-16" pad="J3-16"/><connect gate="G$1" pin="IO47@J3-17" pad="J3-17"/><connect gate="G$1" pin="IO21@J3-18" pad="J3-18"/><connect gate="G$1" pin="IO20@J3-19" pad="J3-19"/><connect gate="G$1" pin="IO19@J3-20" pad="J3-20"/><connect gate="G$1" pin="G@J3-21" pad="J3-21"/><connect gate="G$1" pin="G@J3-22" pad="J3-22"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="U2_DEV" prefix="U"><description>GY-521 cam rao cai 1x8, hang chan ben trai, chip huong len, VCC o tren</description><gates><gate name="G$1" symbol="U2_SYM" x="0" y="0"/></gates><devices><device name="" package="U2_GY521_1x8"><connects><connect gate="G$1" pin="VCC@1" pad="1"/><connect gate="G$1" pin="GND@2" pad="2"/><connect gate="G$1" pin="SCL@3" pad="3"/><connect gate="G$1" pin="SDA@4" pad="4"/><connect gate="G$1" pin="XDA@5" pad="5"/><connect gate="G$1" pin="XCL@6" pad="6"/><connect gate="G$1" pin="AD0@7" pad="7"/><connect gate="G$1" pin="INT@8" pad="8"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="U3_DEV" prefix="U"><description>OLED 0.96 inch I2C, rao cai 1x4, hang chan o mep tren</description><gates><gate name="G$1" symbol="U3_SYM" x="0" y="0"/></gates><devices><device name="" package="U3_OLED_1x4"><connects><connect gate="G$1" pin="VCC@1" pad="1"/><connect gate="G$1" pin="GND@2" pad="2"/><connect gate="G$1" pin="SCL@3" pad="3"/><connect gate="G$1" pin="SDA@4" pad="4"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="J3_DEV" prefix="J"><description>Lo han day toi MicoAir MTF-01P (UART1)</description><gates><gate name="G$1" symbol="J3_SYM" x="0" y="0"/></gates><devices><device name="" package="J3_WIRE_1x4"><connects><connect gate="G$1" pin="TXD@1" pad="1"/><connect gate="G$1" pin="RXD@2" pad="2"/><connect gate="G$1" pin="5V@3" pad="3"/><connect gate="G$1" pin="GND@4" pad="4"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="J4_DEV" prefix="J"><description>Lo han day toi BMP388/BMP390 (I2C1)</description><gates><gate name="G$1" symbol="J4_SYM" x="0" y="0"/></gates><devices><device name="" package="J4_WIRE_1x4"><connects><connect gate="G$1" pin="SCL@1" pad="1"/><connect gate="G$1" pin="SDA@2" pad="2"/><connect gate="G$1" pin="3V3@3" pad="3"/><connect gate="G$1" pin="GND@4" pad="4"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="U4_DEV" prefix="U"><description>On ap 3.3 V cho OLED va BMP388</description><gates><gate name="G$1" symbol="U4_SYM" x="0" y="0"/></gates><devices><device name="" package="U4_SOT223"><connects><connect gate="G$1" pin="VIN@3" pad="3"/><connect gate="G$1" pin="VOUT@2" pad="2"/><connect gate="G$1" pin="GND@1" pad="1"/><connect gate="G$1" pin="TAB@4" pad="4"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="J1_DEV" prefix="J"><description>Nguon 5 V vao (tu mach ha ap / UBEC)</description><gates><gate name="G$1" symbol="J1_SYM" x="0" y="0"/></gates><devices><device name="" package="J1_TB350_2"><connects><connect gate="G$1" pin="GND@1" pad="1"/><connect gate="G$1" pin="+5V@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="J2_DEV" prefix="J"><description>4 domino 2 chan 3.5 mm ghep lien: S va G cho M3 M2 M4 M1</description><gates><gate name="G$1" symbol="J2_SYM" x="0" y="0"/></gates><devices><device name="" package="J2_TB350_8"><connects><connect gate="G$1" pin="M3_S@1" pad="1"/><connect gate="G$1" pin="M3_G@2" pad="2"/><connect gate="G$1" pin="M2_S@3" pad="3"/><connect gate="G$1" pin="M2_G@4" pad="4"/><connect gate="G$1" pin="M4_S@5" pad="5"/><connect gate="G$1" pin="M4_G@6" pad="6"/><connect gate="G$1" pin="M1_S@7" pad="7"/><connect gate="G$1" pin="M1_G@8" pad="8"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="D1_DEV" prefix="D"><description>LED bao nguon 5 V</description><gates><gate name="G$1" symbol="D1_SYM" x="0" y="0"/></gates><devices><device name="" package="D1_LED3MM"><connects><connect gate="G$1" pin="A@1" pad="1"/><connect gate="G$1" pin="K@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="R1_DEV" prefix="R"><description>Dien tro LED bao nguon</description><gates><gate name="G$1" symbol="R1_SYM" x="0" y="0"/></gates><devices><device name="" package="R1_R1206"><connects><connect gate="G$1" pin="1@1" pad="1"/><connect gate="G$1" pin="2@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="C1_DEV" prefix="C"><description>Tu loc nguon 5 V vao</description><gates><gate name="G$1" symbol="C1_SYM" x="0" y="0"/></gates><devices><device name="" package="C1_C1206"><connects><connect gate="G$1" pin="1@1" pad="1"/><connect gate="G$1" pin="2@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="C2_DEV" prefix="C"><description>Tu vao AMS1117</description><gates><gate name="G$1" symbol="C2_SYM" x="0" y="0"/></gates><devices><device name="" package="C2_C1206"><connects><connect gate="G$1" pin="1@1" pad="1"/><connect gate="G$1" pin="2@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="C3_DEV" prefix="C"><description>Tu ra AMS1117</description><gates><gate name="G$1" symbol="C3_SYM" x="0" y="0"/></gates><devices><device name="" package="C3_C1206"><connects><connect gate="G$1" pin="1@1" pad="1"/><connect gate="G$1" pin="2@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
<deviceset name="C4_DEV" prefix="C"><description>Tu loc canh chan 5V cua ESP32</description><gates><gate name="G$1" symbol="C4_SYM" x="0" y="0"/></gates><devices><device name="" package="C4_C1206"><connects><connect gate="G$1" pin="1@1" pad="1"/><connect gate="G$1" pin="2@2" pad="2"/></connects><technologies><technology name=""/></technologies></device></devices></deviceset>
</devicesets></library></libraries>
<attributes/><variantdefs/><classes><class number="0" name="default" width="0" drill="0"/></classes>
<parts>
<part name="U1" library="DroneFC" deviceset="U1_DEV" device="" value="ESP32-S3-DevKitC-1"/>
<part name="U2" library="DroneFC" deviceset="U2_DEV" device="" value="GY-521 MPU6050"/>
<part name="U3" library="DroneFC" deviceset="U3_DEV" device="" value="OLED SSD1306 0.96"/>
<part name="J3" library="DroneFC" deviceset="J3_DEV" device="" value="MTF-01P"/>
<part name="J4" library="DroneFC" deviceset="J4_DEV" device="" value="BMP388"/>
<part name="U4" library="DroneFC" deviceset="U4_DEV" device="" value="AMS1117-3.3"/>
<part name="J1" library="DroneFC" deviceset="J1_DEV" device="" value="Domino 3.5 mm 2P"/>
<part name="J2" library="DroneFC" deviceset="J2_DEV" device="" value="Domino 3.5 mm 4 x 2P"/>
<part name="D1" library="DroneFC" deviceset="D1_DEV" device="" value="LED 3 mm"/>
<part name="R1" library="DroneFC" deviceset="R1_DEV" device="" value="1k 1206"/>
<part name="C1" library="DroneFC" deviceset="C1_DEV" device="" value="22uF 10V 1206"/>
<part name="C2" library="DroneFC" deviceset="C2_DEV" device="" value="10uF 16V 1206"/>
<part name="C3" library="DroneFC" deviceset="C3_DEV" device="" value="22uF 10V 1206"/>
<part name="C4" library="DroneFC" deviceset="C4_DEV" device="" value="22uF 10V 1206"/>
</parts>
<sheets><sheet><plain>
<text x="0" y="250" size="3.81" layer="97">DroneFC S3 v3.0, so do nguyen ly (net noi theo ten nhan)</text>
</plain><instances>
<instance part="U1" gate="G$1" x="40.64" y="189.52"/>
<instance part="U2" gate="G$1" x="127" y="212.38"/>
<instance part="U3" gate="G$1" x="127" y="189.52"/>
<instance part="J3" gate="G$1" x="127" y="169.2"/>
<instance part="J4" gate="G$1" x="127" y="148.88"/>
<instance part="U4" gate="G$1" x="127" y="128.56"/>
<instance part="J1" gate="G$1" x="200.66" y="216.19"/>
<instance part="J2" gate="G$1" x="200.66" y="194.6"/>
<instance part="D1" gate="G$1" x="200.66" y="173.01"/>
<instance part="R1" gate="G$1" x="200.66" y="155.23"/>
<instance part="C1" gate="G$1" x="200.66" y="137.45"/>
<instance part="C2" gate="G$1" x="200.66" y="119.67"/>
<instance part="C3" gate="G$1" x="200.66" y="101.89"/>
<instance part="C4" gate="G$1" x="200.66" y="84.11"/>
</instances><busses/><nets>
<net name="+3V3" class="0"><segment><pinref part="U3" gate="G$1" pin="VCC@1"/><wire x1="116.84" y1="190.79" x2="111.76" y2="190.79" width="0.1524" layer="91"/><label x="111.76" y="190.79" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J4" gate="G$1" pin="3V3@3"/><wire x1="137.16" y1="150.15" x2="142.24" y2="150.15" width="0.1524" layer="91"/><label x="142.24" y="150.15" size="1.27" layer="95"/></segment><segment><pinref part="U4" gate="G$1" pin="VOUT@2"/><wire x1="116.84" y1="127.29" x2="111.76" y2="127.29" width="0.1524" layer="91"/><label x="111.76" y="127.29" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="U4" gate="G$1" pin="TAB@4"/><wire x1="137.16" y1="127.29" x2="142.24" y2="127.29" width="0.1524" layer="91"/><label x="142.24" y="127.29" size="1.27" layer="95"/></segment><segment><pinref part="C3" gate="G$1" pin="1@1"/><wire x1="190.5" y1="101.89" x2="185.42" y2="101.89" width="0.1524" layer="91"/><label x="185.42" y="101.89" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="+5V" class="0"><segment><pinref part="U1" gate="G$1" pin="5V@J1-21"/><wire x1="27.94" y1="165.39" x2="22.86" y2="165.39" width="0.1524" layer="91"/><label x="22.86" y="165.39" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="U2" gate="G$1" pin="VCC@1"/><wire x1="116.84" y1="216.19" x2="111.76" y2="216.19" width="0.1524" layer="91"/><label x="111.76" y="216.19" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J3" gate="G$1" pin="5V@3"/><wire x1="137.16" y1="170.47" x2="142.24" y2="170.47" width="0.1524" layer="91"/><label x="142.24" y="170.47" size="1.27" layer="95"/></segment><segment><pinref part="U4" gate="G$1" pin="VIN@3"/><wire x1="116.84" y1="129.83" x2="111.76" y2="129.83" width="0.1524" layer="91"/><label x="111.76" y="129.83" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J1" gate="G$1" pin="+5V@2"/><wire x1="210.82" y1="216.19" x2="215.9" y2="216.19" width="0.1524" layer="91"/><label x="215.9" y="216.19" size="1.27" layer="95"/></segment><segment><pinref part="R1" gate="G$1" pin="1@1"/><wire x1="190.5" y1="155.23" x2="185.42" y2="155.23" width="0.1524" layer="91"/><label x="185.42" y="155.23" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="C1" gate="G$1" pin="1@1"/><wire x1="190.5" y1="137.45" x2="185.42" y2="137.45" width="0.1524" layer="91"/><label x="185.42" y="137.45" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="C2" gate="G$1" pin="1@1"/><wire x1="190.5" y1="119.67" x2="185.42" y2="119.67" width="0.1524" layer="91"/><label x="185.42" y="119.67" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="C4" gate="G$1" pin="1@1"/><wire x1="190.5" y1="84.11" x2="185.42" y2="84.11" width="0.1524" layer="91"/><label x="185.42" y="84.11" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="ESC_M1" class="0"><segment><pinref part="U1" gate="G$1" pin="IO11@J1-17"/><wire x1="27.94" y1="175.55" x2="22.86" y2="175.55" width="0.1524" layer="91"/><label x="22.86" y="175.55" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M1_S@7"/><wire x1="210.82" y1="193.33" x2="215.9" y2="193.33" width="0.1524" layer="91"/><label x="215.9" y="193.33" size="1.27" layer="95"/></segment></net>
<net name="ESC_M2" class="0"><segment><pinref part="U1" gate="G$1" pin="IO13@J1-19"/><wire x1="27.94" y1="170.47" x2="22.86" y2="170.47" width="0.1524" layer="91"/><label x="22.86" y="170.47" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M2_S@3"/><wire x1="190.5" y1="193.33" x2="185.42" y2="193.33" width="0.1524" layer="91"/><label x="185.42" y="193.33" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="ESC_M3" class="0"><segment><pinref part="U1" gate="G$1" pin="IO14@J1-20"/><wire x1="27.94" y1="167.93" x2="22.86" y2="167.93" width="0.1524" layer="91"/><label x="22.86" y="167.93" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M3_S@1"/><wire x1="190.5" y1="198.41" x2="185.42" y2="198.41" width="0.1524" layer="91"/><label x="185.42" y="198.41" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="ESC_M4" class="0"><segment><pinref part="U1" gate="G$1" pin="IO12@J1-18"/><wire x1="27.94" y1="173.01" x2="22.86" y2="173.01" width="0.1524" layer="91"/><label x="22.86" y="173.01" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M4_S@5"/><wire x1="210.82" y1="198.41" x2="215.9" y2="198.41" width="0.1524" layer="91"/><label x="215.9" y="198.41" size="1.27" layer="95"/></segment></net>
<net name="GND" class="0"><segment><pinref part="U1" gate="G$1" pin="G@J1-22"/><wire x1="27.94" y1="162.85" x2="22.86" y2="162.85" width="0.1524" layer="91"/><label x="22.86" y="162.85" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="U1" gate="G$1" pin="G@J3-1"/><wire x1="53.34" y1="216.19" x2="58.42" y2="216.19" width="0.1524" layer="91"/><label x="58.42" y="216.19" size="1.27" layer="95"/></segment><segment><pinref part="U1" gate="G$1" pin="G@J3-21"/><wire x1="53.34" y1="165.39" x2="58.42" y2="165.39" width="0.1524" layer="91"/><label x="58.42" y="165.39" size="1.27" layer="95"/></segment><segment><pinref part="U1" gate="G$1" pin="G@J3-22"/><wire x1="53.34" y1="162.85" x2="58.42" y2="162.85" width="0.1524" layer="91"/><label x="58.42" y="162.85" size="1.27" layer="95"/></segment><segment><pinref part="U2" gate="G$1" pin="GND@2"/><wire x1="116.84" y1="213.65" x2="111.76" y2="213.65" width="0.1524" layer="91"/><label x="111.76" y="213.65" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="U3" gate="G$1" pin="GND@2"/><wire x1="116.84" y1="188.25" x2="111.76" y2="188.25" width="0.1524" layer="91"/><label x="111.76" y="188.25" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J3" gate="G$1" pin="GND@4"/><wire x1="137.16" y1="167.93" x2="142.24" y2="167.93" width="0.1524" layer="91"/><label x="142.24" y="167.93" size="1.27" layer="95"/></segment><segment><pinref part="J4" gate="G$1" pin="GND@4"/><wire x1="137.16" y1="147.61" x2="142.24" y2="147.61" width="0.1524" layer="91"/><label x="142.24" y="147.61" size="1.27" layer="95"/></segment><segment><pinref part="U4" gate="G$1" pin="GND@1"/><wire x1="137.16" y1="129.83" x2="142.24" y2="129.83" width="0.1524" layer="91"/><label x="142.24" y="129.83" size="1.27" layer="95"/></segment><segment><pinref part="J1" gate="G$1" pin="GND@1"/><wire x1="190.5" y1="216.19" x2="185.42" y2="216.19" width="0.1524" layer="91"/><label x="185.42" y="216.19" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M3_G@2"/><wire x1="190.5" y1="195.87" x2="185.42" y2="195.87" width="0.1524" layer="91"/><label x="185.42" y="195.87" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M2_G@4"/><wire x1="190.5" y1="190.79" x2="185.42" y2="190.79" width="0.1524" layer="91"/><label x="185.42" y="190.79" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="J2" gate="G$1" pin="M4_G@6"/><wire x1="210.82" y1="195.87" x2="215.9" y2="195.87" width="0.1524" layer="91"/><label x="215.9" y="195.87" size="1.27" layer="95"/></segment><segment><pinref part="J2" gate="G$1" pin="M1_G@8"/><wire x1="210.82" y1="190.79" x2="215.9" y2="190.79" width="0.1524" layer="91"/><label x="215.9" y="190.79" size="1.27" layer="95"/></segment><segment><pinref part="D1" gate="G$1" pin="K@2"/><wire x1="210.82" y1="173.01" x2="215.9" y2="173.01" width="0.1524" layer="91"/><label x="215.9" y="173.01" size="1.27" layer="95"/></segment><segment><pinref part="C1" gate="G$1" pin="2@2"/><wire x1="210.82" y1="137.45" x2="215.9" y2="137.45" width="0.1524" layer="91"/><label x="215.9" y="137.45" size="1.27" layer="95"/></segment><segment><pinref part="C2" gate="G$1" pin="2@2"/><wire x1="210.82" y1="119.67" x2="215.9" y2="119.67" width="0.1524" layer="91"/><label x="215.9" y="119.67" size="1.27" layer="95"/></segment><segment><pinref part="C3" gate="G$1" pin="2@2"/><wire x1="210.82" y1="101.89" x2="215.9" y2="101.89" width="0.1524" layer="91"/><label x="215.9" y="101.89" size="1.27" layer="95"/></segment><segment><pinref part="C4" gate="G$1" pin="2@2"/><wire x1="210.82" y1="84.11" x2="215.9" y2="84.11" width="0.1524" layer="91"/><label x="215.9" y="84.11" size="1.27" layer="95"/></segment></net>
<net name="I2C1_SCL" class="0"><segment><pinref part="U1" gate="G$1" pin="IO47@J3-17"/><wire x1="53.34" y1="175.55" x2="58.42" y2="175.55" width="0.1524" layer="91"/><label x="58.42" y="175.55" size="1.27" layer="95"/></segment><segment><pinref part="U3" gate="G$1" pin="SCL@3"/><wire x1="137.16" y1="190.79" x2="142.24" y2="190.79" width="0.1524" layer="91"/><label x="142.24" y="190.79" size="1.27" layer="95"/></segment><segment><pinref part="J4" gate="G$1" pin="SCL@1"/><wire x1="116.84" y1="150.15" x2="111.76" y2="150.15" width="0.1524" layer="91"/><label x="111.76" y="150.15" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="I2C1_SDA" class="0"><segment><pinref part="U1" gate="G$1" pin="IO21@J3-18"/><wire x1="53.34" y1="173.01" x2="58.42" y2="173.01" width="0.1524" layer="91"/><label x="58.42" y="173.01" size="1.27" layer="95"/></segment><segment><pinref part="U3" gate="G$1" pin="SDA@4"/><wire x1="137.16" y1="188.25" x2="142.24" y2="188.25" width="0.1524" layer="91"/><label x="142.24" y="188.25" size="1.27" layer="95"/></segment><segment><pinref part="J4" gate="G$1" pin="SDA@2"/><wire x1="116.84" y1="147.61" x2="111.76" y2="147.61" width="0.1524" layer="91"/><label x="111.76" y="147.61" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="IMU_INT" class="0"><segment><pinref part="U1" gate="G$1" pin="IO42@J3-6"/><wire x1="53.34" y1="203.49" x2="58.42" y2="203.49" width="0.1524" layer="91"/><label x="58.42" y="203.49" size="1.27" layer="95"/></segment><segment><pinref part="U2" gate="G$1" pin="INT@8"/><wire x1="137.16" y1="208.57" x2="142.24" y2="208.57" width="0.1524" layer="91"/><label x="142.24" y="208.57" size="1.27" layer="95"/></segment></net>
<net name="IMU_SCL" class="0"><segment><pinref part="U1" gate="G$1" pin="IO40@J3-8"/><wire x1="53.34" y1="198.41" x2="58.42" y2="198.41" width="0.1524" layer="91"/><label x="58.42" y="198.41" size="1.27" layer="95"/></segment><segment><pinref part="U2" gate="G$1" pin="SCL@3"/><wire x1="116.84" y1="211.11" x2="111.76" y2="211.11" width="0.1524" layer="91"/><label x="111.76" y="211.11" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="IMU_SDA" class="0"><segment><pinref part="U1" gate="G$1" pin="IO41@J3-7"/><wire x1="53.34" y1="200.95" x2="58.42" y2="200.95" width="0.1524" layer="91"/><label x="58.42" y="200.95" size="1.27" layer="95"/></segment><segment><pinref part="U2" gate="G$1" pin="SDA@4"/><wire x1="116.84" y1="208.57" x2="111.76" y2="208.57" width="0.1524" layer="91"/><label x="111.76" y="208.57" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="LED_A" class="0"><segment><pinref part="D1" gate="G$1" pin="A@1"/><wire x1="190.5" y1="173.01" x2="185.42" y2="173.01" width="0.1524" layer="91"/><label x="185.42" y="173.01" size="1.27" layer="95" rot="R180"/></segment><segment><pinref part="R1" gate="G$1" pin="2@2"/><wire x1="210.82" y1="155.23" x2="215.9" y2="155.23" width="0.1524" layer="91"/><label x="215.9" y="155.23" size="1.27" layer="95"/></segment></net>
<net name="MTF_RX" class="0"><segment><pinref part="U1" gate="G$1" pin="IO2@J3-5"/><wire x1="53.34" y1="206.03" x2="58.42" y2="206.03" width="0.1524" layer="91"/><label x="58.42" y="206.03" size="1.27" layer="95"/></segment><segment><pinref part="J3" gate="G$1" pin="RXD@2"/><wire x1="116.84" y1="167.93" x2="111.76" y2="167.93" width="0.1524" layer="91"/><label x="111.76" y="167.93" size="1.27" layer="95" rot="R180"/></segment></net>
<net name="MTF_TX" class="0"><segment><pinref part="U1" gate="G$1" pin="IO1@J3-4"/><wire x1="53.34" y1="208.57" x2="58.42" y2="208.57" width="0.1524" layer="91"/><label x="58.42" y="208.57" size="1.27" layer="95"/></segment><segment><pinref part="J3" gate="G$1" pin="TXD@1"/><wire x1="116.84" y1="170.47" x2="111.76" y2="170.47" width="0.1524" layer="91"/><label x="111.76" y="170.47" size="1.27" layer="95" rot="R180"/></segment></net>
</nets></sheet></sheets></schematic></drawing></eagle>
