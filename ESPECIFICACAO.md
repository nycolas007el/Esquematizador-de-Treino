# Especificacao - Esquematizador de Treino

## 1. Pontos Ambiguos na Logica de Calculo
Antes de consolidar as regras de negocio, vale observar tres pontos que podem variar conforme sua preferencia:
1. **Definicao de "semana":** A semana segue o calendario ISO (segunda a domingo) ou domingo a sabado? E quando uma semana cruza a virada do mes (ex.: 29 de dezembro a 4 de janeiro), o cardio dessa semana conta apenas para o mes da data do registro ou para a semana inteira?
2. **Consistencia entre metas de cardio (mes, semana e dia):** A meta mensal e independente (ex.: 600 min/mes) ou derivada da meta semanal/diaria? E a meta diaria e um teto/objetivo por dia individual (ex.: 30 min/dia) ou uma media diaria esperada?
3. **Contagem de series por grupo:** Exercicios compostos (ex.: supino reto) contam apenas para o grupo principal (Peito) ou tambem fracionam para secundarios (Ombro Anterior, Triceps)? No prototipo inicial, cada registro vai direto para o grupo/subgrupo selecionado.

---

## 2. Arquitetura e Modelo de Dados

### Estrutura Recomendada (JSON para prototipo / SQLite para evolucao)
- **Grupos Musculares (10 principais + 4 subgrupos de Ombro):**
  - `Quadriceps`, `Posterior`, `Panturrilha`, `Gluteo`, `Abdomem`, `Peito`, `Costas`, `Biceps`, `Triceps`, `Antebraco`
  - `Ombro`: `Ombro - Posterior`, `Ombro - Anterior`, `Ombro - Lateral`, `Ombro - Trapezio`

### Modelo em JSON (`dados_treino.json`)
```json
{
  "metas_series_mensais": {
    "2026-12": {
      "Peito": 48,
      "Ombro - Lateral": 36
    }
  },
  "metas_cardio": {
    "unidade": "minutos",
    "mensal": { "2026-12": 600 },
    "semanal": { "2026-W52": 150 },
    "diaria": { "2026-12-21": 30 }
  },
  "registros_series": [
    {
      "data": "2026-12-21",
      "grupo": "Peito",
      "exercicio": "Supino Reto",
      "series": 4
    }
  ],
  "registros_cardio": [
    {
      "data": "2026-12-21",
      "tipo": "Corrida",
      "valor": 35
    }
  ]
}
```

### Equivalente Relacional (SQL)
- `rotinas (id, nome, dia_semana)`
- `registros_series (id, data, grupo_muscular, exercicio, series)`
- `metas_series_mensais (mes_ano, grupo_muscular, meta_series)`
- `registros_cardio (id, data, tipo, valor, unidade)`
- `metas_cardio (nivel, periodo_chave, meta_valor, unidade)` onde `nivel` ∈ `('mensal', 'semanal', 'diaria')`.

---

## 3. Calculo de Progresso

- **Progresso Mensal de Series (por grupo/subgrupo):**
  $$\text{Progresso (\%)} = \frac{\sum \text{series realizadas no mes}}{\text{meta mensal do grupo}} \times 100$$
- **Progresso de Cardio (Mensal, Semanal e Diario):**
  - **Diario:** soma de `valor` onde `data == YYYY-MM-DD` dividido pela meta diaria daquela data.
  - **Semanal:** soma de `valor` onde `data` pertence a mesma semana ISO (`YYYY-Www`) dividido pela meta semanal.
  - **Mensal:** soma de `valor` onde `data` pertence ao mes (`YYYY-MM`) dividido pela meta mensal.
