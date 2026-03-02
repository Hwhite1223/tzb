import React, { useState } from 'react';
import { Card, Row, Col, Typography, Button, Space, Upload, message, Alert, Divider } from 'antd';
import {
  UploadOutlined,
  FileImageOutlined,
  BulbOutlined,
  ExperimentOutlined,
  RobotOutlined
} from '@ant-design/icons';
import MultimodalExpertDemo from '../../components/MultimodalExpertDemo';
import type { UploadProps } from 'antd';

const { Title, Paragraph, Text } = Typography;

const MultimodalExpertPage: React.FC = () => {
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);

  const uploadProps: UploadProps = {
    name: 'file',
    multiple: false,
    accept: 'image/*',
    beforeUpload: (file) => {
      const isImage = file.type.startsWith('image/');
      if (!isImage) {
        message.error('只能上传图片文件！');
        return false;
      }
      
      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        message.error('图片大小不能超过10MB！');
        return false;
      }

      // 创建预览URL
      const reader = new FileReader();
      reader.onload = (e) => {
        setUploadedImage(e.target?.result as string);
      };
      reader.readAsDataURL(file);
      
      return false; // 阻止自动上传
    },
    onRemove: () => {
      setUploadedImage(null);
    },
  };

  return (
    <div style={{ padding: '24px', background: '#f5f5f5', minHeight: '100vh' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '24px', textAlign: 'center' }}>
        <Title level={2} style={{ margin: 0, color: '#1f2937' }}>
          <FileImageOutlined style={{ marginRight: '12px', color: '#1890ff' }} />
          多模态分析智能体
        </Title>
        <Paragraph style={{ fontSize: '16px', color: '#6b7280', marginTop: '8px' }}>
          基于先进的AI技术，智能识别和分析教育题目中的图像内容
        </Paragraph>
      </div>

      {/* 功能介绍 */}
      <Card style={{ marginBottom: '24px' }}>
        <Alert
          message="多模态智能体核心功能"
          description={
            <div>
              <p>• <strong>图像识别</strong>：准确识别题目图片中的文字、数学公式、几何图形等元素</p>
              <p>• <strong>内容理解</strong>：深度分析图像与题目文本的关联关系，提取关键信息</p>
              <p>• <strong>知识提取</strong>：自动识别涉及的知识技能点，为认知诊断提供支持</p>
              <p>• <strong>多模态融合</strong>：结合视觉和文本信息，提供全面的题目理解</p>
            </div>
          }
          type="info"
          showIcon
          icon={<BulbOutlined />}
        />
      </Card>

      <Row gutter={[24, 24]}>
        {/* 左侧：演示区域 */}
        <Col xs={24} lg={16}>
          <MultimodalExpertDemo 
            onAnalyze={(imageUrl) => {
              console.log('分析图像:', imageUrl);
              message.success('多模态智能体分析完成！');
            }}
          />
        </Col>

        {/* 右侧：功能说明和上传区域 */}
        <Col xs={24} lg={8}>
          {/* 自定义图片上传 */}
          <Card 
            title={
              <Space>
                <UploadOutlined />
                <span>上传自定义图片</span>
              </Space>
            }
            style={{ marginBottom: '24px' }}
          >
            <Upload.Dragger {...uploadProps}>
              <p className="ant-upload-drag-icon">
                <FileImageOutlined style={{ fontSize: '48px', color: '#1890ff' }} />
              </p>
              <p className="ant-upload-text">点击或拖拽图片到此区域上传</p>
              <p className="ant-upload-hint">
                支持 JPG、PNG、GIF 等格式，文件大小不超过10MB
              </p>
            </Upload.Dragger>

            {uploadedImage && (
              <div style={{ marginTop: '16px', textAlign: 'center' }}>
                <img 
                  src={uploadedImage} 
                  alt="上传的图片" 
                  style={{ 
                    maxWidth: '100%', 
                    maxHeight: '200px',
                    border: '1px solid #d9d9d9',
                    borderRadius: '6px'
                  }} 
                />
                <div style={{ marginTop: '12px' }}>
                  <Button 
                    type="primary" 
                    icon={<BulbOutlined />}
                    onClick={() => {
                      message.info('自定义图片分析功能开发中...');
                    }}
                  >
                    分析此图片
                  </Button>
                </div>
              </div>
            )}
          </Card>

          {/* 技术特点 */}
          <Card title="技术特点" size="small">
            <div style={{ marginBottom: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <RobotOutlined style={{ color: '#52c41a', marginRight: '8px' }} />
                <Text strong>深度学习模型</Text>
              </div>
              <Text type="secondary" style={{ fontSize: '12px' }}>
                基于最新的视觉-语言多模态模型，具备强大的图像理解能力
              </Text>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <ExperimentOutlined style={{ color: '#1890ff', marginRight: '8px' }} />
                <Text strong>教育场景优化</Text>
              </div>
              <Text type="secondary" style={{ fontSize: '12px' }}>
                专门针对教育题目进行优化，能准确识别数学公式、图表等学科元素
              </Text>
            </div>

            <div>
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <BulbOutlined style={{ color: '#722ed1', marginRight: '8px' }} />
                <Text strong>智能分析</Text>
              </div>
              <Text type="secondary" style={{ fontSize: '12px' }}>
                不仅识别图像内容，还能分析其在解题过程中的作用和重要性
              </Text>
            </div>
          </Card>

          {/* 应用场景 */}
          <Card title="应用场景" size="small" style={{ marginTop: '16px' }}>
            <div style={{ marginBottom: '12px' }}>
              <Text strong style={{ color: '#1890ff' }}>• 数学题目</Text>
              <div style={{ fontSize: '12px', color: '#666', marginLeft: '12px' }}>
                几何图形、函数图像、统计图表等
              </div>
            </div>
            
            <div style={{ marginBottom: '12px' }}>
              <Text strong style={{ color: '#52c41a' }}>• 物理题目</Text>
              <div style={{ fontSize: '12px', color: '#666', marginLeft: '12px' }}>
                电路图、力学图、光学图等
              </div>
            </div>
            
            <div style={{ marginBottom: '12px' }}>
              <Text strong style={{ color: '#fa8c16' }}>• 化学题目</Text>
              <div style={{ fontSize: '12px', color: '#666', marginLeft: '12px' }}>
                分子结构、化学方程式、实验装置图等
              </div>
            </div>
            
            <div>
              <Text strong style={{ color: '#722ed1' }}>• 其他学科</Text>
              <div style={{ fontSize: '12px', color: '#666', marginLeft: '12px' }}>
                地理图表、生物图谱、历史图片等
              </div>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default MultimodalExpertPage;
