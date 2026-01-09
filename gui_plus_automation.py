import os
import json
import math
import requests
import time
import sys
from io import BytesIO

try:
    from PIL import Image
except Exception:
    Image = None

try:
    import pyautogui
except Exception:
    pyautogui = None

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


# 简化的 system prompt 示例（可根据需要替换）
SYSTEM_PROMPT = """
你是一个顶级的AI视觉操作代理。你的任务是分析电脑屏幕截图，理解用户的指令，然后将任务分解为单一、精确的GUI原子操作。
输出必须是一个严格的 JSON 对象，包含 `thought`, `action`, `parameters` 三个字段，且 `action` 为工具集中定义的动作名（如 CLICK, TYPE）。
"""


def get_response(image_url, instruction, vl_high_resolution_images, min_pixels, max_pixels):
    if OpenAI is None:
        raise RuntimeError("openai SDK 未安装。请运行: pip install openai")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": image_url}, "max_pixels": max_pixels, "min_pixels": min_pixels},
                {"type": "text", "text": instruction},
            ],
        },
    ]

    client = OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    completion = client.chat.completions.create(
        model="gui-plus",
        messages=messages,
        extra_body={"vl_high_resolution_images": vl_high_resolution_images},
    )
    content = completion.choices[0].message.content
    return content


def parse_json(json_output):
    # 删除 markdown 包裹并寻找第一个 JSON 块
    lines = json_output.splitlines()
    # 如果返回直接是纯 JSON，则直接解析
    text = json_output.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)

    # 否则尝试查找 ```json ``` 或 ``` ``` 中的 JSON
    joined = "\n".join(lines)
    if "```json" in joined:
        start = joined.find("```json") + len("```json")
        rest = joined[start:]
        end = rest.find("```")
        json_text = rest[:end].strip()
    elif "```" in joined:
        start = joined.find("```") + len("```")
        rest = joined[start:]
        end = rest.find("```")
        json_text = rest[:end].strip()
    else:
        # 退化情形：尝试从首个 { 到最后一个 } 截取
        start = joined.find("{")
        end = joined.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("无法从模型返回中提取 JSON")
        json_text = joined[start:end+1]

    return json.loads(json_text)


def normalize_response(response_dict):
    """兼容不同模型返回格式：
    - 将 action 规范为大写（例如 CLICK, TYPE 等）
    - 将 parameters 中的坐标字段统一为 {"x": int, "y": int}
    返回 (action, parameters)
    """
    action = response_dict.get("action")
    if isinstance(action, str):
        action = action.strip().upper()

    parameters = response_dict.get("parameters") or {}

    # 如果 parameters 是数组或包含坐标数组的字段，做兼容处理
    if isinstance(parameters, (list, tuple)) and len(parameters) >= 2:
        # 有些实现直接返回坐标数组
        try:
            parameters = {"x": int(parameters[0]), "y": int(parameters[1])}
        except Exception:
            parameters = {"raw": parameters}

    elif isinstance(parameters, dict):
        # 常见替代字段名: coordinate, coordinates, point
        if "coordinate" in parameters and isinstance(parameters["coordinate"], (list, tuple)):
            coord = parameters.pop("coordinate")
            if len(coord) >= 2:
                try:
                    parameters["x"] = int(coord[0])
                    parameters["y"] = int(coord[1])
                except Exception:
                    pass
        elif "coordinates" in parameters and isinstance(parameters["coordinates"], (list, tuple)):
            coord = parameters.pop("coordinates")
            if len(coord) >= 2:
                try:
                    parameters["x"] = int(coord[0])
                    parameters["y"] = int(coord[1])
                except Exception:
                    pass
        elif "point" in parameters and isinstance(parameters["point"], dict):
            p = parameters.pop("point")
            if "x" in p and "y" in p:
                try:
                    parameters["x"] = int(p["x"])
                    parameters["y"] = int(p["y"])
                except Exception:
                    pass

        # 尝试把可转换为 int 的 x/y 强制转换
        if "x" in parameters and "y" in parameters:
            try:
                parameters["x"] = int(parameters["x"])
                parameters["y"] = int(parameters["y"])
            except Exception:
                pass

    return action, parameters


def smart_size(image_url, point, factor, min_pixels, max_pixels, vl_high_resolution_images):
    if Image is None:
        raise RuntimeError("Pillow 未安装。请运行: pip install pillow")

    response = requests.get(image_url)
    response.raise_for_status()
    image = Image.open(BytesIO(response.content))

    height = image.height
    width = image.width

    if vl_high_resolution_images:
        max_pixels = 16384 * 28 * 28

    # 将高度和宽度调整为 factor 的整数倍
    h_bar = round(height / factor) * factor
    w_bar = round(width / factor) * factor

    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = max(math.floor(height / beta / factor) * factor, factor)
        w_bar = max(math.floor(width / beta / factor) * factor, factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = max(math.ceil(height * beta / factor) * factor, factor)
        w_bar = max(math.ceil(width * beta / factor) * factor, factor)

    abs_x1 = int(point["x"] / w_bar * width)
    abs_y1 = int(point["y"] / h_bar * height)
    return abs_x1, abs_y1


SCROLL_AMOUNTS = {
    "small": 50,
    "medium": 200,
    "large": 500,
}


def execute_gui_action(gui_action, gui_parameters, mapped_x=None, mapped_y=None, dry_run=True):
    print(f"执行动作: {gui_action}, 参数: {gui_parameters}, 映射坐标: {(mapped_x, mapped_y)}")

    if gui_action == "CLICK":
        if "x" not in gui_parameters or "y" not in gui_parameters:
            print("错误: CLICK 缺少 x/y")
            return
        if dry_run or pyautogui is None:
            print(f"[DRY RUN] 点击: ({mapped_x}, {mapped_y})")
            return
        try:
            pyautogui.click(mapped_x, mapped_y)
        except Exception as e:
            print(f"点击失败: {e}")

    elif gui_action == "TYPE":
        if "text" not in gui_parameters:
            print("错误: TYPE 缺少 text")
            return
        text_to_type = gui_parameters["text"]
        needs_enter = gui_parameters.get("needs_enter", False)
        if dry_run or pyautogui is None:
            print(f"[DRY RUN] 输入: {text_to_type}, 回车: {needs_enter}")
            return
        pyautogui.write(text_to_type)
        if needs_enter:
            pyautogui.press("enter")

    elif gui_action == "SCROLL":
        direction = gui_parameters.get("direction", "down").lower()
        amount_key = gui_parameters.get("amount", "medium").lower()
        scroll_value = SCROLL_AMOUNTS.get(amount_key, SCROLL_AMOUNTS["medium"]) 
        if dry_run or pyautogui is None:
            print(f"[DRY RUN] 滚动 {direction} {scroll_value}")
            return
        if direction == "up":
            pyautogui.scroll(scroll_value)
        else:
            pyautogui.scroll(-scroll_value)

    elif gui_action == "KEY_PRESS":
        key_to_press = gui_parameters.get("key")
        if not key_to_press:
            print("错误: KEY_PRESS 缺少 key")
            return
        if dry_run or pyautogui is None:
            print(f"[DRY RUN] 按键: {key_to_press}")
            return
        pyautogui.press(key_to_press)

    elif gui_action == "FINISH":
        print("任务完成:", gui_parameters.get("message", "任务已完成"))

    elif gui_action == "FAIL":
        print("任务失败:", gui_parameters.get("reason", "未知原因"))

    else:
        print("未知动作类型:", gui_action)

    time.sleep(1)


if __name__ == "__main__":
    # 示例用法
    original_image_url = "https://img.alicdn.com/imgextra/i2/O1CN016iJ8ob1C3xP1s2M6z_!!6000000000026-2-tps-3008-1758.png"
    instruction = "帮我打开浏览器。"

    min_pixels = 4 * 28 * 28
    max_pixels = 1280 * 28 * 28
    factor = 28

    # 默认干运行，不会真实点击；要执行真实操作，请设置环境变量 GUI_DRY_RUN=0
    dry_run = os.getenv("GUI_DRY_RUN", "1") != "0"

    vl_high_resolution_images = True

    try:
        model_response = get_response(original_image_url,
                                      instruction,
                                      vl_high_resolution_images=vl_high_resolution_images,
                                      min_pixels=min_pixels,
                                      max_pixels=max_pixels)
        print("模型原始回复:\n", model_response)

        response_dict = parse_json(model_response)
        action = response_dict["action"]
        parameters = response_dict["parameters"]

        mapped_x, mapped_y = smart_size(original_image_url,
                                        parameters,
                                        factor=factor,
                                        min_pixels=min_pixels,
                                        max_pixels=max_pixels,
                                        vl_high_resolution_images=vl_high_resolution_images)

        execute_gui_action(action, parameters, mapped_x, mapped_y, dry_run=dry_run)

    except Exception as e:
        print("执行流程出错:", e)
        sys.exit(1)
