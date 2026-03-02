"""
多模态图像分析工具
基于1.md设计实现的图像分析和多模态处理工具
根据SiliconFlow API格式实现多模态调用
"""

import os
import json
import base64
from typing import Dict, Any
import requests
from crewai.tools import tool
from dotenv import load_dotenv

# 确保加载环境变量
load_dotenv()


def _resolve_image_full_path(image_path: str) -> str:
    """解析并定位题目图片的真实绝对路径。
    支持以下输入形式：
    - 绝对路径：直接返回
    - 相对路径：优先解析为项目内 `crewAI/question/` 下的文件
    - 以 `question/` 或 `./question/` 开头：解析文件名后拼接 `crewAI/question/`
    - 以 `@question/` 开头：语义别名，映射到 `crewAI/question/`
    """
    # 预处理
    candidate = (image_path or "").strip().strip('"').strip("'")
    if not candidate:
        return image_path

    # 绝对路径直接返回
    if os.path.isabs(candidate) and os.path.exists(candidate):
        return os.path.normpath(candidate)

    # 计算项目内 question 目录：.../crewAI/question
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, "..", "..", "..", ".."))
    # 规范的题图目录为 <project_root>/crewAI/question
    crewai_question_dir = os.path.join(project_root, "crewAI", "question")

    def _strip_prefix(path: str) -> str:
        normalized = path.replace("\\", "/")
        for prefix in ("@question/", "question/", "./question/"):
            if normalized.startswith(prefix):
                return normalized[len(prefix):]
        return path

    # 去掉别名前缀，还原为相对文件名
    relative_name = _strip_prefix(candidate)

    # 候选路径顺序：
    candidates = [
        os.path.join(crewai_question_dir, relative_name),
        os.path.join("question", relative_name),  # 兼容以工作目录为根的旧相对路径
        candidate,  # 原样（以防用户传入其它相对层级）
    ]

    for p in candidates:
        if os.path.exists(p):
            return os.path.normpath(p)

    # 没找到则回退为标准的 crewAI/question 下路径（便于报错信息提示）
    return os.path.normpath(os.path.join(crewai_question_dir, relative_name))


@tool
def analyze_image_phase1(image_path: str) -> str:
    """
    阶段1：客观描述图像内容
    使用SiliconFlow多模态API进行图像分析
    
    Args:
        image_path: 图像文件路径
        
    Returns:
        JSON格式的图像描述结果
    """
    try:
        # 统一解析题目图片真实路径（支持 @question/ 别名）
        full_path = _resolve_image_full_path(image_path)
            
        if not os.path.exists(full_path):
            return json.dumps({
                "error": f"图像文件不存在: {image_path} (查找路径: {full_path})",
                "analysis_phase": "phase1"
            }, ensure_ascii=False, indent=2)
        
        # 获取API配置
        api_url = os.getenv('OPENAI_API_BASE_URL', 'https://api.siliconflow.cn/v1').strip('"').rstrip('/')
        api_key = os.getenv('OPENAI_API_KEY', '').strip('"')
        model = 'Pro/Qwen/Qwen2.5-VL-7B-Instruct'
        
        if not api_key:
            return _generate_mock_image_description(full_path, "API key not available")
        
        # 编码图像
        with open(full_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # 根据SiliconFlow API格式构建请求
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # 客观描述的提示词
        description_prompt = """Please describe the content in this image objectively and in detail, including:
1. The overall layout and structure of the image
2. Mathematical elements such as coordinate axes, grids, and curves
3. Characters, numbers, and symbols
4. Visual features such as color and shape
5. Key information points in the image

Please describe in clear and accurate language, do not explain or analyze, only describe what you see."""
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": description_prompt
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
            "max_tokens": 3000,
            "temperature": 0.1
        }
        
        response = requests.post(
            f"{api_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=40
        )
        response.raise_for_status()
        
        result = response.json()
        description = result['choices'][0]['message']['content']
        
        # 返回纯文本格式，便于智能体处理
        return f"""Image analysis results：
status: Analysis successful

Image content description：
{description}"""
        
    except Exception as e:
        return _generate_mock_image_description(full_path if 'full_path' in locals() else image_path, str(e))


@tool
def analyze_image_phase2(image_path: str, problem_text: str) -> str:
    """
    阶段2：结合题目文本和图像进行深度分析
    使用SiliconFlow多模态API进行深度分析
    
    Args:
        image_path: 图像文件路径
        problem_text: 题目文本内容
        
    Returns:
        纯文本格式的深度分析结果
    """
    try:
        # 统一解析题目图片真实路径（支持 @question/ 别名）
        full_path = _resolve_image_full_path(image_path)
            
        if not os.path.exists(full_path):
            return f"图像分析失败（路径: {image_path}）：文件不存在 - {full_path}"
            
        # 获取API配置
        api_url = os.getenv('OPENAI_API_BASE_URL', 'https://api.siliconflow.cn/v1/').strip('"')  # 移除可能的引号
        api_key = os.getenv('SILICON_API_KEY', '').strip('"')  # 移除可能的引号
        model = 'Pro/Qwen/Qwen2.5-VL-7B-Instruct'  # 修正模型名称
        
        if not api_key:
            return _generate_mock_deep_analysis(problem_text, image_path)
        
        # 编码图像
        with open(full_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # 根据SiliconFlow API格式构建请求
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # 深度分析的提示词
        analysis_prompt = f"""请仔细分析这张图像和题目，进行深度认知分析：

题目文本：
{problem_text}

请从以下几个维度进行分析：
1. 图像中的关键信息识别（曲线、坐标轴、数值、标记等）
2. 图像信息与题目的对应关系
3. 每个选项的正确性分析
4. 学生可能的错误理解点
5. 认知难点和易错点分析
6. 解题思路和方法指导

请以结构化的JSON格式返回分析结果，包含以下字段：
- key_elements: 图像关键元素分析
- problem_correlation: 图像与题目的对应关系
- options_analysis: 各选项分析
- error_points: 易错点分析
- cognitive_difficulty: 认知难点
- solution_guidance: 解题指导
"""
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": analysis_prompt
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
            "temperature": 0.1
        }
        
        response = requests.post(
            f"{api_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=40  # 减少超时时间，匹配成功测试的配置
        )
        response.raise_for_status()
        
        result = response.json()
        analysis = result['choices'][0]['message']['content']
        
        # 返回纯文本格式
        return f"""图像深度分析结果（Phase 2）：
路径: {full_path}
题目: {problem_text}
状态: 分析成功

深度分析内容：
{analysis}"""
        
    except Exception as e:
        return f"图像深度分析失败（路径: {image_path}）：{str(e)}"


def _generate_mock_image_description(image_path: str, error_msg: str = None) -> str:
    """生成模拟的图像描述"""
    mock_description = f"""
这是一张物理题目配图，显示了汽车通过ETC的v-t图像。
图像中包含：
- 横坐标：时间t，标注了t₁、t₂、t₃三个关键时间点
- 纵坐标：速度v
- 速度-时间曲线：从初始速度逐渐减少到0（在t₁时刻），然后保持为0一段时间（t₁到t₂），最后又逐渐增加（t₂到t₃）
- 整个图像呈现先减速、静止、再加速的过程
"""
    
    # 返回纯文本格式
    result_text = f"""图像分析结果（Phase 1 - 模拟数据）：
路径: {image_path}
状态: 使用模拟数据（API不可用）

图像内容描述：
{mock_description.strip()}"""
    
    if error_msg:
        result_text += f"\n\n错误信息: {error_msg}"
    
    return result_text


def _generate_mock_deep_analysis(problem_text: str, context: str) -> str:
    """生成模拟的深度分析"""
    mock_analysis = f"""基于题目文本和v-t图像的深度分析：

题目内容：{problem_text}

关键元素分析：
- v-t图像显示速度随时间变化
- 0~t₁阶段：速度从正值减少到0
- t₁~t₂阶段：速度保持为0  
- t₂~t₃阶段：速度从0增加到正值

图像与题目对应关系：
图像清晰显示了汽车通过ETC时的运动状态变化过程

各选项分析：
A. 0~t₁内做匀减速直线运动 - 需要看图像中的速度变化是否为直线
B. t₁~t₂内汽车静止 - 图像显示这段时间速度为0
C. 0~t₁和t₂~t₃内加速度方向相同 - 需要分析速度变化的斜率
D. 0~t₁和t₂~t₃内速度方向相反 - 需要看速度的正负

易错点分析：
- 容易混淆速度和加速度的概念
- 可能忽略图像中速度的正负号含义
- 容易误解加速度方向与速度方向的关系

认知难点：理解v-t图像中速度变化与加速度的关系

解题指导：通过分析图像中各阶段的速度变化特征，结合运动学基本概念进行判断
"""
    
    result_text = f"""图像深度分析结果（Phase 2 - 模拟数据）：
路径: 题目文件
题目: {problem_text[:50]}...
状态: 使用模拟数据（API不可用）

深度分析内容：
{mock_analysis}

注：{context}"""
    
    return result_text
