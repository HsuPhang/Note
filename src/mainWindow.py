import ctypes  # 【新增】用于 Windows 任务栏图标识别
import json
import os

from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame
)

from subWindow import NoteWindow, COLORS, load_fonts
from preferencesWindow import PreferencesWindow, load_preferences

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 处理打包后的路径
import sys
if getattr(sys, 'frozen', False):
    # 打包后的路径
    current_dir = os.path.join(os.path.dirname(sys.executable), '_internal', 'src')

# 数据存储文件
DATA_FILE = "notes_data.json"
# 【新增】Windows应用ID，解决任务栏图标不显示问题
APP_ID = "my.sticky.note.app.v1.0"


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_pos = QPoint()
        self.notes = {}  # 存储所有便签窗口
        # 加载偏好设置
        self.preferences = load_preferences()

        self.setWindowTitle("便签")
        # 【关键修改】窗口标志，确保最小化正常
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Window
            | Qt.WindowMinimizeButtonHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(550, 336, 273, 290)
        # 【添加】设置窗口图标
        self.setWindowIcon(QIcon(os.path.join(current_dir, 'image', 'stickies.png')))

        # 主容器
        self.container = QFrame(self)
        self.container.setStyleSheet(f"QFrame {{ background-color: {COLORS[0]}; border-radius: 25px; }}")
        self.container.setGeometry(0, 0, 273, 290)

        # 整体布局
        main_layout = QVBoxLayout(self.container)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(15)

        # 顶部按钮栏
        button_bar = QHBoxLayout()
        button_bar.setSpacing(8)
        button_bar.setAlignment(Qt.AlignLeft)
        
        # 关闭按钮
        close_btn = self._create_mac_button(
            bg_color="rgba(253, 81, 83, 1)",
            border_color="rgba(255, 33, 33, 1)"
        )
        close_btn.clicked.connect(self.close_app)
        button_bar.addWidget(close_btn)
        
        # 最小化按钮
        min_btn = self._create_mac_button(
            bg_color="rgba(255, 189, 46, 1)",
            border_color="rgba(255, 150, 0, 1)"
        )
        min_btn.clicked.connect(self.showMinimized)
        button_bar.addWidget(min_btn)
        
        main_layout.addLayout(button_bar)

        # 按钮布局（居中）
        buttons_layout = QVBoxLayout()
        buttons_layout.setAlignment(Qt.AlignCenter)
        buttons_layout.setSpacing(15)

        # 新建便签按钮
        self.add_note_btn = QPushButton()
        self.add_note_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(200, 200, 200, 0.8);
                border-radius: 15px;
                padding: 12px 24px;
                font-size: 18px;
                color: #333;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 1); }
            QPushButton:pressed { background-color: rgba(240, 240, 240, 1); }
        """)
        self.add_note_btn.setIcon(QIcon(os.path.join(current_dir, 'image', 'square.and.pencil.svg')))
        self.add_note_btn.setIconSize(QSize(20, 20))
        self.add_note_btn.setText(" 新建便签")
        self.add_note_btn.setCursor(Qt.PointingHandCursor)
        self.add_note_btn.clicked.connect(self.create_new_note)

        # 偏好设置按钮
        self.preferences_btn = QPushButton()
        self.preferences_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(200, 200, 200, 0.8);
                border-radius: 15px;
                padding: 12px 24px;
                font-size: 18px;
                color: #333;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 1); }
            QPushButton:pressed { background-color: rgba(240, 240, 240, 1); }
        """)
        self.preferences_btn.setIcon(QIcon(os.path.join(current_dir, 'image', 'gear.svg')))
        self.preferences_btn.setIconSize(QSize(20, 20))
        self.preferences_btn.setText(" 偏好设置")
        self.preferences_btn.setCursor(Qt.PointingHandCursor)
        self.preferences_btn.clicked.connect(self.open_preferences)

        buttons_layout.addWidget(self.add_note_btn)
        buttons_layout.addWidget(self.preferences_btn)
        main_layout.addLayout(buttons_layout)

        # 启动时加载已保存的便签
        self.load_notes()

    # 创建mac风格按钮
    def _create_mac_button(self, bg_color, border_color, icon_path=None):
        btn = QPushButton()
        btn.setFixedSize(12, 12)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 6px;
            }}
        """)
        btn.setCursor(Qt.PointingHandCursor)
        if icon_path:
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(0, 0))
            btn.enterEvent = lambda e: (btn.setIconSize(QSize(8, 8)), e.accept())
            btn.leaveEvent = lambda e: (btn.setIconSize(QSize(0, 0)), e.accept())
        return btn

    # 窗口拖拽
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    # 新建便签
    def create_new_note(self):
        note_id = str(len(self.notes) + 1)
        color_index = len(self.notes) % len(COLORS)
        x = self.x() + 20
        y = self.y() + 20
        # 获取字体设置
        font_size = self.preferences.get("font_size", 14)
        font_family = self.preferences.get("font_family", "PingFang SC, Microsoft YaHei")
        # 创建便签窗口
        note = NoteWindow(note_id, "", x, y, color_index, font_size, font_family)
        # 绑定信号
        note.note_updated.connect(self.save_all_notes)
        note.note_closed.connect(self.on_note_closed)
        note.show()
        self.notes[note_id] = note
        self.save_all_notes()

    # 处理便签关闭
    def on_note_closed(self, note_id):
        if note_id in self.notes:
            del self.notes[note_id]
            self.save_all_notes()

    # 保存所有便签数据
    def save_all_notes(self):
        data = {}
        for nid, note in self.notes.items():
            data[nid] = {
                "content": note.content,
                "x": note.x(),
                "y": note.y(),
                "color_index": note.color_index
            }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)

    # 加载已保存的便签
    def load_notes(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    loaded_data = json.loads(content)
                else:
                    loaded_data = {}
            # 获取字体设置
            font_size = self.preferences.get("font_size", 14)
            font_family = self.preferences.get("font_family", "PingFang SC, Microsoft YaHei")
            for nid, data in loaded_data.items():
                note = NoteWindow(
                    nid,
                    data.get("content", ""),
                    data.get("x", 100),
                    data.get("y", 100),
                    data.get("color_index", 0),
                    font_size,
                    font_family
                )
                note.note_updated.connect(self.save_all_notes)
                note.note_closed.connect(self.on_note_closed)
                note.show()
                self.notes[nid] = note

    # 打开偏好设置
    def open_preferences(self):
        self.preferences_window = PreferencesWindow(self)
        # 连接信号，当偏好设置窗口关闭时重新加载偏好设置
        self.preferences_window.finished.connect(lambda: setattr(self, 'preferences', load_preferences()))
        self.preferences_window.show()

    # 关闭整个应用
    def close_app(self):
        for note in self.notes.values():
            note.close()
        self.close()
        QApplication.quit()


# 主程序入口
if __name__ == "__main__":
    print("Starting application...")
    print(f"Current directory: {os.getcwd()}")
    print(f"Current dir variable: {current_dir}")
    print(f"Image path: {os.path.join(current_dir, 'image', 'stickies.png')}")
    print(f"Icon exists: {os.path.exists(os.path.join(current_dir, 'image', 'stickies.png'))}")
    
    app = QApplication(sys.argv)
    # 【关键】Windows设置应用ID，解决任务栏显示Python默认图标的问题
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    # 设置全局应用图标
    app.setWindowIcon(QIcon(os.path.join(current_dir, 'image', 'stickies.png')))
    
    # 在 QApplication 创建之后加载字体
    load_fonts()
    
    print("Creating main window...")
    main_window = MainWindow()
    print("Showing main window...")
    main_window.show()
    print("Starting event loop...")
    sys.exit(app.exec())