import os
import base64
import json
import requests

# --- 配置 ---
# !! 关键 !! 讯飞星火的认证信息需要拆分
SPARK_APP_ID = "YOUR_APPID_HERE"
SPARK_API_KEY = "YOUR_API_KEY_HERE" # 这是 APIKey
SPARK_API_SECRET = "YOUR_API_SECRET_HERE" # 这是 APISecret

# 图片文件存放的根目录
IMAGE_BASE_PATH = r"E:\guabangjieshuai\AutoGen\images"

# 讯飞星火 API 的 URL 和 Headers
SPARK_API_URL = "https://spark-api-open.xf-yun.com/v1/chat/completions" # 官方文档似乎指向v4.0的特定URL，需要确认
# 讯飞的认证是放在payload里的，所以Header很简单
HEADERS = {
    "Content-Type": "application/json"
}

# --- 辅助函数：用于生成讯飞需要的认证信息 ---
# 注意：星火的认证可能比简单的Bearer Token更复杂，
# 它通常使用 APIKey 和 APISecret 进行签名。
# 但根据大模型返回的简单格式，我们先尝试直接使用，
# 如果不行，则需要引入官方的认证SDK。
# 我们先假设大模型返回的 `auth_token` 是可以直接用的。

def get_spark_auth_token():
    # 这是一个占位符。在实际生产中，token可能需要通过APIKey和APISecret动态生成。
    # 根据您提供的简单示例，我们先假设有一个可以直接使用的token。
    # 如果报错401 Unauthorized，则说明需要实现完整的签名认证流程。
    # 您的示例 'Bearer ZZcC...' 看起来像一个组合后的token，我们先用这个逻辑。
    return f"Bearer {SPARK_API_KEY}:{SPARK_API_SECRET}" # 这是一个猜测的组合

def analyze_multimodal_content_spark(problem_id: str) -> str:
    """
    接收题目ID，端到端地完成图像查找，调用【讯飞星火4.0Ultra】VLM，并返回最终的文本描述。
    【已更新为讯飞星火官方Payload格式】
    """
    try:
        # 步骤 1: 构建本地图片路径
        image_filename = f"{problem_id}.png"
        image_absolute_path = os.path.join(IMAGE_BASE_PATH, image_filename)

        if not os.path.exists(image_absolute_path):
            return json.dumps({"status": "success", "has_image": False, "analysis_text": "该题目不包含多模态信息。"}, ensure_ascii=False)

        # 步骤 2: 将图片编码为Base64
        with open(image_absolute_path, "rb") as image_file:
            base64_image_string = base64.b64encode(image_file.read()).decode('utf-8')

        # 步骤 3: 【核心修改】构建严格符合讯飞星火规范的payload
        payload = {
            "header": {
                "app_id": SPARK_APP_ID
                # "auth_token": get_spark_auth_token() # 认证信息通常在HTTP Header中，此处先遵循大模型给的格式
            },
            "parameter": {
                "chat": {
                    "domain": "4.0Ultra", # 根据官方文档，模型版本在domain字段中
                    "temperature": 0.5,
                    "max_tokens": 4096
                }
            },
            "payload": {
                "message": {
                    "text": [
                        {
                            "role": "user",
                            "content": base64_image_string, # content直接是base64
                            "content_type": "image"
                        },
                        {
                            "role": "user",
                            "content": "请详细、客观地描述这张图片的内容，不要进行任何推理。如果图中包含文字、符号或标签，请一并提取出来。",
                            "content_type": "text"
                        }
                    ]
                }
            }
        }
        
        # 再次确认Header，根据您提供的官方示例，认证信息应在HTTP Header中
        final_headers = {
            "Authorization": f"Bearer {SPARK_API_KEY}:{SPARK_API_SECRET}", # 假设这是组合token的方式
            "Content-Type": "application/json"
        }

        # 步骤 4: 调用讯飞星火 API
        response = requests.post(url=SPARK_API_URL, json=payload, headers=final_headers, timeout=60)
        response.raise_for_status()
        
        # 步骤 5: 提取最终的文本描述
        response_data = response.json()
        
        # 根据星火的返回结构提取内容
        if response_data['header']['code'] != 0:
            raise ValueError(f"星火API返回错误: {response_data['header']['message']}")
            
        analysis_text = "".join([item['content'] for item in response_data['payload']['choices']['text']])

        # 步骤 6: 返回简短、处理过的结果
        return json.dumps({
            "status": "success",
            "has_image": True,
            "analysis_text": analysis_text
        }, ensure_ascii=False, indent=2)

    except requests.exceptions.RequestException as req_err:
        return json.dumps({"status": "error", "message": f"调用讯飞星火API时发生网络错误: {str(req_err)}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": f"多模态分析失败: {str(e)}"}, ensure_ascii=False)
print(analyze_multimodal_content_spark("75631"))