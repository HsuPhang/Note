import os

from PySide6.QtCore import Qt, QPoint, QSize, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QTextEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame
)

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 处理打包后的路径
import sys
if getattr(sys, 'frozen', False):
    # 打包后的路径
    current_dir = os.path.join(os.path.dirname(sys.executable), '_internal', 'src')

# 加载字体函数
def load_fonts():
    try:
        print("Attempting to load fonts...")
        # 检查字体文件是否存在
        pingfang_path = os.path.join(current_dir, 'font', 'PingFang.ttf')
        sf_path = os.path.join(current_dir, 'font', 'SF.Pro.Rounded.otf')
        
        print(f"PingFang font path: {pingfang_path}")
        print(f"PingFang font exists: {os.path.exists(pingfang_path)}")
        print(f"SF Pro font path: {sf_path}")
        print(f"SF Pro font exists: {os.path.exists(sf_path)}")
        
        # 动态导入QFontDatabase，避免在模块级别导入导致崩溃
        from PySide6.QtGui import QFontDatabase
        font_db = QFontDatabase()
        
        # 加载PingFang字体（用于应用界面）
        if os.path.exists(pingfang_path):
            result = font_db.addApplicationFont(pingfang_path)
            print(f"PingFang font load result: {result}")
        else:
            print("PingFang font file not found")
        
        # 加载SF Pro Rounded字体（用于便签输入文字）
        if os.path.exists(sf_path):
            result = font_db.addApplicationFont(sf_path)
            print(f"SF Pro font load result: {result}")
        else:
            print("SF Pro font file not found")
        
        print("Font loading completed")
    except Exception as e:
        print(f"Font loading error: {e}")
        import traceback
        traceback.print_exc()

# 浅色系配色方案（和主窗口统一）
COLORS = [
    "#FFE4E1",  # 浅红
    "#E0FFFF",  # 浅蓝
    "#E8F5E9",  # 浅绿
    "#FFF9C4",  # 浅黄
    "#F3E5F5",  # 浅紫
    "#FFF3E0",  # 浅橙
    "#FFF8DC",  # 浅金
    "#E0CDCF",
    "#FFEFD5",
    "#FFF5EE",
    "#9CA8B8"
]

class NoteWindow(QWidget):
    # 信号：便签内容/位置变化时通知主窗口保存
    note_updated = Signal()
    # 信号：便签关闭时通知主窗口
    note_closed = Signal(str)

    def __init__(self, note_id, content="", x=100, y=100, color_index=0, font_size=14, font_family="PingFang SC, Microsoft YaHei"):
        super().__init__()
        self.note_id = note_id
        self.content = content
        self.color_index = color_index
        self.font_size = font_size
        # 固定英文字体为 SF Pro Rounded，中文使用偏好设置的字体
        self.font_family = f"SF Pro Rounded, {font_family}"
        self.drag_pos = QPoint()

        # 【关键修改】窗口标志：添加Qt.Window，确保最小化到任务栏正常
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Window  # 必须加，让系统识别为正常窗口
            | Qt.WindowMinimizeButtonHint  # 启用最小化功能
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(x, y, 273, 299)
        # 【添加】设置窗口图标
        self.setWindowIcon(QIcon(os.path.join(current_dir, 'image', 'stickies.png')))

        # 主容器（圆角纯色背景）
        self.container = QFrame(self)
        self.container.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS[color_index]};
                border-radius: 25px;
            }}
        """)
        self.container.setGeometry(0, 0, 273, 299)

        # 整体布局
        main_layout = QVBoxLayout(self.container)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(10)

        # 顶部按钮栏
        button_bar = QHBoxLayout()
        button_bar.setSpacing(8)
        button_bar.setAlignment(Qt.AlignLeft)

        # 关闭按钮
        self.close_btn = self._create_mac_button(
            bg_color="rgba(253, 81, 83, 1)",
            border_color="rgba(255, 33, 33, 1)"
        )
        self.close_btn.clicked.connect(self.close_note)
        button_bar.addWidget(self.close_btn)

        # 最小化按钮（已添加功能）
        self.min_btn = self._create_mac_button(
            bg_color="rgba(255, 189, 46, 1)",
            border_color="rgba(255, 150, 0, 1)"
        )
        self.min_btn.clicked.connect(self.showMinimized)  # 最小化到任务栏
        button_bar.addWidget(self.min_btn)

        # 最大化按钮（预留扩展）
        self.max_btn = self._create_mac_button(
            bg_color="rgba(40, 201, 65, 1)",
            border_color="rgba(0, 180, 0, 1)"
        )
        button_bar.addWidget(self.max_btn)

        main_layout.addLayout(button_bar)

        # 文本编辑区
        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(content)
        self.text_edit.setStyleSheet(f"QTextEdit {{ background-color: transparent; border: none; font-family: {self.font_family}; font-size: {self.font_size}px; color: #333; }} QTextEdit:focus {{ outline: none; }}")
        self.text_edit.textChanged.connect(self.on_content_changed)
        main_layout.addWidget(self.text_edit)

    # 创建mac风格圆形按钮
    @staticmethod
    def _create_mac_button(bg_color, border_color, icon_path=None):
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

        # 悬停显示图标
        if icon_path:
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(0, 0))
            btn.enterEvent = lambda e: (btn.setIconSize(QSize(8, 8)), e.accept())
            btn.leaveEvent = lambda e: (btn.setIconSize(QSize(0, 0)), e.accept())
        return btn

    # 窗口拖拽逻辑
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()
            self.on_content_changed()

    # 内容变化通知主窗口
    def on_content_changed(self):
        self.content = self.text_edit.toPlainText()
        self.note_updated.emit()

    # 关闭便签
    def close_note(self):
        self.note_closed.emit(self.note_id)
        self.close()