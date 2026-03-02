#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
策略分析脚本

深入分析训练结果，理解为什么某些策略表现更好。
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.distributions import Categorical
import random
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any
import time


# ============================================================================
# 简化的环境和智能体（复用之前的代码）
# ============================================================================

class LearningEnvironment:
    def __init__(self, num_knowledge_points: int = 5, learning_rate: float = 0.3,
                 forgetting_rate: float = 0.02, success_threshold: float = 0.6,
                 min_success_kps: int = 3, max_steps: int = 30):
        
        self.num_kps = num_knowledge_points
        self.action_space_size = num_knowledge_points
        self.learning_rate = learning_rate
        self.forgetting_rate = forgetting_rate
        self.success_threshold = success_threshold
        self.min_success_kps = min_success_kps
        self.max_steps = max_steps
        
        # 固定的知识点特性（用于一致性分析）
        np.random.seed(42)
        self.difficulty = np.random.uniform(0.2, 0.8, num_knowledge_points)
        self.dependency_matrix = self._generate_dependency_matrix()
        np.random.seed()  # 重置随机种子
        
        self.current_state = None
        self.step_count = 0
        self.last_study_times = np.zeros(num_knowledge_points)
        
    def _generate_dependency_matrix(self) -> np.ndarray:
        matrix = np.zeros((self.num_kps, self.num_kps))
        for i in range(1, self.num_kps):
            for j in range(i):
                dependency_strength = 0.3 * np.exp(-(i-j-1) * 0.5)
                matrix[i][j] = dependency_strength
        return matrix
    
    def reset(self) -> np.ndarray:
        self.current_state = np.random.uniform(0.1, 0.4, self.num_kps)
        self.step_count = 0
        self.last_study_times = np.zeros(self.num_kps)
        return self.current_state.copy()
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        old_state = self.current_state.copy()
        learning_effect = self._calculate_learning_effect(action)
        self._update_state(action, learning_effect)
        reward = self._calculate_reward(old_state, action, self.current_state)
        done = self._check_completion()
        
        self.step_count += 1
        self.last_study_times[action] = self.step_count
        
        if self.step_count >= self.max_steps:
            done = True
        
        return self.current_state.copy(), reward, done, {
            'step': self.step_count, 
            'learning_effect': learning_effect,
            'old_state': old_state
        }
    
    def _calculate_learning_effect(self, action: int) -> float:
        base_effect = self.learning_rate
        difficulty_factor = 1.0 - self.difficulty[action] * 0.5
        current_mastery = self.current_state[action]
        mastery_factor = 1.0 - current_mastery * 0.7
        dependency_factor = self._calculate_dependency_factor(action)
        
        learning_effect = base_effect * difficulty_factor * mastery_factor * dependency_factor
        noise = np.random.normal(0, 0.05)
        return max(0, learning_effect + noise)
    
    def _calculate_dependency_factor(self, action: int) -> float:
        dependencies = self.dependency_matrix[action]
        dependency_factor = 1.0
        
        for i, dep_strength in enumerate(dependencies):
            if dep_strength > 0:
                prerequisite_mastery = self.current_state[i]
                if prerequisite_mastery < 0.5:
                    penalty = dep_strength * (0.5 - prerequisite_mastery)
                    dependency_factor -= penalty
        
        return max(0.1, dependency_factor)
    
    def _update_state(self, action: int, learning_effect: float):
        self.current_state[action] = min(1.0, self.current_state[action] + learning_effect)
        
        for i in range(self.num_kps):
            if i != action:
                forgetting = self.forgetting_rate * self.current_state[i]
                self.current_state[i] = max(0.0, self.current_state[i] - forgetting)
    
    def _calculate_reward(self, old_state: np.ndarray, action: int, new_state: np.ndarray) -> float:
        reward = 0.0
        improvement = new_state[action] - old_state[action]
        reward += improvement * 2.0
        
        if old_state[action] < self.success_threshold and new_state[action] >= self.success_threshold:
            reward += 1.0
        
        overall_progress = np.mean(new_state)
        reward += overall_progress * 0.5
        
        success_count = np.sum(new_state >= self.success_threshold)
        if success_count >= self.min_success_kps:
            reward += 5.0
        
        if old_state[action] > 0.8:
            reward -= 0.2
        
        return reward
    
    def _check_completion(self) -> bool:
        success_count = np.sum(self.current_state >= self.success_threshold)
        return success_count >= self.min_success_kps


# 基于规则的智能体
class SmartGreedyAgent:
    def __init__(self, action_space_size: int, dependency_matrix: np.ndarray):
        self.action_space_size = action_space_size
        self.name = "SmartGreedyAgent"
        self.dependency_matrix = dependency_matrix
        self.episode_count = 0
    
    def get_action(self, observation: np.ndarray) -> int:
        scores = []
        for action in range(self.action_space_size):
            need = 1.0 - observation[action]
            dependency_satisfaction = self._calculate_dependency_satisfaction(action, observation)
            score = need * dependency_satisfaction
            scores.append(score)
        return np.argmax(scores)
    
    def _calculate_dependency_satisfaction(self, action: int, observation: np.ndarray) -> float:
        dependencies = self.dependency_matrix[action]
        satisfaction = 1.0
        
        for i, dep_strength in enumerate(dependencies):
            if dep_strength > 0:
                if observation[i] < 0.5:
                    satisfaction *= (1.0 - dep_strength)
        
        return satisfaction
    
    def reset(self):
        self.episode_count += 1


# ============================================================================
# 策略分析函数
# ============================================================================

def analyze_learning_strategies():
    """分析不同学习策略的行为模式"""
    print("🔍 深度策略分析")
    print("=" * 60)
    
    # 创建环境
    env = LearningEnvironment(num_knowledge_points=5)
    
    print(f"📚 环境分析:")
    print(f"   知识点难度: {[f'{d:.2f}' for d in env.difficulty]}")
    print(f"   依赖关系矩阵:")
    for i, row in enumerate(env.dependency_matrix):
        deps = [f'{x:.2f}' if x > 0 else '0.00' for x in row]
        print(f"     KP{i}: [{', '.join(deps)}]")
    
    # 创建不同的智能体
    agents = {
        'Random': RandomAgent(env.action_space_size),
        'Greedy': GreedyAgent(env.action_space_size),
        'SmartGreedy': SmartGreedyAgent(env.action_space_size, env.dependency_matrix),
        'ZPD': ZPDAgent(env.action_space_size)
    }
    
    # 分析每个智能体的行为模式
    print(f"\n🎯 智能体行为分析:")
    
    for name, agent in agents.items():
        print(f"\n--- {name} ---")
        action_patterns = analyze_agent_behavior(agent, env, num_episodes=50)
        
        print(f"   动作分布: {[f'{x:.1%}' for x in action_patterns['action_distribution']]}")
        print(f"   平均奖励: {action_patterns['avg_reward']:.3f}")
        print(f"   成功率: {action_patterns['success_rate']:.1%}")
        print(f"   学习效率: {action_patterns['learning_efficiency']:.3f}")
        
        # 分析决策逻辑
        decision_logic = analyze_decision_logic(agent, env)
        print(f"   决策特点: {decision_logic}")


def analyze_agent_behavior(agent, env, num_episodes=50):
    """分析智能体的行为模式"""
    action_counts = np.zeros(env.action_space_size)
    rewards = []
    success_count = 0
    total_steps = 0
    learning_effects = []
    
    for episode in range(num_episodes):
        observation = env.reset()
        agent.reset()
        
        episode_reward = 0
        episode_steps = 0
        episode_learning = []
        
        while True:
            action = agent.get_action(observation)
            action_counts[action] += 1
            
            next_observation, reward, done, info = env.step(action)
            
            episode_reward += reward
            episode_steps += 1
            episode_learning.append(info.get('learning_effect', 0))
            
            observation = next_observation
            
            if done:
                break
        
        rewards.append(episode_reward)
        total_steps += episode_steps
        learning_effects.extend(episode_learning)
        
        if env._check_completion():
            success_count += 1
    
    # 计算统计信息
    action_distribution = action_counts / np.sum(action_counts)
    avg_reward = np.mean(rewards)
    success_rate = success_count / num_episodes
    learning_efficiency = np.mean(learning_effects) if learning_effects else 0
    
    return {
        'action_distribution': action_distribution,
        'avg_reward': avg_reward,
        'success_rate': success_rate,
        'learning_efficiency': learning_efficiency,
        'avg_steps': total_steps / num_episodes
    }


def analyze_decision_logic(agent, env):
    """分析智能体的决策逻辑"""
    # 创建几个典型的状态场景
    scenarios = [
        np.array([0.1, 0.1, 0.1, 0.1, 0.1]),  # 初始状态
        np.array([0.7, 0.2, 0.2, 0.2, 0.2]),  # 一个知识点已掌握
        np.array([0.7, 0.7, 0.2, 0.2, 0.2]),  # 两个知识点已掌握
        np.array([0.3, 0.3, 0.3, 0.3, 0.3]),  # 均匀进展
        np.array([0.9, 0.1, 0.1, 0.1, 0.1]),  # 极端不平衡
    ]
    
    scenario_names = ['初始', '单点突破', '双点掌握', '均匀发展', '极端不平衡']
    
    decisions = []
    for i, scenario in enumerate(scenarios):
        action = agent.get_action(scenario)
        decisions.append(f"{scenario_names[i]}→KP{action}")
    
    return "; ".join(decisions)


def compare_optimal_strategies():
    """比较最优策略"""
    print(f"\n🏆 最优策略深度比较")
    print("=" * 60)
    
    env = LearningEnvironment(num_knowledge_points=5)
    
    # 基于之前的发现，SmartGreedy表现最好
    smart_greedy = SmartGreedyAgent(env.action_space_size, env.dependency_matrix)
    
    print(f"🧠 SmartGreedy策略分析:")
    
    # 详细分析SmartGreedy的决策过程
    detailed_analysis = detailed_strategy_analysis(smart_greedy, env)
    
    print(f"   核心策略: 优先级 = 学习需求 × 依赖满足度")
    print(f"   学习需求计算: 1 - 当前掌握程度")
    print(f"   依赖满足度: 基于前置知识的掌握情况")
    
    print(f"\n📊 性能指标:")
    print(f"   平均奖励: {detailed_analysis['avg_reward']:.3f}")
    print(f"   成功率: {detailed_analysis['success_rate']:.1%}")
    print(f"   平均完成步数: {detailed_analysis['avg_steps']:.1f}")
    print(f"   学习效率: {detailed_analysis['learning_efficiency']:.3f}")
    
    print(f"\n🎯 策略优势:")
    print(f"   1. 考虑知识依赖关系，避免学习顺序错误")
    print(f"   2. 平衡学习需求，避免过度学习")
    print(f"   3. 适应性强，能处理不同的初始状态")
    
    # 分析为什么PPO没有超越SmartGreedy
    print(f"\n🤔 PPO vs SmartGreedy 分析:")
    print(f"   PPO劣势:")
    print(f"   - 需要大量训练数据才能发现最优策略")
    print(f"   - 在简单环境中，复杂模型容易过拟合")
    print(f"   - 探索-利用平衡在确定性环境中效果有限")
    
    print(f"   SmartGreedy优势:")
    print(f"   - 直接编码了领域知识（依赖关系）")
    print(f"   - 决策逻辑简单明确，不需要训练")
    print(f"   - 在结构化问题中表现稳定")
    
    return detailed_analysis


def detailed_strategy_analysis(agent, env, num_episodes=100):
    """详细分析策略"""
    rewards = []
    success_count = 0
    steps_list = []
    learning_paths = []
    decision_points = []
    
    for episode in range(num_episodes):
        observation = env.reset()
        agent.reset()
        
        episode_reward = 0
        episode_steps = 0
        episode_path = []
        episode_decisions = []
        
        while True:
            # 记录决策点
            action = agent.get_action(observation)
            
            # 如果是SmartGreedy，计算决策分数
            if hasattr(agent, '_calculate_dependency_satisfaction'):
                scores = []
                for a in range(agent.action_space_size):
                    need = 1.0 - observation[a]
                    dep_sat = agent._calculate_dependency_satisfaction(a, observation)
                    score = need * dep_sat
                    scores.append(score)
                
                episode_decisions.append({
                    'state': observation.copy(),
                    'action': action,
                    'scores': scores,
                    'chosen_score': scores[action]
                })
            
            episode_path.append(action)
            
            next_observation, reward, done, info = env.step(action)
            
            episode_reward += reward
            episode_steps += 1
            observation = next_observation
            
            if done:
                break
        
        rewards.append(episode_reward)
        steps_list.append(episode_steps)
        learning_paths.append(episode_path)
        decision_points.extend(episode_decisions)
        
        if env._check_completion():
            success_count += 1
    
    # 分析学习路径模式
    path_analysis = analyze_learning_paths(learning_paths)
    
    return {
        'avg_reward': np.mean(rewards),
        'success_rate': success_count / num_episodes,
        'avg_steps': np.mean(steps_list),
        'learning_efficiency': np.mean(rewards) / np.mean(steps_list),
        'path_patterns': path_analysis,
        'decision_quality': analyze_decision_quality(decision_points)
    }


def analyze_learning_paths(paths):
    """分析学习路径模式"""
    # 统计最常见的学习序列
    first_actions = [path[0] for path in paths if path]
    second_actions = [path[1] for path in paths if len(path) > 1]
    
    first_action_dist = np.bincount(first_actions, minlength=5) / len(first_actions)
    second_action_dist = np.bincount(second_actions, minlength=5) / len(second_actions) if second_actions else np.zeros(5)
    
    return {
        'first_action_preference': first_action_dist,
        'second_action_preference': second_action_dist,
        'avg_path_length': np.mean([len(path) for path in paths])
    }


def analyze_decision_quality(decisions):
    """分析决策质量"""
    if not decisions:
        return {}
    
    # 分析决策分数分布
    chosen_scores = [d['chosen_score'] for d in decisions]
    max_possible_scores = [max(d['scores']) for d in decisions]
    
    # 计算决策质量（选择的分数 / 最大可能分数）
    decision_quality = [chosen / max_score if max_score > 0 else 1.0 
                       for chosen, max_score in zip(chosen_scores, max_possible_scores)]
    
    return {
        'avg_decision_quality': np.mean(decision_quality),
        'perfect_decisions_rate': np.mean([q == 1.0 for q in decision_quality]),
        'avg_chosen_score': np.mean(chosen_scores),
        'avg_max_score': np.mean(max_possible_scores)
    }


# 简化的智能体类
class RandomAgent:
    def __init__(self, action_space_size):
        self.action_space_size = action_space_size
        self.name = "RandomAgent"
        self.episode_count = 0
    def get_action(self, obs): return random.randint(0, self.action_space_size - 1)
    def reset(self): self.episode_count += 1

class GreedyAgent:
    def __init__(self, action_space_size):
        self.action_space_size = action_space_size
        self.name = "GreedyAgent"
        self.episode_count = 0
    def get_action(self, obs): return np.argmin(obs)
    def reset(self): self.episode_count += 1

class ZPDAgent:
    def __init__(self, action_space_size):
        self.action_space_size = action_space_size
        self.name = "ZPDAgent"
        self.episode_count = 0
    def get_action(self, obs):
        scores = []
        for action in range(self.action_space_size):
            current_mastery = obs[action]
            optimal_difficulty = current_mastery + 0.2
            task_difficulty = current_mastery + 0.3
            zpd_effect = np.exp(-((task_difficulty - optimal_difficulty) ** 2) / (2 * 0.3 ** 2))
            learning_need = 1.0 - current_mastery
            score = zpd_effect * learning_need
            scores.append(score)
        return np.argmax(scores)
    def reset(self): self.episode_count += 1


def main():
    """主函数"""
    print("🔍 学习策略深度分析")
    print("=" * 80)
    
    # 设置随机种子
    np.random.seed(42)
    random.seed(42)
    
    try:
        # 1. 分析学习策略
        analyze_learning_strategies()
        
        # 2. 比较最优策略
        optimal_analysis = compare_optimal_strategies()
        
        print(f"\n💡 关键洞察:")
        print(f"1. 在结构化学习问题中，领域知识比通用学习算法更重要")
        print(f"2. SmartGreedy的成功在于直接编码了知识依赖关系")
        print(f"3. PPO等深度学习方法在简单环境中容易过拟合")
        print(f"4. 最优策略：学习需求 × 依赖满足度")
        
        print(f"\n🎯 实际应用建议:")
        print(f"1. 对于已知依赖关系的学习场景，优先使用基于规则的方法")
        print(f"2. 强化学习适合复杂、未知结构的学习环境")
        print(f"3. 混合方法：用规则处理已知结构，用RL处理未知部分")
        print(f"4. 个性化学习需要结合认知科学理论和AI技术")
        
        return optimal_analysis
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    results = main()
    print(f"\n{'='*80}")
    if results:
        print(f"✅ 策略分析完成！")
        print(f"🏆 找到了最优学习策略的关键要素")
    else:
        print(f"❌ 分析过程中出现错误。")
    print(f"{'='*80}")
