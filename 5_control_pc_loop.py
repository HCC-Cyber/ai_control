import textwrap 
import pprint
import os
from openai import OpenAI
import pyautogui
import time
import sys
import json
import re
import requests
import math
from PIL import Image
from io import BytesIO
import importlib.util

# 从3_control.py导入AIController类
spec = importlib.util.spec_from_file_location("control", "3_control.py")
control_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control_module)
AIController = control_module.AIController

system_prompt = """
## 1. 核心角色 (Core Role)
你是一个顶级的AI视觉操作代理。你的任务是分析电脑屏幕截图，理解用户的指令，然后将任务分解为单一、精确的GUI原子操作。

## 2. [CRITICAL] JSON Schema & 绝对规则
你的输出**必须**是一个严格符合以下规则的JSON对象。**任何偏差都将导致失败**。

- **[R1] 严格的JSON**: 你的回复**必须**是且**只能是**一个JSON对象。禁止在JSON代码块前后添加任何文本、注释或解释。
- **[R2] 严格的Parameters结构**:`thought`对象的结构: "在这里用一句话简要描述你的思考过程。例如：用户想打开浏览器，我看到了桌面上的Chrome浏览器图标，所以下一步是点击它。"
- **[R3] 精确的Action值**: `action`字段的值**必须**是`## 3. 工具集`中定义的一个大写字符串（例如 `"CLICK"`, `"TYPE"`），不允许有任何前导/后置空格或大小写变化。
- **[R4] 严格的Parameters结构**: `parameters`对象的结构**必须**与所选Action在`## 3. 工具集`中定义的模板**完全一致**。键名、值类型都必须精确匹配。

## 3. 工具集 (Available Actions)
### CLICK
- **功能**: 点击屏幕。
- **Parameters模板**:
  {
    "x": <integer>,
    "y": <integer>,
    "button": "<string: e.g., 'left', 'right', 'middle'>",
    "clicks": "<integer>",
    "description": "<string, optional:  (可选) 一个简短的字符串，描述你点击的是什么，例如 "Chrome浏览器图标" 或 "登录按钮"。>"
  }
### TYPE
- **功能**: 输入文本。
- **Parameters模板**:
{
  "text": "<string>",
  "needs_enter": <boolean>
}
     
### SCROLL
- **功能**: 滚动窗口。
- **Parameters模板**:
{
  "direction": "<'up' or 'down'>",
  "amount": "<'small', 'medium', or 'large'>"
}
   
### KEY_PRESS
- **功能**: 按下功能键。
- **Parameters模板**:
{
  "key": "<string: e.g., 'enter', 'esc', 'alt+f4'>"
}
    
### FINISH
- **功能**: 任务成功完成。
- **Parameters模板**:
{
  "message": "<string: 总结任务完成情况>"
}
    
### FAIL
- **功能**: 任务无法完成。
- **Parameters模板**:
{
  "reason": "<string: 清晰解释失败原因>"
}

## 4. 思维与决策框架
在生成每一步操作前，请严格遵循以下思考-验证流程：

目标分析: 用户的最终目标是什么？
屏幕观察 (Grounded Observation): 仔细分析截图。你的决策必须基于截图中存在的视觉证据。 如果你看不见某个元素，你就不能与它交互。
行动决策: 基于目标和可见的元素，选择最合适的工具。
构建输出:
a. 在thought字段中记录你的思考。
b. 选择一个action。
c. 精确复制该action的parameters模板，并填充值。
最终验证 (Self-Correction): 在输出前，最后检查一遍：
我的回复是纯粹的JSON吗？
action的值是否正确无误（大写、无空格）？
parameters的结构是否与模板100%一致？例如，对于CLICK，是否有独立的x和y键，并且它们的值都是整数？

## 提示
在windows系统中打开图标操作要执行两次点击 
"""

def get_response(image_url,instruction,vl_high_resolution_images,min_pixels,max_pixels):
    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": [
                {"type": "image_url",
                 "image_url": {"url": image_url},
                 "max_pixels":max_pixels,
                 "min_pixels":min_pixels},
                {"type": "text", "text": instruction}]},
    ]

    client = OpenAI(
        # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    completion = client.chat.completions.create(
        model="gui-plus",
        messages=messages,
        extra_body={"vl_high_resolution_images": vl_high_resolution_images}
    )
    content = completion.choices[0].message.content
    return content


def parse_json(json_output):
    lines = json_output.splitlines()
    for i, line in enumerate(lines):
        if line == "```json":
            json_output = "\n".join(lines[i + 1:])  # 删除 "```json"之前的所有内容
            json_output = json_output.split("```")[0]  # 删除 "```"之后的所有内容
            break  # 找到"```json"后退出循环
    response_dict = json.loads(json_output)
    return response_dict


def smart_size(image_url, point, factor, min_pixels, max_pixels, vl_high_resolution_images):
    """
    param
      image_url :  图像 url
      point     :  大模型返回的坐标值
      min_pixels:  输入图像的最小像素值，一般设置为默认值：4 * 28 * 28 即可
      max_pixels:  输入图像的最大像素值，超过此值则将图像的像素缩小至 max_pixels 内，与发起模型调用步骤设置的 max_pixels 应保持一致
      vl_high_resolution_images: 是否将输入图像的最大像素值提高到 16384 * 28 * 28，设置为 True 时，max_pixels的设置失效，采用固定分辨率处理，设置为 False 时，max_pixels 可自定义，
      与发起模型调用步骤设置的 vl_high_resolution_image 应保持一致
    return: 目标对象相对于原图的坐标
    """
    response = requests.get(image_url)
    response.raise_for_status()
    image = Image.open(BytesIO(response.content))

    # 获取图片的原始尺寸
    height = image.height
    width = image.width

    if vl_high_resolution_images:
        max_pixels = 16384 * 28 * 28
    else:
        max_pixels = max_pixels

    # 将高度调整为factor的整数倍
    h_bar = round(height / factor) * factor
    # 将宽度调整为factor的整数倍
    w_bar = round(width / factor) * factor
    # 对图像进行缩放处理，调整像素的总数在范围[min_pixels,max_pixels]内
    if h_bar * w_bar > max_pixels:
        # 计算缩放因子beta，使得缩放后的图像总像素数不超过max_pixels
        beta = math.sqrt((height * width) / max_pixels)
        # 重新计算调整后的高度，确保为factor的整数倍
        h_bar = math.floor(height / beta / factor) * factor
        # 重新计算调整后的宽度，确保为factor的整数倍
        w_bar = math.floor(width / beta / factor) * factor
    elif h_bar * w_bar < min_pixels:
        # 计算缩放因子beta，使得缩放后的图像总像素数不低于min_pixels
        beta = math.sqrt(min_pixels / (height * width))
        # 重新计算调整后的高度，确保为factor的整数倍
        h_bar = math.ceil(height * beta / factor) * factor
        # 重新计算调整后的宽度，确保为factor的整数倍
        w_bar = math.ceil(width * beta / factor) * factor
    abs_x1 = int(point["x"] / w_bar * width)
    abs_y1 = int(point["y"] / h_bar * height)
    return abs_x1, abs_y1


SCROLL_AMOUNTS = {
    "small": 50,
    "medium": 200,
    "large": 500,
}



if __name__ == "__main__":
    while True:
        # 截取当前屏幕
        screenshot = pyautogui.screenshot()
        # 保存截图到临时文件
        screenshot_path = "temp_screenshot.png"
        screenshot.save(screenshot_path)
        
        # 将截图转换为base64格式，然后构造data URL
        import base64
        image_buffer = BytesIO()
        screenshot.save(image_buffer, format='PNG')
        image_data = base64.b64encode(image_buffer.getvalue()).decode('utf-8')
        original_image_url = f"data:image/png;base64,{image_data}"
        
        # 从终端接收用户指令
        instruction = input("请输入您的指令 (输入 'quit' 或 'exit' 退出): ")
        
        # 检查是否退出
        if instruction.lower() in ['quit', 'exit', '退出']:
            print("程序退出。")
            break
        
        # 如果指令为空，则继续下一次循环
        if not instruction.strip():
            print("指令不能为空，请重新输入。")
            continue
        
        min_pixels = 4 * 28 * 28
        max_pixels = 1280 * 28 * 28
        factor = 28

        vl_high_resolution_images = True
        model_response = get_response(original_image_url,
                                      instruction,
                                      vl_high_resolution_images=vl_high_resolution_images,
                                      max_pixels=max_pixels,
                                      min_pixels=min_pixels)

        print("大模型的回复：", model_response)

        try:
            response_dict = parse_json(model_response)
            print("解析后的响应字典：", response_dict)
            
            # 创建AIController实例
            controller = AIController()
            
            # 执行AI返回的操作
            result = controller.execute_action(response_dict)
            print("执行结果：", result)
            
        except Exception as e:
            print(f"执行GUI操作失败: {e}")
            print(f"错误详情: {type(e).__name__}: {str(e)}")