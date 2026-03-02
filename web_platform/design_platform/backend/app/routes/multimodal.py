"""
多模态分析API路由
"""
import base64
import json
import logging
import os
import requests
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

class MultimodalAnalysisRequest(BaseModel):
    image_url: Optional[str] = None
    image_base64: Optional[str] = None
    problem_text: Optional[str] = ""
    analysis_type: Optional[str] = "full"

class MultimodalAnalysisResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    message: Optional[str] = None

@router.post("/analyze", response_model=MultimodalAnalysisResponse)
async def analyze_multimodal_content(request: MultimodalAnalysisRequest):
    """
    分析图像内容
    """
    try:
        logger.info(f"🖼️ 开始多模态分析，类型: {request.analysis_type}")
        
        # 检查输入
        if not request.image_url and not request.image_base64:
            raise HTTPException(status_code=400, detail="必须提供image_url或image_base64")
        
        # 获取API配置
        api_key = settings.SILICONFLOW_API_KEY
        if not api_key:
            logger.warning("⚠️ 硅基流动API Key未配置，返回模拟数据")
            return _generate_mock_analysis_response(request.problem_text)
        
        # 准备图像数据
        if request.image_base64:
            image_data = request.image_base64
        else:
            # 如果提供的是URL，需要下载并转换为base64
            try:
                response = requests.get(request.image_url, timeout=10)
                response.raise_for_status()
                image_data = base64.b64encode(response.content).decode('utf-8')
            except Exception as e:
                logger.error(f"❌ 下载图片失败: {e}")
                raise HTTPException(status_code=400, detail=f"无法下载图片: {str(e)}")
        
        # 调用多模态分析API
        result = _call_vision_api(
            image_base64=image_data,
            problem_text=request.problem_text,
            analysis_type=request.analysis_type
        )
        
        logger.info("✅ 多模态分析完成")
        return MultimodalAnalysisResponse(
            success=True,
            data=result,
            message="分析完成"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 多模态分析失败: {e}")
        # 返回模拟数据作为降级方案
        return _generate_mock_analysis_response(request.problem_text, str(e))

def _call_vision_api(
    image_base64: str, 
    problem_text: str, 
    analysis_type: str = "full"
) -> Dict[str, Any]:
    """
    调用视觉分析API
    """
    try:
        api_key = settings.SILICONFLOW_API_KEY
        api_url = "https://api.siliconflow.cn/v1/chat/completions"
        
        # 构建分析提示词
        if analysis_type == "description":
            prompt = """请分析这张图片，并严格按照以下JSON格式输出：

{
  "image_description": "客观详细地描述图片中的内容，包括文字、数学公式、几何图形、图表等所有可见元素",
  "latex_formulas": [
    {
      "latex": "$公式的LaTeX格式$",
      "raw": "公式的原始文本"
    }
  ]
}

要求：
1. 必须输出有效的JSON格式
2. image_description字段必须包含
3. 如果图片中有数学公式，必须在latex_formulas数组中提供LaTeX格式
4. 如果没有数学公式，latex_formulas设为空数组[]
5. 保持客观中性，不要进行推理或解释

LaTeX格式示例：
- 简单公式：$x^2 + 2x + 1 = 0$
- 复杂公式：$Q^*(s,a) = E[R_{t+1} + \\gamma \\max_{a'} Q^*(S_{t+1}, a')]$"""
        elif analysis_type == "deep_analysis":
            prompt = f"""
基于以下题目文本和图像，进行深度分析：

题目文本：{problem_text}

请分析：
1. 图像中涉及的主要知识技能点
2. 图像在解题过程中的作用和重要性
3. 可能的解题思路或方法
4. 学生在处理此类图像题目时可能遇到的困难

请以JSON格式返回结果。
"""
        else:  # full analysis (custom)
            prompt = f"""请对这张图片进行教育场景下的多模态分析，并严格按照以下JSON格式输出：

{{
  "image_description": "图像内容的客观描述：这张图片展示了什么内容？包含哪些文字、公式、图形等元素？",
  "key_elements": [
    "识别的关键元素：文字、公式、图形等：具体列出图片中的关键元素"
  ],
  "identified_skills": [
    "涉及的技能点1",
    "涉及的技能点2"
  ],
  "multimodal_role": "图像在教育场景中的作用：这张图片可以用于什么教学目的？",
  "cognitive_difficulty": [
    "认知难点分析：对于学习者来说，理解这张图片可能遇到哪些困难？"
  ],
  "solution_guidance": "解题指导建议：如何引导学生理解和分析这张图片？",
  "latex_formulas": [
    {{
      "latex": "$公式的LaTeX格式$",
      "raw": "公式的原始文本"
    }}
  ]
}}

题目背景：{problem_text}

要求：
1. 必须输出有效的JSON格式
2. 所有字段都必须包含
3. 如果图片中有数学公式，必须在latex_formulas数组中提供LaTeX格式
4. 如果没有数学公式，latex_formulas设为空数组[]
5. 数组字段即使只有一个元素也要用数组格式

LaTeX格式示例：
- 简单公式：$x^2 + 2x + 1 = 0$
- 复杂公式：$Q^*(s,a) = E[R_{{t+1}} + \\gamma \\max_{{a'}} Q^*(S_{{t+1}}, a')]$"""
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "Pro/Qwen/Qwen2.5-VL-7B-Instruct",  # 使用多模态模型
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 3000,
            "temperature": 0.1
        }
        
        logger.info(f"🚀 调用硅基流动视觉API: {api_url}")
        
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        analysis_text = result['choices'][0]['message']['content']

        logger.info("✅ API调用成功")
        logger.info(f"🔍 原始分析文本 (完整): {analysis_text}")

        # 解析分析结果
        parsed_result = _parse_analysis_result(analysis_text, analysis_type)
        logger.info(f"🔍 解析后结果: {parsed_result}")

        return parsed_result
        
    except Exception as e:
        logger.error(f"❌ 硅基流动API调用失败: {e}")
        raise e

def _parse_analysis_result(analysis_text: str, analysis_type: str) -> Dict[str, Any]:
    """
    解析分析结果
    """
    logger.info(f"🔍 开始解析分析文本: {analysis_text[:200]}...")

    try:
        # 尝试直接解析JSON格式的结果
        if analysis_text.strip().startswith('{'):
            parsed_result = json.loads(analysis_text)
            # 确保包含必要的字段
            if "latex_formulas" not in parsed_result:
                parsed_result["latex_formulas"] = []
            parsed_result["analysis_phase"] = "api_success"
            parsed_result["status"] = "completed"
            logger.info("✅ 直接JSON解析成功")
            return parsed_result
    except Exception as e:
        logger.error(f"❌ 直接JSON解析失败: {e}")

    # 尝试从文本中提取JSON内容
    try:
        import re
        # 查找文本中的JSON块
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        json_matches = re.findall(json_pattern, analysis_text, re.DOTALL)

        for json_match in json_matches:
            try:
                parsed_result = json.loads(json_match)
                if "image_description" in parsed_result or "latex_formulas" in parsed_result:
                    # 确保包含必要的字段
                    if "latex_formulas" not in parsed_result:
                        parsed_result["latex_formulas"] = []
                    parsed_result["analysis_phase"] = "api_success"
                    parsed_result["status"] = "completed"
                    logger.info("✅ 从文本中提取JSON成功")
                    return parsed_result
            except:
                continue
    except Exception as e:
        logger.error(f"❌ 从文本提取JSON失败: {e}")

    # 如果都失败了，从文本中提取结构化信息
    logger.info("🔄 使用文本提取方式")
    image_description = _extract_image_description(analysis_text)
    key_elements = _extract_key_elements(analysis_text)
    skills = _extract_skills(analysis_text)
    multimodal_role = _extract_multimodal_role(analysis_text)
    cognitive_difficulty = _extract_cognitive_difficulty(analysis_text)
    solution_guidance = _extract_solution_guidance(analysis_text)
    latex_formulas = _extract_latex_formulas(analysis_text)

    return {
        "image_description": image_description,
        "key_elements": key_elements,
        "identified_skills": skills,
        "multimodal_role": multimodal_role,
        "cognitive_difficulty": cognitive_difficulty,
        "solution_guidance": solution_guidance,
        "latex_formulas": latex_formulas,
        "analysis_phase": "api_success",
        "status": "completed"
    }

def _extract_image_description(text: str) -> str:
    """从分析文本中提取图像描述"""
    if not text or not text.strip():
        return "暂无描述"

    lines = text.split('\n')
    description_lines = []

    # 查找图像描述相关的段落
    for i, line in enumerate(lines):
        line = line.strip()
        if line and any(keyword in line.lower() for keyword in ['图像', '图片', '显示', '展示', '内容', '描述', '这张图', '图中']):
            # 收集这一段的内容
            j = i
            while j < len(lines) and lines[j].strip():
                clean_line = lines[j].strip()
                if clean_line and not clean_line.startswith('#') and not clean_line.startswith('##'):
                    description_lines.append(clean_line)
                j += 1
            break

    if description_lines:
        return ' '.join(description_lines)

    # 如果没找到特定段落，返回前几行非空行作为描述
    non_empty_lines = [line.strip() for line in lines if line.strip() and not line.strip().startswith('#')]
    if non_empty_lines:
        return ' '.join(non_empty_lines[:3])

    return text.strip()[:200] if text.strip() else "暂无描述"

def _extract_latex_formulas(text: str) -> list:
    """从分析文本中提取LaTeX格式的公式"""
    import re

    formulas = []
    if not text:
        return formulas

    # 匹配 $...$ 格式的LaTeX公式
    latex_pattern = r'\$([^$]+)\$'
    matches = re.findall(latex_pattern, text)

    for match in matches:
        formula = match.strip()
        if formula:
            formulas.append({
                "latex": f"${formula}$",
                "raw": formula
            })

    # 匹配 LaTeX格式: 后面的内容
    latex_format_pattern = r'LaTeX格式[：:]\s*\$([^$]+)\$'
    format_matches = re.findall(latex_format_pattern, text)

    for match in format_matches:
        formula = match.strip()
        if formula:
            formulas.append({
                "latex": f"${formula}$",
                "raw": formula
            })

    # 去重
    seen = set()
    unique_formulas = []
    for formula in formulas:
        if formula["latex"] not in seen:
            seen.add(formula["latex"])
            unique_formulas.append(formula)

    return unique_formulas

def _extract_key_elements(text: str) -> list:
    """从分析文本中提取关键元素"""
    elements = []
    lines = text.split('\n')

    for line in lines:
        line = line.strip()
        if line and any(keyword in line.lower() for keyword in ['包含', '显示', '展示', '图形', '文字', '公式', '元素', '组成']):
            elements.append(line)

    # 如果没找到特定关键元素，提取一些有意义的行
    if not elements:
        for line in lines:
            line = line.strip()
            if line and len(line) > 10 and not line.startswith('请') and not line.startswith('分析'):
                elements.append(line)
                if len(elements) >= 3:
                    break

    return elements[:5]  # 最多返回5个关键元素

def _extract_skills(text: str) -> list:
    """从分析文本中提取技能点"""
    skills = []
    skill_keywords = ['分析', '理解', '识别', '计算', '推理', '应用', '综合', '评价', '空间想象', '几何']

    for keyword in skill_keywords:
        if keyword in text:
            skills.append(f"{keyword}能力")

    # 如果没找到技能关键词，添加一些通用技能
    if not skills:
        skills = ["分析能力", "理解能力", "识别能力", "计算能力"]

    return skills[:4]  # 最多返回4个技能点

def _extract_multimodal_role(text: str) -> str:
    """从分析文本中提取多模态作用"""
    lines = text.split('\n')

    for line in lines:
        if any(keyword in line.lower() for keyword in ['作用', '重要性', '帮助', '有助于', '教育场景']):
            return line.strip()

    return "图像提供了重要的视觉信息，有助于理解题目内容和解题思路"

def _extract_cognitive_difficulty(text: str) -> list:
    """从分析文本中提取认知难点"""
    difficulties = []
    lines = text.split('\n')

    for line in lines:
        if any(keyword in line.lower() for keyword in ['难点', '困难', '挑战', '复杂', '需要']):
            difficulties.append(line.strip())

    if not difficulties:
        difficulties = ["需要结合视觉和文本信息进行综合分析"]

    return difficulties[:3]  # 最多返回3个难点

def _extract_solution_guidance(text: str) -> str:
    """从分析文本中提取解题指导"""
    lines = text.split('\n')

    for line in lines:
        if any(keyword in line.lower() for keyword in ['建议', '指导', '方法', '思路', '步骤']):
            return line.strip()

    return "建议仔细观察图像细节，结合题目文本进行分析"

def _generate_mock_analysis_response(problem_text: str, error_msg: str = None) -> MultimodalAnalysisResponse:
    """
    生成模拟分析响应
    """
    mock_data = {
        "image_description": "图像显示了一个教育题目的分析框架，包含四个主要智能体模块的描述",
        "key_elements": [
            "知识图谱结构分析智能体：从宏观和结构化的角度解读题目和技能的重要性",
            "教育学内容分析智能体：解读题目难度、分析全局易错性",
            "多模态分析智能体：详细、客观地描述图片的内容，不进行任何推理",
            "学生行为模式分析智能体：学生画像"
        ],
        "identified_skills": [
            "知识图谱分析",
            "教育内容理解", 
            "多模态信息处理",
            "学生行为分析"
        ],
        "multimodal_role": "图像提供了完整的智能体系统架构信息，展示了四个不同智能体的职责分工和协作关系",
        "cognitive_difficulty": [
            "需要理解多个智能体模块的协作机制",
            "涉及跨领域知识整合",
            "要求对教育诊断流程的深度理解"
        ],
        "solution_guidance": "通过分析图像中的智能体架构，理解各智能体的职责分工，掌握多智能体协同诊断的工作流程",
        "latex_formulas": [
            {
                "latex": "$Q^*(s,a) = E[R_{t+1} + \\gamma \\max_{a'} Q^*(S_{t+1}, a')]$",
                "raw": "Q^*(s,a) = E[R_{t+1} + \\gamma \\max_{a'} Q^*(S_{t+1}, a')]"
            }
        ],
        "analysis_phase": "mock_data",
        "status": "fallback"
    }
    
    return MultimodalAnalysisResponse(
        success=False,
        data=mock_data,
        error=error_msg,
        message="API调用失败，返回模拟数据"
    )

@router.get("/status")
async def get_multimodal_service_status():
    """
    检查多模态服务状态
    """
    try:
        api_key = settings.SILICONFLOW_API_KEY
        if not api_key:
            return {"status": "unavailable", "message": "API Key未配置"}
        
        # 简单的健康检查
        return {"status": "available", "message": "多模态服务可用"}
        
    except Exception as e:
        logger.error(f"❌ 服务状态检查失败: {e}")
        return {"status": "error", "message": str(e)}
