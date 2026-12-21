'use strict'
const $ = (selector, root = document) => root.querySelector(selector)
const all = (selector, root = document) => [...root.querySelectorAll(selector)]
const motion = matchMedia('(prefers-reduced-motion: reduce)')
const single = matchMedia('(max-width: 620px)')

function selectPressed(buttons, index) {
  buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)))
}

function playbackLabel(button, playing, suffix = '') {
  button.classList.toggle('playing', playing)
  button.textContent = (playing ? 'Pause' : 'Play') + suffix
}

function observeVisibility(element, onChange, threshold = 0.28) {
  let visible = false
  const update = () => onChange(visible && !document.hidden)
  new IntersectionObserver(([entry]) => {
    visible = entry.intersectionRatio >= threshold
    update()
  }, {threshold: [0, threshold]}).observe(element)
  document.addEventListener('visibilitychange', update)
}

function formatTime(sec) {
  if (!Number.isFinite(sec) || sec < 0) return '0:00'
  const whole = Math.floor(sec)
  const mins = Math.floor(whole / 60)
  const rem = whole % 60
  return mins + ':' + String(rem).padStart(2, '0')
}

/* 1. Homepage 3-clip hero reel */
function initReel() {
  const reelEl = $('.reel')
  if (!reelEl) return
  const videos = all('video', reelEl)
  const choices = all('.mobile-picks button')
  const button = $('#reel-toggle')
  const resetBtn = $('#reel-reset')
  if (!videos.length || !button) return

  let active = 0
  let visible = false
  let enabled = !motion.matches
  let timer = null

  const render = () => {
    const play = enabled && visible
    playbackLabel(button, play, ' clips')
    videos.forEach((video, i) => {
      if (play && (!single.matches || active === i)) {
        video.play().catch(error => {
          if (error.name !== 'AbortError') {
            enabled = false
            render()
          }
        })
      } else {
        video.pause()
      }
    })
  }

  let first = true
  observeVisibility(reelEl, inView => {
    visible = inView
    clearTimeout(timer)
    if (first && visible && enabled) {
      first = false
      playbackLabel(button, true, ' clips')
      timer = setTimeout(render, 1400)
    } else {
      render()
    }
  })

  choices.forEach((choice, i) => {
    choice.onclick = () => {
      active = i
      selectPressed(choices, i)
      videos.forEach((video, j) => video.parentElement.classList.toggle('selected', i === j))
      render()
    }
  })
  button.onclick = () => { enabled = !enabled; render() }
  if (resetBtn) {
    resetBtn.onclick = () => {
      videos.forEach(video => { video.currentTime = 0 })
      enabled = true
      render()
    }
  }
  single.addEventListener('change', render)
  motion.addEventListener('change', () => { enabled = !motion.matches; render() })
}

/* 2. Synchronized unequal-duration paired video player (used on homepage & all 22 family pages) */
function initPairPlayer(root) {
  const videos = all('video', root)
  if (videos.length !== 2) return null
  const label = root.dataset.label || 'instruction and execution'
  const autoplay = root.dataset.autoplay === 'true'
  const captions = videos.map(v => v.parentElement.querySelector('figcaption'))
  const donePills = captions.map(cap => {
    if (!cap) return null
    const pill = document.createElement('span')
    pill.className = 'done-pill'
    pill.textContent = 'Done'
    pill.hidden = true
    cap.append(pill)
    return pill
  })

  const controls = document.createElement('div')
  controls.className = 'controls'
  controls.innerHTML =
    '<button class="toggle" type="button">Play</button>' +
    '<input type="range" value="0" min="0" max="1000" aria-label="Seek both ' + label + ' recordings">' +
    '<span class="time-read" aria-hidden="true">0:00 / 0:00</span>' +
    '<button class="reset" type="button">↺ Replay</button>'
  root.append(controls)

  const button = $('.toggle', controls)
  const slider = $('input', controls)
  const timeRead = $('.time-read', controls)
  const resetBtn = $('.reset', controls)

  let enabled = autoplay && !motion.matches
  let visible = false
  let generation = 0
  let rafId = null

  function durations() {
    return videos.map(v => (Number.isFinite(v.duration) && v.duration > 0 ? v.duration : 0))
  }

  function sharedDuration() {
    const ds = durations()
    return Math.max(ds[0], ds[1])
  }

  function activeVideo() {
    const ds = durations()
    return ds[1] > ds[0] ? videos[1] : videos[0]
  }

  function currentTimeline() {
    const lead = activeVideo()
    if (Number.isFinite(lead.currentTime)) return lead.currentTime
    return 0
  }

  function updateUI() {
    const total = sharedDuration()
    const t = Math.min(currentTimeline(), total || 0)
    if (total > 0) {
      slider.value = String(Math.round((t / total) * 1000))
      timeRead.textContent = formatTime(t) + ' / ' + formatTime(total)
    } else {
      timeRead.textContent = '0:00 / 0:00'
    }
    videos.forEach((v, i) => {
      if (donePills[i]) {
        const fin = Number.isFinite(v.duration) && v.duration > 0 && (v.ended || v.currentTime >= v.duration - 0.06)
        donePills[i].hidden = !fin
      }
    })
  }

  function stopTicker() {
    if (rafId !== null) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  function tick() {
    if (!enabled || !visible) {
      stopTicker()
      return
    }
    const lead = activeVideo()
    const other = lead === videos[0] ? videos[1] : videos[0]
    if (Number.isFinite(other.duration) && other.duration > 0) {
      if (lead.currentTime < other.duration - 0.08 && !other.ended) {
        if (Math.abs(lead.currentTime - other.currentTime) > 0.14) {
          other.currentTime = lead.currentTime
        }
      }
    }
    updateUI()
    const allEnded = videos.every(v => v.ended || (Number.isFinite(v.duration) && v.duration > 0 && v.currentTime >= v.duration - 0.04))
    if (allEnded) {
      enabled = false
      playbackLabel(button, false)
      slider.value = '1000'
      updateUI()
      stopTicker()
      return
    }
    rafId = requestAnimationFrame(tick)
  }

  function render() {
    const token = ++generation
    const play = enabled && visible
    playbackLabel(button, play)
    if (!play) {
      stopTicker()
      videos.forEach(v => v.pause())
      updateUI()
      return
    }
    const toPlay = videos.filter(v => !(Number.isFinite(v.duration) && v.duration > 0 && (v.ended || v.currentTime >= v.duration - 0.05)))
    if (!toPlay.length) {
      enabled = false
      playbackLabel(button, false)
      updateUI()
      return
    }
    Promise.all(toPlay.map(v => v.play())).then(() => {
      if (token !== generation) return
      stopTicker()
      rafId = requestAnimationFrame(tick)
    }).catch(error => {
      if (token === generation && error.name !== 'AbortError') {
        enabled = false
        render()
      }
    })
  }

  function seekToFraction(fraction) {
    const clamped = Math.max(0, Math.min(1, fraction))
    const total = sharedDuration()
    videos.forEach(v => {
      if (Number.isFinite(v.duration) && v.duration > 0) {
        const target = total > 0 ? Math.min(clamped * total, v.duration) : clamped * v.duration
        v.currentTime = target
      } else {
        v.onloadedmetadata = () => {
          v.onloadedmetadata = null
          const newTotal = sharedDuration()
          v.currentTime = newTotal > 0 ? Math.min(clamped * newTotal, v.duration) : clamped * v.duration
          updateUI()
        }
        v.preload = 'auto'
      }
    })
    slider.value = String(Math.round(clamped * 1000))
    updateUI()
  }

  function requestPlay() {
    if (!visible) root.scrollIntoView({block: 'center'})
    enabled = true
    render()
  }

  videos.forEach(v => {
    v.addEventListener('loadedmetadata', updateUI)
    v.addEventListener('ended', updateUI)
  })

  slider.oninput = () => {
    enabled = false
    render()
    seekToFraction(Number(slider.value) / 1000)
  }

  button.onclick = () => {
    const allEnded = videos.every(v => v.ended || (Number.isFinite(v.duration) && v.duration > 0 && v.currentTime >= v.duration - 0.05))
    if (allEnded || slider.value === '1000') seekToFraction(0)
    if (!enabled || !visible) requestPlay()
    else {
      enabled = false
      render()
    }
  }

  resetBtn.onclick = () => {
    seekToFraction(0)
    requestPlay()
  }

  observeVisibility(root, inView => {
    visible = inView
    render()
  }, 0.35)
  motion.addEventListener('change', () => {
    if (motion.matches) enabled = false
    render()
  })

  return function swapSources(spec) {
    enabled = false
    render()
    const pairs = [
      {src: spec.instSrc, poster: spec.instPoster},
      {src: spec.execSrc, poster: spec.execPoster},
    ]
    videos.forEach((v, i) => {
      v.onloadedmetadata = null
      v.pause()
      v.poster = pairs[i].poster
      v.src = pairs[i].src
      v.load()
      if (donePills[i]) donePills[i].hidden = true
    })
    slider.value = '0'
    timeRead.textContent = '0:00 / 0:00'
    if (autoplay && !motion.matches) {
      enabled = true
      render()
    }
  }
}

/* 3. Homepage Grounding (new-scene transfer) switcher */
function initGroundingSwitcher(swapGrounding) {
  const section = $('#grounding')
  if (!section || !swapGrounding) return
  const buttons = all('.picks button', section)
  const noteEl = $('#ground-note', section)
  const linkEl = $('#ground-link', section)
  const speedEls = all('.pair-speed', section)
  if (!buttons.length) return

  function show(index, shouldSwap = true) {
    const idx = Math.max(0, Math.min(buttons.length - 1, index))
    const btn = buttons[idx]
    selectPressed(buttons, idx)
    if (noteEl) noteEl.textContent = btn.dataset.note || ''
    if (linkEl && btn.dataset.href) {
      linkEl.href = btn.dataset.href
      linkEl.textContent = btn.dataset.linkLabel || 'Inspect task →'
    }
    if (btn.dataset.speed) {
      speedEls.forEach(el => { el.textContent = btn.dataset.speed })
    }
    if (shouldSwap) {
      swapGrounding({
        instSrc: btn.dataset.instSrc,
        instPoster: btn.dataset.instPoster,
        execSrc: btn.dataset.execSrc,
        execPoster: btn.dataset.execPoster,
      })
    }
  }

  buttons.forEach((btn, i) => { btn.onclick = () => show(i, true) })
  show(0, false)
}

/* 4. Homepage Pour Manner counterfactual switcher */
function initPourSwitcher(swapTea) {
  const section = $('#missions')
  if (!section || !swapTea) return
  const buttons = all('.picks button', section)
  const changeEl = $('#change', section)
  const linkBtn = $('#permalink', section)
  if (!buttons.length || !changeEl || !linkBtn) return

  let notice = null
  linkBtn.onclick = async event => {
    event.preventDefault()
    try {
      await navigator.clipboard.writeText(linkBtn.href)
      linkBtn.textContent = 'Link copied'
      clearTimeout(notice)
      notice = setTimeout(() => { linkBtn.textContent = 'Copy pair link' }, 2200)
    } catch {
      window.prompt('Copy this link', linkBtn.href)
    }
  }

  function show(index, push) {
    const idx = Math.max(0, Math.min(buttons.length - 1, index))
    const btn = buttons[idx]
    selectPressed(buttons, idx)
    changeEl.textContent = btn.dataset.note || ''
    const link = '?order=' + encodeURIComponent(btn.dataset.order) + '#missions'
    linkBtn.href = link
    linkBtn.textContent = 'Copy pair link'
    if (push && !location.href.endsWith(link)) history.pushState(null, '', link)
    swapTea({
      instSrc: btn.dataset.instSrc,
      instPoster: btn.dataset.instPoster,
      execSrc: btn.dataset.execSrc,
      execPoster: btn.dataset.execPoster,
    })
  }

  function restore() {
    const order = new URLSearchParams(location.search).get('order')
    const idx = buttons.findIndex(b => b.dataset.order === order)
    show(idx >= 0 ? idx : 0, false)
  }

  buttons.forEach((btn, i) => { btn.onclick = () => show(i, true) })
  window.addEventListener('popstate', restore)
  restore()
}

/* 5. Homepage Result vs Process goal-image / video toggle */
function initRvpToggles() {
  all('.rvp-col').forEach(col => {
    const buttons = all('.rvp-switch button', col)
    const img = $('.rvp-still', col)
    const video = $('.rvp-video', col)
    const badge = $('.rvp-mode-label', col)
    if (!buttons.length || !img || !video) return

    function setMode(mode) {
      const isVideo = mode === 'video'
      selectPressed(buttons, isVideo ? 1 : 0)
      img.hidden = isVideo
      video.hidden = !isVideo
      if (badge) badge.textContent = isVideo ? (video.dataset.label || 'Full video') : 'Final frame'
      if (isVideo) {
        if (!video.getAttribute('src') && video.dataset.src) {
          video.setAttribute('src', video.dataset.src)
          video.preload = 'auto'
          video.load()
        }
        video.currentTime = 0
        video.play().catch(() => {})
      } else {
        video.pause()
      }
    }

    buttons[0].onclick = () => setMode('still')
    buttons[1].onclick = () => setMode('video')
    observeVisibility(col, inView => { if (!inView) video.pause() }, 0.1)
  })
}

/* 5. Families catalog filter pills & clickable taxonomy tags */
function initFamilyFilters() {
  const bar = $('.fam-filters')
  if (!bar) return
  const buttons = all('button[data-filter]', bar)
  const entries = all('.fam-entry')
  const groups = all('.group-block')
  const counter = $('.filter-count', bar)
  const validFilters = new Set(buttons.map(b => b.dataset.filter))

  function normalizeFilter(raw) {
    const val = (raw || 'all').toLowerCase()
    return validFilters.has(val) ? val : 'all'
  }

  function apply(rawFilter, push) {
    const filter = normalizeFilter(rawFilter)
    let shown = 0
    entries.forEach(entry => {
      const tags = (entry.dataset.tags || '').split(' ')
      const match = filter === 'all' || tags.includes(filter)
      entry.hidden = !match
      if (match) shown += 1
    })
    groups.forEach(group => {
      const hasVisible = all('.fam-entry', group).some(e => !e.hidden)
      group.hidden = !hasVisible
    })
    const idx = Math.max(0, buttons.findIndex(b => b.dataset.filter === filter))
    selectPressed(buttons, idx)
    if (counter) {
      counter.textContent = 'Showing ' + shown + ' of ' + entries.length + ' families'
    }
    if (push) {
      const target = filter === 'all' ? location.pathname : location.pathname + '?filter=' + encodeURIComponent(filter)
      const current = location.pathname + location.search
      if (current !== target) history.pushState(null, '', target)
    }
  }

  function restore() {
    apply(new URLSearchParams(location.search).get('filter') || 'all', false)
  }

  buttons.forEach(btn => { btn.onclick = () => apply(btn.dataset.filter, true) })
  all('a[data-filter-link]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return
      event.preventDefault()
      apply(link.dataset.filterLink, true)
      if (bar.getBoundingClientRect().top < 0) {
        bar.scrollIntoView({behavior: motion.matches ? 'auto' : 'smooth', block: 'start'})
      }
    })
  })
  window.addEventListener('popstate', restore)
  restore()
}

/* 6. Accessible split tabs (Benchmark 22-family table) */
function initTabs() {
  all('[data-tabs]').forEach(container => {
    const tabs = all('[role="tab"]', container)
    const panels = all('[role="tabpanel"]', container)
    if (!tabs.length || !panels.length) return

    function activate(index) {
      tabs.forEach((tab, i) => {
        const active = i === index
        tab.setAttribute('aria-selected', String(active))
        tab.tabIndex = active ? 0 : -1
      })
      panels.forEach((panel, i) => { panel.hidden = i !== index })
    }

    tabs.forEach((tab, i) => {
      tab.onclick = () => activate(i)
      tab.onkeydown = event => {
        if (event.key === 'ArrowRight') {
          event.preventDefault()
          const next = (i + 1) % tabs.length
          activate(next)
          tabs[next].focus()
        } else if (event.key === 'ArrowLeft') {
          event.preventDefault()
          const prev = (i - 1 + tabs.length) % tabs.length
          activate(prev)
          tabs[prev].focus()
        }
      }
    })
    activate(0)
  })
}

/* 7. Copy code buttons */
function initCopyButtons() {
  all('.copy-btn').forEach(btn => {
    let timer = null
    const original = btn.textContent
    btn.onclick = async () => {
      const pre = btn.parentElement.querySelector('pre')
      if (!pre) return
      try {
        await navigator.clipboard.writeText(pre.textContent)
        btn.textContent = 'Copied'
        clearTimeout(timer)
        timer = setTimeout(() => { btn.textContent = original }, 1800)
      } catch {
        btn.textContent = 'Select code'
      }
    }
  })
}

/* Initialize present modules */
initReel()
let groundingSwapper = null
let teaSwapper = null
all('.player').forEach(root => {
  const swap = initPairPlayer(root)
  if (root.dataset.pair === 'grounding') groundingSwapper = swap
  if (root.dataset.pair === 'tea') teaSwapper = swap
})
initGroundingSwitcher(groundingSwapper)
initPourSwitcher(teaSwapper)
initRvpToggles()
initFamilyFilters()
initTabs()
initCopyButtons()
