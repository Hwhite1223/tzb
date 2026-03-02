import React, { useState, useEffect } from 'react';
import { Card, Progress, Tag, Typography, Space, Avatar, Spin, Button } from 'antd';
import {
  DatabaseOutlined, ExperimentOutlined, AimOutlined,
  ThunderboltOutlined, CheckCircleOutlined, LoadingOutlined,
  RobotOutlined, FireOutlined, StarOutlined,
  NodeIndexOutlined, BookOutlined, FileImageOutlined, UserOutlined,
  DownOutlined, UpOutlined
} from '@ant-design/icons';
import './index.css';

const { Text, Title } = Typography;

interface SubAgent {
  name: string;
  description: string;
  status: 'waiting' | 'running' | 'completed' | 'error';
  progress: number;
  startTime?: string;
  endTime?: string;
  result?: any;
}

interface AgentStatus {
  name: string;
  status: 'waiting' | 'running' | 'completed' | 'error';
  progress: number;
  startTime?: string;
  endTime?: string;
  tools: string[];
  result?: any;
  subAgents?: SubAgent[];
  expanded?: boolean;
}

interface MultiAgentShowcaseProps {
  agents: AgentStatus[];
  currentStep: number;
  isRunning: boolean;
  onToggleExpansion?: (agentIndex: number) => void;
  onMultimodalDemo?: () => void;
}

const MultiAgentShowcase: React.FC<MultiAgentShowcaseProps> = ({
  agents,
  currentStep,
  isRunning,
  onToggleExpansion,
  onMultimodalDemo
}) => {
  const [animationStep, setAnimationStep] = useState(0);

  useEffect(() => {
    if (isRunning) {
      const interval = setInterval(() => {
        setAnimationStep(prev => (prev + 1) % 4);
      }, 800);
      return () => clearInterval(interval);
    }
  }, [isRunning]);

  const getAgentIcon = (agentName: string, status: string) => {
    const iconStyle = {
      fontSize: '24px',
      color: '#ffffff'
    };

    switch (agentName) {
      case '教育分析智能体组': return <DatabaseOutlined style={iconStyle} />;
      case '认知诊断分析师': return <ExperimentOutlined style={iconStyle} />;
      case '学习路径规划师': return <AimOutlined style={iconStyle} />;
      default: return <RobotOutlined style={iconStyle} />;
    }
  };

  const getSubAgentIcon = (subAgentName: string) => {
    const iconStyle = {
      fontSize: '16px',
      color: '#6b7280'
    };

    switch (subAgentName) {
      case '知识图谱结构分析智能体': return <NodeIndexOutlined style={iconStyle} />;
      case '教育学内容分析智能体': return <BookOutlined style={iconStyle} />;
      case '多模态分析智能体': return <FileImageOutlined style={iconStyle} />;
      case '学生行为模式分析智能体': return <UserOutlined style={iconStyle} />;
      default: return <RobotOutlined style={iconStyle} />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return '#3b82f6';
      case 'completed': return '#10b981';
      case 'error': return '#ef4444';
      default: return '#9ca3af';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'waiting': return '等待中';
      case 'running': return '执行中';
      case 'completed': return '已完成';
      case 'error': return '错误';
      default: return '未知';
    }
  };

  return (
    <div className="multiagent-showcase">
      <div className="agents-container">
        {agents.map((agent, index) => (
          <div key={index} className="agent-wrapper">
            {/* 智能体卡片 */}
            <Card
              className={`agent-card ${agent.status} ${currentStep === index ? 'active' : ''}`}
            >
              {/* 智能体头部 */}
              <div className="agent-header">
                <div className="agent-avatar">
                  <div
                    style={{
                      width: 56,
                      height: 56,
                      borderRadius: '50%',
                      background: getStatusColor(agent.status),
                      border: `2px solid ${getStatusColor(agent.status)}20`,
                      boxShadow: `0 2px 8px ${getStatusColor(agent.status)}20`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff'
                    }}
                  >
                    {getAgentIcon(agent.name, agent.status)}
                  </div>
                  {agent.status === 'running' && (
                    <div className="pulse-ring"></div>
                  )}
                </div>
                
                <div className="agent-info">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Title level={4} style={{ margin: 0, fontSize: '15px', color: '#1f2937', fontWeight: 600 }}>
                      {agent.name}
                    </Title>
                    {agent.subAgents && onToggleExpansion && (
                      <div
                        onClick={() => onToggleExpansion(index)}
                        style={{
                          cursor: 'pointer',
                          padding: '2px 4px',
                          borderRadius: '4px',
                          backgroundColor: '#f3f4f6',
                          display: 'flex',
                          alignItems: 'center',
                          transition: 'all 0.2s'
                        }}
                      >
                        {agent.expanded ? <UpOutlined style={{ fontSize: '12px' }} /> : <DownOutlined style={{ fontSize: '12px' }} />}
                      </div>
                    )}
                  </div>
                  <Tag
                    color={getStatusColor(agent.status)}
                    style={{
                      marginTop: '6px',
                      borderRadius: '4px',
                      fontSize: '12px',
                      fontWeight: 500
                    }}
                  >
                    {getStatusText(agent.status)}
                  </Tag>
                </div>

                {agent.status === 'running' && (
                  <div className="status-indicator">
                    <Spin
                      indicator={<LoadingOutlined style={{ fontSize: 20, color: '#3b82f6' }} />}
                    />
                  </div>
                )}

                {agent.status === 'completed' && (
                  <div className="status-indicator">
                    <CheckCircleOutlined style={{ fontSize: 20, color: '#10b981' }} />
                  </div>
                )}
              </div>

              {/* 进度条 */}
              {agent.status === 'running' && (
                <div className="progress-section">
                  <Progress
                    percent={agent.progress}
                    strokeColor={{
                      '0%': '#3b82f6',
                      '100%': '#10b981',
                    }}
                    trailColor="#e5e7eb"
                    strokeWidth={6}
                    showInfo={false}
                  />
                  <Text style={{ fontSize: '12px', color: '#6b7280', fontWeight: 500 }}>
                    进度: {agent.progress}%
                  </Text>
                </div>
              )}

              {/* 工具列表 */}
              <div className="tools-section">
                <Text strong style={{ fontSize: '12px', color: '#666' }}>
                  核心工具:
                </Text>
                <div className="tools-list">
                  {agent.tools.map((tool, toolIndex) => (
                    <Tag
                      key={toolIndex}
                      color={agent.status === 'completed' ? 'green' :
                             agent.status === 'running' ? 'blue' : 'default'}
                      style={{
                        margin: '2px',
                        fontSize: '10px',
                        opacity: agent.status === 'running' &&
                                toolIndex <= Math.floor((agent.progress / 100) * agent.tools.length) ? 1 : 0.6
                      }}
                    >
                      {tool}
                    </Tag>
                  ))}
                </div>
              </div>

              {/* 时间信息 */}
              {(agent.startTime || agent.endTime) && (
                <div className="time-info">
                  <Text style={{ fontSize: '11px', color: '#999' }}>
                    {agent.status === 'completed' ?
                      `${agent.startTime} - ${agent.endTime}` :
                      `开始: ${agent.startTime}`
                    }
                  </Text>
                </div>
              )}

              {/* 子智能体展示区域 */}
              {agent.subAgents && agent.expanded && (
                <div className="sub-agents-section" style={{ marginTop: '16px', paddingTop: '16px', borderTop: '1px solid #e5e7eb' }}>
                  <Text strong style={{ fontSize: '12px', color: '#666', marginBottom: '12px', display: 'block' }}>
                    智能体组成员:
                  </Text>
                  <div className="sub-agents-grid" style={{ display: 'grid', gap: '8px' }}>
                    {agent.subAgents.map((subAgent, subIndex) => (
                      <div
                        key={subIndex}
                        className="sub-agent-card"
                        style={{
                          padding: '8px 12px',
                          border: `1px solid ${getStatusColor(subAgent.status)}40`,
                          borderRadius: '6px',
                          backgroundColor: subAgent.status === 'running' ? '#f0f9ff' : '#fafafa',
                          transition: 'all 0.2s'
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', marginBottom: '4px' }}>
                          {getSubAgentIcon(subAgent.name)}
                          <Text strong style={{ marginLeft: '6px', fontSize: '12px', color: '#374151' }}>
                            {subAgent.name}
                          </Text>
                          <Tag
                            color={getStatusColor(subAgent.status)}
                            style={{ marginLeft: 'auto', fontSize: '10px', padding: '0 4px', height: '18px', lineHeight: '16px' }}
                          >
                            {getStatusText(subAgent.status)}
                          </Tag>
                        </div>
                        <Text style={{ fontSize: '11px', color: '#6b7280', display: 'block', marginBottom: '6px' }}>
                          {subAgent.description}
                        </Text>

                        {/* 为多模态分析智能体添加演示按钮 */}
                        {subAgent.name === '多模态分析智能体' && onMultimodalDemo && (
                          <div style={{ marginBottom: '8px' }}>
                            <Button
                              type="primary"
                              size="small"
                              icon={<FileImageOutlined />}
                              onClick={onMultimodalDemo}
                              style={{
                                fontSize: '10px',
                                height: '24px',
                                padding: '0 8px',
                                background: 'linear-gradient(135deg, #1890ff 0%, #096dd9 100%)',
                                border: 'none',
                                borderRadius: '4px'
                              }}
                            >
                              AI演示
                            </Button>
                          </div>
                        )}

                        {subAgent.status !== 'waiting' && (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <Progress
                              percent={subAgent.progress}
                              size="small"
                              strokeColor={getStatusColor(subAgent.status)}
                              trailColor="#e5e7eb"
                              showInfo={false}
                              style={{ flex: 1 }}
                            />
                            {subAgent.startTime && (
                              <Text style={{ fontSize: '10px', color: '#9ca3af' }}>
                                {subAgent.startTime}
                                {subAgent.endTime && ` - ${subAgent.endTime}`}
                              </Text>
                            )}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </Card>

            {/* 连接线 */}
            {index < agents.length - 1 && (
              <div className={`connection-line ${
                agents[index].status === 'completed' ? 'completed' : 
                agents[index].status === 'running' ? 'active' : 'inactive'
              }`}>
                <div className="arrow">
                  <ThunderboltOutlined />
                </div>
                {agents[index].status === 'running' && (
                  <div className="data-flow">
                    <div className="flow-particle"></div>
                    <div className="flow-particle delay-1"></div>
                    <div className="flow-particle delay-2"></div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* 协同状态指示器 */}
      <div className="collaboration-status">
        <div className="status-header">
          <Text strong style={{ color: '#1f2937', fontSize: '14px' }}>多智能体协同状态</Text>
        </div>

        <div className="status-metrics">
          <div className="metric">
            <Text style={{ color: '#4b5563', fontSize: '13px' }}>协同效率: {isRunning ? '实时计算中...' : '95%'}</Text>
          </div>
          <div className="metric">
            <Text style={{ color: '#4b5563', fontSize: '13px' }}>数据流转: {isRunning ? '活跃' : '完成'}</Text>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MultiAgentShowcase;
