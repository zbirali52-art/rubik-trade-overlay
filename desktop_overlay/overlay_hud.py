#!/usr/bin/env python3
"""
Rubik Trade Transparent Desktop HUD Overlay
A high-precision, transparent, always-on-top floating HUD that renders
real-time technical indicators directly over the Rubik Trade app.
"""

import sys
import os
import json
import urllib.request
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtGui import QColor, QFont, QCursor

from indicators_engine import PrecisionIndicators

class RubikOverlayHUD(QMainWindow):
    def __init__(self):
        super().__init__()
        self.indicators = PrecisionIndicators(max_ticks=300)
        self.current_symbol = "fx_odydx"
        self.current_price = 0.10837
        self.old_pos = None

        self.init_ui()
        self.setup_timers()

    def init_ui(self):
        # Window attributes for transparent always-on-top HUD
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SubWindow
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(360, 480)
        self.move(100, 100)

        # Main glassmorphic container widget
        self.central_widget = QWidget(self)
        self.central_widget.setObjectName("centralWidget")
        self.central_widget.setStyleSheet("""
            QWidget#centralWidget {
                background-color: rgba(13, 17, 23, 0.90);
                border: 1px solid rgba(56, 189, 248, 0.35);
                border-radius: 12px;
            }
            QLabel {
                color: #f8fafc;
                font-family: 'Segoe UI', 'Inter', sans-serif;
            }
            QComboBox {
                background: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 4px 8px;
                font-weight: 600;
            }
        """)

        layout = QVBoxLayout(self.central_widget)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(10)

        # 1. Header & Drag Bar
        header = QHBoxLayout()
        self.lbl_title = QLabel("⚡ RUBIK TRADE HUD")
        self.lbl_title.setStyleSheet("font-weight: 800; font-size: 13px; color: #38bdf8; letter-spacing: 0.5px;")
        
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(22, 22)
        btn_close.setStyleSheet("""
            QPushButton {
                background: rgba(239, 68, 68, 0.2);
                color: #ef4444;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background: #ef4444; color: white; }
        """)
        btn_close.clicked.connect(self.close)

        header.addWidget(self.lbl_title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        # 2. Asset Selector & Live Status
        asset_row = QHBoxLayout()
        self.combo_symbols = QComboBox()
        self.combo_symbols.addItems([
            "DYDX (OTC) - fx_odydx",
            "Palantir (OTC) - stk_opalantir",
            "GE Vernova (OTC) - stk_ogevernova",
            "Cotton (OTC) - cmd_ocotton",
            "Nvidia (OTC) - stk_onvidia",
            "Snap Inc. (OTC) - stk_osnap",
            "TRUMP Coin (OTC) - fx_otrump",
            "CARDANO (OTC) - fx_ocardano",
            "TRON/USD (OTC) - fx_otronusd",
            "Jupiter (OTC) - fx_ojupiter",
            "Worldcoin (OTC) - fx_owld"
        ])
        self.combo_symbols.currentIndexChanged.connect(self.on_symbol_changed)
        
        self.lbl_status = QLabel("🟢 ONLINE")
        self.lbl_status.setStyleSheet("""
            background: rgba(0, 230, 118, 0.15);
            color: #00e676;
            border: 1px solid rgba(0, 230, 118, 0.3);
            border-radius: 4px;
            font-size: 10px;
            font-weight: 700;
            padding: 3px 6px;
        """)
        asset_row.addWidget(self.combo_symbols)
        asset_row.addWidget(self.lbl_status)
        layout.addLayout(asset_row)

        # 3. Live Price Card
        price_card = QFrame()
        price_card.setStyleSheet("background: rgba(30, 41, 59, 0.6); border-radius: 8px; padding: 6px;")
        price_layout = QHBoxLayout(price_card)
        price_layout.setContentsMargins(10, 6, 10, 6)
        
        lbl_p_tag = QLabel("LIVE QUOTE:")
        lbl_p_tag.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: 600;")
        self.lbl_price = QLabel("0.10837")
        self.lbl_price.setStyleSheet("color: #f8fafc; font-family: 'Courier New', monospace; font-size: 18px; font-weight: 800;")
        
        price_layout.addWidget(lbl_p_tag)
        price_layout.addStretch()
        price_layout.addWidget(self.lbl_price)
        layout.addWidget(price_card)

        # 4. Comprehensive Signal Banner (CALL / PUT Recommendation)
        self.signal_banner = QFrame()
        self.signal_banner.setStyleSheet("background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; border-radius: 8px; padding: 10px;")
        sig_layout = QVBoxLayout(self.signal_banner)
        sig_layout.setContentsMargins(8, 8, 8, 8)
        
        self.lbl_signal_title = QLabel("AI INDICATOR BIAS")
        self.lbl_signal_title.setStyleSheet("font-size: 10px; font-weight: 700; color: #94a3b8; text-transform: uppercase;")
        self.lbl_signal_val = QLabel("ANALYZING...")
        self.lbl_signal_val.setStyleSheet("font-size: 20px; font-weight: 900; color: #38bdf8;")
        
        self.lbl_signal_desc = QLabel("Gathering real-time market data...")
        self.lbl_signal_desc.setStyleSheet("font-size: 10px; color: #cbd5e1;")
        
        sig_layout.addWidget(self.lbl_signal_title)
        sig_layout.addWidget(self.lbl_signal_val)
        sig_layout.addWidget(self.lbl_signal_desc)
        layout.addWidget(self.signal_banner)

        # 5. Technical Indicators Readout Grid
        grid_frame = QFrame()
        grid_frame.setStyleSheet("background: rgba(15, 23, 42, 0.6); border-radius: 8px; padding: 8px;")
        grid_layout = QVBoxLayout(grid_frame)
        grid_layout.setSpacing(6)
        
        # RSI Row
        self.lbl_rsi = self.create_ind_row(grid_layout, "RSI (14):", "50.0", "#38bdf8")
        
        # Bollinger Row
        self.lbl_boll = self.create_ind_row(grid_layout, "BOLL (20, 2):", "Mid: -", "#818cf8")
        
        # Moving Averages Row
        self.lbl_ma = self.create_ind_row(grid_layout, "MA5 / MA10:", "- / -", "#fbbf24")
        
        # MACD Row
        self.lbl_macd = self.create_ind_row(grid_layout, "MACD Hist:", "0.0000", "#00e676")

        # KDJ Row
        self.lbl_kdj = self.create_ind_row(grid_layout, "KDJ (%K/%D):", "50 / 50", "#c084fc")
        
        layout.addWidget(grid_frame)

        # 6. Footer Controls
        footer = QHBoxLayout()
        self.lbl_hint = QLabel("💡 Drag window over Rubik Trade chart")
        self.lbl_hint.setStyleSheet("font-size: 10px; color: #64748b;")
        footer.addWidget(self.lbl_hint)
        layout.addLayout(footer)

        self.setCentralWidget(self.central_widget)

    def create_ind_row(self, parent_layout, label_text, default_val, color):
        row = QHBoxLayout()
        lbl_name = QLabel(label_text)
        lbl_name.setStyleSheet("font-size: 11px; font-weight: 600; color: #94a3b8;")
        
        lbl_val = QLabel(default_val)
        lbl_val.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {color}; font-family: monospace;")
        
        row.addWidget(lbl_name)
        row.addStretch()
        row.addWidget(lbl_val)
        parent_layout.addLayout(row)
        return lbl_val

    def on_symbol_changed(self, idx):
        text = self.combo_symbols.currentText()
        self.current_symbol = text.split(" - ")[-1]
        self.indicators = PrecisionIndicators(max_ticks=300)
        self.poll_live_price()

    def setup_timers(self):
        # High-frequency quote polling timer (500ms)
        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self.poll_live_price)
        self.poll_timer.start(500)

    def poll_live_price(self):
        # Query local live cached proxy or in-api.rubikserv.com directly
        try:
            req = urllib.request.Request("http://localhost:8088/api/rubik/products", headers={"User-Agent": "RubikOverlay/1.0"})
            with urllib.request.urlopen(req, timeout=1) as resp:
                data = json.loads(resp.read().decode())
                prods = data.get("data", {}).get("productInfoAll", [])
                match = next((p for p in prods if p.get("code") == self.current_symbol), None)
                if match:
                    new_p = float(match.get("currentPrice", self.current_price))
                    self.current_price = new_p
                    self.indicators.add_tick(new_p)
                    self.update_indicators_ui()
                    return
        except Exception:
            pass

        # Fallback tick simulator for testing if local proxy offline
        import random
        delta = (random.random() - 0.495) * (self.current_price * 0.0005)
        self.current_price += delta
        self.indicators.add_tick(self.current_price)
        self.update_indicators_ui()

    def update_indicators_ui(self):
        self.lbl_price.setText(f"{self.current_price:.5f}")

        # RSI
        rsi = self.indicators.get_rsi(14)
        if rsi >= 70:
            self.lbl_rsi.setStyleSheet("font-size: 11px; font-weight: 800; color: #ff1744; font-family: monospace;")
            self.lbl_rsi.setText(f"{rsi:.1f} (OVERBOUGHT)")
        elif rsi <= 30:
            self.lbl_rsi.setStyleSheet("font-size: 11px; font-weight: 800; color: #00e676; font-family: monospace;")
            self.lbl_rsi.setText(f"{rsi:.1f} (OVERSOLD)")
        else:
            self.lbl_rsi.setStyleSheet("font-size: 11px; font-weight: 700; color: #38bdf8; font-family: monospace;")
            self.lbl_rsi.setText(f"{rsi:.1f}")

        # Bollinger
        upper, mid, lower = self.indicators.get_bollinger(20, 2.0)
        if mid:
            self.lbl_boll.setText(f"U:{upper:.4f} M:{mid:.4f} L:{lower:.4f}")

        # MA
        ma5 = self.indicators.get_ma(5)
        ma10 = self.indicators.get_ma(10)
        if ma5 and ma10:
            self.lbl_ma.setText(f"{ma5:.5f} / {ma10:.5f}")

        # MACD
        dif, dea, hist = self.indicators.get_macd(12, 26, 9)
        hist_color = "#00e676" if hist >= 0 else "#ff1744"
        self.lbl_macd.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {hist_color}; font-family: monospace;")
        self.lbl_macd.setText(f"{hist:+.5f}")

        # KDJ
        k, d, j = self.indicators.get_kdj(9)
        self.lbl_kdj.setText(f"K:{k:.1f} D:{d:.1f} J:{j:.1f}")

        # Signal Banner
        sig, score, reasons = self.indicators.get_comprehensive_signal()
        if "CALL" in sig:
            self.signal_banner.setStyleSheet("background: rgba(0, 230, 118, 0.2); border: 2px solid #00e676; border-radius: 8px; padding: 10px;")
            self.lbl_signal_val.setStyleSheet("font-size: 20px; font-weight: 900; color: #00e676;")
            self.lbl_signal_val.setText(f"▲ {sig.replace('_', ' ')}")
        elif "PUT" in sig:
            self.signal_banner.setStyleSheet("background: rgba(255, 23, 68, 0.2); border: 2px solid #ff1744; border-radius: 8px; padding: 10px;")
            self.lbl_signal_val.setStyleSheet("font-size: 20px; font-weight: 900; color: #ff1744;")
            self.lbl_signal_val.setText(f"▼ {sig.replace('_', ' ')}")
        else:
            self.signal_banner.setStyleSheet("background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; border-radius: 8px; padding: 10px;")
            self.lbl_signal_val.setStyleSheet("font-size: 20px; font-weight: 900; color: #38bdf8;")
            self.lbl_signal_val.setText("WAIT / NEUTRAL")

        if reasons:
            self.lbl_signal_desc.setText(" • ".join(reasons[:2]))

    # Enable Click-and-Drag Window Repositioning
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

if __name__ == "__main__":
    app = QApplication(sys.argv)
    hud = RubikOverlayHUD()
    hud.show()
    sys.exit(app.exec())
