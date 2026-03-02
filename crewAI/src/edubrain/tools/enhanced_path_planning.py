#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强路径规划工具 - 集成训练好的掌握度感知AFM模型
为多智能体系统提供高精度的学习路径规划能力
"""

import torch
import torch.nn as nn
import numpy as np
import pandas as pd
import pickle
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from crewai.tools import tool

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FM(nn.Module):
    """标准因子分解机层"""
    def __init__(self):
        super(FM, self).__init__()

    def forward(self, inputs):
        fm_input = torch.cat(inputs, dim=1)
        square_of_sum = torch.sum(fm_input, dim=1, keepdim=True) ** 2
        sum_of_square = torch.sum(fm_input * fm_input, dim=1, keepdim=True)
        cross_term = square_of_sum - sum_of_square
        cross_term = 0.5 * torch.sum(cross_term, dim=2, keepdim=False)
        return cross_term

class AFMLayer(nn.Module):
    """注意力因子分解机层"""
    def __init__(self, embedding_size, attention_factor=4, l2_reg=0.0, drop_rate=0.0):
        super(AFMLayer, self).__init__()
        self.embedding_size = embedding_size
        self.attention_factor = attention_factor
        self.l2_reg = l2_reg

        self.attention_W = nn.Parameter(torch.Tensor(embedding_size, attention_factor))
        self.attention_b = nn.Parameter(torch.Tensor(attention_factor))
        self.projection_h = nn.Parameter(torch.Tensor(attention_factor, 1))
        self.projection_p = nn.Parameter(torch.Tensor(embedding_size, 1))

        for tensor in [self.attention_W, self.projection_h, self.projection_p]:
            nn.init.xavier_normal_(tensor)
        nn.init.zeros_(self.attention_b)

        self.dropout = nn.Dropout(drop_rate)

    def forward(self, inputs):
        embeds_vec_list = inputs
        row = []
        col = []
        num_inputs = len(embeds_vec_list)

        for i in range(num_inputs - 1):
            for j in range(i + 1, num_inputs):
                row.append(i)
                col.append(j)

        p = torch.cat([embeds_vec_list[i] for i in row], dim=1)
        q = torch.cat([embeds_vec_list[i] for i in col], dim=1)
        inner_product = p * q

        batch_size, num_pairs, embedding_size = inner_product.shape
        inner_product_flat = inner_product.view(-1, embedding_size)

        attention_temp = torch.mm(inner_product_flat, self.attention_W) + self.attention_b
        attention_temp = torch.relu(attention_temp)
        attention_weights = torch.mm(attention_temp, self.projection_h)
        attention_weights = attention_weights.view(batch_size, num_pairs)
        attention_weights = torch.softmax(attention_weights, dim=1)

        weighted_inner_product = attention_weights.unsqueeze(-1) * inner_product
        afm_vector = torch.sum(weighted_inner_product, dim=1)
        afm_out = torch.mm(afm_vector, self.projection_p)
        return afm_out

class MasteryAwareAFM(nn.Module):
    """掌握度感知的注意力因子分解机"""
    
    def __init__(self, user_num, item_num, knowledge_num, embedding_size=64,
                 use_attention=True, attention_factor=8, l2_reg=0.00001, drop_rate=0.1):
        super(MasteryAwareAFM, self).__init__()

        # 特征嵌入层
        self.user_embedding = nn.Embedding(user_num, embedding_size)
        self.item_embedding = nn.Embedding(item_num, embedding_size)
        self.knowledge_embedding = nn.Embedding(knowledge_num, embedding_size)
        self.task_embedding = nn.Embedding(2, embedding_size)

        # AFM核心
        self.use_attention = use_attention
        if self.use_attention:
            self.fm = AFMLayer(embedding_size, attention_factor, l2_reg, drop_rate)
        else:
            self.fm = FM()

        # 线性层和偏置
        self.linear = nn.Linear(4, 1)
        self.global_bias = nn.Parameter(torch.zeros(1))
        self.dropout = nn.Dropout(drop_rate)

    def forward(self, user_ids, item_ids, knowledge_ids, task_types):
        # 获取嵌入
        user_emb = self.user_embedding(user_ids).unsqueeze(1)
        item_emb = self.item_embedding(item_ids).unsqueeze(1)
        knowledge_emb = self.knowledge_embedding(knowledge_ids).unsqueeze(1)
        task_emb = self.task_embedding(task_types).unsqueeze(1)

        # 线性组件
        linear_input = torch.cat([
            user_ids.float().unsqueeze(1),
            item_ids.float().unsqueeze(1),
            knowledge_ids.float().unsqueeze(1),
            task_types.float().unsqueeze(1)
        ], dim=1)
        linear_logit = self.linear(linear_input)

        # AFM组件
        sparse_embeddings = [user_emb, item_emb, knowledge_emb, task_emb]
        fm_logit = self.fm(sparse_embeddings)

        # 输出
        total_logit = self.global_bias + linear_logit + fm_logit
        output = torch.sigmoid(total_logit)
        return output.squeeze()

    def predict_knowledge_mastery(self, user_id, device, knowledge_as_item_start=0):
        """预测用户对所有知识点的掌握水平"""
        user_tensor = torch.LongTensor([user_id] * 102).to(device)
        knowledge_as_item_tensor = torch.LongTensor([knowledge_as_item_start + kc_id for kc_id in range(102)]).to(device)
        knowledge_tensor = torch.LongTensor(list(range(102))).to(device)
        task_types = torch.LongTensor([1] * 102).to(device)  # 1表示掌握度预测

        with torch.no_grad():
            mastery_scores = self.forward(user_tensor, knowledge_as_item_tensor, knowledge_tensor, task_types)
        
        return mastery_scores.cpu().numpy()

class IntegratedLearningPathPlanner:
    """集成的学习路径规划器 - 结合AFM模型和多智能体系统数据"""
    
    def __init__(self, model_path='E:/guabangjieshuai/design_plaform_2/design_platform/crewAI/models/mastery_aware_afm_2.5.pth'):
        """初始化路径规划器"""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.knowledge_names = self.load_knowledge_names()
        self.model_path = model_path
        
        # 加载数据以获取模型参数
        self.load_data_for_model_init()
        
        # 初始化并加载模型
        self.load_model()
        
        logger.info(f"集成学习路径规划器初始化完成，使用模型: {model_path}")
    
    def load_knowledge_names(self):
        """加载知识点名称映射"""
        # 可以根据实际情况加载真实的知识点名称
        return {i: f"Knowledge_Point_{i}" for i in range(102)}
    
    def load_data_for_model_init(self):
        """加载数据以获取模型初始化参数"""
        try:
            response_df = pd.read_csv('E:/guabangjieshuai/design_plaform_2/design_platform/crewAI/data/response-all.csv', header=None)
            response_df.columns = ['user_id', 'item_id', 'response']
            q_matrix = pd.read_csv('E:/guabangjieshuai/design_plaform_2/design_platform/crewAI/data/q_matrix.csv', header=None)
            
            self.user_num = response_df['user_id'].max() + 1
            self.original_item_num = response_df['item_id'].max() + 1
            self.knowledge_num = q_matrix.shape[1]
            self.extended_item_num = max(self.original_item_num, self.knowledge_num)
            
            logger.info(f"数据参数: 用户数={self.user_num}, 题目数={self.original_item_num}, 知识点数={self.knowledge_num}")
        except Exception as e:
            logger.warning(f"加载训练数据失败: {e}, 使用默认参数")
            self.user_num = 2485
            self.original_item_num = 16818
            self.knowledge_num = 102
            self.extended_item_num = max(self.original_item_num, self.knowledge_num)
    
    def load_model(self):
        """加载训练好的模型"""
        try:
            self.model = MasteryAwareAFM(
                user_num=self.user_num,
                item_num=self.extended_item_num,
                knowledge_num=self.knowledge_num,
                embedding_size=64,
                use_attention=True,
                attention_factor=8,
                l2_reg=1e-5,
                drop_rate=0.1
            ).to(self.device)
            
            self.model.load_state_dict(torch.load(self.model_path, map_location=self.device))
            self.model.eval()
            logger.info("AFM模型加载成功")
        except Exception as e:
            logger.error(f"AFM模型加载失败: {e}")
            self.model = None
    
    def predict_student_mastery(self, student_id):
        """预测学生的知识点掌握度"""
        if self.model is None:
            logger.error("AFM模型未加载，无法预测掌握度")
            return {}
            
        if student_id >= self.user_num:
            logger.warning(f"学生ID {student_id} 超出范围，使用模运算")
            student_id = student_id % self.user_num
        
        # 预测掌握度
        mastery_scores = self.model.predict_knowledge_mastery(student_id, self.device, knowledge_as_item_start=0)
        
        # 整理结果
        mastery_dict = {}
        for kc_id, score in enumerate(mastery_scores):
            mastery_dict[kc_id] = {
                'knowledge_name': self.knowledge_names[kc_id],
                'mastery_score': float(score),
                'mastery_level': self.get_mastery_level(score)
            }
        
        return mastery_dict
    
    def get_mastery_level(self, score):
        """根据掌握度分数确定掌握水平"""
        if score >= 0.8:
            return "优秀"
        elif score >= 0.7:
            return "良好"
        elif score >= 0.6:
            return "中等"
        elif score >= 0.4:
            return "较差"
        else:
            return "很差"
    
    def identify_weak_knowledge_points(self, student_id, top_k=10):
        """识别学生的薄弱知识点"""
        mastery_dict = self.predict_student_mastery(student_id)
        
        if not mastery_dict:
            return []
        
        # 按掌握度排序
        weak_points = sorted(mastery_dict.items(), key=lambda x: x[1]['mastery_score'])[:top_k]
        
        result = []
        for kc_id, info in weak_points:
            result.append({
                'knowledge_id': kc_id,
                'knowledge_name': info['knowledge_name'],
                'mastery_score': info['mastery_score'],
                'mastery_level': info['mastery_level'],
                'improvement_priority': self.get_improvement_priority(info['mastery_score'])
            })
        
        return result
    
    def get_improvement_priority(self, score):
        """根据掌握度分数确定改进优先级"""
        if score < 0.3:
            return "紧急"
        elif score < 0.5:
            return "高"
        elif score < 0.7:
            return "中"
        else:
            return "低"
    
    def generate_enhanced_learning_path(self, student_id, problem_id, 
                                      multimodal_data=None, diagnosis_data=None,
                                      target_improvement=0.2, time_weeks=4):
        """
        生成增强的个性化学习路径
        整合多智能体系统的所有数据：多模态分析、认知诊断、AFM预测
        """
        result = {
            'student_id': student_id,
            'problem_id': problem_id,
            'generated_at': datetime.now().isoformat(),
            'data_sources': []
        }
        
        # 1. 获取AFM掌握度预测
        afm_mastery = self.predict_student_mastery(student_id)
        weak_points_afm = self.identify_weak_knowledge_points(student_id, top_k=15)
        
        if afm_mastery:
            result['data_sources'].append('AFM_mastery_prediction')
            result['afm_analysis'] = {
                'mastery_scores': afm_mastery,
                'weak_points': weak_points_afm,
                'reliability': 'high' if self.model else 'unavailable'
            }
        
        # 2. 整合多模态数据（如果提供）
        if multimodal_data:
            result['data_sources'].append('multimodal_analysis')
            result['multimodal_insights'] = self.extract_multimodal_insights(multimodal_data)
        
        # 3. 整合认知诊断数据（如果提供）
        if diagnosis_data:
            result['data_sources'].append('cognitive_diagnosis')
            result['diagnosis_insights'] = self.extract_diagnosis_insights(diagnosis_data)
        
        # 4. 生成综合学习路径
        learning_path = self.synthesize_learning_path(
            afm_analysis=result.get('afm_analysis'),
            multimodal_insights=result.get('multimodal_insights'),
            diagnosis_insights=result.get('diagnosis_insights'),
            target_improvement=target_improvement,
            time_weeks=time_weeks
        )
        
        result['learning_path'] = learning_path
        result['integration_summary'] = self.generate_integration_summary(result)
        
        return result

# 初始化全局规划器实例
_planner_instance = None

def get_planner():
    """获取规划器实例（单例模式）"""
    global _planner_instance
    if _planner_instance is None:
        _planner_instance = IntegratedLearningPathPlanner()
    return _planner_instance
