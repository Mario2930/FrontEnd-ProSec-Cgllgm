# dashboard_view.py
from PySide6.QtCore import Qt, QPoint, QRectF, QSize, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QBrush
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QScrollArea, QStackedWidget
)
from config import (
    COLOR_BG_MAIN, COLOR_BG_SIDEBAR, COLOR_BG_CARD, COLOR_BORDER,
    COLOR_YELLOW, COLOR_RED, COLOR_GREEN, COLOR_TEXT_MUTED, CONFIG
)

# ==============================================================================
# 🛠️ COMPONENTES VISUAIS PERSONALIZADOS
# ==============================================================================

class ToggleSwitch(QWidget):
    """Um interruptor liga/desliga estilizado."""
    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self.checked = checked
        self.setFixedSize(50, 26)
        
    def mousePressEvent(self, event):
        self.checked = not self.checked
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        bg_color = QColor(COLOR_GREEN) if self.checked else QColor(COLOR_BORDER)
        painter.setBrush(QBrush(bg_color))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 13, 13)
        
        knob_color = QColor("white")
        painter.setBrush(QBrush(knob_color))
        knob_x = 28 if self.checked else 4
        painter.drawEllipse(knob_x, 3, 20, 20)


class CameraFeedWidget(QFrame):
    """Widget de Câmera individual."""
    def __init__(self, title, location, parent=None):
        super().__init__(parent)
        self.title = title
        self.location = location
        self.init_ui()
        
    def init_ui(self):
        self.setMinimumSize(320, 240)
        self.setObjectName("cameraFeedWidget")
        self.setStyleSheet(f"""
            QFrame#cameraFeedWidget {{
                background-color: {COLOR_BG_CARD};
                border-radius: 12px;
                border: 1px solid {COLOR_BORDER};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        top_bar = QWidget()
        top_bar.setFixedHeight(45)
        top_bar.setStyleSheet("background: transparent; border: none;")
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(15, 12, 15, 0)
        
        live_badge = QLabel("● LIVE")
        live_badge.setStyleSheet(f"""
            color: {COLOR_RED};
            font-weight: bold;
            font-size: 11px;
            background-color: rgba(217, 56, 58, 0.15);
            border-radius: 4px;
            padding: 4px 8px;
            border: none;
            background: transparent;
        """)
        
        normal_badge = QLabel("NORMAL")
        normal_badge.setStyleSheet(f"""
            color: {COLOR_GREEN};
            font-weight: bold;
            font-size: 11px;
            background-color: rgba(45, 156, 86, 0.15);
            border-radius: 4px;
            padding: 4px 8px;
            border: none;
            background: transparent;
        """)
        
        top_bar_layout.addWidget(live_badge)
        top_bar_layout.addStretch()
        top_bar_layout.addWidget(normal_badge)
        
        self.feed_placeholder = QLabel()
        self.feed_placeholder.setAlignment(Qt.AlignCenter)
        self.feed_placeholder.setText(f"[ Área do Feed da Câmera ]\nSubstitua este QLabel por frames de vídeo")
        self.feed_placeholder.setStyleSheet(f"""
            color: {COLOR_TEXT_MUTED};
            font-size: 12px;
            background-color: #121319;
            border: none;
        """)
        
        bottom_bar = QWidget()
        bottom_bar.setFixedHeight(70)
        bottom_bar.setStyleSheet(f"background-color: {COLOR_BG_CARD}; border: none; border-bottom-left-radius: 12px; border-bottom-right-radius: 12px;")
        bottom_layout = QVBoxLayout(bottom_bar)
        bottom_layout.setContentsMargins(15, 12, 15, 12)
        bottom_layout.setSpacing(2)
        
        cam_title = QLabel(self.title)
        cam_title.setStyleSheet("color: white; font-weight: bold; font-size: 14px; border: none; background: transparent;")
        cam_sub = QLabel(self.location)
        cam_sub.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; border: none; background: transparent;")
        
        bottom_layout.addWidget(cam_title)
        bottom_layout.addWidget(cam_sub)
        
        layout.addWidget(top_bar)
        layout.addWidget(self.feed_placeholder, 1)
        layout.addWidget(bottom_bar)


class CircularRiskGauge(QWidget):
    """Mostrador de risco circular que se atualiza automaticamente."""
    def __init__(self, value=35, parent=None):
        super().__init__(parent)
        self.value = value
        self.setMinimumSize(180, 180)
        
    def set_value(self, new_value):
        self.value = new_value
        self.update()
        
    def paintEvent(self, event):
        width, height = self.width(), self.height()
        size = min(width, height) - 20
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        cx, cy = width / 2, height / 2
        track_rect = QRectF(cx - size/2, cy - size/2, size, size)
        
        pen_track = QPen(QColor(COLOR_BORDER), 12)
        pen_track.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_track)
        painter.drawArc(track_rect, 0, 360 * 16)
        
        span_angle = -360 * (self.value / 100)
        pen_active = QPen(QColor(COLOR_YELLOW), 12)
        pen_active.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_active)
        painter.drawArc(track_rect, int(90 * 16), int(span_angle * 16))
        
        painter.setPen(QColor("white"))
        font_val = QFont("Segoe UI", 28, QFont.Bold)
        painter.setFont(font_val)
        val_rect = QRectF(cx - size/2, cy - size/4, size, size/3)
        painter.drawText(val_rect, Qt.AlignCenter, f"{self.value}%")
        
        painter.setPen(QColor(COLOR_TEXT_MUTED))
        font_lbl = QFont("Segoe UI", 10)
        painter.setFont(font_lbl)
        lbl_rect = QRectF(cx - size/2, cy + 12, size, size/3)
        painter.drawText(lbl_rect, Qt.AlignCenter, "Current Risk")


class MetricCard(QFrame):
    """Cartão informativo de estatísticas."""
    def __init__(self, title, value, subtitle="", is_red=False, is_green=False, is_yellow=False, parent=None):
        super().__init__(parent)
        self.init_ui(title, value, subtitle, is_red, is_green, is_yellow)
        
    def init_ui(self, title, value, subtitle, is_red, is_green, is_yellow):
        self.setObjectName("metricCard")
        self.setStyleSheet(f"""
            QFrame#metricCard {{
                background-color: {COLOR_BG_CARD};
                border-radius: 12px;
                border: 1px solid {COLOR_BORDER};
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(6)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; font-weight: bold; border: none; background: transparent;")
        
        val_color = "white"
        if is_red: val_color = COLOR_RED
        elif is_green: val_color = COLOR_GREEN
        elif is_yellow: val_color = COLOR_YELLOW
            
        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(f"color: {val_color}; font-size: 26px; font-weight: bold; border: none; background: transparent;")
        
        layout.addWidget(title_lbl)
        layout.addWidget(val_lbl)
        
        if subtitle:
            sub_lbl = QLabel(subtitle)
            sub_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none; background: transparent;")
            layout.addWidget(sub_lbl)


class CustomChartWidget(QWidget):
    """Graficador personalizado usando o QPainter."""
    def __init__(self, x_labels, series, y_range=(0, 100), parent=None):
        super().__init__(parent)
        self.x_labels = x_labels
        self.series = series
        self.y_range = y_range
        self.setMinimumHeight(200)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w, h = self.width(), self.height()
        margin_left, margin_right = 50, 20
        margin_top, margin_bottom = 20, 30
        
        plot_w = w - margin_left - margin_right
        plot_h = h - margin_top - margin_bottom
        
        y_min, y_max = self.y_range
        steps = 4
        for i in range(steps + 1):
            val = y_min + i * (y_max - y_min) / steps
            y_pos = margin_top + plot_h - (i * plot_h / steps)
            
            painter.setPen(QColor(COLOR_TEXT_MUTED))
            painter.drawText(10, int(y_pos + 4), str(int(val)))
            
            painter.setPen(QColor("#242630"))
            painter.drawLine(margin_left, int(y_pos), w - margin_right, int(y_pos))
            
        num_x = len(self.x_labels)
        for i, label in enumerate(self.x_labels):
            x_pos = margin_left + i * plot_w / (num_x - 1)
            painter.setPen(QColor(COLOR_TEXT_MUTED))
            painter.drawText(int(x_pos - 18), h - 8, label)
            
        for s in self.series:
            color = QColor(s["color"])
            data = s["data"]
            
            pen = QPen(color, 3)
            painter.setPen(pen)
            
            points = []
            for i, val in enumerate(data):
                x_pos = margin_left + i * plot_w / (num_x - 1)
                val_norm = (val - y_min) / (y_max - y_min)
                y_pos = margin_top + plot_h - (val_norm * plot_h)
                points.append(QPoint(int(x_pos), int(y_pos)))
                
            for i in range(len(points) - 1):
                painter.drawLine(points[i], points[i+1])
                
            painter.setBrush(color)
            painter.setPen(QPen(QColor(COLOR_BG_CARD), 1.5))
            for pt in points:
                painter.drawEllipse(pt, 5, 5)

# ==============================================================================
# 📄 ESTRUTURA DE PÁGINAS INTERNAS DO DASHBOARD
# ==============================================================================

class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)
        
        header = QVBoxLayout()
        title = QLabel("Dashboard")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold; background: transparent;")
        subtitle = QLabel("Real-time safety monitoring overview")
        subtitle.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px; background: transparent;")
        header.addWidget(title)
        header.addWidget(subtitle)
        main_layout.addLayout(header)
        
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        left_col = QVBoxLayout()
        left_col.setSpacing(20)
        
        camera_grid = QGridLayout()
        camera_grid.setSpacing(15)
        
        # --- BUSCA DINÂMICA DAS CÂMERAS NO CONFIG.PY ---
        cams_data = CONFIG["cameras"]
        self.cam1 = CameraFeedWidget(cams_data[0]["title"], cams_data[0]["location"])
        self.cam2 = CameraFeedWidget(cams_data[1]["title"], cams_data[1]["location"])
        self.cam3 = CameraFeedWidget(cams_data[2]["title"], cams_data[2]["location"])
        self.cam4 = CameraFeedWidget(cams_data[3]["title"], cams_data[3]["location"])
        
        camera_grid.addWidget(self.cam1, 0, 0)
        camera_grid.addWidget(self.cam2, 0, 1)
        camera_grid.addWidget(self.cam3, 1, 0)
        camera_grid.addWidget(self.cam4, 1, 1)
        
        left_col.addLayout(camera_grid)
        
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(15)
        
        val_operators = CONFIG["active_operators"]
        val_alerts = CONFIG["open_alerts"]
        val_resolved = CONFIG["resolved_today"]
        val_compliance = CONFIG["compliance"]
        
        metrics_layout.addWidget(MetricCard("Active Operators", val_operators))
        metrics_layout.addWidget(MetricCard("Open Alerts", val_alerts, is_yellow=True))
        metrics_layout.addWidget(MetricCard("Resolved Today", val_resolved, is_green=True))
        metrics_layout.addWidget(MetricCard("Compliance", val_compliance))
        
        left_col.addLayout(metrics_layout)
        content_layout.addLayout(left_col, 3)
        
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        right_panel.setStyleSheet(f"""
            QFrame#rightPanel {{
                background-color: {COLOR_BG_CARD};
                border-radius: 12px;
                border: 1px solid {COLOR_BORDER};
            }}
        """)
        right_panel_layout = QVBoxLayout(right_panel)
        right_panel_layout.setContentsMargins(20, 20, 20, 20)
        right_panel_layout.setSpacing(20)
        
        risk_title = QLabel("⚡ Risk Level")
        risk_title.setStyleSheet("color: white; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        right_panel_layout.addWidget(risk_title)
        
        val_current_risk = CONFIG["current_risk"]
        self.gauge = CircularRiskGauge(val_current_risk)
        right_panel_layout.addWidget(self.gauge, 0, Qt.AlignCenter)
        
        indicators = QVBoxLayout()
        indicators.setSpacing(10)
        
        low_bar = QLabel("Low   0-30")
        low_bar.setAlignment(Qt.AlignCenter)
        low_bar.setStyleSheet(f"color: {COLOR_GREEN}; background-color: rgba(45,156,86,0.1); border: 1px solid {COLOR_GREEN}; border-radius: 6px; padding: 10px; font-weight: bold;")
        
        med_bar = QLabel("Medium   31-60")
        med_bar.setAlignment(Qt.AlignCenter)
        med_bar.setStyleSheet(f"color: {COLOR_YELLOW}; background-color: rgba(244,180,0,0.1); border: 1px solid {COLOR_YELLOW}; border-radius: 6px; padding: 10px; font-weight: bold;")
        
        high_bar = QLabel("High   61-100")
        high_bar.setAlignment(Qt.AlignCenter)
        high_bar.setStyleSheet(f"color: {COLOR_RED}; background-color: rgba(217,56,58,0.1); border: 1px solid {COLOR_RED}; border-radius: 6px; padding: 10px; font-weight: bold;")
        
        indicators.addWidget(low_bar)
        indicators.addWidget(med_bar)
        indicators.addWidget(high_bar)
        
        right_panel_layout.addLayout(indicators)
        right_panel_layout.addStretch()
        
        content_layout.addWidget(right_panel, 1)
        main_layout.addLayout(content_layout)


class AlertsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(25)
        
        # --- BUSCA DINÂMICA DO ALERTA CRÍTICO ATIVO NO CONFIG.PY ---
        alert_info = CONFIG["critical_alert"]
        val_alert_time = alert_info["time"]
        val_alert_location = alert_info["location"]
        val_alert_severity = alert_info["severity"]
        
        critical_box = QFrame()
        critical_box.setObjectName("criticalBox")
        critical_box.setStyleSheet(f"""
            QFrame#criticalBox {{
                background-color: #1F1517;
                border: 2px solid {COLOR_RED};
                border-radius: 12px;
            }}
        """)
        critical_layout = QVBoxLayout(critical_box)
        critical_layout.setContentsMargins(25, 25, 25, 25)
        critical_layout.setSpacing(15)
        
        title_row = QHBoxLayout()
        bell_icon = QLabel("⚠️")
        bell_icon.setStyleSheet("font-size: 26px; background: transparent; border: none;")
        text_title = QLabel("CRITICAL ALERT")
        text_title.setStyleSheet(f"color: {COLOR_RED}; font-size: 24px; font-weight: bold; background: transparent; border: none;")
        title_row.addWidget(bell_icon)
        title_row.addWidget(text_title)
        title_row.addStretch()
        critical_layout.addLayout(title_row)
        
        sub_title = QLabel("Safety Protocol Violation Detected")
        sub_title.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background: transparent; border: none;")
        critical_layout.addWidget(sub_title)
        
        meta_row = QHBoxLayout()
        meta_row.setSpacing(15)
        
        for index, (k, v, c) in enumerate([("Location", val_alert_location, "white"), ("Time", val_alert_time, "white"), ("Severity", val_alert_severity, COLOR_RED)]):
            card = QFrame()
            card.setObjectName(f"metaCard_{index}")
            card.setStyleSheet(f"""
                QFrame#metaCard_{index} {{
                    background-color: rgba(255, 255, 255, 0.03);
                    border: 1px solid {COLOR_BORDER};
                    border-radius: 8px;
                }}
            """)
            card_lay = QVBoxLayout(card)
            card_lay.setContentsMargins(15, 10, 15, 10)
            
            lbl = QLabel(k)
            lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none; background: transparent;")
            val = QLabel(v)
            val.setStyleSheet(f"color: {c}; font-size: 14px; font-weight: bold; border: none; background: transparent;")
            
            card_lay.addWidget(lbl)
            card_lay.addWidget(val)
            meta_row.addWidget(card, 1)
            
        critical_layout.addLayout(meta_row)
        
        details = QFrame()
        details.setObjectName("detailsBox")
        details.setStyleSheet("QFrame#detailsBox { background-color: rgba(217, 56, 58, 0.05); border: 1px solid rgba(217, 56, 58, 0.2); border-radius: 8px; }")
        details_layout = QVBoxLayout(details)
        details_layout.setSpacing(8)
        
        # Gera dinamicamente os tópicos detalhados do Alerta Crítico
        for detail_text in alert_info["details"]:
            p = QLabel(f"• {detail_text}")
            p.setStyleSheet("color: #FFC0C1; font-size: 13px; border: none; background: transparent;")
            details_layout.addWidget(p)
            
        critical_layout.addWidget(details)
        
        self.trigger_btn = QPushButton("🚨 TRIGGER ALARM")
        self.trigger_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_RED};
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
                padding: 14px;
            }}
            QPushButton:hover {{
                background-color: #B2282A;
            }}
        """)
        self.trigger_btn.clicked.connect(self.on_trigger_clicked)
        critical_layout.addWidget(self.trigger_btn)
        
        self.notification_lbl = QLabel("Emergency response team has been notified")
        self.notification_lbl.setAlignment(Qt.AlignCenter)
        self.notification_lbl.setStyleSheet(f"""
            color: {COLOR_YELLOW};
            font-size: 12px;
            font-weight: bold;
            background: transparent;
            border: none;
        """)
        self.notification_lbl.setVisible(False)
        critical_layout.addWidget(self.notification_lbl)
        
        layout.addWidget(critical_box)
        
        recent_title = QLabel("Recent Alerts")
        recent_title.setStyleSheet("color: white; font-size: 18px; font-weight: bold; background: transparent;")
        layout.addWidget(recent_title)
        
        list_container = QVBoxLayout()
        list_container.setSpacing(10)
        
        # --- CARREGA O HISTÓRICO DE ALERTAS DIRETAMENTE DO CONFIG.PY ---
        for index, item in enumerate(CONFIG["recent_alerts"]):
            sev = item["severity"]
            name = item["name"]
            time_ago = item["time_ago"]
            status = item["status"]
            col = COLOR_RED if sev == "HIGH" else COLOR_YELLOW if sev == "MEDIUM" else COLOR_GREEN
            
            row = QFrame()
            row.setObjectName(f"alertRow_{index}")
            row.setStyleSheet(f"""
                QFrame#alertRow_{index} {{
                    background-color: {COLOR_BG_CARD};
                    border: 1px solid {COLOR_BORDER};
                    border-radius: 8px;
                }}
            """)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(15, 12, 15, 12)
            
            badge = QLabel(sev)
            badge.setStyleSheet(f"color: {col}; font-weight: bold; font-size: 11px; background-color: rgba(255,255,255,0.04); border-radius: 4px; padding: 4px 10px; border: none;")
            
            info = QVBoxLayout()
            info.setSpacing(2)
            lbl_n = QLabel(name)
            lbl_n.setStyleSheet("color: white; font-weight: bold; font-size: 13px; border: none; background: transparent;")
            lbl_t = QLabel(time_ago)
            lbl_t.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none; background: transparent;")
            info.addWidget(lbl_n)
            info.addWidget(lbl_t)
            
            stat = QLabel(status)
            stat.setStyleSheet(f"color: {col}; font-weight: bold; font-size: 11px; background-color: rgba(255,255,255,0.04); border-radius: 4px; padding: 6px 12px; border: none;")
            
            row_layout.addWidget(badge)
            row_layout.addSpacing(10)
            row_layout.addLayout(info, 1)
            row_layout.addWidget(stat)
            
            list_container.addWidget(row)
            
        layout.addLayout(list_container)
        layout.addStretch()

    def on_trigger_clicked(self):
        self.trigger_btn.setText("🔔 ALARM TRIGGERED!")
        self.trigger_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_YELLOW};
                color: #121319;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
                padding: 14px;
            }}
            QPushButton:hover {{
                background-color: #D39E00;
            }}
        """)
        self.notification_lbl.setVisible(True)


class OpsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        header = QHBoxLayout()
        header_text = QVBoxLayout()
        title = QLabel("Operator Profile")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold; background: transparent;")
        subtitle = QLabel("Personal Protective Equipment Status")
        subtitle.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px; background: transparent;")
        header_text.addWidget(title)
        header_text.addWidget(subtitle)
        header.addLayout(header_text)
        
        reg_btn = QPushButton("+ Register Operator")
        reg_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_YELLOW};
                color: #121319;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 6px;
                padding: 10px 16px;
            }}
            QPushButton:hover {{
                background-color: #D39E00;
            }}
        """)
        header.addWidget(reg_btn, 0, Qt.AlignRight | Qt.AlignVCenter)
        layout.addLayout(header)
        
        panel_layout = QHBoxLayout()
        panel_layout.setSpacing(20)
        
        profile_card = QFrame()
        profile_card.setObjectName("profileCard")
        profile_card.setStyleSheet(f"""
            QFrame#profileCard {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 12px;
            }}
        """)
        prof_layout = QVBoxLayout(profile_card)
        prof_layout.setContentsMargins(20, 25, 20, 25)
        prof_layout.setSpacing(15)
        
        initials = "".join([part[0] for part in CONFIG["op_name"].split() if part])[:2]
        
        avatar = QLabel(initials)
        avatar.setFixedSize(90, 90)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet(f"""
            background-color: {COLOR_YELLOW};
            color: #121319;
            font-size: 28px;
            font-weight: bold;
            border-radius: 45px;
            border: none;
        """)
        
        prof_layout.addWidget(avatar, 0, Qt.AlignCenter)
        
        val_op_name = CONFIG["op_name"]
        val_op_role = CONFIG["op_role"]
        
        name = QLabel(val_op_name)
        name.setStyleSheet("color: white; font-size: 18px; font-weight: bold; border: none; background: transparent;")
        role = QLabel(val_op_role)
        role.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; border: none; background: transparent;")
        
        id_badge = QLabel("ID: OP-2847")
        id_badge.setAlignment(Qt.AlignCenter)
        id_badge.setStyleSheet(f"color: {COLOR_YELLOW}; font-weight: bold; font-size: 11px; background-color: rgba(244,180,0,0.1); border-radius: 4px; padding: 4px 10px; border: none;")
        
        prof_layout.addWidget(name, 0, Qt.AlignCenter)
        prof_layout.addWidget(role, 0, Qt.AlignCenter)
        prof_layout.addWidget(id_badge, 0, Qt.AlignCenter)
        prof_layout.addSpacing(10)
        
        details_layout = QVBoxLayout()
        details_layout.setSpacing(12)
        
        val_op_shift = CONFIG["op_shift"]
        val_exp_number = CONFIG["op_experience_val"]
        val_exp_unit = CONFIG["op_experience_unit"]
        
        experience_text = f"{val_exp_number} {val_exp_unit}"
        
        rows = [
            ("Department", "Assembly"),
            ("Shift", val_op_shift),
            ("Experience", experience_text),
            ("Certifications", "Valid")
        ]
        
        for k, v in rows:
            r_lay = QHBoxLayout()
            klbl = QLabel(k)
            klbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; border: none; background: transparent;")
            vlbl = QLabel(v)
            vval_style = f"color: {COLOR_GREEN}; font-weight: bold;" if v == "Valid" else "color: white;"
            vlbl.setStyleSheet(f"{vval_style} font-size: 12px; border: none; background: transparent;")
            r_lay.addWidget(klbl)
            r_lay.addStretch()
            r_lay.addWidget(vlbl)
            details_layout.addLayout(r_lay)
            
        prof_layout.addLayout(details_layout)
        prof_layout.addStretch()
        panel_layout.addWidget(profile_card, 1)
        
        ppe_card = QFrame()
        ppe_card.setObjectName("ppeCard")
        ppe_card.setStyleSheet(f"""
            QFrame#ppeCard {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 12px;
            }}
        """)
        ppe_layout = QVBoxLayout(ppe_card)
        ppe_layout.setContentsMargins(20, 20, 20, 20)
        ppe_layout.setSpacing(20)
        
        val_op_compliance = CONFIG["op_compliance"]
        
        ppe_header = QHBoxLayout()
        ppe_title = QLabel("🛡️ PPE Equipment Status")
        ppe_title.setStyleSheet("color: white; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        comp_label = QLabel(f"● {val_op_compliance} Compliance")
        comp_label.setStyleSheet(f"color: {COLOR_YELLOW}; font-weight: bold; font-size: 13px; border: none; background: transparent;")
        
        ppe_header.addWidget(ppe_title)
        ppe_header.addStretch()
        ppe_header.addWidget(comp_label)
        ppe_layout.addLayout(ppe_header)
        
        toggles_grid = QGridLayout()
        toggles_grid.setSpacing(15)
        
        # --- GERA DINAMICAMENTE OS INTERRUPTORES DE EPI DO CONFIG.PY ---
        for i, ppe in enumerate(CONFIG["ppe_items"]):
            p_name = ppe["name"]
            p_desc = ppe["description"]
            is_active = ppe["active"]
            
            box = QFrame()
            box.setObjectName(f"ppeBox_{i}")
            box.setStyleSheet(f"""
                QFrame#ppeBox_{i} {{
                    background-color: rgba(255, 255, 255, 0.02);
                    border: 1px solid {COLOR_BORDER};
                    border-radius: 8px;
                }}
            """)
            box_lay = QHBoxLayout(box)
            box_lay.setContentsMargins(12, 10, 12, 10)
            
            text_lay = QVBoxLayout()
            text_lay.setSpacing(2)
            lbl_name = QLabel(p_name)
            lbl_name.setStyleSheet("color: white; font-weight: bold; font-size: 13px; border: none; background: transparent;")
            lbl_desc = QLabel(p_desc)
            lbl_desc.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none; background: transparent;")
            text_lay.addWidget(lbl_name)
            text_lay.addWidget(lbl_desc)
            
            switch = ToggleSwitch(is_active)
            
            box_lay.addLayout(text_lay, 1)
            box_lay.addWidget(switch)
            
            row = i // 2
            col = i % 2
            toggles_grid.addWidget(box, row, col)
            
        ppe_layout.addLayout(toggles_grid)
        
        warning_banner = QLabel("⚠️ Warning: Not all required PPE equipment is currently active")
        warning_banner.setStyleSheet(f"""
            color: {COLOR_YELLOW};
            background-color: rgba(244, 180, 0, 0.08);
            border: 1px solid rgba(244, 180, 0, 0.2);
            border-radius: 6px;
            padding: 12px;
            font-size: 12px;
            font-weight: bold;
        """)
        ppe_layout.addWidget(warning_banner)
        
        panel_layout.addWidget(ppe_card, 2.5)
        layout.addLayout(panel_layout)
        layout.addStretch()


class ReportsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        header = QHBoxLayout()
        header_text = QVBoxLayout()
        title = QLabel("Risk Evolution")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold; background: transparent;")
        subtitle = QLabel("7-day safety trend analysis")
        subtitle.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px; background: transparent;")
        header_text.addWidget(title)
        header_text.addWidget(subtitle)
        header.addLayout(header_text)
        
        exp_btn = QPushButton("📥 Export Report")
        exp_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_YELLOW};
                color: #121319;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 6px;
                padding: 10px 16px;
            }}
            QPushButton:hover {{
                background-color: #D39E00;
            }}
        """)
        header.addWidget(exp_btn, 0, Qt.AlignRight | Qt.AlignVCenter)
        layout.addLayout(header)
        
        risk_compliance_y_values = CONFIG["risk_trend_compliance_data"]
        risk_level_y_values = CONFIG["risk_trend_level_data"]
        incident_y_values = CONFIG["daily_incidents_data"]
        
        chart1_card = QFrame()
        chart1_card.setObjectName("chartCard_1")
        chart1_card.setStyleSheet(f"""
            QFrame#chartCard_1 {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 12px;
            }}
        """)
        chart1_lay = QVBoxLayout(chart1_card)
        chart1_lay.setContentsMargins(20, 15, 20, 15)
        
        chart1_title = QLabel("📈 Risk Level Trend")
        chart1_title.setStyleSheet("color: white; font-size: 15px; font-weight: bold; border: none; background: transparent;")
        chart1_lay.addWidget(chart1_title)
        
        x_lbls = ["Jun 10", "Jun 11", "Jun 12", "Jun 13", "Jun 14", "Jun 15", "Jun 16"]
        series = [
            {"name": "Compliance %", "color": COLOR_YELLOW, "data": risk_compliance_y_values},
            {"name": "Risk Level %", "color": COLOR_RED, "data": risk_level_y_values}
        ]
        
        chart1 = CustomChartWidget(x_lbls, series, (0, 100))
        chart1_lay.addWidget(chart1)
        layout.addWidget(chart1_card)
        
        chart2_card = QFrame()
        chart2_card.setObjectName("chartCard_2")
        chart2_card.setStyleSheet(f"""
            QFrame#chartCard_2 {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 12px;
            }}
        """)
        chart2_lay = QVBoxLayout(chart2_card)
        chart2_lay.setContentsMargins(20, 15, 20, 15)
        
        chart2_title = QLabel("📊 Daily Incident Count")
        chart2_title.setStyleSheet("color: white; font-size: 15px; font-weight: bold; border: none; background: transparent;")
        chart2_lay.addWidget(chart2_title)
        
        series2 = [
            {"name": "Incidents", "color": COLOR_YELLOW, "data": incident_y_values}
        ]
        
        chart2 = CustomChartWidget(x_lbls, series2, (0, 8))
        chart2_lay.addWidget(chart2)
        layout.addWidget(chart2_card)
        
        val_rep_risk = CONFIG["rep_avg_risk_level"]
        val_rep_incidents = CONFIG["rep_total_incidents"]
        val_rep_compliance = CONFIG["rep_avg_compliance"]
        val_rep_trend = CONFIG["rep_trend"]
        
        metrics = QHBoxLayout()
        metrics.setSpacing(15)
        metrics.addWidget(MetricCard("Average Risk Level", val_rep_risk, "Past 7 days", is_red=True))
        metrics.addWidget(MetricCard("Total Incidents", val_rep_incidents, "Past 7 days", is_yellow=True))
        metrics.addWidget(MetricCard("Avg Compliance", val_rep_compliance, "Past 7 days", is_green=True))
        metrics.addWidget(MetricCard("Trend", val_rep_trend, "Risk reduction", is_green=True))
        layout.addLayout(metrics)


class DashboardMainLayout(QWidget):
    """
    Subclasse que implementa a casca do Dashboard original.
    """
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        sidebar = QWidget()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(f"background-color: {COLOR_BG_SIDEBAR}; border-right: 1px solid {COLOR_BORDER};")
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(10)
        
        logo_lay = QVBoxLayout()
        logo_lay.setSpacing(2)
        logo = QLabel("ProSec")
        logo.setStyleSheet(f"color: {COLOR_YELLOW}; font-size: 22px; font-weight: bold; font-family: 'Segoe UI'; background: transparent;")
        logo_sub = QLabel("Industrial Safety System")
        logo_sub.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 10px; font-weight: bold; background: transparent;")
        logo_lay.addWidget(logo)
        logo_lay.addWidget(logo_sub)
        sidebar_layout.addLayout(logo_lay)
        sidebar_layout.addSpacing(30)
        
        self.btn_dashboard = QPushButton("📊  Dashboard")
        self.btn_alerts = QPushButton("⚠️  Alerts")
        self.btn_ops = QPushButton("👤  Ops")
        self.btn_reports = QPushButton("📋  Reports")
        self.btn_exit = QPushButton("↩️  Menu Principal")
        
        self.nav_buttons = [self.btn_dashboard, self.btn_alerts, self.btn_ops, self.btn_reports, self.btn_exit]
        
        for btn in self.nav_buttons:
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {COLOR_TEXT_MUTED};
                    border: none;
                    font-weight: bold;
                    font-size: 13px;
                    text-align: left;
                    padding: 12px 15px;
                    border-radius: 8px;
                }}
                QPushButton:hover {{
                    background-color: #20222B;
                    color: white;
                }}
                QPushButton:checked {{
                    background-color: {COLOR_YELLOW};
                    color: #121319;
                }}
            """)
            sidebar_layout.addWidget(btn)
            
        self.btn_dashboard.setChecked(True)
        sidebar_layout.addStretch()
        
        self.btn_exit.clicked.connect(self.back_requested.emit)
        
        val_sidebar_user = CONFIG["sidebar_user_name"]
        val_sidebar_role = CONFIG["sidebar_user_role"]
        
        profile_box = QFrame()
        profile_box.setObjectName("sidebarProfile")
        profile_box.setStyleSheet(f"QFrame#sidebarProfile {{ background-color: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); border-radius: 8px; }}")
        prof_lay = QHBoxLayout(profile_box)
        prof_lay.setContentsMargins(10, 10, 10, 10)
        
        sidebar_initials = "".join([part[0] for part in val_sidebar_user.split() if part])[:2]
        avatar = QLabel(sidebar_initials)
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet(f"background-color: {COLOR_YELLOW}; color: #121319; font-weight: bold; border-radius: 18px; border: none;")
        
        u_info = QVBoxLayout()
        u_info.setSpacing(1)
        u_name = QLabel(val_sidebar_user)
        u_name.setStyleSheet("color: white; font-weight: bold; font-size: 12px; border: none; background: transparent;")
        u_role = QLabel(val_sidebar_role)
        u_role.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 10px; border: none; background: transparent;")
        u_info.addWidget(u_name)
        u_info.addWidget(u_role)
        
        prof_lay.addWidget(avatar)
        prof_lay.addLayout(u_info)
        prof_lay.addStretch()
        
        sidebar_layout.addWidget(profile_box)
        main_layout.addWidget(sidebar)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: {COLOR_BG_MAIN};
            }}
            QScrollBar:vertical {{
                border: none;
                background: {COLOR_BG_MAIN};
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {COLOR_BORDER};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                border: none;
                background: none;
            }}
        """)
        
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(30, 30, 30, 30)
        
        self.stack = QStackedWidget()
        
        self.page_dashboard = DashboardPage()
        self.page_alerts = AlertsPage()
        self.page_ops = OpsPage()
        self.page_reports = ReportsPage()
        
        self.stack.addWidget(self.page_dashboard)
        self.stack.addWidget(self.page_alerts)
        self.stack.addWidget(self.page_ops)
        self.stack.addWidget(self.page_reports)
        
        container_layout.addWidget(self.stack)
        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area, 1)
        
        self.btn_dashboard.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_alerts.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_ops.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_reports.clicked.connect(lambda: self.stack.setCurrentIndex(3))