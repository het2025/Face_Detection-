import os
# Suppress TensorFlow and oneDNN logging
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                             QMessageBox, QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtGui import QPixmap, QFont, QImage, QColor, QLinearGradient, QPalette
from PyQt6.QtCore import pyqtSlot, Qt, QSize
from video_thread import VideoThread

class FaceApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VisionAI - Intelligence Suite")
        self.setMinimumSize(1100, 800)
        
        # Vibrant Bright Color Palette
        self.bg_color = "#f1f5f9"        # Light Slate Blue/White
        self.card_bg = "#ffffff"         # Pure White
        self.accent_main = "#6366f1"     # Indigo
        self.accent_light = "#a5b4fc"    # Soft Indigo
        self.text_main = "#1e293b"       # Dark Slate
        self.text_dim = "#64748b"        # Muted Slate
        self.success_color = "#10b981"   # Emerald Green
        self.danger_color = "#f43f5e"    # Rose Red

        self.init_ui()
        self.thread = None

    def init_ui(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.bg_color};
            }}
            QLabel {{
                color: {self.text_main};
                font-family: 'Segoe UI', system-ui, sans-serif;
            }}
            QPushButton {{
                font-weight: bold;
                border-radius: 12px;
                padding: 14px;
                font-size: 13px;
                letter-spacing: 1px;
            }}
        """)

        # Main Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(30)

        # --- LEFT SIDE: Video Feed ---
        self.video_container = QVBoxLayout()
        
        # Header for Video
        self.vid_header = QLabel("REAL-TIME ANALYSIS FEED")
        self.vid_header.setStyleSheet(f"font-size: 13px; font-weight: 800; letter-spacing: 2px; color: {self.accent_main};")
        self.video_container.addWidget(self.vid_header)

        self.video_frame = QFrame()
        self.video_frame.setStyleSheet(f"""
            background-color: #000000; 
            border: 4px solid {self.card_bg}; 
            border-radius: 24px;
        """)
        self.video_frame.setFixedSize(800, 600)
        
        self.vid_layout = QVBoxLayout(self.video_frame)
        self.video_label = QLabel("SYSTEM READY")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet(f"font-size: 20px; font-weight: 900; color: #334155;")
        self.vid_layout.addWidget(self.video_label)
        
        # Add high-quality soft shadow to video frame
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(100, 116, 139, 60))
        shadow.setOffset(0, 15)
        self.video_frame.setGraphicsEffect(shadow)
        
        self.video_container.addWidget(self.video_frame)
        
        # Status Bar Card
        self.status_card = QFrame()
        self.status_card.setStyleSheet(f"background-color: {self.card_bg}; border-radius: 16px; border: 1px solid #e2e8f0;")
        self.status_card.setFixedHeight(70)
        self.status_layout = QHBoxLayout(self.status_card)
        self.status_layout.setContentsMargins(20, 0, 20, 0)
        
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #cbd5e1; font-size: 20px;")
        self.status_layout.addWidget(self.status_dot)
        
        self.status_text = QLabel("OFFLINE")
        self.status_text.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {self.text_dim};")
        self.status_layout.addWidget(self.status_text)
        self.status_layout.addStretch()
        
        self.engine_tag = QLabel("V3.0 CORE")
        self.engine_tag.setStyleSheet(f"background-color: #f1f5f9; padding: 5px 12px; border-radius: 8px; font-weight: bold; color: {self.accent_main}; font-size: 11px;")
        self.status_layout.addWidget(self.engine_tag)
        
        self.video_container.addWidget(self.status_card)
        self.main_layout.addLayout(self.video_container)

        # --- RIGHT SIDE: Sidebar ---
        self.sidebar_widget = QFrame()
        self.sidebar_widget.setFixedWidth(320)
        self.sidebar_widget.setStyleSheet(f"""
            QFrame {{
                background-color: {self.card_bg};
                border-radius: 28px;
                border: 1px solid #e2e8f0;
            }}
        """)
        self.sidebar_layout = QVBoxLayout(self.sidebar_widget)
        self.sidebar_layout.setContentsMargins(30, 40, 30, 40)
        self.sidebar_layout.setSpacing(20)

        # Title Section
        self.logo_label = QLabel("VisionAI")
        self.logo_label.setStyleSheet(f"font-size: 36px; font-weight: 900; color: {self.accent_main}; border: none;")
        self.sidebar_layout.addWidget(self.logo_label)
        
        self.sidebar_layout.addSpacing(40)

        # Control Group
        self.start_btn = QPushButton("LAUNCH ENGINE")
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.accent_main}; color: white; border: none;
            }}
            QPushButton:hover {{
                background-color: #4f46e5;
            }}
            QPushButton:pressed {{
                background-color: #4338ca;
            }}
        """)
        self.start_btn.clicked.connect(self.start_camera)
        self.sidebar_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("HALT SYSTEM")
        self.stop_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #f8fafc; color: {self.text_dim}; border: 2px solid #e2e8f0;
            }}
            QPushButton:hover {{
                background-color: {self.danger_color}; color: white; border: none;
            }}
        """)
        self.stop_btn.clicked.connect(self.stop_camera)
        self.stop_btn.setEnabled(False)
        self.sidebar_layout.addWidget(self.stop_btn)

        self.sidebar_layout.addSpacing(30)

        # Registration Section
        self.reg_label = QLabel("IDENTITY REGISTRATION")
        self.reg_label.setStyleSheet(f"font-size: 11px; font-weight: 800; color: {self.text_dim}; letter-spacing: 1px;")
        self.sidebar_layout.addWidget(self.reg_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter Full Name...")
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: #f8fafc;
                border: 2px solid #e2e8f0;
                border-radius: 10px;
                padding: 10px;
                color: {self.text_main};
            }}
            QLineEdit:focus {{
                border: 2px solid {self.accent_main};
            }}
        """)
        self.sidebar_layout.addWidget(self.name_input)

        self.reg_btn = QPushButton("CAPTURE & SECURE")
        self.reg_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent; color: {self.accent_main}; border: 2px solid {self.accent_main};
            }}
            QPushButton:hover {{
                background-color: {self.accent_main}; color: white;
            }}
        """)
        self.reg_btn.clicked.connect(self.register_face)
        self.sidebar_layout.addWidget(self.reg_btn)

        self.sidebar_layout.addStretch()
        
        # Info Card
        self.info_card = QFrame()
        self.info_card.setStyleSheet("background-color: #eff6ff; border-radius: 15px; border: none;")
        self.info_layout = QVBoxLayout(self.info_card)
        self.info_text = QLabel("Neural engine active. Recognition and emotion analysis running at high priority.")
        self.info_text.setWordWrap(True)
        self.info_text.setStyleSheet(f"font-size: 11px; line-height: 15px; color: #1e40af; font-weight: 500;")
        self.info_layout.addWidget(self.info_text)
        self.sidebar_layout.addWidget(self.info_card)
        
        # Footer
        footer = QLabel("PREMIUM EDITION")
        footer.setStyleSheet(f"font-size: 10px; color: {self.text_dim}; font-weight: 900; letter-spacing: 1px; border: none;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sidebar_layout.addWidget(footer)

        self.main_layout.addWidget(self.sidebar_widget)

    def start_camera(self):
        self.thread = VideoThread()
        self.thread.change_pixmap_signal.connect(self.update_image)
        self.thread.status_signal.connect(self.update_status)
        self.thread.registration_result_signal.connect(self.on_registration_finished)
        self.thread.start()
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status_dot.setStyleSheet(f"color: {self.success_color}; font-size: 20px;")
        self.status_text.setText("SYSTEM ACTIVE")
        self.status_text.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {self.success_color};")

    def stop_camera(self):
        if self.thread:
            # 1. Disconnect signals so no more frames are processed
            try:
                self.thread.change_pixmap_signal.disconnect(self.update_image)
            except:
                pass
            
            # 2. Stop the thread
            self.thread.stop()
            self.thread = None
        
        # 3. Explicitly reset the UI to the initial state
        self.video_label.clear() # Removes the frozen frame
        self.video_label.setPixmap(QPixmap()) # Ensures no hidden pixmap remains
        self.video_label.setText("SYSTEM READY") # Restores the standby text
        
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status_dot.setStyleSheet("color: #cbd5e1; font-size: 20px;")
        self.status_text.setText("OFFLINE")
        self.status_text.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {self.text_dim};")

    def register_face(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Input Error", "Please enter a name first.")
            return
        
        if not self.thread or not self.thread.isRunning():
            QMessageBox.warning(self, "Camera Error", "Camera must be running to register a face.")
            return

        self.status_text.setText(f"SECURING: {name}")
        self.thread.request_registration(name)

    @pyqtSlot(bool, str)
    def on_registration_finished(self, success, name):
        if success:
            QMessageBox.information(self, "Success", f"Identity Secured: {name}")
            self.name_input.clear()
            self.status_text.setText("SYSTEM ACTIVE")
        else:
            QMessageBox.critical(self, "Scan Error", "Face detection failed. Ensure clear visibility.")
            self.status_text.setText("SYSTEM ACTIVE")

    @pyqtSlot(str)
    def update_status(self, status):
        pass

    @pyqtSlot(QImage)
    def update_image(self, qt_img):
        self.video_label.setPixmap(QPixmap.fromImage(qt_img))

    def closeEvent(self, event):
        if self.thread:
            self.thread.stop()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FaceApp()
    window.show()
    sys.exit(app.exec())
