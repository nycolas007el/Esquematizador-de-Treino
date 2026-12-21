import unittest
from datetime import date

from treino_app import (
    calcular_progresso_cardio,
    calcular_progresso_series_mensal,
    definir_meta_cardio,
    definir_meta_series_mensal,
    estrutura_inicial,
    registrar_cardio,
    registrar_series,
)


class TestTreinoApp(unittest.TestCase):
    def test_progresso_series_mensal_incluindo_subgrupos_ombro(self) -> None:
        dados = estrutura_inicial()
        definir_meta_series_mensal(dados, "2026-12", "Peito", 40)
        definir_meta_series_mensal(dados, "2026-12", "Ombro - Lateral", 20)

        registrar_series(dados, "2026-12-01", "Peito", "Supino Reto", 4)
        registrar_series(dados, "2026-12-08", "Peito", "Supino Inclinado", 6)
        registrar_series(dados, "2026-12-08", "Ombro - Lateral", "Elevacao Lateral", 5)

        resumo = calcular_progresso_series_mensal(dados, "2026-12")
        self.assertEqual(resumo["Peito"]["realizado"], 10)
        self.assertEqual(resumo["Peito"]["meta"], 40)
        self.assertEqual(resumo["Peito"]["percentual"], 25.0)
        self.assertEqual(resumo["Ombro - Lateral"]["realizado"], 5)
        self.assertEqual(resumo["Ombro - Lateral"]["percentual"], 25.0)

    def test_progresso_cardio_mensal_semanal_diario(self) -> None:
        dados = estrutura_inicial()
        # 2026-12-21 pertence a semana ISO 2026-W52
        definir_meta_cardio(dados, "mensal", "2026-12", 600)
        definir_meta_cardio(dados, "semanal", "2026-W52", 150)
        definir_meta_cardio(dados, "diaria", "2026-12-21", 30)

        registrar_cardio(dados, "2026-12-05", "Bike", 60)
        registrar_cardio(dados, "2026-12-21", "Corrida", 30)
        registrar_cardio(dados, "2026-12-22", "Caminhada", 45)

        resumo = calcular_progresso_cardio(dados, date(2026, 12, 21))
        self.assertEqual(resumo["diaria"]["realizado"], 30.0)
        self.assertEqual(resumo["diaria"]["percentual"], 100.0)
        self.assertEqual(resumo["semanal"]["realizado"], 75.0)
        self.assertEqual(resumo["semanal"]["percentual"], 50.0)
        self.assertEqual(resumo["mensal"]["realizado"], 135.0)
        self.assertEqual(resumo["mensal"]["percentual"], 22.5)


if __name__ == "__main__":
    unittest.main()
