# dkg_mvp/relationship_analyzer.py

import pandas as pd
import os
import yaml
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from llm_handler import LLMHandler
from utils.logger_setup import setup_loggers
import logging
import numpy as np

class RelationshipAnalyzer:
    """
    知识图谱关系发现引擎
    通过统计分析 + LLM语义推理，发现技能间的教育学关系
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
        self.output_dir = os.path.join(project_root, self.config['output_dir'].strip('/'))
        os.makedirs(self.processed_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        self.logger = logging.getLogger('llm_io')

        self.relationship_prompt_template = """
        你是一位顶级的AI知识图谱架构师，精通教育学和认知科学。
        你的任务是分析两个数学技能之间的统计关联性，并判断它们之间最可能的教育学关系。

        # 统计事实
        - **技能A**: "{skill_A_name}"
        - **技能B**: "{skill_B_name}"
        - **共现统计**: 在我们的数据集中，这两个技能在题目中共同出现 {co_occurrence_count} 次
        - **关联强度**: Jaccard相似度为 {jaccard_score:.3f} (0到1之间，越高越相关)
        - **背景信息**: 技能A出现在 {skill_A_frequency} 道题目中，技能B出现在 {skill_B_frequency} 道题目中

        # 推理任务
        基于以上统计事实和你的教育学知识，请判断技能A和技能B之间最可能的关系。

        # 关系类型说明
        - IS_PREREQUISITE_OF: 技能A是技能B的前置条件（学会A才能更好地学B）
        - IS_SIMILAR_TO: 两个技能在概念上相似或平行
        - IS_PART_OF: 技能A是技能B的组成部分或子技能
        - IS_INVERSE_OF: 技能A和B是相反或对立的概念
        - NO_CLEAR_RELATIONSHIP: 没有明显的教育学关系

        # 输出要求
        请严格按照以下JSON格式返回你的判断：
        {{
          "skill_from": "{skill_A_name}",
          "skill_to": "{skill_B_name}",
          "relationship": "（从上述关系类型中选择一个）",
          "confidence": "（从 ['HIGH', 'MEDIUM', 'LOW'] 中选择，表示你对这个判断的信心）",
          "reasoning": "（简短解释你的判断理由，1-2句话）"
        }}
        """

    def analyze_relationship_pair(self, skill_pair_data):
        """为单个技能对调用LLM进行关系推理"""
        prompt = self.relationship_prompt_template.format(
            skill_A_name=skill_pair_data['skill_A_name'],
            skill_B_name=skill_pair_data['skill_B_name'],
            co_occurrence_count=skill_pair_data['co_occurrence_count'],
            jaccard_score=skill_pair_data['jaccard_score'],
            skill_A_frequency=skill_pair_data['skill_A_frequency'],
            skill_B_frequency=skill_pair_data['skill_B_frequency']
        )
        
        return self.llm_handler.get_structured_completion(
            prompt,
            prompt_for=f"relationship_{skill_pair_data['skill_A_id']}_{skill_pair_data['skill_B_id']}"
        )

    def calculate_skill_performance_correlation(self, interactions_df, skill_df):
        """基于学生表现计算技能关联性"""
        main_logger = logging.getLogger()
        
        # 检查必要字段
        if 'user_id' not in interactions_df.columns:
            main_logger.error(f"缺少user_id字段。可用字段: {list(interactions_df.columns)}")
            return None, None
        
        # 创建学生-技能表现矩阵
        student_skill_performance = interactions_df.groupby(['user_id', 'skill_id'])['correct'].mean().unstack(fill_value=0)
        
        main_logger.info(f"学生-技能表现矩阵：{student_skill_performance.shape[0]} 个学生 × {student_skill_performance.shape[1]} 个技能")
        
        # 计算技能间的相关性
        skill_correlation_matrix = student_skill_performance.corr()
        
        # 只保留有足够数据的技能对
        min_students = 10  # 至少10个学生都做过这两个技能的题目
        skill_frequencies = (student_skill_performance > 0).sum()
        
        return skill_correlation_matrix, skill_frequencies

    def analyze_skill_relationship(self, skill_A_name, skill_B_name):
        """
        使用LLM分析两个技能之间的关系
        
        Args:
            skill_A_name: 技能A名称
            skill_B_name: 技能B名称
            
        Returns:
            dict: 包含关系分析结果的字典
        """
        main_logger = logging.getLogger()
        
        prompt = f"""请分析这两个数学技能之间的关系：

技能A: {skill_A_name}
技能B: {skill_B_name}

请判断它们之间是否存在以下关系：
1. PREREQUISITE (其中一个是另一个的前置技能)
2. RELATED (相关但无明确依赖关系)
3. INDEPENDENT (基本独立，相关性较弱)

请以JSON格式回答：
{{
    "relationship_type": "PREREQUISITE/RELATED/INDEPENDENT",
    "direction": "A_TO_B/B_TO_A/BIDIRECTIONAL/NONE", 
    "confidence": "HIGH/MEDIUM/LOW",
    "explanation": "简要说明关系的原因"
}}"""

        try:
            # 使用get_structured_completion方法
            result = self.llm_handler.get_structured_completion(
                prompt, 
                prompt_for=f"skill_relationship_{skill_A_name}_{skill_B_name}"
            )
            
            # 检查是否有错误
            if result and 'error' not in result:
                return result
            else:
                main_logger.error(f"LLM返回错误: {result}")
                return None
            
        except Exception as e:
            main_logger.error(f"LLM分析技能关系失败: {e}")
            return None

    def run_analysis(self, correlation_threshold=0.3, max_pairs=500):
        """
        运行关系分析
        
        Args:
            correlation_threshold: 相关性阈值，超过此值的技能对才会进行LLM分析
            max_pairs: 最多分析的技能对数量，避免LLM调用过多
        """
        main_logger = logging.getLogger()
        
        # 1. 加载数据
        skill_path = os.path.join(self.dataset_dir, 'builder_skill.csv')
        problem_path = os.path.join(self.dataset_dir, 'builder_problem.csv')
        
        # 加载交互数据
        interactions_path = os.path.join(self.dataset_dir, 'skill_builder_data_filter15.csv')
        
        try:
            skill_df = pd.read_csv(skill_path)
            problem_df = pd.read_csv(problem_path)
            interactions_df = pd.read_csv(interactions_path, low_memory=False)
            main_logger.info(f"加载数据：{len(skill_df)} 个技能，{len(problem_df)} 道题目，{len(interactions_df)} 条交互记录")
        except FileNotFoundError as e:
            main_logger.error(f"无法加载数据文件：{e}")
            return

        # 2. 基于学生表现计算技能关联性
        correlation_matrix, skill_frequencies = self.calculate_skill_performance_correlation(interactions_df, skill_df)
        
        if correlation_matrix is None:
            main_logger.error("相关性矩阵计算失败，无法继续分析")
            return
        
        # 3. 找出所有强关联的技能对
        tasks = []
        skill_id_to_name = skill_df.set_index('skill_id')['skill_name'].to_dict()
        skill_ids = list(correlation_matrix.index)
        
        main_logger.info(f"开始计算技能对关联强度，总共有 {len(skill_ids)} 个技能...")
        
        total_pairs_checked = 0
        pairs_with_data = 0
        pairs_above_threshold = 0
        
        # 只分析上三角部分，避免重复
        for i in range(len(skill_ids)):
            for j in range(i + 1, len(skill_ids)):
                total_pairs_checked += 1
                skill_A_id = skill_ids[i]
                skill_B_id = skill_ids[j]
                
                # 获取相关性
                correlation = correlation_matrix.loc[skill_A_id, skill_B_id]
                
                # 检查数据充分性
                freq_A = skill_frequencies.get(skill_A_id, 0)
                freq_B = skill_frequencies.get(skill_B_id, 0)
                min_freq = min(freq_A, freq_B)
                
                if not pd.isna(correlation) and min_freq >= 10:  # 至少10个学生做过这两个技能
                    pairs_with_data += 1
                    
                    # 调试：记录前几个有数据的技能对
                    if pairs_with_data <= 5:
                        main_logger.info(f"技能对示例: {skill_A_id}-{skill_B_id}, 相关性={correlation:.4f}, 最小频率={min_freq}")
                    
                    # 只分析相关性高的技能对
                    if abs(correlation) >= correlation_threshold:
                        pairs_above_threshold += 1
                        tasks.append({
                            "skill_A_id": skill_A_id,
                            "skill_B_id": skill_B_id,
                            "skill_A_name": skill_id_to_name.get(skill_A_id, str(skill_A_id)),
                            "skill_B_name": skill_id_to_name.get(skill_B_id, str(skill_B_id)),
                            "correlation": correlation,
                            "abs_correlation": abs(correlation),
                            "skill_A_frequency": int(freq_A),
                            "skill_B_frequency": int(freq_B),
                            "min_frequency": int(min_freq)
                        })
        
        main_logger.info(f"统计结果:")
        main_logger.info(f"  - 检查的技能对总数: {total_pairs_checked}")
        main_logger.info(f"  - 有足够数据的技能对: {pairs_with_data}")
        main_logger.info(f"  - 超过阈值({correlation_threshold})的技能对: {pairs_above_threshold}")
        
        if not tasks:
            main_logger.warning(f"没有找到任何相关性超过 {correlation_threshold} 的技能对")
            main_logger.warning("建议：")
            main_logger.warning("1. 降低correlation_threshold阈值 (如 0.1 或 0.05)")
            main_logger.warning("2. 检查学生数据是否充分")
            return
        
        # 4. 按相关性强度排序，只分析前max_pairs个
        tasks.sort(key=lambda x: x["abs_correlation"], reverse=True)
        tasks = tasks[:max_pairs]
        
        main_logger.info(f"将分析前 {len(tasks)} 个高相关性技能对")
        
        # 5. 使用LLM分析每个技能对的关系
        main_logger.info("开始LLM语义分析...")
        relationships = []
        
        for i, task in enumerate(tasks, 1):
            main_logger.info(f"分析进度: {i}/{len(tasks)} - 技能对 {task['skill_A_name']} <-> {task['skill_B_name']} (相关性: {task['correlation']:.4f})")
            
            try:
                relationship = self.analyze_skill_relationship(
                    task['skill_A_name'], 
                    task['skill_B_name']
                )
                
                if relationship:
                    relationship.update({
                        'skill_A_id': task['skill_A_id'],
                        'skill_B_id': task['skill_B_id'],
                        'correlation': task['correlation'],
                        'skill_A_frequency': task['skill_A_frequency'],
                        'skill_B_frequency': task['skill_B_frequency'],
                        'min_frequency': task['min_frequency']
                    })
                    relationships.append(relationship)
                    
            except Exception as e:
                main_logger.error(f"分析技能对 {task['skill_A_name']} <-> {task['skill_B_name']} 时出错: {e}")
                continue
        
        # 6. 保存结果
        if relationships:
            # 确保输出目录存在
            os.makedirs(self.output_dir, exist_ok=True)
            
            output_path = os.path.join(self.output_dir, 'skill_relationships.csv')
            results_df = pd.DataFrame(relationships)
            results_df.to_csv(output_path, index=False, encoding='utf-8')
            
            main_logger.info(f"分析完成！共识别出 {len(relationships)} 个技能关系")
            main_logger.info(f"结果保存到: {output_path}")
            
            # 展示一些统计信息
            if 'relationship_type' in results_df.columns:
                type_counts = results_df['relationship_type'].value_counts()
                main_logger.info("关系类型分布:")
                for rel_type, count in type_counts.items():
                    main_logger.info(f"  {rel_type}: {count}")
        else:
            main_logger.warning("未识别出任何技能关系")

if __name__ == '__main__':
    setup_loggers(['llm_io'])
    analyzer = RelationshipAnalyzer()
    analyzer.run_analysis(correlation_threshold=0.5, max_pairs=500)  # 测试500个高相关性技能对
