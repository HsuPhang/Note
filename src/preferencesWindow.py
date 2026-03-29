import os
import json
from PySide6.QtCore import Qt, Signal, QPoint
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFrame,
    QLabel, QComboBox, QCheckBox, QSlider, QGroupBox
)

from subWindow import COLORS

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 处理打包后的路径
import sys

if getattr(sys, 'frozen', False):
    # 打包后的路径
    current_dir = os.path.join(os.path.dirname(sys.executable), '_internal', 'src')

# 配置文件路径
CONFIG_FILE = "preferences.json"

# 默认配置
DEFAULT_PREFERENCES = {
    "theme": "light",
    "font_size": 14,
    "font_family": "SF Pro Display, PingFang SC, Microsoft YaHei",
    "default_color_index": 0,
    "always_on_top": True,
    "auto_load_notes": True
}


# 加载偏好设置
def load_preferences():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return DEFAULT_PREFERENCES
    return DEFAULT_PREFERENCES


class PreferencesWindow(QWidget):
    # 信号：窗口关闭时发射
    finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.drag_pos = QPoint()
        self.setWindowTitle("偏好设置")
        self.setGeometry(300, 300, 273, 299)
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.Window
            | Qt.WindowMinimizeButtonHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowIcon(QIcon(os.path.join(current_dir, 'image', 'stickies.png')))
        # 加载字体
        from PySide6.QtGui import QFont, QFontDatabase
        font_db = QFontDatabase()
        try:
            # 加载PingFang字体（用于应用界面）
            font_db.addApplicationFont(os.path.join(current_dir, 'font', 'PingFang.ttf'))
        except Exception as e:
            print(f"Font loading error: {e}")
        # 设置应用界面字体为PingFang
        font = QFont("PingFang", 14)
        self.setFont(font)

        # 主容器
        self.container = QFrame(self)
        self.container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 224, 224, 1);
                border-radius: 25px;
                box-shadow: 3px -1px 8px rgba(0, 0, 0, 0.25);
            }
        """)
        self.container.setGeometry(0, 0, 273, 299)

        # 整体布局
        main_layout = QVBoxLayout(self.container)
        main_layout.setContentsMargins(20, 20, 20, 20)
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
        close_btn.clicked.connect(self.close)
        button_bar.addWidget(close_btn)

        # 最小化按钮
        min_btn = self._create_mac_button(
            bg_color="rgba(255, 189, 46, 1)",
            border_color="rgba(255, 150, 0, 1)"
        )
        min_btn.clicked.connect(self.showMinimized)
        button_bar.addWidget(min_btn)

        main_layout.addLayout(button_bar)

        # 偏好设置内容
        self._create_preferences_content(main_layout)

        # 底部按钮
        self._create_bottom_buttons(main_layout)

        # 加载配置
        self.preferences = self.load_preferences()
        self._update_ui_from_preferences()

    def _create_mac_button(self, bg_color, border_color, icon_path=None):
        btn = QPushButton()
        btn.setFixedSize(12, 12)
        btn.setStyleSheet(
            f"QPushButton {{ background-color: {bg_color}; border: 1px solid {border_color}; border-radius: 6px; }}")
        btn.setCursor(Qt.PointingHandCursor)
        if icon_path:
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(Qt.QSize(0, 0))
            btn.enterEvent = lambda e: (btn.setIconSize(Qt.QSize(8, 8)), e.accept())
            btn.leaveEvent = lambda e: (btn.setIconSize(Qt.QSize(0, 0)), e.accept())
        return btn

    def _create_preferences_content(self, layout):
        # 文字大小下拉
        font_size_group = QWidget()
        font_size_layout = QVBoxLayout(font_size_group)
        font_size_layout.setContentsMargins(0, 0, 0, 20)

        font_size_label = QLabel("文字大小")
        font_size_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #333;
                margin-bottom: 8px;
                font-weight: 500;
            }
        """)

        self.font_size_combo = QComboBox()
        # 🔥 修复：去掉黑块，极简干净箭头
        self.font_size_combo.setStyleSheet("""
            QComboBox {
                width: 200px;
                height: 32px;
                padding: 0 10px;
                margin-left: 20px;
                font-size: 14px;
                color: #333;
                background: #ffffff;
                border: 1px solid rgba(0, 0, 0, 0.15);
                border-radius: 8px;
                outline: none;
                cursor: pointer;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
            }
            QComboBox:hover {
                border-color: rgba(0, 0, 0, 0.25);
            }
            QComboBox:focus {
                border-color: rgba(0, 122, 255, 0.6);
                box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.15);
            }
            QComboBox::drop-down {
                width: 25px;
                border: none;
            }
            QComboBox::down-arrow {
                width: 8px;
                height: 8px;
                background-image: url(down.svg);
                background-repeat: no-repeat;
                background-position: center;
                border: none;
            }
            QComboBox QAbstractItemView {
                border: 1px solid rgba(0, 0, 0, 0.15);
                border-radius: 8px;
                background-color: #ffffff;
                padding: 4px;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                height: 30px;
                padding: 0 10px;
                border-radius: 4px;
                color: #333;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: rgba(0, 0, 0, 0.1);
                color: #333;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: rgba(0, 0, 0, 0.05);
            }
        """)
        # 添加字体大小选项
        self.font_size_combo.addItems([
            "12px",
            "14px",
            "16px",
            "18px",
            "20px",
            "22px",
            "24px"
        ])

        font_size_layout.addWidget(font_size_label)
        font_size_layout.addWidget(self.font_size_combo)
        layout.addWidget(font_size_group)

        # 字体样式下拉
        font_family_group = QWidget()
        font_family_layout = QVBoxLayout(font_family_group)
        font_family_layout.setContentsMargins(0, 0, 0, 20)

        font_family_label = QLabel("字体样式")
        font_family_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #333;
                margin-bottom: 8px;
                font-weight: 500;
            }
        """)

        self.font_family_combo = QComboBox()
        # 🔥 修复：去掉黑块，极简干净箭头

        self.font_family_combo.setStyleSheet("""
            QComboBox {
                width: 200px;
                height: 32px;
                padding: 0 10px;
                margin-left: 20px;
                font-size: 14px;
                color: #333;
                background: #ffffff;
                border: 1px solid rgba(0, 0, 0, 0.15);
                border-radius: 10px;
                outline: none;
                cursor: pointer;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
            }
            QComboBox:hover {
                border-color: rgba(0, 0, 0, 0.25);
            }
            QComboBox:focus {
                border-color: rgba(0, 122, 255, 0.6);
                box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.15);
            }
            QComboBox::drop-down {
                width: 25px;
                border: none;
            }
            QComboBox::down-arrow {
                width: 8px;
                height: 8px;
                background-image: url(down.svg);
                background-repeat: no-repeat;
                background-position: center;
                border: none;
            }
            QComboBox QAbstractItemView {
                border: 1px solid rgba(0, 0, 0, 0.15);
                border-radius: 8px;
                background-color: #ffffff;
                padding: 4px;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                height: 30px;
                padding: 0 10px;
                border-radius: 4px;
                color: #333;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: rgba(0, 0, 0, 0.1);
                color: #333;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: rgba(0, 0, 0, 0.05);
            }
        """)
        # 添加可用字体
        self.font_family_combo.addItems([
            "Microsoft YaHei",
            "SimSun",
            "PingFang SC",
            "Arial",
            "SF.Pro.Rounded.otf"
        ])

        font_family_layout.addWidget(font_family_label)
        font_family_layout.addWidget(self.font_family_combo)
        layout.addWidget(font_family_group)

    def _create_bottom_buttons(self, layout):
        # 移除底部按钮，与HTML代码保持一致
        pass

    def load_preferences(self):
        return load_preferences()

    def save_preferences(self):
        # 从字体大小下拉框中提取字体大小值
        font_size_text = self.font_size_combo.currentText()
        font_size = int(font_size_text.split('px')[0])

        self.preferences = {
            "font_size": font_size,
            "font_family": self.font_family_combo.currentText()
        }

        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.preferences, f)

    def _update_ui_from_preferences(self):
        # 字体
        font_family = self.preferences.get("font_family", "Microsoft YaHei")
        self.font_family_combo.setCurrentText(font_family)

        # 字体大小
        font_size = self.preferences.get("font_size", 14)
        # 找到对应的字体大小选项
        for i in range(self.font_size_combo.count()):
            if str(font_size) in self.font_size_combo.itemText(i):
                self.font_size_combo.setCurrentIndex(i)
                break

    # 窗口关闭时发射信号
    def close(self):
        # 保存偏好设置
        self.save_preferences()
        self.finished.emit()
        super().close()

    # 窗口拖拽
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()