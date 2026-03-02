# dkg_mvp/enrich_semantics.py

import pandas as pd
import os
import yaml
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed # 1. 导入新库
from llm_handler import LLMHandler
from utils.logger_setup import setup_loggers # 1. 导入
import logging                          # 1. 导入



class SemanticEnricher:
    """
    离线语义增强器：为题目和技能生成语义Embedding。
    """
    def __init__(self, config_path=None):
        if config_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.join(current_dir, '..')
            config_path = os.path.join(project_root, 'configs', 'model_config.yaml')
        
        logging.getLogger(__name__).info(f"Loading config from: {config_path}")
        
        with open(config_path, 'r',encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        # 为语义增强使用专用的logger
        self.llm_handler = LLMHandler(config_path, logger_name='semantic_enrichment') 
        
        self.dataset_dir = os.path.join(os.path.dirname(__file__), '..', self.config['raw_data_dir'].strip('/'))
        self.output_dir = os.path.join(os.path.dirname(__file__), '..', self.config['gnn_embeddings_dir'].strip('/'))
        os.makedirs(self.output_dir, exist_ok=True)

    def enrich_skills(self):
        """为所有技能生成并保存语义Embedding"""
        skill_path = os.path.join(self.dataset_dir, 'builder_skill.csv')
        if not os.path.exists(skill_path):
            print(f"Error: Skill file not found at {skill_path}")
            return
            
        skill_df = pd.read_csv(skill_path)
        
        print("Generating rich descriptions for skills using LLM (in parallel)...")
        
        # --- START OF MODIFICATION ---
        
        skill_names = skill_df['skill_name'].tolist()
        rich_content_list = [None] * len(skill_names) # 创建一个列表来按顺序存储结果
        
        # 2. 使用线程池执行并行API调用
        # 注意：max_workers不要设置得太大，否则容易触发API的速率限制
        with ThreadPoolExecutor(max_workers=10) as executor:
            # 创建一个未来对象到索引的映射，以便按原顺序保存结果
            future_to_index = {
                executor.submit(self.llm_handler.generate_description_for_skill, skill_name): i 
                for i, skill_name in enumerate(skill_names)
            }
            
            # 使用tqdm来显示总体进度
            for future in tqdm(as_completed(future_to_index), total=len(skill_names), desc="Processing skills via API"):
                index = future_to_index[future]
                try:
                    llm_output = future.result()
                    full_text = f"技能: {llm_output.get('skill_name', '')}. 定义: {llm_output.get('definition', '')}. 例子: {llm_output.get('example', '')}"
                    rich_content_list[index] = full_text
                except Exception as e:
                    print(f"一个API调用失败: {e}")
                    rich_content_list[index] = skill_names[index] # 失败时使用原始名称作为回退

        # --- END OF MODIFICATION ---
            
        print("Encoding rich descriptions into vectors...")
        embeddings = self.model.encode(rich_content_list, show_progress_bar=True, batch_size=128)
        
        embedding_df = pd.DataFrame(embeddings, index=skill_df['skill_id'])
        embedding_df.index.name = 'skill_id'
        save_path = os.path.join(self.output_dir, 'skill_semantic_embeddings.csv')
        embedding_df.to_csv(save_path)
        print(f"Skill semantic embeddings (LLM-enhanced) saved to {save_path}")

    # ... (class SemanticEnricher 和 enrich_skills 函数保持不变) ...

    def enrich_problems(self):
        """为所有题目生成并保存语义Embedding (修正版)"""
        problem_path = os.path.join(self.dataset_dir, 'builder_problem.csv')
        skill_path = os.path.join(self.dataset_dir, 'builder_skill.csv')

        if not os.path.exists(problem_path) or not os.path.exists(skill_path):
            print(f"Error: Problem or skill file not found.")
            return

        problem_df = pd.read_csv(problem_path)
        skill_df = pd.read_csv(skill_path)

        print("Enriching problems based on their skill names...")
        
        # --- START OF MODIFICATION ---

        # 1. 明确创建一个skill_id到skill_name的映射字典，这比merge更可靠
        skill_id_to_name_map = pd.Series(skill_df.skill_name.values, index=skill_df.skill_id).to_dict()

        # 2. 使用.map()方法来安全地创建新的'skill_name'列
        #    对于在映射字典中找不到的skill_id，会自动填充为NaN
        problem_df['skill_name'] = problem_df['skill_id'].map(skill_id_to_name_map)
        
        # 3. 现在我们可以安全地填充NaN值了
        problem_df['skill_name'].fillna('Unknown Skill', inplace=True)
        
        # --- END OF MODIFICATION ---

        # 我们用技能名称作为题目的代理描述
        problem_descriptions = [f"一个考察'{name}'的题目" for name in problem_df['skill_name']]
        
        print("Encoding problem descriptions into vectors...")
        embeddings = self.model.encode(problem_descriptions, show_progress_bar=True, batch_size=128)
        
        embedding_df = pd.DataFrame(embeddings, index=problem_df['problem_id'])
        embedding_df.index.name = 'problem_id'
        save_path = os.path.join(self.output_dir, 'problem_semantic_embeddings.csv')
        embedding_df.to_csv(save_path)
        print(f"Problem semantic embeddings saved to {save_path}")

# ... (文件剩余部分保持不变) ...
if __name__ == '__main__':
    # 2. 在主程序入口处，只配置需要的logger
    setup_loggers(['semantic_enrichment'])  # 只创建语义增强需要的日志
    logger = logging.getLogger(__name__)

    # 3. 将所有print替换为logger.info
    logger.info("启动语义增强流程...")
    
    enricher = SemanticEnricher()
    
    logger.info("--- 步骤1: 增强技能语义 ---")
    enricher.enrich_skills()
    
    logger.info("--- 步骤2: 增强题目语义 ---")
    enricher.enrich_problems()
    
    logger.info("语义增强流程全部完成！")