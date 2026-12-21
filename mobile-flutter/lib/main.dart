import 'package:flutter/material.dart';

const Color kBg60 = Color(0xFF000080);      // 60% Azul Escuro
const Color kSurface30 = Color(0xFF007FFF); // 30% Azul Claro
const Color kAccent10 = Color(0xFF4D4D4D);  // 10% Cinza

const List<String> kGruposMusculares = [
  'Quadriceps',
  'Posterior',
  'Panturrilha',
  'Gluteo',
  'Abdomem',
  'Peito',
  'Costas',
  'Biceps',
  'Triceps',
  'Antebraco',
  'Ombro - Posterior',
  'Ombro - Anterior',
  'Ombro - Lateral',
  'Ombro - Trapezio',
];

void main() {
  runApp(const EsquematizadorApp());
}

class EsquematizadorApp extends StatelessWidget {
  const EsquematizadorApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Esquematizador de Treino',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: kBg60,
        colorScheme: const ColorScheme.dark(
          primary: kAccent10,
          secondary: kSurface30,
          surface: kSurface30,
          onPrimary: Colors.white,
          onSurface: Colors.white,
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: kSurface30,
          foregroundColor: Colors.white,
        ),
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int _aba = 0;

  final Map<String, int> _seriesMes = {for (final g in kGruposMusculares) g: 0};
  final Map<String, int> _metasSeriesMes = {for (final g in kGruposMusculares) g: 40};

  double _cardioDia = 0;
  double _cardioSemana = 0;
  double _cardioMes = 0;
  double _metaCardioDia = 30;
  double _metaCardioSemana = 150;
  double _metaCardioMes = 600;

  String _grupoSelecionado = kGruposMusculares.first;
  final TextEditingController _seriesCtrl = TextEditingController(text: '4');
  final TextEditingController _cardioCtrl = TextEditingController(text: '30');

  @override
  Widget build(BuildContext context) {
    final pages = [_buildDashboard(), _buildRegistrar(), _buildMetas()];

    return Scaffold(
      appBar: AppBar(title: const Text('Esquematizador de Treino')),
      body: pages[_aba],
      bottomNavigationBar: NavigationBar(
        backgroundColor: kSurface30,
        indicatorColor: kAccent10,
        selectedIndex: _aba,
        onDestinationSelected: (idx) => setState(() => _aba = idx),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard), label: 'Dashboard'),
          NavigationDestination(icon: Icon(Icons.add_circle), label: 'Registrar'),
          NavigationDestination(icon: Icon(Icons.flag), label: 'Metas'),
        ],
      ),
    );
  }

  Widget _buildDashboard() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _cardioCard('Cardio Diario', _cardioDia, _metaCardioDia),
        _cardioCard('Cardio Semanal', _cardioSemana, _metaCardioSemana),
        _cardioCard('Cardio Mensal', _cardioMes, _metaCardioMes),
        const SizedBox(height: 8),
        _roundedCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Volume Mensal de Series',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              for (final g in kGruposMusculares) ...[
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(g),
                    Text('${_seriesMes[g]} / ${_metasSeriesMes[g]}'),
                  ],
                ),
                const SizedBox(height: 4),
                _pillProgress((_metasSeriesMes[g] ?? 0) > 0
                    ? (_seriesMes[g]! / _metasSeriesMes[g]!)
                    : 0),
                const SizedBox(height: 10),
              ],
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildRegistrar() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _roundedCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text('Registrar Series', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 10),
              DropdownButtonFormField<String>(
                value: _grupoSelecionado,
                dropdownColor: kBg60,
                items: kGruposMusculares
                    .map((g) => DropdownMenuItem(value: g, child: Text(g)))
                    .toList(),
                onChanged: (v) => setState(() => _grupoSelecionado = v!),
              ),
              const SizedBox(height: 10),
              TextField(
                controller: _seriesCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Quantidade de Series'),
              ),
              const SizedBox(height: 12),
              ElevatedButton(
                style: ElevatedButton.styleFrom(backgroundColor: kAccent10),
                onPressed: () {
                  final qtd = int.tryParse(_seriesCtrl.text) ?? 0;
                  if (qtd > 0) {
                    setState(() => _seriesMes[_grupoSelecionado] = _seriesMes[_grupoSelecionado]! + qtd);
                  }
                },
                child: const Text('Salvar Series'),
              ),
            ],
          ),
        ),
        _roundedCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text('Registrar Cardio (min)', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 10),
              TextField(
                controller: _cardioCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Minutos'),
              ),
              const SizedBox(height: 12),
              ElevatedButton(
                style: ElevatedButton.styleFrom(backgroundColor: kAccent10),
                onPressed: () {
                  final val = double.tryParse(_cardioCtrl.text) ?? 0;
                  if (val > 0) {
                    setState(() {
                      _cardioDia += val;
                      _cardioSemana += val;
                      _cardioMes += val;
                    });
                  }
                },
                child: const Text('Salvar Cardio'),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildMetas() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _roundedCard(
          child: const Text(
            'Configurar Metas\n\nAs metas padrao estao configuradas para:\n• Series: 40/mes por grupo\n• Cardio: 30 min/dia | 150 min/semana | 600 min/mes',
          ),
        ),
      ],
    );
  }

  Widget _cardioCard(String titulo, double real, double meta) {
    final pct = meta > 0 ? (real / meta).clamp(0.0, 1.0) : 0.0;
    return _roundedCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(titulo, style: const TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: 6),
          Text('${real.toStringAsFixed(0)} / ${meta.toStringAsFixed(0)} min',
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          const SizedBox(height: 8),
          _pillProgress(pct),
        ],
      ),
    );
  }

  Widget _roundedCard({required Widget child}) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: kSurface30,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: kAccent10, width: 1.5),
      ),
      child: child,
    );
  }

  Widget _pillProgress(double value) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(999),
      child: LinearProgressIndicator(
        value: value.clamp(0.0, 1.0),
        minHeight: 12,
        backgroundColor: kBg60,
        valueColor: const AlwaysStoppedAnimation<Color>(kAccent10),
      ),
    );
  }
}
