import React, { useEffect, useState } from "react";
import {
  Alert,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";

const COLORS = {
  bg60: "#000080",      // 60% Azul Escuro
  surface30: "#007fff", // 30% Azul Claro
  accent10: "#4d4d4d",  // 10% Cinza
  text: "#FFFFFF",
  muted: "#E2E8F0",
};

const GRUPOS = [
  "Quadriceps", "Posterior", "Panturrilha", "Gluteo", "Abdomem",
  "Peito", "Costas", "Biceps", "Triceps", "Antebraco",
  "Ombro - Posterior", "Ombro - Anterior", "Ombro - Lateral", "Ombro - Trapezio",
];

type DadosTreino = {
  metas_series_mensais: Record<string, Record<string, number>>;
  metas_cardio: {
    unidade: string;
    mensal: Record<string, number>;
    semanal: Record<string, number>;
    diaria: Record<string, number>;
  };
  registros_series: { data: string; grupo: string; exercicio: string; series: number }[];
  registros_cardio: { data: string; tipo: string; valor: number }[];
};

const STORAGE_KEY = "esquematizador_treino_expo_v1";

const INICIAL: DadosTreino = {
  metas_series_mensais: {},
  metas_cardio: { unidade: "minutos", mensal: {}, semanal: {}, diaria: {} },
  registros_series: [],
  registros_cardio: [],
};

const hojeISO = () => new Date().toISOString().slice(0, 10);
const mesISO = (d: string) => d.slice(0, 7);

export default function App() {
  const [aba, setAba] = useState<"dashboard" | "registrar" | "metas">("dashboard");
  const [dados, setDados] = useState<DadosTreino>(INICIAL);

  const [grupoSel, setGrupoSel] = useState(GRUPOS[0]);
  const [exercicio, setExercicio] = useState("");
  const [qtdSeries, setQtdSeries] = useState("4");
  const [cardioTipo, setCardioTipo] = useState("Corrida");
  const [cardioValor, setCardioValor] = useState("30");
  const [metaSeriesValor, setMetaSeriesValor] = useState("40");
  const [metaCardioValor, setMetaCardioValor] = useState("30");

  useEffect(() => {
    AsyncStorage.getItem(STORAGE_KEY).then((raw) => {
      if (raw) setDados(JSON.parse(raw));
    });
  }, []);

  const persistir = async (novo: DadosTreino) => {
    setDados(novo);
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(novo));
  };

  const hoje = hojeISO();
  const mes = mesISO(hoje);

  const totalCardioDia = dados.registros_cardio
    .filter((r) => r.data === hoje)
    .reduce((acc, r) => acc + r.valor, 0);
  const totalCardioMes = dados.registros_cardio
    .filter((r) => r.data.startsWith(mes))
    .reduce((acc, r) => acc + r.valor, 0);

  const metaDia = dados.metas_cardio.diaria[hoje] || 0;
  const metaMes = dados.metas_cardio.mensal[mes] || 0;

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Esquematizador de Treino</Text>
      </View>

      <ScrollView style={styles.content}>
        {aba === "dashboard" && (
          <View>
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Cardio Diario ({hoje})</Text>
              <Text style={styles.cardValue}>{totalCardioDia} / {metaDia} min</Text>
              <ProgressBar value={metaDia > 0 ? (totalCardioDia / metaDia) * 100 : 0} />
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Cardio Mensal ({mes})</Text>
              <Text style={styles.cardValue}>{totalCardioMes} / {metaMes} min</Text>
              <ProgressBar value={metaMes > 0 ? (totalCardioMes / metaMes) * 100 : 0} />
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Series no Mes ({mes})</Text>
              {GRUPOS.map((g) => {
                const real = dados.registros_series
                  .filter((r) => r.data.startsWith(mes) && r.grupo === g)
                  .reduce((acc, r) => acc + r.series, 0);
                const meta = dados.metas_series_mensais[mes]?.[g] || 0;
                const pct = meta > 0 ? (real / meta) * 100 : 0;
                return (
                  <View key={g} style={{ marginTop: 10 }}>
                    <View style={styles.rowBetween}>
                      <Text style={styles.label}>{g}</Text>
                      <Text style={styles.label}>{real} / {meta}</Text>
                    </View>
                    <ProgressBar value={pct} />
                  </View>
                );
              })}
            </View>
          </View>
        )}

        {aba === "registrar" && (
          <View>
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Registrar Series ({grupoSel})</Text>
              <TextInput
                style={styles.input}
                placeholder="Exercicio"
                placeholderTextColor={COLORS.muted}
                value={exercicio}
                onChangeText={setExercicio}
              />
              <TextInput
                style={styles.input}
                keyboardType="numeric"
                value={qtdSeries}
                onChangeText={setQtdSeries}
              />
              <TouchableOpacity
                style={styles.btn}
                onPress={() => {
                  const novo = {
                    ...dados,
                    registros_series: [
                      ...dados.registros_series,
                      { data: hoje, grupo: grupoSel, exercicio: exercicio || "Exercicio", series: Number(qtdSeries) || 1 },
                    ],
                  };
                  persistir(novo);
                  setExercicio("");
                  Alert.alert("Sucesso", "Series registradas!");
                }}
              >
                <Text style={styles.btnText}>Salvar Series</Text>
              </TouchableOpacity>
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Registrar Cardio</Text>
              <TextInput style={styles.input} value={cardioTipo} onChangeText={setCardioTipo} />
              <TextInput style={styles.input} keyboardType="numeric" value={cardioValor} onChangeText={setCardioValor} />
              <TouchableOpacity
                style={styles.btn}
                onPress={() => {
                  const novo = {
                    ...dados,
                    registros_cardio: [
                      ...dados.registros_cardio,
                      { data: hoje, tipo: cardioTipo || "Cardio", valor: Number(cardioValor) || 1 },
                    ],
                  };
                  persistir(novo);
                  Alert.alert("Sucesso", "Cardio registrado!");
                }}
              >
                <Text style={styles.btnText}>Salvar Cardio</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}

        {aba === "metas" && (
          <View>
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Meta Mensal de Series ({grupoSel})</Text>
              <TextInput style={styles.input} keyboardType="numeric" value={metaSeriesValor} onChangeText={setMetaSeriesValor} />
              <TouchableOpacity
                style={styles.btn}
                onPress={() => {
                  const novo = { ...dados };
                  novo.metas_series_mensais[mes] = {
                    ...(novo.metas_series_mensais[mes] || {}),
                    [grupoSel]: Number(metaSeriesValor) || 0,
                  };
                  persistir(novo);
                  Alert.alert("Sucesso", "Meta de series salva!");
                }}
              >
                <Text style={styles.btnText}>Salvar Meta de Series</Text>
              </TouchableOpacity>
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Meta Diaria de Cardio (min)</Text>
              <TextInput style={styles.input} keyboardType="numeric" value={metaCardioValor} onChangeText={setMetaCardioValor} />
              <TouchableOpacity
                style={styles.btn}
                onPress={() => {
                  const novo = { ...dados };
                  novo.metas_cardio.diaria[hoje] = Number(metaCardioValor) || 0;
                  persistir(novo);
                  Alert.alert("Sucesso", "Meta de cardio salva!");
                }}
              >
                <Text style={styles.btnText}>Salvar Meta de Cardio</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}
      </ScrollView>

      <View style={styles.navbar}>
        {(["dashboard", "registrar", "metas"] as const).map((item) => (
          <TouchableOpacity
            key={item}
            style={[styles.navBtn, aba === item && styles.navBtnActive]}
            onPress={() => setAba(item)}
          >
            <Text style={styles.btnText}>{item.toUpperCase()}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </SafeAreaView>
  );
}

function ProgressBar({ value }: { value: number }) {
  const pct = Math.max(0, Math.min(100, value));
  return (
    <View style={styles.track}>
      <View style={[styles.fill, { width: `${pct}%` }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: COLORS.bg60 },
  header: { backgroundColor: COLORS.surface30, padding: 16, borderBottomWidth: 2, borderBottomColor: COLORS.accent10 },
  headerTitle: { color: COLORS.text, fontSize: 18, fontWeight: "700" },
  content: { flex: 1, padding: 16 },
  card: { backgroundColor: COLORS.surface30, borderRadius: 16, padding: 16, marginBottom: 14, borderWidth: 1.5, borderColor: COLORS.accent10 },
  cardTitle: { color: COLORS.text, fontSize: 15, fontWeight: "700", marginBottom: 8 },
  cardValue: { color: COLORS.text, fontSize: 20, fontWeight: "700", marginBottom: 8 },
  label: { color: COLORS.text, fontSize: 13 },
  rowBetween: { flexDirection: "row", justifyContent: "space-between", marginBottom: 4 },
  input: { backgroundColor: COLORS.bg60, color: COLORS.text, borderRadius: 10, padding: 10, marginTop: 8, borderWidth: 1, borderColor: COLORS.accent10 },
  btn: { backgroundColor: COLORS.accent10, borderRadius: 12, padding: 12, alignItems: "center", marginTop: 12 },
  btnText: { color: COLORS.text, fontWeight: "700" },
  track: { height: 12, backgroundColor: COLORS.bg60, borderRadius: 999, overflow: "hidden" },
  fill: { height: "100%", backgroundColor: COLORS.accent10, borderRadius: 999 },
  navbar: { flexDirection: "row", backgroundColor: COLORS.surface30, padding: 8, gap: 8, borderTopWidth: 2, borderTopColor: COLORS.accent10 },
  navBtn: { flex: 1, padding: 10, borderRadius: 12, alignItems: "center" },
  navBtnActive: { backgroundColor: COLORS.accent10 },
});
