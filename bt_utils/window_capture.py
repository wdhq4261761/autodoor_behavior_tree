import ctypes
from ctypes import wintypes
import numpy as np
from PIL import Image
from typing import Optional, Tuple

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

HWND = wintypes.HWND
HDC = wintypes.HDC
HBITMAP = wintypes.HANDLE
BOOL = wintypes.BOOL
RECT = wintypes.RECT

PW_CLIENTONLY = 0x1
PW_RENDERFULLCONTENT = 0x2

SRCCOPY = 0x00CC0020

# 显式声明 64 位句柄类型，避免 ctypes 默认按 int 截断导致 SelectObject/DeleteObject 失效
user32.GetWindowDC.restype = wintypes.HDC
user32.GetWindowDC.argtypes = [HWND]
user32.ReleaseDC.restype = ctypes.c_int
user32.ReleaseDC.argtypes = [HWND, HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [HDC]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.CreateCompatibleBitmap.argtypes = [HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.SelectObject.argtypes = [HDC, wintypes.HGDIOBJ]
gdi32.DeleteObject.restype = ctypes.c_int
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.restype = ctypes.c_int
gdi32.DeleteDC.argtypes = [HDC]
user32.PrintWindow.restype = ctypes.c_int
user32.PrintWindow.argtypes = [HWND, HDC, ctypes.c_uint]
gdi32.GetDIBits.restype = ctypes.c_int
gdi32.GetDIBits.argtypes = [
    HDC, HBITMAP, ctypes.c_uint, ctypes.c_uint,
    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint,
]


class WindowCapture:
    """窗口捕获类

    使用Windows PrintWindow API进行后台截图。
    支持窗口最小化时截图。
    """

    @staticmethod
    def find_window(title: str = None, class_name: str = None) -> Optional[HWND]:
        """查找窗口句柄

        Args:
            title: 窗口标题（部分匹配）
            class_name: 窗口类名

        Returns:
            窗口句柄，未找到返回None
        """
        if title:
            hwnd = user32.FindWindowW(class_name, title)
            if hwnd:
                return hwnd

            hwnd = user32.GetForegroundWindow()
            if hwnd:
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buffer, length + 1)
                    if title.lower() in buffer.value.lower():
                        return hwnd

        return None

    @staticmethod
    def get_window_rect(hwnd: HWND) -> Optional[Tuple[int, int, int, int]]:
        """获取窗口矩形区域

        Args:
            hwnd: 窗口句柄

        Returns:
            (left, top, right, bottom) 元组
        """
        rect = RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return (rect.left, rect.top, rect.right, rect.bottom)
        return None

    @staticmethod
    def capture_window(hwnd: HWND, client_only: bool = True) -> Optional[Image.Image]:
        """捕获窗口图像

        Args:
            hwnd: 窗口句柄
            client_only: 是否仅捕获客户区（默认True，与坐标系统一致）

        Returns:
            PIL.Image 图像对象
        """
        if client_only:
            rect = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rect))
            width = rect.right - rect.left
            height = rect.bottom - rect.top
        else:
            rect = WindowCapture.get_window_rect(hwnd)
            if not rect:
                return None
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]

        if width <= 0 or height <= 0:
            return None

        hwndDC = None
        hdcMem = None
        hBitmap = None
        old_bitmap = None

        hwndDC = user32.GetWindowDC(hwnd)
        if not hwndDC:
            return None

        try:
            hdcMem = gdi32.CreateCompatibleDC(hwndDC)
            if not hdcMem:
                return None

            hBitmap = gdi32.CreateCompatibleBitmap(hwndDC, width, height)
            if not hBitmap:
                return None

            old_bitmap = gdi32.SelectObject(hdcMem, hBitmap)

            if client_only:
                flags = PW_CLIENTONLY | PW_RENDERFULLCONTENT
            else:
                flags = PW_RENDERFULLCONTENT

            result = user32.PrintWindow(hwnd, hdcMem, flags)

            if result:
                bitmap_info = BITMAPINFO()
                bitmap_info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
                bitmap_info.bmiHeader.biWidth = width
                bitmap_info.bmiHeader.biHeight = -height
                bitmap_info.bmiHeader.biPlanes = 1
                bitmap_info.bmiHeader.biBitCount = 32
                bitmap_info.bmiHeader.biCompression = 0

                buffer_size = width * height * 4
                buffer = ctypes.create_string_buffer(buffer_size)

                gdi32.GetDIBits(
                    hdcMem, hBitmap, 0, height,
                    buffer, ctypes.byref(bitmap_info),
                    0
                )

                img_array = np.frombuffer(buffer.raw, dtype=np.uint8)
                img_array = img_array.reshape((height, width, 4))
                img_array = img_array[:, :, :3]
                img_array = img_array[:, :, ::-1]

                image = Image.fromarray(img_array, 'RGB')
                return image

        finally:
            # 位图仍被 DC 选中时 DeleteObject 会失败并造成 GDI 对象泄漏（长时间运行内存暴涨），
            # 必须先恢复旧位图再删除。
            if hdcMem and old_bitmap:
                gdi32.SelectObject(hdcMem, old_bitmap)
            if hBitmap:
                gdi32.DeleteObject(hBitmap)
            if hdcMem:
                gdi32.DeleteDC(hdcMem)
            if hwndDC:
                user32.ReleaseDC(hwnd, hwndDC)

        return None

    @staticmethod
    def capture_window_region(hwnd: int, region: Tuple[int, int, int, int]) -> Optional[Image.Image]:
        full_image = WindowCapture.capture_window(hwnd)
        if full_image is None:
            return None
        try:
            return full_image.crop((region[0], region[1], region[2], region[3]))
        except Exception:
            return None
        finally:
            # crop 会生成新图像，及时释放整窗大图，避免长跑时大对象堆积
            full_image.close()

    @staticmethod
    def capture_by_title(title: str, client_only: bool = False) -> Optional[Image.Image]:
        """根据标题捕获窗口

        Args:
            title: 窗口标题
            client_only: 是否仅捕获客户区

        Returns:
            PIL.Image 图像对象
        """
        hwnd = WindowCapture.find_window(title=title)
        if not hwnd:
            return None

        return WindowCapture.capture_window(hwnd, client_only)


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]
