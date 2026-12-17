;(() => {
  'use strict'
  const one = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)]
  const root = document.documentElement, deck = one('.deck')
  const status = one('.status'), hint = one('.hint'), position = one('.position')
  const err = one('.err'), media = all('audio'), areas=all('.album')
  const choose = all('[data-pick]')
  const reduce = matchMedia('(prefers-reduced-motion: reduce)')
  const items = [
    {title:'切口',series:'冰下有钟 II', duration:'04:08', id:'A', color:'#fbf9f5'},
    {title:'残差',series:'RESIDUAL', duration:'04:36', id:'B', color:'#060a10'}
  ]
  const clock = t => [Math.floor(t/60),Math.floor(t%60)].map(n=>String(n).padStart(2,'0')).join(':')
  const clamp = n=>Math.max(0,Math.min(1,n))
  const records = all('.slide').map((slide,i) => ({
    ...items[i], slide, audio:media[i], album:areas[i],
    disc:slide.querySelector('.record'), light:slide.querySelector('.light'),
    pressing:slide.querySelector('.pressing'), sleeve:slide.querySelector('.sleeve'),
    rows:[...areas[i].querySelectorAll('article')].map(row=>({
      row,start:Number(row.dataset.start),stop:Number(row.dataset.stop),needle:row.querySelector('i')
    })),
    started:false,playing:false,pending:null,open:0,velocity:0,speed:0,angle:0,lastPose:-1
  }))
  let index=location.hash==='#incision'?0:1
  let active=records[index]
  let width=0,closed=1.44,frame=0,last=0,transition=null,gesture=null,blockedUntil=0
  function draw(r) {
    const u=r.open, turn=r.angle*Math.PI/180
    const arc=4*u*(1-u)
    const zoom=closed+(1.275-closed)*u-.031*Math.sin(u*Math.PI*2)*(1-u)
    const x=394-116*u
    function pose(el,x,y,zoom,tilt,roll) {
      el.style.transform='translate3d('+(width*(x-450)/900)+'px,'+(width*y/900)+'px,0) '+
        'translate(-50%,-50%) scale('+(zoom/2)+') perspective('+(8*width)+'px) rotateX('+tilt+'deg) rotateZ('+roll+'deg)'
    }
    if (r.lastPose!==u) {
      pose(r.sleeve,x,4*u-4*arc,zoom,12-1.5*u,-1.6-.45*u-.8*arc)
      r.sleeve.style.setProperty('--gloss', (u*100)+'%')
      r.lastPose=u
    }
    pose(r.disc,x+113+239*u,1+u-10*arc,zoom*(1+.006*u),
      12+2*u+4*arc+r.speed*(.56*Math.sin(turn)+.35*Math.cos(2*turn)), -1.7-1.7*u-2*arc)
    r.pressing.style.transform='rotate('+r.angle+'deg)'
    const gleam=55+33*u+14*arc+r.speed*(5.6*Math.sin(turn+.34)+3.1*Math.sin(2*turn-.45))
    r.light.style.transform='rotate('+gleam+'deg)'
  }
  function measure(){
    width=deck.getBoundingClientRect().width
    closed=parseFloat(getComputedStyle(deck).getPropertyValue('--closed'))
    deck.style.setProperty('--unit',width/450+'px')
    for(const r of records){r.lastPose=-1;draw(r)}
    if(index===1) drawScores()
  }
  function sync(){
    const r=active,t=r.pending??r.audio.currentTime
    const stamp=clock(t)
    if (position.textContent!==stamp)position.textContent=stamp
    const next=r.rows.find(row=>row.start<=t&&t<row.stop)
    if(next!==r.current){
      r.current?.row.classList.remove('current')
      next?.row.classList.add('current')
      r.current=next
    }
    if(next)next.needle.style.left=100*(t-next.start)/(next.stop-next.start)+'%'
  }
  function tick(now) {
    frame=0
    const dt=Math.max(0,Math.min(.15,(now-last)/1000))
    last=now
    const r=active,target=Number(r.playing)
    if(reduce.matches){
      r.open=target
      r.angle=r.velocity=r.speed=0
    }else{
      // Critically damped travel. A new touch preserves velocity instead of
      // queuing an animation. Stop and withdrawal occur at the same time.
      const omega=target?17:21
      const x=r.open-target, v=r.velocity+omega*x, decay=Math.exp(-omega*dt)
      r.open=clamp(target+(x+v*dt)*decay)
      r.velocity=(r.velocity-omega*v*dt)*decay
      if(Math.abs(r.open-target)<.0015){r.open=target;r.velocity=0}
      const prev=r.speed
      r.speed=clamp(prev+(target?dt/.20:-dt/.125))
      r.angle=(r.angle+(prev+r.speed)*100*dt)%360
    }
    draw(r);sync()
    if(transition) advance(now)
    if(transition||(!reduce.matches&&(r.playing||r.open>0||r.speed>0))) frame=requestAnimationFrame(tick)
  }
  function wake(){
    if(frame)return
    last=performance.now()
    frame=requestAnimationFrame(tick)
  }
  function state(r) {
    if (active!==r) return
    r.playing=!r.audio.paused&&!r.audio.ended
    if(r.playing){r.started=true;err.hidden=true}
    const action=r.playing?'暂停':r.audio.ended?'重播':r.started?'继续播放':'播放'
    deck.setAttribute('aria-label',action+'《'+r.title+'》')
    status.setAttribute('aria-label',action+'《'+r.title+'》')
    document.body.classList.toggle('playing',r.playing)
    const timed=r.playing||(r.started&&!r.audio.ended)
    hint.hidden=timed
    position.hidden=!timed
    hint.textContent=r.audio.ended?'轻触重播':'轻触播放'
    sync();wake()
  }
  function play(t){
    const r=active
    if(t!==undefined){
      r.pending=null
      try{r.audio.currentTime=t}catch{r.pending=t}
    }
    // Synchronous with the browser gesture, including a swipe during playback.
    r.audio.play().catch(e=>{
      if(e.name==='AbortError'||active!==r)return
      err.hidden=false;state(r)
    })
    state(r)
  }
  function toggle(){
    if (active.audio.paused||active.audio.ended) play(active.audio.ended?0:undefined)
    else {active.audio.pause();state(active)}
  }
  function show(){
    const r=active
    root.dataset.side=r.id
    document.title=r.title+' · 双唱片'
    one('meta[name="theme-color"]').content=r.color
    one('.series').textContent=r.series
    one('.title').textContent=r.title
    one('h1 small').hidden=index===1
    one('.duration').textContent=r.duration
    records.forEach((it,i)=>{
      it.album.hidden=i!==index
      choose[i].setAttribute('aria-pressed',String(i===index))
    })
    err.hidden=!r.audio.error
    state(r)
    if (index===1)requestAnimationFrame(drawScores)
  }
  // A single drag surface carries the two physical sleeves. The target
  // record is already decoded; position is remembered by its audio element.
  function offset(r,x) {
    r.slide.style.visibility='visible'
    r.slide.style.transform='translate3d('+(x*111)+'%,0,0)'
  }
  function settle(){
    transition=null
    for (const r of records) {
      if(r===active)offset(r,0)
      else{
        r.slide.style.visibility='hidden'
        r.open=r.velocity=r.speed=0
        draw(r)
      }
    }
  }
  function positionPair(from,to,x,dir){
    offset(from,x);offset(to,x+dir)
  }
  function advance(now){
    const {from,to,start,dir,begin,commit}=transition
    const u=reduce.matches?1:clamp((now-begin)/(commit?285:180))
    if(u===1){settle();return}
    const end=commit?-dir:0
    positionPair(from,to,end+(start-end)*(1-u)**3,dir)
  }
  function change(dir,start=0,commit=true){
    if(transition)settle()
    const from=active,to=records[1-index]
    transition={from,to,start,dir,commit,begin:performance.now()}
    positionPair(from,to,start,dir)
    if(commit){
      const resume=!from.audio.paused&&!from.audio.ended
      from.audio.pause();from.playing=false
      active=to;index=1-index
      if (window.scrollY>width*.35)window.scrollTo(0,0)
      show()
      if(resume)play(to.audio.ended?0:undefined)
    }
    if(reduce.matches)settle()
    wake()
  }
  function endGesture(e,cancel){
    const g=gesture
    if(!g||g.id!==e.pointerId)return
    gesture=null
    // Some touch browsers omit click immediately after a swipe. Act on
    // pointerup instead and consume the optional following synthetic click.
    blockedUntil=performance.now()+450
    if(!g.drag) {
      if(!cancel && Math.hypot(e.clientX-g.x,e.clientY-g.y)<12) toggle()
      return
    }
    const dx=cancel?g.dx:e.clientX-g.x
    const commit=!cancel&&(Math.abs(dx)>Math.min(65,width*.16)||
      (Math.abs(dx)>22&&Math.abs(dx)/(performance.now()-g.time)>.34))
    const dir=dx<0?1:-1
    change(dir,reduce.matches?0:Math.max(-1,Math.min(1,dx/(width*1.11))),commit)
  }
  deck.addEventListener('pointerdown',e=>{
    if(!e.isPrimary||e.button!==0)return
    if(transition)settle()
    blockedUntil=0
    gesture={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,drag:false,time:performance.now()}
    deck.setPointerCapture(e.pointerId)
  })
  deck.addEventListener('pointermove',e=>{
    const g=gesture
    if(!g||e.pointerId!==g.id)return
    const dx=e.clientX-g.x,dy=e.clientY-g.y
    if(!g.drag) {
      if(Math.max(Math.abs(dx),Math.abs(dy))<7)return
      if(Math.abs(dx)<Math.abs(dy)*1.15){gesture=null;blockedUntil=performance.now()+360;return}
      g.drag=true
    }
    g.dx=dx
    if(!reduce.matches)positionPair(active,records[1-index],Math.max(-1,Math.min(1,dx/(width*1.11))),dx<0?1:-1)
  })
  deck.addEventListener('pointerup',e=>endGesture(e,false))
  for(const name of ['pointercancel','lostpointercapture']) deck.addEventListener(name,e=>endGesture(e,true))
  deck.addEventListener('click',e=>{
    if(!e.detail||performance.now()>=blockedUntil)toggle()
  })
  status.addEventListener('click',toggle)
  choose.forEach((button,i)=>button.addEventListener('click',()=>{if(i!==index)change(i>index?1:-1)}))
  all('[data-direction]').forEach(button=>button.addEventListener('click',()=>change(+button.dataset.direction)))
  document.addEventListener('keydown',e=>{
    if (e.repeat||e.altKey||e.ctrlKey||e.metaKey)return
    if (e.code==='Space' && e.target===document.body){e.preventDefault();toggle()}
    if (e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();change(e.key==='ArrowRight'?1:-1)}
  })
  for(const r of records) {
    for(const {row,start,stop} of r.rows){
      const track=row.querySelector('.track')
      track.addEventListener('click',e=>{
        const box=track.getBoundingClientRect()
        const part=e.detail?clamp((e.clientX-box.left)/box.width):0
        play(Math.min(stop-.01,start+part*(stop-start)))
      })
    }
    for(const key of r.album.querySelectorAll('[data-seek]')){
      key.addEventListener('click',()=>{
        const t=+key.dataset.seek
        play(t)
        r.rows.find(q=>t>=q.start&&t<q.stop)?.row.scrollIntoView({block:'center'})
      })
    }
    r.audio.addEventListener('loadedmetadata',()=>{
      if(r.pending!==null){r.audio.currentTime=r.pending;r.pending=null}
      if(r===active)sync()
    })
    for (const ev of ['timeupdate','seeked'])r.audio.addEventListener(ev,()=>{if(r===active)sync()})
    for (const ev of ['play','pause','ended','playing'])r.audio.addEventListener(ev,()=>state(r))
    r.audio.addEventListener('error',()=>{if(r===active){err.hidden=false;state(r)}})
  }
  window.addEventListener('resize',measure)
  if(window.ResizeObserver)new ResizeObserver(measure).observe(deck)
  if(reduce.addEventListener)reduce.addEventListener('change',wake)
  measure();settle();show()
})()
