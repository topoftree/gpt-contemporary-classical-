const by=id=>document.getElementById(id), clamp=(x,l=0,h=1)=>Math.min(h,Math.max(l,x))
const track=by('track'), play=by('play'), seek=by('seek'), volume=by('volume'), mute=by('mute')
const notes=by('journal'), full=by('full'), field=by('field'), plate=by('plate')
const pads=[...document.querySelectorAll('aside button')], chapters=[...document.querySelectorAll('nav button')]
const starts=[0,32,76,104,160], D=192, TAU=Math.PI*2, {sin,cos,PI}=Math
const wave=by('wave'), wctx=wave.getContext('2d')
let ch=-1, mode=0, muted=false, loud=.8, scrub=false, msgTimer, lastProgress=-1
function message(s){
  const el=by('status')
  el.hidden=false;el.textContent=s;clearTimeout(msgTimer)
  msgTimer=setTimeout(()=>el.hidden=true,3700)
}
function label(button,s){button.title=s;button.setAttribute('aria-label',s)}
function fmt(t){return [Math.floor(t/60),Math.floor(t%60)].map(n=>('0'+n).slice(-2)).join(':')}
function fit(canvas,c,max=2){
  let z=Math.min(max,window.devicePixelRatio||1)
  canvas.width=Math.round(canvas.clientWidth*z);canvas.height=Math.round(canvas.clientHeight*z)
  c.setTransform(z,0,0,z,0,0)
}
function timeline(t){
  const W=wave.clientWidth,H=wave.clientHeight,mid=H/2,n=Math.max(1,Math.floor(W/(W<350?2.45:3.3))),a=energy.wave
  wctx.clearRect(0,0,W,H)
  for(let i=0;i<n;i++){
    let h=0,k=Math.floor(i*a.length/n),end=Math.max(k+1,Math.round((i+1)*a.length/n))
    for(;k<end;k++) h=Math.max(h,a[k]||0)
    h=Math.max(1.2,mid*.81*Math.pow(h/255,1.62))
    const x=(i+.5)*W/n
    wctx.fillStyle=x<t/D*W?'#fa573a':'#888177'
    wctx.fillRect(x-.72,mid-h,1.44,h*2)
  }
  for(const a of starts.slice(1)){
    const x=a/D*W
    wctx.fillStyle='#746d63';wctx.fillRect(x-.4,0,.8,4);wctx.fillRect(x-.4,H-4,.8,4)
  }
  wctx.fillStyle='#ff5536'
  wctx.fillRect(clamp(t/D*W,0,W-2),1,2,H-2)
}
function update(t,force=false){
  t=clamp(t,0,D)
  if(Math.abs(t-lastProgress)<.065&&!force)return
  lastProgress=t
  by('time').textContent=fmt(t)
  if(!scrub)seek.value=t
  seek.setAttribute('aria-valuetext',fmt(t))
  const k=starts.filter(a=>t>=a).length-1
  if(k!==ch){ch=k;chapters.forEach((n,i)=>n.setAttribute('aria-current',i===k))}
  timeline(t)
}
const triangle=by('playpath').getAttribute('d')
function transport(){
  const paused=track.paused||track.ended
  label(play,paused?(track.ended?'重新播放':'播放'):'暂停')
  by('playpath').setAttribute('d',paused?triangle:'M5 4h5v16H5zM14 4h5v16h-5z')
  update(track.ended?D:track.currentTime,true)
}
function start(){
  if(track.ended||track.currentTime>=D)track.currentTime=0
  track.play().catch(e=>{if(e.name!=='AbortError')message('无法播放，请用浏览器打开本地 HTML 文件')})
}
function toggle(){if(track.paused)start();else track.pause()}
function go(t){
  try{track.currentTime=clamp(t,0,D)}catch(e){message('音乐载入中，请稍候')}
  update(t,true)
}
play.onclick=toggle
chapters.forEach((button,i)=>button.onclick=()=>{go(starts[i]);start()})
for(const e of ['play','pause','ended','loadedmetadata','seeked'])track.addEventListener(e,transport)
track.addEventListener('timeupdate',()=>{if(!scrub)update(track.currentTime)})
track.addEventListener('error',()=>message('音频载入失败，请用浏览器打开完整文件'))
seek.onpointerdown=()=>scrub=true
seek.oninput=()=>go(+seek.value)
seek.onchange=()=>{scrub=false;go(+seek.value)}
for(const e of ['pointerup','pointercancel','blur'])seek.addEventListener(e,()=>scrub=false)
function gain(){
  const vol=muted?0:loud
  track.muted=vol===0;track.volume=vol
  if(master)master.gain.setTargetAtTime(vol,ac.currentTime,.012)
  label(mute,vol?'静音':'取消静音')
  by('speaker').setAttribute('d',vol?'M16 8a6 6 0 010 8m3-11a10 10 0 010 14':'M16 9l6 6m0-6-6 6')
  volume.value=Math.round(vol*100);volume.style.setProperty('--vol',vol*100+'%')
}
volume.oninput=()=>{loud=volume.value/100;muted=false;gain()}
mute.onclick=()=>{if(!loud){loud=.8;muted=false}else muted=!muted;gain()}
by('notes').onclick=()=>notes.showModal()
by('close').onclick=()=>notes.close()
notes.onclick=e=>{if(e.target===notes){
  let r=notes.getBoundingClientRect()
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)notes.close()
}}
if(!document.fullscreenEnabled)full.hidden=true
full.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch(e){message('当前浏览器不支持全屏')}}
document.addEventListener('fullscreenchange',()=>{
  const active=!!document.fullscreenElement
  label(full,active?'退出全屏':'全屏')
  full.querySelector('path').setAttribute('d',active?'M4 8h4V4m8 0v4h4M4 16h4v4m12-4h-4v4':'M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4')
})
// Three calligraphic notations.
for(let i=0;i<8;i++){
  by('glyph0').innerHTML+='<ellipse cx="22" cy="19" rx="'+(6+.76*i)+'" ry="16" transform="rotate('+(i*13-29)+' 22 19)" opacity="'+(.43+.074*i)+'"/>'
  by('glyph1').innerHTML+='<path opacity="'+(.5+.068*i)+'" d="M2 '+(18+i*1.85)+' C 13 '+(-12+i*3)+' 24 '+(62-i*3)+' 42 '+(5+i*1.8)+'"/>'
}
for(let i=1;i<=68;i++){
  let a=2.4*i,r=Math.sqrt(i)*2.12
  by('glyph2').innerHTML+='<circle stroke="none" fill="currentColor" cx="'+(22+1.1*cos(a)*r)+'" cy="'+(19+sin(a)*r)+'" r="'+(.44+1.03*(1-i/69))+'"/>'
}
