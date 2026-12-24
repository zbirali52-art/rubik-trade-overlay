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
