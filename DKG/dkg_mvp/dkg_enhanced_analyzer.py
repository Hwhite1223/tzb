#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import os
import yaml
import json
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
import networkx as nx
import numpy as np
from collections import defaultdict
import sys

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_handler import LLMHandler
from utils.logger_setup import setup_loggers
from dkg_builder import DKGBuilder
from data_loader import DataLoader
import logging

class DKGEnhancedBehaviorAnalyzer:
    """
    利用DKG图谱的独特优势，结合LLM进行深度学习行为分析。
    这些分析是传统数据库无法实现的，需要图谱的拓扑结构和关系信息。
    """
    
    def __init__(self, config_path='../configs/model_config.yaml'):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.join(current_dir, '..')
        config_path = os.path.join(project_root, 'configs', 'model_config.yaml')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.llm_handler = LLMHandler(config_path)
        self.dataset_dir = os.path.join(project_root, self.config['raw_data_dir'].strip('/'))
        self.processed_dir = os.path.join(project_root, self.config['processed_data_dir'].strip('/'))
        os.makedirs(self.processed_dir, exist_ok=True)
        self.logger = logging.getLogger('llm_io')
        
        # 构建DKG图谱
        self.build_dkg()
        
        # 图谱增强分析的提示模板
        self.dkg_analysis_prompt = """
        你是一位具有图谱分析能力的教育数据智能体。基于学生在知识图谱中的学习轨迹，进行深度分析。

        # 学生基本信息
        - **学生ID**: {student_id}
        - **总交互次数**: {total_interactions}

        # 知识图谱拓扑分析
        - **掌握的技能路径**: {mastered_skill_path}
        - **薄弱的技能路径**: {weak_skill_path}
        - **技能间的依赖关系违反**: {dependency_violations}

        # 学习序列分析
        - **技能学习顺序**: {skill_learning_sequence}
        - **跳跃式学习行为**: {skill_jumping_behavior}
        - **回溯学习行为**: {skill_backtracking_behavior}

        # 题目-技能关系分析
        - **同技能不同题目表现差异**: {same_skill_performance_variance}
        - **跨技能表现一致性**: {cross_skill_consistency}

        请基于以上图谱特有的信息，分析学生的学习模式并返回JSON格式结果：
        {{
          "learning_pattern": "（从 ['SEQUENTIAL', 'JUMPING', 'STRUGGLING', 'EXPLORATORY'] 中选择主要学习模式）",
          "knowledge_structure": "（从 ['SOLID', 'FRAGMENTED', 'PATCHY', 'CONFUSED'] 中选择知识结构状态）",
          "dependency_awareness": "（从 ['HIGH', 'MEDIUM', 'LOW'] 中选择对前置技能依赖的认知程度）",
          "conceptual_connections": "（从 ['STRONG', 'WEAK', 'MISSING'] 中选择概念间连接能力）",
          "adaptive_strategy": "（从 ['EFFECTIVE', 'INEFFECTIVE', 'RANDOM'] 中选择适应性学习策略）"
        }}
        """

    def build_dkg(self):
        """构建DKG图谱"""
        self.logger.info("正在构建DKG图谱...")
        
        # 加载数据
        loader = DataLoader(self.dataset_dir)
        data_dict = loader.load_skill_builder_data()
        
        if data_dict is None:
            raise ValueError("无法加载数据，请检查数据文件")
        
        # 构建DKG
        dkg_builder = DKGBuilder()
        self.dkg_graph = dkg_builder.build_from_data(data_dict)
        self.interactions_df = data_dict['interactions']
        
        self.logger.info(f"DKG图谱构建完成：{self.dkg_graph.number_of_nodes()} 个节点，{self.dkg_graph.number_of_edges()} 条边")

    def analyze_student_graph_behavior(self, student_id):
        """分析单个学生在图谱中的学习行为"""
        
        # 获取学生的所有交互记录
        student_interactions = self.interactions_df[
            self.interactions_df['student_id'] == student_id
        ].sort_values('timestamp')
        
        if len(student_interactions) < 5:  # 交互太少，无法进行图谱分析
            return None
            
        # 1. 分析技能掌握路径
        mastered_skills = []
        weak_skills = []
        
        for skill_id in student_interactions['skill_id'].unique():
            skill_interactions = student_interactions[student_interactions['skill_id'] == skill_id]
            success_rate = skill_interactions['correct'].mean()
            
            if success_rate >= 0.7:
                mastered_skills.append(skill_id)
            elif success_rate <= 0.3:
                weak_skills.append(skill_id)
        
        # 2. 分析技能依赖关系违反
        dependency_violations = self.find_dependency_violations(student_id, student_interactions)
        
        # 3. 分析学习序列
        skill_sequence = student_interactions['skill_id'].tolist()
        jumping_behavior = self.analyze_skill_jumping(skill_sequence)
        backtracking_behavior = self.analyze_skill_backtracking(skill_sequence)
        
        # 4. 分析同技能不同题目表现差异
        performance_variance = self.analyze_performance_variance(student_interactions)
        
        # 5. 分析跨技能表现一致性
        cross_skill_consistency = self.analyze_cross_skill_consistency(student_interactions)
        
        # 构建分析数据
        analysis_data = {
            'student_id': student_id,
            'total_interactions': len(student_interactions),
            'mastered_skill_path': self.get_skill_path_description(mastered_skills),
            'weak_skill_path': self.get_skill_path_description(weak_skills),
            'dependency_violations': dependency_violations,
            'skill_learning_sequence': self.get_sequence_description(skill_sequence),
            'skill_jumping_behavior': jumping_behavior,
            'skill_backtracking_behavior': backtracking_behavior,
            'same_skill_performance_variance': performance_variance,
            'cross_skill_consistency': cross_skill_consistency
        }
        
        return analysis_data

    def find_dependency_violations(self, student_id, student_interactions):
        """查找技能依赖关系违反"""
        violations = []
        
        for _, interaction in student_interactions.iterrows():
            if interaction['correct'] == 0:  # 答错的情况
                problem_id = interaction['problem_id']
                skill_id = interaction['skill_id']
                
                # 查找该技能的前置技能
                prerequisite_skills = self.get_prerequisite_skills(skill_id)
                
                for prereq_skill in prerequisite_skills:
                    # 检查学生在前置技能上的表现
                    prereq_interactions = student_interactions[
                        student_interactions['skill_id'] == prereq_skill
                    ]
                    
                    if len(prereq_interactions) > 0:
                        prereq_success_rate = prereq_interactions['correct'].mean()
                        if prereq_success_rate < 0.5:  # 前置技能掌握不好
                            violations.append({
                                'current_skill': skill_id,
                                'prerequisite_skill': prereq_skill,
                                'prerequisite_success_rate': prereq_success_rate
                            })
        
        return violations

    def get_prerequisite_skills(self, skill_id):
        """获取技能的前置技能"""
        prerequisites = []
        
        # 在图谱中查找指向该技能的依赖边
        for node in self.dkg_graph.nodes():
            node_data = self.dkg_graph.nodes[node]
            if (node_data.get('type') == 'skill' and 
                node_data.get('skill_id') == skill_id):
                
                # 查找所有指向该技能节点的边
                for pred in self.dkg_graph.predecessors(node):
                    pred_data = self.dkg_graph.nodes[pred]
                    if (pred_data.get('type') == 'skill' and 
                        self.dkg_graph.edges[pred, node].get('type') == 'prerequisite'):
                        prerequisites.append(pred_data.get('skill_id'))
                break
        
        return prerequisites

    def analyze_skill_jumping(self, skill_sequence):
        """分析技能跳跃行为"""
        if len(skill_sequence) < 3:
            return "序列太短，无法分析"
        
        unique_skills = list(set(skill_sequence))
        if len(unique_skills) < 3:
            return "技能种类太少，无法分析跳跃行为"
        
        # 计算连续技能变化的频率
        changes = sum(1 for i in range(1, len(skill_sequence)) 
                     if skill_sequence[i] != skill_sequence[i-1])
        
        change_rate = changes / (len(skill_sequence) - 1)
        
        if change_rate > 0.7:
            return "频繁跳跃，可能注意力不集中"
        elif change_rate > 0.4:
            return "适度跳跃，探索性学习"
        else:
            return "专注学习，较少跳跃"

    def analyze_skill_backtracking(self, skill_sequence):
        """分析技能回溯行为"""
        skill_positions = defaultdict(list)
        
        for i, skill in enumerate(skill_sequence):
            skill_positions[skill].append(i)
        
        backtrack_count = 0
        for skill, positions in skill_positions.items():
            if len(positions) > 1:
                # 检查是否有回溯（非连续的重复出现）
                for i in range(1, len(positions)):
                    if positions[i] - positions[i-1] > 1:
                        backtrack_count += 1
        
        if backtrack_count == 0:
            return "无回溯，线性学习"
        elif backtrack_count <= 2:
            return "少量回溯，正常复习"
        else:
            return "频繁回溯，可能存在知识遗忘"

    def analyze_performance_variance(self, student_interactions):
        """分析同技能不同题目表现差异"""
        skill_variances = []
        
        for skill_id in student_interactions['skill_id'].unique():
            skill_data = student_interactions[student_interactions['skill_id'] == skill_id]
            if len(skill_data) >= 3:  # 至少3道题才能分析差异
                success_rates_by_problem = skill_data.groupby('problem_id')['correct'].mean()
                variance = np.var(success_rates_by_problem)
                skill_variances.append(variance)
        
        if not skill_variances:
            return "数据不足，无法分析"
        
        avg_variance = np.mean(skill_variances)
        if avg_variance > 0.3:
            return "表现差异很大，可能理解不稳定"
        elif avg_variance > 0.1:
            return "表现有一定差异，正常范围"
        else:
            return "表现一致，理解稳定"

    def analyze_cross_skill_consistency(self, student_interactions):
        """分析跨技能表现一致性"""
        skill_success_rates = student_interactions.groupby('skill_id')['correct'].mean()
        
        if len(skill_success_rates) < 3:
            return "技能种类太少，无法分析一致性"
        
        consistency = 1 - np.var(skill_success_rates)
        
        if consistency > 0.8:
            return "跨技能表现一致，整体水平稳定"
        elif consistency > 0.5:
            return "跨技能表现较为一致"
        else:
            return "跨技能表现差异较大，存在偏科"

    def get_skill_path_description(self, skill_ids):
        """获取技能路径的描述"""
        if not skill_ids:
            return "无明显路径"
        
        skill_names = []
        for skill_id in skill_ids[:5]:  # 只显示前5个
            skill_names.append(f"技能{skill_id}")
        
        return " -> ".join(skill_names)

    def get_sequence_description(self, skill_sequence):
        """获取技能序列的描述"""
        if len(skill_sequence) > 10:
            return f"技能{skill_sequence[0]} -> ... -> 技能{skill_sequence[-1]} (共{len(skill_sequence)}步)"
        else:
            unique_skills = list(dict.fromkeys(skill_sequence))  # 保持顺序的去重
            return " -> ".join([f"技能{s}" for s in unique_skills[:5]])

    def run_dkg_analysis(self, max_students=50):
        """运行DKG增强的行为分析"""
        main_logger = logging.getLogger()
        main_logger.info("开始DKG增强的学习行为分析...")
        
        # 获取活跃学生列表
        student_interaction_counts = self.interactions_df.groupby('student_id').size()
        active_students = student_interaction_counts[student_interaction_counts >= 10].index.tolist()
        
        if len(active_students) > max_students:
            active_students = active_students[:max_students]
        
        main_logger.info(f"选择了 {len(active_students)} 个活跃学生进行分析")
        
        results = []
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_student = {
                executor.submit(self.analyze_student_graph_behavior, student_id): student_id
                for student_id in active_students
            }
            
            for future in tqdm(as_completed(future_to_student), total=len(active_students), 
                             desc="DKG图谱增强分析"):
                student_id = future_to_student[future]
                try:
                    analysis_data = future.result()
                    if analysis_data:
                        # 使用LLM进行深度分析
                        prompt = self.dkg_analysis_prompt.format(**analysis_data)
                        llm_result = self.llm_handler.get_structured_completion(
                            prompt, 
                            prompt_for=f"student_dkg_analysis_{student_id}"
                        )
                        
                        if isinstance(llm_result, dict) and 'error' not in llm_result:
                            llm_result['student_id'] = student_id
                            llm_result['total_interactions'] = analysis_data['total_interactions']
                            results.append(llm_result)
                        else:
                            main_logger.error(f"学生{student_id}的LLM分析失败: {llm_result}")
                            
                except Exception as e:
                    main_logger.error(f"学生{student_id}的分析失败: {e}")
        
        # 保存结果
        if results:
            result_df = pd.DataFrame(results)
            save_path = os.path.join(self.processed_dir, 'dkg_enhanced_behavior_analysis.csv')
            result_df.to_csv(save_path, index=False)
            main_logger.info(f"DKG增强的行为分析完成！结果已保存到 {save_path}")
        else:
            main_logger.warning("没有成功分析任何学生")

if __name__ == '__main__':
    setup_loggers(['llm_io'])
    analyzer = DKGEnhancedBehaviorAnalyzer()
    analyzer.run_dkg_analysis(max_students=20)  # 先分析20个学生测试
