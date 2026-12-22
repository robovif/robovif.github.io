'use strict'
const $ = (selector, root = document) => root.querySelector(selector)
const all = (selector, root = document) => [...root.querySelectorAll(selector)]
const motion = matchMedia('(prefers-reduced-motion: reduce)')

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

/* Shared equal-duration synchronized video loop controller */
function createSyncedVideoLoop(container, videos, options) {
  const targetLoopSec = options.targetLoopSec
  const threshold = options.threshold ?? 0.05
  const lazySrc = Boolean(options.lazySrc)

  let visible = isNearViewport(container) && !document.hidden
  let active = false
  let cycleElapsed = 0
  let lastTickMs = null
  let rafId = null
  const lastResyncMs = videos.map(() => 0)
  const lastPlayAttemptMs = videos.map(() => 0)
  const alignedOnce = videos.map(() => false)

  function computeRate(video) {
    if (!Number.isFinite(video.duration) || video.duration <= 0) return null
    return Math.min(3.0, Math.max(0.5, video.duration / targetLoopSec))
  }

  function applyRate(video) {
    const rate = computeRate(video)
    if (rate === null) return false
    if (Math.abs(video.defaultPlaybackRate - rate) > 0.001) {
      video.defaultPlaybackRate = rate
    }
    if (Math.abs(video.playbackRate - rate) > 0.001) {
      video.playbackRate = rate
    }
    return true
  }

  function currentPhase() {
    return Math.max(0, Math.min(0.999, cycleElapsed / targetLoopSec))
  }

  function alignVideoToPhase(video, phase, force = false) {
    if (!applyRate(video) || video.readyState < 2) return
    const dur = video.duration
    const targetTime = Math.min(Math.max(0, phase * dur), Math.max(0, dur - 0.04))
    const currentNorm = dur > 0 ? video.currentTime / dur : 0
    if (force || Math.abs(currentNorm - phase) > 0.025) {
      try {
        video.currentTime = targetTime
      } catch {
        // Ignore transient seek errors while buffering
      }
    }
  }

  function ensureLoaded(video) {
    video.muted = true
    video.playsInline = true
    video.loop = false
    if (lazySrc && !video.getAttribute('src') && video.dataset.src) {
      video.setAttribute('src', video.dataset.src)
      video.preload = 'auto'
    } else if (video.preload === 'none' || video.preload === 'metadata') {
      video.preload = 'auto'
    }
  }

  function tryPlay(video, idx, now) {
    applyRate(video)
    if (now - lastPlayAttemptMs[idx] < 250) return
    lastPlayAttemptMs[idx] = now
    const p = video.play()
    if (p && typeof p.then === 'function') {
      p.then(() => { applyRate(video) }).catch(() => {})
    }
  }

  videos.forEach((video, idx) => {
    video.muted = true
    video.playsInline = true
    video.loop = false

    video.addEventListener('loadedmetadata', () => {
      applyRate(video)
      if (active && video.paused && !video.ended) {
        tryPlay(video, idx, performance.now())
      }
    })

    const onPlayable = () => {
      applyRate(video)
      if (!active) return
      const now = performance.now()
      const phase = currentPhase()
      if (!alignedOnce[idx] && phase < 0.95 && !video.seeking) {
        alignedOnce[idx] = true
        alignVideoToPhase(video, phase, false)
        lastResyncMs[idx] = now
      }
      if (video.paused && !video.ended) {
        tryPlay(video, idx, now)
      }
    }

    video.addEventListener('loadeddata', onPlayable)
    video.addEventListener('canplay', onPlayable)
    if (video.readyState >= 1) applyRate(video)
  })

  function stopTicker() {
    if (rafId !== null) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
    lastTickMs = null
  }

  function restartCycle(now) {
    cycleElapsed = 0
    lastTickMs = now
    videos.forEach((video, idx) => {
      ensureLoaded(video)
      if (applyRate(video) && video.readyState >= 2) {
        try {
          video.currentTime = 0
        } catch {
          // Ignore transient seek errors
        }
        alignedOnce[idx] = true
        lastResyncMs[idx] = now
      }
      lastPlayAttemptMs[idx] = 0
      tryPlay(video, idx, now)
    })
  }

  function tick(now) {
    if (!active) {
      stopTicker()
      return
    }
    if (lastTickMs === null) lastTickMs = now
    const dt = Math.min(0.25, Math.max(0, (now - lastTickMs) / 1000))
    lastTickMs = now

    const readyNorms = []
    videos.forEach(v => {
      if (v.readyState >= 2 && !v.paused && !v.seeking && Number.isFinite(v.duration) && v.duration > 0) {
        readyNorms.push(v.currentTime / v.duration)
      }
    })
    if (readyNorms.length) {
      readyNorms.sort((a, b) => a - b)
      const medianNorm = readyNorms[Math.floor(readyNorms.length / 2)]
      const allEndedOrNear = videos.every(
        v => !Number.isFinite(v.duration) || v.duration <= 0 || v.ended || v.currentTime / v.duration >= 0.992
      )
      if (allEndedOrNear || medianNorm >= 0.992) {
        restartCycle(now)
        rafId = requestAnimationFrame(tick)
        return
      }
      cycleElapsed = medianNorm * targetLoopSec
    } else {
      cycleElapsed += dt
      if (cycleElapsed >= targetLoopSec) {
        restartCycle(now)
        rafId = requestAnimationFrame(tick)
        return
      }
    }

    const phase = currentPhase()
    videos.forEach((video, idx) => {
      if (video.readyState < 2 || !applyRate(video)) return
      if (video.seeking) return
      const norm = video.currentTime / video.duration
      if (video.readyState >= 3 && phase < 0.92 && Math.abs(norm - phase) > 0.06 && now - lastResyncMs[idx] > 2500) {
        alignVideoToPhase(video, phase, true)
        lastResyncMs[idx] = now
      }
      if (video.paused && !video.ended && phase < 0.95) {
        tryPlay(video, idx, now)
      }
    })

    rafId = requestAnimationFrame(tick)
  }

  function sync() {
    const shouldPlay = visible && !document.hidden && !motion.matches
    if (shouldPlay) {
      if (active) return
      active = true
      const now = performance.now()
      const phase = currentPhase()
      videos.forEach((video, idx) => {
        ensureLoaded(video)
        if (video.readyState >= 2 && applyRate(video)) {
          alignedOnce[idx] = true
          alignVideoToPhase(video, phase, false)
          lastResyncMs[idx] = now
        }
        lastPlayAttemptMs[idx] = 0
        tryPlay(video, idx, now)
      })
      stopTicker()
      lastTickMs = now
      rafId = requestAnimationFrame(tick)
    } else {
      active = false
      stopTicker()
      videos.forEach(video => {
        if (!video.paused) video.pause()
      })
    }
  }

  sync()
  observeVisibility(container, inView => {
    visible = inView
    sync()
  }, threshold)
  motion.addEventListener('change', sync)
}

/* 1. Homepage 15-tile (5×3) synchronized 8.0s autoplaying video mosaic */
function initReel() {
  const mosaic = $('.hero-mosaic')
  if (!mosaic) return
  const videos = all('video', mosaic)
  if (!videos.length) return
  const TARGET_LOOP_SEC = 8.0
  createSyncedVideoLoop(mosaic, videos, {
    targetLoopSec: TARGET_LOOP_SEC,
    threshold: 0.05,
    lazySrc: false,
  })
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

/* 4. Homepage Section 03 Counterfactual 6-video synchronized 14.5s lockstep */
function initCounterfactualVideos() {
  const board = $('.cf-board')
  if (!board) return
  const videos = all('.cf-video', board)
  if (!videos.length) return
  const TARGET_LOOP_SEC = 14.5
  createSyncedVideoLoop(board, videos, {
    targetLoopSec: TARGET_LOOP_SEC,
    threshold: 0.05,
    lazySrc: true,
  })
}

/* 5. Homepage Result vs Process autoplaying videos + Final frame full-res lightbox */
function initRvpVideos() {
  const cols = all('.rvp-col')
  if (!cols.length) return

  cols.forEach(col => {
    const video = $('.rvp-video', col)
    if (!video) return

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
  })

  const dialog = $('#rvp-lightbox')
  const thumbs = all('.rvp-final-thumb')
  if (!dialog || !thumbs.length) return

  const img = $('#rvp-lightbox-img', dialog)
  const titleEl = $('#rvp-lightbox-title', dialog)
  const captionEl = $('#rvp-lightbox-caption', dialog)
  const closeBtn = $('.rvp-lightbox-close', dialog)
  let lastTrigger = null

  function closeLightbox() {
    if (typeof dialog.close === 'function' && dialog.open) {
      dialog.close()
    } else {
      dialog.removeAttribute('open')
      if (lastTrigger) lastTrigger.focus()
    }
  }

  function openLightbox(trigger) {
    const fullSrc = trigger.dataset.fullSrc
    if (!fullSrc) return
    const thumbImg = $('img', trigger)
    lastTrigger = trigger
    if (img) {
      img.src = fullSrc
      img.alt = (thumbImg && thumbImg.alt) || trigger.dataset.fullTitle || 'Final frame'
    }
    if (titleEl) titleEl.textContent = trigger.dataset.fullTitle || 'Final frame'
    if (captionEl) captionEl.textContent = trigger.dataset.fullCaption || ''
    if (typeof dialog.showModal === 'function') {
      if (!dialog.open) dialog.showModal()
    } else {
      dialog.setAttribute('open', '')
    }
  }

  thumbs.forEach(btn => {
    btn.addEventListener('click', () => openLightbox(btn))
  })

  if (closeBtn) {
    closeBtn.addEventListener('click', closeLightbox)
  }

  dialog.addEventListener('click', event => {
    if (event.target === dialog) closeLightbox()
  })

  dialog.addEventListener('close', () => {
    if (lastTrigger && typeof lastTrigger.focus === 'function') {
      lastTrigger.focus()
    }
  })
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

/* 8. Accessible split tabs (Benchmark 22-family table) */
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

/* 9. Copy code buttons */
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
all('.player').forEach(root => {
  const swap = initPairPlayer(root)
  if (root.dataset.pair === 'grounding') groundingSwapper = swap
})
initGroundingSwitcher(groundingSwapper)
initCounterfactualVideos()
initRvpVideos()
const syncCatalogVideos = initCatalogVideos()
initFamilyFilters(syncCatalogVideos)
initTabs()
initCopyButtons()
