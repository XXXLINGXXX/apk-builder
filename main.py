import os
import socket
import threading
import platform
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.clock import Clock

# ================= 1. 安卓原生 API 接入 =================
# 打包成 APK 后，使用 jnius 调用 Java 接口，这是唯一能拿到真实数据的方法
try:
    from jnius import autoclass
    Build = autoclass('android.os.Build')
    IS_ANDROID = True
except ImportError:
    IS_ANDROID = False

# ================= 2. 中文字体适配 =================
# 避免打包后中文变成方块
font_path = "/system/fonts/NotoSansCJK-Regular.ttc"
if os.path.exists(font_path):
    LabelBase.register(name='ChineseFont', fn_regular=font_path)
else:
    LabelBase.register(name='ChineseFont', fn_regular='Roboto')

# ================= 3. 核心扫描逻辑 =================
def format_size(size):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024: return f"{size:.2f}{unit}"
        size /= 1024

def do_scan():
    # 默认值
    model, device, android_ver, cpu = "未知", "未知", "未知", "未知"
    
    if IS_ANDROID:
        # 通过 Java API 读取（APK 环境）
        model = Build.MODEL
        device = Build.DEVICE
        android_ver = Build.VERSION.RELEASE
        try:
            cpu = Build.SOC_MODEL # Android 12+ 支持
        except:
            cpu = "未知 (系统版本较低)"
    else:
        # 兼容 Pydroid 3 测试环境
        import subprocess
        try:
            model = subprocess.check_output(["getprop", "ro.product.model"]).decode().strip()
            device = subprocess.check_output(["getprop", "ro.product.device"]).decode().strip()
            android_ver = subprocess.check_output(["getprop", "ro.build.version.release"]).decode().strip()
            cpu = subprocess.check_output(["getprop", "ro.soc.model"]).decode().strip()
        except:
            pass

    # 读取内核 (纯 Python 方法，APK 可用)
    kernel_full = platform.uname().release 
    kernel_main = ".".join(kernel_full.split("-")[0].split(".")[:3])

    # 读取内存
    try:
        with open('/proc/meminfo', 'r') as f:
            for line in f:
                if 'MemTotal' in line: t_mem = int(line.split()[1])*1024
                elif 'MemAvailable' in line: a_mem = int(line.split()[1])*1024
        mem = f"{format_size(a_mem)} / {format_size(t_mem)}"
    except: 
        mem = "读取受限"

    # 读取 IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
    except: 
        ip = "获取失败"

    # Root 资质判定
    limits = {"5.10": "261", "5.15": "212", "6.1": "175", "6.6": "140", "6.12": "86"}
    root_stat = "未知基线"
    for base, limit in limits.items():
        if kernel_main.startswith(base):
            root_stat = "✅ 有机会" if int(kernel_main.split(".")[-1]) < int(limit) else "❌ 需降级"
            break

    # 组装结果
    res = f"【设备信息】\n型号: {model}\n代号: {device}\n系统: Android {android_ver}\n芯片: {cpu}\n\n"
    res += f"【资源状态】\n内核: {kernel_full}\n内存: {mem}\n内网IP: {ip}\n\n"
    res += f"【Root 资质】\n状态: {root_stat}"
    return res

# ================= 4. Kivy 界面 =================
class ScannerApp(App):
    def build(self):
        self.title = "硬件扫描器"
        Window.clearcolor = (0.1, 0.1, 0.1, 1) # 深色背景
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)

        # 扫描按钮
        self.btn = Button(
            text="点击开始扫描", 
            size_hint=(1, 0.2), 
            font_size='20sp', 
            background_color=(0.2, 0.6, 1, 1),
            background_normal='',
            font_name='ChineseFont'
        )
        self.btn.bind(on_press=self.start_scan)
        layout.add_widget(self.btn)

        # 结果显示区
        scroll = ScrollView(size_hint=(1, 0.8))
        self.result_label = Label(
            text="等待扫描...", 
            size_hint_y=None, 
            halign="left", 
            valign="top", 
            font_size='16sp',
            font_name='ChineseFont'
        )
        self.result_label.bind(texture_size=self.result_label.setter('size'))
        scroll.add_widget(self.result_label)
        layout.add_widget(scroll)

        return layout

    def start_scan(self, instance):
        self.btn.text = "正在扫描..."
        self.btn.disabled = True
        self.result_label.text = "正在读取底层数据..."
        # 多线程防止界面卡死
        threading.Thread(target=self.run_scan).start()

    def run_scan(self):
        res = do_scan()
        # 回到主线程更新 UI
        Clock.schedule_once(lambda dt: self.update_ui(res), 0)

    def update_ui(self, text):
        self.btn.text = "重新扫描"
        self.btn.disabled = False
        self.result_label.text = text

if __name__ == '__main__':
    ScannerApp().run()
