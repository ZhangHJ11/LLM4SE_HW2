import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QListWidget, QLabel, QFileDialog, QListWidgetItem, QComboBox, QLineEdit, QMessageBox, QMenu, QSlider, QCheckBox
)
from PyQt5.QtGui import QPixmap, QImage, QIcon
from PyQt5.QtCore import Qt
from PIL import Image, ImageOps
from watermark import add_text_watermark, add_image_watermark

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
        self.list_widget.itemClicked.connect(self.update_preview)  # 绑定点击
        layout.addWidget(self.list_widget, 2)

        # 右侧：操作区
        right = QVBoxLayout()
        # 预览区
        self.preview_label = QLabel('预览')
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setFixedSize(320, 320)
        right.addWidget(self.preview_label)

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

        # 水印类型选择
        right.addWidget(QLabel('水印类型:'))
        self.watermark_type = QComboBox()
        self.watermark_type.addItems(['无', '文本水印', '图片水印'])
        self.watermark_type.currentIndexChanged.connect(self.update_watermark_ui)
        right.addWidget(self.watermark_type)

        # --- 水印位置预设按钮 ---
        right.addWidget(QLabel('水印位置:'))
        self.position_preset = 'bottom_right'  # 默认右下
        self.position_buttons = {}
        pos_layout = QHBoxLayout()
        for key, label in [
            ('top_left', '左上'),
            ('top_right', '右上'),
            ('bottom_left', '左下'),
            ('bottom_right', '右下'),
            ('center', '中间')
        ]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, k=key: self.set_watermark_position_preset(k))
            self.position_buttons[key] = btn
            pos_layout.addWidget(btn)
        right.addLayout(pos_layout)
        self.update_position_buttons()
        # --- end ---

        # 文本水印控件
        self.text_watermark_edit = QLineEdit()
        self.text_watermark_edit.setPlaceholderText('输入水印文本')
        self.text_opacity_label = QLabel('文本透明度:')
        self.text_opacity_slider = QSlider(Qt.Horizontal)
        self.text_opacity_slider.setRange(0, 100)
        self.text_opacity_slider.setValue(50)
        text_opacity_layout = QHBoxLayout()
        text_opacity_layout.addWidget(self.text_opacity_slider)
        right.addWidget(self.text_watermark_edit)
        right.addWidget(self.text_opacity_label)
        right.addLayout(text_opacity_layout)

        # 图片水印控件
        self.img_wm_btn = QPushButton('选择水印图片')
        self.img_wm_btn.clicked.connect(self.select_watermark_image)
        self.img_wm_path = ''
        self.img_opacity_label = QLabel('图片透明度:')
        self.img_opacity_slider = QSlider(Qt.Horizontal)
        self.img_opacity_slider.setRange(0, 100)
        self.img_opacity_slider.setValue(50)
        img_opacity_layout = QHBoxLayout()
        img_opacity_layout.addWidget(self.img_opacity_slider)
        self.img_scale_label = QLabel('缩放比例:')
        self.img_scale_slider = QSlider(Qt.Horizontal)
        self.img_scale_slider.setRange(10, 200)
        self.img_scale_slider.setValue(100)
        right.addWidget(self.img_wm_btn)
        right.addWidget(self.img_opacity_label)
        right.addLayout(img_opacity_layout)
        right.addWidget(self.img_scale_label)
        right.addWidget(self.img_scale_slider)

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

        self.update_watermark_ui()
        self.list_widget.setCurrentRow(0)
        self.update_preview()

    def set_watermark_position_preset(self, preset):
        self.position_preset = preset
        self.update_position_buttons()
        self.update_preview()

    def update_position_buttons(self):
        for k, btn in self.position_buttons.items():
            btn.setChecked(k == self.position_preset)

    def update_watermark_ui(self):
        t = self.watermark_type.currentText()
        # 文本水印控件
        self.text_watermark_edit.setVisible(t == '文本水印')
        self.text_opacity_label.setVisible(t == '文本水印')
        self.text_opacity_slider.setVisible(t == '文本水印')
        # 图片水印控件
        self.img_wm_btn.setVisible(t == '图片水印')
        self.img_opacity_label.setVisible(t == '图片水印')
        self.img_opacity_slider.setVisible(t == '图片水印')
        self.img_scale_label.setVisible(t == '图片水印')
        self.img_scale_slider.setVisible(t == '图片水印')
        self.update_preview()  # 实时刷新预览

    def update_preview(self):
        # 获取当前选中图片
        row = self.list_widget.currentRow()
        if row < 0 or row >= len(self.image_paths):
            self.preview_label.clear()
            self.preview_label.setText('预览')
            return
        img_path = self.image_paths[row]
        try:
            print(f"[DEBUG] 打开图片: {img_path}")
            img = Image.open(img_path)
            img = ImageOps.exif_transpose(img)  # 修正方向
            print(f"[DEBUG] 原始图片尺寸: {img.size}, 模式: {img.mode}")
            exif = img.getexif()
            orientation = exif.get(0x0112, None) if exif else None
            print(f"[DEBUG] EXIF orientation: {orientation}")
            watermark_type = self.watermark_type.currentText()
            text_watermark = self.text_watermark_edit.text().strip()
            text_opacity = self.text_opacity_slider.value() / 100
            img_watermark = self.img_wm_path
            img_opacity = self.img_opacity_slider.value() / 100
            img_scale = self.img_scale_slider.value() / 100
            if watermark_type == '文本水印' and text_watermark:
                img = add_text_watermark(img, text_watermark, opacity=text_opacity, position_preset=self.position_preset)
            elif watermark_type == '图片水印' and img_watermark:
                wm_img = Image.open(img_watermark)
                wm_img = ImageOps.exif_transpose(wm_img)  # 修正水印方向
                print(f"[DEBUG] 水印图片: {img_watermark}, 尺寸: {wm_img.size}, 模式: {wm_img.mode}")
                wm_exif = wm_img.getexif()
                wm_orientation = wm_exif.get(0x0112, None) if wm_exif else None
                print(f"[DEBUG] 水印EXIF orientation: {wm_orientation}")
                img = add_image_watermark(img, wm_img, opacity=img_opacity, scale=img_scale, position_preset=self.position_preset)
            # 缩放预览
            preview_img = img.copy()
            preview_img.thumbnail((320, 320))
            if preview_img.mode != 'RGBA':
                preview_img = preview_img.convert('RGBA')
            data = preview_img.tobytes('raw', 'RGBA')
            qimg = QImage(data, preview_img.width, preview_img.height, QImage.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qimg)
            self.preview_label.setPixmap(pixmap)
        except Exception as e:
            print(f"[ERROR] 预览失败: {e}")
            self.preview_label.setText('预览失败')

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
        self.update_preview()

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, '选择输出文件夹')
        if folder:
            self.output_folder = folder
            self.output_label.setText(folder)

    def select_watermark_image(self):
        path, _ = QFileDialog.getOpenFileName(self, '选择水印图片', '', 'Images (*.png *.jpg *.jpeg)')
        if path:
            self.img_wm_path = path
            self.update_preview()

    def export_images(self):
        if not self.image_paths:
            QMessageBox.warning(self, '提示', '请先导入图片')
            return
        if not self.output_folder:
            QMessageBox.warning(self, '提示', '请选择输出文件夹')
            return
        for p in self.image_paths:
            if os.path.abspath(os.path.dirname(p)) == os.path.abspath(self.output_folder):
                QMessageBox.warning(self, '错误', '禁止导出到原文件夹: ' + self.output_folder)
                return
        fmt = self.format_combo.currentText().lower()
        prefix = self.prefix_edit.text()
        suffix = self.suffix_edit.text()
        watermark_type = self.watermark_type.currentText()
        text_watermark = self.text_watermark_edit.text().strip()
        text_opacity = self.text_opacity_slider.value() / 100
        img_watermark = self.img_wm_path
        img_opacity = self.img_opacity_slider.value() / 100
        img_scale = self.img_scale_slider.value() / 100
        for p in self.image_paths:
            try:
                img = Image.open(p)
                img = ImageOps.exif_transpose(img)  # 修正方向
                if watermark_type == '文本水印' and text_watermark:
                    img = add_text_watermark(img, text_watermark, opacity=text_opacity, position_preset=self.position_preset)
                elif watermark_type == '图片水印' and img_watermark:
                    wm_img = Image.open(img_watermark)
                    wm_img = ImageOps.exif_transpose(wm_img)  # 修正水印方向
                    img = add_image_watermark(img, wm_img, opacity=img_opacity, scale=img_scale, position_preset=self.position_preset)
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
        self.update_preview()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
