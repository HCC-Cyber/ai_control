'''
description:
移动和点击命令格式:
- 移动鼠标: {"action": "move", "x": 500, "y": 300}
- 相对移动: {"action": "move_relative", "dx": 100, "dy": 50}
- 左键单击: {"action": "click", "x": 500, "y": 300, "button": "left", "clicks": 1}
- 左键双击: {"action": "click", "x": 500, "y": 300, "button": "left", "clicks": 2}
- 右键单击: {"action": "click", "x": 500, "y": 300, "button": "right", "clicks": 1}
- 右键双击: {"action": "click", "x": 500, "y": 300, "button": "right", "clicks": 2}
- 滚动鼠标: {"action": "scroll", "x": 500, "y": 300, "amount": 3}
- 查看位置: {"action": "get_position"}
- 查看分辨率: {"action": "get_resolution"}
- 拖拽: {"action": "drag", "x": 500, "y": 300, "duration": 1}

'''

import pyautogui
import time
import json

class MouseController:
    """
    鼠标控制器类，提供各种鼠标操作功能
    """
    
    def __init__(self, default_duration=0.5):
        """
        初始化鼠标控制器
        
        参数:
        default_duration: 默认移动/点击持续时间（秒）
        """
        self.default_duration = default_duration
    
    def move_mouse(self, x, y, duration=None):
        """
        控制鼠标移动到指定坐标
        
        参数:
        x: 目标位置的x坐标
        y: 目标位置的y坐标
        duration: 移动所需的时间（秒），如果为None则使用默认值
        """
        if duration is None:
            duration = self.default_duration
        pyautogui.moveTo(x, y, duration=duration)

    def move_mouse_relative(self, dx, dy, duration=None):
        """
        相对当前位置移动鼠标
        
        参数:
        dx: x轴方向的移动距离（像素）
        dy: y轴方向的移动距离（像素）
        duration: 移动所需的时间（秒），如果为None则使用默认值
        """
        if duration is None:
            duration = self.default_duration
        pyautogui.moveRel(dx, dy, duration=duration)

    def get_mouse_position(self):
        """
        获取当前鼠标位置
        
        返回:
        (x, y): 当前鼠标的坐标
        """
        return pyautogui.position()

    def get_screen_resolution(self):
        """
        获取屏幕分辨率
        
        返回:
        (width, height): 屏幕的宽度和高度
        """
        screen_size = pyautogui.size()
        return screen_size.width, screen_size.height

    def click_at_position(self, x, y, button='left', clicks=1, interval=0.0, duration=None):
        """
        在指定位置点击鼠标
        
        参数:
        x: 点击位置的x坐标
        y: 点击位置的y坐标
        button: 点击类型，'left'表示左键，'right'表示右键，默认为'left'
        clicks: 点击次数，默认为1次
        interval: 多次点击之间的间隔时间（秒），默认为0.0
        duration: 移动到指定位置所需的时间
        """
        if duration is None:
            duration = self.default_duration
        pyautogui.moveTo(x, y, duration=duration)
        if button == 'left':
            pyautogui.click(clicks=clicks, interval=interval)
        elif button == 'right':
            pyautogui.rightClick(clicks=clicks, interval=interval)
        elif button == 'middle':
            pyautogui.middleClick(clicks=clicks, interval=interval)

    def drag_mouse(self, x, y, duration=1):
        """
        拖拽鼠标到指定位置
        
        参数:
        x: 拖拽终点的x坐标
        y: 拖拽终点的y坐标
        duration: 拖拽持续时间（秒）
        """
        pyautogui.dragTo(x, y, duration=duration)

    def scroll_mouse(self, x, y, clicks, duration=None):
        """
        在指定位置滚动鼠标
        
        参数:
        x: 滚动位置的x坐标
        y: 滚动位置的y坐标
        clicks: 滚动量，正数向上滚动，负数向下滚动
        duration: 移动到指定位置所需的时间
        """
        if duration is None:
            duration = self.default_duration
        # 移动到指定位置
        pyautogui.moveTo(x, y, duration=duration)
        # 滚动指定量
        pyautogui.scroll(clicks)
        
    def scroll_mouse_x(self, x, y, clicks, duration=None):
        """
        在指定位置进行水平滚动（如果系统支持）
        
        参数:
        x: 滚动位置的x坐标
        y: 滚动位置的y坐标
        clicks: 滚动量，正数向右滚动，负数向左滚动
        duration: 移动到指定位置所需的时间
        """
        if duration is None:
            duration = self.default_duration
        # 移动到指定位置
        pyautogui.moveTo(x, y, duration=duration)
        # 水平滚动指定量
        pyautogui.hscroll(clicks)

    def execute_json_command(self, json_input):
        """
        执行JSON命令字符串
        
        参数:
        json_input: 用户输入的JSON命令字符串
        
        返回:
        True: 如果是退出命令
        False: 其他情况
        """
        try:
            # 解析JSON字符串
            command_data = json.loads(json_input)
            
            # 获取动作类型
            action = command_data.get('action', '').lower()
            
            if action == 'quit':
                print("程序退出")
                return True
            elif action == 'get_position':
                pos = self.get_mouse_position()
                print(f"当前鼠标位置: ({pos.x}, {pos.y})")
                return False
            elif action == 'get_resolution':
                width, height = self.get_screen_resolution()
                print(f"屏幕分辨率: ({width}, {height})")
                return False
            elif action == 'move':
                x = command_data.get('x')
                y = command_data.get('y')
                duration = command_data.get('duration', None)
                
                if x is not None and y is not None:
                    print(f"移动鼠标到坐标: ({x}, {y})")
                    self.move_mouse(x, y, duration)
                else:
                    print("错误: 移动命令需要x和y参数")
                return False
            elif action == 'move_relative':
                dx = command_data.get('dx')
                dy = command_data.get('dy')
                duration = command_data.get('duration', None)
                
                if dx is not None and dy is not None:
                    print(f"相对移动鼠标: ({dx}, {dy})")
                    self.move_mouse_relative(dx, dy, duration)
                else:
                    print("错误: 相对移动命令需要dx和dy参数")
                return False
            elif action == 'click':
                x = command_data.get('x')
                y = command_data.get('y')
                button = command_data.get('button', 'left')
                clicks = command_data.get('clicks', 1)
                interval = command_data.get('interval', 0.0)
                duration = command_data.get('duration', None)
                
                if x is not None and y is not None:
                    print(f"在坐标 ({x}, {y}) 处{button}键点击{clicks}次")
                    self.click_at_position(x, y, button, clicks, interval, duration)
                else:
                    print("错误: 点击命令需要x和y参数")
                return False
            elif action == 'drag':
                x = command_data.get('x')
                y = command_data.get('y')
                duration = command_data.get('duration', 1)
                
                if x is not None and y is not None:
                    print(f"拖拽鼠标到坐标: ({x}, {y})，持续时间: {duration}")
                    self.drag_mouse(x, y, duration)
                else:
                    print("错误: 拖拽命令需要x和y参数")
                return False
            elif action == 'scroll':
                x = command_data.get('x')
                y = command_data.get('y')
                amount = command_data.get('amount', 1)
                horizontal = command_data.get('horizontal', False)  # 是否为水平滚动
                duration = command_data.get('duration', None)
                
                if x is not None and y is not None and amount is not None:
                    if horizontal:
                        print(f"在坐标 ({x}, {y}) 处水平滚动 {amount}")
                        self.scroll_mouse_x(x, y, amount, duration)
                    else:
                        print(f"在坐标 ({x}, {y}) 处滚动 {amount}")
                        self.scroll_mouse(x, y, amount, duration)
                else:
                    print("错误: 滚动命令需要x、y和amount参数")
                return False
            else:
                print("错误: 不支持的动作类型。支持的动作类型有:")
                print("- move: 移动鼠标到指定位置")
                print("- move_relative: 相对移动鼠标")
                print("- click: 点击")
                print("- drag: 拖拽")
                print("- scroll: 滚动")
                print("- get_position: 获取当前鼠标位置")
                print("- get_resolution: 获取屏幕分辨率")
                print("- quit: 退出程序")
                return False
                
        except json.JSONDecodeError:
            print("错误: 输入的不是有效的JSON格式")
            print("请使用以下格式的JSON命令:")
            print("- 移动鼠标: {\"action\": \"move\", \"x\": 500, \"y\": 300}")
            print("- 相对移动: {\"action\": \"move_relative\", \"dx\": 100, \"dy\": 50}")
            print("- 左键单击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"left\", \"clicks\": 1}")
            print("- 左键双击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"left\", \"clicks\": 2}")
            print("- 右键单击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"right\", \"clicks\": 1}")
            print("- 右键双击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"right\", \"clicks\": 2}")
            print("- 滚动鼠标: {\"action\": \"scroll\", \"x\": 500, \"y\": 300, \"amount\": 3}")
            print("- 水平滚动: {\"action\": \"scroll\", \"x\": 500, \"y\": 300, \"amount\": 3, \"horizontal\": true}")
            print("- 查看位置: {\"action\": \"get_position\"}")
            print("- 查看分辨率: {\"action\": \"get_resolution\"}")
            print("- 拖拽: {\"action\": \"drag\", \"x\": 500, \"y\": 300, \"duration\": 1}")
            print("- 退出: {\"action\": \"quit\"}")
            return False
        except Exception as e:
            print(f"执行命令时发生错误: {e}")
            return False

def main():
    """
    主函数，从终端输入JSON命令控制鼠标移动和点击
    """
    controller = MouseController()
    
    print("鼠标控制程序")
    print("屏幕分辨率:", pyautogui.size())
    print("当前鼠标位置:", controller.get_mouse_position())
    print("\nJSON命令格式:")
    print("- 移动鼠标: {\"action\": \"move\", \"x\": 500, \"y\": 300}")
    print("- 相对移动: {\"action\": \"move_relative\", \"dx\": 100, \"dy\": 50}")
    print("- 左键单击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"left\", \"clicks\": 1}")
    print("- 左键双击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"left\", \"clicks\": 2}")
    print("- 右键单击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"right\", \"clicks\": 1}")
    print("- 右键双击: {\"action\": \"click\", \"x\": 500, \"y\": 300, \"button\": \"right\", \"clicks\": 2}")
    print("- 滚动鼠标: {\"action\": \"scroll\", \"x\": 500, \"y\": 300, \"amount\": 3}")
    print("- 水平滚动: {\"action\": \"scroll\", \"x\": 500, \"y\": 300, \"amount\": 3, \"horizontal\": true}")
    print("- 查看位置: {\"action\": \"get_position\"}")
    print("- 查看分辨率: {\"action\": \"get_resolution\"}")
    print("- 拖拽: {\"action\": \"drag\", \"x\": 500, \"y\": 300, \"duration\": 1}")
    print("- 退出程序: {\"action\": \"quit\"}")
    
    while True:
        try:
            user_input = input("\n请输入JSON命令: ")
            if controller.execute_json_command(user_input):
                break
                
        except ValueError:
            print("输入值错误，请确保输入的坐标和参数是数字")
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()