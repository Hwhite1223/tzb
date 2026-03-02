import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Typography, Button, Space, Image, Modal, Tag, Progress, Alert, Divider, message } from 'antd';
import {
  EyeOutlined,
  CameraOutlined,
  FileImageOutlined,
  BulbOutlined,
  PlayCircleOutlined,
  CheckCircleOutlined,
  LoadingOutlined,
  RobotOutlined
} from '@ant-design/icons';
import { analyzeExampleImage } from '../../services/multimodalService';
import './index.css';

const { Title, Text, Paragraph } = Typography;

interface MultimodalExpertDemoProps {
  onAnalyze?: (imageUrl: string) => void;
}

const MultimodalExpertDemo: React.FC<MultimodalExpertDemoProps> = ({ onAnalyze }) => {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [showModal, setShowModal] = useState(false);
  const [progress, setProgress] = useState(0);

  // 示例图片路径
  const exampleImagePath = '/pictures/problem_exaple.png';

  const handleAnalyzeDemo = async () => {
    setIsAnalyzing(true);
    setProgress(0);
    setAnalysisResult(null);

    try {
      // 模拟分析进度
      const progressSteps = [
        { step: 20, message: '正在连接硅基流动API...' },
        { step: 40, message: '上传图像到多模态模型...' },
        { step: 60, message: 'AI正在识别图像内容...' },
        { step: 80, message: '分析知识技能点...' },
        { step: 100, message: '生成分析报告...' }
      ];

      for (const { step, message: stepMessage } of progressSteps) {
        await new Promise(resolve => setTimeout(resolve, 800));
        setProgress(step);
        console.log(stepMessage);
      }

      // 调用真实的API
      const result = await analyzeExampleImage();
      setAnalysisResult(result.data);

      if (result.success) {
        message.success('硅基流动AI分析完成！');
      } else {
        message.warning('API调用失败，显示模拟数据');
      }

      if (onAnalyze) {
        onAnalyze(exampleImagePath);
      }

    } catch (error) {
      console.error('分析失败:', error);
      message.error('分析失败，请稍后重试');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="multimodal-expert-demo">
      <Card 
        title={
          <Space>
            <FileImageOutlined style={{ color: '#1890ff' }} />
            <span>多模态分析智能体演示</span>
          </Space>
        }
        extra={
          <Tag color="blue" icon={<BulbOutlined />}>
            AI图像识别
          </Tag>
        }
      >
        <Row gutter={[24, 24]}>
          {/* 左侧：示例图片展示 */}
          <Col xs={24} lg={12}>
            <Card size="small" title="示例题目图片">
              <div style={{ textAlign: 'center', marginBottom: '16px' }}>
                <Image
                  width="100%"
                  height={300}
                  src={exampleImagePath}
                  alt="示例题目图片"
                  style={{ 
                    border: '2px solid #f0f0f0',
                    borderRadius: '8px',
                    objectFit: 'contain'
                  }}
                  preview={{
                    mask: (
                      <div>
                        <EyeOutlined />
                        <div style={{ marginTop: 8 }}>查看大图</div>
                      </div>
                    ),
                  }}
                />
              </div>
              
              <Alert
                message="智能体系统架构图"
                description="此图展示了EduBrain平台中四个核心智能体的分工与协作关系，是多模态智能体识别的典型示例。"
                type="info"
                showIcon
                style={{ marginBottom: '16px' }}
              />

              <Button
                type="primary"
                icon={isAnalyzing ? <LoadingOutlined /> : <CameraOutlined />}
                onClick={handleAnalyzeDemo}
                loading={isAnalyzing}
                block
                size="large"
              >
                {isAnalyzing ? '硅基流动AI分析中...' : '开始AI图像分析'}
              </Button>

              {isAnalyzing && (
                <div style={{ marginTop: '16px' }}>
                  <Progress 
                    percent={progress} 
                    status="active"
                    strokeColor={{
                      '0%': '#108ee9',
                      '100%': '#87d068',
                    }}
                  />
                  <Text type="secondary" style={{ fontSize: '12px' }}>
                    硅基流动多模态AI正在分析图像内容...
                  </Text>
                </div>
              )}
            </Card>
          </Col>

          {/* 右侧：分析结果展示 */}
          <Col xs={24} lg={12}>
            <Card 
              size="small" 
              title={
                <Space>
                  <RobotOutlined style={{ color: '#52c41a' }} />
                  <span>分析结果</span>
                </Space>
              }
            >
              {!analysisResult && !isAnalyzing && (
                <div style={{ textAlign: 'center', padding: '40px 20px', color: '#999' }}>
                  <FileImageOutlined style={{ fontSize: '48px', marginBottom: '16px' }} />
                  <div>点击左侧按钮开始分析</div>
                </div>
              )}

              {isAnalyzing && (
                <div style={{ textAlign: 'center', padding: '40px 20px' }}>
                  <LoadingOutlined style={{ fontSize: '48px', color: '#1890ff', marginBottom: '16px' }} />
                  <div>多模态智能体正在工作中...</div>
                </div>
              )}

              {analysisResult && (
                <div>
                  <Alert
                    message="分析完成"
                    type="success"
                    showIcon
                    icon={<CheckCircleOutlined />}
                    style={{ marginBottom: '16px' }}
                  />

                  <div style={{ marginBottom: '16px' }}>
                    <Text strong>图像描述：</Text>
                    <Paragraph style={{ marginTop: '8px', fontSize: '13px' }}>
                      {analysisResult.image_description}
                    </Paragraph>
                  </div>

                  <Divider />

                  <div style={{ marginBottom: '16px' }}>
                    <Text strong>识别的关键元素：</Text>
                    <div style={{ marginTop: '8px' }}>
                      {analysisResult.key_elements.map((element: string, index: number) => (
                        <div key={index} style={{ marginBottom: '4px', fontSize: '12px' }}>
                          • {element}
                        </div>
                      ))}
                    </div>
                  </div>

                  <Divider />

                  <div style={{ marginBottom: '16px' }}>
                    <Text strong>涉及技能点：</Text>
                    <div style={{ marginTop: '8px' }}>
                      {analysisResult.identified_skills.map((skill: string, index: number) => (
                        <Tag key={index} color="blue" style={{ margin: '2px' }}>
                          {skill}
                        </Tag>
                      ))}
                    </div>
                  </div>

                  <Divider />

                  <div>
                    <Text strong>多模态作用：</Text>
                    <Paragraph style={{ marginTop: '8px', fontSize: '13px' }}>
                      {analysisResult.multimodal_role}
                    </Paragraph>
                  </div>
                </div>
              )}
            </Card>
          </Col>
        </Row>

        {/* 智能体能力说明 */}
        <Card
          size="small"
          title="多模态智能体核心能力"
          style={{ marginTop: '24px' }}
        >
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px' }}>
                <EyeOutlined style={{ fontSize: '32px', color: '#1890ff', marginBottom: '8px' }} />
                <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>图像识别</div>
                <div style={{ fontSize: '12px', color: '#666' }}>准确识别图片中的文字、公式、图形等元素</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px' }}>
                <BulbOutlined style={{ fontSize: '32px', color: '#52c41a', marginBottom: '8px' }} />
                <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>智能分析</div>
                <div style={{ fontSize: '12px', color: '#666' }}>深度理解图像内容与题目的关联关系</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px' }}>
                <FileImageOutlined style={{ fontSize: '32px', color: '#fa8c16', marginBottom: '8px' }} />
                <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>多模态融合</div>
                <div style={{ fontSize: '12px', color: '#666' }}>结合文本和图像信息进行综合分析</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px' }}>
                <CheckCircleOutlined style={{ fontSize: '32px', color: '#722ed1', marginBottom: '8px' }} />
                <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>知识提取</div>
                <div style={{ fontSize: '12px', color: '#666' }}>自动提取涉及的知识点和技能要求</div>
              </div>
            </Col>
          </Row>
        </Card>
      </Card>
    </div>
  );
};

export default MultimodalExpertDemo;
