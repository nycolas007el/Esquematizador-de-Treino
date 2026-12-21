# 🏋️ Esquematizador de Treino

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-Offline_Ready-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white)
![React Native](https://img.shields.io/badge/React_Native-Expo-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Flutter](https://img.shields.io/badge/Flutter-Dart-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

<p align="center">
  <b>Plataforma multiplataforma para montagem de rotinas, controle de volume mensal de series por grupo muscular e acompanhamento de metas de cardio (diario, semanal e mensal).</b><br>
  Interface moderna seguindo a regra visual 60% / 30% / 10% (Azul Escuro, Azul Claro e Cinza) nas versoes Desktop, PWA, Expo e Flutter.
</p>

[Visao Geral](#-visao-geral) •
[Funcionalidades](#-funcionalidades) •
[Tecnologias](#-tecnologias-utilizadas) •
[Estrutura](#-estrutura-do-projeto) •
[Como Executar](#-como-executar-o-projeto) •
[Autor](#-autor)

</div>

---

## 📖 Visao Geral

O **Esquematizador de Treino** foi projetado para quem busca precisao no controle de volume semanal/mensal de musculacao e consistencia no cardio. O sistema permite registrar series realizadas para 10 grupos musculares principais e 4 subgrupos especificos de ombro, alem de acompanhar metas de cardio em tres niveis simultaneos: **diario**, **semanal (ISO)** e **mensal**.

---

## ✨ Funcionalidades

- 💪 **Controle de Volume por Grupo Muscular:** Registro e acompanhamento mensal de series para `Quadriceps`, `Posterior`, `Panturrilha`, `Gluteo`, `Abdomem`, `Peito`, `Costas`, `Biceps`, `Triceps`, `Antebraco` e `Ombro` (`Posterior`, `Anterior`, `Lateral` e `Trapezio`).
- 🏃 **Metas de Cardio em 3 Niveis:** Acompanhamento simultaneo de progresso **Diario**, **Semanal** e **Mensal** com barras de progresso em tempo real.
- 🎨 **Design System 60/30/10:** Paleta consistente em todas as plataformas com **60% Azul Escuro (`#000080`)**, **30% Azul Claro (`#007fff`)** e **10% Cinza (`#4d4d4d`)**.
- 📱 **Multiplataforma:** Versao Desktop nativa em Python, Web App instalavel (PWA) com suporte offline e icone personalizado, alem de prototipos nativos em React Native (Expo) e Flutter.
- ✅ **Testes Automatizados:** Cobertura de testes unitarios para os calculos de progresso mensal de series e cardio.

---

## 🛠 Tecnologias Utilizadas

- **Desktop & Core:** Python 3.12, `tkinter` (cards, botoes e barras de progresso arredondadas), `unittest` e persistencia em JSON.
- **Mobile PWA:** HTML5, CSS3, JavaScript (ES6+), `localStorage`, Web App Manifest e Service Worker.
- **Mobile Nativo:** React Native (Expo + TypeScript + AsyncStorage) e Flutter (Dart + Material 3).

---

## 📁 Estrutura do Projeto

```text
Esquematizador-de-Treino/
├── ESPECIFICACAO.md        # Arquitetura, modelo de dados e regras de calculo
├── treino_app.py           # Logica central e interface CLI
├── treino_gui.py           # Interface Desktop (Tkinter) com cantos arredondados
├── test_treino_app.py      # Testes unitarios
├── mobile-pwa/             # Web App instalavel (PWA) com icone personalizado
├── mobile-expo/            # Aplicativo React Native (Expo)
└── mobile-flutter/         # Aplicativo Flutter (Dart)
```

---

## 🚀 Como Executar o Projeto

### **1. Desktop (Windows / Python)**
```powershell
python treino_gui.py
```

### **2. Testes Unitarios**
```powershell
python -m unittest -v test_treino_app.py
```

### **3. Mobile PWA (Navegador / Celular)**
```powershell
cd mobile-pwa
python -m http.server 8080
```

### **4. Mobile React Native (Expo)**
```powershell
cd mobile-expo
npm install
npx expo start
```

### **5. Mobile Flutter**
```powershell
cd mobile-flutter
flutter pub get
flutter run
```

---

## 👤 Autor

Desenvolvido por **Nycolas** — [github.com/nycolas007el](https://github.com/nycolas007el)
