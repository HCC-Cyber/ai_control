"""
JSON键盘控制器类，通过JSON格式接收指令来操作键盘
"""
import json
import pyautogui
import time

class JsonKeyboardController:
    """
    JSON键盘控制器类，通过JSON格式接收指令来操作键盘
    """
    
    def __init__(self):
        """
        初始化键盘控制器
        """
        pyautogui.FAILSAFE = True  # 启用安全模式，将鼠标移动到左上角会引发异常
    
    def type_text(self, text, interval=0.1):
        """
        输入文本
        
        参数:
        text: 要输入的文本
        interval: 每个字符之间的输入间隔时间（秒）
        """
        pyautogui.typewrite(text, interval=interval)
    
    def press_key(self, key):
        """
        按下并释放单个按键
        
        参数:
        key: 要按的键，如 'enter', 'esc', 'a', 'tab' 等
        """
        pyautogui.press(key)
    
    def hold_key(self, key):
        """
        按下某个键不放
        
        参数:
        key: 要按的键
        """
        pyautogui.keyDown(key)
    
    def release_key(self, key):
        """
        释放某个键
        
        参数:
        key: 要释放的键
        """
        pyautogui.keyUp(key)
    
    def press_keys(self, *keys):
        """
        同时按下多个键（用于组合键）
        
        参数:
        *keys: 要按的键的列表，例如 ('ctrl', 'c') 或 ('ctrl', 'shift', 'n')
        """
        pyautogui.hotkey(*keys)
    
    def write_text(self, text, interval=0.05):
        """
        快速输入文本（不处理特殊键）
        
        参数:
        text: 要输入的文本
        interval: 每个字符之间的输入间隔时间（秒）
        """
        pyautogui.write(text, interval=interval)
    
    def process_json_command(self, json_data):
        """
        处理JSON命令
        
        参数:
        json_data: 包含命令的JSON数据
        
        返回:
        处理结果字典
        """
        try:
            # 解析JSON数据
            if isinstance(json_data, str):
                command = json.loads(json_data)
            else:
                command = json_data
            
            # 检查是否包含必需的action字段
            if 'action' not in command:
                return {"status": "error", "message": "Missing 'action' field in command"}
            
            action = command['action'].lower()
            
            if action == 'type_text':
                # 输入文本
                if 'text' not in command:
                    return {"status": "error", "message": "Missing 'text' field for type_text action"}
                
                text = command['text']
                interval = command.get('interval', 0.1)
                
                try:
                    self.type_text(text, interval)
                    return {"status": "success", "message": f"Typed text: {text}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to type text: {str(e)}"}
            
            elif action == 'press_key':
                # 按单个键
                if 'key' not in command:
                    return {"status": "error", "message": "Missing 'key' field for press_key action"}
                
                key = command['key']
                
                try:
                    self.press_key(key)
                    return {"status": "success", "message": f"Pressed key: {key}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to press key: {str(e)}"}
            
            elif action == 'hold_key':
                # 按住键
                if 'key' not in command:
                    return {"status": "error", "message": "Missing 'key' field for hold_key action"}
                
                key = command['key']
                
                try:
                    self.hold_key(key)
                    return {"status": "success", "message": f"Held key: {key}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to hold key: {str(e)}"}
            
            elif action == 'release_key':
                # 释放键
                if 'key' not in command:
                    return {"status": "error", "message": "Missing 'key' field for release_key action"}
                
                key = command['key']
                
                try:
                    self.release_key(key)
                    return {"status": "success", "message": f"Released key: {key}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to release key: {str(e)}"}
            
            elif action == 'press_keys':
                # 按组合键
                if 'keys' not in command:
                    return {"status": "error", "message": "Missing 'keys' field for press_keys action"}
                
                keys = command['keys']
                
                if not isinstance(keys, list):
                    return {"status": "error", "message": "'keys' field must be a list"}
                
                try:
                    self.press_keys(*keys)
                    return {"status": "success", "message": f"Pressed keys: {'+'.join(keys)}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to press keys: {str(e)}"}
            
            elif action == 'write_text':
                # 快速输入文本
                if 'text' not in command:
                    return {"status": "error", "message": "Missing 'text' field for write_text action"}
                
                text = command['text']
                interval = command.get('interval', 0.05)
                
                try:
                    self.write_text(text, interval)
                    return {"status": "success", "message": f"Wrote text: {text}"}
                except Exception as e:
                    return {"status": "error", "message": f"Failed to write text: {str(e)}"}
            
            elif action == 'quit':
                # 退出程序
                return {"status": "quit", "message": "Quit command received"}
            
            else:
                return {"status": "error", "message": f"Unknown action: {action}"}
        
        except json.JSONDecodeError as e:
            return {"status": "error", "message": f"Invalid JSON: {str(e)}"}
        except Exception as e:
            return {"status": "error", "message": f"Unexpected error: {str(e)}"}

    def get_json_format_info(self):
        """
        返回JSON格式信息
        """
        return {
            "description": "键盘控制JSON格式说明",
            "actions": {
                "type_text": {
                    "description": "输入文本",
                    "parameters": {
                        "action": "type_text (必需)",
                        "text": "要输入的文本 (必需)",
                        "interval": "字符间隔时间，单位秒，默认0.1 (可选)"
                    },
                    "example": '{"action": "type_text", "text": "Hello World", "interval": 0.1}'
                },
                "press_key": {
                    "description": "按单个键",
                    "parameters": {
                        "action": "press_key (必需)",
                        "key": "要按的键，如'enter', 'tab', 'a'等 (必需)"
                    },
                    "example": '{"action": "press_key", "key": "enter"}'
                },
                "hold_key": {
                    "description": "按住键不放",
                    "parameters": {
                        "action": "hold_key (必需)",
                        "key": "要按住的键 (必需)"
                    },
                    "example": '{"action": "hold_key", "key": "shift"}'
                },
                "release_key": {
                    "description": "释放键",
                    "parameters": {
                        "action": "release_key (必需)",
                        "key": "要释放的键 (必需)"
                    },
                    "example": '{"action": "release_key", "key": "shift"}'
                },
                "press_keys": {
                    "description": "按组合键",
                    "parameters": {
                        "action": "press_keys (必需)",
                        "keys": "要按的键的列表 (必需)"
                    },
                    "example": '{"action": "press_keys", "keys": ["ctrl", "c"]}'
                },
                "write_text": {
                    "description": "快速输入文本",
                    "parameters": {
                        "action": "write_text (必需)",
                        "text": "要输入的文本 (必需)",
                        "interval": "字符间隔时间，单位秒，默认0.05 (可选)"
                    },
                    "example": '{"action": "write_text", "text": "Hello", "interval": 0.05}'
                }
            }
        }


def main():
    """
    主函数，从终端输入JSON命令控制键盘操作
    """
    controller = JsonKeyboardController()
    
    print("JSON键盘控制程序")
    print("支持的JSON命令格式:")
    print(json.dumps(controller.get_json_format_info(), ensure_ascii=False, indent=2))
    
    print("\n输入JSON命令，输入 'quit' 退出程序，输入 'help' 显示格式信息")
    
    while True:
        try:
            user_input = input("\n请输入JSON命令: ").strip()
            
            if user_input.lower() == 'quit':
                print("程序退出")
                break
            elif user_input.lower() == 'help':
                print(json.dumps(controller.get_json_format_info(), ensure_ascii=False, indent=2))
                continue
            
            result = controller.process_json_command(user_input)
            
            print(f"执行结果: {json.dumps(result, ensure_ascii=False)}")
            
            if result.get("status") == "quit":
                break
                
        except KeyboardInterrupt:
            print("\n程序被用户中断")
            break
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()










'''
输入文本:

json
{"action": "type_text", "text": "Hello World", "interval": 0.1}
按单个键:

json
{"action": "press_key", "key": "enter"}
按住键:

json
{"action": "hold_key", "key": "shift"}
释放键:

json
{"action": "release_key", "key": "shift"}
按组合键:

json
{"action": "press_keys", "keys": ["ctrl", "c"]}
快速输入文本:

json
{"action": "write_text", "text": "Fast typing", "interval": 0.05}
更复杂的组合键示例:

json
{"action": "press_keys", "keys": ["ctrl", "shift", "n"]}
带间隔的文本输入:

json
{"action": "type_text", "text": "Testing with delay", "interval": 0.2}
使用帮助命令查看所有支持的格式:

help
退出程序:

quit
您可以在终端中逐个输入这些JSON命令来验证程序是否正常工作。每个命令执行后，程序会输出执行结果，例如：

执行结果: {"status": "success", "message": "Typed text: Hello World"}
或者错误信息，例如：

执行结果: {"status": "error", "message": "Missing 'text' field for type_text action"}
这些示例涵盖了所有支持的操作，您可以根据需要进行测试。
    
    
    
    '''