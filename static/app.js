const state = window.APP_STATE || {};

// Screen Navigation
const startScreen = document.getElementById('start-screen');
const gameScreen = document.getElementById('game-screen');
const startImageBtn = document.getElementById('start-image-btn');
const backBtn = document.getElementById('back-btn');
const heroBadge = document.getElementById('hero-badge');
const heroTitle = document.getElementById('hero-title');
const heroSubtitle = document.getElementById('hero-subtitle');
const heroLead = document.getElementById('hero-lead');
const missionLabel = document.getElementById('mission-label');
const missionValue = document.getElementById('mission-value');
const metricLabel = document.getElementById('metric-label');
const metricValue = document.getElementById('metric-value');
const goalLabel = document.getElementById('goal-label');
const goalValue = document.getElementById('goal-value');
const controlsTitle = document.getElementById('controls-title');
const resultsTitle = document.getElementById('results-title');
const availableTitle = document.getElementById('available-title');
const selectedTitle = document.getElementById('selected-title');
const modeHeroImage = document.getElementById('mode-hero-image');
const mutationField = document.getElementById('mutation-field');
const antSettings = document.getElementById('ant-settings');
const antEvaporationInput = document.getElementById('ant-evaporation');
const antEvaporationValue = document.getElementById('ant-evaporation-value');
const antPheromoneInput = document.getElementById('ant-pheromone');
const antPheromoneValue = document.getElementById('ant-pheromone-value');
const availableItems = document.getElementById('available-items');
const leaderboardRoot = document.getElementById('leaderboard-root');
const leaderboardKnapsack = document.getElementById('leaderboard-knapsack');
const leaderboardAnts = document.getElementById('leaderboard-ants');
const historyModeFilter = document.getElementById('history-mode-filter');
const historyPlayerFilter = document.getElementById('history-player-filter');
const historyClearFilter = document.getElementById('history-clear-filter');
const antMapCanvas = document.getElementById('ant-map-canvas');
const antMapCtx = antMapCanvas ? antMapCanvas.getContext('2d') : null;
const antMapLegend = document.getElementById('ant-map-legend');
const birdMapCanvas = document.getElementById('bird-map-canvas');
const birdMapCtx = birdMapCanvas ? birdMapCanvas.getContext('2d') : null;
const birdSettings = document.getElementById('bird-settings');
const birdSocialInput = document.getElementById('bird-social');
const birdSocialValue = document.getElementById('bird-social-value');
const birdCognitiveInput = document.getElementById('bird-cognitive');
const birdCognitiveValue = document.getElementById('bird-cognitive-value');
const birdInertiaInput = document.getElementById('bird-inertia');
const birdInertiaValue = document.getElementById('bird-inertia-value');
const birdMutationInput = document.getElementById('bird-mutation');
const birdMutationValue = document.getElementById('bird-mutation-value');
const leaderboardBirds = document.getElementById('leaderboard-birds');

function goToGame() {
  if (!startScreen || !gameScreen) {
    return;
  }
  startScreen.classList.remove('active');
  gameScreen.classList.add('active');
  applyMode(activeMode);
}

function goToStart() {
  if (!startScreen || !gameScreen) {
    window.location.href = '/inicio';
    return;
  }
  gameScreen.classList.remove('active');
  startScreen.classList.add('active');
}

if (startImageBtn) {
  startImageBtn.addEventListener('click', goToGame);
}
backBtn?.addEventListener('click', goToStart);

// Abas da tela inicial
const tabButtons = document.querySelectorAll('.start-tab-btn');
const tabContents = document.querySelectorAll('.start-tab-content');
const modeCards = document.querySelectorAll('.mode-card');
let activeMode = window.PAGE_MODE || 'knapsack';

const CHARLES_NEXT_STEPS = [
  'Definir indivíduos e atributos de sobrevivência',
  'Criar regras de variação e adaptação',
  'Implementar seleção natural e reprodução',
  'Integrar placar, histórico e feedback visual',
];

const MODE_MEDIA = {
  knapsack: {
    image: 'mochila.png',
    alt: 'Problema da Mochila',
  },
  darwin: {
    image: 'charles.png',
    alt: 'Charles Darwin: Evolução Natural',
  },
  ants: {
    image: 'formigas.png',
    alt: 'Problema das Formigas',
  },
  birds: {
    image: 'passaros.png',
    alt: 'Bando de Pássaros: Voo Sincronizado',
  },
};

const KNAPSACK_COPY = {
  badge: 'Modo 01 · Laboratório Evolutivo',
  title: 'Problema da Mochila',
  subtitle: 'Seleção de carga otimizada',
  lead: 'Cadastre o jogador, ajuste a heurística e tente evoluir a melhor seleção de itens para a mochila.',
  missionLabel: 'Missão',
  missionValue: 'Escolher a melhor carga',
  metricLabel: 'Capacidade',
  goalLabel: 'Itens',
  controlsTitle: 'Parâmetros do AG',
  resultsTitle: 'Resultado',
  availableTitle: 'Itens disponíveis',
  selectedTitle: 'Itens escolhidos',
  runText: 'Iniciar heurística AG',
  emptyText: 'Execute o AG para ver o melhor cromossomo.',
};

const DARWIN_COPY = {
  badge: 'Modo 02 · Em construção',
  title: 'Charles Darwin: Evolução Natural',
  subtitle: 'Próximos passos do jogo',
  lead: 'Este modo entra agora como um espaço de planejamento para a futura mecânica de seleção natural.',
  missionLabel: 'Missão',
  missionValue: 'Evoluir a próxima fase',
  metricLabel: 'Etapas',
  goalLabel: 'Objetivo',
  controlsTitle: 'Próximos passos',
  resultsTitle: 'Backlog',
  availableTitle: 'Itens de desenvolvimento',
  selectedTitle: 'Status atual',
  runText: 'Em breve',
  emptyText: 'O jogo de Charles Darwin será o próximo módulo a ser implementado.',
};

const ANTS_COPY = {
  badge: 'Modo 03 · Colônia em Expansão',
  title: 'Problema das Formigas',
  subtitle: 'A trilha da colônia',
  lead: 'Direcione a busca da colônia de formigas para encontrar a rota mais curta entre pontos estratégicos.',
  missionLabel: 'Missão',
  missionValue: 'Encontrar a menor trilha',
  metricLabel: 'Cidades',
  goalLabel: 'Objetivo',
  controlsTitle: 'Parâmetros da Colônia',
  resultsTitle: 'Resultado da Colônia',
  availableTitle: 'Cidades disponíveis',
  selectedTitle: 'Rota encontrada',
  runText: 'Explorar colônia',
  emptyText: 'Execute a colônia para ver a melhor rota.',
};

const BIRDS_COPY = {
  badge: 'Modo 04 · Voo Sincronizado',
  title: 'Bando de Pássaros',
  subtitle: 'Otimização por Enxame de Partículas',
  lead: 'Guie a revoada para encontrar a melhor corrente térmica. Ajuste o instinto coletivo e observe como o bando converge para o pico de altitude.',
  missionLabel: 'Missão',
  missionValue: 'Encontrar a melhor térmica',
  metricLabel: 'Térmicas',
  goalLabel: 'Altitude máx.',
  controlsTitle: 'Parâmetros da Revoada',
  resultsTitle: 'Resultado da Revoada',
  availableTitle: 'Térmicas disponíveis',
  selectedTitle: 'Ranking das térmicas',
  runText: 'Lançar revoada',
  emptyText: 'Lance a revoada para ver a melhor corrente térmica.',
};

const DARWIN_ITEMS = [
  { name: 'Indivíduos', weight: '01', value: 'Base de atributos' },
  { name: 'Seleção', weight: '02', value: 'Sobrevivência do mais apto' },
  { name: 'Mutação', weight: '03', value: 'Variação genética' },
  { name: 'Reprodução', weight: '04', value: 'Ciclo evolutivo' },
];

function applyMode(mode) {
  const copy = mode === 'ants' ? ANTS_COPY : mode === 'darwin' ? DARWIN_COPY : mode === 'birds' ? BIRDS_COPY : KNAPSACK_COPY;
  document.body.classList.toggle('mode-ants', mode === 'ants');
  document.body.classList.toggle('mode-birds', mode === 'birds');

  mutationField?.classList.toggle('hidden', mode !== 'knapsack');
  antSettings?.classList.toggle('hidden', mode !== 'ants');
  birdSettings?.classList.toggle('hidden', mode !== 'birds');

  if (chart) chart.classList.toggle('hidden', mode === 'ants' || mode === 'darwin' || mode === 'birds');
  if (antMapCanvas) antMapCanvas.classList.toggle('hidden', mode !== 'ants');
  antMapLegend?.classList.toggle('hidden', mode !== 'ants');
  if (birdMapCanvas) birdMapCanvas.classList.toggle('hidden', mode !== 'birds');

  if (modeHeroImage && MODE_MEDIA[mode]) {
    modeHeroImage.src = `/assets/${MODE_MEDIA[mode].image}`;
    modeHeroImage.alt = MODE_MEDIA[mode].alt;
  }

  if (heroBadge) heroBadge.textContent = copy.badge;
  if (heroTitle) heroTitle.textContent = copy.title;
  if (heroSubtitle) heroSubtitle.textContent = copy.subtitle;
  if (heroLead) heroLead.textContent = copy.lead;
  if (missionLabel) missionLabel.textContent = copy.missionLabel;
  if (missionValue) missionValue.textContent = copy.missionValue;
  if (metricLabel) metricLabel.textContent = copy.metricLabel;
  if (metricValue) {
    if (mode === 'ants') metricValue.textContent = (state.antNodes || []).length;
    else if (mode === 'birds') metricValue.textContent = (state.thermals || []).length;
    else if (mode === 'darwin') metricValue.textContent = DARWIN_ITEMS.length;
    else metricValue.textContent = state.capacity;
  }
  if (goalLabel) goalLabel.textContent = copy.goalLabel;
  if (goalValue) {
    if (mode === 'ants') goalValue.textContent = (state.antNodes || []).length;
    else if (mode === 'birds') goalValue.textContent = Math.max(...(state.thermals || [{ height: 0 }]).map(t => t.height));
    else if (mode === 'darwin') goalValue.textContent = 'Seleção Natural';
    else goalValue.textContent = (state.items || []).length;
  }
  if (controlsTitle) controlsTitle.textContent = copy.controlsTitle;
  if (resultsTitle) resultsTitle.textContent = copy.resultsTitle;
  if (availableTitle) availableTitle.textContent = copy.availableTitle;
  if (selectedTitle) selectedTitle.textContent = copy.selectedTitle;
  if (runBtn) {
    runBtn.textContent = copy.runText;
    runBtn.disabled = mode === 'darwin';
  }
  if (registerBtn) registerBtn.disabled = mode === 'darwin';
  if (summary) {
    if (mode === 'darwin') {
      summary.classList.remove('empty-state');
      summary.innerHTML = `
        O modo Charles Darwin está em planejamento.<br>
        A próxima entrega vai transformar seleção natural em mecânica jogável.
      `;
    } else {
      summary.classList.add('empty-state');
      summary.textContent = copy.emptyText;
    }
  }
  if (antEvaporationInput) antEvaporationInput.value = antEvaporationInput.value || `${Number(state.defaultEvaporation || 0.25)}`;
  if (antPheromoneInput) antPheromoneInput.value = antPheromoneInput.value || `${Number(state.defaultPheromone || 1.2)}`;
  if (antEvaporationValue) antEvaporationValue.textContent = Number(antEvaporationInput?.value || state.defaultEvaporation || 0.25).toFixed(2);
  if (antPheromoneValue) antPheromoneValue.textContent = Number(antPheromoneInput?.value || state.defaultPheromone || 1.2).toFixed(1);
  if (birdSocialInput) birdSocialInput.value = birdSocialInput.value || `${Number(state.defaultSocialWeight || 0.7)}`;
  if (birdCognitiveInput) birdCognitiveInput.value = birdCognitiveInput.value || `${Number(state.defaultCognitiveWeight || 0.7)}`;
  if (birdInertiaInput) birdInertiaInput.value = birdInertiaInput.value || `${Number(state.defaultInertia || 0.72)}`;
  if (birdMutationInput) birdMutationInput.value = birdMutationInput.value || `${Number(state.defaultFlightMutation || 0.15)}`;
  if (birdSocialValue) birdSocialValue.textContent = Number(birdSocialInput?.value || 0.7).toFixed(2);
  if (birdCognitiveValue) birdCognitiveValue.textContent = Number(birdCognitiveInput?.value || 0.7).toFixed(2);
  if (birdInertiaValue) birdInertiaValue.textContent = Number(birdInertiaInput?.value || 0.72).toFixed(2);
  if (birdMutationValue) birdMutationValue.textContent = Number(birdMutationInput?.value || 0.15).toFixed(2);

  renderAvailableData(mode);
  if (mode === 'ants') drawAntMap([]);
  else if (mode === 'birds') drawBirdFlock(null);
  else if (mode === 'darwin') {
    if (selectedItems) {
      selectedItems.innerHTML = '<div class="empty-state">Jogo ainda não implementado. Esta tela marca os próximos passos.</div>';
    }
  } else drawChart([], mode);
}

tabButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    const tabName = btn.getAttribute('data-tab');
    
    // Remove classe active de todos os botões e conteúdos
    tabButtons.forEach(b => b.classList.remove('active'));
    tabContents.forEach(c => c.classList.remove('active'));
    
    // Adiciona classe active ao botão e conteúdo clicados
    btn.classList.add('active');
    document.getElementById(`${tabName}-content`)?.classList.add('active');
  });
});

function updateModeSections(mode) {
  document.querySelectorAll('.mode-section').forEach(section => {
    section.classList.toggle('hidden', section.getAttribute('data-mode') !== mode);
  });
}

modeCards.forEach((card) => {
  card.addEventListener('click', (event) => {
    if (event.target.closest('a')) return;

    const mode = card.getAttribute('data-mode') || 'knapsack';
    activeMode = mode;

    modeCards.forEach((item) => item.classList.toggle('active', item === card));

    tabButtons.forEach((button) => button.classList.remove('active'));
    tabContents.forEach((content) => content.classList.remove('active'));
    document.querySelector('.start-tab-btn[data-tab="about"]')?.classList.add('active');
    document.getElementById('about-content')?.classList.add('active');

    updateModeSections(mode);
  });
});

updateModeSections('knapsack');

// Game Elements
const nameInput = document.getElementById('player-name');
const registerBtn = document.getElementById('register-btn');
const runBtn = document.getElementById('run-btn');
const soundBtn = document.getElementById('sound-btn');
const populationInput = document.getElementById('population-size');
const generationsInput = document.getElementById('generations');
const mutationInput = document.getElementById('mutation-rate');
const mutationValue = document.getElementById('mutation-value');
const selectionInput = document.getElementById('selection-model');
const strategyHint = document.getElementById('strategy-hint');
const scoreBreakdown = document.getElementById('score-breakdown');
const progressWrap = document.getElementById('progress-wrap');
const progressBar = document.getElementById('progress-bar');
const summary = document.getElementById('summary');
const selectedItems = document.getElementById('selected-items');
const chart = document.getElementById('fitness-chart');
const chartCtx = chart ? chart.getContext('2d') : null;

let soundEnabled = false;
let activePlayer = localStorage.getItem('player_name') || '';
let animationTimer = null;

// Se estiver numa página de jogo sem jogador cadastrado, redireciona para registro
if (!activePlayer && window.PAGE_MODE) {
  window.location.href = '/';
}

// Exibe o nome do jogador no painel lateral
const playerDisplay = document.getElementById('player-display');
if (playerDisplay && activePlayer) {
  playerDisplay.innerHTML =
    `<div class="player-info-row">` +
    `<span class="player-info-label">Jogador</span>` +
    `<strong class="player-info-name">${activePlayer}</strong>` +
    `<a href="/" class="player-info-change">Trocar</a>` +
    `</div>`;
}
let audioContext = null;
let historyRows = [];

applyMode(activeMode);

mutationValue.textContent = Number(mutationInput.value).toFixed(2);

mutationInput.addEventListener('input', () => {
  mutationValue.textContent = Number(mutationInput.value).toFixed(2);
});

antEvaporationInput?.addEventListener('input', () => {
  antEvaporationValue.textContent = Number(antEvaporationInput.value).toFixed(2);
});

antPheromoneInput?.addEventListener('input', () => {
  antPheromoneValue.textContent = Number(antPheromoneInput.value).toFixed(1);
});

birdSocialInput?.addEventListener('input', () => {
  if (birdSocialValue) birdSocialValue.textContent = Number(birdSocialInput.value).toFixed(2);
});

birdCognitiveInput?.addEventListener('input', () => {
  if (birdCognitiveValue) birdCognitiveValue.textContent = Number(birdCognitiveInput.value).toFixed(2);
});

birdInertiaInput?.addEventListener('input', () => {
  if (birdInertiaValue) birdInertiaValue.textContent = Number(birdInertiaInput.value).toFixed(2);
});

birdMutationInput?.addEventListener('input', () => {
  if (birdMutationValue) birdMutationValue.textContent = Number(birdMutationInput.value).toFixed(2);
});

const STRATEGY_HINTS_KNAPSACK = {
  roleta:  'Seleção proporcional ao fitness — cromossomos melhores têm mais chance, mas qualquer um pode ser escolhido.',
  torneio: 'Seleciona o melhor entre k candidatos aleatórios — pressão seletiva alta e controlada.',
  ranking: 'Seleção por posição no ranking — evita dominância de superindivíduos e mantém diversidade.',
};

const STRATEGY_HINTS_BIRDS = {
  roleta:  'Todos os pássaros seguem a melhor posição global do bando (gbest). Converge rápido.',
  torneio: 'Cada pássaro segue o melhor entre 3 vizinhos (anel lbest). Mais diversidade, exploração ampla.',
  ranking: 'Inércia adaptativa: w decresce ao longo do voo, balanceando exploração e convergência.',
};

const STRATEGY_HINTS_ANTS = {
  roleta:  'α=1.0, β=3.0 — peso equilibrado entre trilha de feromônio e distância dos nós.',
  torneio: 'α=1.25, β=3.5 — maior peso na distância, tende a encontrar rotas mais curtas.',
  ranking: 'α=1.4, β=4.0 — maximiza influência da visibilidade, convergência mais agressiva.',
};

function updateStrategyHint() {
  if (!strategyHint || !selectionInput) return;
  const key = selectionInput.value.toLowerCase();
  const hints = activeMode === 'birds' ? STRATEGY_HINTS_BIRDS
              : activeMode === 'ants'  ? STRATEGY_HINTS_ANTS
              : STRATEGY_HINTS_KNAPSACK;
  strategyHint.textContent = hints[key] || '';
}

selectionInput?.addEventListener('change', updateStrategyHint);
updateStrategyHint();


if (runBtn) {
  runBtn.addEventListener('click', async () => {
    const name = (nameInput ? nameInput.value.trim() : '') || activePlayer;
    if (!name) {
      window.location.href = '/';
      return;
    }
    activePlayer = name;
    setRunning(true);
    if (soundEnabled) {
      playTone(220, 0.08, 'sine');
      setTimeout(() => playTone(330, 0.08, 'sine'), 120);
      setTimeout(() => playTone(440, 0.09, 'triangle'), 240);
    }

    try {
      const requestBody = activeMode === 'ants'
        ? {
            name,
            mode: activeMode,
            population_size: Number(populationInput.value),
            generations: Number(generationsInput.value),
            evaporation_rate: Number(antEvaporationInput?.value || state.defaultEvaporation || 0.25),
            pheromone_intensity: Number(antPheromoneInput?.value || state.defaultPheromone || 1.2),
            selection_model: selectionInput.value,
          }
        : activeMode === 'birds'
        ? {
            name,
            mode: activeMode,
            population_size: Number(populationInput.value),
            generations: Number(generationsInput.value),
            social_weight: Number(birdSocialInput?.value || state.defaultSocialWeight || 0.7),
            cognitive_weight: Number(birdCognitiveInput?.value || state.defaultCognitiveWeight || 0.7),
            inertia_weight: Number(birdInertiaInput?.value || state.defaultInertia || 0.72),
            flight_mutation: Number(birdMutationInput?.value || state.defaultFlightMutation || 0.15),
            selection_model: selectionInput.value,
          }
        : {
            name,
            mode: activeMode,
            population_size: Number(populationInput.value),
            generations: Number(generationsInput.value),
            mutation_rate: Number(mutationInput.value),
            selection_model: selectionInput.value,
          };

      const response = await fetchJson('/api/run', {
        method: 'POST',
        body: requestBody,
      });
      renderResult(response.result);
      await loadHistory();
      if (soundEnabled) {
        playTone(660, 0.08, 'triangle');
        setTimeout(() => playTone(880, 0.11, 'triangle'), 120);
      }
    } catch (error) {
      alert(error.message);
    } finally {
      setRunning(false);
    }
  });
}

if (soundBtn) {
  soundBtn.addEventListener('click', async () => {
    soundEnabled = !soundEnabled;
    soundBtn.textContent = soundEnabled ? 'Som ativado' : 'Ativar som';
    if (soundEnabled) {
      ensureAudio();
      playTone(523, 0.09, 'sine');
    }
  });
}

function setRunning(running) {
  document.body.classList.toggle('run-anim', running);
  progressWrap.classList.toggle('hidden', !running);
  runBtn.disabled = running;
  if (registerBtn) registerBtn.disabled = running;
  if (running) {
    let progress = 0;
    progressBar.style.width = '0%';
    clearInterval(animationTimer);
    animationTimer = setInterval(() => {
      progress = Math.min(96, progress + 4 + Math.random() * 6);
      progressBar.style.width = `${progress}%`;
    }, 120);
  } else {
    clearInterval(animationTimer);
    progressBar.style.width = '100%';
    setTimeout(() => {
      progressWrap.classList.add('hidden');
      progressBar.style.width = '0%';
    }, 300);
  }
}

function renderResult(result) {
  summary?.classList.remove('empty-state');

  if (result.mode === 'darwin') {
    summary.innerHTML = 'Charles Darwin está em desenvolvimento. Esta tela será o próximo módulo do jogo.';
    selectedItems.innerHTML = '<div class="empty-state">Próximos passos em construção.</div>';
    return;
  }

  if (result.mode === 'birds') {
    summary.innerHTML = [
      `Melhor térmica: <strong>${result.route_text}</strong>`,
      `Altitude (fitness): <strong>${result.fitness}</strong>`,
      `Qualidade: <strong>${result.quality_pct ?? 0}%</strong>`,
      `Score: <strong>${result.score}</strong>`,
      `Convergiu em: <strong>${result.convergence_iter > 0 ? `iter ${result.convergence_iter}` : 'não convergiu'}</strong>`,
      `Tempo: <strong>${result.elapsed_ms} ms</strong>`,
      `Custo: <strong>${result.processing_cost}</strong>`,
      `Inércia (w): <strong>${Number(result.inertia_weight || 0).toFixed(2)}</strong>`,
      `Instinto coletivo (c₂): <strong>${Number(result.social_weight || 0).toFixed(2)}</strong>`,
      `Memória individual (c₁): <strong>${Number(result.cognitive_weight || 0).toFixed(2)}</strong>`,
      `Estratégia: <strong>${result.selection_model}</strong>`,
    ].join('<br>');

    const rankingLegend = document.getElementById('ranking-legend');
    if (!result.selected_items || result.selected_items.length === 0) {
      if (selectedItems) selectedItems.textContent = 'Nenhuma térmica analisada.';
      if (rankingLegend) rankingLegend.classList.add('hidden');
    } else {
      if (rankingLegend) rankingLegend.classList.remove('hidden');
      const maxAlt = Math.max(...result.selected_items.map(i => i.value));
      if (selectedItems) {
        const medals = ['', ''];
        selectedItems.innerHTML = result.selected_items.map((item, idx) => {
          const pct = Math.round((item.value / maxAlt) * 100);
          const isTop = idx === 0;
          return `
            <div class="table-row ranking-thermal-card ${isTop ? 'ranking-best' : ''}">
              <div class="rk-pos-name">
                <span class="rk-pos">${idx + 1}</span>
                <span class="rk-name">${item.name}</span>
                ${isTop ? '<span class="rk-best-badge">Melhor</span>' : ''}
              </div>
              <div class="rk-bar-row">
                <div class="rk-bar-track">
                  <div class="rk-bar-fill" style="width:${pct}%"></div>
                </div>
                <span class="rk-alt">${item.value}m</span>
              </div>
            </div>`;
        }).join('');
      }
    }

    // Score breakdown visual
    if (scoreBreakdown) {
      scoreBreakdown.classList.remove('hidden');
      const maxAltitude = Math.max(...(state.thermals || [{ height: 100 }]).map(t => t.height));
      const altPct = Math.min(100, Math.round((result.fitness / maxAltitude) * 100));
      const qualPct = result.quality_pct ?? 0;
      const convPct = result.convergence_iter > 0
        ? Math.max(0, Math.round(100 - (result.convergence_iter / (result.generations || 1)) * 100))
        : 10;

      const altBar = document.getElementById('bd-altitude-bar');
      const qualBar = document.getElementById('bd-quality-bar');
      const convBar = document.getElementById('bd-conv-bar');
      if (altBar)  { setTimeout(() => altBar.style.width  = `${altPct}%`,  80); }
      if (qualBar) { setTimeout(() => qualBar.style.width = `${qualPct}%`, 160); }
      if (convBar) { setTimeout(() => convBar.style.width = `${convPct}%`, 240); }

      const bdAlt  = document.getElementById('bd-altitude');
      const bdQual = document.getElementById('bd-quality');
      const bdConv = document.getElementById('bd-conv');
      if (bdAlt)  bdAlt.textContent  = `${result.fitness}m`;
      if (bdQual) bdQual.textContent = `${qualPct}%`;
      if (bdConv) bdConv.textContent = result.convergence_iter > 0 ? `iter ${result.convergence_iter}` : 'não conv.';

      const peakEl = document.getElementById('bd-peak-bonus');
      if (peakEl) {
        const hasBonus = result.score > 0 && result.quality_pct >= 99;
        peakEl.className = 'breakdown-peak ' + (hasBonus ? 'has-bonus' : 'no-bonus');
        peakEl.textContent = hasBonus
          ? '+500 bônus: Pico do Trovão atingido!'
          : 'Sem bônus — não atingiu o Pico do Trovão';
      }
    }

    drawBirdFlock(result);
    if (chart) chart.classList.remove('hidden');
    drawChart(result.history, 'birds');
    return;
  }

  if (result.mode === 'ants') {
    summary.innerHTML = [
      `Melhor rota: <strong>${result.route_text}</strong>`,
      `Distância: <strong>${result.distance}</strong>`,
      `Score: <strong>${result.score}</strong>`,
      `Tempo: <strong>${result.elapsed_ms} ms</strong>`,
      `Custo: <strong>${result.processing_cost}</strong>`,
      `Evaporação: <strong>${Number(result.evaporation_rate || 0).toFixed(2)}</strong>`,
      `Feromônio: <strong>${Number(result.pheromone_intensity || 0).toFixed(1)}</strong>`,
      `Estratégia: <strong>${result.selection_model}</strong>`,
    ].join('<br>');

    const routeLegend = document.getElementById('route-legend');
    if (result.route_steps.length === 0) {
      if (selectedItems) selectedItems.textContent = 'Nenhuma rota encontrada.';
      if (routeLegend) routeLegend.classList.add('hidden');
    } else {
      if (routeLegend) routeLegend.classList.remove('hidden');
      const totalDist = result.route_steps.reduce((s, step) => s + step.distance, 0);
      if (selectedItems) {
        selectedItems.innerHTML = result.route_steps.map((step, index) => {
          const isHome = step.to === 'Formigueiro' || step.from === 'Formigueiro';
          return `
            <div class="route-step-card ${isHome ? 'step-home' : ''}">
              <span class="step-num">${index + 1}</span>
              <span class="step-from">${step.from}</span>
              <span class="step-arrow">→</span>
              <span class="step-to">${step.to}</span>
              <span class="step-dist">${step.distance}</span>
            </div>`;
        }).join('') +
        `<div class="route-total">Distância total: <strong>${totalDist}</strong></div>`;
      }
    }
  } else {
    summary.innerHTML = [
      `Melhor fitness: <strong>${result.fitness}</strong>`,
      `Peso: <strong>${result.weight}/${state.capacity}</strong>`,
      `Score: <strong>${result.score}</strong>`,
      `Tempo: <strong>${result.elapsed_ms} ms</strong>`,
      `Custo: <strong>${result.processing_cost}</strong>`,
      `Seleção: <strong>${result.selection_model}</strong>`,
    ].join('<br>');

    if (result.selected_items.length === 0) {
      selectedItems.innerHTML = '<div class="empty-state">Nenhum item selecionado.</div>';
    } else {
      const totalWeight = result.weight;
      const capacity = state.capacity;
      const weightPct = Math.min(100, Math.round((totalWeight / capacity) * 100));
      const isExact = totalWeight === capacity;
      selectedItems.innerHTML = result.selected_items
        .map((item) => `
          <div class="table-row item-knapsack-card">
            <span class="item-name">${item.name}</span>
            <span class="item-weight-badge">${item.weight}kg</span>
            <span class="item-value-badge">${item.value}</span>
          </div>`)
        .join('') +
        `<div class="knapsack-capacity-bar-wrap">
          <div class="knapsack-capacity-label">
            Peso total: <strong>${totalWeight}/${capacity}kg</strong>
            ${isExact ? '<span class="capacity-exact-badge">+250 bônus!</span>' : ''}
          </div>
          <div class="knapsack-capacity-track">
            <div class="knapsack-capacity-fill${isExact ? ' exact' : ''}" style="width:${weightPct}%"></div>
          </div>
        </div>`;
    }
  }

  if (result.mode === 'ants') {
    drawAntMap(result.route_steps);
  } else {
    drawChart(result.history, result.mode);
  }
}

function renderLeaderboard(rows) {
  const selectedMode = historyModeFilter?.value || 'all';
  const selectedPlayer = (historyPlayerFilter?.value || '').trim().toLowerCase();
  const filteredRows = rows.filter((row) => {
    const modeMatches = selectedMode === 'all' ? true : row.game_mode === selectedMode;
    const playerMatches = selectedPlayer ? row.player_name.toLowerCase() === selectedPlayer : true;
    return modeMatches && playerMatches;
  });

  const knapsackRows = filteredRows.filter((row) => row.game_mode === 'knapsack');
  const antRows = filteredRows.filter((row) => row.game_mode === 'ants');
  const birdRows = filteredRows.filter((row) => row.game_mode === 'birds');

  const rowTemplate = (row, modeLabel, modeClass) => {
    const dateText = row.created_at ? new Date(row.created_at).toLocaleString('pt-BR') : 'agora';
    return `
      <div class="rank-row mode-${modeClass}" data-score-id="${row.id}" style="cursor: pointer;">
        <div class="rank-main">
          <span>${row.player_name} <em>${modeLabel}</em></span>
          <small>${dateText}</small>
        </div>
        <strong>${row.score}</strong>
      </div>
    `;
  };

  const emptyText = selectedPlayer
    ? 'Nenhum registro para os filtros selecionados.'
    : 'Nenhum score para os filtros selecionados.';

  if (leaderboardKnapsack) {
    leaderboardKnapsack.innerHTML = knapsackRows.length
      ? knapsackRows.map((row) => rowTemplate(row, 'Mochila', 'knapsack')).join('')
      : `<div class="empty-state">${emptyText}</div>`;
  }

  if (leaderboardAnts) {
    leaderboardAnts.innerHTML = antRows.length
      ? antRows.map((row) => rowTemplate(row, 'Formigas', 'ants')).join('')
      : `<div class="empty-state">${emptyText}</div>`;
  }

  if (leaderboardBirds) {
    leaderboardBirds.innerHTML = birdRows.length
      ? birdRows.map((row) => rowTemplate(row, 'Pássaros', 'birds')).join('')
      : `<div class="empty-state">${emptyText}</div>`;
  }
}

function syncPlayerFilterOptions(rows) {
  if (!historyPlayerFilter) return;
  const selected = historyPlayerFilter.value;
  const names = [...new Set(rows.map((row) => row.player_name))].sort((a, b) => a.localeCompare(b, 'pt-BR'));
  historyPlayerFilter.innerHTML = ['<option value="">Todos</option>', ...names.map((name) => `<option value="${name}">${name}</option>`)].join('');
  if (selected && names.includes(selected)) {
    historyPlayerFilter.value = selected;
  }
}

async function loadHistory() {
  const mode = historyModeFilter?.value || 'all';
  const player = historyPlayerFilter?.value || '';
  const params = new URLSearchParams();
  if (mode && mode !== 'all') params.set('mode', mode);
  if (player) params.set('player', player);
  const query = params.toString() ? `?${params.toString()}` : '';

  const rows = await fetchJson(`/api/scores${query}`, { method: 'GET' });
  if (!Array.isArray(rows)) return;

  if (!player) {
    syncPlayerFilterOptions(rows);
  }
  historyRows = rows;
  renderLeaderboard(historyRows);
}

function renderAvailableData(mode) {
  if (!availableItems) return;

  const rows = mode === 'ants'
    ? (state.antNodes || []).map((node) => `<div class="table-row"><span>${node.name}</span><span>${node.x}</span><span>${node.y}</span></div>`)
    : mode === 'birds'
      ? (state.thermals || []).map((z) => `<div class="table-row"><span>${z.name}</span><span>${z.x},${z.y}</span><span>${z.height}m</span></div>`)
    : mode === 'darwin'
      ? DARWIN_ITEMS.map((item) => `<div class="table-row"><span>${item.name}</span><span>${item.weight}</span><span>${item.value}</span></div>`)
    : (state.items || []).map((item) => `<div class="table-row"><span>${item.name}</span><span>${item.weight}</span><span>${item.value}</span></div>`);

  availableItems.innerHTML = rows.join('');
}

function drawAntMap(routeSteps) {
  if (!antMapCanvas || !antMapCtx) return;

  const width = antMapCanvas.width;
  const height = antMapCanvas.height;
  antMapCtx.clearRect(0, 0, width, height);

  const bg = antMapCtx.createLinearGradient(0, 0, 0, height);
  bg.addColorStop(0, '#061710');
  bg.addColorStop(1, '#0f2f22');
  antMapCtx.fillStyle = bg;
  antMapCtx.fillRect(0, 0, width, height);

  antMapCtx.fillStyle = 'rgba(176, 255, 215, 0.06)';
  for (let i = 0; i < 26; i += 1) {
    const x = (i * 89) % width;
    const y = (i * 47) % height;
    antMapCtx.beginPath();
    antMapCtx.arc(x, y, 2 + (i % 3), 0, Math.PI * 2);
    antMapCtx.fill();
  }

  const nodes = state.antNodes || [];
  if (!nodes.length) return;

  const lookup = new Map(nodes.map((node) => [node.name, node]));
  const xs = nodes.map((node) => node.x);
  const ys = nodes.map((node) => node.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const padding = 34;
  const usableWidth = width - padding * 2;
  const usableHeight = height - padding * 2;
  const scaleX = usableWidth / Math.max(1, maxX - minX || 1);
  const scaleY = usableHeight / Math.max(1, maxY - minY || 1);

  const project = (node) => ({
    x: padding + (node.x - minX) * scaleX,
    y: height - padding - (node.y - minY) * scaleY,
  });

  const steps = Array.isArray(routeSteps) ? routeSteps : [];

  antMapCtx.strokeStyle = 'rgba(161, 255, 213, 0.15)';
  antMapCtx.lineWidth = 1.2;
  nodes.forEach((node, index) => {
    for (let j = index + 1; j < nodes.length; j += 1) {
      const current = project(node);
      const nxt = project(nodes[j]);
      antMapCtx.beginPath();
      antMapCtx.moveTo(current.x, current.y);
      antMapCtx.lineTo(nxt.x, nxt.y);
      antMapCtx.stroke();
    }
  });

  if (steps.length) {
    antMapCtx.strokeStyle = 'rgba(80, 255, 176, 0.35)';
    antMapCtx.lineWidth = 9;
    antMapCtx.lineCap = 'round';
    antMapCtx.beginPath();
    steps.forEach((step, index) => {
      const from = lookup.get(step.from);
      const to = lookup.get(step.to);
      if (!from || !to) return;
      const start = project(from);
      const end = project(to);
      if (index === 0) antMapCtx.moveTo(start.x, start.y);
      antMapCtx.lineTo(end.x, end.y);
    });
    antMapCtx.stroke();

    antMapCtx.strokeStyle = 'rgba(170, 255, 220, 0.95)';
    antMapCtx.lineWidth = 3.2;
    antMapCtx.beginPath();
    steps.forEach((step, index) => {
      const from = lookup.get(step.from);
      const to = lookup.get(step.to);
      if (!from || !to) return;
      const start = project(from);
      const end = project(to);
      if (index === 0) antMapCtx.moveTo(start.x, start.y);
      antMapCtx.lineTo(end.x, end.y);
    });
    antMapCtx.stroke();

    const antsCount = Math.min(7, steps.length + 1);
    for (let antIndex = 0; antIndex < antsCount; antIndex += 1) {
      const progress = ((Date.now() / 2400) + antIndex / antsCount) % 1;
      const segmentFloat = progress * steps.length;
      const segmentIndex = Math.min(steps.length - 1, Math.floor(segmentFloat));
      const stepProgress = segmentFloat - segmentIndex;
      const step = steps[segmentIndex];
      const from = lookup.get(step.from);
      const to = lookup.get(step.to);
      if (!from || !to) continue;
      const start = project(from);
      const end = project(to);
      const x = start.x + (end.x - start.x) * stepProgress;
      const y = start.y + (end.y - start.y) * stepProgress;
      antMapCtx.beginPath();
      antMapCtx.arc(x, y, 3, 0, Math.PI * 2);
      antMapCtx.fillStyle = '#ffde7f';
      antMapCtx.fill();
    }
  }

  nodes.forEach((node) => {
    const point = project(node);

    antMapCtx.beginPath();
    antMapCtx.arc(point.x, point.y, node.name === 'Formigueiro' ? 16 : 12, 0, Math.PI * 2);
    antMapCtx.fillStyle = node.name === 'Formigueiro' ? 'rgba(255, 215, 129, 0.2)' : 'rgba(127, 255, 197, 0.17)';
    antMapCtx.fill();

    antMapCtx.beginPath();
    antMapCtx.arc(point.x, point.y, node.name === 'Formigueiro' ? 10 : 7, 0, Math.PI * 2);
    antMapCtx.fillStyle = node.name === 'Formigueiro' ? '#f2ce7d' : '#8cf2bc';
    antMapCtx.fill();
    antMapCtx.strokeStyle = 'rgba(255,255,255,0.18)';
    antMapCtx.stroke();

    antMapCtx.fillStyle = '#eefcf6';
    antMapCtx.font = 'bold 12px Georgia';
    antMapCtx.fillText(node.name, point.x + 10, point.y - 11);
  });

  antMapCtx.fillStyle = '#c8ffe0';
  antMapCtx.font = 'bold 15px Georgia';
  antMapCtx.fillText('Mapa Tático da Colônia', 22, 30);

  antMapCtx.fillStyle = 'rgba(223, 255, 237, 0.82)';
  antMapCtx.font = '12px Georgia';
  antMapCtx.fillText('Trilhas brilhantes indicam o caminho dominante da rodada.', 22, 48);
}

function drawBirdFlock(result) {
  if (!birdMapCanvas || !birdMapCtx) return;

  const W = birdMapCanvas.width;
  const H = birdMapCanvas.height;
  birdMapCtx.clearRect(0, 0, W, H);

  // Fundo: céu noturno
  const sky = birdMapCtx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, '#060e1c');
  sky.addColorStop(0.5, '#0d1e36');
  sky.addColorStop(1, '#0a1628');
  birdMapCtx.fillStyle = sky;
  birdMapCtx.fillRect(0, 0, W, H);

  // Estrelas de fundo
  birdMapCtx.fillStyle = 'rgba(220, 235, 255, 0.5)';
  for (let i = 0; i < 40; i++) {
    const sx = (i * 137 + 11) % W;
    const sy = (i * 79 + 7) % (H * 0.7);
    birdMapCtx.beginPath();
    birdMapCtx.arc(sx, sy, 0.8 + (i % 3) * 0.4, 0, Math.PI * 2);
    birdMapCtx.fill();
  }

  const thermals = state.thermals || [];
  if (!thermals.length) return;

  const pad = 42;
  const scaleX = (W - pad * 2) / 50;
  const scaleY = (H - pad * 2) / 50;
  const proj = (x, y) => ({ px: pad + x * scaleX, py: H - pad - y * scaleY });

  // Desenha grades de referência
  birdMapCtx.strokeStyle = 'rgba(100, 140, 200, 0.08)';
  birdMapCtx.lineWidth = 1;
  for (let g = 0; g <= 50; g += 10) {
    const { px } = proj(g, 0);
    const { py } = proj(0, g);
    birdMapCtx.beginPath(); birdMapCtx.moveTo(px, pad); birdMapCtx.lineTo(px, H - pad); birdMapCtx.stroke();
    birdMapCtx.beginPath(); birdMapCtx.moveTo(pad, py); birdMapCtx.lineTo(W - pad, py); birdMapCtx.stroke();
  }

  // Térmicas como halos dourados
  thermals.forEach(zone => {
    const { px, py } = proj(zone.x, zone.y);
    const r = 10 + (zone.height / 100) * 22;

    const halo = birdMapCtx.createRadialGradient(px, py, 0, px, py, r * 2.8);
    halo.addColorStop(0, 'rgba(255, 195, 60, 0.35)');
    halo.addColorStop(0.5, 'rgba(255, 160, 30, 0.12)');
    halo.addColorStop(1, 'rgba(255, 140, 0, 0)');
    birdMapCtx.fillStyle = halo;
    birdMapCtx.beginPath();
    birdMapCtx.arc(px, py, r * 2.8, 0, Math.PI * 2);
    birdMapCtx.fill();

    birdMapCtx.beginPath();
    birdMapCtx.arc(px, py, r, 0, Math.PI * 2);
    birdMapCtx.fillStyle = `rgba(255, 185, 50, ${0.55 + (zone.height / 100) * 0.3})`;
    birdMapCtx.fill();
    birdMapCtx.strokeStyle = 'rgba(255, 225, 130, 0.8)';
    birdMapCtx.lineWidth = 1.5;
    birdMapCtx.stroke();

    birdMapCtx.fillStyle = '#ffe8aa';
    birdMapCtx.font = 'bold 11px Georgia';
    birdMapCtx.fillText(zone.name, px + r + 5, py - 4);
    birdMapCtx.fillStyle = '#ffcc77';
    birdMapCtx.font = '10px Georgia';
    birdMapCtx.fillText(`${zone.height}m`, px + r + 5, py + 9);
  });

  // Melhor posição encontrada (gbest)
  if (result && result.chromosome && result.chromosome.length >= 2) {
    const gx = result.chromosome[0] / 100;
    const gy = result.chromosome[1] / 100;
    const { px, py } = proj(gx, gy);

    // Anel pulsante
    birdMapCtx.beginPath();
    birdMapCtx.arc(px, py, 26, 0, Math.PI * 2);
    birdMapCtx.strokeStyle = 'rgba(255, 255, 180, 0.25)';
    birdMapCtx.lineWidth = 2;
    birdMapCtx.stroke();
    birdMapCtx.beginPath();
    birdMapCtx.arc(px, py, 18, 0, Math.PI * 2);
    birdMapCtx.strokeStyle = 'rgba(255, 255, 200, 0.4)';
    birdMapCtx.lineWidth = 2;
    birdMapCtx.stroke();

    birdMapCtx.beginPath();
    birdMapCtx.arc(px, py, 10, 0, Math.PI * 2);
    birdMapCtx.fillStyle = '#ffe84d';
    birdMapCtx.fill();
    birdMapCtx.strokeStyle = '#ffffff';
    birdMapCtx.lineWidth = 2;
    birdMapCtx.stroke();

    birdMapCtx.fillStyle = '#fff';
    birdMapCtx.font = 'bold 12px Georgia';
    birdMapCtx.fillText('★', px - 6, py + 5);

    birdMapCtx.fillStyle = '#ffeebb';
    birdMapCtx.font = 'bold 12px Georgia';
    birdMapCtx.fillText(`Alt. ${result.fitness}m`, px + 14, py + 5);
  }

  // Título e legenda
  birdMapCtx.fillStyle = '#a8d4ff';
  birdMapCtx.font = 'bold 14px Georgia';
  birdMapCtx.fillText('Mapa de Correntes Térmicas', 22, 28);
  birdMapCtx.fillStyle = 'rgba(180, 215, 255, 0.7)';
  birdMapCtx.font = '11px Georgia';
  birdMapCtx.fillText('★ melhor posição do bando   ○ correntes térmicas (tamanho = intensidade)', 22, 44);
}

function drawChart(history, mode = activeMode) {
  if (!chart || !chartCtx) return;
  
  const width = chart.width;
  const height = chart.height;
  chartCtx.clearRect(0, 0, width, height);

  chartCtx.fillStyle = '#f5ead7';
  chartCtx.fillRect(0, 0, width, height);

  chartCtx.strokeStyle = '#b58d5a';
  chartCtx.lineWidth = 2;
  chartCtx.strokeRect(28, 18, width - 52, height - 42);

  chartCtx.fillStyle = '#5f4730';
  chartCtx.font = 'bold 16px Georgia';
  chartCtx.fillText(
    mode === 'ants' ? 'Evolução da melhor rota' : mode === 'birds' ? 'Evolução da melhor altitude' : 'Evolução do melhor fitness',
    40, 32
  );

  if (!history.length) return;

  const max = Math.max(...history);
  const min = Math.min(...history);
  const span = Math.max(1, max - min);
  const left = 48;
  const top = 46;
  const plotWidth = width - 78;
  const plotHeight = height - 74;

  chartCtx.beginPath();
  history.forEach((value, index) => {
    const x = left + (plotWidth * index) / Math.max(1, history.length - 1);
    const y = top + plotHeight - ((value - min) / span) * plotHeight;
    if (index === 0) chartCtx.moveTo(x, y);
    else chartCtx.lineTo(x, y);
  });
  chartCtx.strokeStyle = '#7b5225';
  chartCtx.lineWidth = 4;
  chartCtx.stroke();

  history.forEach((value, index) => {
    const x = left + (plotWidth * index) / Math.max(1, history.length - 1);
    const y = top + plotHeight - ((value - min) / span) * plotHeight;
    chartCtx.beginPath();
    chartCtx.arc(x, y, 4, 0, Math.PI * 2);
    chartCtx.fillStyle = '#cc8f30';
    chartCtx.fill();
  });
}

function ensureAudio() {
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
  }
  if (audioContext.state === 'suspended') {
    audioContext.resume();
  }
}

function playTone(frequency, duration, type) {
  if (!soundEnabled) return;
  ensureAudio();
  const oscillator = audioContext.createOscillator();
  const gain = audioContext.createGain();
  oscillator.type = type;
  oscillator.frequency.value = frequency;
  gain.gain.value = 0.06;
  oscillator.connect(gain);
  gain.connect(audioContext.destination);
  oscillator.start();
  oscillator.stop(audioContext.currentTime + duration);
}

async function fetchJson(url, options) {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
    body: options?.body ? JSON.stringify(options.body) : undefined,
  });
  const data = await response.json();
  if (!response.ok || data.ok === false) {
    throw new Error(data.error || 'Falha na operação.');
  }
  return data;
}

historyModeFilter?.addEventListener('change', async () => {
  if (historyPlayerFilter) historyPlayerFilter.value = '';
  await loadHistory();
});

historyPlayerFilter?.addEventListener('change', async () => {
  await loadHistory();
});

historyClearFilter?.addEventListener('click', async () => {
  if (historyModeFilter) historyModeFilter.value = 'all';
  if (historyPlayerFilter) historyPlayerFilter.value = '';
  await loadHistory();
});

// Modal functionality
const modalOverlay = document.getElementById('modal-overlay');
const scoreModal = document.getElementById('score-modal');
const modalClose = document.getElementById('modal-close');

if (modalClose) modalClose.addEventListener('click', closeModal);
if (modalOverlay) modalOverlay.addEventListener('click', closeModal);
if (scoreModal) scoreModal.addEventListener('click', (e) => e.stopPropagation());
leaderboardRoot?.addEventListener('click', (e) => {
  const rankRow = e.target.closest('.rank-row[data-score-id]');
  if (rankRow) {
    const scoreId = rankRow.getAttribute('data-score-id');
    openScoreModal(scoreId);
  }
});

function openModal() {
  if (modalOverlay) modalOverlay.classList.remove('hidden');
  if (scoreModal) scoreModal.classList.remove('hidden');
}

function closeModal() {
  if (modalOverlay) modalOverlay.classList.add('hidden');
  if (scoreModal) scoreModal.classList.add('hidden');
}

async function openScoreModal(scoreId) {
  try {
    const response = await fetchJson(`/api/score/${scoreId}`, {
      method: 'GET',
    });
    const score = response.score;
    
    // Populate modal data
    document.getElementById('modal-player').textContent = score.player_name;
    document.getElementById('modal-score').textContent = score.score;
    document.getElementById('modal-fitness').textContent = score.fitness;
    document.getElementById('modal-weight').textContent = `${score.weight}/${score.capacity}`;
    document.getElementById('modal-time').textContent = `${score.elapsed_ms}ms`;
    document.getElementById('modal-date').textContent = new Date(score.created_at).toLocaleString('pt-BR');
    document.getElementById('modal-mode').textContent = score.game_mode === 'ants' ? 'Formigas' : 'Mochila';
    
    document.getElementById('modal-population').textContent = score.population_size;
    document.getElementById('modal-generations').textContent = score.generations;
    document.getElementById('modal-mutation').textContent = score.mutation_rate.toFixed(2);
    document.getElementById('modal-selection').textContent = score.selection_model;
    document.getElementById('modal-evaporation').textContent = score.game_mode === 'ants'
      ? Number(score.evaporation_rate || 0).toFixed(2)
      : '-';
    document.getElementById('modal-pheromone').textContent = score.game_mode === 'ants'
      ? Number(score.pheromone_intensity || 0).toFixed(1)
      : '-';
    document.getElementById('modal-cost').textContent = score.processing_cost.toLocaleString('pt-BR');
    
    // Parse and display selected items
    const itemsContainer = document.getElementById('modal-items');
    const items = score.selected_items.split(', ').filter(item => item.trim());
    if (items.length > 0) {
      itemsContainer.innerHTML = items.map(item => `<span>${item}</span>`).join('');
    } else {
      itemsContainer.textContent = 'Nenhum item selecionado';
    }
    
    openModal();
  } catch (error) {
    alert('Erro ao carregar detalhes do score: ' + error.message);
  }
}

loadHistory().catch(() => {
  renderLeaderboard([]);
});
drawChart([], activeMode);