"""
测试 MathType 打开和关闭功能
"""
import win32com.client
import win32clipboard
import win32con
import win32gui
import time

def set_clipboard_fast(text):
    """快速设置剪贴板"""
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
    win32clipboard.CloseClipboard()
    print("剪贴板已设置 (即时完成)")

def close_mathtype_window():
    """可靠关闭 MathType 窗口"""
    # 方法1: 查找 MathType 窗口
    mt_window = win32gui.FindWindow("DSMTWndClass", None)
    if mt_window:
        print(f"找到 MathType 窗口: {mt_window}")
        win32gui.PostMessage(mt_window, win32con.WM_CLOSE, 0, 0)
        print("已发送 WM_CLOSE 消息")
        return True

    # 方法2: Alt+F4
    shell.SendKeys("%{F4}", True)
    print("已发送 Alt+F4")
    return True

# 连接 WPS
print("连接 WPS...")
app = win32com.client.Dispatch('KWps.Application')
doc = app.ActiveDocument
shell = win32com.client.Dispatch("WScript.Shell")
print(f"当前文档: {doc.Name}")

# 测试公式
test_latex = r'\frac{a}{b} + \sqrt{c}'

print("\n=== 测试开始 ===")
print(f"测试公式: {test_latex}")

# 1. 快速剪贴板测试
print("\n[步骤1] 设置剪贴板...")
set_clipboard_fast(test_latex)

# 验证剪贴板内容
win32clipboard.OpenClipboard()
data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
win32clipboard.CloseClipboard()
print(f"剪贴板内容验证: {data}")

# 2. 插入 MathType 对象
print("\n[步骤2] 插入 MathType 对象...")
# 在文档末尾插入
end_range = doc.Content.End
insert_range = doc.Range(end_range - 1, end_range - 1)
shape = doc.InlineShapes.AddOLEObject(ClassType='Equation.DSMT4', Range=insert_range)
print("MathType 对象已插入")

# 3. 打开 MathType
print("\n[步骤3] 打开 MathType...")
ole = shape.OLEFormat
ole.Activate()
print("MathType 已激活")
time.sleep(1)

# 4. 粘贴
print("\n[步骤4] 粘贴 LaTeX...")
shell.SendKeys("^v", True)
time.sleep(0.5)
print("已发送 Ctrl+V")

# 5. 关闭 MathType
print("\n[步骤5] 关闭 MathType...")
close_mathtype_window()
time.sleep(0.5)

# 检查 MathType 窗口是否已关闭
mt_window = win32gui.FindWindow("DSMTWndClass", None)
if mt_window:
    print(f"警告: MathType 窗口仍然存在 ({mt_window})")
    # 再次尝试关闭
    shell.SendKeys("{ENTER}", True)
else:
    print("MathType 窗口已关闭")

print("\n=== 测试完成 ===")
print("检查文档末尾是否出现 MathType 公式对象")