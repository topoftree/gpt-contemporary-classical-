// A second, living engraving laid over the plate. Nothing bends the bitmap.
// All paths are in specimen coordinates, with time read from the transport.
const film=by('film'),ctx=film.getContext('2d',{alpha:true})
const still=matchMedia('(prefers-reduced-motion: reduce)')
const portrait=matchMedia('(orientation:portrait),(max-width:680px) and (min-height:560px)')
function layout(){
  const r=field.getBoundingClientRect()
  if(portrait.matches){
    const w=Math.max(1,Math.min(r.width*.98,r.height*1.035))
    Object.assign(plate.style,{width:w+'px',top:(r.top+r.height*.5)+'px'})
  }else {plate.style.width='';plate.style.top=''}
  const b=plate.getBoundingClientRect()
  art.x=b.x;art.y=b.y;art.w=b.width
  fit(film,ctx,1.75);fit(wave,wctx,2.5);update(track.currentTime,true)
}
new ResizeObserver(layout).observe(field)
window.addEventListener('resize',layout);layout()
let seed=567
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const dust=Array.from({length:330},()=>[rand(),rand(),rand(),rand(),rand()])
const cream='232,212,182',red='255,66,30'
function ink(color,a){return 'rgba('+color+','+clamp(a)+')'}
function dot(x,y,r){
  ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.fill()
}
const halo=document.createElement('canvas')
halo.width=halo.height=128
const brush=halo.getContext('2d'),light=brush.createRadialGradient(64,64,0,64,64,63)
light.addColorStop(0,'rgba(255,100,50,.99)')
light.addColorStop(.13,'rgba(255,48,12,.52)')
light.addColorStop(.42,'rgba(255,47,19,.13)')
light.addColorStop(1,'rgba(252,42,15,0)')
brush.fillStyle=light;brush.fillRect(0,0,128,128)
function glow(x,y,size,opacity=1){
  ctx.globalAlpha=clamp(opacity)
  ctx.drawImage(halo,x-size,y-size,2*size,2*size)
  ctx.globalAlpha=1
}
let lastFrame=0,life=0,low=0,mid=0,topBand=0
// Four embedded bundles of fibres that escape from distinct anchor points.
const tendrils=[
 [.46,.459, .71,.27, 1.14,.14,1.086,.41, .045,-.065],
 [.26,.60, .22,.41,-.13,.35,-.135,.62,-.051,.079],
 [.56,.43, .68,.46, 1.01,.75,1.168,.46, .029,.08],
 [.285,.694,.42,.93, .72,.944,.79,.682, .03,.052]
]
function fibre(v,i,t,strength,detail){
  const [x,y,c,d,e,f,g,h,dx,dy]=v
  const phase=t*.34+1.56*i
  let breath=sin(phase),lift=.052*breath+.043*strength,drift=.024*cos(phase*1.3)
  for(let j=0;j<detail;j++){
    const b=j/(detail-1),s=sin(PI*b),u=.8*(b-.5),p=cos(b*5+phase)*.009
    const X=g+u*dx*1.9+drift+p,Y=h+u*dy+lift+.017*s
    ctx.beginPath()
    ctx.moveTo(x,y)
    ctx.bezierCurveTo(c+dx*u,d+dy*u,e+dx*s+lift,f+u*dy*2.5-drift,X,Y)
    ctx.strokeStyle=j===0?ink(red,.59+strength*.22):ink(cream,(.07+.067*s+strength*.096)*(.58+.4*cos(j*4.71)))
    ctx.lineWidth=(j===0?.81:.56)/art.w;ctx.stroke()
    if(j===0||j===Math.floor(detail*.74)){
      ctx.fillStyle=j===0?ink(red,.85):ink(cream,.65)
      dot(X,Y,(j===0?1.65:.95)/art.w)
      if(!j)glow(X,Y,.016,.41+.41*strength)
    }
  }
}
function scatter(t,power,air){
  for(const [k,r,b,f,g] of dust){
    const a=k*TAU+t*(.001+r*.004)
    let radius=.18+.51*r+.019*sin(t*.22+b*18)+.019*air
    const x=.49+cos(a)*radius*1.11,y=.475+sin(a)*radius*.66-.146*cos(a)
    if(y<-.03||y>1.03||x<-.3||x>1.3)continue
    ctx.fillStyle=ink(g>.83?red:cream, (.07+.44*f*f)*(.69+.31*sin(t*(.26+f)+g*11))*(.87+power*.38))
    const size=(.32+.92*b**5)*(1+air*.46)/art.w
    dot(x,y,size)
  }
}
function cue(a,x,y,v,k){
  const q=a/(k===2?.73:1.66)
  if(q<0||q>=1)return
  const b=(1-q)**2
  const energy=Math.min(1,.22+v)*b
  glow(x,y,(k===0?.143:.064)*(1+q)*(.42+v),energy)
  ctx.fillStyle=ink(cream,1.4*energy)
  dot(x,y,(1.3+3.1*v)*b/art.w)
  if(k===2)return
  ctx.lineWidth=.81/art.w
  for(let i=0;i<5;i++){
    const phi=x*161+y*177+i*2.4
    const size=(.011+.127*q)*(.7+v)
    const cx=x+size*cos(phi),cy=y+size*sin(phi)
    ctx.beginPath()
    ctx.ellipse(cx,cy,size*(1.02+.156*i),size*.22,phi,0,TAU)
    ctx.strokeStyle=ink(i===0?red:cream,energy*.56);ctx.stroke()
  }
}
function flourish(pt,q,m){
  const {x,y}=pt,b=(1-q)**1.5
  const rad=.026+.206*(1-b)
  glow(x,y,.074+.096*q,b)
  ctx.strokeStyle=ink(cream,b)
  ctx.lineWidth=1/art.w
  ctx.beginPath();ctx.arc(x,y,5/art.w,0,TAU);ctx.stroke()
  for(let j=0;j<17;j++){
    const a=j*2.4+q*.4+x*3,L=rad*(.33+.67*sin(j*1.43)**2)
    const X=x+L*cos(a),Y=y+L*sin(a)
    ctx.beginPath()
    ctx.moveTo(x,y)
    ctx.quadraticCurveTo(x+L*cos(a-.63),y+.63*L*sin(a-.63),X,Y)
    ctx.strokeStyle=ink(j%3===0?red:cream,b*.67)
    if(m!==2)ctx.stroke()
    ctx.fillStyle=ink(j%3===0?red:cream,b)
    dot(X,Y,(j%3===0?2:1.14)/art.w)
  }
}
function frame(now){
  requestAnimationFrame(frame)
  const silent=track.paused||track.ended,active=touches.size||sparks.length
  if(now-lastFrame<(active?15:silent?49:30))return
  const dt=Math.min(80,now-lastFrame);lastFrame=now
  if(!still.matches)life+=dt*(silent?.00047:.001)
  const t=Math.min(track.currentTime,D),n=Math.min(4799,Math.floor(t*25))
  const get=(name)=>silent||still.matches?0:energy[name][n]/255
  low+=.27*(get('low')-low);mid+=.21*(get('mid')-mid);topBand+=.31*(get('air')-topBand)
  ctx.clearRect(0,0,film.clientWidth,film.clientHeight)
  ctx.save();ctx.translate(art.x,art.y);ctx.scale(art.w,art.w)
  ctx.globalCompositeOperation='lighter'
  const tension=([.3,.68,.15,1,.21][ch]||.28)*mid
  if(!portrait.matches)for(let i=0;i<3;i++)fibre(tendrils[i],i,life,low*.55+tension,18)
  if(!silent)fibre(tendrils[3],3,life,mid,12)
  scatter(life,tension,topBand)
  if(!silent&&!still.matches){
    const breath=.035+low*.071
    glow(.474,.446,breath,.65*low)
    let l=0,r=score.length
    while(l<r){let i=(l+r)>>1;if(score[i][0]<t-1.66)l=i+1;else r=i}
    for(let i=l;i<score.length&&score[i][0]<=t;i++){
      const [at,x,y,v,k]=score[i]
      cue(t-at,x,y,v,k)
    }
  }
  for(let i=sparks.length-1;i>=0;i--){
    const {pt,t,m,returning}=sparks[i]
    const q=(now-t)/(still.matches?180:1370)
    if(q>1)sparks.splice(i,1)
    else if(!still.matches)flourish(pt,returning?Math.abs(.22-q)*1.27:q,m)
  }
  for(const {pt,m} of touches.values()){
    const {x,y}=pt
    if(m===1)for(let i=-6;i<=6;i++){
      ctx.beginPath();ctx.moveTo(.473,.44)
      ctx.quadraticCurveTo(x+.15*sin(life*4)*i/6,y-.03*i,x,y)
      ctx.lineWidth=.92/art.w;ctx.strokeStyle=ink(i===0?red:cream,i===0?.92:.43);ctx.stroke()
    }
    glow(x,y,.095,.96);ctx.fillStyle='#ffefe2';dot(x,y,2.6/art.w)
  }
  ctx.restore()
  if(!scrub&&!silent){memory(t,track.seeking);update(t)}
}
requestAnimationFrame(frame)
