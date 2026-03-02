"""
文件读取工具
用于让智能体自主读取题目文件
"""

import os
from crewai.tools import tool


@tool
def read_text_file(file_path: str) -> str:
    """
    读取文本文件内容
    
    Args:
        file_path: 文件路径（支持相对路径和绝对路径）
        
    Returns:
        文件内容
    """
    try:
        # 处理路径：如果是相对路径，添加question目录前缀
        if not os.path.isabs(file_path) and not file_path.startswith('question/'):
            full_path = os.path.join('question', file_path)
        else:
            full_path = file_path
            
        if not os.path.exists(full_path):
            return f"错误：文件不存在 - {full_path} (原路径: {file_path})"
        
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"文件内容读取成功（路径: {full_path}）：\n{content}"
        
    except Exception as e:
        return f"读取文件失败：{str(e)} (路径: {file_path})"


@tool
def analyze_question_files(text_file_path: str, image_file_path: str) -> str:
    """
    综合分析题目的文本文件和图片文件
    
    Args:
        text_file_path: 题目文本文件路径（支持相对路径和绝对路径）
        image_file_path: 题目图片文件路径（支持相对路径和绝对路径）
        
    Returns:
        综合分析结果
    """
    try:
        # 处理文本文件路径
        if not os.path.isabs(text_file_path) and not text_file_path.startswith('question/'):
            text_full_path = os.path.join('question', text_file_path)
        else:
            text_full_path = text_file_path
            
        # 处理图片文件路径  
        if not os.path.isabs(image_file_path) and not image_file_path.startswith('question/'):
            image_full_path = os.path.join('question', image_file_path)
        else:
            image_full_path = image_file_path
        
        # 读取文本文件
        if not os.path.exists(text_full_path):
            return f"错误：题目文本文件不存在 - {text_full_path} (原路径: {text_file_path})"
        
        with open(text_full_path, 'r', encoding='utf-8') as f:
            question_text = f.read()
        
        # 检查图片文件
        if not os.path.exists(image_full_path):
            return f"错误：题目图片文件不存在 - {image_full_path} (原路径: {image_file_path})"
        
        # 调用图像分析
        from .multimodal_tools import analyze_image_phase1, analyze_image_phase2
        
        # 获取图像描述
        image_description = analyze_image_phase1(image_full_path)
        
        # 进行深度分析
        deep_analysis = analyze_image_phase2(image_full_path, question_text)
        
        # 组合结果
        result = {
            "question_text": question_text,
            "image_analysis": {
                "phase1_description": image_description,
                "phase2_deep_analysis": deep_analysis
            },
            "file_info": {
                "text_file": text_full_path,
                "image_file": image_full_path,
                "original_text_path": text_file_path,
                "original_image_path": image_file_path
            }
        }
        
        import json
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return f"分析题目文件失败：{str(e)} (文本路径: {text_file_path}, 图片路径: {image_file_path})"
