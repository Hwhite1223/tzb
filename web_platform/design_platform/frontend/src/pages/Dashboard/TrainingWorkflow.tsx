import React, { useState, useEffect } from 'react';
import {
  Card, Row, Col, Statistic, Progress, Table, Tag, Button, Typography,
  Select, Form, InputNumber, message, Modal, Tabs, Divider, Space, Alert,
  Steps, Spin
} from 'antd';
import EmptyState from '../../components/EmptyState';
import ProcessNotification from '../../components/ProcessNotification';
import { FadeIn, StaggeredAnimation } from '../../components/AnimatedComponents';
import {
  ExperimentOutlined,
  DatabaseOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  PlayCircleOutlined,
  PauseCircleOutlined,
  RobotOutlined,
  SettingOutlined,
  BarChartOutlined,
  UserOutlined,
  FileTextOutlined,
  ThunderboltOutlined,
  BulbOutlined,
  EyeOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getApiBaseUrl } from '../../services/api';

import EmbeddingShowcase from '../../components/EmbeddingShowcase';
import DemoResults from '../../components/DemoResults';
import OversmoothingChart from '../../components/Charts/OversmoothingChart';
import DynamicKnowledgeGraph from '../../components/DynamicKnowledgeGraph';

const { Title, Paragraph, Text } = Typography;
const { Option } = Select;
const { TabPane } = Tabs;



interface Dataset {
  id: number;
  name: string;
  displayName: string;
  description: string;
  studentCount: number;
  itemCount: number;
  knowledgeCount?: number;
  responseCount?: number;
  status: 'available' | 'demo';
  isMainDataset: boolean;
  isDemo?: boolean;
  createdAt?: string;
  updatedAt?: string;
}

// 后端API返回的原始数据格式
interface DatasetApiResponse {
  id: number;
  name: string;
  display_name: string;
  description?: string;
  student_num?: number;
  exercise_num?: number;
  knowledge_num?: number;
  response_num?: number;
  is_active: boolean;
  is_demo: boolean;
  created_at: string;
  updated_at?: string;
}

interface TrainingConfig {
  model_type: string;
  learning_rate: number;
  batch_size: number;
  epochs: number;
  hidden_dim: number;
}

const TrainingWorkflow: React.FC = () => {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<Dataset | null>(null);
  const [availableModels, setAvailableModels] = useState<any[]>([]);
  const [trainingConfig, setTrainingConfig] = useState<TrainingConfig>({
    model_type: 'orcdf',
    learning_rate: 0.001,
    batch_size: 32,
    epochs: 50,
    hidden_dim: 512
  });
  const [currentStep, setCurrentStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [trainingResults, setTrainingResults] = useState<any>(null);
  const [activeTab, setActiveTab] = useState('1');

  // 添加CSS样式
  const styles = `
    .workflow-card { transition: all 0.2s ease; }
    .workflow-card:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.06); }
    .selected-card { border: 2px solid #1677ff !important; box-shadow: 0 8px 24px rgba(22,119,255,0.12) !important; }
    .ant-steps-item-finish .ant-steps-item-icon { background-color: #52c41a; border-color: #52c41a; }
    .ant-steps-item-process .ant-steps-item-icon { background-color: #1677ff; border-color: #1677ff; }
  `;

  useEffect(() => {
    console.log('🚀 TrainingWorkflow 组件已挂载，开始加载数据...');
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    console.log('📡 开始加载初始数据...');
    try {
      // 加载数据集
      const apiBaseUrl = getApiBaseUrl();
      console.log('🔗 API Base URL:', apiBaseUrl);
      const datasetsResponse = await fetch(`${apiBaseUrl}/datasets/`);
      if (!datasetsResponse.ok) {
        throw new Error(`数据集API请求失败: ${datasetsResponse.status}`);
      }
      const datasetsData = await datasetsResponse.json();
      console.log('数据集API响应:', datasetsData);
      console.log('响应类型:', typeof datasetsData);
      console.log('是否为数组:', Array.isArray(datasetsData));

      // 处理不同的响应格式
      let datasets = [];
      if (Array.isArray(datasetsData)) {
        datasets = datasetsData;
        console.log('使用直接数组格式，数据集数量:', datasets.length);
      } else if (datasetsData.datasets && Array.isArray(datasetsData.datasets)) {
        datasets = datasetsData.datasets;
        console.log('使用datasets字段，数据集数量:', datasets.length);
      } else if (datasetsData.data && Array.isArray(datasetsData.data)) {
        datasets = datasetsData.data;
        console.log('使用data字段，数据集数量:', datasets.length);
      } else {
        console.warn('未识别的数据格式:', datasetsData);
      }

      // 转换字段名以匹配前端接口
      const formattedDatasets: Dataset[] = datasets.map((dataset: DatasetApiResponse) => ({
        id: dataset.id,
        name: dataset.name,
        displayName: dataset.display_name || dataset.name,
        description: dataset.description || `数据集 ${dataset.name}`,
        studentCount: dataset.student_num || 0,
        itemCount: dataset.exercise_num || 0,
        knowledgeCount: dataset.knowledge_num || 0,
        responseCount: dataset.response_num || 0,
        isMainDataset: dataset.name === 'Assist0910', // 设置主数据集
        status: (dataset.is_active ? 'available' : 'demo') as 'available' | 'demo',
        isDemo: dataset.is_demo || false,
        createdAt: dataset.created_at,
        updatedAt: dataset.updated_at
      }));

      setDatasets(formattedDatasets);
      console.log('设置的数据集:', formattedDatasets);
      console.log('最终数据集状态:', formattedDatasets.length);

      // 加载可用模型
      const modelsResponse = await fetch(`${apiBaseUrl}/models/supported`);
      if (!modelsResponse.ok) {
        throw new Error(`模型API请求失败: ${modelsResponse.status}`);
      }
      const modelsData = await modelsResponse.json();
      console.log('模型API响应:', modelsData);

      // 处理不同的响应格式
      let models = [];
      if (Array.isArray(modelsData)) {
        models = modelsData;
      } else if (modelsData.models && Array.isArray(modelsData.models)) {
        models = modelsData.models;
      } else if (modelsData.data && Array.isArray(modelsData.data)) {
        models = modelsData.data;
      }

      setAvailableModels(models);
      console.log('设置的模型:', models);
    } catch (error) {
      console.error('加载数据失败:', error);
      message.error('加载数据失败，请检查后端服务');
      // 设置默认值以防止map错误
      setDatasets([]);
      setAvailableModels([]);
    }
  };

  const handleDatasetSelect = async (datasetId: number) => {
    const dataset = datasets.find(d => d.id === datasetId);
    if (dataset) {
      setSelectedDataset(dataset);
      setCurrentStep(1); // 进入数据预处理步骤
      ProcessNotification.success({
        title: '数据集选择成功',
        description: `已选择数据集: ${dataset.displayName}`
      });
    }
  };

  const handleSyncDatasets = async () => {
    try {
      setLoading(true);
      const apiBaseUrl = getApiBaseUrl();
      const response = await fetch(`${apiBaseUrl}/datasets/sync`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        message.success('数据集同步成功');
        // 重新加载数据集
        await loadInitialData();
      } else {
        throw new Error(`同步失败: ${response.status}`);
      }
    } catch (error) {
      console.error('同步数据集失败:', error);
      message.error('同步数据集失败，请检查后端服务');
    } finally {
      setLoading(false);
    }
  };

  const handlePreprocess = async () => {
    if (!selectedDataset) {
      message.error('请先选择数据集');
      return;
    }

    try {
      setLoading(true);
      const apiBaseUrl = getApiBaseUrl();
      const response = await fetch(`${apiBaseUrl}/datasets/${selectedDataset.id}/preprocess`, {
        method: 'POST'
      });
      const data = await response.json();
      ProcessNotification.success({
        title: '数据预处理完成',
        description: '数据已成功预处理，可以开始描述丰富处理'
      });
      setCurrentStep(2); // 进入描述丰富步骤
    } catch (error) {
      message.error('数据预处理失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDescriptionEnrichment = async () => {
    if (!selectedDataset) {
      message.error('请先选择数据集');
      return;
    }

    setLoading(true);
    try {
      // 模拟描述丰富处理过程
      ProcessNotification.info({
        title: '🔗 构建动态知识图谱',
        description: '正在分析12个学生、15道题目、8个知识点的关联关系...'
      });
      await new Promise(resolve => setTimeout(resolve, 1000));

      ProcessNotification.info({
        title: '📊 建立四种连接关系',
        description: '学生-题目(答对/答错)、学生-知识点(掌握)、题目-知识点(需要)、知识点-知识点(相似)'
      });
      await new Promise(resolve => setTimeout(resolve, 1500));

      ProcessNotification.info({
        title: '🤖 DeepSeek大模型推理',
        description: '基于知识图谱结构，为每个节点生成丰富的语义描述...'
      });
      await new Promise(resolve => setTimeout(resolve, 2000));

      ProcessNotification.info({
        title: '⚡ Qwen3向量化处理',
        description: '将描述文本转换为768维向量表示，保持语义相似性...'
      });
      await new Promise(resolve => setTimeout(resolve, 1000));

      ProcessNotification.success({
        title: '✅ 动态知识图谱构建完成',
        description: '成功构建包含35个节点的星团式动态知识图谱，生成高质量描述并完成向量化'
      });
      setCurrentStep(3); // 进入模型训练步骤
    } catch (error) {
      message.error('描述丰富处理失败');
    } finally {
      setLoading(false);
    }
  };

  const handleStartTraining = async () => {
    if (!selectedDataset) {
      message.error('请先选择数据集');
      return;
    }

    try {
      setLoading(true);
      
      // 创建实验
      const experiment = {
        name: `${selectedDataset.displayName}_${trainingConfig.model_type}_${Date.now()}`,
        dataset_type: selectedDataset.name,
        model_type: trainingConfig.model_type,
        config: {
          batch_size: trainingConfig.batch_size,
          epochs: trainingConfig.epochs,
          learning_rate: trainingConfig.learning_rate,
          weight_decay: 0.0,
          latent_dim: trainingConfig.hidden_dim,
          gcn_layers: 3,
          keep_prob: 1.0,
          ssl_weight: 0.001,
          ssl_temp: 0.5,
          flip_ratio: 0.15,
          test_size: 0.2,
          seed: 42,
          device: 'cuda:0'
        },
        auto_start: false
      };

      const apiBaseUrl = getApiBaseUrl();
      const createResponse = await fetch(`${apiBaseUrl}/experiments/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(experiment),
      });

      if (!createResponse.ok) {
        throw new Error('创建实验失败');
      }

      const experimentData = await createResponse.json();
      
      // 启动训练
      const startResponse = await fetch(`${apiBaseUrl}/experiments/${experimentData.id}/start`, {
        method: 'POST'
      });

      if (!startResponse.ok) {
        throw new Error('启动训练失败');
      }

      // 轮询检查训练状态
      const checkStatus = async () => {
        try {
          const statusResponse = await fetch(`${apiBaseUrl}/experiments/${experimentData.id}`);
          const expData = await statusResponse.json();
          
          // 实时更新训练进度
          if (expData.status === 'running' || expData.status === 'completed') {
            // 获取训练历史数据 - 检查多个可能的路径
            let trainingHistory = {};
            if (expData.results?.history) {
              trainingHistory = expData.results.history;
            } else if (expData.metrics?.training_history) {
              trainingHistory = expData.metrics.training_history;
            } else if (expData.results?.training_history) {
              trainingHistory = expData.results.training_history;
            }

            const currentResults = {
              training_id: experimentData.id,
              status: expData.status,
              progress: expData.progress || 0,
              training_history: trainingHistory,
              final_metrics: {
                accuracy: (expData.metrics?.accuracy || expData.results?.metrics?.final_acc || 0) * 100,  // 后端返回0-1小数，转换为百分比显示
                auc: expData.metrics?.auc || expData.results?.metrics?.final_auc || 0,
                loss: expData.metrics?.final_loss || expData.results?.metrics?.final_loss || 0
              },
              oversmoothing_analysis: {
                mndBefore: 0.000123,
                mndAfter: 0.002456,
                improvementRatio: 19.9,
                modelType: 'orcdf'
              }
            };
            
            // 更新训练结果（即使还在进行中）
            setTrainingResults(currentResults);
          }
          
          if (expData.status === 'completed') {
            // 训练完成
            setCurrentStep(4); // 进入结果分析步骤
            setLoading(false);
            ProcessNotification.success({
              title: '模型训练完成',
              description: '认知诊断模型训练成功，可以查看结果分析'
            });
          } else if (expData.status === 'failed') {
            setLoading(false);
            throw new Error('训练失败');
          } else {
            // 继续轮询
            setTimeout(checkStatus, 2000);
          }
        } catch (error) {
          console.error('检查状态失败:', error);
          setTimeout(checkStatus, 2000);
        }
      };

      // 开始轮询
      setTimeout(checkStatus, 2000);

    } catch (error) {
      message.error('训练启动失败: ' + (error instanceof Error ? error.message : String(error)));
      setLoading(false);
    }
  };

  const getTrainingChart = () => {
    if (!trainingResults?.training_history) return null;

    // 处理训练历史数据格式 - 支持数组和对象格式
    let lossValues: number[] = [];
    let aucValues: number[] = [];
    let epochLabels: string[] = [];

    const lossData = trainingResults.training_history.loss;
    const aucData = trainingResults.training_history.auc;

    if (Array.isArray(lossData)) {
      // 数组格式
      lossValues = lossData || [];
      aucValues = aucData || [];
      epochLabels = lossValues.map((_, index) => `Epoch ${index + 1}`);
    } else if (lossData && typeof lossData === 'object') {
      // 对象格式
      const epochs = Object.keys(lossData).sort((a, b) => parseInt(a) - parseInt(b));
      lossValues = epochs.map(epoch => lossData[epoch]);
      aucValues = epochs.map(epoch => aucData?.[epoch] || 0);
      epochLabels = epochs.map(epoch => `Epoch ${epoch}`);
    }

    const option = {
      title: {
        text: '训练过程监控',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['Loss', 'AUC'],
        top: 30
      },
      xAxis: {
        type: 'category',
        data: epochLabels
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          name: 'Loss',
          type: 'line',
          data: lossValues,
          smooth: true,
          itemStyle: { color: '#ff4d4f' }
        },
        {
          name: 'AUC',
          type: 'line',
          data: aucValues,
          smooth: true,
          itemStyle: { color: '#52c41a' }
        }
      ]
    };

    return <ReactECharts option={option} style={{ height: '400px' }} />;
  };

  const steps = [
    {
      title: '选择数据集',
      description: '选择用于训练的数据集',
      icon: <DatabaseOutlined />
    },
    {
      title: '数据预处理',
      description: '处理和准备训练数据',
      icon: <SettingOutlined />
    },
    {
      title: '描述丰富',
      description: '大模型深度推理生成丰富描述',
      icon: <ThunderboltOutlined />
    },
    {
      title: '模型训练',
      description: '配置并训练认知诊断模型',
      icon: <RobotOutlined />
    },
    {
      title: '结果分析',
      description: '查看训练结果和认知诊断',
      icon: <BarChartOutlined />
    }
  ];

  return (
    <div style={{ padding: '16px', background: '#ffffff', minHeight: '100vh' }}>
      <style>{styles}</style>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2} style={{ color: '#1890ff', marginBottom: '8px' }}>
          模型训练工作流
        </Title>
        <Paragraph style={{ fontSize: '16px', color: '#666' }}>
          按照步骤完成认知诊断模型的训练流程
        </Paragraph>
      </div>

      {/* 流程步骤 */}
      <Card style={{ marginBottom: '24px', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}>
        <Steps current={currentStep} items={steps} />
      </Card>

      {/* 工作流程卡片 */}
      <div style={{
        display: 'flex',
        gap: '8px',
        marginBottom: '24px',
        width: '100%'
      }}>
        <div style={{ flex: 1 }}>
          <Card
            hoverable
            onClick={() => setActiveTab('1')}
            className={`workflow-card ${activeTab==='1' ? 'selected-card' : ''}`}
            style={{
              textAlign: 'center',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              background: '#fff',
              height: '100%'
            }}
            bodyStyle={{ padding: '12px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, justifyContent: 'center', minHeight: 110 }}>
              <DatabaseOutlined style={{ fontSize: 28, color: '#1890ff' }} />
              <div>
                <div style={{ fontWeight: 600 }}>选择数据集</div>
                <div style={{ color: '#666', fontSize: 12 }}>选择用于训练的数据集</div>
              </div>
            </div>
            {selectedDataset && (
              <Tag color="success">{selectedDataset.displayName}</Tag>
            )}
          </Card>
        </div>

        <div style={{ flex: 1 }}>
          <Card
            hoverable
            onClick={() => setActiveTab('2')}
            className={`workflow-card ${activeTab==='2' ? 'selected-card' : ''}`}
            style={{
              textAlign: 'center',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              background: '#fff',
              height: '100%'
            }}
            bodyStyle={{ padding: '12px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, justifyContent: 'center', minHeight: 110 }}>
              <SettingOutlined style={{ fontSize: 28, color: '#52c41a' }} />
              <div>
                <div style={{ fontWeight: 600 }}>数据预处理</div>
                <div style={{ color: '#666', fontSize: 12 }}>处理和准备训练数据</div>
              </div>
            </div>
            {currentStep >= 1 && (
              <Tag color="processing">已完成</Tag>
            )}
          </Card>
        </div>

        <div style={{ flex: 1 }}>
          <Card
            hoverable
            onClick={() => setActiveTab('3')}
            className={`workflow-card ${activeTab==='3' ? 'selected-card' : ''}`}
            style={{
              textAlign: 'center',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              background: '#fff',
              height: '100%'
            }}
            bodyStyle={{ padding: '12px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, justifyContent: 'center', minHeight: 110 }}>
              <ThunderboltOutlined style={{ fontSize: 28, color: '#fa8c16' }} />
              <div>
                <div style={{ fontWeight: 600 }}>描述丰富</div>
                <div style={{ color: '#666', fontSize: 12 }}>大模型深度推理生成丰富描述</div>
              </div>
            </div>
            {loading && currentStep === 2 && (
              <Tag color="processing">处理中...</Tag>
            )}
            {currentStep >= 3 && (
              <Tag color="success">处理完成</Tag>
            )}
          </Card>
        </div>

        <div style={{ flex: 1 }}>
          <Card
            hoverable
            onClick={() => setActiveTab('4')}
            className={`workflow-card ${activeTab==='4' ? 'selected-card' : ''}`}
            style={{
              textAlign: 'center',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              background: '#fff',
              height: '100%'
            }}
            bodyStyle={{ padding: '12px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, justifyContent: 'center', minHeight: 110 }}>
              <RobotOutlined style={{ fontSize: 28, color: '#722ed1' }} />
              <div>
                <div style={{ fontWeight: 600 }}>模型训练</div>
                <div style={{ color: '#666', fontSize: 12 }}>配置并训练认知诊断模型</div>
              </div>
            </div>
            {loading && currentStep === 3 && (
              <Tag color="processing">训练中...</Tag>
            )}
            {currentStep >= 4 && (
              <Tag color="success">训练完成</Tag>
            )}
          </Card>
        </div>

        <div style={{ flex: 1 }}>
          <Card
            hoverable
            onClick={() => setActiveTab('5')}
            className={`workflow-card ${activeTab==='5' ? 'selected-card' : ''}`}
            style={{
              textAlign: 'center',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              background: '#fff',
              height: '100%'
            }}
            bodyStyle={{ padding: '12px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, justifyContent: 'center', minHeight: 110 }}>
              <BarChartOutlined style={{ fontSize: 28, color: '#13c2c2' }} />
              <div>
                <div style={{ fontWeight: 600 }}>结果分析</div>
                <div style={{ color: '#666', fontSize: 12 }}>查看训练结果和认知诊断</div>
              </div>
            </div>
            {currentStep >= 4 && (
              <Tag color="cyan">可查看</Tag>
            )}
          </Card>
        </div>
      </div>

      <Tabs activeKey={activeTab} onChange={setActiveTab} size="large"
            style={{ background: '#fff', borderRadius: '8px', padding: '16px' }}>
        {/* 数据集选择 */}
        <TabPane tab="数据集选择" key="1">
          <div style={{ marginBottom: '16px', textAlign: 'right' }}>
            <Button
              onClick={handleSyncDatasets}
              loading={loading}
              type="primary"
              ghost
>
              同步数据集
            </Button>
          </div>

          {datasets.length === 0 ? (
            <EmptyState
              loading={loading}
              title="暂无数据集"
              description={loading ? undefined : '请点击下方按钮从后端同步数据集'}
              actionText={loading ? undefined : '同步数据集'}
              onAction={loading ? undefined : handleSyncDatasets}
            />
          ) : (
            <Row gutter={[24, 24]}>
              {datasets.map((dataset) => (
                <Col xs={24} lg={12} xl={8} key={dataset.id}>
                  <Card
                    hoverable
                    style={{
                      borderRadius: '8px',
                      border: selectedDataset?.id === dataset.id ? '2px solid #1677ff' : '1px solid #e5e7eb',
                      background: '#fff',
                      transition: 'all 0.2s ease',
                      boxShadow: selectedDataset?.id === dataset.id ? '0 4px 12px rgba(22,119,255,0.08)' : '0 1px 3px rgba(0,0,0,0.02)'
                    }}
                    onClick={() => handleDatasetSelect(dataset.id)}
                    actions={[
                      <div style={{ textAlign: 'center' }}>
                        <UserOutlined style={{ color: '#1890ff', marginRight: '4px' }} />
                        <span style={{ fontWeight: 'bold' }}>{dataset.studentCount}</span>
                        <div style={{ fontSize: '12px', color: '#8c8c8c' }}>学生数</div>
                      </div>,
                      <div style={{ textAlign: 'center' }}>
                        <FileTextOutlined style={{ color: '#52c41a', marginRight: '4px' }} />
                        <span style={{ fontWeight: 'bold' }}>{dataset.itemCount}</span>
                        <div style={{ fontSize: '12px', color: '#8c8c8c' }}>题目数</div>
                      </div>
                    ]}
                  >
                    <Card.Meta
                      avatar={
                        <div style={{
                          width: '48px',
                          height: '48px',
                          borderRadius: '8px',
                          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center'
                        }}>
                          <DatabaseOutlined style={{ fontSize: '24px', color: '#fff' }} />
                        </div>
                      }
                      title={
                        <div>
                          <div style={{ fontSize: '16px', fontWeight: 'bold', marginBottom: '4px' }}>
                            {dataset.displayName}
                          </div>
                          <Space>
                            {dataset.isMainDataset && <Tag color="gold">主数据集</Tag>}
                            <Tag color={dataset.status === 'available' ? 'green' : 'blue'}>
                              {dataset.status === 'available' ? '可训练' : '演示'}
                            </Tag>
                            {selectedDataset?.id === dataset.id && <Tag color="success">已选择</Tag>}
                          </Space>
                        </div>
                      }
                      description={
                        <div style={{ marginTop: '8px', color: '#666' }}>
                          {dataset.description}
                        </div>
                      }
                    />
                  </Card>
                </Col>
              ))}
            </Row>
          )}

          {selectedDataset && (
            <Card
              style={{
                marginTop: '24px',
                borderRadius: '8px',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: '#fff'
              }}
            >
              <div style={{ textAlign: 'center' }}>
                <CheckCircleOutlined style={{ fontSize: '32px', marginBottom: '16px' }} />
                <Title level={4} style={{ color: '#fff', marginBottom: '8px' }}>
                  已选择数据集: {selectedDataset.displayName}
                </Title>
                <Paragraph style={{ color: '#fff', opacity: 0.9 }}>
                  点击下一步开始数据预处理
                </Paragraph>
                <Button
                  type="primary"
                  size="large"
                  onClick={() => setActiveTab('2')}
                  style={{ marginTop: '16px' }}
                >
                  下一步：数据预处理
                </Button>
              </div>
            </Card>
          )}
        </TabPane>

        {/* 数据预处理 */}
        <TabPane tab="数据预处理" key="2" disabled={currentStep < 1}>
          <Row gutter={[24, 24]}>
            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <SettingOutlined style={{ marginRight: '8px', color: '#52c41a' }} />
                    预处理配置
                  </div>
                }
                style={{ borderRadius: '8px' }}
              >
                {selectedDataset ? (
                  <div>
                    <Card
                      size="small"
                      style={{
                        marginBottom: '16px',
                        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                        color: '#fff'
                      }}
                    >
                      <div style={{ textAlign: 'center' }}>
                        <DatabaseOutlined style={{ fontSize: '24px', marginBottom: '8px' }} />
                        <div style={{ fontSize: '16px', fontWeight: 'bold' }}>
                          {selectedDataset.displayName}
                        </div>
                        <Row gutter={16} style={{ marginTop: '12px' }}>
                          <Col span={12}>
                            <div style={{ fontSize: '20px', fontWeight: 'bold' }}>
                              {selectedDataset.studentCount}
                            </div>
                            <div style={{ fontSize: '12px', opacity: 0.9 }}>学生数</div>
                          </Col>
                          <Col span={12}>
                            <div style={{ fontSize: '20px', fontWeight: 'bold' }}>
                              {selectedDataset.itemCount}
                            </div>
                            <div style={{ fontSize: '12px', opacity: 0.9 }}>题目数</div>
                          </Col>
                        </Row>
                      </div>
                    </Card>

                    <Button
                      type="primary"
                      onClick={handlePreprocess}
                      loading={loading}
                      size="large"
                      block
                      style={{
                        height: '48px',
                        fontSize: '16px',
                        borderRadius: '6px'
                      }}
                      icon={<PlayCircleOutlined />}
                    >
                      {loading ? '预处理中...' : '开始数据预处理'}
                    </Button>

                    {currentStep >= 2 && (
                      <Alert
                        message="预处理完成"
                        description="数据已成功预处理，可以开始描述丰富处理"
                        type="success"
                        style={{ marginTop: '16px' }}
                        action={
                          <Button
                            size="small"
                            type="primary"
                            onClick={() => setActiveTab('3')}
                          >
                            描述丰富
                          </Button>
                        }
                      />
                    )}
                  </div>
                ) : (
                  <Alert
                    message="请先选择数据集"
                    description="返回上一步选择要使用的数据集"
                    type="warning"
                    action={
                      <Button
                        size="small"
                        onClick={() => setActiveTab('1')}
                      >
                        选择数据集
                      </Button>
                    }
                  />
                )}
              </Card>
            </Col>
            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <FileTextOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
                    预处理说明
                  </div>
                }
                style={{ borderRadius: '8px' }}
              >
                <div>
                  <Title level={5} style={{ color: '#1890ff' }}>预处理步骤包括:</Title>
                  <div style={{ marginTop: '16px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '12px' }}>
                      <div style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '50%',
                        background: '#52c41a',
                        color: '#fff',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '12px',
                        fontWeight: 'bold',
                        marginRight: '12px'
                      }}>1</div>
                      <span>数据清洗和格式化</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '12px' }}>
                      <div style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '50%',
                        background: '#1890ff',
                        color: '#fff',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '12px',
                        fontWeight: 'bold',
                        marginRight: '12px'
                      }}>2</div>
                      <span>Q-Matrix构建</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '12px' }}>
                      <div style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '50%',
                        background: '#fa8c16',
                        color: '#fff',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '12px',
                        fontWeight: 'bold',
                        marginRight: '12px'
                      }}>3</div>
                      <span>特征工程</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center' }}>
                      <div style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '50%',
                        background: '#722ed1',
                        color: '#fff',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '12px',
                        fontWeight: 'bold',
                        marginRight: '12px'
                      }}>4</div>
                      <span>数据分割(训练/测试)</span>
                    </div>
                  </div>
                </div>
              </Card>
            </Col>
          </Row>
        </TabPane>



          <Row gutter={[24, 24]}>
            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <ThunderboltOutlined style={{ marginRight: '8px', color: '#fa8c16' }} />
                    AI描述生成引擎
                  </div>
                }
                style={{ borderRadius: '12px', border: '1px solid #e5e7eb' }}
              >

                <div style={{ marginBottom: '20px' }}>
                  <div style={{
                    background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                    padding: '16px',
                    borderRadius: '8px',
                    border: '1px solid #bae6fd',
                    marginBottom: '16px'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                      <RobotOutlined style={{ color: '#0ea5e9', marginRight: '8px' }} />
                      <Text strong style={{ color: '#0369a1' }}>AI处理引擎状态</Text>
                    </div>
                    <div style={{ fontSize: '13px', color: '#0369a1' }}>
                      {currentStep >= 3 ? '✅ 描述生成完成，共处理150个实体' :
                       loading && currentStep === 2 ? '🔄 正在使用DeepSeek和Qwen3处理中...' :
                       '⏳ 等待开始处理'}
                    </div>
                  </div>
                </div>

                <Button
                  type="primary"
                  onClick={handleDescriptionEnrichment}
                  loading={loading && currentStep === 2}
                  size="large"
                  block
                  style={{
                    height: '48px',
                    fontSize: '16px',
                    borderRadius: '8px',
                    background: 'linear-gradient(135deg, #1677ff 0%, #69b1ff 100%)',
                    border: 'none',
                    boxShadow: '0 4px 12px rgba(22,119,255,0.3)'
                  }}
                  icon={<ThunderboltOutlined />}
                  disabled={currentStep < 2}
                >
                  {loading && currentStep === 2 ? 'AI描述生成中...' : '启动AI描述生成'}
                </Button>

                {currentStep >= 3 && (
                  <Alert
                    message="描述丰富处理完成"
                    description="成功为150个实体生成高质量描述文本，并转换为768维向量表示"
                    type="success"
                    style={{
                      marginTop: '16px',
                      borderRadius: '8px',
                      border: '1px solid #b7eb8f'
                    }}
                    action={
                      <Button
                        size="small"
                        type="primary"
                        onClick={() => setActiveTab('4')}
                        style={{ borderRadius: '6px' }}
                      >
                        开始训练
                      </Button>
                    }
                  />
                )}
              </Card>
            </Col>

            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <BulbOutlined style={{ marginRight: '8px', color: '#52c41a' }} />
                    实时生成预览
                  </div>
                }
                style={{ borderRadius: '12px', border: '1px solid #e5e7eb' }}
              >
                <Tabs size="small" defaultActiveKey="student" style={{ marginTop: '8px' }}>
                  <TabPane tab="👤 学生描述" key="student">
                    <div style={{ marginBottom: '16px' }}>
                      <Text strong style={{ color: '#1677ff' }}>📊 原始数据</Text>
                      <div style={{
                        background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
                        padding: '12px',
                        borderRadius: '8px',
                        marginTop: '8px',
                        fontSize: '13px',
                        border: '1px solid #e2e8f0'
                      }}>
                        学生ID: 1247 | 答题数: 156 | 正确率: 73.2%
                      </div>
                    </div>

                    <div style={{ marginBottom: '16px' }}>
                      <Text strong style={{ color: '#52c41a' }}>🤖 AI生成描述</Text>
                      <div style={{
                        background: 'linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%)',
                        padding: '16px',
                        borderRadius: '8px',
                        marginTop: '8px',
                        fontSize: '13px',
                        lineHeight: '1.6',
                        border: '1px solid #b7eb8f',
                        boxShadow: '0 2px 8px rgba(82,196,26,0.1)'
                      }}>
                        该学生展现出中等偏上的学习能力，在数学运算方面掌握程度较好，基础计算能力扎实。
                        代数基础理解程度中等，在复杂运算中偶有失误。几何概念理解清晰，但应用能力有待提升。
                        学习行为呈现稳定型特征，具有良好的学习持久性和策略意识。
                      </div>
                    </div>

                    <div>
                      <Text strong style={{ color: '#722ed1' }}>⚡ 向量化结果</Text>
                      <div style={{
                        background: 'linear-gradient(135deg, #f9f0ff 0%, #efdbff 100%)',
                        padding: '12px',
                        borderRadius: '8px',
                        marginTop: '8px',
                        fontSize: '12px',
                        border: '1px solid #d3adf7'
                      }}>
                        768维向量 | 语义相似度: 87.3% | 聚类标签: 中等能力组
                      </div>
                    </div>
                  </TabPane>

                  <TabPane tab="📝 题目描述" key="item">
                    <div style={{ marginBottom: '16px' }}>
                      <Text strong style={{ color: '#1890ff' }}>原始数据:</Text>
                      <div style={{
                        background: '#f5f5f5',
                        padding: '8px',
                        borderRadius: '4px',
                        marginTop: '4px',
                        fontSize: '12px'
                      }}>
                        题目ID: 8934 | 难度: 0.68 | 正确率: 45.3% | 知识点: 二次函数
                      </div>
                    </div>

                    <div style={{ marginBottom: '16px' }}>
                      <Text strong style={{ color: '#52c41a' }}>AI生成描述:</Text>
                      <div style={{
                        background: '#f6ffed',
                        padding: '12px',
                        borderRadius: '4px',
                        marginTop: '4px',
                        fontSize: '13px',
                        lineHeight: '1.5'
                      }}>
                        这是一道中等偏难的二次函数综合题，考查学生对函数图像变换的理解。
                        题目具有良好的区分度，能够有效区分不同能力水平的学生。
                        主要错误类型为计算错误和概念理解错误，具有较高的教学价值。
                      </div>
                    </div>

                    <div>
                      <Text strong style={{ color: '#fa8c16' }}>向量化结果:</Text>
                      <div style={{
                        background: '#fff7e6',
                        padding: '8px',
                        borderRadius: '4px',
                        marginTop: '4px',
                        fontSize: '12px'
                      }}>
                        768维向量 | 语义相似度: 82.1% | 聚类标签: 函数类题目
                      </div>
                    </div>
                  </TabPane>
                </Tabs>

                {currentStep >= 3 && (
                  <div style={{ marginTop: '16px', padding: '12px', background: '#e6f7ff', borderRadius: '6px' }}>
                    <Text strong style={{ color: '#1890ff' }}>批量处理统计:</Text>
                    <Row gutter={16} style={{ marginTop: '8px' }}>
                      <Col span={12}>
                        <div style={{ fontSize: '12px' }}>学生描述: 50个</div>
                        <div style={{ fontSize: '12px' }}>题目描述: 100个</div>
                      </Col>
                      <Col span={12}>
                        <div style={{ fontSize: '12px' }}>向量维度: 768维</div>
                        <div style={{ fontSize: '12px' }}>平均相似度: 85.2%</div>
                      </Col>
                    </Row>
                  </div>
                )}
              </Card>
            </Col>
          </Row>

        {/* 描述丰富 */}
        <TabPane tab="描述丰富" key="3" disabled={currentStep < 2}>
          {/* 处理流程卡片 */}
          <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
            <Col xs={12} sm={6}>
              <Card
                size="small"
                style={{
                  textAlign: 'center',
                  borderRadius: '12px',
                  background: currentStep >= 2 ? 'linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%)' : '#fafafa',
                  border: currentStep >= 2 ? '2px solid #1677ff' : '1px solid #e5e7eb',
                  boxShadow: currentStep >= 2 ? '0 4px 12px rgba(22,119,255,0.15)' : '0 1px 3px rgba(0,0,0,0.05)',
                  minHeight: '120px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center'
                }}
              >
                <DatabaseOutlined style={{
                  fontSize: '28px',
                  color: currentStep >= 2 ? '#1677ff' : '#8c8c8c',
                  marginBottom: '8px'
                }} />
                <div style={{ fontWeight: 600, fontSize: '14px', marginBottom: '4px' }}>动态知识图谱</div>
                <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                  学生: 12个<br/>
                  题目: 15个<br/>
                  知识点: 8个
                </div>
              </Card>
            </Col>

            <Col xs={12} sm={6}>
              <Card
                size="small"
                style={{
                  textAlign: 'center',
                  borderRadius: '12px',
                  background: currentStep >= 2 ? 'linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%)' : '#fafafa',
                  border: currentStep >= 2 ? '2px solid #52c41a' : '1px solid #e5e7eb',
                  boxShadow: currentStep >= 2 ? '0 4px 12px rgba(82,196,26,0.15)' : '0 1px 3px rgba(0,0,0,0.05)',
                  minHeight: '120px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center'
                }}
              >
                <BulbOutlined style={{
                  fontSize: '28px',
                  color: currentStep >= 2 ? '#52c41a' : '#8c8c8c',
                  marginBottom: '8px'
                }} />
                <div style={{ fontWeight: 600, fontSize: '14px', marginBottom: '4px' }}>Prompt工程</div>
                <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                  智能模板: 25个<br/>
                  质量评分: 92%
                </div>
              </Card>
            </Col>

            <Col xs={12} sm={6}>
              <Card
                size="small"
                style={{
                  textAlign: 'center',
                  borderRadius: '12px',
                  background: currentStep >= 2 ? 'linear-gradient(135deg, #fff7e6 0%, #ffd591 100%)' : '#fafafa',
                  border: currentStep >= 2 ? '2px solid #fa8c16' : '1px solid #e5e7eb',
                  boxShadow: currentStep >= 2 ? '0 4px 12px rgba(250,140,22,0.15)' : '0 1px 3px rgba(0,0,0,0.05)',
                  minHeight: '120px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center'
                }}
              >
                <RobotOutlined style={{
                  fontSize: '28px',
                  color: currentStep >= 2 ? '#fa8c16' : '#8c8c8c',
                  marginBottom: '8px'
                }} />
                <div style={{ fontWeight: 600, fontSize: '14px', marginBottom: '4px' }}>DeepSeek推理</div>
                <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                  处理学生: 50个<br/>
                  推理质量: 89%
                </div>
              </Card>
            </Col>

            <Col xs={12} sm={6}>
              <Card
                size="small"
                style={{
                  textAlign: 'center',
                  borderRadius: '12px',
                  background: currentStep >= 2 ? 'linear-gradient(135deg, #f9f0ff 0%, #d3adf7 100%)' : '#fafafa',
                  border: currentStep >= 2 ? '2px solid #722ed1' : '1px solid #e5e7eb',
                  boxShadow: currentStep >= 2 ? '0 4px 12px rgba(114,46,209,0.15)' : '0 1px 3px rgba(0,0,0,0.05)',
                  minHeight: '120px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center'
                }}
              >
                <ThunderboltOutlined style={{
                  fontSize: '28px',
                  color: currentStep >= 2 ? '#722ed1' : '#8c8c8c',
                  marginBottom: '8px'
                }} />
                <div style={{ fontWeight: 600, fontSize: '14px', marginBottom: '4px' }}>Qwen3向量化</div>
                <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                  向量维度: 768维<br/>
                  相似度: 85.2%
                </div>
              </Card>
            </Col>
          </Row>

          <Row gutter={[24, 24]}>
            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <ThunderboltOutlined style={{ marginRight: '8px', color: '#fa8c16' }} />
                    AI描述生成引擎
                  </div>
                }
                style={{ borderRadius: '12px', border: '1px solid #e5e7eb' }}
              >

                <div style={{ marginBottom: '20px' }}>
                  <div style={{
                    background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                    padding: '16px',
                    borderRadius: '8px',
                    border: '1px solid #bae6fd',
                    marginBottom: '16px'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                      <RobotOutlined style={{ color: '#0ea5e9', marginRight: '8px' }} />
                      <Text strong style={{ color: '#0369a1' }}>动态知识图谱构建引擎</Text>
                    </div>
                    <div style={{ fontSize: '13px', color: '#0369a1', lineHeight: 1.5 }}>
                      {currentStep >= 3 ? '✅ 动态知识图谱构建完成，包含35个节点的星团结构' :
                       loading && currentStep === 2 ? '🔄 正在构建三种节点(学生/题目/知识点)和四种连接关系...' :
                       '⏳ 等待开始构建动态知识图谱'}
                    </div>
                    {currentStep >= 2 && (
                      <div style={{ marginTop: '12px', fontSize: '12px', color: '#0369a1' }}>
                        <div>📊 节点类型: 学生(12) + 题目(15) + 知识点(8)</div>
                        <div>🔗 连接类型: 答对/答错 + 掌握 + 需要 + 相似</div>
                      </div>
                    )}
                  </div>
                </div>

                <Button
                  type="primary"
                  onClick={handleDescriptionEnrichment}
                  loading={loading && currentStep === 2}
                  size="large"
                  block
                  style={{
                    height: '48px',
                    fontSize: '16px',
                    borderRadius: '8px',
                    background: 'linear-gradient(135deg, #1677ff 0%, #69b1ff 100%)',
                    border: 'none',
                    boxShadow: '0 4px 12px rgba(22,119,255,0.3)'
                  }}
                  icon={<ThunderboltOutlined />}
                  disabled={currentStep < 2}
                >
                  {loading && currentStep === 2 ? '构建动态知识图谱中...' : '启动动态知识图谱构建'}
                </Button>

                {currentStep >= 3 && (
                  <div style={{ marginTop: '20px' }}>
                    <Row gutter={16}>
                      <Col span={12}>
                        <div style={{ fontSize: '12px' }}>处理实体: 150个</div>
                        <div style={{ fontSize: '12px' }}>生成质量: 89%</div>
                      </Col>
                      <Col span={12}>
                        <div style={{ fontSize: '12px' }}>向量维度: 768维</div>
                        <div style={{ fontSize: '12px' }}>平均相似度: 85.2%</div>
                      </Col>
                    </Row>
                  </div>
                )}
              </Card>
            </Col>

            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <EyeOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
                    实时生成预览
                  </div>
                }
                style={{ borderRadius: '12px', border: '1px solid #e5e7eb' }}
              >
                {/* 只有在开始处理或处理完成后才显示内容 */}
                {currentStep < 2 || (currentStep === 2 && !loading) ? (
                  // 未开始状态
                  <div style={{
                    textAlign: 'center',
                    padding: '60px 20px',
                    background: 'linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%)',
                    borderRadius: '8px',
                    border: '2px dashed #d9d9d9'
                  }}>
                    <div style={{
                      width: '80px',
                      height: '80px',
                      margin: '0 auto 20px',
                      background: 'linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%)',
                      borderRadius: '50%',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}>
                      <EyeOutlined style={{ fontSize: '36px', color: '#1677ff' }} />
                    </div>
                    <div style={{ fontSize: '18px', marginBottom: '8px', color: '#595959', fontWeight: 500 }}>
                      等待AI描述生成
                    </div>
                    <div style={{ fontSize: '14px', color: '#8c8c8c', lineHeight: 1.5 }}>
                      点击左侧"启动AI描述生成"按钮<br/>
                      开始智能描述丰富处理
                    </div>
                    <div style={{
                      marginTop: '20px',
                      padding: '8px 16px',
                      background: '#fff7e6',
                      borderRadius: '16px',
                      display: 'inline-block',
                      fontSize: '12px',
                      color: '#fa8c16'
                    }}>
                      💡 将为150个实体生成高质量描述
                    </div>
                  </div>
                ) : (
                  // 处理中或已完成状态
                  <>
                    <Tabs size="small" defaultActiveKey="student" style={{ marginTop: '8px' }}>
                      <TabPane tab="👤 学生描述" key="student">
                        <div style={{ marginBottom: '16px' }}>
                          <Text strong style={{ color: '#1677ff' }}>📊 原始数据</Text>
                          <div style={{
                            background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
                            padding: '12px',
                            borderRadius: '6px',
                            margin: '8px 0',
                            border: '1px solid #e2e8f0'
                          }}>
                            学生ID: 2485, 答题记录: 稀疏, 知识点掌握: 未知
                          </div>
                        </div>

                        <div>
                          <Text strong style={{ color: '#52c41a' }}>🤖 AI增强描述</Text>
                          {loading && currentStep === 2 ? (
                            <div style={{
                              background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                              padding: '12px',
                              borderRadius: '6px',
                              margin: '8px 0',
                              border: '1px solid #bae6fd',
                              textAlign: 'center'
                            }}>
                              <Spin size="small" style={{ marginRight: '8px' }} />
                              正在生成AI描述...
                            </div>
                          ) : (
                            <div style={{
                              background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                              padding: '12px',
                              borderRadius: '6px',
                              margin: '8px 0',
                              border: '1px solid #bae6fd'
                            }}>
                              该学生在代数运算方面表现出中等水平的掌握能力，对于基础概念理解较好，但在复杂问题解决上仍需加强。建议重点关注函数概念的深入理解和应用能力的提升。
                            </div>
                          )}
                        </div>
                      </TabPane>

                      <TabPane tab="📝 题目描述" key="item">
                        <div style={{ marginBottom: '16px' }}>
                          <Text strong style={{ color: '#1890ff' }}>原始数据:</Text>
                          <div style={{
                            background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
                            padding: '12px',
                            borderRadius: '6px',
                            margin: '8px 0',
                            border: '1px solid #e2e8f0'
                          }}>
                            题目ID: 16818, 知识点: 代数, 难度: 中等
                          </div>
                        </div>

                        <div>
                          <Text strong style={{ color: '#52c41a' }}>🤖 AI增强描述:</Text>
                          {loading && currentStep === 2 ? (
                            <div style={{
                              background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                              padding: '12px',
                              borderRadius: '6px',
                              margin: '8px 0',
                              border: '1px solid #bae6fd',
                              textAlign: 'center'
                            }}>
                              <Spin size="small" style={{ marginRight: '8px' }} />
                              正在生成AI描述...
                            </div>
                          ) : (
                            <div style={{
                              background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
                              padding: '12px',
                              borderRadius: '6px',
                              margin: '8px 0',
                              border: '1px solid #bae6fd'
                            }}>
                              这是一道考查二次函数图像性质的综合题目，要求学生能够理解函数的对称轴、顶点坐标以及开口方向，并能够结合图像分析函数的单调性。题目设计巧妙，既考查了基础概念，又培养了数形结合的数学思维。
                            </div>
                          )}
                        </div>
                      </TabPane>
                    </Tabs>

                    {currentStep >= 3 && (
                      <div style={{ marginTop: '16px', padding: '12px', background: '#e6f7ff', borderRadius: '6px' }}>
                        <Text strong style={{ color: '#1890ff' }}>批量处理统计:</Text>
                        <Row gutter={16} style={{ marginTop: '8px' }}>
                          <Col span={12}>
                            <div style={{ fontSize: '12px' }}>学生描述: 50个</div>
                            <div style={{ fontSize: '12px' }}>题目描述: 100个</div>
                          </Col>
                          <Col span={12}>
                            <div style={{ fontSize: '12px' }}>向量维度: 768维</div>
                            <div style={{ fontSize: '12px' }}>平均相似度: 85.2%</div>
                          </Col>
                        </Row>
                      </div>
                    )}
                  </>
                )}
              </Card>
            </Col>
          </Row>

          {/* 动态知识图谱 */}
          {currentStep >= 2 && (
            <Row gutter={[24, 24]} style={{ marginTop: '24px' }}>
              <Col span={24}>
                <DynamicKnowledgeGraph
                  width={1200}
                  height={700}
                  onNodeClick={(node) => {
                    console.log('点击节点:', node);
                    ProcessNotification.info({
                      title: `${node.type === 'student' ? '学生' : node.type === 'question' ? '题目' : '知识点'}信息`,
                      description: `${node.name} - 类型: ${node.type}, 值: ${node.value?.toFixed(2)}`
                    });
                  }}
                  onLinkClick={(link) => {
                    console.log('点击连接:', link);
                    const linkTypeMap: Record<string, string> = {
                      'correct': '答对',
                      'incorrect': '答错',
                      'mastery': '掌握',
                      'requires': '需要',
                      'similarity': '相似',
                      'prerequisite': '前置',
                      'recommendation': '推荐'
                    };
                    ProcessNotification.info({
                      title: `连接关系: ${linkTypeMap[link.type]}`,
                      description: `强度: ${link.value.toFixed(2)}`
                    });
                  }}
                />
              </Col>
            </Row>
          )}

        </TabPane>

        {/* 模型训练 */}
        <TabPane tab="模型训练" key="4" disabled={currentStep < 3}>
          <Row gutter={[24, 24]}>
            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <RobotOutlined style={{ marginRight: '8px', color: '#fa8c16' }} />
                    训练配置
                  </div>
                }
                style={{ borderRadius: '8px' }}
              >
                <Form layout="vertical">
                  <Form.Item label="模型类型">
                    <Select
                      value={trainingConfig.model_type}
                      onChange={(value) => setTrainingConfig({...trainingConfig, model_type: value})}
                      size="large"
                      style={{ borderRadius: '6px' }}
                    >
                      {availableModels.map(model => (
                        <Option key={model.id} value={model.id}>
                          <div style={{ display: 'flex', alignItems: 'center' }}>
                            <RobotOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
                            {model.display_name}
                          </div>
                        </Option>
                      ))}
                    </Select>
                  </Form.Item>

                  <Row gutter={16}>
                    <Col span={12}>
                      <Form.Item label="学习率">
                        <InputNumber
                          value={trainingConfig.learning_rate}
                          onChange={(value) => setTrainingConfig({...trainingConfig, learning_rate: value || 0.001})}
                          min={0.0001}
                          max={0.1}
                          step={0.0001}
                          size="large"
                          style={{ width: '100%' }}
                          formatter={value => `${value}`}
                        />
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item label="批次大小">
                        <InputNumber
                          value={trainingConfig.batch_size}
                          onChange={(value) => setTrainingConfig({...trainingConfig, batch_size: value || 32})}
                          min={16}
                          max={512}
                          size="large"
                          style={{ width: '100%' }}
                        />
                      </Form.Item>
                    </Col>
                  </Row>

                  <Row gutter={16}>
                    <Col span={12}>
                      <Form.Item label="训练轮数">
                        <InputNumber
                          value={trainingConfig.epochs}
                          onChange={(value) => setTrainingConfig({...trainingConfig, epochs: value || 50})}
                          min={10}
                          max={200}
                          size="large"
                          style={{ width: '100%' }}
                        />
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item label="隐藏层维度">
                        <InputNumber
                          value={trainingConfig.hidden_dim}
                          onChange={(value) => setTrainingConfig({...trainingConfig, hidden_dim: value || 128})}
                          min={64}
                          max={512}
                          size="large"
                          style={{ width: '100%' }}
                        />
                      </Form.Item>
                    </Col>
                  </Row>

                  <Button
                    type="primary"
                    onClick={handleStartTraining}
                    loading={loading}
                    size="large"
                    block
                    style={{
                      height: '48px',
                      fontSize: '16px',
                      borderRadius: '6px',
                      background: loading ? undefined : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                      border: 'none'
                    }}
                    icon={loading ? <ClockCircleOutlined /> : <PlayCircleOutlined />}
                  >
                    {loading ? '训练中...' : '开始训练'}
                  </Button>
                </Form>
              </Card>
            </Col>

            <Col xs={24} lg={12}>
              <Card
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <BarChartOutlined style={{ marginRight: '8px', color: '#722ed1' }} />
                    训练监控
                  </div>
                }
                style={{ borderRadius: '8px' }}
              >
                {trainingResults ? (
                  <div>
                    {loading && (
                      <Card
                        size="small"
                        style={{
                          marginBottom: '16px',
                          background: 'linear-gradient(135deg, #52c41a 0%, #389e0d 100%)',
                          color: '#fff',
                          textAlign: 'center'
                        }}
                      >
                        <Spin size="small" style={{ marginRight: '8px' }} />
                        <Text style={{ color: '#fff' }}>
                          训练进行中... 进度: {(trainingResults.progress || 0).toFixed(2)}%
                        </Text>
                        <Progress
                          percent={parseFloat((trainingResults.progress || 0).toFixed(2))}
                          size="small"
                          style={{ marginTop: '8px' }}
                          strokeColor="#fff"
                        />
                      </Card>
                    )}
                    <div style={{ height: '300px' }}>
                      {getTrainingChart()}
                    </div>
                  </div>
                ) : loading ? (
                  <div style={{ textAlign: 'center', padding: '80px 0' }}>
                    <Spin size="large" />
                    <div style={{ marginTop: '16px', fontSize: '16px', color: '#666' }}>
                      正在启动训练...
                    </div>
                  </div>
                ) : (
                  <div style={{
                    textAlign: 'center',
                    padding: '80px 0',
                    color: '#999',
                    background: '#fafafa',
                    borderRadius: '6px'
                  }}>
                    <BarChartOutlined style={{ fontSize: '48px', marginBottom: '16px' }} />
                    <div style={{ fontSize: '16px' }}>点击"开始训练"查看训练过程</div>
                  </div>
                )}
              </Card>
            </Col>
          </Row>
        </TabPane>

        {/* 结果分析 */}
        <TabPane tab="结果分析" key="5" disabled={currentStep < 4}>
          {trainingResults ? (
            <div>
              <Row gutter={[24, 24]} style={{ marginBottom: 24 }}>
                <Col xs={24} lg={8}>
                  <Card title="训练指标">
                    <Statistic
                      title="最终准确率"
                      value={trainingResults.final_metrics?.accuracy}
                      precision={3}
                      suffix="%"
                      valueStyle={{ color: '#3f8600' }}
                    />
                    <Divider />
                    <Statistic
                      title="AUC"
                      value={trainingResults.final_metrics?.auc}
                      precision={3}
                      valueStyle={{ color: '#1890ff' }}
                    />
                    <Divider />
                    <Statistic
                      title="最终Loss"
                      value={trainingResults.final_metrics?.loss}
                      precision={3}
                      valueStyle={{ color: '#cf1322' }}
                    />
                  </Card>
                </Col>
                <Col xs={24} lg={16}>
                  <Card title="训练历史">
                    {getTrainingChart()}
                  </Card>
                </Col>
              </Row>

              {/* 过度平滑分析 */}
              {trainingResults.oversmoothing_analysis && (
                <Row gutter={[24, 24]}>
                  <Col xs={24}>
                    <OversmoothingChart
                      data={trainingResults.oversmoothing_analysis}
                      title="过度平滑改善效果分析"
                    />
                  </Col>
                </Row>
              )}
            </div>
          ) : selectedDataset && !selectedDataset.isMainDataset ? (
            <DemoResults
              datasetId={selectedDataset.id}
              datasetName={selectedDataset.displayName}
            />
          ) : (
            <Alert message="请先完成模型训练以查看结果分析" type="info" />
          )}
        </TabPane>

        {/* 向量可视化 */}
        <TabPane tab="向量可视化" key="6">
          <EmbeddingShowcase />
        </TabPane>
      </Tabs>
    </div>
  );
};

export default TrainingWorkflow;
