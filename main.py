import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QListWidget, QLabel, QFileDialog, QListWidgetItem, QComboBox, QLineEdit, QMessageBox, QMenu
)
from PyQt5.QtGui import QPixmap, QImage, QIcon
from PIL import Image

SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png']

class ImageItem(QListWidgetItem):
    def __init__(self, img_path):
        super().__init__()
        self.img_path = img_path
        self.setText(os.path.basename(img_path))
        thumb = self.make_thumbnail(img_path)
        if thumb:
            self.setIcon(QIcon(thumb))

    def make_thumbnail(self, path, size=(64, 64)):
        try:
            img = Image.open(path)
            img.thumbnail(size)
            if img.mode in ("RGBA", "LA"):
                bg = Image.new("RGBA", img.size, (255,255,255,0))
                bg.paste(img, (0,0), img)
                img = bg
            img = img.convert('RGBA')
            data = img.tobytes("raw", "RGBA")
            qimg = QImage(data, img.width, img.height, QImage.Format_RGBA8888)
            return QPixmap.fromImage(qimg)
        except Exception:
            return None

class ImageListWidget(QListWidget):
    def __init__(self, parent=None, drop_callback=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.drop_callback = drop_callback

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls() and self.drop_callback:
            paths = [u.toLocalFile() for u in event.mimeData().urls()]
            self.drop_callback(paths)
            event.acceptProposedAction()
        else:
            event.ignore()

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('图片批量处理工具')
        self.resize(800, 500)
        self.image_paths = []
        self.output_folder = ''
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        # 左侧：图片列表
        self.list_widget = ImageListWidget(drop_callback=self.handle_drop_paths)
        layout.addWidget(self.list_widget, 2)

        # 右侧：操作区
        right = QVBoxLayout()
        # 改为带菜单的导入按钮
        btn_import = QPushButton('导入图片/文件夹')
        menu = QMenu()
        act_img = menu.addAction('导入图片')
        act_folder = menu.addAction('导入文件夹')
        btn_import.setMenu(menu)
        act_img.triggered.connect(self.import_images)
        act_folder.triggered.connect(self.import_folder)
        right.addWidget(btn_import)

        # 输出格式选择
        self.format_combo = QComboBox()
        self.format_combo.addItems(['JPEG', 'PNG'])
        right.addWidget(QLabel('输出格式:'))
        right.addWidget(self.format_combo)

        # 输出文件夹选择
        btn_output = QPushButton('选择输出文件夹')
        btn_output.clicked.connect(self.select_output_folder)
        right.addWidget(btn_output)
        self.output_label = QLabel('未选择')
        right.addWidget(self.output_label)

        # 命名规则
        right.addWidget(QLabel('导出命名规则:'))
        self.prefix_edit = QLineEdit()
        self.prefix_edit.setPlaceholderText('前缀(可选)')
        self.suffix_edit = QLineEdit()
        self.suffix_edit.setPlaceholderText('后缀(可选)')
        right.addWidget(self.prefix_edit)
        right.addWidget(self.suffix_edit)

        # 导出按钮
        btn_export = QPushButton('导出图片')
        btn_export.clicked.connect(self.export_images)
        right.addWidget(btn_export)
        right.addStretch()
        layout.addLayout(right, 1)

    def import_images(self):
        files, _ = QFileDialog.getOpenFileNames(self, '选择图片', '', 'Images (*.png *.jpg *.jpeg)')
        self.add_images_from_paths(files)

    def import_folder(self):
        dirs = QFileDialog.getExistingDirectory(self, '选择文件夹')
        paths = []
        if dirs:
            for root, _, fs in os.walk(dirs):
                for f in fs:
                    ext = os.path.splitext(f)[1].lower()
                    if ext in SUPPORTED_FORMATS:
                        paths.append(os.path.join(root, f))
        self.add_images_from_paths(paths)

    def add_images_from_paths(self, paths):
        added = 0
        for p in paths:
            ext = os.path.splitext(p)[1].lower()
            if ext in SUPPORTED_FORMATS and p not in self.image_paths:
                self.image_paths.append(p)
                self.list_widget.addItem(ImageItem(p))
                added += 1
        if added == 0 and paths:
            QMessageBox.warning(self, '提示', '未发现新图片或格式不支持')

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, '选择输出文件夹')
        if folder:
            self.output_folder = folder
            self.output_label.setText(folder)

    def export_images(self):
        if not self.image_paths:
            QMessageBox.warning(self, '提示', '请先导入图片')
            return
        if not self.output_folder:
            QMessageBox.warning(self, '提示', '请选择输出文件夹')
            return
        # 禁止导出到原文件夹
        for p in self.image_paths:
            if os.path.abspath(os.path.dirname(p)) == os.path.abspath(self.output_folder):
                QMessageBox.warning(self, '错误', '禁止导出到原文件夹: ' + self.output_folder)
                return
        fmt = self.format_combo.currentText().lower()
        prefix = self.prefix_edit.text()
        suffix = self.suffix_edit.text()
        for p in self.image_paths:
            try:
                img = Image.open(p)
                base = os.path.splitext(os.path.basename(p))[0]
                ext = '.jpg' if fmt == 'jpeg' else '.png'
                out_name = f"{prefix}{base}{suffix}{ext}"
                out_path = os.path.join(self.output_folder, out_name)
                if fmt == 'jpeg':
                    img = img.convert('RGB')
                img.save(out_path, fmt.upper())
            except Exception as e:
                QMessageBox.warning(self, '导出失败', f'{os.path.basename(p)}: {e}')
        QMessageBox.information(self, '完成', '图片导出完成！')

    def handle_drop_paths(self, paths):
        all_paths = []
        for p in paths:
            if os.path.isdir(p):
                for root, _, fs in os.walk(p):
                    for f in fs:
                        ext = os.path.splitext(f)[1].lower()
                        if ext in SUPPORTED_FORMATS:
                            all_paths.append(os.path.join(root, f))
            else:
                ext = os.path.splitext(p)[1].lower()
                if ext in SUPPORTED_FORMATS:
                    all_paths.append(p)
        self.add_images_from_paths(all_paths)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
