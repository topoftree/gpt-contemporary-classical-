// Read the actual stereo spectrum. Each column corresponds to 1/18 s,
// each row to 1 of 96 frequency bands from 40 Hz to 10.5 kHz.
const drawScores = (() => {
  const buf = Uint8Array.from(atob(document.getElementById('spectrum').textContent), c => c.charCodeAt(0))
  const marks = JSON.parse(document.getElementById('marks').textContent)
  const rate = 18, bins = 96
  const canvases = [...document.querySelectorAll('#residual canvas')]
  function plot(canvas) {
    const width = canvas.clientWidth, height = canvas.clientHeight
    if (!width) return
    const scale = Math.min(2.5, window.devicePixelRatio || 1)
    const sig = [width,height,scale].join('/')
    if (canvas.dataset.drawn === sig) return
    canvas.dataset.drawn = sig
    canvas.width = Math.round(width * scale)
    canvas.height = Math.round(height * scale)
    const ctx = canvas.getContext('2d')
    ctx.scale(scale,scale)
    const { start, stop } = canvas.closest('article').dataset
    const a = +start, b = +stop, n = (b-a)*rate, step = width/n
    let seed = a+941
    const random = () => ((seed = Math.imul(1664525,seed)+1013904223 >>> 0) / 4294967296)
    // Light scattered into the spaces between successive partials.
    const y = (j,v) => height*(.96-.84*j/bins-.085*v*v)
    const factor = Math.min(1, step/.99)
    ctx.fillStyle = '#c0daf3'
    for (let j=0; j<bins; j++) {
      for(let i=0; i<n; i++) {
        const k=(i+a*rate)*bins+j
        const v=Math.max(0,(buf[k]/255-.38)/.62)
        if(!v) continue
        const mid=y(j,v)
        ctx.globalAlpha=(.16+v*.83)*factor*v
        const x=(i+.5)*step
        const r=.39+v*.57
        ctx.fillRect(x,mid,r,r)
        if (v>.24 && random() < v*.85) {
          ctx.globalAlpha=.11+v*.29
          ctx.fillRect(x+(random()-.5)*1.85,mid-random()*height*v*.139,.67,.73)
        }
      }
    }
    // Follow the strongest local peaks as a collection of fine, broken traces.
    ctx.lineCap='round'
    ctx.strokeStyle='#e3f3ff'
    ctx.lineWidth=.66
    for(let j=1;j<bins-1;j++) {
      ctx.beginPath()
      let last = false
      for(let i=0;i<n;i++){
        const k=(i+a*rate)*bins+j
        const amp=buf[k]
        const on=amp>175 && amp>=buf[k-1] && amp>=buf[k+1]
        if(on){
          const x=(i+.5)*step, yy=y(j,(amp/255-.38)/.62)
          if (last) ctx.lineTo(x,yy)
          else ctx.moveTo(x,yy)
        }
        last=on
      }
      ctx.globalAlpha=.58
      ctx.stroke()
    }
    // Difference material is indexed by its notated source and pitch trajectory.
    ctx.fillStyle='#dbfc27'
    ctx.strokeStyle='#d5f80c'
    for(const [t,d,p,glide,rms,grain] of marks) {
      if (t>=b || t+d<=a) continue
      const left=(t-a)*step*rate, len=d*step*rate
      const toY=pitch=>height*(.92-.82*(pitch-27)/94)
      const size=Math.max(12,Math.ceil(len*2))
      const energy=Math.min(1,Math.max(.3,(rms+46)/20))
      ctx.beginPath()
      for(let i=0;i<size;i++){
        const u=i/(size-1)
        const pitch=p+glide*u*u*(3-2*u)
        const xx=left+len*u, yy=toY(pitch)
        if(i===0)ctx.moveTo(xx,yy)
        else ctx.lineTo(xx,yy)
        const width=Math.sin(u*Math.PI)*height*(grain ? .22 : .066)
        ctx.globalAlpha=energy*(.38+random()*.58)
        ctx.fillRect(xx,yy+width*(random()-.5),grain ? .9 : 1.1,.95)
      }
      ctx.globalAlpha=grain ? .34 : .71
      ctx.lineWidth=grain ? .48 : .73
      ctx.stroke()
      ctx.globalAlpha=.94
      ctx.fillRect(left-1,toY(p)-1,2,2)
    }
    ctx.globalAlpha=1
  }
  // Cache all eight rows, visible rows first. Even a jump to the coda
  // or a full-page capture has a complete score, without per-frame FFTs.
  let pass=0
  return () => {
    const id=++pass
    const visible=[], rest=[]
    for (const canvas of canvases) {
      const box=canvas.getBoundingClientRect()
      if(box.height && box.width) (box.y<innerHeight && box.bottom>0?visible:rest).push(canvas)
    }
    const queue=visible.concat(rest)
    function next() {
      if (pass!==id || !queue.length) return
      plot(queue.shift())
      if(queue.length) requestAnimationFrame(next)
    }
    next()
  }
})()
