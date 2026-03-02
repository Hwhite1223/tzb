"""
AFM ID映射工具 - 集成到CrewAI系统
用于在AFM路径规划工具中进行ID映射和转换
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any, Union
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AFMIDMapper:
    """AFM ID映射器 - 简化版本，专门用于CrewAI集成"""
    
    def __init__(self, data_path: str = None):
        """
        初始化AFM ID映射器
        
        Args:
            data_path: AFM数据目录路径
        """
        if data_path is None:
            # 默认路径，适用于CrewAI集成 - 修正为指向crewAI/models目录
            current_dir = Path(__file__).parent
            # 从 tools -> edubrain -> src -> crewAI，然后到 models 目录
            base_path = current_dir.parent.parent.parent / "models"
            if not base_path.exists():
                # 如果相对路径不存在，创建默认映射
                logger.warning(f"数据路径不存在: {base_path}")
                base_path = Path("./crewAI/models")  # 使用备用相对路径
        else:
            base_path = Path(data_path)
            
        self.data_path = base_path
        logger.info(f"使用数据路径: {self.data_path}")
        
        # 映射表
        self.user_id_mapping = {}  # AFM内部ID -> 真实用户ID
        self.reverse_user_mapping = {}  # 真实用户ID -> AFM内部ID
        self.knowledge_point_mapping = {}  # AFM知识点ID -> 原始知识点信息
        
        # 加载映射数据
        self._load_mappings()
    
    def _load_mappings(self):
        """加载映射数据 - 从crewAI/models目录加载userid_map.csv和q_matrix.csv"""
        try:
            # 加载用户ID映射 - 数据文件在crewAI/models目录中
            userid_map_path = self.data_path / "userid_map.csv"
            if userid_map_path.exists():
                userid_df = pd.read_csv(userid_map_path)
                # 构建双向映射
                for _, row in userid_df.iterrows():
                    afm_id = int(row['id']) - 1  # 转换为0开始的索引
                    real_id = str(row['user_id'])
                    self.user_id_mapping[afm_id] = real_id
                    self.reverse_user_mapping[real_id] = afm_id
                
                logger.info(f"已加载 {len(self.user_id_mapping)} 个用户ID映射")
            
            # 加载知识点映射（基于Q矩阵分析）
            q_matrix_path = self.data_path / "q_matrix.csv"
            if q_matrix_path.exists():
                q_matrix = pd.read_csv(q_matrix_path, header=None)
                num_kps = q_matrix.shape[1]
                
                for kp_id in range(num_kps):
                    # 统计每个知识点的相关问题
                    related_problems = q_matrix[q_matrix.iloc[:, kp_id] == 1].index.tolist()
                    
                    self.knowledge_point_mapping[kp_id] = {
                        'afm_name': f"Knowledge_Point_{kp_id}",
                        'original_id': kp_id,
                        'related_problems_count': len(related_problems),
                        'sample_problems': related_problems[:5]  # 只保存前5个作为示例
                    }
                
                logger.info(f"已加载 {num_kps} 个知识点映射")
                
        except Exception as e:
            logger.warning(f"加载映射数据时出错: {e}")
            # 使用默认映射
            self._create_default_mappings()
    
    def _create_default_mappings(self):
        """创建默认映射（当无法加载数据时）"""
        logger.info("使用默认映射配置")
        # 创建示例映射
        for i in range(102):
            self.knowledge_point_mapping[i] = {
                'afm_name': f"Knowledge_Point_{i}",
                'original_id': i,
                'related_problems_count': 0,
                'sample_problems': []
            }
    
    def map_student_id(self, afm_student_id: int) -> Optional[str]:
        """
        将AFM学生ID映射为真实用户ID
        
        Args:
            afm_student_id: AFM模型中的学生ID (从0开始)
            
        Returns:
            真实用户ID，如果找不到则返回None
        """
        return self.user_id_mapping.get(afm_student_id)
    
    def reverse_map_student_id(self, real_user_id: Union[str, int]) -> Optional[int]:
        """
        将真实用户ID映射为AFM学生ID
        
        Args:
            real_user_id: 真实用户ID
            
        Returns:
            AFM模型中的学生ID，如果找不到则返回None
        """
        return self.reverse_user_mapping.get(str(real_user_id))
    
    def map_knowledge_points(self, afm_knowledge_points: List[str]) -> List[Dict[str, Any]]:
        """
        映射知识点信息
        
        Args:
            afm_knowledge_points: AFM知识点名称列表 (如 ["Knowledge_Point_0", "Knowledge_Point_1"])
            
        Returns:
            映射后的知识点信息列表
        """
        mapped_kps = []
        
        for kp_name in afm_knowledge_points:
            try:
                # 提取知识点ID
                kp_id = int(kp_name.split('_')[-1])
                kp_info = self.knowledge_point_mapping.get(kp_id, {})
                
                mapped_kps.append({
                    'afm_name': kp_name,
                    'original_id': kp_info.get('original_id', kp_id),
                    'related_problems_count': kp_info.get('related_problems_count', 0),
                    'sample_problems': kp_info.get('sample_problems', [])
                })
            except (ValueError, IndexError):
                # 处理无效的知识点名称
                mapped_kps.append({
                    'afm_name': kp_name,
                    'original_id': None,
                    'related_problems_count': 0,
                    'sample_problems': []
                })
        
        return mapped_kps
    
    def create_learning_path_with_mapping(self, afm_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        为AFM学习路径结果添加ID映射信息
        
        Args:
            afm_result: AFM模型的原始结果
            
        Returns:
            包含映射信息的增强结果
        """
        enhanced_result = afm_result.copy()
        
        # 映射学生ID
        if 'student_id' in afm_result:
            student_id = afm_result['student_id']
            enhanced_result['student_mapping'] = {
                'afm_student_id': student_id,
                'real_user_id': self.map_student_id(student_id)
            }
        
        # 映射学习路径中的知识点
        if 'learning_path' in afm_result and isinstance(afm_result['learning_path'], list):
            enhanced_learning_path = []
            
            for step in afm_result['learning_path']:
                enhanced_step = step.copy()
                
                # 如果步骤包含知识点信息
                if 'knowledge_point' in step:
                    kp_name = step['knowledge_point']
                    kp_mapping = self.map_knowledge_points([kp_name])
                    if kp_mapping:
                        enhanced_step['knowledge_point_mapping'] = kp_mapping[0]
                
                # 如果步骤包含推荐问题
                if 'recommended_problems' in step:
                    enhanced_step['problem_mapping'] = {
                        'original_problem_ids': step['recommended_problems'],
                        'total_problems': len(step['recommended_problems'])
                    }
                
                enhanced_learning_path.append(enhanced_step)
            
            enhanced_result['enhanced_learning_path'] = enhanced_learning_path
        
        # 映射掌握度预测中的知识点
        if 'mastery_predictions' in afm_result:
            enhanced_mastery = {}
            for kp_name, mastery_info in afm_result['mastery_predictions'].items():
                kp_mapping = self.map_knowledge_points([kp_name])
                enhanced_mastery[kp_name] = {
                    **mastery_info,
                    'knowledge_point_mapping': kp_mapping[0] if kp_mapping else None
                }
            enhanced_result['enhanced_mastery_predictions'] = enhanced_mastery
        
        return enhanced_result
    
    def get_mapping_summary(self) -> Dict[str, Any]:
        """
        获取映射摘要信息
        
        Returns:
            映射摘要字典
        """
        return {
            'user_mappings': {
                'total_mapped_users': len(self.user_id_mapping),
                'afm_id_range': f"0-{max(self.user_id_mapping.keys()) if self.user_id_mapping else 0}",
                'sample_mapping': dict(list(self.user_id_mapping.items())[:3]) if self.user_id_mapping else {}
            },
            'knowledge_point_mappings': {
                'total_knowledge_points': len(self.knowledge_point_mapping),
                'id_range': f"0-{max(self.knowledge_point_mapping.keys()) if self.knowledge_point_mapping else 0}",
                'sample_mapping': {
                    k: v['afm_name'] 
                    for k, v in list(self.knowledge_point_mapping.items())[:3]
                } if self.knowledge_point_mapping else {}
            },
            'data_source': str(self.data_path)
        }

# 创建全局映射器实例（单例模式）
_global_mapper = None

def get_afm_id_mapper(data_path: str = None) -> AFMIDMapper:
    """
    获取AFM ID映射器实例（单例模式）
    
    Args:
        data_path: 数据路径，只在首次调用时使用
        
    Returns:
        AFM ID映射器实例
    """
    global _global_mapper
    if _global_mapper is None:
        _global_mapper = AFMIDMapper(data_path)
    return _global_mapper

def map_afm_prediction_result(afm_result: Dict[str, Any], data_path: str = None) -> Dict[str, Any]:
    """
    便捷函数：为AFM预测结果添加ID映射
    
    Args:
        afm_result: AFM模型的预测结果
        data_path: 数据路径（可选）
        
    Returns:
        包含映射信息的增强结果
    """
    mapper = get_afm_id_mapper(data_path)
    return mapper.create_learning_path_with_mapping(afm_result)

def convert_student_id(student_id: Union[int, str], direction: str = "afm_to_real", 
                      data_path: str = None) -> Optional[Union[int, str]]:
    """
    便捷函数：转换学生ID
    
    Args:
        student_id: 要转换的学生ID
        direction: 转换方向 ("afm_to_real" 或 "real_to_afm")
        data_path: 数据路径（可选）
        
    Returns:
        转换后的ID，如果无法转换则返回None
    """
    mapper = get_afm_id_mapper(data_path)
    
    if direction == "afm_to_real":
        return mapper.map_student_id(int(student_id))
    elif direction == "real_to_afm":
        return mapper.reverse_map_student_id(student_id)
    else:
        raise ValueError("direction must be 'afm_to_real' or 'real_to_afm'")

if __name__ == "__main__":
    # 测试映射器
    mapper = AFMIDMapper()
    
    # 打印映射摘要
    summary = mapper.get_mapping_summary()
    print("=== AFM ID映射摘要 ===")
    print(f"用户映射: {summary['user_mappings']['total_mapped_users']} 个")
    print(f"知识点映射: {summary['knowledge_point_mappings']['total_knowledge_points']} 个")
    
    # 测试学生ID映射
    print("\n=== 学生ID映射测试 ===")
    test_afm_id = 100
    real_id = mapper.map_student_id(test_afm_id)
    print(f"AFM学生ID {test_afm_id} -> 真实用户ID: {real_id}")
    
    if real_id:
        reverse_id = mapper.reverse_map_student_id(real_id)
        print(f"真实用户ID {real_id} -> AFM学生ID: {reverse_id}")
    
    # 测试知识点映射
    print("\n=== 知识点映射测试 ===")
    test_kps = ["Knowledge_Point_0", "Knowledge_Point_1", "Knowledge_Point_2"]
    mapped_kps = mapper.map_knowledge_points(test_kps)
    for kp in mapped_kps:
        print(f"{kp['afm_name']}: {kp['related_problems_count']} 个相关问题")
    
    # 测试学习路径映射
    print("\n=== 学习路径映射测试 ===")
    sample_afm_result = {
        'student_id': 100,
        'learning_path': [
            {
                'step': 1,
                'knowledge_point': 'Knowledge_Point_0',
                'recommended_problems': [1034, 1035, 1036]
            },
            {
                'step': 2,
                'knowledge_point': 'Knowledge_Point_1',
                'recommended_problems': [2001, 2002]
            }
        ],
        'mastery_predictions': {
            'Knowledge_Point_0': {'mastery_probability': 0.75},
            'Knowledge_Point_1': {'mastery_probability': 0.60}
        }
    }
    
    enhanced_result = mapper.create_learning_path_with_mapping(sample_afm_result)
    print("增强后的学习路径结果:")
    print(f"- 学生映射: AFM ID {enhanced_result['student_mapping']['afm_student_id']} -> 真实ID {enhanced_result['student_mapping']['real_user_id']}")
    print(f"- 学习路径步骤数: {len(enhanced_result['enhanced_learning_path'])}")
    print(f"- 掌握度预测知识点数: {len(enhanced_result['enhanced_mastery_predictions'])}")
