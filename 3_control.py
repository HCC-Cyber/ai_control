import json
import pyautogui
import time
import sys

# 设置pyautogui的安全特性
pyautogui.FAILSAFE = True

class AIController:
    """
    AI控制器类，用于处理特定JSON格式的GUI操作命令
    遵循指定的JSON Schema和规则
    """
    
    def __init__(self):
        """
        初始化控制器
        """
        # 可以添加一些初始化设置
        pass

    def execute_action(self, json_data):
        """
        执行从AI返回的JSON格式操作命令
        
        参数:
        json_data: 包含操作命令的JSON数据
        
        返回:
        执行结果
        """
        try:
            # 解析JSON数据
            if isinstance(json_data, str):
                command = json.loads(json_data)
            else:
                command = json_data
            
            # 验证必需的字段
            if 'action' not in command:
                return {"status": "error", "message": "Missing 'action' field in command"}
            
            action = command['action']
            
            # 根据action类型执行相应的操作
            if action == "CLICK":
                return self._click(command.get('parameters', {}))
            elif action == "TYPE":
                return self._type(command.get('parameters', {}))
            elif action == "SCROLL":
                return self._scroll(command.get('parameters', {}))
            elif action == "KEY_PRESS":
                return self._key_press(command.get('parameters', {}))
            elif action == "FINISH":
                return self._finish(command.get('parameters', {}))
            elif action == "FAIL":
                return self._fail(command.get('parameters', {}))
            else:
                return {"status": "error", "message": f"Unknown action: {action}"}
                
        except json.JSONDecodeError:
            return {"status": "error", "message": "Invalid JSON format"}
        except Exception as e:
            return {"status": "error", "message": f"Error executing action: {str(e)}"}

    def _click(self, params):
        """
        执行点击操作
        """
        try:
            x = params.get('x')
            y = params.get('y')
            button = params.get('button', 'left')  # 默认左键
            clicks = params.get('clicks', 1)  # 默认单击
            description = params.get('description', '')  # 可选描述
            
            if x is None or y is None:
                return {"status": "error", "message": "Missing x or y coordinates for CLICK action"}
            
            # 移动到指定位置并点击
            pyautogui.moveTo(x, y)
            pyautogui.click(x=x, y=y, button=button, clicks=clicks)
            
            return {"status": "success", "message": f"Clicked at ({x}, {y}) with {button} button, {clicks} time(s). {description}"}
        
        except Exception as e:
            return {"status": "error", "message": f"Error in CLICK action: {str(e)}"}

    def _type(self, params):
        """
        执行输入文本操作
        """
        try:
            text = params.get('text')
            needs_enter = params.get('needs_enter', False)
            
            if text is None:
                return {"status": "error", "message": "Missing text for TYPE action"}
            
            # 输入文本
            pyautogui.typewrite(text)
            
            # 如果需要按回车键
            if needs_enter:
                pyautogui.press('enter')
            
            return {"status": "success", "message": f"Typed text: '{text}', needs_enter: {needs_enter}"}
        
        except Exception as e:
            return {"status": "error", "message": f"Error in TYPE action: {str(e)}"}

    def _scroll(self, params):
        """
        执行滚动操作
        """
        try:
            direction = params.get('direction')
            amount = params.get('amount')
            
            if direction is None or amount is None:
                return {"status": "error", "message": "Missing direction or amount for SCROLL action"}
            
            # 将amount字符串转换为数值
            scroll_amount = self._get_scroll_amount(amount)
            if scroll_amount is None:
                return {"status": "error", "message": f"Invalid amount value: {amount}"}
            
            # 根据方向确定滚动量的正负
            if direction == 'up':
                scroll_amount = -scroll_amount
            elif direction == 'down':
                pass  # 向下滚动，正值
            else:
                return {"status": "error", "message": f"Invalid direction: {direction}, must be 'up' or 'down'"}
            
            # 执行滚动
            pyautogui.scroll(scroll_amount)
            
            return {"status": "success", "message": f"Scrolled {direction} by {amount} amount"}
        
        except Exception as e:
            return {"status": "error", "message": f"Error in SCROLL action: {str(e)}"}

    def _get_scroll_amount(self, amount_str):
        """
        将amount字符串转换为具体的滚动数值
        """
        if amount_str == 'small':
            return 1
        elif amount_str == 'medium':
            return 3
        elif amount_str == 'large':
            return 5
        else:
            try:
                # 尝试直接转换为整数
                return int(amount_str)
            except ValueError:
                return None

    def _key_press(self, params):
        """
        执行按键操作
        """
        try:
            key = params.get('key')
            
            if key is None:
                return {"status": "error", "message": "Missing key for KEY_PRESS action"}
            
            # 按下按键
            pyautogui.press(key)
            
            return {"status": "success", "message": f"Pressed key: {key}"}
        
        except Exception as e:
            return {"status": "error", "message": f"Error in KEY_PRESS action: {str(e)}"}

    def _finish(self, params):
        """
        完成任务操作
        """
        message = params.get('message', 'Task completed')
        return {"status": "success", "message": f"FINISH: {message}"}

    def _fail(self, params):
        """
        任务失败操作
        """
        reason = params.get('reason', 'Task failed')
        return {"status": "error", "message": f"FAIL: {reason}"}

def main():
    controller = AIController()
    
    print("AI控制器验证模块")
    print("="*50)
    print("输入JSON命令来测试功能，输入 'quit' 或 'exit' 退出程序")
    print()
    print("支持的命令格式示例:")
    print('CLICK: {"action": "CLICK", "parameters": {"x": 500, "y": 300, "button": "left", "clicks": 1}}')
    print('TYPE: {"action": "TYPE", "parameters": {"text": "Hello", "needs_enter": true}}')
    print('SCROLL: {"action": "SCROLL", "parameters": {"direction": "down", "amount": "medium"}}')
    print('KEY_PRESS: {"action": "KEY_PRESS", "parameters": {"key": "enter"}}')
    print("="*50)
    
    while True:
        try:
            user_input = input("\\n请输入JSON命令 (或输入 'quit' 退出): ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("退出程序...")
                break
            
            if not user_input:
                continue
            
            # 尝试执行用户输入的JSON命令
            result = controller.execute_action(user_input)
            print(f"执行结果: {result}")
            
        except KeyboardInterrupt:
            print("\\n\\n程序被用户中断...")
            break
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()