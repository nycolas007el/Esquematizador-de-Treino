from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

GRUPOS_MUSCULARES: list[str] = [
    "Quadriceps",
    "Posterior",
    "Panturrilha",
    "Gluteo",
    "Abdomem",
    "Peito",
    "Costas",
    "Biceps",
    "Triceps",
    "Antebraco",
    "Ombro - Posterior",
    "Ombro - Anterior",
    "Ombro - Lateral",
    "Ombro - Trapezio",
]

ARQUIVO_DADOS_PADRAO = Path(__file__).with_name("dados_treino.json")


def estrutura_inicial() -> dict[str, Any]:
    """Retorna a estrutura vazia padrao para persistencia em JSON."""
    return {
        "metas_series_mensais": {},
        "metas_cardio": {
            "unidade": "minutos",
            "mensal": {},
            "semanal": {},
            "diaria": {},
        },
        "registros_series": [],
        "registros_cardio": [],
    }


def carregar_dados(caminho: Path = ARQUIVO_DADOS_PADRAO) -> dict[str, Any]:
    """Carrega os dados do arquivo JSON ou cria uma estrutura inicial."""
    if not caminho.exists():
        return estrutura_inicial()
    with caminho.open("r", encoding="utf-8") as f:
        return json.load(f)


def salvar_dados(dados: dict[str, Any], caminho: Path = ARQUIVO_DADOS_PADRAO) -> None:
    """Salva os dados no arquivo JSON."""
    with caminho.open("w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def chave_mes(data_ref: date) -> str:
    return data_ref.strftime("%Y-%m")


def chave_semana_iso(data_ref: date) -> str:
    ano, semana, _ = data_ref.isocalendar()
    return f"{ano}-W{semana:02d}"


def chave_dia(data_ref: date) -> str:
    return data_ref.strftime("%Y-%m-%d")


def definir_meta_series_mensal(
    dados: dict[str, Any], mes_ano: str, grupo: str, meta_series: int
) -> None:
    """Define ou atualiza a meta mensal de series para um grupo muscular."""
    if grupo not in GRUPOS_MUSCULARES:
        raise ValueError(f"Grupo muscular invalido: {grupo}")
    if meta_series < 0:
        raise ValueError("A meta de series deve ser maior ou igual a zero.")
    dados["metas_series_mensais"].setdefault(mes_ano, {})[grupo] = meta_series


def definir_meta_cardio(
    dados: dict[str, Any], nivel: str, periodo_chave: str, valor: float
) -> None:
    """Define meta de cardio nos niveis 'mensal', 'semanal' ou 'diaria'."""
    if nivel not in ("mensal", "semanal", "diaria"):
        raise ValueError("Nivel deve ser 'mensal', 'semanal' ou 'diaria'.")
    if valor < 0:
        raise ValueError("A meta de cardio deve ser maior ou igual a zero.")
    dados["metas_cardio"][nivel][periodo_chave] = valor


def registrar_series(
    dados: dict[str, Any],
    data_str: str,
    grupo: str,
    exercicio: str,
    series: int,
) -> None:
    """Registra series concluidas para um grupo muscular em uma data (YYYY-MM-DD)."""
    if grupo not in GRUPOS_MUSCULARES:
        raise ValueError(f"Grupo muscular invalido: {grupo}")
    if series <= 0:
        raise ValueError("O numero de series deve ser positivo.")
    datetime.strptime(data_str, "%Y-%m-%d")
    dados["registros_series"].append(
        {
            "data": data_str,
            "grupo": grupo,
            "exercicio": exercicio.strip(),
            "series": series,
        }
    )


def registrar_cardio(
    dados: dict[str, Any], data_str: str, tipo: str, valor: float
) -> None:
    """Registra uma sessao de cardio em uma data (YYYY-MM-DD)."""
    if valor <= 0:
        raise ValueError("O valor do cardio deve ser positivo.")
    datetime.strptime(data_str, "%Y-%m-%d")
    dados["registros_cardio"].append(
        {
            "data": data_str,
            "tipo": tipo.strip(),
            "valor": valor,
        }
    )


def calcular_progresso_series_mensal(
    dados: dict[str, Any], mes_ano: str
) -> dict[str, dict[str, float | int]]:
    """Calcula series realizadas, meta e percentual por grupo muscular no mes."""
    metas_mes = dados["metas_series_mensais"].get(mes_ano, {})
    totais: dict[str, int] = {grupo: 0 for grupo in GRUPOS_MUSCULARES}

    for reg in dados["registros_series"]:
        if reg["data"].startswith(mes_ano):
            grupo = reg["grupo"]
            if grupo in totais:
                totais[grupo] += int(reg["series"])

    resumo: dict[str, dict[str, float | int]] = {}
    for grupo in GRUPOS_MUSCULARES:
        realizado = totais[grupo]
        meta = int(metas_mes.get(grupo, 0))
        pct = (realizado / meta * 100.0) if meta > 0 else 0.0
        resumo[grupo] = {
            "realizado": realizado,
            "meta": meta,
            "percentual": round(pct, 1),
        }
    return resumo


def calcular_progresso_cardio(
    dados: dict[str, Any], data_ref: date
) -> dict[str, dict[str, float | str]]:
    """Calcula o progresso de cardio nos niveis mensal, semanal e diario."""
    mes_k = chave_mes(data_ref)
    sem_k = chave_semana_iso(data_ref)
    dia_k = chave_dia(data_ref)

    total_mes = 0.0
    total_sem = 0.0
    total_dia = 0.0

    for reg in dados["registros_cardio"]:
        reg_data = datetime.strptime(reg["data"], "%Y-%m-%d").date()
        valor = float(reg["valor"])
        if chave_mes(reg_data) == mes_k:
            total_mes += valor
        if chave_semana_iso(reg_data) == sem_k:
            total_sem += valor
        if chave_dia(reg_data) == dia_k:
            total_dia += valor

    metas = dados["metas_cardio"]
    meta_mes = float(metas["mensal"].get(mes_k, 0.0))
    meta_sem = float(metas["semanal"].get(sem_k, 0.0))
    meta_dia = float(metas["diaria"].get(dia_k, 0.0))

    return {
        "mensal": {
            "periodo": mes_k,
            "realizado": round(total_mes, 2),
            "meta": meta_mes,
            "percentual": round((total_mes / meta_mes * 100.0) if meta_mes > 0 else 0.0, 1),
        },
        "semanal": {
            "periodo": sem_k,
            "realizado": round(total_sem, 2),
            "meta": meta_sem,
            "percentual": round((total_sem / meta_sem * 100.0) if meta_sem > 0 else 0.0, 1),
        },
        "diaria": {
            "periodo": dia_k,
            "realizado": round(total_dia, 2),
            "meta": meta_dia,
            "percentual": round((total_dia / meta_dia * 100.0) if meta_dia > 0 else 0.0, 1),
        },
    }


def _escolher_grupo() -> str:
    print("\nGrupos musculares disponiveis:")
    for idx, grupo in enumerate(GRUPOS_MUSCULARES, start=1):
        print(f"  {idx:2d}. {grupo}")
    escolha = int(input("Escolha o numero do grupo: ").strip())
    if not 1 <= escolha <= len(GRUPOS_MUSCULARES):
        raise ValueError("Opcao de grupo invalida.")
    return GRUPOS_MUSCULARES[escolha - 1]


def _ler_data_ou_hoje(prompt: str) -> str:
    texto = input(f"{prompt} [Enter para hoje {date.today().isoformat()}]: ").strip()
    if not texto:
        return date.today().isoformat()
    datetime.strptime(texto, "%Y-%m-%d")
    return texto


def exibir_resumo(dados: dict[str, Any], data_ref: date) -> None:
    mes_k = chave_mes(data_ref)
    print(f"\n=== RESUMO DE SERIES ({mes_k}) ===")
    resumo_series = calcular_progresso_series_mensal(dados, mes_k)
    for grupo, info in resumo_series.items():
        if info["realizado"] > 0 or info["meta"] > 0:
            print(
                f"  {grupo:<18} | {info['realizado']:3d} / {info['meta']:3d} series "
                f"({info['percentual']:5.1f}%)"
            )

    unidade = dados["metas_cardio"].get("unidade", "minutos")
    print(f"\n=== RESUMO DE CARDIO ({unidade}) ===")
    resumo_cardio = calcular_progresso_cardio(dados, data_ref)
    for nivel in ("diaria", "semanal", "mensal"):
        info = resumo_cardio[nivel]
        print(
            f"  {nivel.capitalize():<8} ({info['periodo']}) | "
            f"{info['realizado']} / {info['meta']} {unidade} ({info['percentual']}%)"
        )


def main() -> None:
    dados = carregar_dados()
    while True:
        print("\n--- Esquematizador de Treino ---")
        print("1. Definir meta mensal de series")
        print("2. Definir meta de cardio (mensal/semanal/diaria)")
        print("3. Registrar series realizadas")
        print("4. Registrar cardio")
        print("5. Exibir resumo de progresso")
        print("0. Sair")

        opcao = input("Opcao: ").strip()
        try:
            if opcao == "1":
                mes = input(f"Mes (YYYY-MM) [Enter para {chave_mes(date.today())}]: ").strip()
                mes = mes or chave_mes(date.today())
                grupo = _escolher_grupo()
                meta = int(input("Meta mensal de series: ").strip())
                definir_meta_series_mensal(dados, mes, grupo, meta)
                salvar_dados(dados)
                print("Meta de series salva.")
            elif opcao == "2":
                nivel = input("Nivel (mensal / semanal / diaria): ").strip().lower()
                hoje = date.today()
                padrao = (
                    chave_mes(hoje)
                    if nivel == "mensal"
                    else chave_semana_iso(hoje)
                    if nivel == "semanal"
                    else chave_dia(hoje)
                )
                periodo = input(f"Periodo [Enter para {padrao}]: ").strip() or padrao
                valor = float(input("Meta de cardio: ").strip())
                definir_meta_cardio(dados, nivel, periodo, valor)
                salvar_dados(dados)
                print("Meta de cardio salva.")
            elif opcao == "3":
                data_str = _ler_data_ou_hoje("Data (YYYY-MM-DD)")
                grupo = _escolher_grupo()
                exercicio = input("Exercicio: ").strip()
                series = int(input("Quantidade de series: ").strip())
                registrar_series(dados, data_str, grupo, exercicio, series)
                salvar_dados(dados)
                print("Series registradas.")
            elif opcao == "4":
                data_str = _ler_data_ou_hoje("Data (YYYY-MM-DD)")
                tipo = input("Tipo de cardio (ex: Corrida, Bike): ").strip()
                valor = float(input("Valor (ex: minutos): ").strip())
                registrar_cardio(dados, data_str, tipo, valor)
                salvar_dados(dados)
                print("Cardio registrado.")
            elif opcao == "5":
                data_str = _ler_data_ou_hoje("Data de referencia (YYYY-MM-DD)")
                data_ref = datetime.strptime(data_str, "%Y-%m-%d").date()
                exibir_resumo(dados, data_ref)
            elif opcao == "0":
                break
            else:
                print("Opcao invalida.")
        except ValueError as err:
            print(f"Erro: {err}")


if __name__ == "__main__":
    main()
