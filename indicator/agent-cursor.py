import ctypes
import math
import os
import sys
import time
from ctypes import wintypes

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QWidget

BASE = os.path.dirname(os.path.abspath(__file__))
STOP_FLAG = os.path.join(BASE, "stop.flag")
PID_FILE = os.path.join(BASE, "cursor.pid")

W, H = 104, 104
CX, CY = W // 2, H // 2

MINT = QColor(55, 255, 168)
MINT_SOFT = QColor(55, 255, 168, 210)
TEAL = QColor(11, 95, 115)
INK = QColor(4, 18, 12, 215)
WHITE = QColor(226, 245, 236)

# Qt handles DPI; this keeps the window on physical pixels when possible.
try:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
except Exception:
    pass


class CursorHalo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.NoDropShadowWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.resize(W, H)
        self.started = time.monotonic()
        self.stopping = False
        self.done_at = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.position_at_cursor()

    def position_at_cursor(self):
        pos = QCursor.pos()
        self.move(pos.x() - CX, pos.y() - CY)

    def apply_win32_click_through(self):
        try:
            hwnd = int(self.winId())
            user32 = ctypes.windll.user32
            GWL_EXSTYLE = -20
            WS_EX_LAYERED = 0x00080000
            WS_EX_TRANSPARENT = 0x00000020
            WS_EX_TOOLWINDOW = 0x00000080
            WS_EX_NOACTIVATE = 0x08000000
            ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(
                hwnd,
                GWL_EXSTYLE,
                ex | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
            )
        except Exception:
            pass

    def showEvent(self, event):
        super().showEvent(event)
        self.apply_win32_click_through()

    def tick(self):
        self.position_at_cursor()
        if not self.stopping and os.path.exists(STOP_FLAG):
            self.stopping = True
            self.done_at = time.monotonic()
        if self.stopping:
            elapsed = time.monotonic() - self.done_at
            self.setWindowOpacity(1.0)
            if elapsed > 1.0:
                self.timer.stop()
                QApplication.quit()
                return
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        if self.stopping:
            self.draw_done(p)
        else:
            self.draw_active(p)

    def draw_active(self, p):
        t = time.monotonic() - self.started
        pulse = math.sin(t * 3.2) * 0.8
        r = 23.0 + pulse

        # Soft outer glow: several translucent rings replace a black disc.
        for width, alpha in ((14.0, 10), (8.0, 18), (4.0, 28)):
            p.setPen(QPen(QColor(55, 255, 168, alpha), width))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(CX - r - 4, CY - r - 4, (r + 4) * 2, (r + 4) * 2))

        # Outer accent ring.
        p.setPen(QPen(QColor(TEAL.red(), TEAL.green(), TEAL.blue(), 175), 1.2))
        p.drawEllipse(QRectF(CX - r - 5, CY - r - 5, (r + 5) * 2, (r + 5) * 2))

        # Main mint ring.
        p.setPen(QPen(MINT_SOFT, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawEllipse(QRectF(CX - r, CY - r, r * 2, r * 2))

        # Slowly rotating highlight arc.
        angle = (t * 44.0) % 360.0
        arc_rect = QRectF(CX - r + 4, CY - r + 4, (r - 4) * 2, (r - 4) * 2)
        p.setPen(QPen(QColor(219, 255, 239, 205), 1.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawArc(arc_rect, int((90.0 - angle) * 16), int(62 * 16))

        # Four fine ticks.
        p.setPen(QPen(QColor(55, 255, 168, 155), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for i in range(4):
            a = math.radians(90 * i + 45)
            x1 = CX + math.cos(a) * (r + 7)
            y1 = CY - math.sin(a) * (r + 7)
            x2 = CX + math.cos(a) * (r + 11)
            y2 = CY - math.sin(a) * (r + 11)
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # Small AI pill above the cursor, not over the pointer.
        self.draw_pill(p, "AI", CY - r - 24, 50, MINT, QColor(4, 20, 13, 225), 8.0)

        # Tiny center dot to anchor the ring; kept subtle.
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(55, 255, 168, 45))
        p.drawEllipse(QPointF(CX, CY), 3.0, 3.0)

    def draw_done(self, p):
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(55, 255, 168, 205), 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawEllipse(QRectF(CX - 23, CY - 23, 46, 46))

        p.setPen(QPen(WHITE, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(QPointF(CX - 7, CY), QPointF(CX - 2, CY + 5))
        p.drawLine(QPointF(CX - 2, CY + 5), QPointF(CX + 9, CY - 7))

        self.draw_pill(p, "DONE", CY - 47, 62, MINT, QColor(4, 20, 13, 232), 7.6)

    @staticmethod
    def draw_pill(p, text, top, width, fg, bg, font_size):
        rect = QRectF(CX - width / 2, top, width, 20)
        path = QPainterPath()
        path.addRoundedRect(rect, 9, 9)
        p.fillPath(path, bg)
        p.setPen(QPen(QColor(fg.red(), fg.green(), fg.blue(), 210), 1.0))
        p.drawPath(path)
        p.setPen(fg)
        font = QFont("Consolas")
        font.setPointSizeF(font_size)
        font.setWeight(QFont.Weight.Bold)
        p.setFont(font)
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    halo = CursorHalo()
    halo.show()
    halo.raise_()
    with open(PID_FILE, "w", encoding="ascii") as fh:
        fh.write(str(os.getpid()))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
