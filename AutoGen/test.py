# from collect_dkg_data import collect_dkg_data
# # 调用函数获取数据
# data = collect_dkg_data(student_id="90208", skill_id="75631")

# # 返回数据
# print(data)
# # --- 辅助函数：用于在API调用失败或未配置时提供回退 ---
import os
import json
import base64
import requests
# --- 核心技能函数 ---
def analyze_multimodal_content(image_path: str) -> str:
    """
    阶段1：客观描述图像内容。
    通过调用SiliconFlow多模态API，分析给定本地路径的图像。
    """
    try:
        # 1. 检查文件路径是否存在
        if not os.path.exists(image_path):
            return json.dumps({
                "status": "error",
                "message": f"图像文件在指定路径不存在: {image_path}",
                "analysis_phase": "phase1"
            }, ensure_ascii=False)
        
        # 2. 从环境变量安全地获取API配置
        api_url = os.getenv('SILICON_MULTIMODAL_URL', 'https://spark-api-open.xf-yun.com/v1/')
        api_key = os.getenv('SILICON_API_KEY', 'tqNYNuoKOPjhJqCweoVk:WVHWAjUQYEDOzZyKXbzF')
        model = os.getenv('SILICON_MULTIMODAL_MODEL', 'generalv3.5')
        
        # 3. 如果未配置API Key，则调用回退函数并返回模拟结果
        if not api_key:
            print("警告: 未找到 SILICON_MULTIMODAL_API_KEY 环境变量。返回模拟数据。")
            return _generate_mock_image_description(image_path)
        
        # 4. 读取图像文件并进行Base64编码
        with open(image_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # 5. 构建API请求头和请求体
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "请客观详细地描述这张图片中的内容，包括文字、数学公式、几何图形、图表等所有可见元素。请保持客观中性，不要进行任何推理或解释。"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.1 # 使用低温以获得更客观、一致的描述
        }
        
        # 6. 发送POST请求
        response = requests.post(
            f"{api_url}chat/completions",
            headers=headers,
            json=payload,
            timeout=45 # 增加超时以应对大型图片
        )
        response.raise_for_status() # 如果HTTP状态码不是2xx，则抛出异常
        
        # 7. 解析结果并返回结构化的JSON字符串
        result = response.json()
        description = result['choices'][0]['message']['content']
        
        return json.dumps({
            "analysis_phase": "phase1",
            "image_path": image_path,
            "image_description": description,
            "status": "success"
        }, ensure_ascii=False, indent=2)

    except requests.exceptions.RequestException as req_err:
        # 捕捉网络相关的错误
        return f"API请求失败: {str(req_err)}"
    except Exception as e:
        # 捕捉所有其他潜在的错误
        return f"未知错误: {str(e)}"

data = analyze_multimodal_content("E:\\guabangjieshuai\\AutoGen\\images\\75631.png")

print(data)


