// Phone page: 2 joysticks, ARM button, live telemetry, and a TUNE panel (sliders apply instantly, Save keeps them).
#pragma once
static const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Elyssa drone</title><style>
*{box-sizing:border-box;touch-action:none;user-select:none;-webkit-user-select:none}
body{margin:0;background:#111;color:#eee;font:14px system-ui;height:100vh;overflow:hidden}
#top{display:flex;gap:8px;align-items:center;padding:6px 8px;background:#222}
#top b{flex:1}button{font:inherit;padding:8px 14px;border:0;border-radius:6px;background:#444;color:#fff}
#arm.on{background:#c22}#sticks{display:flex;justify-content:space-around;align-items:center;height:calc(100vh - 46px)}
.pad{width:42vmin;height:42vmin;border-radius:50%;background:#2a2a2a;position:relative;border:2px solid #444}
.knob{width:34%;height:34%;border-radius:50%;background:#4a8;position:absolute;left:33%;top:33%}
#tune{display:none;position:absolute;inset:46px 0 0 0;background:#181818;overflow:auto;padding:8px 12px;touch-action:pan-y}
#tune *{touch-action:pan-y}.row{display:grid;grid-template-columns:7em 1fr 5em;gap:8px;align-items:center;margin:9px 0}
input[type=range]{width:100%}.hint{color:#999;font-size:12px;margin:2px 0 10px}
</style></head><body>
<div id="top"><button id="arm">ARM</button><b id="tel">connecting...</b><button id="tb">TUNE</button></div>
<div id="sticks"><div class="pad" id="L"><div class="knob"></div></div><div class="pad" id="R"><div class="knob"></div></div></div>
<div id="tune"><div class="hint">Changes apply at once. Press SAVE to keep them after a restart. Tune with the guide in TUNING.md.</div>
<div id="rows"></div><button id="save">SAVE</button> <button id="def">DEFAULTS</button></div>
<script>
const P=[["rp_kp","Roll/pitch P",0,0.006,0.0001],["rp_ki","Roll/pitch I",0,0.02,0.0002],["rp_kd","Roll/pitch D",0,0.0002,0.000002],
["y_kp","Yaw P",0,0.012,0.0002],["y_ki","Yaw I",0,0.03,0.0005],["ang_kp","Angle P",1,12,0.1],["max_ang","Max angle",10,50,1],
["idle","Idle",0,0.2,0.005],["hover","Hover throttle",0.2,0.8,0.01],["trim_r","Trim roll",-5,5,0.1],["trim_p","Trim pitch",-5,5,0.1]];
const st={t:0,y:0,r:0,p:0,a:0};let tuning=0;
function pad(id,fx){const el=document.getElementById(id),k=el.firstChild;let pid=null;
 function mv(e){const b=el.getBoundingClientRect();let x=(e.clientX-b.left)/b.width*2-1,y=(e.clientY-b.top)/b.height*2-1;
  const m=Math.hypot(x,y);if(m>1){x/=m;y/=m}k.style.left=(33+x*33)+"%";k.style.top=(33+y*33)+"%";fx(x,-y,false)}
 el.onpointerdown=e=>{pid=e.pointerId;el.setPointerCapture(pid);mv(e)};
 el.onpointermove=e=>{if(e.pointerId===pid)mv(e)};
 el.onpointerup=el.onpointercancel=e=>{pid=null;k.style.left="33%";fx(0,0,true);k.style.top=fx.keepY?k.style.top:"33%"}}
// left: throttle (stays where you leave it) + yaw (springs back); right: roll + pitch (spring back)
const tl=(x,y,up)=>{st.y=up?0:x;if(!up)st.t=(y+1)/2;};tl.keepY=1;pad("L",tl);
pad("R",(x,y)=>{st.r=x;st.p=y});
document.getElementById("arm").onclick=()=>{st.a=st.a?0:1};
document.getElementById("tb").onclick=()=>{tuning^=1;document.getElementById("tune").style.display=tuning?"block":"none"};
function rows(v){document.getElementById("rows").innerHTML=P.map(([k,n,a,b,s])=>
 `<div class=row><span>${n}</span><input type=range id=${k} min=${a} max=${b} step=${s} value=${v[k]}><span id=${k}v>${(+v[k]).toPrecision(3)}</span></div>`).join("");
 P.forEach(([k])=>document.getElementById(k).oninput=e=>{document.getElementById(k+"v").textContent=(+e.target.value).toPrecision(3);fetch(`/set?${k}=${e.target.value}`)})}
fetch("/params").then(r=>r.json()).then(rows);
document.getElementById("save").onclick=()=>fetch("/save").then(()=>alert("Saved"));
document.getElementById("def").onclick=()=>fetch("/defaults").then(r=>r.json()).then(rows);
async function loop(){try{const r=await fetch(`/c?t=${st.t.toFixed(3)}&y=${st.y.toFixed(3)}&r=${st.r.toFixed(3)}&p=${st.p.toFixed(3)}&a=${st.a}`);
 const d=await r.json();if(!d.armed)st.a=0;const a=document.getElementById("arm");a.className=d.armed?"on":"";a.textContent=d.armed?"DISARM":"ARM";
 document.getElementById("tel").textContent=`${d.bat.toFixed(2)} V  roll ${d.roll.toFixed(0)}  pitch ${d.pitch.toFixed(0)}  ${d.msg}`}
 catch(e){document.getElementById("tel").textContent="no link"}setTimeout(loop,40)}loop();
</script></body></html>)HTML";
