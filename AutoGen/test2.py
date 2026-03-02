import os
import base64
import json

# --- 配置 ---
# 图片文件存放的根目录，请根据您的实际情况修改
# 使用r''来处理Windows路径，避免反斜杠问题
IMAGE_BASE_PATH = r"E:\guabangjieshuai\AutoGen\images"

def get_multimodal_info(problem_id: str) -> str:
    """
    接收题目ID，自动构建本地图片路径，读取图片并返回其Base64编码。
    """
    try:
        # 1. 根据 problem_id 自动构建本地图片的绝对路径
        # 假设图片命名规则为 "problem_id.png"
        image_filename = f"{problem_id}.png"
        image_absolute_path = os.path.join(IMAGE_BASE_PATH, image_filename)

        # 2. 检查文件是否存在
        if not os.path.exists(image_absolute_path):
            return json.dumps({
                "status": "success", 
                "has_image": False,
                "message": f"在路径 {image_absolute_path} 未找到图片文件。"
            }, ensure_ascii=False, indent=2)

        # 3. 读取图片文件并进行Base64编码
        with open(image_absolute_path, "rb") as image_file:
            base64_image_string = base64.b64encode(image_file.read()).decode('utf-8')

        # 4. 返回包含Base64字符串的结构化JSON
        # 我们还附带了Data URI前缀，方便LLM直接使用
        return json.dumps({
            "status": "success",
            "has_image": True,
            "source_path": image_absolute_path,
            "base64_image": base64_image_string,
            "data_uri": f"data:image/png;base64,{base64_image_string}"
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "error", 
            "message": f"处理图片时发生未知错误: {str(e)}"
        }, ensure_ascii=False, indent=2)
    
print(get_multimodal_info("75631"))