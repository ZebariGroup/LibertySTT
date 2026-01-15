import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QLabel, QPushButton, QComboBox, QTextEdit, QSystemTrayIcon,
                             QMenu, QAction, QHBoxLayout, QGroupBox, QCheckBox)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor, QPixmap
import os
import logging

logger = logging.getLogger("LibertySTT")

class StatusIndicator(QMainWindow):
    """Main GUI window for LibertySTT status and control"""
    
    # Signals
    model_changed = pyqtSignal(str)
    auto_paste_changed = pyqtSignal(bool)
    quit_requested = pyqtSignal()
    record_pressed = pyqtSignal()
    record_released = pyqtSignal()
    
    def __init__(self, config=None):
        super().__init__()
        self.config = config
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("LibertySTT")
        self.setMinimumSize(450, 500)
        
        # Set window to stay on top
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(15)
        central_widget.setLayout(layout)
        
        # Title
        title_layout = QHBoxLayout()
        title = QLabel("🎤 LibertySTT")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title_layout.addWidget(title)
        title_layout.addStretch()
        
        self.version_label = QLabel("v1.0.0")
        self.version_label.setStyleSheet("color: gray;")
        title_layout.addWidget(self.version_label)
        layout.addLayout(title_layout)
        
        # Status indicator
        status_group = QGroupBox("Current Status")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont()
        status_font.setPointSize(12)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet("padding: 15px; background-color: #2ecc71; color: white; border-radius: 8px;")
        status_layout.addWidget(self.status_label)
        
        # Manual Record Button
        self.record_btn = QPushButton("Hold to Record (Manual)")
        self.record_btn.setStyleSheet("padding: 10px; font-weight: bold;")
        self.record_btn.pressed.connect(self.on_record_pressed)
        self.record_btn.released.connect(self.on_record_released)
        status_layout.addWidget(self.record_btn)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # Settings
        settings_group = QGroupBox("Settings")
        settings_layout = QVBoxLayout()
        
        # Model Selection
        model_row = QHBoxLayout()
        model_label = QLabel("Whisper Model:")
        self.model_combo = QComboBox()
        self.model_combo.addItems(["tiny", "base", "small", "medium", "large"])
        if self.config:
            self.model_combo.setCurrentText(self.config.get("model", "base"))
        self.model_combo.currentTextChanged.connect(self.on_model_changed)
        model_row.addWidget(model_label)
        model_row.addWidget(self.model_combo)
        settings_layout.addLayout(model_row)
        
        # Auto-paste Toggle
        self.autopaste_check = QCheckBox("Auto-inject text after transcription")
        if self.config:
            self.autopaste_check.setChecked(self.config.get("auto_paste", True))
        self.autopaste_check.toggled.connect(self.on_autopaste_toggled)
        settings_layout.addWidget(self.autopaste_check)
        
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # Transcription display
        transcript_group = QGroupBox("Status & Transcription")
        transcript_layout = QVBoxLayout()
        
        self.status_mini_log = QLabel("Ready")
        self.status_mini_log.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        transcript_layout.addWidget(self.status_mini_log)
        
        self.transcript_text = QTextEdit()
        self.transcript_text.setReadOnly(True)
        self.transcript_text.setPlaceholderText("Hold Ctrl+Shift and speak...")
        self.transcript_text.setStyleSheet("background-color: #f8f9fa; border: 1px solid #dee2e6;")
        transcript_layout.addWidget(self.transcript_text)
        
        transcript_group.setLayout(transcript_layout)
        layout.addWidget(transcript_group)
        
        # Instructions
        instructions = QLabel(
            "⌨️ **Hotkeys:**\n"
            "• Hold **Ctrl + Shift** to record\n"
            "• Release to transcribe and type"
        )
        instructions.setTextFormat(Qt.MarkdownText)
        instructions.setStyleSheet("color: #555; background-color: #e9ecef; padding: 10px; border-radius: 5px;")
        layout.addWidget(instructions)
        
        # Bottom Buttons
        bottom_layout = QHBoxLayout()
        
        logs_btn = QPushButton("Open Logs")
        logs_btn.clicked.connect(self.open_logs)
        bottom_layout.addWidget(logs_btn)
        
        hide_btn = QPushButton("Minimize to Tray")
        hide_btn.clicked.connect(self.hide)
        bottom_layout.addWidget(hide_btn)
        
        quit_btn = QPushButton("Quit")
        quit_btn.clicked.connect(self.on_quit)
        quit_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold;")
        bottom_layout.addWidget(quit_btn)
        
        layout.addLayout(bottom_layout)
        
        # System tray icon
        self.setup_tray_icon()
        
    def setup_tray_icon(self):
        """Setup system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Try to use project icon first
        project_icon_path = os.path.join(os.path.dirname(__file__), "icon.svg")
        icon = QIcon(project_icon_path)
        
        # Fallback to system theme icon
        if icon.isNull():
            icon = QIcon.fromTheme("audio-input-microphone")
            
        # Last resort: Create a colored square
        if icon.isNull():
            pixmap = QPixmap(16, 16)
            pixmap.fill(QColor("#e74c3c"))
            icon = QIcon(pixmap)
            
        self.tray_icon.setIcon(icon)
        self.setWindowIcon(icon)
        
        # Create menu for tray icon
        tray_menu = QMenu()
        show_action = QAction("Open LibertySTT", self)
        show_action.triggered.connect(self.show_and_raise)
        
        settings_menu = tray_menu.addMenu("Quick Model")
        for m in ["tiny", "base", "small"]:
            act = QAction(m, self)
            act.triggered.connect(lambda checked, model=m: self.model_combo.setCurrentText(model))
            settings_menu.addAction(act)
            
        tray_menu.addSeparator()
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.on_quit)
        
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.setToolTip("LibertySTT - Hold Ctrl+Shift to speak")
        self.tray_icon.show()
    
    def show_and_raise(self):
        self.show()
        self.activateWindow()
        self.raise_()
        
    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.show_and_raise()
    
    def set_status_recording(self):
        self.status_label.setText("🔴 RECORDING...")
        self.status_label.setStyleSheet("padding: 15px; background-color: #e74c3c; color: white; border-radius: 8px;")
    
    def set_status_processing(self):
        self.status_label.setText("⚙️ PROCESSING...")
        self.status_label.setStyleSheet("padding: 15px; background-color: #f39c12; color: white; border-radius: 8px;")
    
    def set_status_ready(self):
        self.status_label.setText("✓ READY")
        self.status_label.setStyleSheet("padding: 15px; background-color: #2ecc71; color: white; border-radius: 8px;")
        
    def set_status_hotkey_test(self, text: str):
        """Temporary status for testing hotkey"""
        self.status_label.setText(text)
        self.status_label.setStyleSheet("padding: 15px; background-color: #3498db; color: white; border-radius: 8px;")
        QTimer.singleShot(1000, self.set_status_ready)
    
    def set_status_error(self, message: str = "Error"):
        self.status_label.setText(f"❌ {message}")
        self.status_label.setStyleSheet("padding: 15px; background-color: #c0392b; color: white; border-radius: 8px;")
    
    def show_transcription(self, text: str):
        self.transcript_text.setPlainText(text)
        # Move cursor to end
        self.transcript_text.moveCursor(self.transcript_text.textCursor().End)
    
    def update_mini_log(self, text: str):
        """Update the small status text"""
        self.status_mini_log.setText(text)
        logger.info(f"GUI Log: {text}")
    
    def on_model_changed(self, model_name: str):
        self.model_changed.emit(model_name)
        
    def on_autopaste_toggled(self, checked: bool):
        self.auto_paste_changed.emit(checked)
    
    def on_record_pressed(self):
        self.record_pressed.emit()
        
    def on_record_released(self):
        self.record_released.emit()
    
    def open_logs(self):
        log_path = os.path.expanduser("~/.local/share/libertystt/libertystt.log")
        if os.path.exists(log_path):
            import subprocess
            subprocess.Popen(['xdg-open', log_path])

    def on_quit(self):
        self.quit_requested.emit()
    
    def closeEvent(self, event):
        """Minimize to tray instead of closing when 'X' is clicked"""
        if self.tray_icon.isVisible():
            event.ignore()
            self.hide()
            self.tray_icon.showMessage(
                "LibertySTT",
                "Application minimized to tray. Hold Ctrl+Shift to record.",
                QSystemTrayIcon.Information,
                2000
            )
        else:
            event.accept()

def create_gui(config=None):
    app = QApplication(sys.argv)
    app.setApplicationName("LibertySTT")
    app.setQuitOnLastWindowClosed(False) # Keep running when window is hidden
    window = StatusIndicator(config=config)
    return app, window

