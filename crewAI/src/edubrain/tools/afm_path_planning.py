#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成AFM路径规划工具
将训练好的掌握度感知AFM模型集成到多智能体系统中
"""

import json
import logging
import os
import sys
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
import pickle
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from crewai.tools import tool

# 修正AFM模块路径 - 指向crewAI目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 从 tools 目录回到 crewAI 目录: tools -> edubrain -> src -> crewAI
afm_path = os.path.join(current_dir, '..', '..', '..')
sys.path.append(afm_path)

# 导入ID映射模块
try:
    from .afm_id_mapper import get_afm_id_mapper, map_afm_prediction_result, convert_student_id
    ID_MAPPING_AVAILABLE = True
except ImportError:
    ID_MAPPING_AVAILABLE = False

logger = logging.getLogger(__name__)

if not ID_MAPPING_AVAILABLE:
    logger.warning("ID映射模块不可用，将使用默认ID处理")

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

class IntegratedAFMPathPlanner:
    """集成AFM的路径规划器"""
    
    def __init__(self, model_path=None):
        """初始化集成AFM路径规划器"""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        
        # 默认使用最佳模型 - 修正路径指向crewAI/models目录
        if model_path is None:
            model_path = os.path.join(afm_path, 'models', 'mastery_aware_afm_2.5.pth')
        
        self.model_path = model_path
        self.knowledge_names = self.load_knowledge_names()
        
        # 设置模型参数（默认值）
        self.num_students = 15000  # 从Assist0910数据集
        self.num_knowledge = 102  # 知识点数量
        self.num_problems = 25000  # 问题数量（估计值）
        
        # 初始化模型
        self._initialize_model()
        
        logger.info(f"集成AFM路径规划器初始化完成，使用模型: {model_path}")
    
    def load_knowledge_names(self):
        """加载知识点名称映射"""
        return {i: f"Knowledge_Point_{i}" for i in range(102)}
    
    def _initialize_model(self):
        """初始化并加载AFM模型"""
        debug_info = {
            'model_path': self.model_path,
            'device': str(self.device),
            'path_exists': os.path.exists(self.model_path),
            'data_files_status': {},
            'model_parameters': {},
            'loading_status': 'starting',
            'errors': []
        }
        
        try:
            logger.info(f"🚀 开始初始化AFM模型...")
            logger.info(f"📍 模型路径: {self.model_path}")
            logger.info(f"🔧 计算设备: {self.device}")
            logger.info(f"📁 模型文件存在: {os.path.exists(self.model_path)}")
            # 加载数据以获取模型参数 - 修正路径指向crewAI/model目录
            response_path = os.path.join(afm_path, 'model', 'response-all.csv')
            q_matrix_path = os.path.join(afm_path, 'model', 'q_matrix.csv')
            
            debug_info['data_files_status'] = {
                'response_path': response_path,
                'q_matrix_path': q_matrix_path,
                'response_exists': os.path.exists(response_path),
                'q_matrix_exists': os.path.exists(q_matrix_path)
            }
            
            logger.info(f"📊 数据文件检查:")
            logger.info(f"  - response-all.csv: {os.path.exists(response_path)} ({response_path})")
            logger.info(f"  - q_matrix.csv: {os.path.exists(q_matrix_path)} ({q_matrix_path})")
            
            if not os.path.exists(response_path) or not os.path.exists(q_matrix_path):
                logger.warning("⚠️  AFM数据文件不存在，使用默认参数")
                self.user_num = 2485
                self.original_item_num = 16818
                self.knowledge_num = 102
                debug_info['data_source'] = 'default_parameters'
            else:
                logger.info("✅ 正在加载AFM数据文件...")
                response_df = pd.read_csv(response_path, header=None)
                response_df.columns = ['user_id', 'item_id', 'response']
                q_matrix = pd.read_csv(q_matrix_path, header=None)
                
                self.user_num = response_df['user_id'].max() + 1
                self.original_item_num = response_df['item_id'].max() + 1
                self.knowledge_num = q_matrix.shape[1]
                debug_info['data_source'] = 'loaded_from_files'
                
                logger.info(f"📈 数据统计:")
                logger.info(f"  - 用户数量: {self.user_num}")
                logger.info(f"  - 原始题目数量: {self.original_item_num}")
                logger.info(f"  - 知识点数量: {self.knowledge_num}")
            
            self.extended_item_num = max(self.original_item_num, self.knowledge_num)
            
            debug_info['model_parameters'] = {
                'user_num': self.user_num,
                'original_item_num': self.original_item_num,
                'extended_item_num': self.extended_item_num,
                'knowledge_num': self.knowledge_num,
                'embedding_size': 64,
                'use_attention': True,
                'attention_factor': 8,
                'l2_reg': 1e-5,
                'drop_rate': 0.1
            }
            
            logger.info(f"🏗️  创建AFM模型架构...")
            logger.info(f"  - 用户数量: {self.user_num}")
            logger.info(f"  - 扩展题目数量: {self.extended_item_num}")
            logger.info(f"  - 知识点数量: {self.knowledge_num}")
            logger.info(f"  - 嵌入维度: 64")
            logger.info(f"  - 注意力机制: 启用")
            
            # 创建模型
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
            
            debug_info['model_created'] = True
            logger.info("✅ AFM模型架构创建成功")
            
            # 加载训练好的权重
            if os.path.exists(self.model_path):
                logger.info(f"📥 正在加载预训练权重...")
                
                # 获取模型文件大小
                model_size = os.path.getsize(self.model_path) / (1024 * 1024)  # MB
                logger.info(f"📦 模型文件大小: {model_size:.2f} MB")
                
                checkpoint = torch.load(self.model_path, map_location=self.device)
                self.model.load_state_dict(checkpoint)
                self.model.eval()
                
                debug_info['model_loaded'] = True
                debug_info['model_size_mb'] = round(model_size, 2)
                debug_info['loading_status'] = 'success'
                
                logger.info("🎯 AFM模型权重加载成功")
                logger.info(f"🔒 模型已设置为评估模式")
                
                # 验证模型是否可用
                logger.info("🧪 正在验证模型功能...")
                try:
                    test_user_id = 0
                    test_scores = self.model.predict_knowledge_mastery(test_user_id, self.device, knowledge_as_item_start=0)
                    logger.info(f"✅ 模型功能验证成功 - 测试用户{test_user_id}的掌握度预测完成")
                    logger.info(f"📊 预测维度: {test_scores.shape}, 平均掌握度: {test_scores.mean():.3f}")
                    debug_info['model_validation'] = 'passed'
                except Exception as validation_error:
                    logger.error(f"❌ 模型功能验证失败: {validation_error}")
                    debug_info['model_validation'] = f'failed: {validation_error}'
                    debug_info['errors'].append(f'模型验证失败: {validation_error}')
                
            else:
                logger.warning(f"⚠️  AFM模型文件不存在: {self.model_path}")
                debug_info['model_loaded'] = False
                debug_info['loading_status'] = 'model_file_not_found'
                debug_info['errors'].append(f'模型文件不存在: {self.model_path}')
                
        except Exception as e:
            logger.error(f"❌ AFM模型初始化失败: {e}")
            debug_info['loading_status'] = 'failed'
            debug_info['errors'].append(f'初始化异常: {e}')
            self.model = None
        
        # 保存调试信息
        self._model_debug_info = debug_info
        
        # 输出最终状态
        if self.model is not None and debug_info.get('model_loaded', False):
            logger.info("🎉 AFM路径规划模型初始化完成！")
            logger.info(f"🎯 状态: 模型已加载并验证")
            logger.info(f"🚀 系统准备就绪，可以进行掌握度预测和路径规划")
        else:
            logger.warning("⚠️  AFM模型初始化不完整")
            logger.info(f"🔄 系统将使用模拟数据进行路径规划")
    
    def predict_student_mastery(self, student_id):
        """预测学生的知识点掌握度"""
        debug_info = {
            'student_id': student_id,
            'model_available': self.model is not None,
            'prediction_method': None,
            'user_range_check': None,
            'prediction_stats': {},
            'errors': []
        }
        
        logger.info(f"🎯 开始预测学生 {student_id} 的知识点掌握度...")
        
        if self.model is None:
            logger.warning("⚠️  AFM模型不可用，使用模拟数据")
            debug_info['prediction_method'] = 'mock_data'
            raw_mastery = self._get_mock_mastery_data(student_id)
        else:
            try:
                logger.info(f"🤖 使用AFM神经网络模型进行预测")
                logger.info(f"📊 模型参数: 用户范围 0-{self.user_num-1}")
                
                if student_id >= self.user_num:
                    logger.warning(f"⚠️  学生ID {student_id} 超出模型范围 (0-{self.user_num-1})，使用模拟数据")
                    debug_info['user_range_check'] = f'out_of_range: {student_id} >= {self.user_num}'
                    debug_info['prediction_method'] = 'mock_data_fallback'
                    raw_mastery = self._get_mock_mastery_data(student_id)
                else:
                    logger.info(f"✅ 学生ID {student_id} 在有效范围内")
                    debug_info['user_range_check'] = f'valid: {student_id} < {self.user_num}'
                    debug_info['prediction_method'] = 'afm_neural_network'
                    
                    # 预测掌握度
                    logger.info(f"🧠 正在运行AFM神经网络预测...")
                    mastery_scores = self.model.predict_knowledge_mastery(student_id, self.device, knowledge_as_item_start=0)
                    
                    # 统计预测结果
                    debug_info['prediction_stats'] = {
                        'total_knowledge_points': len(mastery_scores),
                        'mean_score': float(mastery_scores.mean()),
                        'max_score': float(mastery_scores.max()),
                        'min_score': float(mastery_scores.min()),
                        'std_score': float(mastery_scores.std())
                    }
                    
                    logger.info(f"📈 AFM预测统计:")
                    logger.info(f"  - 知识点数量: {len(mastery_scores)}")
                    logger.info(f"  - 平均掌握度: {mastery_scores.mean():.3f}")
                    logger.info(f"  - 最高掌握度: {mastery_scores.max():.3f}")
                    logger.info(f"  - 最低掌握度: {mastery_scores.min():.3f}")
                    logger.info(f"  - 标准差: {mastery_scores.std():.3f}")
                    
                    # 整理结果
                    raw_mastery = {}
                    for kc_id, score in enumerate(mastery_scores):
                        raw_mastery[kc_id] = {
                            'knowledge_name': self.knowledge_names[kc_id],
                            'mastery_score': float(score),
                            'mastery_level': self._get_mastery_level(score)
                        }
                    
                    logger.info(f"✅ AFM神经网络预测完成")
                    
            except Exception as e:
                logger.error(f"❌ AFM预测失败: {e}")
                debug_info['errors'].append(f'AFM预测异常: {e}')
                debug_info['prediction_method'] = 'mock_data_error_fallback'
                raw_mastery = self._get_mock_mastery_data(student_id)
        
        # 计算统计信息
        mastery_scores = [item['mastery_score'] for item in raw_mastery.values()]
        average_mastery = np.mean(mastery_scores)
        max_mastery = np.max(mastery_scores)
        min_mastery = np.min(mastery_scores)
        
        logger.info(f"📊 掌握度分析结果:")
        logger.info(f"  - 平均掌握度: {average_mastery:.3f}")
        logger.info(f"  - 最高掌握度: {max_mastery:.3f}")
        logger.info(f"  - 最低掌握度: {min_mastery:.3f}")
        
        # 识别薄弱知识点（掌握度 < 0.6）
        weak_points = []
        for kc_id, data in raw_mastery.items():
            if data['mastery_score'] < 0.6:
                weak_point = {
                    'knowledge_id': kc_id,
                    'knowledge_name': data['knowledge_name'],
                    'mastery_score': data['mastery_score'],
                    'improvement_priority': '紧急' if data['mastery_score'] < 0.4 else '高' if data['mastery_score'] < 0.5 else '中'
                }
                weak_points.append(weak_point)
        
        # 按掌握度升序排序薄弱点
        weak_points.sort(key=lambda x: x['mastery_score'])
        
        logger.info(f"🔍 薄弱知识点分析:")
        logger.info(f"  - 薄弱点数量: {len(weak_points)}")
        if weak_points:
            logger.info(f"  - 最薄弱: {weak_points[0]['knowledge_name']} (掌握度: {weak_points[0]['mastery_score']:.3f})")
        
        # 生成掌握度分布
        mastery_distribution = {
            'excellent': len([s for s in mastery_scores if s >= 0.8]),
            'good': len([s for s in mastery_scores if 0.7 <= s < 0.8]),
            'average': len([s for s in mastery_scores if 0.6 <= s < 0.7]),
            'poor': len([s for s in mastery_scores if s < 0.6])
        }
        
        logger.info(f"📈 掌握度分布:")
        logger.info(f"  - 优秀 (≥0.8): {mastery_distribution['excellent']} 个")
        logger.info(f"  - 良好 (0.7-0.8): {mastery_distribution['good']} 个")
        logger.info(f"  - 中等 (0.6-0.7): {mastery_distribution['average']} 个")
        logger.info(f"  - 较差 (<0.6): {mastery_distribution['poor']} 个")
        
        result = {
            'student_id': student_id,
            'average_mastery': average_mastery,
            'max_mastery': max_mastery,
            'min_mastery': min_mastery,
            'weak_points': weak_points,
            'total_knowledge_points': len(raw_mastery),
            'mastery_distribution': mastery_distribution,
            'raw_mastery_data': raw_mastery,
            'debug_info': debug_info
        }
        
        logger.info(f"🎉 学生 {student_id} 掌握度预测完成！")
        
        return result
    
    def _get_mock_mastery_data(self, student_id):
        """生成模拟掌握度数据"""
        np.random.seed(student_id % 1000)  # 确保可重复性
        mastery_dict = {}
        
        for kc_id in range(102):
            # 生成0.3-0.9之间的掌握度分数
            score = 0.3 + np.random.random() * 0.6
            mastery_dict[kc_id] = {
                'knowledge_name': self.knowledge_names[kc_id],
                'mastery_score': float(score),
                'mastery_level': self._get_mastery_level(score)
            }
        
        return mastery_dict
    
    def _get_mastery_level(self, score):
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
        mastery_result = self.predict_student_mastery(student_id)
        raw_mastery_dict = mastery_result['raw_mastery_data']
        
        # 按掌握度排序
        weak_points = sorted(raw_mastery_dict.items(), key=lambda x: x[1]['mastery_score'])[:top_k]
        
        result = []
        for kc_id, info in weak_points:
            result.append({
                'knowledge_id': kc_id,
                'knowledge_name': info['knowledge_name'],
                'mastery_score': info['mastery_score'],
                'mastery_level': info['mastery_level'],
                'improvement_priority': self._get_improvement_priority(info['mastery_score'])
            })
        
        return result
    
    def _get_improvement_priority(self, score):
        """根据掌握度分数确定改进优先级"""
        if score < 0.3:
            return "紧急"
        elif score < 0.5:
            return "高"
        elif score < 0.7:
            return "中"
        else:
            return "低"
    
    def generate_enhanced_learning_path(self, student_id, problem_id=None, multimodal_data=None, 
                                      diagnosis_data=None, target_improvement=0.2, time_weeks=4):
        """生成增强的学习路径（融合多模态和诊断数据）"""
        
        logger.info(f"🚀 开始为学生 {student_id} 生成增强学习路径...")
        logger.info(f"📚 路径参数: 目标提升 {target_improvement}, 学习周期 {time_weeks} 周")
        
        # 获取AFM预测的薄弱知识点
        logger.info(f"🎯 获取AFM预测的薄弱知识点 (Top 15)...")
        weak_points = self.identify_weak_knowledge_points(student_id, top_k=15)
        
        logger.info(f"📊 AFM识别的薄弱知识点:")
        for i, point in enumerate(weak_points[:5]):  # 显示前5个
            logger.info(f"  {i+1}. {point['knowledge_name']} - 掌握度: {point['mastery_score']:.3f} ({point['improvement_priority']})")
        
        # 整合多模态洞察
        logger.info(f"🔍 提取多模态数据洞察...")
        multimodal_insights = self._extract_multimodal_insights(multimodal_data)
        if multimodal_insights:
            logger.info(f"🖼️  多模态洞察:")
            for insight in multimodal_insights:
                logger.info(f"  - {insight}")
        else:
            logger.info(f"🔲 无多模态数据")
        
        # 整合诊断洞察
        logger.info(f"🧠 提取认知诊断洞察...")
        diagnosis_insights = self._extract_diagnosis_insights(diagnosis_data)
        if diagnosis_insights:
            logger.info(f"🔬 认知诊断洞察:")
            for insight in diagnosis_insights:
                logger.info(f"  - {insight}")
        else:
            logger.info(f"🔲 无诊断数据")
        
        # 调整薄弱点权重（基于多模态和诊断数据）
        logger.info(f"⚖️  基于洞察调整薄弱点权重...")
        adjusted_weak_points = self._adjust_weak_points_with_insights(
            weak_points, multimodal_insights, diagnosis_insights
        )
        
        # 分组学习计划
        urgent_points = [p for p in adjusted_weak_points if p['improvement_priority'] == '紧急']
        high_points = [p for p in adjusted_weak_points if p['improvement_priority'] == '高']
        medium_points = [p for p in adjusted_weak_points if p['improvement_priority'] == '中']
        
        logger.info(f"📋 学习计划分组:")
        logger.info(f"  - 紧急改进: {len(urgent_points)} 个知识点")
        logger.info(f"  - 高优先级: {len(high_points)} 个知识点")
        logger.info(f"  - 中优先级: {len(medium_points)} 个知识点")
        
        # 生成学习阶段
        learning_phases = []
        
        # 第一阶段：基础补强
        if urgent_points:
            logger.info(f"🏗️  创建基础补强阶段 (紧急知识点: {len(urgent_points)} 个)...")
            phase1 = self._create_foundation_phase(urgent_points, time_weeks, target_improvement, multimodal_insights)
            learning_phases.append(phase1)
        
        # 第二阶段：能力提升
        if high_points:
            logger.info(f"📈 创建能力提升阶段 (高优先级知识点: {len(high_points)} 个)...")
            phase2 = self._create_enhancement_phase(high_points, time_weeks, target_improvement, diagnosis_insights)
            learning_phases.append(phase2)
        
        # 第三阶段：综合巩固
        if medium_points:
            logger.info(f"🔗 创建综合巩固阶段 (中优先级知识点: {len(medium_points)} 个)...")
            phase3 = self._create_consolidation_phase(medium_points, time_weeks, target_improvement)
            learning_phases.append(phase3)
        
        logger.info(f"📅 生成评估时间表和资源推荐...")
        
        # 生成完整学习路径
        learning_path = {
            'student_id': student_id,
            'generated_at': datetime.now().isoformat(),
            'model_source': 'integrated_afm_planner',
            'total_duration_weeks': time_weeks,
            'target_improvement': target_improvement,
            'afm_weak_points': weak_points,
            'multimodal_insights': multimodal_insights,
            'diagnosis_insights': diagnosis_insights,
            'learning_phases': learning_phases,
            'assessment_schedule': self._generate_assessment_schedule(time_weeks),
            'resource_recommendations': self._generate_enhanced_resources(adjusted_weak_points, multimodal_insights),
            'progress_tracking': {
                'milestone_intervals': 'weekly',
                'assessment_methods': ['AFM重测', '练习测试', '项目评估', '自我评估'],
                'adjustment_triggers': [
                    '连续两周无明显进步',
                    'AFM预测掌握度低于预期',
                    '多模态理解能力不足'
                ]
            },
            'debug_info': {
                'afm_model_used': self.model is not None,
                'model_path': self.model_path,
                'weak_points_count': len(weak_points),
                'learning_phases_count': len(learning_phases),
                'multimodal_insights_count': len(multimodal_insights),
                'diagnosis_insights_count': len(diagnosis_insights)
            }
        }
        
        logger.info(f"🎉 增强学习路径生成完成！")
        logger.info(f"📈 生成结果:")
        logger.info(f"  - 学习阶段: {len(learning_phases)} 个")
        logger.info(f"  - 薄弱知识点: {len(weak_points)} 个")
        logger.info(f"  - 多模态洞察: {len(multimodal_insights)} 条")
        logger.info(f"  - 诊断洞察: {len(diagnosis_insights)} 条")
        logger.info(f"  - AFM模型状态: {'已使用' if self.model is not None else '未使用（使用模拟数据）'}")
        
        return learning_path
    
    def _extract_multimodal_insights(self, multimodal_data):
        """从多模态数据中提取学习洞察"""
        insights = []
        
        if multimodal_data and isinstance(multimodal_data, dict):
            image_analysis = multimodal_data.get('image_analysis', {})
            
            if image_analysis.get('has_image'):
                insights.append("题目包含图像信息，需要加强视觉理解能力")
                
                description = image_analysis.get('description', '')
                if '几何' in description or '图形' in description:
                    insights.append("涉及几何图形，建议增加空间想象训练")
                if '图表' in description or '坐标' in description:
                    insights.append("涉及图表分析，建议加强数据解读能力")
                if '函数' in description or '曲线' in description:
                    insights.append("涉及函数图像，建议强化函数概念理解")
        
        return insights
    
    def _extract_diagnosis_insights(self, diagnosis_data):
        """从认知诊断数据中提取洞察"""
        insights = []
        
        if diagnosis_data and isinstance(diagnosis_data, dict):
            if 'weak_skills' in diagnosis_data:
                weak_skills = diagnosis_data['weak_skills']
                insights.append(f"ORCDF诊断发现{len(weak_skills.get('indices', []))}个薄弱技能")
            
            if 'enhanced_prediction' in diagnosis_data:
                enhanced = diagnosis_data['enhanced_prediction']
                if enhanced.get('enhancement_factor', 0) < 0:
                    insights.append("语义相似度分析建议降低难度")
                else:
                    insights.append("语义相似度分析建议适当挑战")
        
        return insights
    
    def _adjust_weak_points_with_insights(self, weak_points, multimodal_insights, diagnosis_insights):
        """基于洞察调整薄弱点权重"""
        # 这里可以根据多模态和诊断洞察调整优先级
        # 暂时返回原始数据
        return weak_points
    
    def _create_foundation_phase(self, urgent_points, time_weeks, target_improvement, multimodal_insights):
        """创建基础补强阶段"""
        return {
            'phase_name': '基础补强阶段',
            'duration_weeks': max(1, time_weeks // 3),
            'target_knowledge_points': urgent_points[:5],
            'learning_objectives': [
                '重点攻克最薄弱的知识点',
                '建立基础概念理解',
                '提升基本解题能力'
            ] + multimodal_insights[:2],  # 添加多模态洞察
            'recommended_activities': [
                '观看基础概念视频',
                '完成基础练习题',
                '参与在线答疑',
                '制作知识点总结',
                '进行视觉化学习练习'  # 基于多模态洞察
            ],
            'success_criteria': f'目标知识点掌握度提升至 {min(0.6, max([p["mastery_score"] for p in urgent_points]) + target_improvement):.1f} 以上'
        }
    
    def _create_enhancement_phase(self, high_points, time_weeks, target_improvement, diagnosis_insights):
        """创建能力提升阶段"""
        return {
            'phase_name': '能力提升阶段',
            'duration_weeks': max(1, time_weeks // 3),
            'target_knowledge_points': high_points[:5],
            'learning_objectives': [
                '强化重要知识点掌握',
                '提高综合应用能力',
                '培养解题策略'
            ] + diagnosis_insights[:2],  # 添加诊断洞察
            'recommended_activities': [
                '完成综合练习题',
                '参与小组讨论',
                '解决实际应用问题',
                '进行同伴教学',
                '针对性弱点训练'  # 基于诊断洞察
            ],
            'success_criteria': f'目标知识点掌握度提升至 {min(0.75, max([p["mastery_score"] for p in high_points]) + target_improvement):.1f} 以上'
        }
    
    def _create_consolidation_phase(self, medium_points, time_weeks, target_improvement):
        """创建综合巩固阶段"""
        remaining_weeks = max(1, time_weeks - 2)  # 减去前两个阶段
        return {
            'phase_name': '综合巩固阶段',
            'duration_weeks': remaining_weeks,
            'target_knowledge_points': medium_points[:5],
            'learning_objectives': [
                '巩固已学知识点',
                '发展高阶思维能力',
                '准备挑战性任务'
            ],
            'recommended_activities': [
                '完成挑战性项目',
                '参与竞赛练习',
                '进行知识迁移练习',
                '建立知识网络图'
            ],
            'success_criteria': f'目标知识点掌握度提升至 {min(0.85, max([p["mastery_score"] for p in medium_points]) + target_improvement):.1f} 以上'
        }
    
    def _generate_assessment_schedule(self, time_weeks):
        """生成评估时间表"""
        schedule = []
        start_date = datetime.now()
        
        for week in range(1, time_weeks + 1):
            assessment_date = start_date + timedelta(weeks=week)
            schedule.append({
                'week': week,
                'date': assessment_date.strftime('%Y-%m-%d'),
                'assessment_type': 'AFM掌握度重测' if week % 2 == 0 else '阶段性评估',
                'focus': 'AFM模型重新预测掌握度变化'
            })
        
        return schedule
    
    def _generate_enhanced_resources(self, weak_points, multimodal_insights):
        """生成增强的学习资源推荐"""
        resources = []
        
        for point in weak_points[:10]:
            # 基础资源
            resources.append({
                'knowledge_point': point['knowledge_name'],
                'resource_type': '在线课程',
                'description': f"针对{point['knowledge_name']}的基础概念讲解",
                'estimated_time': '2-3小时',
                'priority': point['improvement_priority']
            })
            
            # 根据多模态洞察添加特殊资源
            if any('视觉' in insight for insight in multimodal_insights):
                resources.append({
                    'knowledge_point': point['knowledge_name'],
                    'resource_type': '可视化工具',
                    'description': f"{point['knowledge_name']}的交互式可视化学习",
                    'estimated_time': '1小时',
                    'priority': point['improvement_priority']
                })
        
        return resources

# 全局AFM规划器实例
_afm_planner = None

def get_afm_planner():
    """获取AFM规划器实例（单例模式）"""
    global _afm_planner
    if _afm_planner is None:
        logger.info("🏗️  正在创建AFM规划器实例...")
        _afm_planner = IntegratedAFMPathPlanner()
        logger.info("✅ AFM规划器实例创建完成")
    return _afm_planner

@tool
def generate_afm_enhanced_learning_path(student_id: str, problem_id: str, 
                                      multimodal_data_json: str = "", 
                                      diagnosis_data_json: str = "",
                                      learning_goals: str = "基于AFM模型提升掌握度",
                                      target_improvement: float = 0.2,
                                      time_weeks: int = 4) -> str:
    """
    生成AFM增强的个性化学习路径
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID
        multimodal_data_json: 多模态数据（JSON格式）
        diagnosis_data_json: 认知诊断数据（JSON格式）
        learning_goals: 学习目标
        target_improvement: 目标提升幅度（0-1）
        time_weeks: 学习时间（周）
    
    Returns:
        包含AFM预测和学习路径的JSON字符串
    """
    logger.info(f"🚀 AFM路径规划工具启动")
    logger.info(f"📋 输入参数: 学生ID={student_id}, 题目ID={problem_id}")
    logger.info(f"🎯 学习目标: {learning_goals}")
    logger.info(f"📈 目标提升: {target_improvement}, 学习周期: {time_weeks}周")
    
    try:
        # 获取AFM规划器实例
        logger.info(f"🏗️  获取AFM规划器实例...")
        planner = get_afm_planner()
        
        # 检查模型状态
        model_status = {
            'model_available': planner.model is not None,
            'model_path': planner.model_path,
            'device': str(planner.device),
            'debug_info': getattr(planner, '_model_debug_info', {})
        }
        
        logger.info(f"🤖 AFM模型状态:")
        logger.info(f"  - 模型可用: {model_status['model_available']}")
        logger.info(f"  - 模型路径: {model_status['model_path']}")
        logger.info(f"  - 计算设备: {model_status['device']}")
        
        # 解析输入数据
        multimodal_data = {}
        diagnosis_data = {}
        
        if multimodal_data_json:
            try:
                multimodal_data = json.loads(multimodal_data_json)
                logger.info(f"✅ 多模态数据解析成功: {len(multimodal_data)} 个字段")
            except Exception as e:
                logger.warning(f"⚠️  多模态数据解析失败: {e}")
        else:
            logger.info(f"🔲 无多模态数据输入")
        
        if diagnosis_data_json:
            try:
                diagnosis_data = json.loads(diagnosis_data_json)
                logger.info(f"✅ 诊断数据解析成功: {len(diagnosis_data)} 个字段")
            except Exception as e:
                logger.warning(f"⚠️  诊断数据解析失败: {e}")
        else:
            logger.info(f"🔲 无诊断数据输入")
        
        # 生成增强学习路径
        logger.info(f"🎯 开始生成AFM增强学习路径...")
        learning_path = planner.generate_enhanced_learning_path(
            student_id=int(student_id),
            problem_id=problem_id,
            multimodal_data=multimodal_data,
            diagnosis_data=diagnosis_data,
            target_improvement=target_improvement,
            time_weeks=time_weeks
        )
        
        # 统计生成结果
        result_stats = {
            'learning_phases': len(learning_path.get('learning_phases', [])),
            'weak_points': len(learning_path.get('afm_weak_points', [])),
            'multimodal_insights': len(learning_path.get('multimodal_insights', [])),
            'diagnosis_insights': len(learning_path.get('diagnosis_insights', [])),
            'resource_recommendations': len(learning_path.get('resource_recommendations', [])),
            'assessment_schedule': len(learning_path.get('assessment_schedule', []))
        }
        
        logger.info(f"📊 路径生成统计:")
        logger.info(f"  - 学习阶段: {result_stats['learning_phases']} 个")
        logger.info(f"  - 薄弱知识点: {result_stats['weak_points']} 个")
        logger.info(f"  - 多模态洞察: {result_stats['multimodal_insights']} 条")
        logger.info(f"  - 诊断洞察: {result_stats['diagnosis_insights']} 条")
        logger.info(f"  - 资源推荐: {result_stats['resource_recommendations']} 项")
        logger.info(f"  - 评估安排: {result_stats['assessment_schedule']} 次")
        
        result = {
            'tool_name': 'generate_afm_enhanced_learning_path',
            'student_id': student_id,
            'problem_id': problem_id,
            'learning_goals': learning_goals,
            'target_improvement': target_improvement,
            'time_weeks': time_weeks,
            'afm_enhanced_path': learning_path,
            'model_status': model_status,
            'result_statistics': result_stats,
            'status': 'success',
            'message': 'AFM增强学习路径生成完成'
        }
        
        logger.info(f"🎉 AFM增强学习路径生成成功！")
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"❌ AFM增强学习路径生成失败: {e}")
        error_result = {
            'tool_name': 'generate_afm_enhanced_learning_path',
            'student_id': student_id,
            'problem_id': problem_id,
            'status': 'error',
            'message': f'AFM增强学习路径生成失败: {str(e)}',
            'error_details': str(e)
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@tool
def generate_afm_learning_path_with_id_mapping(student_id: str, 
                                             use_real_id: bool = False,
                                             target_improvement: float = 0.1,
                                             time_weeks: int = 4) -> str:
    """
    生成带ID映射的AFM个性化学习路径
    
    Args:
        student_id: 学生ID（可以是AFM内部ID或真实用户ID）
        use_real_id: 是否使用真实用户ID（默认False表示使用AFM内部ID）
        target_improvement: 目标提升幅度（0-1）
        time_weeks: 学习时间（周）
    
    Returns:
        包含ID映射和学习路径的JSON字符串
    """
    try:
        planner = get_afm_planner()
        
        # 使用增强的学习路径生成功能
        if hasattr(planner, 'generate_enhanced_learning_path'):
            # 新版本的方法（带ID映射）
            learning_path = planner.generate_enhanced_learning_path(
                student_id=student_id,
                target_improvement=target_improvement,
                time_weeks=time_weeks,
                use_real_id=use_real_id
            )
        else:
            # 回退到旧版本的方法
            student_id_int = int(student_id)
            if use_real_id and ID_MAPPING_AVAILABLE:
                # 尝试转换真实ID到AFM ID
                afm_id = convert_student_id(student_id, "real_to_afm")
                if afm_id is not None:
                    student_id_int = afm_id
                else:
                    return json.dumps({
                        'tool_name': 'generate_afm_learning_path_with_id_mapping',
                        'student_id': student_id,
                        'status': 'error',
                        'message': f'无法找到真实用户ID {student_id} 对应的AFM学生ID'
                    }, ensure_ascii=False, indent=2)
            
            learning_path = planner.generate_enhanced_learning_path(
                student_id=student_id_int,
                target_improvement=target_improvement,
                time_weeks=time_weeks
            )
            
            # 添加ID映射信息
            if ID_MAPPING_AVAILABLE:
                id_mapper = get_afm_id_mapper()
                enhanced_result = id_mapper.create_learning_path_with_mapping(learning_path)
                learning_path = enhanced_result
        
        result = {
            'tool_name': 'generate_afm_learning_path_with_id_mapping',
            'input_student_id': student_id,
            'use_real_id': use_real_id,
            'target_improvement': target_improvement,
            'time_weeks': time_weeks,
            'id_mapping_enabled': ID_MAPPING_AVAILABLE,
            'learning_path_result': learning_path,
            'status': 'success',
            'message': 'AFM个性化学习路径（含ID映射）生成完成'
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"AFM学习路径（含ID映射）生成失败: {e}")
        error_result = {
            'tool_name': 'generate_afm_learning_path_with_id_mapping',
            'input_student_id': student_id,
            'use_real_id': use_real_id,
            'status': 'error',
            'message': f'学习路径生成失败: {str(e)}'
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@tool
def predict_student_mastery_with_id_mapping(student_id: str, 
                                          use_real_id: bool = False) -> str:
    """
    预测学生知识点掌握度（带ID映射）
    
    Args:
        student_id: 学生ID（可以是AFM内部ID或真实用户ID）
        use_real_id: 是否使用真实用户ID（默认False表示使用AFM内部ID）
    
    Returns:
        包含掌握度预测和ID映射的JSON字符串
    """
    logger.info(f"🎯 学生掌握度预测工具启动")
    logger.info(f"📋 输入参数: 学生ID={student_id}, 使用真实ID={use_real_id}")
    
    try:
        # 获取AFM规划器
        logger.info(f"🏗️  获取AFM规划器实例...")
        planner = get_afm_planner()
        
        # 检查模型状态
        model_status = {
            'model_available': planner.model is not None,
            'model_path': planner.model_path,
            'device': str(planner.device),
            'debug_info': getattr(planner, '_model_debug_info', {})
        }
        
        logger.info(f"🤖 AFM模型状态:")
        logger.info(f"  - 模型可用: {model_status['model_available']}")
        logger.info(f"  - 模型路径: {model_status['model_path']}")
        logger.info(f"  - 计算设备: {model_status['device']}")
        
        # 使用增强的掌握度预测功能
        if hasattr(planner, 'predict_student_mastery') and hasattr(planner.predict_student_mastery, '__code__') and 'use_real_id' in planner.predict_student_mastery.__code__.co_varnames:
            # 新版本的方法（带ID映射）
            logger.info(f"✅ 使用增强版掌握度预测（支持ID映射）")
            mastery_result = planner.predict_student_mastery(
                student_id=student_id,
                use_real_id=use_real_id
            )
        else:
            # 回退到旧版本的方法
            logger.info(f"🔄 使用标准版掌握度预测")
            student_id_int = int(student_id)
            if use_real_id and ID_MAPPING_AVAILABLE:
                # 尝试转换真实ID到AFM ID
                logger.info(f"🔄 尝试ID转换: 真实ID -> AFM ID")
                afm_id = convert_student_id(student_id, "real_to_afm")
                if afm_id is not None:
                    student_id_int = afm_id
                    logger.info(f"✅ ID转换成功: {student_id} -> {afm_id}")
                else:
                    logger.error(f"❌ ID转换失败: 无法找到真实ID {student_id} 对应的AFM ID")
                    return json.dumps({
                        'tool_name': 'predict_student_mastery_with_id_mapping',
                        'student_id': student_id,
                        'status': 'error',
                        'message': f'无法找到真实用户ID {student_id} 对应的AFM学生ID'
                    }, ensure_ascii=False, indent=2)
            
            mastery_result = planner.predict_student_mastery(student_id_int)
            
            # 添加ID映射信息
            if ID_MAPPING_AVAILABLE:
                logger.info(f"🔗 添加ID映射信息到预测结果")
                id_mapper = get_afm_id_mapper()
                enhanced_result = id_mapper.create_learning_path_with_mapping(mastery_result)
                mastery_result = enhanced_result
        
        # 统计预测结果
        prediction_stats = {
            'total_knowledge_points': mastery_result.get('total_knowledge_points', 0),
            'average_mastery': mastery_result.get('average_mastery', 0),
            'weak_points_count': len(mastery_result.get('weak_points', [])),
            'mastery_distribution': mastery_result.get('mastery_distribution', {}),
            'prediction_method': mastery_result.get('debug_info', {}).get('prediction_method', 'unknown')
        }
        
        logger.info(f"📊 预测结果统计:")
        logger.info(f"  - 知识点总数: {prediction_stats['total_knowledge_points']}")
        logger.info(f"  - 平均掌握度: {prediction_stats['average_mastery']:.3f}")
        logger.info(f"  - 薄弱知识点: {prediction_stats['weak_points_count']} 个")
        logger.info(f"  - 预测方法: {prediction_stats['prediction_method']}")
        
        result = {
            'tool_name': 'predict_student_mastery_with_id_mapping',
            'input_student_id': student_id,
            'use_real_id': use_real_id,
            'id_mapping_enabled': ID_MAPPING_AVAILABLE,
            'mastery_prediction_result': mastery_result,
            'model_status': model_status,
            'prediction_statistics': prediction_stats,
            'status': 'success',
            'message': '学生掌握度预测（含ID映射）完成'
        }
        
        logger.info(f"🎉 学生掌握度预测完成！")
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"❌ 学生掌握度预测（含ID映射）失败: {e}")
        error_result = {
            'tool_name': 'predict_student_mastery_with_id_mapping',
            'input_student_id': student_id,
            'use_real_id': use_real_id,
            'status': 'error',
            'message': f'掌握度预测失败: {str(e)}',
            'error_details': str(e)
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@tool
def convert_student_id_tool(student_id: str, 
                           direction: str = "afm_to_real") -> str:
    """
    学生ID转换工具
    
    Args:
        student_id: 要转换的学生ID
        direction: 转换方向 ("afm_to_real" 或 "real_to_afm")
    
    Returns:
        转换结果的JSON字符串
    """
    try:
        if not ID_MAPPING_AVAILABLE:
            return json.dumps({
                'tool_name': 'convert_student_id_tool',
                'input_student_id': student_id,
                'direction': direction,
                'status': 'error',
                'message': 'ID映射功能不可用'
            }, ensure_ascii=False, indent=2)
        
        converted_id = convert_student_id(student_id, direction)
        
        result = {
            'tool_name': 'convert_student_id_tool',
            'input_student_id': student_id,
            'direction': direction,
            'converted_id': converted_id,
            'conversion_successful': converted_id is not None,
            'status': 'success' if converted_id is not None else 'not_found',
            'message': f'ID转换完成: {student_id} -> {converted_id}' if converted_id else f'无法转换ID: {student_id}'
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"学生ID转换失败: {e}")
        error_result = {
            'tool_name': 'convert_student_id_tool',
            'input_student_id': student_id,
            'direction': direction,
            'status': 'error',
            'message': f'ID转换失败: {str(e)}'
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@tool
def get_afm_system_info_with_mapping() -> str:
    """
    获取AFM系统信息（包含ID映射状态）
    
    Returns:
        AFM系统信息的JSON字符串
    """
    try:
        planner = get_afm_planner()
        system_info = planner.get_system_info()
        
        # 添加ID映射信息
        id_mapping_info = {}
        if ID_MAPPING_AVAILABLE:
            id_mapper = get_afm_id_mapper()
            id_mapping_info = id_mapper.get_mapping_summary()
        
        result = {
            'tool_name': 'get_afm_system_info_with_mapping',
            'afm_system_info': system_info,
            'id_mapping_available': ID_MAPPING_AVAILABLE,
            'id_mapping_info': id_mapping_info,
            'available_tools': [
                'generate_afm_enhanced_learning_path',
                'generate_afm_learning_path_with_id_mapping',
                'predict_student_mastery_with_id_mapping',
                'convert_student_id_tool',
                'get_afm_system_info_with_mapping'
            ],
            'status': 'success',
            'message': 'AFM系统信息获取完成'
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"获取AFM系统信息失败: {e}")
        error_result = {
            'tool_name': 'get_afm_system_info_with_mapping',
            'status': 'error',
            'message': f'系统信息获取失败: {str(e)}'
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)
