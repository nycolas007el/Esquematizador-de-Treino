const GRUPOS = [
  "Quadriceps", "Posterior", "Panturrilha", "Gluteo", "Abdomem",
  "Peito", "Costas", "Biceps", "Triceps", "Antebraco",
  "Ombro - Posterior", "Ombro - Anterior", "Ombro - Lateral", "Ombro - Trapezio"
];

const STORAGE_KEY = "esquematizador_treino_dados_v1";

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

function hojeISO() {
  return new Date().toISOString().slice(0, 10);
}

function mesISO(dataStr) {
  return dataStr.slice(0, 7);
}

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
  const hoje = hojeISO();
  document.getElementById("reg-s-data").value = hoje;
  document.getElementById("reg-c-data").value = hoje;
  document.getElementById("meta-s-mes").value = mesISO(hoje);
  document.getElementById("meta-c-periodo").value = hoje;
  document.getElementById("periodo-atual").textContent = `${mesISO(hoje)} | ${semanaISO(hoje)}`;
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
  dados.registros_series.forEach((r) => {
    if (r.data.startsWith(mes) && totais[r.grupo] !== undefined) {
      totais[r.grupo] += Number(r.series);
    }
  });

  document.getElementById("series-list").innerHTML = GRUPOS.map((g) => {
    const real = totais[g];
    const meta = Number(metasMes[g] || 0);
    const pct = meta > 0 ? Math.min(100, (real / meta) * 100) : 0;
    return `
      <div class="series-row">
        <div class="series-head"><span>${g}</span><span>${real} / ${meta} (${pct.toFixed(1)}%)</span></div>
        <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
      </div>
    `;
  }).join("");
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

function trocarAba(aba, btn) {
  document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`tab-${aba}`).classList.add("active");
  btn.classList.add("active");
  if (aba === "dashboard") renderDashboard();
}

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("./sw.js").catch(() => {});
}

preencherSelects();
renderDashboard();
