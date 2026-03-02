"""
知擎EduBrain智能诊断系统工具包
基于1.md设计的crewAI工具集合
使用@tool装饰器，适配crewAI框架
"""

from .dkg_tools import (
    get_student_profile,
    get_problem_details,
    get_skill_details,
    get_similar_problems,
    get_skill_by_name,
    get_similar_skills_by_id,
    record_interaction
)

from .multimodal_tools import (
    analyze_image_phase1,
    analyze_image_phase2
)

from .file_tools import (
    read_text_file,
    analyze_question_files
)

from .diagnosis_provider import (
    get_student_mastery
)

from .id_mapping import (
    normalize_student_id_for_dkg,
    normalize_student_id_for_diagnosis,
    get_id_mapper
)

from .prompts_tool import (
    build_student_prompt,
    build_problem_prompt,
    build_skill_prompt,
    generate_description,
)

from .embedding_tools import (
    embed_text,
    embed_texts,
)

from .afm_path_planning import (
    generate_afm_enhanced_learning_path,
    generate_afm_learning_path_with_id_mapping,
    predict_student_mastery_with_id_mapping,
    convert_student_id_tool,
    get_afm_system_info_with_mapping
)

__all__ = [
    # DKG工具函数
    'get_student_profile',
    'get_problem_details', 
    'get_skill_details',
    'get_similar_problems',
    'get_skill_by_name',
    'get_similar_skills_by_id',
    'record_interaction',
    
    # 多模态工具函数
    'analyze_image_phase1',
    'analyze_image_phase2',
    
    # 文件工具函数
    'read_text_file',
    'analyze_question_files',
    
    # 诊断工具函数
    'get_student_mastery',
    
    # ID映射工具
    'normalize_student_id_for_dkg',
    'normalize_student_id_for_diagnosis',
    'get_id_mapper'
    ,
    # Prompt/描述 相关
    'build_student_prompt',
    'build_problem_prompt',
    'build_skill_prompt',
    'generate_description',
    # 嵌入工具
    'embed_text',
    'embed_texts',
    # AFM路径规划工具
    'generate_afm_enhanced_learning_path',
    'generate_afm_learning_path_with_id_mapping',
    'predict_student_mastery_with_id_mapping',
    'convert_student_id_tool',
    'get_afm_system_info_with_mapping'
]
