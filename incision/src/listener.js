(() => {
  'use strict'
  const find = selector => document.querySelector(selector)
  const audio = find('audio'), deck = find('.deck'), status = find('.status')
  const sleeve = find('.sleeve'), disc = find('.record'), pressing = find('.pressing')
  const light = find('.light'), strip = find('.strip'), position = find('.position')
  const hint = find('.hint'), time = find('.time'), error = find('.err')
  const rows = [...document.querySelectorAll('article')].map(row => ({
    row, start: +row.dataset.start, stop: +row.dataset.stop,
    track: row.querySelector('.track'), needle: row.querySelector('i')
  }))
  const reduce = matchMedia('(prefers-reduced-motion: reduce)')
  const clamp = n => Math.min(1, Math.max(0, n))
  const ease = x => { const n = clamp(x); return n*n*n*(10+n*(-15+6*n)) }
  const bump = (t, at, spread) => Math.exp(-(((t-at)/spread)**2))
  const fmt = t => [Math.floor(t/60), Math.floor(t%60)].map(n => String(n).padStart(2,'0')).join(':')
  let closed, width, lastPose, progress = 0, speed = 0, angle = 0, frame = 0, previous = 0
  let running = false, started = false, current = null, lastTime = -1, pendingSeek = null

  // Poses are in the 900-unit coordinate system of the animated mock-up.
  // Only the pressing spins. The two reflections follow the tilt of the disc.
  function draw() {
    const slide = ease((progress-.115)/.84)
    const jacket = ease((progress-.065)/.87)
    const lift = ease((progress-.43)/.48)
    const touch = 1-ease(progress/.22)
    const arc = bump(progress,.65,.215) * Math.sin(Math.PI*progress)
    const settle = bump(progress,.89,.055) * Math.sin(Math.PI*progress)
    const zoom = 1+(closed-1)*(1-ease(progress))-.032*touch*ease(progress/.10)
    const x = 427-184*jacket-6*settle
    const dx = x+zoom*(43+376*slide+12*settle)
    const y = 4*slide+3*touch*ease(progress/.10)
    const phase = angle*Math.PI/180
    const tilt = 14+4.1*lift+5.6*arc-3*settle+speed*(.63*Math.sin(phase)+.36*Math.cos(2*phase))
    const gleam = -14+14*lift+18*arc-9*settle+speed*(5.6*Math.sin(phase+.34)+3.1*Math.sin(2*phase-.45))
    function pose(obj, x, y, zoom, tilt, roll) {
      obj.style.transform = 'translate3d('+(width*(x-450)/900)+'px,'+(width*y/900)+'px,0) '+
        'translate(-50%,-50%) scale('+(zoom/2)+') perspective('+(8*width)+'px) rotateX('+tilt+'deg) rotateZ('+roll+'deg)'
    }
    if (progress !== lastPose) {
      pose(sleeve, x, y, zoom, 14-1.6*slide, -1.6-1.9*jacket-.9*arc)
      sleeve.style.setProperty('--gloss', (progress*100)+'%')
      lastPose = progress
    }
    pose(disc,dx,y+1-10.5*arc-3*lift,zoom*(1+.006*lift),tilt,-1.7-1.7*slide-3.1*arc)
    pressing.style.transform = 'rotate('+angle+'deg)'
    light.style.transform = 'rotate('+gleam+'deg)'
  }

  function measure() {
    lastPose = null
    width = deck.getBoundingClientRect().width
    closed = parseFloat(getComputedStyle(deck).getPropertyValue('--closed'))
    deck.style.setProperty('--unit', width/450+'px')
    draw()
  }

  function sync() {
    const t = pendingSeek ?? audio.currentTime
    if (lastTime === t) return
    lastTime = t
    const stamp = fmt(t)
    if (position.textContent !== stamp) position.textContent = stamp
    strip.style.setProperty('--elapsed', clamp(t/248))
    const next = rows.find(r => t >= r.start && t < r.stop)
    if (current !== next) {
      current?.row.classList.remove('current')
      next?.row.classList.add('current')
      current = next
    }
    if (current) current.needle.style.left = 100*(t-current.start)/(current.stop-current.start)+'%'
  }

  function animate(now) {
    frame = 0
    const dt = Math.max(0, Math.min(.075, (now-previous)/1000))
    previous = now
    if (reduce.matches) {
      progress = running ? 1 : 0
      angle = speed = 0
    } else {
      // Let the rim clear the sleeve before turning. Coast to a stop on pause,
      // then retract. A second tap reverses the motion without jumping.
      if (running) progress = clamp(progress+dt/1.24)
      else if (speed === 0) progress = clamp(progress-dt/.92)
      const old = speed
      speed = clamp(speed + (running && progress > .85 ? dt/.54 : -dt/.36))
      angle = (angle+(old+speed)*100*dt)%360  // 33 1/3 rpm
    }
    draw()
    sync()
    if (!reduce.matches && (running || progress || speed)) frame = requestAnimationFrame(animate)
  }

  function wake() {
    if (frame) return
    previous = performance.now()
    frame = requestAnimationFrame(animate)
  }
  function state() {
    running = !audio.paused && !audio.ended
    if (running) {
      started = true
      error.hidden = true
    }
    const action = running ? '暂停' : audio.ended ? '重播' : started ? '继续播放' : '播放'
    deck.setAttribute('aria-label', action+'《冰下有钟 II · 切口》')
    status.setAttribute('aria-label', action)
    document.body.classList.toggle('playing', running)
    const showTime = running || (started && !audio.ended)
    hint.hidden = showTime
    hint.textContent = audio.ended ? '轻触重播' : '轻触封面播放'
    time.hidden = !showTime
    sync()
    wake()
  }

  function play(from) {
    if (typeof from === 'number') {
      pendingSeek = null
      try { audio.currentTime = from } catch { pendingSeek = from }
    }
    // Keep play() in the user gesture for iOS and Android WebView.
    audio.play().catch(err => {
      if (err.name === 'AbortError') return
      error.hidden = false
      state()
    })
    sync()
  }
  function toggle() {
    if (audio.paused || audio.ended) play(audio.ended ? 0 : undefined)
    else audio.pause()
  }
  deck.addEventListener('click', toggle)
  status.addEventListener('click', toggle)
  for (const {track,start,stop} of rows) {
    track.addEventListener('click', event => {
      const box = track.getBoundingClientRect()
      const part = event.detail ? clamp((event.clientX-box.left)/box.width) : 0
      play(Math.min(stop-.01, start+part*(stop-start)))
    })
  }
  for (const mark of document.querySelectorAll('[data-cut]')) {
    mark.addEventListener('click', () => {
      const t = +mark.dataset.cut-8
      play(t)
      rows.find(r => t>=r.start && t<r.stop)?.row.scrollIntoView({block:'center'})
    })
  }
  audio.addEventListener('loadedmetadata', () => {
    if (pendingSeek !== null) { audio.currentTime = pendingSeek; pendingSeek = null }
    sync()
  })
  for (const event of ['timeupdate','seeked']) audio.addEventListener(event, sync)
  for (const event of ['play','pause','ended','playing']) audio.addEventListener(event, state)
  audio.addEventListener('error', () => { error.hidden = false })
  document.addEventListener('keydown', e => {
    if (e.code === 'Space' && e.target === document.body && !e.repeat) { e.preventDefault(); toggle() }
  })
  if (window.ResizeObserver) new ResizeObserver(measure).observe(deck)
  else window.addEventListener('resize', measure)
  if (reduce.addEventListener) reduce.addEventListener('change', wake)
  measure()
  state()
})()
