from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPixmap, QPainter

class PreviewWidget(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedSize(320, 320)
        self.base_pixmap = None  # 原图QPixmap
        self.watermark_pixmap = None  # 水印QPixmap
        self.wm_offset = None  # 水印左上角坐标（相对于label）
        self.dragging = False
        self.drag_start = QPoint()
        self.wm_start = QPoint()
        self.wm_size = (0, 0)

    def set_images(self, base_pixmap, watermark_pixmap, wm_offset=None):
        self.base_pixmap = base_pixmap
        self.watermark_pixmap = watermark_pixmap
        self.wm_offset = wm_offset
        if watermark_pixmap:
            self.wm_size = (watermark_pixmap.width(), watermark_pixmap.height())
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        if self.base_pixmap:
            # 居中绘制原图
            x = (self.width() - self.base_pixmap.width()) // 2
            y = (self.height() - self.base_pixmap.height()) // 2
            painter.drawPixmap(x, y, self.base_pixmap)
            if self.watermark_pixmap and self.wm_offset:
                wm_x, wm_y = self.wm_offset
                painter.drawPixmap(x + wm_x, y + wm_y, self.watermark_pixmap)

    def mousePressEvent(self, event):
        if self.watermark_pixmap and self.wm_offset:
            x, y = self.wm_offset
            w, h = self.wm_size
            px = event.x() - (self.width() - self.base_pixmap.width()) // 2
            py = event.y() - (self.height() - self.base_pixmap.height()) // 2
            if 0 <= px - x <= w and 0 <= py - y <= h:
                self.dragging = True
                self.drag_start = event.pos()
                self.wm_start = QPoint(x, y)

    def mouseMoveEvent(self, event):
        if self.dragging and self.base_pixmap:
            dx = event.x() - self.drag_start.x()
            dy = event.y() - self.drag_start.y()
            new_x = self.wm_start.x() + dx
            new_y = self.wm_start.y() + dy
            # 限制水印不出界
            new_x = max(0, min(new_x, self.base_pixmap.width() - self.wm_size[0]))
            new_y = max(0, min(new_y, self.base_pixmap.height() - self.wm_size[1]))
            self.wm_offset = (new_x, new_y)
            self.update()
            self.parent().on_watermark_dragged((new_x, new_y))

    def mouseReleaseEvent(self, event):
        self.dragging = False

    def clear_images(self):
        self.base_pixmap = None
        self.watermark_pixmap = None
        self.wm_offset = None
        self.update()

