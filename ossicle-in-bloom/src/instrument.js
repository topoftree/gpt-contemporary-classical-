// Web Audio voices use the tuning, the material and the seeds of the score.
let ac,master,voices,echo,reverse,readTimer
const touches=new Map(), art={x:0,y:0,w:1}, sparks=[]
const scan=document.createElement('canvas')
scan.width=scan.height=160
const scanner=scan.getContext('2d',{willReadFrequently:true})
function samplePlate(){scanner.drawImage(plate,0,0,160,160)}
if(plate.complete&&plate.naturalWidth)samplePlate();else plate.addEventListener('load',samplePlate)
function makeAudio(){
  if(!ac){
    const AC=window.AudioContext||window.webkitAudioContext
    if(!AC){message('浏览器不支持触奏，仍可播放原曲');return false}
    ac=new AC({latencyHint:'interactive'})
    master=ac.createGain();master.connect(ac.destination)
    const comp=ac.createDynamicsCompressor()
    comp.threshold.value=-16;comp.knee.value=9;comp.ratio.value=6;comp.release.value=.28
    voices=ac.createGain();voices.connect(comp);comp.connect(master)
    // A pair of unequally spaced, damped echoes.
    echo=ac.createGain();echo.gain.value=.26
    for(const [dt,p] of [[.278,-.68],[.431,.61]]){
      let d=ac.createDelay(),feed=ac.createGain(),lp=ac.createBiquadFilter()
      feed.gain.value=.29;lp.frequency.value=3200;d.delayTime.value=dt
      echo.connect(d);d.connect(lp);lp.connect(feed);feed.connect(d);lp.connect(panNode(p))
    }
    const bytes=atob(tape)
    reverse=ac.createBuffer(1,bytes.length/2,22050)
    const data=reverse.getChannelData(0)
    for(let i=0;i<data.length;i++){
      const s=bytes.charCodeAt(i*2)+256*bytes.charCodeAt(i*2+1)
      data[data.length-1-i]=(s>=32768?s-65536:s)/32768
    }
    gain()
  }
  if(ac.state!=='running')ac.resume().catch(()=>message('请再次轻触画面以启用声音'))
  return true
}
function panNode(p){
  const node=ac.createStereoPanner?ac.createStereoPanner():ac.createGain()
  if(node.pan)node.pan.value=p
  node.connect(voices)
  return node
}
const tones=[144,162,172.8,216,252,288,324,345.6,396,432,504,576,648,691.2,792,864,1008,1152]
function locate(x,y){
  const ix=clamp(x),iy=clamp(y)
  let [r,g,b]=scanner.getImageData(Math.floor(159*ix),Math.floor(159*iy),1,1).data
  const key=Math.round((1-iy)*(tones.length-1))
  return {x,y,p:ix*1.86-.93,k:clamp(.16+g/260),red:clamp((r-g)/150),key,f:tones[key]}
}
function strike(pt){
  const now=ac.currentTime,p=panNode(pt.p)
  p.connect(echo)
  for(const [ratio,amp,len] of [[1,1,2.31],[1.003,.23,1.7],[2.003,.24,.84],[3.013,.17,.66],[4.57,.21,.21],[6.856,.18,.16],[2.714,.29,.28]]){
    const osc=ac.createOscillator(),v=ac.createGain()
    osc.frequency.setValueAtTime(pt.f*ratio*1.025,now)
    osc.frequency.exponentialRampToValueAtTime(pt.f*ratio,now+.012)
    const peak=.19*amp*(ratio>2?pt.k*1.7+.09:1)
    v.gain.setValueAtTime(0,now).linearRampToValueAtTime(peak,now+.003).exponentialRampToValueAtTime(.00001,now+len*(1+pt.red*.18))
    osc.connect(v);v.connect(p)
    osc.start(now);osc.stop(now+len*1.2+.04)
  }
}
function thread(pt){
  const p=panNode(pt.p),v=ac.createGain(),now=ac.currentTime,oscs=[]
  p.connect(echo);v.connect(p)
  v.gain.setValueAtTime(0,now).setTargetAtTime(.132,now,.067)
  for(const [m,w] of [[1,1],[2.003,.36],[3,.23],[.498,.45],[5.008,.097]]){
    const osc=ac.createOscillator(),b=ac.createGain()
    osc.frequency.value=pt.f*m
    b.gain.value=w;osc.connect(b);b.connect(v);osc.start()
    oscs.push({osc,b,m,w})
  }
  return {
    bend(t){
      if(p.pan)p.pan.setTargetAtTime(t.p,ac.currentTime,.034)
      for(const {osc,b,m,w} of oscs){
        osc.frequency.setTargetAtTime(t.f*m,ac.currentTime,.054)
        b.gain.setTargetAtTime(w*(m>2?.28+t.k*1.1:1),ac.currentTime,.041)
      }
    },
    end(){
      const at=ac.currentTime
      v.gain.cancelScheduledValues(at);v.gain.setTargetAtTime(0,at,.104)
      for(const {osc} of oscs)osc.stop(at+.94)
    }
  }
}
function rain(pt){
  // Read grains in reverse chronological order at different ratios.
  const rate=clamp(pt.f/432,.4,2)
  for(let j=0;j<9;j++){
    let src=ac.createBufferSource(),v=ac.createGain()
    let now=ac.currentTime+.068*j+.026*sin(j*21+pt.p),len=.23+.127*sin(j*4.12)**2
    let off=clamp(.06+(1-clamp(pt.x))*7.1+.042*j,0,7.18)
    src.buffer=reverse;src.playbackRate.value=rate*[1,.5,1,1,1.5,1,.75,1,.5][j]
    let p=panNode(clamp(pt.p*.72+.34*sin(2.1*j),-1,1))
    v.gain.setValueAtTime(0,now).linearRampToValueAtTime(.39*(1-j/12),now+len*.69).linearRampToValueAtTime(0,now+len)
    src.connect(v);v.connect(p);p.connect(echo)
    src.start(now,off);src.stop(now+len+.02)
  }
}
function showTone(pt,m){
  by('prompt').hidden=true;by('readout').hidden=false
  by('readout').textContent=m===2?'↶  '+(8-(.06+(1-clamp(pt.x))*7.1)).toFixed(2)+' s  ·  '+clamp(pt.f/432,.4,2).toFixed(2)+'×':pt.f+' Hz'
  clearTimeout(readTimer)
  readTimer=setTimeout(()=>{by('readout').hidden=true;by('prompt').hidden=false},1320)
}
function choose(m){
  mode=m
  pads.forEach((b,i)=>b.setAttribute('aria-pressed',i===m))
  by('instruction').textContent=['轻触或滑过花瓣，弹奏骨琴','按住花瓣，上下滑动牵引长音','滑过花瓣，让声音碎片倒流'][m]
  by('readout').hidden=true;by('prompt').hidden=false
}
pads.forEach((b,i)=>b.onclick=()=>choose(i))
// A private, volatile counter-melody. Keep only note parameters, never audio.
// Reflect position and stereo field across the vertical centre of the plate.
const trace=[],slots=[160.86,162.35,162.76,163.7,165,166.52,167.05,167.9,169.05,170.4,171.65,172.73]
let heardAt=-1
function memory(t,wasSeek=false){
  if(ac&&trace.length&&!track.paused&&!wasSeek&&t>heardAt&&t-heardAt<.45){
    for(let j=0;j<trace.length;j++){
      if(heardAt>=slots[j]||t<slots[j])continue
      const pt=trace[j],now=ac.currentTime
      const p=panNode(-pt.p)
      p.connect(echo)
      for(const [ratio,amp] of [[1,1],[2.003,.29],[3.01,.11],[1.004,.24]]){
        const osc=ac.createOscillator(),v=ac.createGain(),freq=pt.f*ratio
        osc.frequency.setValueAtTime(freq*.982,now)
        osc.frequency.exponentialRampToValueAtTime(freq,now+.21)
        v.gain.setValueAtTime(0,now).linearRampToValueAtTime(.067*amp,now+.21)
            .exponentialRampToValueAtTime(.00001,now+2.37)
        osc.connect(v);v.connect(p);osc.start(now);osc.stop(now+2.41)
      }
      sparks.push({pt:{...pt,x:1-pt.x},t:performance.now(),m:1,returning:true})
    }
  }
  heardAt=t
}
track.addEventListener('seeked',()=>memory(track.currentTime,true))
track.addEventListener('timeupdate',()=>memory(track.currentTime,track.seeking))
track.addEventListener('ended',()=>{trace.length=0;heardAt=-1})
function trigger(id,pt){
  if(touches.has(id)||touches.size>=5||!makeAudio())return
  let sound
  if(mode===0)strike(pt);else if(mode===1)sound=thread(pt);else rain(pt)
  const t=performance.now()
  touches.set(id,{pt,m:mode,sound,last:t,anchor:pt})
  if(!track.paused&&track.currentTime<160){
    trace.unshift({...pt})
    if(trace.length>12)trace.length=12
    if(trace.length===1)message('这一音会在「余听」里回来')
  }
  sparks.push({pt,t,m:mode})
  showTone(pt,mode)
}
function moveTouch(id,pt){
  const o=touches.get(id)
  if(!o)return
  const t=performance.now(),a=o.anchor
  if(o.m===1){
    const key=(1-clamp(pt.y))*(tones.length-1),q=Math.floor(key)
    pt.f=Math.round(tones[q]*((tones[q+1]||tones[q])/tones[q])**(key-q))
    o.sound.bend(pt);showTone(pt,o.m)
  }
  if((pt.key!==a.key||Math.hypot(pt.x-a.x,pt.y-a.y)>.064)&&t-o.last>[76,58,157][o.m]){
    if(o.m===0)strike(pt)
    if(o.m===2)rain(pt)
    sparks.push({pt,t,m:o.m})
    showTone(pt,o.m);o.last=t;o.anchor=pt
  }
  o.pt=pt
}
function release(id){touches.get(id)?.sound?.end();touches.delete(id)}
function position(e){return locate((e.clientX-art.x)/art.w,(e.clientY-art.y)/art.w)}
field.onpointerdown=e=>{
  if(e.button>0)return
  e.preventDefault();field.setPointerCapture(e.pointerId)
  trigger(e.pointerId,position(e))
}
field.onpointermove=e=>{if(touches.has(e.pointerId))moveTouch(e.pointerId,position(e))}
for(const type of ['pointerup','pointercancel','lostpointercapture'])field.addEventListener(type,e=>release(e.pointerId))
field.oncontextmenu=e=>e.preventDefault()
const keys='asdfghjk'
document.addEventListener('keydown',e=>{
  if(notes.open||e.metaKey||e.altKey||e.ctrlKey||e.repeat)return
  let key=e.key.toLowerCase(),i=keys.indexOf(key)
  if(i>=0)trigger(key,locate(.21+i*.082,1-(4+i)/17))
  else if(['1','2','3'].includes(key))choose(+key-1)
  else if(e.code==='Space'&&(!e.target.closest('button')||e.target===play||!e.target.matches(':focus-visible'))){e.preventDefault();toggle()}
  else if(e.key==='Enter'&&e.target===field)trigger('enter',locate(.49,.47))
})
document.addEventListener('keyup',e=>release(e.key.toLowerCase()))
function allOff(){for(const key of touches.keys())release(key)}
window.addEventListener('blur',allOff);document.addEventListener('visibilitychange',allOff)
gain()
