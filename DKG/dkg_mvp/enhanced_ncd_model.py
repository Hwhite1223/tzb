import torch
import torch.nn as nn

class EnhancedNCD(nn.Module):
    """
    DKG增强版的认知诊断模型
    """
    def __init__(self, config):
        super(EnhancedNCD, self).__init__()
        self.config = config

        # 计算拼接后的总输入维度
        # 假设学生和题目的增强Embedding维度相同
        # student_emb = GNN_student_emb + trait_emb + trajectory_emb
        # problem_emb = GNN_problem_emb + semantic_emb
        
        # 这里我们简化一下，假设最终送入交互网络的是一个已经拼接好的大向量
        # student_feature_dim = config['embedding_dim'] # GNN
        # problem_feature_dim = config['embedding_dim'] # GNN
        
        # 完整的输入维度 = 学生GNN向量 + 问题GNN向量 + 问题语义向量
        # 动态/特质特征在数据准备阶段就整合到学生GNN向量中
        input_dim = config['embedding_dim'] + config['embedding_dim'] + 384 # 假设SentenceTransformer维度是384

        self.interaction_net = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256), # 加入BatchNorm稳定训练
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, 1)
        )

    def forward(self, student_gnn_emb, problem_gnn_emb, problem_semantic_emb):
        """
        接收预先提取和拼接好的特征向量。
        """
        # 将所有输入特征拼接起来
        input_vector = torch.cat([student_gnn_emb, problem_gnn_emb, problem_semantic_emb], dim=1)
        
        # 通过交互网络得到预测结果
        output = self.interaction_net(input_vector)
        
        return torch.sigmoid(output).squeeze()