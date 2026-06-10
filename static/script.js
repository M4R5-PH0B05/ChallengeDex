let slots = [], rarities = [], selected = null, compat = {}, rollCount = 0;
const assignments     = {};  // slotId → rarity object
const assignedPokemon = {};  // slotId → pokemon object
const slotSets        = {};  // slotId → {ability,nature,item,moves,evs}
let panelSlotId = null;

const STATS = ['hp','atk','def','spa','spd','spe'];
const STAT_LABELS = {hp:'HP',atk:'Atk',def:'Def',spa:'SpA',spd:'SpD',spe:'Spe'};

const NATURE_BOOSTS = {
  Lonely:{up:'atk',down:'def'},  Brave:{up:'atk',down:'spe'},
  Adamant:{up:'atk',down:'spa'}, Naughty:{up:'atk',down:'spd'},
  Bold:{up:'def',down:'atk'},    Relaxed:{up:'def',down:'spe'},
  Impish:{up:'def',down:'spa'},  Lax:{up:'def',down:'spd'},
  Timid:{up:'spe',down:'atk'},   Hasty:{up:'spe',down:'def'},
  Jolly:{up:'spe',down:'spa'},   Naive:{up:'spe',down:'spd'},
  Modest:{up:'spa',down:'atk'},  Mild:{up:'spa',down:'def'},
  Quiet:{up:'spa',down:'spe'},   Rash:{up:'spa',down:'spd'},
  Calm:{up:'spd',down:'atk'},    Gentle:{up:'spd',down:'def'},
  Sassy:{up:'spd',down:'spe'},   Careful:{up:'spd',down:'spa'},
};

function initSet(id) {
  if (!slotSets[id]) slotSets[id] = {
    ability:'', nature:'', item:'',
    moves:['','','',''],
    evs:{hp:0,atk:0,def:0,spa:0,spd:0,spe:0},
  };
  return slotSets[id];
}

function updateNatureHighlight(evGrid, nature) {
  evGrid.querySelectorAll('.stat-field').forEach(c => c.classList.remove('stat-up','stat-down'));
  const boost = NATURE_BOOSTS[nature];
  if (!boost) return;
  STATS.forEach((stat, i) => {
    if (stat === boost.up)   evGrid.children[i].classList.add('stat-up');
    if (stat === boost.down) evGrid.children[i].classList.add('stat-down');
  });
}

function pokemondbUrl(apiName) {
  const base = apiName.replace(/-(alola|galar|hisui|paldea)$/, '');
  return `https://www.pokemondb.net/pokedex/${base}`;
}

// ── Pool settings ─────────────────────────────────────────────────────────────
const ALL_RARITIES = window.ALL_RARITIES || [];
let disabledRarities = new Set(JSON.parse(localStorage.getItem('cdex_disabled') || '[]'));

function saveSettings() {
  localStorage.setItem('cdex_disabled', JSON.stringify([...disabledRarities]));
}
function getDisabledParam() {
  return [...disabledRarities].join(',');
}

const TYPE_COLOR = {
  Normal:'#71717a', Fire:'#f97316', Water:'#3b82f6', Electric:'#eab308',
  Grass:'#22c55e', Ice:'#67e8f9', Fighting:'#ef4444', Poison:'#a855f7',
  Ground:'#ca8a04', Flying:'#818cf8', Psychic:'#ec4899', Bug:'#84cc16',
  Rock:'#a16207', Ghost:'#7c3aed', Dragon:'#4f46e5', Dark:'#78716c',
  Steel:'#94a3b8', Fairy:'#f472b6',
};
const TIER_COLOR = { gold:'#eab308', purple:'#a855f7', blue:'#3b82f6', green:'#22c55e' };

const $grid    = document.getElementById('party-grid');
const $rlist   = document.getElementById('rarity-list');
const $btn     = document.getElementById('btn-gen');
const $banner  = document.getElementById('banner');
const $bannerT = document.getElementById('banner-text');
const $num     = document.getElementById('challenge-num');

$btn.addEventListener('click', async () => {
  $btn.disabled = true;
  try {
    const dp = getDisabledParam();
    const d = await fetch('/generate' + (dp ? `?disabled=${encodeURIComponent(dp)}` : '')).then(r => r.json());
    slots    = d.slots;
    rarities = d.rarities;
    compat   = d.compat;
    Object.keys(assignments).forEach(k => delete assignments[k]);
    Object.keys(assignedPokemon).forEach(k => delete assignedPokemon[k]);
    Object.keys(slotSets).forEach(k => delete slotSets[k]);
    selected = null;
    rollCount++;
    $num.textContent = `#${rollCount}`;
    render();
  } catch(e) { console.error(e); }
  finally { $btn.disabled = false; }
});

// ── Render ────────────────────────────────────────────────────────────────────
function render() {
  $grid.innerHTML = '';
  for (let i = 0; i < 6; i++) $grid.appendChild(buildSlot(i + 1, slots[i] ?? null));

  $rlist.innerHTML = '';
  if (!rarities.length) {
    $rlist.innerHTML = '<p class="rarity-empty">Roll a challenge to draw your rarities.</p>';
  } else {
    rarities.forEach(r => $rlist.appendChild(buildRarity(r)));
  }
  renderBanner();
}

// ── Slot ──────────────────────────────────────────────────────────────────────
function slotState(id, slot) {
  if (!slot)           return 'empty';
  if (assignments[id]) return 'locked';
  if (!selected)       return 'idle';
  const info = compat[String(id)]?.[selected.name];
  if (!info) return 'idle';
  return info.valid ? 'ready' : 'blocked';
}

function buildSlot(id, slot) {
  const el       = document.createElement('div');
  const assigned = assignments[id] ?? null;
  const state    = slotState(id, slot);
  const tc       = slot ? TYPE_COLOR[slot.type] : null;
  const rc       = assigned ? TIER_COLOR[assigned.tier] : null;

  el.className = ['slot', `slot--${state}`].join(' ');
  if (tc) el.style.setProperty('--slot-tc', tc);
  if (rc) el.style.setProperty('--slot-rc', rc);

  if (!slot) {
    el.innerHTML = `<div class="slot__body">
      <div class="slot__empty-icon">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2">
          <circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/>
          <circle cx="12" cy="12" r="3"/>
        </svg>
        <span>Empty</span>
      </div></div>`;
    return el;
  }

  const poke  = assignedPokemon[id] ?? null;
  const set   = slotSets[id] ?? null;
  const moves = set?.moves?.filter(m => m) ?? [];

  el.innerHTML = `
    <div class="slot__body">
      <div class="slot__num">Slot ${String(id).padStart(2,'0')}</div>
      <div class="slot__main-row">
        <div>
          <div class="slot__type">${slot.type}</div>
          <div class="slot__gen">Gen <b>${toRoman(slot.generation)}</b></div>
          ${poke ? `<div class="slot__poke-name">${poke.display_name}</div>
          <a class="slot__poke-link" href="${pokemondbUrl(poke.name)}" target="_blank" rel="noopener"
             onclick="event.stopPropagation()">PokéDB ↗</a>` : ''}
        </div>
        ${poke ? `<div class="slot__poke-thumb">
          ${poke.sprite ? `<img src="${poke.sprite}" alt="${poke.display_name}">` : ''}
          <button class="slot__poke-clear" title="Remove Pokémon">✕</button>
        </div>` : ''}
      </div>
      ${state === 'blocked' ? '<div class="slot__block-icon">⊘</div>' : ''}
    </div>
    <div class="slot__tag${assigned ? ' show' : ''}">
      ${assigned ? `<span>${assigned.icon} ${assigned.name}</span><button class="slot__tag-remove">✕</button>` : ''}
    </div>
    ${moves.length ? `<div class="slot__moves">${moves.map(movePillHtml).join('')}</div>` : ''}`;

  if (assigned) {
    el.querySelector('.slot__tag-remove').addEventListener('click', e => {
      e.stopPropagation();
      delete assignments[id];
      selected = null;
      render();
    });
  }

  if (poke) {
    el.querySelector('.slot__poke-clear').addEventListener('click', e => {
      e.stopPropagation();
      delete assignedPokemon[id];
      render();
    });
  }

  el.addEventListener('mouseenter', () => {
    if (selected && state === 'ready') showHoverPreview(el, slot, selected);
  });
  el.addEventListener('mouseleave', () => hideHoverPreview());

  el.addEventListener('click', () => {
    hideHoverPreview();
    if (!selected) {
      if (assignedPokemon[id]) {
        openSetModal(slot);
      } else {
        openPanel(slot, assignments[id] ?? null);
      }
      return;
    }

    if (state === 'blocked') {
      const reason = compat[String(id)]?.[selected.name]?.reason ?? 'Incompatible slot';
      showBannerError(reason);
      el.classList.add('shake');
      el.addEventListener('animationend', () => el.classList.remove('shake'), { once: true });
      return;
    }

    if (state === 'locked') {
      el.classList.add('shake');
      el.addEventListener('animationend', () => el.classList.remove('shake'), { once: true });
      return;
    }

    assignments[id] = selected;
    selected = null;
    render();
  });

  return el;
}

// ── Rarity ────────────────────────────────────────────────────────────────────
function buildRarity(r) {
  const used  = Object.values(assignments).some(a => a?.name === r.name);
  const isSel = selected?.name === r.name;
  const rc    = TIER_COLOR[r.tier];

  const el = document.createElement('div');
  el.className = ['rarity', used ? 'rarity--used' : '', isSel ? 'rarity--sel' : ''].filter(Boolean).join(' ');
  el.style.setProperty('--rc', rc);

  el.innerHTML = `
    <div class="rarity__icon">${r.icon}</div>
    <div class="rarity__info">
      <div class="rarity__name">${r.name}</div>
      <div class="rarity__desc">${r.description}</div>
      <div class="rarity__hint">${used ? 'Assigned ✓' : isSel ? 'Pick a slot →' : 'Select'}</div>
    </div>`;

  if (!used) el.addEventListener('click', () => {
    selected = isSel ? null : r;
    render();
  });

  return el;
}

// ── Banner ────────────────────────────────────────────────────────────────────
function renderBanner() {
  if (!slots.length) { $banner.classList.remove('show'); return; }

  const allDone = rarities.length &&
    rarities.every(r => Object.values(assignments).some(a => a?.name === r.name));

  if (allDone) {
    $banner.className = 'banner show';
    $bannerT.innerHTML = 'All rarities assigned — good luck with your run.';
  } else if (selected) {
    $banner.className = 'banner show';
    const validCount = slots.filter(s => compat[String(s.id)]?.[selected.name]?.valid).length;
    $bannerT.innerHTML =
      `<b>${selected.icon} ${selected.name}</b> selected — `+
      `${validCount} slot${validCount !== 1 ? 's' : ''} can use this. Click one to assign.`;
  } else {
    $banner.className = 'banner show';
    $bannerT.innerHTML = 'Select a rarity, then click a compatible slot to assign it.';
  }
}

function showBannerError(msg) {
  $banner.className = 'banner show banner--error';
  $bannerT.innerHTML = `<b>Can't assign:</b> ${msg}`;
  setTimeout(() => renderBanner(), 3000);
}

// ── Move autocomplete ─────────────────────────────────────────────────────────
// _movesCache is either a dict {name: {type,power,pp}} (detailed) or null
let _movesCache = null;

async function getMovesCache() {
  if (_movesCache) return _movesCache;
  try {
    _movesCache = await fetch('/api/moves').then(r => r.json());
  } catch {
    _movesCache = {};
  }
  return _movesCache;
}

function moveDdItemEl(name, detail) {
  const row = document.createElement('div');
  row.className = 'move-dd-item';

  if (detail) {
    const tc = TYPE_COLOR[detail.type] ?? '#71717a';
    const badge = document.createElement('span');
    badge.className = 'move-type-badge';
    badge.style.setProperty('--tc', tc);
    badge.textContent = detail.type;

    const nameEl = document.createElement('span');
    nameEl.className = 'move-dd-name';
    nameEl.textContent = name;

    const stats = document.createElement('span');
    stats.className = 'move-dd-stats';
    const pwr = detail.power != null ? detail.power : '—';
    stats.textContent = `${pwr} · ${detail.pp}pp`;

    row.appendChild(badge);
    row.appendChild(nameEl);
    row.appendChild(stats);
  } else {
    row.textContent = name;
  }
  return row;
}

function getMoveDetail(name) {
  if (!name || !_movesCache || Array.isArray(_movesCache)) return null;
  return _movesCache[name] ?? null;
}

function updateMoveDetailLine(detailEl, moveName) {
  const detail = getMoveDetail(moveName);
  if (!detail) { detailEl.style.display = 'none'; return; }
  const tc = TYPE_COLOR[detail.type] ?? '#71717a';
  const pwr = detail.power != null ? detail.power : '—';
  detailEl.innerHTML = `<span class="move-type-badge" style="--tc:${tc}">${detail.type}</span>
    <span class="move-detail-pow">${pwr}</span>
    <span class="move-detail-pp">${detail.pp}pp</span>`;
  detailEl.style.display = 'flex';
}

function buildMoveInput(placeholder, initialValue, onChange) {
  const outer = document.createElement('div');
  outer.className = 'move-input-outer';

  const wrap = document.createElement('div');
  wrap.className = 'move-input-wrap';

  const inp = document.createElement('input');
  inp.className = 'set-input';
  inp.type = 'text';
  inp.placeholder = placeholder;
  inp.value = initialValue;
  inp.autocomplete = 'off';

  const dd = document.createElement('div');
  dd.className = 'move-dropdown';

  const detailLine = document.createElement('div');
  detailLine.className = 'move-detail-line';
  detailLine.style.display = 'none';
  updateMoveDetailLine(detailLine, initialValue);

  let suggestions = [];
  let hlIndex = -1;

  function closeDd() {
    dd.innerHTML = '';
    dd.classList.remove('show');
    hlIndex = -1;
    suggestions = [];
  }

  function renderDd(names) {
    suggestions = names;
    hlIndex = -1;
    if (!names.length) { closeDd(); return; }
    dd.innerHTML = '';
    names.forEach(name => {
      const detail = typeof _movesCache === 'object' && !Array.isArray(_movesCache)
        ? _movesCache[name] : null;
      const row = moveDdItemEl(name, detail);
      row.addEventListener('mousedown', e => {
        e.preventDefault();
        inp.value = name;
        onChange(name);
        updateMoveDetailLine(detailLine, name);
        closeDd();
      });
      dd.appendChild(row);
    });
    dd.classList.add('show');
  }

  function setHighlight(idx) {
    hlIndex = idx;
    dd.querySelectorAll('.move-dd-item').forEach((row, i) =>
      row.classList.toggle('highlighted', i === hlIndex));
    if (hlIndex >= 0) dd.querySelectorAll('.move-dd-item')[hlIndex]?.scrollIntoView({ block: 'nearest' });
  }

  inp.addEventListener('input', async () => {
    onChange(inp.value);
    const q = inp.value.trim().toLowerCase();
    if (q.length < 2) { closeDd(); return; }
    const cache = await getMovesCache();
    const names = Array.isArray(cache) ? cache : Object.keys(cache);
    const starts   = names.filter(m => m.toLowerCase().startsWith(q));
    const contains = names.filter(m => !m.toLowerCase().startsWith(q) && m.toLowerCase().includes(q));
    renderDd([...starts, ...contains].slice(0, 9));
  });

  inp.addEventListener('keydown', e => {
    if (!dd.classList.contains('show')) return;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setHighlight(Math.min(hlIndex + 1, suggestions.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setHighlight(Math.max(hlIndex - 1, -1));
    } else if (e.key === 'Enter' && hlIndex >= 0) {
      e.preventDefault();
      inp.value = suggestions[hlIndex];
      onChange(inp.value);
      updateMoveDetailLine(detailLine, inp.value);
      closeDd();
    } else if (e.key === 'Escape') {
      closeDd();
    }
  });

  inp.addEventListener('blur', () => {
    setTimeout(closeDd, 150);
    updateMoveDetailLine(detailLine, inp.value);
  });

  wrap.appendChild(inp);
  wrap.appendChild(dd);
  outer.appendChild(wrap);
  outer.appendChild(detailLine);
  return { wrap: outer, inp };
}

// ── Set helpers ───────────────────────────────────────────────────────────────
function makeField(labelText, value, onChange, isNature) {
  const wrap = document.createElement('div');
  wrap.className = 'set-field';
  const lbl = document.createElement('label');
  lbl.textContent = labelText;
  const inp = document.createElement('input');
  inp.className = 'set-input';
  inp.type = 'text';
  inp.value = value;
  inp.placeholder = labelText;
  if (isNature) inp.setAttribute('list', 'natures-list');
  inp.addEventListener('input', () => onChange(inp.value));
  wrap.appendChild(lbl);
  wrap.appendChild(inp);
  return wrap;
}

function buildStatRow(label, statObj, min, max) {
  const wrap = document.createElement('div');
  const lbl  = document.createElement('div');
  lbl.className = 'set-section-label';
  lbl.textContent = label;
  const grid = document.createElement('div');
  grid.className = 'stat-grid';
  for (const stat of STATS) {
    const cell = document.createElement('div');
    cell.className = 'stat-field';
    const sl = document.createElement('label');
    sl.textContent = STAT_LABELS[stat];
    const inp = document.createElement('input');
    inp.className = 'stat-input';
    inp.type = 'number';
    inp.min = min; inp.max = max;
    inp.value = statObj[stat];
    inp.addEventListener('input', () => { statObj[stat] = parseInt(inp.value) || 0; });
    cell.appendChild(sl);
    cell.appendChild(inp);
    grid.appendChild(cell);
  }
  wrap.appendChild(lbl);
  wrap.appendChild(grid);
  return wrap;
}

function applySmogonSet(slotId, s) {
  const set = initSet(slotId);
  const first = v => Array.isArray(v) ? v[0] : (v || '');
  set.ability = first(s.ability);
  set.nature  = first(s.nature);
  set.item    = first(s.item);
  set.moves   = (s.moves || []).map(m => first(m)).concat(['','','','']).slice(0, 4);
  for (const stat of STATS) set.evs[stat] = (s.evs || {})[stat] ?? 0;
}

function buildSmogonDropdown(sets, slotId, onClose, onApplied) {
  const dd = document.createElement('div');
  dd.className = 'smogon-dropdown';

  for (const [tier, tierSets] of Object.entries(sets)) {
    const tierLbl = document.createElement('div');
    tierLbl.className = 'smogon-tier';
    tierLbl.textContent = tier.toUpperCase();
    dd.appendChild(tierLbl);
    for (const [setName, setData] of Object.entries(tierSets)) {
      const btn = document.createElement('button');
      btn.className = 'smogon-set-btn';
      btn.textContent = setName;
      btn.addEventListener('click', () => {
        applySmogonSet(slotId, setData);
        dd.remove();
        onClose();
        if (onApplied) onApplied();
      });
      dd.appendChild(btn);
    }
  }

  setTimeout(() => {
    document.addEventListener('click', function outside(e) {
      if (!dd.contains(e.target)) { dd.remove(); onClose(); document.removeEventListener('click', outside); }
    });
  }, 0);

  return dd;
}

// ── Ability field (Pokémon-specific dropdown) ─────────────────────────────────
function buildAbilityField(abilities, currentValue, onChange) {
  const wrap = document.createElement('div');
  wrap.className = 'set-field';
  const lbl = document.createElement('label');
  lbl.textContent = 'Ability';
  wrap.appendChild(lbl);

  if (abilities && abilities.length > 0) {
    const sel = document.createElement('select');
    sel.className = 'set-input ability-select';
    const blank = document.createElement('option');
    blank.value = '';
    blank.textContent = '— pick —';
    sel.appendChild(blank);
    for (const ab of abilities) {
      const opt = document.createElement('option');
      opt.value = ab;
      opt.textContent = ab;
      sel.appendChild(opt);
    }
    // Set value after all options are in DOM for reliable pre-selection
    sel.value = currentValue || '';
    sel.addEventListener('change', () => onChange(sel.value));
    wrap.appendChild(sel);
  } else {
    // Fallback to text input if abilities not in cache yet
    const inp = document.createElement('input');
    inp.className = 'set-input';
    inp.type = 'text';
    inp.value = currentValue;
    inp.placeholder = 'Ability';
    inp.addEventListener('input', () => onChange(inp.value));
    wrap.appendChild(inp);
  }

  return wrap;
}

// ── Set Modal ─────────────────────────────────────────────────────────────────
let _setModalEl = null;

function openSetModal(slot) {
  closeSetModal();

  const id   = slot.id;
  const poke = assignedPokemon[id];
  const set  = initSet(id);
  const tc   = TYPE_COLOR[slot.type];

  const overlay = document.createElement('div');
  overlay.className = 'set-modal-overlay';
  overlay.addEventListener('click', e => { if (e.target === overlay) closeSetModal(); });

  const modal = document.createElement('div');
  modal.className = 'set-modal';
  modal.style.setProperty('--modal-tc', tc);

  // ── Header ──
  const hdr = document.createElement('div');
  hdr.className = 'set-modal-header';
  hdr.innerHTML = `
    <div class="set-modal-poke">
      ${poke.sprite ? `<img src="${poke.sprite}" alt="${poke.display_name}" class="set-modal-sprite">` : ''}
      <div class="set-modal-poke-info">
        <div class="set-modal-poke-name">${poke.display_name}</div>
        <div class="set-modal-poke-meta">
          Gen ${toRoman(slot.generation)} · <span style="color:${tc}">${slot.type}</span>
          <a class="pokemondb-link" href="${pokemondbUrl(poke.name)}" target="_blank" rel="noopener"
             style="margin-left:8px" onclick="event.stopPropagation()">PokéDB ↗</a>
        </div>
      </div>
    </div>
    <button class="set-modal-close" id="set-modal-close">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
           stroke-width="2.5" stroke-linecap="round">
        <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    </button>`;
  hdr.querySelector('#set-modal-close').addEventListener('click', closeSetModal);

  // ── Body ──
  const body = document.createElement('div');
  body.className = 'set-modal-body';

  // Smogon row
  const smogonRow = document.createElement('div');
  smogonRow.className = 'smogon-row';
  const smogonBtn = document.createElement('button');
  smogonBtn.className = 'btn-smogon';
  smogonBtn.textContent = '⚡ Load from Smogon';
  const smogonStatus = document.createElement('span');
  smogonStatus.className = 'smogon-status';
  smogonRow.appendChild(smogonBtn);
  smogonRow.appendChild(smogonStatus);

  let smogonDropdown = null;
  smogonBtn.addEventListener('click', async () => {
    if (smogonDropdown) { smogonDropdown.remove(); smogonDropdown = null; return; }
    smogonBtn.disabled = true;
    smogonStatus.textContent = 'Fetching…';
    try {
      const res = await fetch(
        `/api/smogon-sets?pokemon=${encodeURIComponent(poke.display_name)}&gen=${slot.generation}`
      ).then(r => r.json());
      let sets = res.sets;
      if (!Object.keys(sets).length && String(slot.generation) !== '9') {
        const res9 = await fetch(
          `/api/smogon-sets?pokemon=${encodeURIComponent(poke.display_name)}&gen=9`
        ).then(r => r.json());
        sets = res9.sets;
        if (Object.keys(sets).length) smogonStatus.textContent = '(Gen 9 sets)';
      }
      if (!Object.keys(sets).length) {
        smogonStatus.textContent = 'No sets found';
        smogonBtn.disabled = false;
        return;
      }
      smogonStatus.textContent = '';
      smogonDropdown = buildSmogonDropdown(sets, id,
        () => { smogonDropdown = null; smogonBtn.disabled = false; },
        () => { render(); openSetModal(slot); }
      );
      smogonRow.appendChild(smogonDropdown);
    } catch(err) {
      smogonStatus.textContent = 'Failed to fetch';
      console.error(err);
    }
    smogonBtn.disabled = false;
  });

  // Ability / Nature / Item
  const topRow = document.createElement('div');
  topRow.className = 'set-fields-row';
  topRow.appendChild(buildAbilityField(poke.abilities ?? [], set.ability, v => { set.ability = v; }));
  let _evGrid = null;
  topRow.appendChild(makeField('Nature', set.nature, v => {
    set.nature = v;
    if (_evGrid) updateNatureHighlight(_evGrid, v.charAt(0).toUpperCase() + v.slice(1).toLowerCase());
  }, true));
  topRow.appendChild(makeField('Item',   set.item,   v => { set.item   = v; }));

  // Moves with autocomplete
  const movesWrap = document.createElement('div');
  const movesLbl  = document.createElement('div');
  movesLbl.className = 'set-section-label';
  movesLbl.textContent = 'Moves';
  const movesGrid = document.createElement('div');
  movesGrid.className = 'set-moves-grid';
  for (let i = 0; i < 4; i++) {
    const { wrap } = buildMoveInput(`Move ${i + 1}`, set.moves[i], v => {
      set.moves[i] = v;
      syncMovePills(id);
    });
    movesGrid.appendChild(wrap);
  }
  movesWrap.appendChild(movesLbl);
  movesWrap.appendChild(movesGrid);

  // EVs
  const evsWrap = buildStatRow('EVs', set.evs, 0, 252);
  _evGrid = evsWrap.querySelector('.stat-grid');
  updateNatureHighlight(_evGrid, set.nature);

  // Change Pokémon
  const changePoke = document.createElement('button');
  changePoke.className = 'btn-change-poke';
  changePoke.innerHTML = `
    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-width="2.5" stroke-linecap="round">
      <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
    </svg>
    Browse / Change Pokémon`;
  changePoke.addEventListener('click', () => {
    closeSetModal();
    openPanel(slot, assignments[id] ?? null);
  });

  body.appendChild(smogonRow);
  body.appendChild(topRow);
  body.appendChild(movesWrap);
  body.appendChild(evsWrap);
  body.appendChild(changePoke);

  modal.appendChild(hdr);
  modal.appendChild(body);
  overlay.appendChild(modal);
  document.body.appendChild(overlay);
  _setModalEl = overlay;

  // Kick off moves prefetch
  getMovesCache();

  // Escape key closes modal
  overlay._escHandler = e => { if (e.key === 'Escape') closeSetModal(); };
  document.addEventListener('keydown', overlay._escHandler);

  // Animate in
  requestAnimationFrame(() => overlay.classList.add('show'));
}

function closeSetModal() {
  if (!_setModalEl) return;
  const el = _setModalEl;
  _setModalEl = null;
  document.removeEventListener('keydown', el._escHandler);
  el.classList.remove('show');
  el.addEventListener('transitionend', () => el.remove(), { once: true });
}

function movePillHtml(moveName) {
  const detail = getMoveDetail(moveName);
  const tc = detail ? (TYPE_COLOR[detail.type] ?? '#71717a') : null;
  const style = tc ? ` style="--mc:${tc}"` : '';
  const power = detail?.power != null ? `<span class="move-pill-power">${detail.power}</span>` : '';
  return `<span class="slot__move-pill"${style}><span class="move-pill-name">${moveName}</span>${power}</span>`;
}

function syncMovePills(slotId) {
  const slotEl = $grid.children[slotId - 1];
  if (!slotEl) return;
  const moves = slotSets[slotId]?.moves?.filter(m => m) ?? [];
  const existing = slotEl.querySelector('.slot__moves');
  if (moves.length) {
    const html = moves.map(movePillHtml).join('');
    if (existing) existing.innerHTML = html;
    else slotEl.insertAdjacentHTML('beforeend', `<div class="slot__moves">${html}</div>`);
  } else {
    if (existing) existing.remove();
  }
}

// ── Pool Settings ─────────────────────────────────────────────────────────────
const $poolHeader  = document.getElementById('pool-header');
const $poolBody    = document.getElementById('pool-body');
const $poolSummary = document.getElementById('pool-summary');
const TIER_GROUPS  = ['gold','purple','blue','green'];

$poolHeader.addEventListener('click', () => {
  const open = $poolHeader.getAttribute('aria-expanded') === 'true';
  $poolHeader.setAttribute('aria-expanded', String(!open));
  $poolBody.hidden = open;
});

function renderPoolSettings() {
  const total    = ALL_RARITIES.length;
  const offCount = [...disabledRarities].filter(n => ALL_RARITIES.some(r => r.name === n)).length;
  $poolSummary.textContent = offCount ? `${total - offCount} / ${total} active` : `${total} active`;

  $poolBody.innerHTML = '';
  for (const tier of TIER_GROUPS) {
    const group = ALL_RARITIES.filter(r => r.tier === tier);
    if (!group.length) continue;
    const tierEl = document.createElement('div');
    tierEl.className = 'pool-tier';
    tierEl.style.setProperty('--pt-c', TIER_COLOR[tier]);
    const label = document.createElement('div');
    label.className = 'pool-tier-label';
    label.textContent = tier.charAt(0).toUpperCase() + tier.slice(1);
    tierEl.appendChild(label);
    const chips = document.createElement('div');
    chips.className = 'pool-chips';
    for (const r of group) {
      const btn = document.createElement('button');
      const off = disabledRarities.has(r.name);
      btn.className = 'pool-chip' + (off ? ' off' : '');
      btn.textContent = `${r.icon} ${r.name}`;
      btn.title = r.description;
      btn.addEventListener('click', () => {
        if (disabledRarities.has(r.name)) disabledRarities.delete(r.name);
        else disabledRarities.add(r.name);
        saveSettings();
        renderPoolSettings();
      });
      chips.appendChild(btn);
    }
    tierEl.appendChild(chips);
    $poolBody.appendChild(tierEl);
  }
}

renderPoolSettings();

// ── Hover Preview ────────────────────────────────────────────────────────────
const $hoverPreview = (() => {
  const el = document.createElement('div');
  el.className = 'hover-preview';
  document.body.appendChild(el);
  return el;
})();

const _previewCache = new Map();
let _previewHideTimer = null;

async function showHoverPreview(slotEl, slot, rarity) {
  clearTimeout(_previewHideTimer);
  const key = `${slot.type}-${slot.generation}-${rarity.name}`;
  const rc  = TIER_COLOR[rarity.tier];

  $hoverPreview.style.setProperty('--rc', rc);
  positionPreview(slotEl);
  $hoverPreview.classList.add('show');
  $hoverPreview.innerHTML = `<div class="hp-loading"><div class="hp-spinner"></div></div>`;

  let data;
  if (_previewCache.has(key)) {
    data = _previewCache.get(key);
  } else {
    try {
      const params = new URLSearchParams({ type: slot.type, gen: slot.generation, rarity: rarity.name });
      const dp = getDisabledParam();
      if (dp) params.set('disabled', dp);
      data = await fetch(`/api/pokemon-for-slot?${params}`).then(r => r.json());
      _previewCache.set(key, data);
    } catch {
      $hoverPreview.classList.remove('show');
      return;
    }
  }

  if (!$hoverPreview.classList.contains('show')) return;

  const list   = data.rarity_filtered ?? data.all ?? [];
  const shown  = list.slice(0, 8);
  const extra  = list.length - shown.length;
  const CATCH_ALL = ['Shiny', 'Z-Move', 'Signature Move', 'NFE Only'];

  $hoverPreview.innerHTML = `
    <div class="hp-header">
      <span class="hp-icon">${rarity.icon}</span>
      <span class="hp-name">${rarity.name}</span>
      <span class="hp-count">${CATCH_ALL.includes(rarity.name) ? 'all qualify' : `${list.length} option${list.length !== 1 ? 's' : ''}`}</span>
    </div>
    <div class="hp-sprites">
      ${shown.map(p => `<div class="hp-poke" title="${p.display_name}">
        ${p.sprite ? `<img src="${p.sprite}" alt="${p.display_name}" loading="lazy">` : `<div class="hp-no-sprite">?</div>`}
      </div>`).join('')}
      ${extra > 0 ? `<div class="hp-more">+${extra}</div>` : ''}
    </div>`;

  positionPreview(slotEl);
}

function positionPreview(slotEl) {
  const r     = slotEl.getBoundingClientRect();
  const pw    = 300;
  const above = r.top - 8 >= 110;
  let left = r.left + r.width / 2 - pw / 2;
  left = Math.max(8, Math.min(left, window.innerWidth - pw - 8));
  $hoverPreview.style.left  = `${left}px`;
  $hoverPreview.style.width = `${pw}px`;
  if (above) {
    $hoverPreview.style.top    = '';
    $hoverPreview.style.bottom = `${window.innerHeight - r.top + 8}px`;
    $hoverPreview.dataset.dir  = 'above';
  } else {
    $hoverPreview.style.bottom = '';
    $hoverPreview.style.top    = `${r.bottom + 8}px`;
    $hoverPreview.dataset.dir  = 'below';
  }
}

function hideHoverPreview() {
  _previewHideTimer = setTimeout(() => $hoverPreview.classList.remove('show'), 80);
}

// ── Pokémon Panel (browse only) ───────────────────────────────────────────────
const $panel     = document.getElementById('pokemon-panel');
const $backdrop  = document.getElementById('panel-backdrop');
const $panelBody = document.getElementById('panel-body');
const $slotLbl   = document.getElementById('panel-slot-label');
const $slotMeta  = document.getElementById('panel-slot-meta');
const $search    = document.getElementById('panel-search');

let panelData = { all: [], rarity_filtered: [], rarity: null };
let searchQ = '';

document.getElementById('panel-close').addEventListener('click', closePanel);
$backdrop.addEventListener('click', closePanel);
$search.addEventListener('input', () => { searchQ = $search.value.trim().toLowerCase(); renderPanel(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closePanel(); });

function openPanel(slot, assignedRarity) {
  panelSlotId = slot.id;
  $slotLbl.textContent = `Slot ${String(slot.id).padStart(2, '0')}`;
  $slotMeta.textContent = `Gen ${toRoman(slot.generation)} · ${slot.type}`;
  $panel.style.setProperty('--panel-tc', TYPE_COLOR[slot.type]);
  $panel.style.setProperty('--panel-rc', assignedRarity ? TIER_COLOR[assignedRarity.tier] : '');
  $search.value = '';
  searchQ = '';
  $panelBody.innerHTML = '<div class="panel-loading"><div class="panel-loading-spinner"></div><span>Loading…</span></div>';
  $panel.classList.add('open');
  $backdrop.classList.add('show');

  const params = new URLSearchParams({ type: slot.type, gen: slot.generation });
  if (assignedRarity) params.set('rarity', assignedRarity.name);
  const dp = getDisabledParam();
  if (dp) params.set('disabled', dp);

  fetch(`/api/pokemon-for-slot?${params}`)
    .then(r => r.json())
    .then(data => { panelData = { ...data, rarity: assignedRarity }; renderPanel(); })
    .catch(() => { $panelBody.innerHTML = '<div class="panel-empty">Failed to load Pokémon data.</div>'; });
}

function closePanel() {
  $panel.classList.remove('open');
  $backdrop.classList.remove('show');
  panelSlotId = null;
}

function pokeMatchesSearch(p) {
  return !searchQ || p.display_name.toLowerCase().includes(searchQ);
}

function buildPokeCard(p, isRarityMatch) {
  const card = document.createElement('div');
  const isSelected = assignedPokemon[panelSlotId]?.name === p.name;
  card.className = ['poke-card', isRarityMatch ? 'rarity-match' : '', isSelected ? 'poke-selected' : ''].filter(Boolean).join(' ');
  const src = isRarityMatch && panelData.rarity?.name === 'Shiny' && p.sprite_shiny ? p.sprite_shiny : p.sprite;
  card.innerHTML = `
    ${src ? `<img src="${src}" alt="${p.display_name}" loading="lazy">` : `<div class="no-sprite">?</div>`}
    <div class="poke-name">${p.display_name}</div>`;
  card.addEventListener('click', () => {
    if (panelSlotId == null) return;
    if (isSelected) { delete assignedPokemon[panelSlotId]; render(); renderPanel(); }
    else { assignedPokemon[panelSlotId] = p; render(); closePanel(); }
  });
  return card;
}

function buildGrid(list, isRaritySection) {
  const grid = document.createElement('div');
  grid.className = 'poke-grid';
  for (const p of list) grid.appendChild(buildPokeCard(p, isRaritySection));
  return grid;
}

function renderPanel() {
  const filt = list => list.filter(pokeMatchesSearch);
  const all  = filt(panelData.all  || []);
  const rar  = filt(panelData.rarity_filtered || []);
  $panelBody.innerHTML = '';

  if (panelData.cache_missing) {
    const div = document.createElement('div');
    div.className = 'panel-no-cache';
    div.innerHTML = `No Pokémon cache found.<br>Run <code>python build_cache.py</code> once to build it (~60s), then restart the server.`;
    $panelBody.appendChild(div);
    return;
  }

  if (panelData.rarity && rar.length) {
    const lbl = document.createElement('div');
    lbl.className = 'panel-section-label rarity-label';
    lbl.textContent = `${panelData.rarity.icon} ${panelData.rarity.name} options (${rar.length})`;
    $panelBody.appendChild(lbl);
    $panelBody.appendChild(buildGrid(rar, true));
    const restIds = new Set(rar.map(p => p.name));
    const rest = all.filter(p => !restIds.has(p.name));
    if (rest.length) {
      $panelBody.appendChild(Object.assign(document.createElement('div'), { className: 'panel-divider' }));
      const lbl2 = document.createElement('div');
      lbl2.className = 'panel-section-label';
      lbl2.textContent = `Other options (${rest.length})`;
      $panelBody.appendChild(lbl2);
      $panelBody.appendChild(buildGrid(rest, false));
    }
  } else {
    const lbl = document.createElement('div');
    lbl.className = 'panel-section-label';
    lbl.textContent = `All options (${all.length})`;
    $panelBody.appendChild(lbl);
    if (all.length) {
      $panelBody.appendChild(buildGrid(all, false));
    } else {
      const empty = document.createElement('div');
      empty.className = 'panel-empty';
      empty.textContent = searchQ ? 'No Pokémon match your search.' : 'No Pokémon found for this slot.';
      $panelBody.appendChild(empty);
    }
  }
}

// ── Util ──────────────────────────────────────────────────────────────────────
function toRoman(n) {
  return ['','I','II','III','IV','V','VI','VII','VIII','IX'][n] ?? n;
}

render();
