# rubik-trade-overlay

Real-time technical indicator HUD overlay (MA, Bollinger Bands, RSI, MACD, KDJ) for desktop, web, and Android.

![CI](https://github.com/zbirali52-art/rubik-trade-overlay/actions/workflows/ci.yml/badge.svg) ![License](https://img.shields.io/badge/License-MIT-yellow.svg) ![Stack](https://img.shields.io/badge/Stack-Trading%20%2F%20MQL4-blue)

## Problem & Use Case

Real-time technical indicator HUD overlay (MA, Bollinger Bands, RSI, MACD, KDJ) for desktop, web, and Android. Built and maintained by `zbirali52-art` as a focused, production-oriented tool — see the architecture and original notes below for the exact workflow it serves.

## Architecture & Features

- `.env.example`
- `.github`
- `.gitignore`
- `LICENSE`
- `OVERLAY_ARCHITECTURE.md`
- `README.md`
- `android_service`

```mermaid
flowchart LR
    User[User / Operator]
    envexample[.env.example]
    github[.github]
    gitignore[.gitignore]
    LICENSE[LICENSE]
    OVERLAYARCHITECTUREmd[OVERLAY_ARCHITECTURE.md]
    READMEmd[README.md]
    androidservice[android_service]
    User --> envexample
    envexample --> github
    github --> gitignore
    gitignore --> LICENSE
    LICENSE --> OVERLAYARCHITECTUREmd
    OVERLAYARCHITECTUREmd --> READMEmd
    READMEmd --> androidservice
```

## Tech Stack & Project Structure

- **Primary stack:** Trading / MQL4
- **License:** MIT

```
.github/
  workflows/
    ci.yml
android_service/
  AndroidManifest_snippet.xml
  FloatingOverlayService.kt
desktop_overlay/
  indicators_engine.py
  overlay_hud.py
tests/
  test_structure.py
web_overlay/
  transparent_overlay.html
.env.example
.gitignore
LICENSE
OVERLAY_ARCHITECTURE.md
README.md
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
cp .env.example .env   # fill in your values; never commit .env
python -m pytest tests -q   # run the test suite
```
**MetaTrader 4:** copy each `.mq4` file into `MQL4/Indicators/` (or `MQL4/Experts/`),
compile it in MetaEditor (F7), then attach it to a chart and adjust the `input` parameters.
Pine Script files are pasted into TradingView's Pine Editor and added to a chart.

## Configuration

All configuration is via environment variables. Copy `.env.example` to `.env` and fill in values — real secrets are never committed.

## Roadmap / Security Notes

- Keep dependencies pinned and environment-variable driven; rotate any credential that was ever committed.
- Run the test suite and CI on every change; keep entrypoints (`index.html`, `manifest.json`, deployment configs) intact.

## Disclaimer

This software is provided for educational purposes only and is **not financial advice**. Trading involves substantial risk of loss. Always validate indicators on a demo account before risking capital.


## Original Project Documentation

# rubik-trade-overlay

Real-time technical indicator HUD overlay (MA, Bollinger Bands, RSI, MACD, KDJ) for desktop, web, and Android.

![CI](https://github.com/zbirali52-art/rubik-trade-overlay/actions/workflows/ci.yml/badge.svg) ![License](https://img.shields.io/badge/License-MIT-yellow.svg) ![Stack](https://img.shields.io/badge/Stack-Trading%20%2F%20MQL4-blue)

## Problem & Use Case

Real-time technical indicator HUD overlay (MA, Bollinger Bands, RSI, MACD, KDJ) for desktop, web, and Android. Built and maintained by `zbirali52-art` as a focused, production-oriented tool — see the architecture and original notes below for the exact workflow it serves.

## Architecture & Features

- `.env.example`
- `.github`
- `.gitignore`
- `LICENSE`
- `OVERLAY_ARCHITECTURE.md`
- `README.md`
- `android_service`

```mermaid
flowchart LR
    User[User / Operator]
    envexample[.env.example]
    github[.github]
    gitignore[.gitignore]
    LICENSE[LICENSE]
    OVERLAYARCHITECTUREmd[OVERLAY_ARCHITECTURE.md]
    READMEmd[README.md]
    androidservice[android_service]
    User --> envexample
    envexample --> github
    github --> gitignore
    gitignore --> LICENSE
    LICENSE --> OVERLAYARCHITECTUREmd
    OVERLAYARCHITECTUREmd --> READMEmd
    READMEmd --> androidservice
```

## Tech Stack & Project Structure

- **Primary stack:** Trading / MQL4
- **License:** MIT

```
.github/
  workflows/
    ci.yml
android_service/
  AndroidManifest_snippet.xml
  FloatingOverlayService.kt
desktop_overlay/
  indicators_engine.py
  overlay_hud.py
web_overlay/
  transparent_overlay.html
.env.example
.gitignore
LICENSE
OVERLAY_ARCHITECTURE.md
README.md
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
cp .env.example .env   # fill in your values; never commit .env
python -m pytest tests -q   # run the test suite
```
**MetaTrader 4:** copy each `.mq4` file into `MQL4/Indicators/` (or `MQL4/Experts/`),
compile it in MetaEditor (F7), then attach it to a chart and adjust the `input` parameters.
Pine Script files are pasted into TradingView's Pine Editor and added to a chart.

## Configuration

All configuration is via environment variables. Copy `.env.example` to `.env` and fill in values — real secrets are never committed.

## Roadmap / Security Notes

- Keep dependencies pinned and environment-variable driven; rotate any credential that was ever committed.
- Run the test suite and CI on every change; keep entrypoints (`index.html`, `manifest.json`, deployment configs) intact.

## Disclaimer

This software is provided for educational purposes only and is **not financial advice**. Trading involves substantial risk of loss. Always validate indicators on a demo account before risking capital.


## Original Project Documentation

# Rubik Trade Precision Overlay HUD

A standalone overlay application designed to float directly over the **original Rubik Trade app**, providing real-time technical indicators (MA, Bollinger Bands, RSI, MACD, KDJ) and clear trading bias signals without relying on synthetic chart simulations.

---

## 🚀 Quick Launch (Desktop Transparent HUD)

```bash
cd rubik_trade_overlay/desktop_overlay
python3 overlay_hud.py
```

### Features:
1. **Always-On-Top & Frameless**: Stays floating right over your phone mirror (`scrcpy`) or Android emulator.
2. **Transparent Background**: Allows you to view the native Rubik Trade candlestick chart while having indicators and signals visible.
3. **Indicator Suite**:
   - **RSI (14)**: Real-time gauge with alert highlighting for Oversold (≤30, CALL bias) and Overbought (≥70, PUT bias).
   - **Bollinger Bands (20, 2)**: Upper, Middle (SMA), and Lower band metrics.
   - **Moving Averages**: MA5 and MA10 crossover tracking.
   - **MACD**: DIF, DEA, and Divergence Histogram.
   - **KDJ Stochastic**: Fast momentum tracking.
4. **AI Signal Radar**: Combined scoring delivering instant **▲ STRONG CALL**, **▼ STRONG PUT**, or **WAIT / NEUTRAL** recommendations.
5. **Draggable Anywhere**: Click and drag to snap over any portion of your screen.

---

## 🌐 Web Floating Widget

Open `web_overlay/transparent_overlay.html` in your browser. Drag it into Picture-in-Picture or a pinned side-window next to your app.

---

## 📱 Android Native Companion Service

Located in `android_service/FloatingOverlayService.kt`. Implements an Android `SYSTEM_ALERT_WINDOW` floating bubble for on-device use.
