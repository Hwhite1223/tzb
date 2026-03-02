#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DiagnosisProvider - 离线诊断结果提供器
从 Improved_AFM/data/*new.pkl 解析并提供学生掌握度查询服务
"""

import pickle
import numpy as np
import json
from pathlib import Path
from typing import Dict, Optional, Union, Tuple
import logging

from crewai.tools import tool
from .id_mapping import normalize_student_id_for_diagnosis

logger = logging.getLogger(__name__)


class DiagnosisProvider:
    """诊断结果提供器"""

    def __init__(self, pkl_path: Union[str, Path], processed_dir: Union[str, Path] = None):
        """
        初始化诊断提供器
        
        Args:
            pkl_path: orcdf_diagnosis_*_new.pkl 文件路径
            processed_dir: 处理后文件存放目录
        """
        self.pkl_path = Path(pkl_path)
        
        # 动态获取正确的路径
        if processed_dir is None:
            # 从当前文件位置计算相对路径
            current_dir = Path(__file__).parent
            self.processed_dir = current_dir.parent / "data" / "processed"
        else:
            self.processed_dir = Path(processed_dir)
            
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        # 核心数据
        self.mastery_matrix: Optional[np.ndarray] = None
        self.meta: Optional[Dict] = None
        self.student_id_map: Optional[Dict] = None  # student_id -> matrix_index
        self.knowledge_num: int = 0
        self.student_num: int = 0
        self.exercise_num: int = 0
        
        # 加载或解析数据
        self._load_or_parse()
    
    def _load_or_parse(self):
        """加载或解析诊断数据"""
        mastery_file = self.processed_dir / "mastery_matrix.npy"
        meta_file = self.processed_dir / "meta.json"
        
        if mastery_file.exists() and meta_file.exists():
            logger.info("从已处理文件加载数据...")
            self._load_processed()
        else:
            logger.info("解析pkl文件...")
            self._parse_pkl()
            self._save_processed()
    
    def _parse_pkl(self):
        """解析pkl文件"""
        logger.info(f"解析文件: {self.pkl_path}")
        
        try:
            with open(self.pkl_path, 'rb') as f:
                data = pickle.load(f)
            
            if not isinstance(data, dict):
                raise ValueError(f"期望dict类型，得到 {type(data)}")
            
            # 提取核心数据
            if 'diagnosis_results' not in data:
                raise ValueError("未找到 diagnosis_results 字段")
            
            diagnosis_results = data['diagnosis_results']
            if not isinstance(diagnosis_results, np.ndarray):
                raise ValueError(f"diagnosis_results 应为 numpy.ndarray，得到 {type(diagnosis_results)}")
            
            self.mastery_matrix = diagnosis_results.astype(np.float32)
            self.student_num = data.get('student_num', diagnosis_results.shape[0])
            self.knowledge_num = data.get('knowledge_num', diagnosis_results.shape[1])
            self.exercise_num = data.get('exercise_num', 0)
            
            # 构建student_id映射（假设student_id连续从0开始）
            self.student_id_map = {i: i for i in range(self.student_num)}
            
            # 构建元数据 (确保JSON可序列化)
            config = data.get('config', {})
            # 清理config中不可序列化的对象
            serializable_config = {}
            for k, v in config.items():
                try:
                    json.dumps(v)  # 测试是否可序列化
                    serializable_config[k] = v
                except (TypeError, ValueError):
                    serializable_config[k] = str(v)  # 转为字符串
            
            self.meta = {
                'source_file': str(self.pkl_path),
                'student_num': int(self.student_num),
                'knowledge_num': int(self.knowledge_num),
                'exercise_num': int(self.exercise_num),
                'mastery_shape': list(self.mastery_matrix.shape),
                'config': serializable_config,
                'student_id_mapping': 'continuous_from_0'  # 标识映射策略
            }
            
            logger.info(f"✅ 解析成功: {self.student_num} 学生, {self.knowledge_num} 知识点")
            logger.info(f"📊 掌握度矩阵形状: {self.mastery_matrix.shape}")
            logger.info(f"📊 数值范围: [{self.mastery_matrix.min():.6f}, {self.mastery_matrix.max():.6f}]")
            
        except Exception as e:
            logger.error(f"解析pkl文件失败: {e}")
            raise
    
    def _save_processed(self):
        """保存处理后的数据"""
        mastery_file = self.processed_dir / "mastery_matrix.npy"
        meta_file = self.processed_dir / "meta.json"
        
        np.save(mastery_file, self.mastery_matrix)
        
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(self.meta, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ 已保存到: {mastery_file}, {meta_file}")
    
    def _load_processed(self):
        """加载已处理的数据"""
        mastery_file = self.processed_dir / "mastery_matrix.npy"
        meta_file = self.processed_dir / "meta.json"
        
        self.mastery_matrix = np.load(mastery_file)
        
        with open(meta_file, 'r', encoding='utf-8') as f:
            self.meta = json.load(f)
        
        self.student_num = self.meta['student_num']
        self.knowledge_num = self.meta['knowledge_num']
        self.exercise_num = self.meta['exercise_num']
        
        # 重建student_id映射
        if self.meta['student_id_mapping'] == 'continuous_from_0':
            self.student_id_map = {i: i for i in range(self.student_num)}
        
        logger.info(f"✅ 已加载: {self.student_num} 学生, {self.knowledge_num} 知识点")
    
    def get_mastery(self, student_id: int) -> np.ndarray:
        """
        获取指定学生的掌握度向量
        
        Args:
            student_id: 学生ID
            
        Returns:
            掌握度向量 (knowledge_num,)
        """
        if self.mastery_matrix is None:
            raise RuntimeError("诊断数据未加载")
        
        # 查找student_id对应的矩阵索引
        if student_id in self.student_id_map:
            matrix_index = self.student_id_map[student_id]
            return self.mastery_matrix[matrix_index].copy()
        else:
            # 回退策略R1：返回全体学生掌握度均值
            logger.warning(f"学生ID {student_id} 不存在，使用均值回退")
            return self._get_average_mastery()
    
    def _get_average_mastery(self) -> np.ndarray:
        """获取平均掌握度向量（回退策略R1）"""
        return np.mean(self.mastery_matrix, axis=0)
    
    def get_weak_skills(self, student_id: int, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """
        获取学生的薄弱知识点
        
        Args:
            student_id: 学生ID
            top_k: 返回最薄弱的前k个知识点
            
        Returns:
            (知识点索引, 掌握度分数) 的元组
        """
        mastery = self.get_mastery(student_id)
        weak_indices = np.argsort(mastery)[:top_k]
        weak_scores = mastery[weak_indices]
        return weak_indices, weak_scores
    
    def get_strong_skills(self, student_id: int, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """
        获取学生的强项知识点
        
        Args:
            student_id: 学生ID
            top_k: 返回最强的前k个知识点
            
        Returns:
            (知识点索引, 掌握度分数) 的元组
        """
        mastery = self.get_mastery(student_id)
        strong_indices = np.argsort(mastery)[-top_k:][::-1]  # 降序
        strong_scores = mastery[strong_indices]
        return strong_indices, strong_scores
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        if self.mastery_matrix is None:
            return {}
        
        return {
            'student_num': self.student_num,
            'knowledge_num': self.knowledge_num,
            'exercise_num': self.exercise_num,
            'mastery_shape': self.mastery_matrix.shape,
            'mastery_mean': float(np.mean(self.mastery_matrix)),
            'mastery_std': float(np.std(self.mastery_matrix)),
            'mastery_min': float(np.min(self.mastery_matrix)),
            'mastery_max': float(np.max(self.mastery_matrix))
        }


# 全局实例（延迟初始化）
_global_provider: Optional[DiagnosisProvider] = None


def get_global_provider() -> DiagnosisProvider:
    """获取全局诊断提供器实例"""
    global _global_provider
    if _global_provider is None:
        # 默认使用最新的pkl文件
        # current_dir = Path(__file__).parent.parent.parent
        # 使用相对路径，避免硬编码绝对路径
        current_dir = Path(__file__).parent.parent.parent.parent
        default_pkl_path = current_dir / "models" / "orcdf_diagnosis_Assist0910_seed0_new.pkl"
        if not default_pkl_path.exists():
            raise FileNotFoundError(f"默认诊断文件不存在: {default_pkl_path}")
        _global_provider = DiagnosisProvider(default_pkl_path)
    return _global_provider


def init_global_provider(pkl_path: Union[str, Path]):
    """初始化全局诊断提供器"""
    global _global_provider
    _global_provider = DiagnosisProvider(pkl_path)


# CrewAI 工具函数
def _get_student_mastery_internal(student_id: str) -> Dict:
    """
    获取学生掌握度的内部实现（供测试和内部调用）
    
    Args:
        student_id: 学生ID（支持序号或真实ID，自动转换）
        
    Returns:
        包含掌握度信息的字典
    """
    try:
        # 转换为诊断查询需要的序号
        seq_id = normalize_student_id_for_diagnosis(str(student_id))
        logger.info(f"掌握度查询ID转换: {student_id} -> {seq_id}")
        
        # 转换为整数（这里假设诊断模型使用的是0-based索引）
        actual_id = int(seq_id) - 1  # 从1-based转为0-based
        
        provider = get_global_provider()
        mastery = provider.get_mastery(actual_id)
        weak_indices, weak_scores = provider.get_weak_skills(actual_id, top_k=5)
        strong_indices, strong_scores = provider.get_strong_skills(actual_id, top_k=5)
        
        return {
            "student_id": student_id,
            "seq_id": seq_id,
            "actual_id": actual_id,
            "overall_mastery": float(mastery.mean()),
            "mastery_scores": mastery.tolist(),
            "weak_skills": {
                "indices": weak_indices.tolist(),
                "scores": weak_scores.tolist()
            },
            "strong_skills": {
                "indices": strong_indices.tolist(),
                "scores": strong_scores.tolist()
            }
        }
        
    except Exception as e:
        logger.error(f"获取学生掌握度失败: {e}")
        return {
            "student_id": student_id,
            "error": str(e),
            "status": "failed"
        }

@tool
def get_student_mastery(student_id: str) -> Dict:
    """
    获取学生掌握度（CrewAI工具函数）
    
    Args:
        student_id: 学生ID（支持序号或真实ID，自动转换）
        
    Returns:
        包含掌握度信息的字典
    """
    return _get_student_mastery_internal(student_id)


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)

    # 使用相对路径
    current_dir = Path(__file__).parent.parent.parent.parent
    pkl_path = current_dir / "models" / "orcdf_diagnosis_Assist0910_seed0_new.pkl"
    provider = DiagnosisProvider(pkl_path)
    
    print("📊 统计信息:")
    stats = provider.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n🔍 测试学生79021:")
    test_student_id = 79021
    if test_student_id < provider.student_num:
        mastery = provider.get_mastery(test_student_id)
        weak_indices, weak_scores = provider.get_weak_skills(test_student_id)
        strong_indices, strong_scores = provider.get_strong_skills(test_student_id)
        
        print(f"  整体掌握度: {np.mean(mastery):.4f}")
        print(f"  薄弱技能: {list(zip(weak_indices, weak_scores))}")
        print(f"  强项技能: {list(zip(strong_indices, strong_scores))}")
    else:
        print(f"  学生ID超出范围 (最大: {provider.student_num-1})")
        # 测试回退策略
        mastery = provider.get_mastery(test_student_id)
        print(f"  回退策略结果 - 平均掌握度: {np.mean(mastery):.4f}")