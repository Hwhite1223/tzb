#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ID映射工具 - 处理学生编号与真实ID的转换
"""

import os
import csv
import logging
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class IDMapper:
    """学生ID映射管理器"""
    
    def __init__(self, mapping_file: str = None):
        """
        初始化ID映射器
        
        Args:
            mapping_file: 映射文件路径，如果为None则自动查找
        """
        if mapping_file is None:
            # 自动查找映射文件，从当前文件位置开始查找项目根目录
            current_dir = Path(__file__).parent.parent.parent
            project_root = current_dir
            # 向上查找直到找到包含crewAI目录的根目录
            while project_root.parent != project_root:
                if (project_root / "models" / "userid_map.csv").exists():
                    mapping_file = str(project_root / "models" / "userid_map.csv")
                    break
                project_root = project_root.parent
            
            # 如果还没找到，尝试相对路径
            if mapping_file is None:
                # 修正路径错误：design_platform_2 -> design_plaform_2
                mapping_file = "E:\\guabangjieshuai\\design_plaform_2\\design_platform\\crewAI\\models\\userid_map.csv"

        self.mapping_file = mapping_file
        self.seq_to_userid: Dict[str, str] = {}  # 编号 -> 用户ID
        self.userid_to_seq: Dict[str, str] = {}  # 用户ID -> 编号
        self._load_mapping()
    
    def _load_mapping(self):
        """加载ID映射关系"""
        try:
            # 尝试多个可能的路径
            possible_paths = [
                self.mapping_file,
                f"../{self.mapping_file}",
                f"../../{self.mapping_file}",
                f"../../../{self.mapping_file}",
                # 从项目根目录查找
                str(Path(__file__).parent.parent.parent.parent / "crewAI" / "models" / "userid_map.csv"),
            ]
            
            mapping_file_found = None
            for path in possible_paths:
                if os.path.exists(path):
                    mapping_file_found = path
                    break
            
            if not mapping_file_found:
                logger.warning(f"映射文件不存在，尝试了以下路径: {possible_paths}")
                logger.info("将使用默认映射（直接返回原始ID）")
                return
            
            with open(mapping_file_found, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    seq_id = row['id'].strip().strip('"')
                    user_id = row['user_id'].strip().strip('"')
                    
                    self.seq_to_userid[seq_id] = user_id
                    self.userid_to_seq[user_id] = seq_id
            
            logger.info(f"成功加载 {len(self.seq_to_userid)} 个ID映射 (从: {mapping_file_found})")
            
        except Exception as e:
            logger.error(f"加载ID映射失败: {e}")
            logger.info("将使用默认映射（直接返回原始ID）")
    
    def get_user_id(self, seq_id: str) -> str:
        """
        根据序号获取用户ID
        
        Args:
            seq_id: 序号（如 "1", "2"）
            
        Returns:
            用户ID（如 "73963"），如果没找到返回原值
        """
        return self.seq_to_userid.get(seq_id, seq_id)
    
    def get_seq_id(self, user_id: str) -> str:
        """
        根据用户ID获取序号
        
        Args:
            user_id: 用户ID（如 "73963"）
            
        Returns:
            序号（如 "1"），如果没找到返回原值
        """
        return self.userid_to_seq.get(user_id, user_id)
    
    def is_seq_id(self, id_str: str) -> bool:
        """
        判断是否是序号
        
        Args:
            id_str: 待判断的ID字符串
            
        Returns:
            True if是序号，False if是用户ID
        """
        return id_str in self.seq_to_userid
    
    def is_user_id(self, id_str: str) -> bool:
        """
        判断是否是用户ID
        
        Args:
            id_str: 待判断的ID字符串
            
        Returns:
            True if是用户ID，False if是序号
        """
        return id_str in self.userid_to_seq
    
    def normalize_student_id(self, student_id: str) -> Dict[str, str]:
        """
        标准化学生ID，返回序号和用户ID
        
        Args:
            student_id: 输入的学生ID（可能是序号或用户ID）
            
        Returns:
            包含 seq_id 和 user_id 的字典
        """
        if self.is_seq_id(student_id):
            # 输入是序号
            return {
                "seq_id": student_id,
                "user_id": self.get_user_id(student_id),
                "input_type": "sequence"
            }
        elif self.is_user_id(student_id):
            # 输入是用户ID
            return {
                "seq_id": self.get_seq_id(student_id),
                "user_id": student_id,
                "input_type": "user_id"
            }
        else:
            # 未知类型，原样返回
            return {
                "seq_id": student_id,
                "user_id": student_id,
                "input_type": "unknown"
            }
    
    def get_mapping_stats(self) -> Dict[str, int]:
        """获取映射统计信息"""
        return {
            "total_mappings": len(self.seq_to_userid),
            "min_seq_id": min(map(int, self.seq_to_userid.keys())) if self.seq_to_userid else 0,
            "max_seq_id": max(map(int, self.seq_to_userid.keys())) if self.seq_to_userid else 0
        }


# 全局实例
_id_mapper: Optional[IDMapper] = None

def get_id_mapper() -> IDMapper:
    """获取全局ID映射器实例"""
    global _id_mapper
    if _id_mapper is None:
        _id_mapper = IDMapper()
    return _id_mapper

def normalize_student_id_for_dkg(student_id: str) -> str:
    """
    为DKG查询标准化学生ID
    DKG需要真实的用户ID，而不是序号
    
    Args:
        student_id: 输入的学生ID
        
    Returns:
        用于DKG查询的真实用户ID
    """
    mapper = get_id_mapper()
    normalized = mapper.normalize_student_id(student_id)
    
    # 返回真实用户ID用于DKG查询
    return normalized["user_id"]

def normalize_student_id_for_diagnosis(student_id: str) -> str:
    """
    为诊断查询标准化学生ID
    诊断模型使用序号（0-based或1-based）
    
    Args:
        student_id: 输入的学生ID
        
    Returns:
        用于诊断查询的序号
    """
    mapper = get_id_mapper()
    normalized = mapper.normalize_student_id(student_id)
    
    # 返回序号用于诊断查询
    return normalized["seq_id"]


if __name__ == "__main__":
    # 测试用例
    logging.basicConfig(level=logging.INFO)
    
    mapper = IDMapper()
    
    # 测试映射
    test_cases = ["1", "73963", "999"]
    
    for test_id in test_cases:
        print(f"\n测试ID: {test_id}")
        normalized = mapper.normalize_student_id(test_id)
        print(f"  标准化结果: {normalized}")
        print(f"  DKG查询ID: {normalize_student_id_for_dkg(test_id)}")
        print(f"  诊断查询ID: {normalize_student_id_for_diagnosis(test_id)}")
    
    # 显示统计信息
    stats = mapper.get_mapping_stats()
    print(f"\n映射统计: {stats}")
