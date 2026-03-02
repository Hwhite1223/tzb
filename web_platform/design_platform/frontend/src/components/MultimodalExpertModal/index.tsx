import React, { useState, useEffect } from 'react';
import { Modal, Card, Row, Col, Typography, Button, Space, Image, Tag, Progress, Alert, Divider, message, Upload } from 'antd';
import { 
  EyeOutlined, 
  CameraOutlined, 
  FileImageOutlined, 
  BulbOutlined,
  PlayCircleOutlined,
  CheckCircleOutlined,
  LoadingOutlined,
  RobotOutlined,
  ArrowLeftOutlined,
  UploadOutlined
} from '@ant-design/icons';
import { analyzeExampleImage, analyzeImageWithMultimodal, convertImageToBase64, MultimodalAnalysisResponse } from '../../services/multimodalService';
import type { UploadProps } from 'antd';
import './index.css';

const { Title, Text, Paragraph } = Typography;

interface MultimodalExpertModalProps {
  visible: boolean;
  onClose: () => void;
}

const MultimodalExpertModal: React.FC<MultimodalExpertModalProps> = ({ visible, onClose }) => {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<MultimodalAnalysisResponse | null>(null);
  const [progress, setProgress] = useState(0);
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  // 智能解析和渲染函数
  const parseAnalysisData = (data: any) => {
    if (typeof data === 'string') {
      try {
        return JSON.parse(data);
      } catch (e) {
        console.warn('无法解析JSON数据:', e);
        return { raw_text: data };
      }
    }

    // 如果data是对象，检查是否需要进一步解析字段
    if (typeof data === 'object' && data !== null) {
      const result = { ...data };

      // 检查image_description字段是否包含JSON字符串
      if (typeof result.image_description === 'string' && result.image_description.includes('"image_description"')) {
        try {
          // 尝试从字符串中提取JSON
          const jsonMatch = result.image_description.match(/\{[\s\S]*\}/);
          if (jsonMatch) {
            const parsedJson = JSON.parse(jsonMatch[0]);
            // 合并解析出的数据
            Object.assign(result, parsedJson);
          }
        } catch (e) {
          console.warn('解析image_description中的JSON失败:', e);
        }
      }

      return result;
    }

    return data;
  };

  const renderContent = (content: any): string => {
    if (typeof content === 'string') {
      return content;
    }
    if (typeof content === 'object' && content !== null) {
      return JSON.stringify(content, null, 2);
    }
    return String(content || '');
  };



  // 示例图片路径
  const exampleImagePath = '/pictures/problem_exaple.png';

  const handleAnalyzeExample = async () => {
    setIsAnalyzing(true);
    setProgress(0);
    setAnalysisResult(null);

    try {
      // 模拟分析进度
      const progressSteps = [
        { step: 20, message: '正在连接多模态分析API...' },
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
      console.log('🔍 前端收到的分析结果:', result);
      console.log('🔍 result.data:', result.data);
      console.log('🔍 result.data类型:', typeof result.data);

      // 处理数据格式
      let processedResult = result;
      if (result.data) {
        const parsedData = parseAnalysisData(result.data);
        processedResult = {
          ...result,
          data: parsedData
        };
        console.log('🔍 解析后的数据:', parsedData);
      }

      setAnalysisResult(processedResult);

      if (result.success) {
        message.success('多模态智能体分析完成！');
      } else {
        message.warning('API调用失败，显示模拟数据');
      }
      
    } catch (error) {
      console.error('分析失败:', error);
      message.error('分析失败，请稍后重试');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleAnalyzeUploadedImage = async () => {
    if (!uploadedFile) {
      message.error('请先上传图片');
      return;
    }

    setIsAnalyzing(true);
    setProgress(0);
    setAnalysisResult(null);

    try {
      // 转换图片为base64
      const base64 = await convertImageToBase64(uploadedFile);
      
      // 模拟进度
      const progressSteps = [20, 40, 60, 80, 100];
      for (const step of progressSteps) {
        await new Promise(resolve => setTimeout(resolve, 600));
        setProgress(step);
      }

      // 调用API分析
      const result = await analyzeImageWithMultimodal({
        imageBase64: base64,
        problemText: "请分析这张图片中的教育内容，识别其中的知识点和技能要求。",
        analysisType: 'full'
      });

      console.log('🔍 自定义分析结果:', result);
      setAnalysisResult(result);

      if (result.success) {
        message.success('自定义图片分析完成！');
      } else {
        message.warning('API调用失败，显示模拟数据');
      }

    } catch (error) {
      console.error('分析失败:', error);
      message.error('分析失败，请稍后重试');
    } finally {
      setIsAnalyzing(false);
    }
  };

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
      
      setUploadedFile(file);
      return false; // 阻止自动上传
    },
    onRemove: () => {
      setUploadedImage(null);
      setUploadedFile(null);
    },
  };

  const resetModal = () => {
    setIsAnalyzing(false);
    setAnalysisResult(null);
    setProgress(0);
    setUploadedImage(null);
    setUploadedFile(null);
  };

  useEffect(() => {
    if (!visible) {
      resetModal();
    }
  }, [visible]);

  if (!visible) {
    return null;
  }

  return (
    <Modal
      title={
        <Space>
          <FileImageOutlined style={{ color: '#1890ff' }} />
          <span>多模态分析智能体</span>
          <Tag color="blue">多模态 AI</Tag>
        </Space>
      }
      open={visible}
      onCancel={onClose}
      footer={
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={onClose}>
            返回协同诊断
          </Button>
        </Space>
      }
      width={1200}
      destroyOnHidden
      className="multimodal-expert-modal"
      zIndex={1000}
      style={{ top: 20 }}
      styles={{
        body: {
          maxHeight: '75vh',
          overflowY: 'auto',
          padding: '20px'
        }
      }}
    >
      <div>
        <Row gutter={[24, 24]}>
        {/* 左侧：示例图片分析 */}
        <Col xs={24} lg={12}>
          <Card size="small" title="示例图片分析">
            <div style={{ textAlign: 'center', marginBottom: '16px' }}>
              <Image
                width="100%"
                height={250}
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
            


            <Button
              type="primary"
              icon={isAnalyzing ? <LoadingOutlined /> : <CameraOutlined />}
              onClick={handleAnalyzeExample}
              loading={isAnalyzing}
              block
              size="large"
            >
              {isAnalyzing ? 'AI分析中...' : '开始AI图像分析'}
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
                  多模态AI正在分析图像内容...
                </Text>
              </div>
            )}
          </Card>
        </Col>

        {/* 右侧：自定义图片上传 */}
        <Col xs={24} lg={12}>
          <Card size="small" title="自定义图片分析">
            <Upload.Dragger {...uploadProps} style={{ marginBottom: '16px' }}>
              <p className="ant-upload-drag-icon">
                <FileImageOutlined style={{ fontSize: '48px', color: '#1890ff' }} />
              </p>
              <p className="ant-upload-text">点击或拖拽图片到此区域上传</p>
              <p className="ant-upload-hint">
                支持 JPG、PNG、GIF 等格式，文件大小不超过10MB
              </p>
            </Upload.Dragger>

            {uploadedImage && (
              <div style={{ textAlign: 'center', marginBottom: '16px' }}>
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
                    onClick={handleAnalyzeUploadedImage}
                    loading={isAnalyzing}
                    disabled={isAnalyzing}
                  >
                    {isAnalyzing ? '分析中...' : '分析此图片'}
                  </Button>
                </div>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      {/* 分析结果展示 */}
      {analysisResult && (
        <Card
          title={
            <Space>
              <RobotOutlined style={{ color: '#52c41a' }} />
              <span>多模态AI分析结果</span>
              {analysisResult.success ? (
                <Tag color="success">API调用成功</Tag>
              ) : (
                <Tag color="warning">降级模拟数据</Tag>
              )}
            </Space>
          }
          style={{ marginTop: '24px' }}
        >
          {analysisResult.data && (() => {
            const parsedData = parseAnalysisData(analysisResult.data);
            console.log('🎨 解析后的数据:', parsedData);

            return (
              <div>
                <Alert
                  message={analysisResult.success ? "AI分析完成" : "API调用失败，显示模拟数据"}
                  type={analysisResult.success ? "success" : "warning"}
                  showIcon
                  icon={<CheckCircleOutlined />}
                  style={{ marginBottom: '16px' }}
                />

                {/* 主要内容：图像描述 */}
                {parsedData.image_description && (
                  <div style={{ marginBottom: '20px' }}>
                    <Text strong style={{ fontSize: '16px', color: '#1890ff' }}>📝 图像描述：</Text>
                    <div style={{
                      marginTop: '12px',
                      fontSize: '14px',
                      lineHeight: '1.6',
                      padding: '16px',
                      backgroundColor: '#f6f8fa',
                      borderRadius: '8px',
                      border: '1px solid #e1e4e8'
                    }}>
                      {(() => {
                        let description = parsedData.image_description;

                        // 如果包含JSON字符串，尝试提取纯文本描述
                        if (typeof description === 'string' && description.includes('"image_description"')) {
                          try {
                            const jsonMatch = description.match(/"image_description":\s*"([^"]+)"/);
                            if (jsonMatch && jsonMatch[1]) {
                              description = jsonMatch[1];
                            }
                          } catch (e) {
                            console.warn('提取描述文本失败:', e);
                          }
                        }

                        return typeof description === 'string' ? description : JSON.stringify(description, null, 2);
                      })()}
                    </div>
                  </div>
                )}

                {/* 主要内容：数学公式 */}
                {parsedData.latex_formulas && Array.isArray(parsedData.latex_formulas) && parsedData.latex_formulas.length > 0 && (
                  <div style={{ marginBottom: '20px' }}>
                    <Text strong style={{ fontSize: '16px', color: '#52c41a' }}>🧮 识别的数学公式：</Text>
                    <div style={{ marginTop: '12px' }}>
                      {parsedData.latex_formulas.map((formula: any, index: number) => (
                        <div key={index} style={{
                          marginBottom: '16px',
                          padding: '20px',
                          backgroundColor: '#f6ffed',
                          borderRadius: '12px',
                          border: '1px solid #b7eb8f',
                          boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
                        }}>
                          <div style={{ marginBottom: '12px' }}>
                            <Text style={{ fontSize: '13px', color: '#52c41a', fontWeight: 500 }}>
                              公式 {index + 1}
                            </Text>
                          </div>
                          <div style={{
                            fontSize: '16px',
                            fontFamily: 'KaTeX_Main, "Times New Roman", serif',
                            backgroundColor: '#fff',
                            padding: '12px 16px',
                            borderRadius: '6px',
                            border: '1px solid #d9d9d9',
                            textAlign: 'center',
                            marginBottom: '8px'
                          }}>
                            {typeof formula === 'string' ? formula : (formula.latex || formula.raw || renderContent(formula))}
                          </div>
                          {formula.raw && typeof formula === 'object' && formula.latex !== formula.raw && (
                            <div style={{
                              fontSize: '12px',
                              color: '#666',
                              backgroundColor: '#fafafa',
                              padding: '8px',
                              borderRadius: '4px',
                              fontFamily: 'monospace'
                            }}>
                              原始: {formula.raw}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 可选内容：其他分析结果 */}
                {(parsedData.key_elements || parsedData.identified_skills || parsedData.solution_guidance) && (
                  <>
                    <Divider style={{ margin: '24px 0' }} />
                    <div>
                      <Text strong style={{ fontSize: '16px', color: '#722ed1' }}>📋 其他分析结果：</Text>

                      {parsedData.key_elements && (
                        <div style={{ marginTop: '16px', marginBottom: '20px' }}>
                          <Text style={{ fontSize: '14px', fontWeight: 500, color: '#1890ff' }}>关键元素：</Text>
                          <div style={{
                            marginTop: '8px',
                            padding: '12px',
                            backgroundColor: '#f0f5ff',
                            borderRadius: '6px',
                            border: '1px solid #adc6ff'
                          }}>
                            {(() => {
                              // 处理key_elements数据
                              let elements = parsedData.key_elements;

                              if (Array.isArray(elements)) {
                                return elements.map((element: string, index: number) => {
                                  let cleanElement = element;

                                  // 清理JSON格式的字符串
                                  if (typeof element === 'string') {
                                    // 移除JSON键值对格式，只保留值
                                    cleanElement = element
                                      .replace(/^"[^"]*":\s*"/, '') // 移除 "key": "
                                      .replace(/",?$/, '')          // 移除结尾的 ",
                                      .replace(/^"/, '')            // 移除开头的 "
                                      .replace(/"$/, '')            // 移除结尾的 "
                                      .trim();

                                    // 如果仍然包含JSON结构，尝试进一步清理
                                    if (cleanElement.includes('":')) {
                                      const parts = cleanElement.split('":');
                                      if (parts.length > 1) {
                                        cleanElement = parts[1].replace(/^[\s"]+/, '').replace(/[",\s]+$/, '');
                                      }
                                    }
                                  }

                                  // 跳过空的或无效的元素
                                  if (!cleanElement || cleanElement.length < 3) {
                                    return null;
                                  }

                                  return (
                                    <div key={index} style={{ marginBottom: '8px', fontSize: '13px', color: '#333', lineHeight: '1.5' }}>
                                      • {cleanElement}
                                    </div>
                                  );
                                }).filter(Boolean);
                              } else {
                                return (
                                  <div style={{ fontSize: '13px', color: '#333' }}>
                                    {typeof elements === 'string' ? elements : JSON.stringify(elements, null, 2)}
                                  </div>
                                );
                              }
                            })()}
                          </div>
                        </div>
                      )}

                      {parsedData.identified_skills && (
                        <div style={{ marginBottom: '20px' }}>
                          <Text style={{ fontSize: '14px', fontWeight: 500, color: '#1890ff' }}>涉及技能点：</Text>
                          <div style={{ marginTop: '8px' }}>
                            {(() => {
                              let skills = parsedData.identified_skills;

                              if (Array.isArray(skills)) {
                                return skills.map((skill: string, index: number) => {
                                  let cleanSkill = skill;

                                  // 清理JSON格式
                                  if (typeof skill === 'string') {
                                    cleanSkill = skill
                                      .replace(/^"/, '')
                                      .replace(/"$/, '')
                                      .replace(/^"[^"]*":\s*"/, '')
                                      .replace(/",?$/, '')
                                      .trim();
                                  }

                                  if (!cleanSkill || cleanSkill.length < 2) {
                                    return null;
                                  }

                                  return (
                                    <Tag key={index} color="blue" style={{ margin: '4px', fontSize: '12px' }}>
                                      {cleanSkill}
                                    </Tag>
                                  );
                                }).filter(Boolean);
                              } else {
                                return (
                                  <div style={{
                                    fontSize: '13px',
                                    color: '#333',
                                    padding: '8px',
                                    backgroundColor: '#f0f5ff',
                                    borderRadius: '4px'
                                  }}>
                                    {typeof skills === 'string' ? skills : JSON.stringify(skills, null, 2)}
                                  </div>
                                );
                              }
                            })()}
                          </div>
                        </div>
                      )}

                      {parsedData.multimodal_role && (
                        <div style={{ marginBottom: '16px' }}>
                          <Text style={{ fontSize: '14px', fontWeight: 500, color: '#1890ff' }}>多模态角色：</Text>
                          <div style={{
                            marginTop: '8px',
                            padding: '12px',
                            backgroundColor: '#f0f5ff',
                            borderRadius: '6px',
                            border: '1px solid #adc6ff',
                            fontSize: '13px',
                            lineHeight: '1.6'
                          }}>
                            {(() => {
                              let role = parsedData.multimodal_role;

                              // 如果包含JSON格式，尝试提取纯文本
                              if (typeof role === 'string' && role.includes('"multimodal_role"')) {
                                try {
                                  const jsonMatch = role.match(/"multimodal_role":\s*"([^"]+)"/);
                                  if (jsonMatch && jsonMatch[1]) {
                                    role = jsonMatch[1];
                                  }
                                } catch (e) {
                                  console.warn('提取角色文本失败:', e);
                                }
                              }

                              return typeof role === 'string' ? role : JSON.stringify(role, null, 2);
                            })()}
                          </div>
                        </div>
                      )}

                      {parsedData.cognitive_difficulty && (
                        <div style={{ marginBottom: '16px' }}>
                          <Text style={{ fontSize: '14px', fontWeight: 500, color: '#1890ff' }}>认知难度：</Text>
                          <div style={{
                            marginTop: '8px',
                            padding: '12px',
                            backgroundColor: '#fff2e8',
                            borderRadius: '6px',
                            border: '1px solid #ffcc99',
                            fontSize: '13px',
                            lineHeight: '1.6'
                          }}>
                            {Array.isArray(parsedData.cognitive_difficulty) ? (
                              parsedData.cognitive_difficulty.map((item: string, index: number) => {
                                let cleanItem = item;

                                // 清理JSON格式
                                if (typeof item === 'string') {
                                  cleanItem = item
                                    .replace(/^"/, '')
                                    .replace(/"$/, '')
                                    .replace(/^"[^"]*":\s*"/, '')
                                    .replace(/",?$/, '')
                                    .trim();
                                }

                                return (
                                  <div key={index} style={{ marginBottom: '6px' }}>
                                    • {cleanItem}
                                  </div>
                                );
                              })
                            ) : (
                              <div>
                                {typeof parsedData.cognitive_difficulty === 'string'
                                  ? parsedData.cognitive_difficulty
                                  : JSON.stringify(parsedData.cognitive_difficulty, null, 2)}
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {parsedData.solution_guidance && (
                        <div style={{ marginBottom: '16px' }}>
                          <Text style={{ fontSize: '14px', fontWeight: 500, color: '#1890ff' }}>解题指导：</Text>
                          <div style={{
                            marginTop: '8px',
                            padding: '12px',
                            backgroundColor: '#f0f5ff',
                            borderRadius: '6px',
                            border: '1px solid #adc6ff',
                            fontSize: '13px',
                            lineHeight: '1.6'
                          }}>
                            {(() => {
                              let guidance = parsedData.solution_guidance;

                              // 如果包含JSON格式，尝试提取纯文本
                              if (typeof guidance === 'string' && guidance.includes('"solution_guidance"')) {
                                try {
                                  const jsonMatch = guidance.match(/"solution_guidance":\s*"([^"]+)"/);
                                  if (jsonMatch && jsonMatch[1]) {
                                    guidance = jsonMatch[1];
                                  }
                                } catch (e) {
                                  console.warn('提取指导文本失败:', e);
                                }
                              }

                              return typeof guidance === 'string' ? guidance : JSON.stringify(guidance, null, 2);
                            })()}
                          </div>
                        </div>
                      )}
                    </div>
                  </>
                )}
              </div>
            );
          })()}
        </Card>
      )}
      </div>
    </Modal>
  );
};

export default MultimodalExpertModal;
