import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton, 
                             QLabel, QFileDialog, QMessageBox, QProgressBar, QHBoxLayout, 
                             QSpinBox, QFrame, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QFont, QColor, QPalette
from moviepy import VideoFileClip

# 设置高分屏支持
if hasattr(Qt, 'AA_EnableHighDpiScaling'):
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

class ConvertThread(QThread):
    finished = pyqtSignal(bool, str)
    progress = pyqtSignal(int)

    def __init__(self, input_path, output_path, fps=10, scale=0.5):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.fps = fps
        self.scale = scale

    def run(self):
        try:
            original_clip = VideoFileClip(self.input_path)
            clip_to_process = original_clip
            
            # 缩放视频以减小体积
            if self.scale != 1.0:
                clip_to_process = original_clip.resized(self.scale)
            
            clip_to_process.write_gif(self.output_path, fps=self.fps, logger=None)
            
            # Close resources
            clip_to_process.close()
            original_clip.close()
            
            self.finished.emit(True, "转换成功！")
        except Exception as e:
            self.finished.emit(False, str(e))

class ModernButton(QPushButton):
    def __init__(self, text, parent=None, primary=False):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(40)
        font = QFont("Segoe UI", 10)
        font.setBold(True)
        self.setFont(font)
        
        if primary:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 5px 15px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:pressed {
                    background-color: #1f618d;
                }
                QPushButton:disabled {
                    background-color: #95a5a6;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #ecf0f1;
                    color: #2c3e50;
                    border: 1px solid #bdc3c7;
                    border-radius: 5px;
                    padding: 5px 15px;
                }
                QPushButton:hover {
                    background-color: #bdc3c7;
                }
                QPushButton:pressed {
                    background-color: #95a5a6;
                }
            """)

class MP4ToGIFApp(QWidget):
    def __init__(self):
        super().__init__()
        self.input_file = ""
        self.icon_path = r"d:\测试\公众号水文\20-MP4转gif\gif.png"
        self.initUI()

    def initUI(self):
        self.setWindowTitle('MP4转GIF转换器')
        self.setFixedSize(500, 450)
        self.setAcceptDrops(True)
        
        # 设置窗口图标
        if os.path.exists(self.icon_path):
            self.setWindowIcon(QIcon(self.icon_path))

        # 设置整体样式
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f6fa;
                font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
                color: #2c3e50;
            }
            QLabel {
                font-size: 14px;
            }
            QSpinBox {
                padding: 5px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
                font-size: 12px;
            }
            QProgressBar {
                border: none;
                background-color: #ecf0f1;
                border-radius: 5px;
                text-align: center;
                height: 10px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 5px;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)

        # 标题区域
        title_label = QLabel("MP4 转 GIF 工具", self)
        title_font = QFont("Segoe UI", 18, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        main_layout.addWidget(title_label)

        # 拖拽区域
        self.drop_area = QLabel(self)
        self.drop_area.setText("📂\n\n拖拽 MP4 文件到此处\n或点击下方按钮选择")
        self.drop_area.setAlignment(Qt.AlignCenter)
        self.drop_area.setStyleSheet("""
            QLabel {
                border: 2px dashed #bdc3c7;
                border-radius: 10px;
                background-color: white;
                color: #7f8c8d;
                font-size: 14px;
            }
            QLabel:hover {
                border-color: #3498db;
                background-color: #ebf5fb;
                color: #3498db;
            }
        """)
        self.drop_area.setFixedHeight(150)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 0)
        self.drop_area.setGraphicsEffect(shadow)
        
        main_layout.addWidget(self.drop_area)

        # 文件信息显示
        self.file_label = QLabel("未选择文件", self)
        self.file_label.setAlignment(Qt.AlignCenter)
        self.file_label.setStyleSheet("color: #7f8c8d; font-style: italic; margin-top: 5px;")
        main_layout.addWidget(self.file_label)

        # 参数设置区域
        settings_frame = QFrame(self)
        settings_frame.setStyleSheet("background-color: white; border-radius: 8px; padding: 10px;")
        settings_layout = QHBoxLayout(settings_frame)
        
        # FPS设置
        fps_layout = QVBoxLayout()
        fps_label = QLabel("帧率 (FPS):", self)
        fps_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(1, 60)
        self.fps_spin.setValue(10)
        fps_layout.addWidget(fps_label)
        fps_layout.addWidget(self.fps_spin)
        
        # 缩放设置
        scale_layout = QVBoxLayout()
        scale_label = QLabel("缩放比例 (%):", self)
        scale_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        self.scale_spin = QSpinBox()
        self.scale_spin.setRange(1, 100)
        self.scale_spin.setValue(50)
        scale_layout.addWidget(scale_label)
        scale_layout.addWidget(self.scale_spin)

        settings_layout.addLayout(fps_layout)
        settings_layout.addSpacing(20)
        settings_layout.addLayout(scale_layout)
        
        main_layout.addWidget(settings_frame)

        # 按钮区域
        btn_layout = QHBoxLayout()
        self.select_btn = ModernButton('选择文件', self, primary=False)
        self.select_btn.clicked.connect(self.selectFile)
        btn_layout.addWidget(self.select_btn)

        self.convert_btn = ModernButton('开始转换', self, primary=True)
        self.convert_btn.clicked.connect(self.startConversion)
        self.convert_btn.setEnabled(False)
        btn_layout.addWidget(self.convert_btn)
        
        main_layout.addLayout(btn_layout)

        # 进度条
        self.pbar = QProgressBar(self)
        self.pbar.hide()
        main_layout.addWidget(self.pbar)

        self.setLayout(main_layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            url = event.mimeData().urls()[0].toLocalFile()
            if url.lower().endswith('.mp4'):
                event.accept()
                self.drop_area.setStyleSheet("""
                    QLabel {
                        border: 2px dashed #3498db;
                        border-radius: 10px;
                        background-color: #ebf5fb;
                        color: #3498db;
                        font-size: 14px;
                    }
                """)
            else:
                event.ignore()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.resetDropAreaStyle()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        self.resetDropAreaStyle()
        if files:
            self.setFile(files[0])

    def resetDropAreaStyle(self):
        self.drop_area.setStyleSheet("""
            QLabel {
                border: 2px dashed #bdc3c7;
                border-radius: 10px;
                background-color: white;
                color: #7f8c8d;
                font-size: 14px;
            }
            QLabel:hover {
                border-color: #3498db;
                background-color: #ebf5fb;
                color: #3498db;
            }
        """)

    def selectFile(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择MP4文件", "", "Video Files (*.mp4)")
        if file_path:
            self.setFile(file_path)

    def setFile(self, file_path):
        self.input_file = file_path
        filename = os.path.basename(file_path)
        # 如果文件名太长，截断显示
        if len(filename) > 30:
            filename = filename[:15] + "..." + filename[-10:]
        self.file_label.setText(f"已选择: {filename}")
        self.file_label.setStyleSheet("color: #27ae60; font-weight: bold; margin-top: 5px;")
        self.convert_btn.setEnabled(True)

    def startConversion(self):
        if not self.input_file:
            return

        output_path, _ = QFileDialog.getSaveFileName(self, "保存GIF文件", 
                                                    os.path.splitext(self.input_file)[0] + ".gif", 
                                                    "GIF Files (*.gif)")
        if not output_path:
            return

        self.convert_btn.setEnabled(False)
        self.select_btn.setEnabled(False)
        self.pbar.show()
        self.pbar.setRange(0, 0) # 无限循环模式

        fps = self.fps_spin.value()
        scale = self.scale_spin.value() / 100.0

        self.thread = ConvertThread(self.input_file, output_path, fps, scale)
        self.thread.finished.connect(self.onFinished)
        self.thread.start()

    def onFinished(self, success, message):
        self.pbar.hide()
        self.convert_btn.setEnabled(True)
        self.select_btn.setEnabled(True)
        
        if success:
            QMessageBox.information(self, "完成", message)
            self.file_label.setText("转换完成！")
            self.file_label.setStyleSheet("color: #2980b9; font-weight: bold; margin-top: 5px;")
        else:
            QMessageBox.critical(self, "错误", f"转换失败: {message}")
            self.file_label.setText("转换失败")
            self.file_label.setStyleSheet("color: #c0392b; font-weight: bold; margin-top: 5px;")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    # 设置全局字体
    font = QFont("Segoe UI", 9)
    app.setFont(font)
    
    ex = MP4ToGIFApp()
    ex.show()
    sys.exit(app.exec_())
