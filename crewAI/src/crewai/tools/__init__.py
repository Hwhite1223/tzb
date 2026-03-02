"""
知擎EduBrain智能诊断系统工具包
基于1.md设计的crewAI工具集合
使用简单函数方式，避免复杂的类继承
"""

from .dkg_tools import (
    get_student_profile,
    get_problem_details,
    get_skill_details,
    get_similar_skills
)

from .multimodal_tools import (
    analyze_image_phase1,
    analyze_image_phase2
)

from .diagnosis_tools import (
    run_cognitive_diagnosis
)

__all__ = [
    # DKG工具函数
    'get_student_profile',
    'get_problem_details', 
    'get_skill_details',
    'get_similar_skills',
    
    # 多模态工具函数
    'analyze_image_phase1',
    'analyze_image_phase2',
    
    # 诊断工具函数
    'run_cognitive_diagnosis'
]
