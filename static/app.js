'use strict';
const $ = (id) => document.getElementById(id);
const shapes = {
  mic: '<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3m-4 0h8"/>',
  history: '<path d="M3 4v5h5M3 9a9.2 9.2 0 1 1 .8 8M12 7v5l3 2"/>',
  help: '<circle cx="12" cy="12" r="9.5"/><path d="M9.3 9a2.7 2.7 0 1 1 4 2.36C12.2 12 12 12.5 12 13.5M12 17h.01"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  x: '<path d="m6 6 12 12M6 18 18 6"/>',
  text: '<path d="M3 5h18M3 10h12M3 15h18M3 20h9"/>',
  upload: '<path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4M12 15V3m-5 5 5-5 5 5"/>',
  download: '<path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4M12 3v12m-5-5 5 5 5-5"/>',
  expand: '<path d="M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5"/>',
  collapse: '<path d="M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5"/>',
  file: '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6zm0 0v6h6M8 13h8m-8 4h5"/>',
  chevron: '<path d="m6 9 6 6 6-6"/>',
  language: '<path d="M2 5h12M8 2v3m4 0c0 5-4 10-9 12m2-9c1 3 3 6 6 7m1 6 5-12 5 12m-8-4h6"/>',
  clock: '<circle cx="12" cy="12" r="9.25"/><path d="M12 7v5l3 2"/>',
  sliders:
    '<path d="M3 7h4m5 0h9M3 17h9m5 0h4"/><circle cx="9.5" cy="7" r="2.5"/><circle cx="14.5" cy="17" r="2.5"/>',
  speed: '<path d="M3.5 18a10 10 0 1 1 17 0H3.5ZM12 14l4.2-5"/>',
  wave: '<path d="M2.5 10v4M7 7v10m5-14v18m5-14v10m4.5-7v4"/>',
  users:
    '<circle cx="9" cy="7.5" r="3.7"/><path d="M2 20v-1.5a4.75 4.75 0 0 1 4.75-4.75h4.5A4.75 4.75 0 0 1 16 18.5V20M16 4a3.7 3.7 0 0 1 0 7m2 3a5 5 0 0 1 4 5v1"/>',
  play: '<path d="M6.5 4.8q0-2.4 2-1.2l12 7.1q1.9 1.3 0 2.6l-12 7.1q-2 1.2-2-1.2Z"/>',
  pause:
    '<rect x="5" y="4" width="5" height="16" rx="1.2"/><rect x="14" y="4" width="5" height="16" rx="1.2"/>',
  check: '<path d="m4 12 5 5 11-11"/>',
  verified:
    '<circle cx="12" cy="12" r="11" stroke="none" fill="currentColor"/><path d="m6.8 12.1 3.3 3.3 7-7" stroke="white"/>',
  volume: '<path d="M11 4 6 9H3v6h3l5 5zm4 5a4 4 0 0 1 0 6m3-9a8 8 0 0 1 0 12"/>',
  muted: '<path d="M11 4 6 9H3v6h3l5 5zm5 5 6 6m-6 0 6-6"/>',
  headphones:
    '<path d="M3 15v-3a9 9 0 0 1 18 0v3"/><rect x="3" y="13" width="5" height="8" rx="2"/><rect x="16" y="13" width="5" height="8" rx="2"/>',
  search: '<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
  trash: '<path d="M3 6h18M9 3h6M5 6l1 14a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1l1-14M10 10v7m4-7v7"/>',
};
function icon(name) {
  return (
    '<svg class="' + name + '" aria-hidden="true" viewBox="0 0 24 24">' + shapes[name] + '</svg>'
  );
}
document.querySelectorAll('[data-icon]').forEach((el) => (el.outerHTML = icon(el.dataset.icon)));
const cap = (s) => s[0].toUpperCase() + s.slice(1);
function clock(sec) {
  const n = Math.max(0, Math.round(sec || 0));
  return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
}
const defaults = {
  voice: 'arjun',
  style: 'storytelling',
  mode: 'auto',
  intensity: 50,
  speed: 1,
  pause: null,
};
const modeLabels = { auto: 'Hinglish', hindi: 'Hindi', literal: 'As written' };
const script = $('script'),
  audio = $('audio'),
  dialog = $('dialog'),
  popup = $('popup');
let settings = { ...defaults },
  config,
  activeJob,
  current,
  latest,
  historyItems = [];
let selectedFormat = localStorage.getItem('bolo.format') === 'wav' ? 'wav' : 'mp3';
let filter = 'All voices',
  toastTimer,
  menuButton;
const isHistory = () => location.hash === '#history';
const draft = () => ({ ...settings, text: script.value });
async function api(path, method = 'GET', data) {
  const response = await fetch('/api/' + path, {
    method,
    headers: data ? { 'Content-Type': 'application/json' } : {},
    body: data ? JSON.stringify(data) : undefined,
  });
  const body = await response.json();
  if (!response.ok) throw new Error(body.detail || 'Unable to complete that action.');
  return body;
}
function toast(message) {
  clearTimeout(toastTimer);
  $('toast').textContent = message;
  $('toast').hidden = false;
  toastTimer = setTimeout(() => {
    $('toast').hidden = true;
  }, 3300);
}
function error(message = '') {
  $('error').textContent = message;
  $('error').hidden = !message;
  if (message) $('error').scrollIntoView({ block: 'nearest' });
}
function cleanScript() {
  const text = script.value.trim();
  if (!text) {
    script.focus();
    throw new Error('Type or paste a script to get started.');
  }
  if (text.length > 5000)
    throw new Error('Please split the script into sections of up to 5,000 characters.');
  return text;
}
function updateText() {
  const count = script.value.length;
  $('counter').textContent = count.toLocaleString('en-US') + ' / 5,000';
  $('counter').classList.toggle('over', count > 5000);
  const n = script.value.trim().split(/\s+/).filter(Boolean).length;
  $('estimate').textContent = n ? '~' + clock(Math.max(1, n / 3.25 / settings.speed)) : '0:00';
  $('example').hidden = !!count;
  $('generate').disabled = !!activeJob || count > 5000 || !config.ready;
  localStorage.setItem('bolo.draft', JSON.stringify(draft()));
}
function setDraft(value) {
  for (const key in defaults) settings[key] = value[key] ?? defaults[key];
  script.value = value.text;
  script.scrollTop = 0;
  filter = 'All voices';
  updateControls();
}
function setLabel(id, label) {
  $(id).querySelector('span').textContent = label;
}
function speedLabel() {
  return settings.speed.toFixed(Number.isInteger(settings.speed * 10) ? 1 : 2) + '×';
}
function updateControls() {
  setLabel('speed', speedLabel());
  setLabel('style', cap(settings.style));
  setLabel('language', modeLabels[settings.mode]);
  setLabel('filter', filter);
  updateText();
  renderVoices();
}
function renderVoices() {
  const container = $('voices');
  container.replaceChildren();
  for (const [id, subtitle] of Object.entries(config.voices)) {
    const gender = ['meera', 'kavya'].includes(id) ? 'Female' : 'Male';
    if (filter !== 'All voices' && filter !== gender) continue;
    const row = document.createElement('div');
    row.className = 'voice' + (settings.voice === id ? ' selected' : '');
    row.innerHTML =
      '<button class="select-voice" aria-pressed="' +
      (settings.voice === id) +
      '"><span class="portrait ' +
      id +
      '"></span>' +
      '<span class="person"><strong>' +
      cap(id) +
      icon('verified') +
      '</strong><small>' +
      subtitle +
      '</small></span></button>' +
      '<button class="voice-play icon" data-voice="' +
      id +
      '" aria-label="Preview ' +
      cap(id) +
      '">' +
      icon('play') +
      '</button>';
    row.firstChild.onclick = () => {
      settings.voice = id;
      if (current?.reference && current.voice !== id) showReference(id, settings.style, false);
      updateControls();
      if (innerWidth < 760) toast(cap(id) + ' selected');
    };
    row.lastChild.onclick = () => {
      if (
        current?.reference &&
        current.voice === id &&
        (id !== 'arjun' || settings.style === current.style)
      )
        toggle();
      else showReference(id, settings.style, true);
    };
    container.append(row);
  }
  playIcons();
}
function hideMenu() {
  popup.hidden = true;
  if (menuButton) menuButton.setAttribute('aria-expanded', 'false');
  menuButton = null;
}
function option(name, selected, handler, hint) {
  const button = document.createElement('button');
  button.className = 'menu-item';
  button.setAttribute('aria-pressed', String(selected));
  const label = document.createElement('span');
  label.textContent = name;
  if (hint) {
    const extra = document.createElement('small');
    extra.textContent = hint;
    label.append(extra);
  }
  button.append(label);
  if (selected) button.insertAdjacentHTML('beforeend', icon('check'));
  button.onclick = () => {
    hideMenu();
    handler();
  };
  return button;
}
function slider(label, min, max, step, value, apply, format) {
  const row = document.createElement('label');
  row.className = 'menu-range';
  row.textContent = label;
  const output = document.createElement('output');
  const input = document.createElement('input');
  Object.assign(input, { type: 'range', min, max, step, value });
  const fill = () =>
    input.style.setProperty('--amount', (100 * (input.value - min)) / (max - min) + '%');
  fill();
  output.textContent = format(value);
  input.oninput = () => {
    fill();
    apply(Number(input.value));
    output.textContent = format(Number(input.value));
    updateText();
  };
  row.append(output, input);
  return row;
}
function menu(id, label, items) {
  const target = $(id);
  if (menuButton === target) return hideMenu();
  hideMenu();
  menuButton = target;
  target.setAttribute('aria-expanded', 'true');
  const header = document.createElement('p');
  header.className = 'menu-label';
  header.textContent = label;
  popup.replaceChildren(header, ...items);
  popup.hidden = false;
  const r = target.getBoundingClientRect(),
    w = popup.offsetWidth,
    h = popup.offsetHeight;
  const x = r.x > innerWidth * 0.55 ? r.right - w : r.x;
  const y = r.bottom + h + 12 > innerHeight && r.top > h ? r.top - h - 7 : r.bottom + 7;
  popup.style.left = Math.min(Math.max(10, x), innerWidth - w - 10) + 'px';
  popup.style.top = Math.max(8, Math.min(y, innerHeight - h - 8)) + 'px';
  if (target.matches(':focus-visible')) popup.querySelector('button,input')?.focus();
}
document.addEventListener('pointerdown', (e) => {
  if (!popup.contains(e.target) && !menuButton?.contains(e.target)) hideMenu();
});
window.addEventListener('resize', hideMenu);
window.addEventListener('scroll', hideMenu);
$('filter').onclick = () =>
  menu(
    'filter',
    'Filter voices',
    ['All voices', 'Female', 'Male'].map((v) =>
      option(v, filter === v, () => {
        filter = v;
        updateControls();
      }),
    ),
  );
const styleHints = {
  storytelling: 'Steady, with a clear buildup',
  conversational: 'Lighter, with quicker pauses',
  reflective: 'Gentle, with room to breathe',
  heartfelt: 'Warm, with more emphasis',
};
$('style').onclick = () =>
  menu('style', 'Delivery style', [
    ...Object.keys(config.styles).map((style) =>
      option(
        cap(style),
        settings.style === style,
        () => {
          settings.style = style;
          settings.pause = null;
          if (current?.reference && current.voice === 'arjun') showReference('arjun', style, false);
          updateControls();
        },
        styleHints[style],
      ),
    ),
    slider(
      'Expression',
      0,
      100,
      5,
      settings.intensity,
      (v) => (settings.intensity = v),
      (v) => v + '%',
    ),
    slider(
      'Sentence pause',
      0.1,
      1.2,
      0.01,
      settings.pause ?? config.styles[settings.style].pause,
      (v) => (settings.pause = v),
      (v) => v.toFixed(2) + 's',
    ),
  ]);
$('speed').onclick = () =>
  menu('speed', 'Speech speed', [
    ...[0.8, 0.9, 1, 1.1, 1.2, 1.3].map((speed) =>
      option(speed === 1 ? '1.0× · Normal' : speed + '×', settings.speed === speed, () => {
        settings.speed = speed;
        updateControls();
      }),
    ),
    slider(
      'Custom speed',
      0.75,
      1.35,
      0.05,
      settings.speed,
      (v) => {
        settings.speed = v;
        setLabel('speed', speedLabel());
      },
      (v) => v.toFixed(2) + '×',
    ),
  ]);
function modal(title, html, action, accept, danger = false) {
  hideMenu();
  $('dialogTitle').textContent = title;
  $('content').innerHTML = html;
  $('actions').replaceChildren();
  if (action) {
    const cancel = document.createElement('button'),
      ok = document.createElement('button');
    cancel.className = 'control';
    cancel.textContent = 'Cancel';
    cancel.onclick = () => dialog.close();
    ok.className = danger ? 'primary destructive' : 'primary';
    ok.textContent = action;
    ok.onclick = async () => {
      ok.disabled = true;
      try {
        if ((await accept()) !== false) dialog.close();
      } catch (e) {
        error(e.message);
        dialog.close();
      } finally {
        ok.disabled = false;
      }
    };
    $('actions').append(cancel, ok);
  }
  dialog.showModal();
}
$('close').onclick = () => dialog.close();
dialog.onclick = (e) => {
  if (e.target === dialog && !dialog.matches(':hover')) dialog.close();
};
$('help').onclick = () =>
  modal(
    'Using Bolo',
    '<p><strong>Paste your script</strong><br>Mix Hindi and English in the same sentence. Choose Hinglish below the script to check Roman Hindi spellings. Use Devanagari for the most precise pronunciation.</p>' +
      '<p><strong>Listen and adjust</strong><br>The play buttons beside voices play reference clips. Select a name to use it. Arjun uses your four recordings, one for each style. Expression and pauses are under the style menu. New takes can vary in timing, pronunciation and tone.</p>' +
      '<p><strong>Generate and save</strong><br>Press ⌘ Enter to generate. Takes are saved in History on this Mac, with WAV and MP3 downloads. Scripts and recordings stay local. Use voices you have permission to use.</p>',
  );
$('language').onclick = () => {
  const original = script.value;
  modal(
    'Pronunciation',
    '<p>Check the words Bolo will read. You can correct names or spellings directly below.</p>' +
      '<select aria-label="Pronunciation mode" id="normalization"><option value="auto">Hinglish · Detect Roman Hindi</option><option value="hindi">Hindi · Expand known words and numbers</option><option value="literal">As written · Keep original spellings</option></select>' +
      '<textarea id="spoken" aria-label="Spoken text" spellcheck="false"></textarea>' +
      '<p class="hint">Applying manual edits replaces your script and switches to As written. Unknown words may need Devanagari spelling.</p>',
    'Apply',
    () => {
      if ($('spoken').value !== normalized) {
        script.value = $('spoken').value;
        settings.mode = 'literal';
      } else settings.mode = $('normalization').value;
      updateControls();
    },
  );
  let normalized = original;
  const select = $('normalization'),
    spoken = $('spoken'),
    apply = $('actions').lastChild;
  select.value = settings.mode;
  select.onchange = async () => {
    const mode = select.value;
    spoken.disabled = apply.disabled = true;
    try {
      const text = original.trim()
        ? (await api('pronunciation', 'POST', { text: original, mode })).spoken
        : '';
      if (select.value === mode) spoken.value = normalized = text;
    } catch (e) {
      dialog.close();
      error(e.message);
    } finally {
      if (select.value === mode) spoken.disabled = apply.disabled = false;
    }
  };
  select.onchange();
};
function replaceDraft(title, action, fn) {
  if (!script.value.trim() || script.value === config.example || script.value === latest?.text)
    return fn();
  modal(
    title,
    '<p>This will replace the current draft. Your saved recordings will stay in History.</p>',
    action,
    fn,
  );
}
$('new').onclick = () =>
  replaceDraft('Start a new script?', 'New script', () => {
    script.value = '';
    updateText();
    location.hash = 'studio';
    script.focus();
    error();
  });
$('example').onclick = () => {
  script.value = config.example;
  updateText();
  script.focus();
};
script.oninput = () => {
  error();
  updateText();
};
$('import').onclick = () => $('file').click();
$('file').onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = '';
  if (!file) return;
  if (file.size > 100000 || !/\.(txt|md)$/i.test(file.name))
    return error('Choose a .txt or .md file with up to 5,000 characters.');
  const text = await file.text();
  if (text.length > 5000 || !text.trim())
    return error('Choose a nonempty file with up to 5,000 characters.');
  replaceDraft('Import script?', 'Import', () => {
    script.value = text;
    updateText();
    error();
  });
};
function expand(expanded) {
  hideMenu();
  document.body.classList.toggle('focus-mode', expanded);
  $('expand').innerHTML = icon(expanded ? 'collapse' : 'expand');
  $('expand').title = expanded ? 'Close expanded editor' : 'Expand editor';
  $('expand').setAttribute('aria-label', $('expand').title);
  if (expanded) script.focus();
}
$('expand').onclick = () => expand(!document.body.classList.contains('focus-mode'));

// Playback is shared by voice previews, the built-in sample and saved takes.
let signal,
  peaks = [],
  frameHandle,
  sourceNumber = 0;
function playIcons() {
  const playing = !audio.paused;
  $('play').innerHTML = icon(playing ? 'pause' : 'play');
  $('play').setAttribute('aria-label', playing ? 'Pause' : 'Play');
  document.querySelectorAll('.voice-play,.listen').forEach((button) => {
    const selected =
      playing &&
      (current?.reference
        ? button.dataset.voice === current.voice
        : button.dataset.take === current?.id);
    button.innerHTML = icon(selected ? 'pause' : 'play');
    button.classList.toggle('current', selected);
    if (button.dataset.voice)
      button.setAttribute(
        'aria-label',
        (selected ? 'Pause ' : 'Preview ') + cap(button.dataset.voice),
      );
  });
}
async function toggle() {
  if (!audio.paused) {
    audio.pause();
    return;
  }
  try {
    await audio.play();
  } catch (e) {
    if (e.name !== 'AbortError') toast('Could not play this recording.');
  }
}
function draw() {
  const wave = $('wave'),
    ctx = wave.getContext('2d');
  const w = wave.clientWidth,
    h = wave.clientHeight;
  ctx.clearRect(0, 0, w, h);
  const ratio = audio.currentTime / (audio.duration || 1);
  if (!peaks.length) return;
  const dx = w / peaks.length;
  ctx.lineWidth = Math.max(1.55, dx * 0.56);
  ctx.lineCap = 'round';
  for (let i = 0; i < peaks.length; i++) {
    const x = (i + 0.5) * dx,
      y = Math.max(0.7, (peaks[i] * (h - 6)) / 2);
    ctx.beginPath();
    ctx.strokeStyle = ratio > 0 && x > ratio * w ? '#d8d7d2' : '#fa622d';
    ctx.moveTo(x, h / 2 - y);
    ctx.lineTo(x, h / 2 + y);
    ctx.stroke();
  }
}
function measure() {
  const wave = $('wave'),
    w = wave.clientWidth,
    h = wave.clientHeight;
  const dpr = window.devicePixelRatio || 1;
  wave.width = Math.round(w * dpr);
  wave.height = Math.round(h * dpr);
  wave.getContext('2d').scale(dpr, dpr);
  peaks = [];
  if (!signal || w < 1) return;
  const count = Math.floor(w / 3.9);
  const step = signal.length / count;
  for (let i = 0; i < count; i++) {
    let max = 0,
      sum = 0;
    const end = Math.floor((i + 1) * step);
    for (let j = Math.floor(i * step); j < end; j++) {
      const a = Math.abs(signal[j]);
      max = Math.max(a, max);
      sum += a * a;
    }
    peaks.push(0.55 * max + 0.45 * Math.sqrt(sum / step));
  }
  const high = [...peaks].sort((a, b) => b - a)[Math.floor(0.025 * count)] || 1;
  peaks = peaks.map((n) => Math.min(1, Math.pow(n / high, 0.68)));
  draw();
}
new ResizeObserver(measure).observe($('scrub'));
function updatePlayer() {
  $('elapsed').textContent = clock(Math.floor(audio.currentTime));
  $('length').textContent = clock(audio.duration || 0);
  $('seek').value = (1000 * audio.currentTime) / (audio.duration || 1);
  draw();
}
function tick() {
  updatePlayer();
  if (!audio.paused) frameHandle = requestAnimationFrame(tick);
}
audio.onplay = () => {
  playIcons();
  cancelAnimationFrame(frameHandle);
  tick();
};
audio.onpause = () => {
  cancelAnimationFrame(frameHandle);
  playIcons();
  updatePlayer();
};
audio.onloadedmetadata = audio.onseeked = updatePlayer;
audio.onended = () => {
  audio.currentTime = 0;
  updatePlayer();
};
$('play').onclick = toggle;
$('seek').oninput = (e) => {
  if (audio.duration) audio.currentTime = (audio.duration * e.target.value) / 1000;
  updatePlayer();
};
$('seek').onpointermove = (e) => {
  if (!audio.duration || e.pointerType === 'touch') return;
  const rect = $('seek').getBoundingClientRect();
  const ratio = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
  const tip = $('seekTime');
  tip.hidden = false;
  tip.textContent = clock(ratio * audio.duration);
  tip.style.left = 100 * ratio + '%';
};
$('seek').onpointerleave = () => {
  $('seekTime').hidden = true;
};
$('mute').onclick = () => {
  audio.muted = !audio.muted;
  $('mute').innerHTML = icon(audio.muted ? 'muted' : 'volume');
  $('mute').title = audio.muted ? 'Unmute' : 'Mute';
  $('mute').setAttribute('aria-label', $('mute').title);
};
function updateExport() {
  if (!current?.id) return;
  $('download').href = '/api/takes/' + current.id + '/' + selectedFormat + '?save=true';
  $('download').download =
    'Bolo-' + cap(current.voice) + '-' + current.id.slice(0, 7) + '.' + selectedFormat;
  setLabel('format', selectedFormat.toUpperCase());
  localStorage.setItem('bolo.format', selectedFormat);
}
$('format').onclick = () =>
  menu(
    'format',
    'Download format',
    ['mp3', 'wav'].map((format) =>
      option(
        format.toUpperCase(),
        selectedFormat === format,
        () => {
          selectedFormat = format;
          updateExport();
        },
        format === 'mp3' ? 'Compressed audio' : 'Lossless · 24 kHz',
      ),
    ),
  );
$('clips').onclick = () => {
  const options = [];
  if (current.voice === 'arjun') {
    for (const [style, data] of Object.entries(config.styles))
      options.push(
        option(
          cap(style),
          current.style === style,
          () => {
            showReference('arjun', style, true);
          },
          data.label,
        ),
      );
  }
  menu('clips', 'Listen to a clip', options);
};
$('compare').onclick = () => {
  if (current.reference) loadTrack(latest, !audio.paused);
  else showReference(current.voice, current.style, true);
};
function showReference(voice, style, play) {
  loadTrack({ reference: true, voice, style }, play);
}
async function loadTrack(track, play = false) {
  const n = ++sourceNumber;
  audio.pause();
  current = track;
  if (!track) {
    $('player').hidden = true;
    audio.removeAttribute('src');
    audio.load();
    signal = null;
    return;
  }
  const ref = track.reference,
    arjun = track.voice === 'arjun';
  if (!ref) latest = track;
  const path = ref
    ? '/api/reference/' + track.voice + '/' + track.style
    : '/api/takes/' + track.id + '/mp3';
  $('player').hidden = false;
  $('trackName').textContent = ref
    ? 'Voice reference'
    : track.id === 'sample'
      ? 'Sample audio'
      : 'Generated audio';
  $('trackDetails').textContent =
    cap(track.voice) + ' · ' + (ref && !arjun ? 'Voice preview' : cap(track.style));
  $('export').hidden = !!ref;
  $('clips').hidden = !ref || !arjun;
  $('compare').hidden = ref && !latest;
  const switchTo = ref
    ? latest?.id === 'sample'
      ? 'Back to sample'
      : 'Back to take'
    : 'Hear reference';
  $('compare').innerHTML =
    (ref ? icon('wave') : icon('headphones')) + '<span>' + switchTo + '</span>';
  $('compare').title = switchTo;
  $('compare').setAttribute('aria-label', switchTo);
  updateExport();
  signal = null;
  peaks = [];
  audio.src = path;
  updatePlayer();
  if (play) toggle();
  try {
    const res = await fetch(path);
    if (!res.ok) throw new Error('Audio not found.');
    const buffer = await res.arrayBuffer();
    const ctx = new OfflineAudioContext(1, 1, 24000);
    const decoded = await ctx.decodeAudioData(buffer);
    if (n !== sourceNumber) return;
    signal = decoded.getChannelData(0);
    measure();
  } catch (e) {
    if (n === sourceNumber) toast('The waveform could not load.');
  }
}

async function generate() {
  if (activeJob || !config?.ready) return;
  try {
    const text = cleanScript();
    error();
    hideMenu();
    expand(false);
    $('generate').disabled = true;
    audio.pause();
    const job = await api('jobs', 'POST', { ...settings, text });
    monitor(job.id);
    $('progress').scrollIntoView({ block: 'nearest' });
  } catch (e) {
    updateText();
    error(e.message);
  }
}
$('generate').onclick = generate;
async function monitor(id) {
  activeJob = id;
  $('progress').hidden = false;
  $('cancel').disabled = false;
  $('generate').disabled = true;
  setLabel('generate', 'Generating…');
  $('progress').querySelector('progress').value = 0;
  $('status').textContent = 'Preparing speech…';
  let failures = 0;
  while (activeJob === id) {
    try {
      const j = await api('jobs/' + id);
      failures = 0;
      $('renderTitle').textContent = 'Generating speech' + (j.voice ? ' with ' + cap(j.voice) : '');
      $('progress').querySelector('progress').value = j.percent;
      $('status').textContent = j.state === 'cancelling' ? 'Stopping…' : j.detail;
      if (j.state === 'done') {
        loadTrack(j.take);
        localStorage.setItem('bolo.latest', j.take.id);
        if (isHistory()) await refreshHistory();
        if (!isHistory()) $('player').scrollIntoView({ block: 'nearest' });
        toast('Saved to History');
        break;
      }
      if (j.state === 'cancelled') {
        toast(j.detail);
        break;
      }
      if (j.state === 'failed') {
        error(j.detail);
        break;
      }
    } catch (e) {
      if (++failures >= 4) {
        error('Lost the connection to Bolo. Check History after reopening the app.');
        break;
      }
    }
    await new Promise((resolve) => setTimeout(resolve, 600));
  }
  activeJob = null;
  $('progress').hidden = true;
  setLabel('generate', 'Generate speech');
  updateText();
}
$('cancel').onclick = async () => {
  $('cancel').disabled = true;
  try {
    await api('jobs/' + activeJob, 'DELETE');
  } catch (e) {
    toast(e.message);
  }
};
function historyList() {
  const search = $('search').value.trim().toLowerCase();
  const items = historyItems.filter((t) =>
    [t.text, t.voice, t.style].join(' ').toLowerCase().includes(search),
  );
  $('resultCount').textContent = items.length + ' recording' + (items.length === 1 ? '' : 's');
  const results = $('results');
  results.replaceChildren();
  if (!items.length) {
    results.innerHTML =
      '<div class="empty">' +
      icon('history') +
      (search
        ? '<strong>No matches</strong>Try a different voice or phrase.'
        : '<strong>No recordings yet</strong>Generated speech will appear here.') +
      '</div>';
    return;
  }
  for (const take of items) {
    const row = document.createElement('div');
    row.className = 'history-row';
    const name = cap(take.voice);
    row.innerHTML =
      '<button class="icon listen" data-take="' +
      take.id +
      '" aria-label="Play recording by ' +
      name +
      '">' +
      icon('play') +
      '</button>' +
      '<span class="portrait ' +
      take.voice +
      '"></span><div class="history-desc"><p></p><small></small></div>' +
      '<span class="stamp">' +
      clock(take.duration) +
      '</span><button class="control edit">' +
      icon('file') +
      'Edit</button>' +
      '<button class="icon save" aria-label="Download recording" title="Download">' +
      icon('download') +
      '</button>' +
      '<button class="icon delete" aria-label="Delete recording" title="Delete">' +
      icon('trash') +
      '</button>';
    row.querySelector('p').textContent = take.text;
    const date = new Date(take.created * 1000).toLocaleString('en-GB', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
    row.querySelector('small').textContent = name + ' · ' + cap(take.style) + ' · ' + date;
    row.querySelector('.listen').onclick = () => {
      if (current?.id === take.id) toggle();
      else loadTrack(take, true);
    };
    row.querySelector('.edit').onclick = () =>
      replaceDraft('Edit this recording?', 'Load script', () => {
        setDraft(take);
        loadTrack(take);
        location.hash = 'studio';
      });
    const save = row.querySelector('.save');
    save.id = 'save' + take.id;
    save.onclick = () =>
      menu(
        save.id,
        'Download recording',
        ['mp3', 'wav'].map((ext) =>
          option(ext.toUpperCase(), false, () => {
            const a = document.createElement('a');
            a.href = '/api/takes/' + take.id + '/' + ext + '?save=true';
            a.download = '';
            a.click();
          }),
        ),
      );
    row.querySelector('.delete').onclick = () =>
      modal(
        'Delete this recording?',
        '<p>The MP3, WAV, and saved script for this take will be deleted from this Mac. This can’t be undone.</p>',
        'Delete',
        async () => {
          await api('takes/' + take.id, 'DELETE');
          if (latest?.id === take.id) latest = config.sample;
          if (current?.id === take.id) loadTrack(latest);
          if (localStorage.getItem('bolo.latest') === take.id)
            localStorage.removeItem('bolo.latest');
          await refreshHistory();
        },
        true,
      );
    results.append(row);
  }
  playIcons();
}
async function refreshHistory() {
  historyItems = await api('takes');
  historyList();
}
$('search').oninput = historyList;
async function changePage() {
  const history = isHistory();
  hideMenu();
  expand(false);
  $('studio').hidden = history;
  $('library').hidden = !history;
  $('title').textContent = history ? 'History' : 'Voice studio';
  $('studioTab').removeAttribute('aria-current');
  $('historyTab').removeAttribute('aria-current');
  $(history ? 'historyTab' : 'studioTab').setAttribute('aria-current', 'page');
  if (history) {
    $('search').value = '';
    try {
      await refreshHistory();
    } catch (e) {
      error(e.message);
    }
  }
  window.scrollTo(0, 0);
}
window.onhashchange = changePage;
document.addEventListener('keydown', (e) => {
  if (dialog.open) return;
  if (e.key === 'Escape') {
    if (menuButton) {
      menuButton.focus();
      hideMenu();
    } else expand(false);
  } else if ((e.metaKey || e.ctrlKey) && e.key === 'Enter' && !isHistory()) {
    e.preventDefault();
    generate();
  } else if (e.code === 'Space' && e.target === document.body && current) {
    e.preventDefault();
    toggle();
  }
});
function engineStatus(ready) {
  $('engine').classList.toggle('offline', !ready);
  $('engine').innerHTML = '<span></span>' + (ready ? 'Local engine' : 'Setting up');
  $('engine').title = ready ? 'Speech runs on this Mac' : 'Installing local model files';
}
async function init() {
  try {
    config = await api('studio');
    engineStatus(config.ready);
    let value;
    try {
      value = JSON.parse(localStorage.getItem('bolo.draft'));
    } catch {}
    setDraft(value || { text: config.example });
    let start = config.sample;
    const last = localStorage.getItem('bolo.latest');
    if (last) start = (await api('takes')).find((t) => t.id === last) || start;
    if (start) loadTrack(start);
    else showReference(settings.voice, settings.style, false);
    if (config.active) monitor(config.active);
    changePage();
    if (!config.ready) {
      const wait = setInterval(async () => {
        config = await api('studio');
        if (config.ready) {
          clearInterval(wait);
          engineStatus(true);
          updateText();
          if (config.sample) loadTrack(config.sample);
        }
      }, 8000);
    }
  } catch (e) {
    error('Unable to load the studio. ' + e.message);
  }
}
init();
