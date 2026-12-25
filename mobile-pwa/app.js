const GRUPOS = [
  "Quadriceps", "Posterior", "Panturrilha", "Gluteo", "Abdomem",
  "Peito", "Costas", "Biceps", "Triceps", "Antebraco",
  "Ombro - Posterior", "Ombro - Anterior", "Ombro - Lateral", "Ombro - Trapezio"
];

const METAS_PADRAO_UPPER_LOWER = {
  "Quadriceps": 100, "Posterior": 100, "Gluteo": 100, "Panturrilha": 90, "Abdomem": 30,
  "Peito": 70, "Costas": 70, "Biceps": 30, "Triceps": 30, "Antebraco": 15,
  "Ombro - Anterior": 20, "Ombro - Lateral": 20, "Ombro - Posterior": 20, "Ombro - Trapezio": 0
};

const ROTINA_SEMANAL = {
  "1": {
    nome: "Segunda — Superior A",
    itens: [
      { grupo: "Peito", exercicio: "Supino Reto + Inclinado", series: 6 },
      { grupo: "Costas", exercicio: "Puxada Frontal + Remada Curvada", series: 6 },
      { grupo: "Ombro - Anterior", exercicio: "Desenvolvimento", series: 2 },
      { grupo: "Ombro - Lateral", exercicio: "Elevacao Lateral", series: 2 },
      { grupo: "Ombro - Posterior", exercicio: "Crucifixo Inverso", series: 2 },
      { grupo: "Biceps", exercicio: "Rosca Direta", series: 3 },
      { grupo: "Triceps", exercicio: "Triceps Corda", series: 3 },
      { grupo: "Antebraco", exercicio: "Rosca Punho", series: 2 }
    ]
  },
  "2": {
    nome: "Terca — Inferior A",
    itens: [
      { grupo: "Quadriceps", exercicio: "Agachamento + Extensora", series: 9 },
      { grupo: "Posterior", exercicio: "Stiff + Mesa Flexora", series: 9 },
      { grupo: "Gluteo", exercicio: "Elevacao Pelvica + Abdutora", series: 9 },
      { grupo: "Panturrilha", exercicio: "Panturrilha em Pe + Sentado", series: 8 },
      { grupo: "Abdomem", exercicio: "Abdominal Supra", series: 3 }
    ]
  },
  "3": {
    nome: "Quarta — Superior B",
    itens: [
      { grupo: "Peito", exercicio: "Supino Inclinado + Crossover", series: 6 },
      { grupo: "Costas", exercicio: "Remada Baixa + Puxada Triangulo", series: 6 },
      { grupo: "Ombro - Anterior", exercicio: "Desenvolvimento Arnold", series: 2 },
      { grupo: "Ombro - Lateral", exercicio: "Elevacao Lateral Polia", series: 2 },
      { grupo: "Ombro - Posterior", exercicio: "Face Pull", series: 2 },
      { grupo: "Biceps", exercicio: "Rosca Martelo", series: 3 },
      { grupo: "Triceps", exercicio: "Triceps Frances", series: 3 },
      { grupo: "Antebraco", exercicio: "Rosca Inversa", series: 2 }
    ]
  },
  "4": {
    nome: "Quinta — Inferior B",
    itens: [
      { grupo: "Quadriceps", exercicio: "Leg Press 45 + Extensora", series: 8 },
      { grupo: "Posterior", exercicio: "Terra Romeno + Cadeira Flexora", series: 8 },
      { grupo: "Gluteo", exercicio: "Bulgaro + Coice na Polia", series: 8 },
      { grupo: "Panturrilha", exercicio: "Panturrilha no Leg Press", series: 7 },
      { grupo: "Abdomem", exercicio: "Abdominal Infra", series: 3 }
    ]
  },
  "5": {
    nome: "Sexta — Superior C",
    itens: [
      { grupo: "Peito", exercicio: "Supino Maquina + Peck Deck", series: 6 },
      { grupo: "Costas", exercicio: "Barra Fixa + Remada Unilateral", series: 6 },
      { grupo: "Ombro - Anterior", exercicio: "Elevacao Frontal", series: 1 },
      { grupo: "Ombro - Lateral", exercicio: "Elevacao Lateral", series: 1 },
      { grupo: "Ombro - Posterior", exercicio: "Crucifixo Inverso", series: 1 },
      { grupo: "Biceps", exercicio: "Rosca Scott", series: 2 },
      { grupo: "Triceps", exercicio: "Triceps Testa", series: 2 }
    ]
  },
  "6": {
    nome: "Sabado — Inferior C",
    itens: [
      { grupo: "Quadriceps", exercicio: "Hack Machine + Afundo", series: 8 },
      { grupo: "Posterior", exercicio: "Mesa Flexora + Flexora em Pe", series: 8 },
      { grupo: "Gluteo", exercicio: "Elevacao Pelvica + Abdutora", series: 8 },
      { grupo: "Panturrilha", exercicio: "Panturrilha em Pe + Sentado", series: 7 },
      { grupo: "Abdomem", exercicio: "Prancha / Polia", series: 2 }
    ]
  }
};

const STORAGE_KEY = "esquematizador_treino_dados_v1";
let timerInterval = null;
let timerRestante = 90;

function carregarDados() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (raw) return JSON.parse(raw);
  return {
    metas_series_mensais: {},
    metas_cardio: { unidade: "minutos", mensal: {}, semanal: {}, diaria: {} },
    registros_series: [],
    registros_cardio: []
  };
}

function salvarDados(dados) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(dados));
}

function hojeISO() { return new Date().toISOString().slice(0, 10); }
function mesISO(dataStr) { return dataStr.slice(0, 7); }

function semanaISO(dataStr) {
  const d = new Date(dataStr + "T00:00:00");
  const dayNum = d.getUTCDay() || 7;
  d.setUTCDate(d.getUTCDate() + 4 - dayNum);
  const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
  const weekNo = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
  return `${d.getUTCFullYear()}-W${String(weekNo).padStart(2, "0")}`;
}

function preencherSelects() {
  ["reg-s-grupo", "meta-s-grupo"].forEach((id) => {
    const sel = document.getElementById(id);
    sel.innerHTML = GRUPOS.map((g) => `<option value="${g}">${g}</option>`).join("");
  });

  const selDia = document.getElementById("dia-rotina");
  selDia.innerHTML = Object.entries(ROTINA_SEMANAL)
    .map(([k, v]) => `<option value="${k}">${v.nome}</option>`)
    .join("");
  const diaHoje = String(new Date().getDay());
  selDia.value = ROTINA_SEMANAL[diaHoje] ? diaHoje : "1";

  const hoje = hojeISO();
  document.getElementById("reg-s-data").value = hoje;
  document.getElementById("reg-c-data").value = hoje;
  document.getElementById("meta-s-mes").value = mesISO(hoje);
  document.getElementById("meta-c-periodo").value = hoje;
  document.getElementById("periodo-atual").textContent = `${mesISO(hoje)} | ${semanaISO(hoje)}`;
}

function renderTreinoHoje() {
  const dia = document.getElementById("dia-rotina").value;
  const rotina = ROTINA_SEMANAL[dia];
  const hoje = hojeISO();
  const dados = carregarDados();

  document.getElementById("rotina-desc").textContent = `Registre cada grupo com 1 toque ou conclua o dia inteiro (${hoje}).`;
  document.getElementById("checklist-hoje").innerHTML = rotina.itens.map((item, idx) => {
    const jaFeito = dados.registros_series.some(
      (r) => r.data === hoje && r.grupo === item.grupo && r.series >= item.series
    );
    return `
      <div class="check-item ${jaFeito ? "done" : ""}">
        <div>
          <strong>${item.grupo}</strong> — ${item.series} series
          <div style="font-size:0.78rem;opacity:0.85">${item.exercicio}</div>
        </div>
        <button class="mini-btn" onclick="registrarItemHoje('${dia}', ${idx})">
          ${jaFeito ? "✓ Feito" : "+ Registrar"}
        </button>
      </div>
    `;
  }).join("");
}

function registrarItemHoje(dia, idx) {
  const item = ROTINA_SEMANAL[dia].itens[idx];
  const dados = carregarDados();
  dados.registros_series.push({
    data: hojeISO(),
    grupo: item.grupo,
    exercicio: item.exercicio,
    series: item.series
  });
  salvarDados(dados);
  renderTreinoHoje();
}

function registrarTreinoCompletoHoje() {
  const dia = document.getElementById("dia-rotina").value;
  const hoje = hojeISO();
  const dados = carregarDados();
  ROTINA_SEMANAL[dia].itens.forEach((item) => {
    dados.registros_series.push({
      data: hoje,
      grupo: item.grupo,
      exercicio: item.exercicio,
      series: item.series
    });
  });
  salvarDados(dados);
  renderTreinoHoje();
  alert("Treino completo registrado no dia de hoje!");
}

function renderDashboard() {
  const dados = carregarDados();
  const hoje = hojeISO();
  const mes = mesISO(hoje);
  const sem = semanaISO(hoje);

  let totDia = 0, totSem = 0, totMes = 0;
  dados.registros_cardio.forEach((r) => {
    const v = Number(r.valor);
    if (r.data === hoje) totDia += v;
    if (semanaISO(r.data) === sem) totSem += v;
    if (mesISO(r.data) === mes) totMes += v;
  });

  const cardioNiveis = [
    { titulo: "Diario", real: totDia, meta: Number(dados.metas_cardio.diaria[hoje] || 0) },
    { titulo: "Semanal", real: totSem, meta: Number(dados.metas_cardio.semanal[sem] || 0) },
    { titulo: "Mensal", real: totMes, meta: Number(dados.metas_cardio.mensal[mes] || 0) }
  ];

  document.getElementById("cardio-cards").innerHTML = cardioNiveis.map((c) => {
    const pct = c.meta > 0 ? Math.min(100, (c.real / c.meta) * 100) : 0;
    return `
      <div class="card">
        <div style="font-size:0.8rem;opacity:0.85">${c.titulo}</div>
        <div style="font-size:1.1rem;font-weight:700">${c.real} / ${c.meta} min</div>
        <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
        <div style="font-size:0.78rem">${pct.toFixed(1)}%</div>
      </div>
    `;
  }).join("");

  const metasMes = dados.metas_series_mensais[mes] || {};
  const totais = Object.fromEntries(GRUPOS.map((g) => [g, 0]));
  let somaReal = 0, somaMeta = 0;
  dados.registros_series.forEach((r) => {
    if (r.data.startsWith(mes) && totais[r.grupo] !== undefined) {
      totais[r.grupo] += Number(r.series);
    }
  });

  document.getElementById("series-list").innerHTML = GRUPOS.map((g) => {
    const real = totais[g];
    const meta = Number(metasMes[g] || 0);
    somaReal += real;
    somaMeta += meta;
    const pct = meta > 0 ? Math.min(100, (real / meta) * 100) : 0;
    return `
      <div class="series-row">
        <div class="series-head"><span>${g}</span><span>${real} / ${meta} (${pct.toFixed(1)}%)</span></div>
        <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
      </div>
    `;
  }).join("");

  document.getElementById("resumo-geral-series").textContent = `${somaReal} / ${somaMeta} series`;
}

function renderHistorico() {
  const dados = carregarDados();
  const ultimos = dados.registros_series
    .map((r, idx) => ({ ...r, idx }))
    .slice(-15)
    .reverse();

  document.getElementById("historico-list").innerHTML = ultimos.length
    ? ultimos.map((r) => `
        <div class="hist-item">
          <span>${r.data} • <b>${r.grupo}</b> (${r.series}s)</span>
          <button class="mini-btn" onclick="excluirRegistroSeries(${r.idx})">🗑</button>
        </div>
      `).join("")
    : `<p class="muted-text">Nenhum registro ainda.</p>`;
}

function excluirRegistroSeries(idx) {
  const dados = carregarDados();
  dados.registros_series.splice(idx, 1);
  salvarDados(dados);
  renderHistorico();
}

function aplicarMetasUpperLower() {
  const dados = carregarDados();
  const mes = mesISO(hojeISO());
  dados.metas_series_mensais[mes] = { ...METAS_PADRAO_UPPER_LOWER };
  salvarDados(dados);
  alert(`Metas do mes ${mes} carregadas com sucesso!`);
}

function salvarSeries() {
  const dados = carregarDados();
  dados.registros_series.push({
    data: document.getElementById("reg-s-data").value,
    grupo: document.getElementById("reg-s-grupo").value,
    exercicio: document.getElementById("reg-s-exercicio").value || "Exercicio",
    series: Number(document.getElementById("reg-s-qtd").value)
  });
  salvarDados(dados);
  alert("Series salvas!");
}

function salvarCardio() {
  const dados = carregarDados();
  dados.registros_cardio.push({
    data: document.getElementById("reg-c-data").value,
    tipo: document.getElementById("reg-c-tipo").value || "Cardio",
    valor: Number(document.getElementById("reg-c-valor").value)
  });
  salvarDados(dados);
  alert("Cardio salvo!");
}

function salvarMetaSeries() {
  const dados = carregarDados();
  const mes = document.getElementById("meta-s-mes").value;
  const grupo = document.getElementById("meta-s-grupo").value;
  dados.metas_series_mensais[mes] = dados.metas_series_mensais[mes] || {};
  dados.metas_series_mensais[mes][grupo] = Number(document.getElementById("meta-s-valor").value);
  salvarDados(dados);
  alert("Meta de series salva!");
}

function salvarMetaCardio() {
  const dados = carregarDados();
  const nivel = document.getElementById("meta-c-nivel").value;
  const periodo = document.getElementById("meta-c-periodo").value;
  dados.metas_cardio[nivel][periodo] = Number(document.getElementById("meta-c-valor").value);
  salvarDados(dados);
  alert("Meta de cardio salva!");
}

function exportarBackup() {
  const blob = new Blob([JSON.stringify(carregarDados(), null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `backup-treino-${hojeISO()}.json`;
  a.click();
}

function importarBackup(event) {
  const file = event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (e) => {
    try {
      const parsed = JSON.parse(e.target.result);
      salvarDados(parsed);
      renderHistorico();
      alert("Backup importado com sucesso!");
    } catch {
      alert("Arquivo JSON invalido.");
    }
  };
  reader.readAsText(file);
}

// Cronometro de Descanso
function abrirTimerModal() { document.getElementById("timer-modal").classList.remove("hidden"); }
function fecharTimerModal() { document.getElementById("timer-modal").classList.add("hidden"); }
function atualizarTimerDisplay() {
  const m = String(Math.floor(timerRestante / 60)).padStart(2, "0");
  const s = String(timerRestante % 60).padStart(2, "0");
  document.getElementById("timer-display").textContent = `${m}:${s}`;
}
function iniciarTimer(segundos) {
  pararTimer();
  timerRestante = segundos;
  atualizarTimerDisplay();
  timerInterval = setInterval(() => {
    timerRestante--;
    atualizarTimerDisplay();
    if (timerRestante <= 0) {
      pararTimer();
      if (navigator.vibrate) navigator.vibrate([200, 100, 200]);
      alert("Descanso finalizado! Bora para a proxima serie.");
    }
  }, 1000);
}
function pararTimer() {
  if (timerInterval) clearInterval(timerInterval);
  timerInterval = null;
}

function trocarAba(aba, btn) {
  document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`tab-${aba}`).classList.add("active");
  btn.classList.add("active");
  if (aba === "hoje") renderTreinoHoje();
  if (aba === "dashboard") renderDashboard();
  if (aba === "metas") renderHistorico();
}

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("./sw.js").catch(() => {});
}

preencherSelects();
renderTreinoHoje();
renderDashboard();
