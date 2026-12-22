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

function observeVisibility(element, onChange, threshold = 0.15) {
  let visible = false
  const update = () => onChange(visible && !document.hidden)
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting && entry.intersectionRatio >= threshold
    update()
  }, {threshold: [0, threshold]}).observe(element)
  document.addEventListener('visibilitychange', update)
}

function isNearViewport(element) {
  const rect = element.getBoundingClientRect()
  const vh = window.innerHeight || document.documentElement.clientHeight
  return rect.bottom > 0 && rect.top < vh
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
  let visible = isNearViewport(reelEl) && !document.hidden
  let enabled = !motion.matches

  videos.forEach(video => {
    video.muted = true
    video.playsInline = true
    video.loop = true
  })

  const render = () => {
    const play = enabled && visible
    playbackLabel(button, play, ' clips')
    videos.forEach((video, i) => {
      if (play && (!single.matches || active === i)) {
        if (video.preload === 'none') video.preload = 'auto'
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

  render()
  observeVisibility(reelEl, inView => {
    visible = inView
    render()
  }, 0.15)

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

  videos.forEach(v => {
    v.muted = true
    v.playsInline = true
    // Synchronized looping is managed by the pair player so shorter clips stay aligned
    v.loop = false
  })

  let enabled = autoplay && !motion.matches
  let visible = isNearViewport(root) && !document.hidden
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

  function isVideoFinished(v) {
    return Number.isFinite(v.duration) && v.duration > 0 && (v.ended || v.currentTime >= v.duration - 0.05)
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
        donePills[i].hidden = !isVideoFinished(v)
      }
    })
  }

  function stopTicker() {
    if (rafId !== null) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  function resetToStart() {
    videos.forEach((v, i) => {
      if (Number.isFinite(v.duration) && v.duration > 0) {
        v.currentTime = 0
      }
      if (donePills[i]) donePills[i].hidden = true
    })
    slider.value = '0'
  }

  function tick() {
    if (!enabled || !visible) {
      stopTicker()
      return
    }
    const total = sharedDuration()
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
    const allEnded = total > 0 && videos.every(isVideoFinished)
    if (allEnded) {
      stopTicker()
      resetToStart()
      render()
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
    if (sharedDuration() > 0 && videos.every(isVideoFinished)) {
      resetToStart()
    }
    const toPlay = videos.filter(v => !isVideoFinished(v))
    if (!toPlay.length) {
      resetToStart()
    }
    const targets = toPlay.length ? toPlay : videos
    targets.forEach(v => {
      v.muted = true
      v.playsInline = true
      v.loop = false
      if (v.preload === 'none') v.preload = 'auto'
    })
    Promise.all(targets.map(v => v.play())).then(() => {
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
    const allEnded = sharedDuration() > 0 && videos.every(isVideoFinished)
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

  render()
  observeVisibility(root, inView => {
    visible = inView
    render()
  }, 0.12)
  motion.addEventListener('change', () => {
    if (motion.matches) enabled = false
    render()
  })

  return function swapSources(spec, forcePlay = false) {
    enabled = false
    render()
    if (forcePlay && !document.hidden && isNearViewport(root)) {
      visible = true
    }
    const wantPlay = (forcePlay || autoplay) && !motion.matches
    const pairs = [
      {src: spec.instSrc, poster: spec.instPoster},
      {src: spec.execSrc, poster: spec.execPoster},
    ]
    videos.forEach((v, i) => {
      v.onloadedmetadata = null
      v.pause()
      v.muted = true
      v.playsInline = true
      v.loop = false
      v.preload = wantPlay && visible ? 'auto' : 'none'
      v.poster = pairs[i].poster
      v.src = pairs[i].src
      v.load()
      if (donePills[i]) donePills[i].hidden = true
    })
    slider.value = '0'
    timeRead.textContent = '0:00 / 0:00'
    if (wantPlay) {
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
      }, true)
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

  let activeIdx = 0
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

  function show(index, push, forceSwap = false) {
    const idx = Math.max(0, Math.min(buttons.length - 1, index))
    const btn = buttons[idx]
    const changed = idx !== activeIdx
    activeIdx = idx
    selectPressed(buttons, idx)
    changeEl.textContent = btn.dataset.note || ''
    const link = '?order=' + encodeURIComponent(btn.dataset.order) + '#missions'
    linkBtn.href = link
    linkBtn.textContent = 'Copy pair link'
    if (push && !location.href.endsWith(link)) history.pushState(null, '', link)
    if (forceSwap || changed) {
      swapTea({
        instSrc: btn.dataset.instSrc,
        instPoster: btn.dataset.instPoster,
        execSrc: btn.dataset.execSrc,
        execPoster: btn.dataset.execPoster,
      }, push)
    }
  }

  function restore() {
    const order = new URLSearchParams(location.search).get('order')
    const idx = buttons.findIndex(b => b.dataset.order === order)
    show(idx >= 0 ? idx : 0, false, false)
  }

  buttons.forEach((btn, i) => { btn.onclick = () => show(i, true, true) })
  window.addEventListener('popstate', restore)
  restore()
}

/* 5. Homepage Result vs Process autoplaying videos + top-right Final frame PiP */
function initRvpVideos() {
  const cols = all('.rvp-col')
  if (!cols.length) return
  const pips = []

  function collapseAll(except = null) {
    pips.forEach(pip => {
      if (pip !== except && pip.classList.contains('is-expanded')) {
        pip.classList.remove('is-expanded')
        pip.setAttribute('aria-pressed', 'false')
      }
    })
  }

  cols.forEach(col => {
    const video = $('.rvp-video', col)
    const pip = $('.rvp-pip', col)

    if (video) {
      video.muted = true
      video.loop = true
      video.playsInline = true
      let visible = isNearViewport(col) && !document.hidden

      const sync = () => {
        const shouldPlay = visible && !document.hidden && !motion.matches
        if (shouldPlay) {
          if (!video.getAttribute('src') && video.dataset.src) {
            video.setAttribute('src', video.dataset.src)
            video.preload = 'auto'
          }
          if (video.paused) video.play().catch(() => {})
        } else if (!video.paused) {
          video.pause()
        }
      }

      sync()
      observeVisibility(col, inView => {
        visible = inView
        sync()
      }, 0.12)
      motion.addEventListener('change', sync)
    }

    if (pip) {
      pips.push(pip)
      pip.addEventListener('click', event => {
        event.stopPropagation()
        const expanded = !pip.classList.contains('is-expanded')
        collapseAll(pip)
        pip.classList.toggle('is-expanded', expanded)
        pip.setAttribute('aria-pressed', String(expanded))
        if (!expanded) pip.blur()
      })
    }
  })

  if (pips.length) {
    document.addEventListener('click', event => {
      if (!event.target.closest('.rvp-pip')) collapseAll()
    })
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') collapseAll()
    })
  }
}

/* 6. 22-Family Catalog viewport-aware lazy autoplay videos */
function initCatalogVideos() {
  const videos = all('.fam-video')
  if (!videos.length) return () => {}

  const inViewSet = new Set()

  function syncOne(video) {
    const entry = video.closest('.fam-entry')
    const hiddenByFilter = Boolean(entry && (entry.hidden || entry.closest('[hidden]')))
    const shouldPlay = inViewSet.has(video) && !hiddenByFilter && !document.hidden && !motion.matches
    if (shouldPlay) {
      video.muted = true
      video.loop = true
      video.playsInline = true
      if (!video.getAttribute('src') && video.dataset.src) {
        video.setAttribute('src', video.dataset.src)
        video.preload = 'auto'
      }
      if (video.paused) video.play().catch(() => {})
    } else if (!video.paused) {
      video.pause()
    }
  }

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      const video = entry.target
      if (entry.isIntersecting && entry.intersectionRatio >= 0.15) {
        inViewSet.add(video)
      } else {
        inViewSet.delete(video)
      }
      syncOne(video)
    })
  }, {threshold: [0, 0.15]})

  videos.forEach(video => {
    video.muted = true
    video.loop = true
    video.playsInline = true
    observer.observe(video)
  })

  const syncAll = () => { videos.forEach(syncOne) }
  document.addEventListener('visibilitychange', syncAll)
  motion.addEventListener('change', syncAll)
  return syncAll
}

/* 7. Families catalog filter pills & clickable taxonomy tags */
function initFamilyFilters(onFilterChange) {
  const bar = $('.fam-filters')
  if (!bar) return
  const buttons = all('button[data-filter]', bar)
  const entries = all('.fam-entry')
  const groups = all('.group-block')
  const sections = all('.mission-section')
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
    sections.forEach(sec => {
      const hasVisible = all('.group-block', sec).some(g => !g.hidden)
      sec.hidden = !hasVisible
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
    if (onFilterChange) onFilterChange()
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
initRvpVideos()
const syncCatalogVideos = initCatalogVideos()
initFamilyFilters(syncCatalogVideos)
initTabs()
initCopyButtons()
