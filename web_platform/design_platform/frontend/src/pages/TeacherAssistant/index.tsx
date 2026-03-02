import React, { useState, useRef, useEffect, useCallback } from 'react';
import { 
  Input, 
  Space, 
  Typography, 
  Avatar,
  Spin,
  Tag,
  Button
} from 'antd';
import { 
  SendOutlined, 
  RobotOutlined, 
  UserOutlined,
  QuestionCircleOutlined,
  BookOutlined,
  BarChartOutlined,
  BulbOutlined,
  AudioOutlined,
  FileTextOutlined,
  TeamOutlined
} from '@ant-design/icons';
import { siliconFlowService } from '../../services/siliconFlowService';
import { colors } from '../../theme/tokens';
// @ts-ignore
import ReactMarkdown from 'react-markdown';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;

// 添加CSS动画样式
const animations = `
  @keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.5; }
    100% { opacity: 1; }
  }

  @keyframes bounce {
    0%, 80%, 100% {
      transform: scale(0);
    }
    40% {
      transform: scale(1);
    }
  }
`;

// 将样式注入到页面
if (typeof document !== 'undefined') {
  const style = document.createElement('style');
  style.textContent = animations;
  document.head.appendChild(style);
}

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  isLoading?: boolean;
  toolCallStatus?: string;
}

// Context Engine - 压缩对话上下文
const compressConversationContext = (messages: Message[]) => {
  if (messages.length === 0) return [];

  // 提取关键信息
  const keyEntities = new Set<string>();
  const keyTopics = new Set<string>();

  // 分析消息中的关键实体和主题
  messages.forEach(msg => {
    const content = msg.content.toLowerCase();

    // 提取学生ID/姓名
    const studentMatches = content.match(/学生\s*(\d+|[a-zA-Z\u4e00-\u9fa5]+)/g);
    if (studentMatches) {
      studentMatches.forEach(match => keyEntities.add(match));
    }

    // 提取班级信息
    const classMatches = content.match(/(\d+年级\d+班|班级)/g);
    if (classMatches) {
      classMatches.forEach(match => keyEntities.add(match));
    }

    // 提取学科信息
    const subjectMatches = content.match(/(数学|语文|英语|物理|化学|生物|历史|地理|政治|三角函数|代数|几何)/g);
    if (subjectMatches) {
      subjectMatches.forEach(match => keyTopics.add(match));
    }

    // 提取任务类型
    const taskMatches = content.match(/(认知诊断|学习路径|教学方案|数据分析|学习动机)/g);
    if (taskMatches) {
      taskMatches.forEach(match => keyTopics.add(match));
    }
  });

  // 构建压缩的上下文
  const contextSummary = [];

  if (keyEntities.size > 0) {
    contextSummary.push(`当前讨论对象：${Array.from(keyEntities).join('、')}`);
  }

  if (keyTopics.size > 0) {
    contextSummary.push(`讨论主题：${Array.from(keyTopics).join('、')}`);
  }

  // 保留最近的2-3轮完整对话
  const recentMessages = messages.slice(-4).map(msg => ({
    role: msg.type === 'user' ? 'user' as const : 'assistant' as const,
    content: msg.content
  }));

  // 如果有上下文摘要，添加到开头
  if (contextSummary.length > 0) {
    return [
      {
        role: 'system' as const,
        content: `上下文信息：${contextSummary.join('；')}`
      },
      ...recentMessages
    ];
  }

  return recentMessages;
};

const TeacherAssistantPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'assistant',
      content: '您好！我是您的教师助手，专门为您提供教学支持和学生管理服务。我可以帮助您：\n\n• 生成学生认知诊断报告\n• 推荐个性化学习路径\n• 分析学生学习数据\n• 协助教学内容设计\n\n请告诉我您需要什么帮助？',
      timestamp: new Date()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [typingDots, setTypingDots] = useState('');
  const [toolCallStatus, setToolCallStatus] = useState<string>('');
  const chatContainerRef = useRef<HTMLDivElement>(null);

  // 滚动到底部
  const scrollToBottom = useCallback(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // 打字动画效果
  useEffect(() => {
    if (isLoading) {
      const interval = setInterval(() => {
        setTypingDots(prev => {
          if (prev === '...') return '';
          return prev + '.';
        });
      }, 500);
      return () => clearInterval(interval);
    } else {
      setTypingDots('');
    }
  }, [isLoading]);

  // 快捷问题
  const quickQuestions = [
    {
      icon: <BarChartOutlined />,
      question: '生成学生123在代数方程和函数概念方面的详细认知诊断报告',
      category: '诊断分析'
    },
    {
      icon: <BulbOutlined />,
      question: '请为该学生推荐三角函数章节的个性化学习路径，包括知识点顺序和练习建议',
      category: '学习规划'
    },
    {
      icon: <FileTextOutlined />,
      question: '分析八年级1班在几何证明题上的掌握情况，并提供差异化教学建议',
      category: '数据分析'
    },
    {
      icon: <BookOutlined />,
      question: '基于学生薄弱知识点，设计一套针对性的二次函数专题教学方案',
      category: '教学设计'
    },
    {
      icon: <TeamOutlined />,
      question: '针对数学成绩下滑的学生，制定包含学习动机激发的干预策略',
      category: '学生管理'
    }
  ];

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: inputMessage.trim(),
      timestamp: new Date()
    };

    const aiMessage: Message = {
      id: (Date.now() + 1).toString(),
      type: 'assistant',
      content: '',
      timestamp: new Date(),
      isLoading: true,
      toolCallStatus: ''
    };

    setMessages(prev => [...prev, userMessage, aiMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      // Context Engine - 压缩上下文
      const compressedContext = compressConversationContext(messages.filter(msg => msg.id !== aiMessage.id));

      await siliconFlowService.chatStream(
        inputMessage.trim(),
        compressedContext,
        (chunk: string) => {
          setMessages(prev => prev.map(msg =>
            msg.id === aiMessage.id
              ? { ...msg, content: msg.content + chunk }
              : msg
          ));
        },
        () => {
          setIsLoading(false);
          setToolCallStatus('');
          // 清除AI消息的加载状态
          setMessages(prev => prev.map(msg =>
            msg.id === aiMessage.id
              ? { ...msg, isLoading: false, toolCallStatus: '' }
              : msg
          ));
        },
        (error: string) => {
          setMessages(prev => prev.map(msg =>
            msg.id === aiMessage.id
              ? { ...msg, content: '抱歉，AI服务暂时不可用，请稍后再试。', isLoading: false, toolCallStatus: '' }
              : msg
          ));
          setIsLoading(false);
          setToolCallStatus('');
        },
        (status: string) => {
          setToolCallStatus(status);
          // 更新AI消息的工具调用状态
          setMessages(prev => prev.map(msg =>
            msg.id === aiMessage.id
              ? { ...msg, toolCallStatus: status }
              : msg
          ));
        }
      );
    } catch (error) {
      console.error('发送消息失败:', error);
      setMessages(prev => prev.map(msg => 
        msg.id === aiMessage.id
          ? { ...msg, content: '抱歉，发送消息失败，请稍后再试。' }
          : msg
      ));
      setIsLoading(false);
      setToolCallStatus('');
    }
  };

  const handleQuickQuestion = (question: string) => {
    setInputMessage(question);
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // 语音输入功能
  const handleVoiceInput = () => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      alert('您的浏览器不支持语音识别功能');
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.lang = 'zh-CN';
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInputMessage(prev => prev + transcript);
    };

    recognition.onerror = (event: any) => {
      console.error('语音识别错误:', event.error);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognition.start();
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: colors.background.primary,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '24px'
    }}>
      <div style={{ 
        maxWidth: '1400px', 
        width: '100%',
        margin: '0 auto'
      }}>
        {/* 页面标题 - 简化版本 */}
        <div style={{ textAlign: 'center', marginBottom: 16 }}>
          <Title level={2} style={{
            margin: 0,
            color: colors.primary[500]
          }}>
            教师助手
          </Title>
          <Text type="secondary" style={{ fontSize: 14 }}>
            智能教学支持系统，助力个性化教育
          </Text>
        </div>

        <div style={{ height: '850px', display: 'flex', gap: '24px' }}>
          {/* 左侧：快速功能 */}
          <div style={{ width: '320px', flexShrink: 0 }}>
            <div style={{
              background: 'white',
              borderRadius: '16px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
              border: '1px solid #e8e8e8',
              height: '100%',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {/* 功能标题 */}
              <div style={{
                padding: '20px',
                borderBottom: '1px solid #e8e8e8'
              }}>
                <Space>
                  <div style={{
                    width: '32px',
                    height: '32px',
                    background: `linear-gradient(135deg, ${colors.primary[500]} 0%, ${colors.primary[600]} 100%)`,
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <QuestionCircleOutlined style={{ color: 'white', fontSize: '16px' }} />
                  </div>
                  <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#333' }}>智能助手功能</span>
                </Space>
              </div>
              
              {/* 功能列表 */}
              <div style={{ 
                padding: '20px', 
                flex: 1, 
                overflow: 'auto' 
              }}>
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  {quickQuestions.map((item, index) => (
                    <button
                      key={index}
                      onClick={() => handleQuickQuestion(item.question)}
                      style={{
                        width: '100%',
                        padding: '16px',
                        borderRadius: '12px',
                        border: '2px solid #e8e8e8',
                        background: 'white',
                        textAlign: 'left',
                        cursor: 'pointer',
                        transition: 'all 0.3s ease',
                        fontSize: '14px',
                        lineHeight: '1.4',
                        color: '#333'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
                        <div style={{ color: colors.primary[500], marginTop: '2px' }}>
                          {item.icon}
                        </div>
                        <div style={{ flex: 1 }}>
                          <div style={{ fontSize: '12px', color: colors.primary[500], marginBottom: '4px' }}>
                            {item.category}
                          </div>
                          <span>{item.question}</span>
                        </div>
                      </div>
                    </button>
                  ))}
                </Space>

                <div style={{ marginTop: '24px', paddingTop: '20px', borderTop: '1px solid #e8e8e8' }}>
                  <Text strong style={{ fontSize: '14px', color: '#666' }}>助手特色</Text>
                  <div style={{ marginTop: '12px', display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                    <Tag color="blue">智能分析</Tag>
                    <Tag color="green">个性推荐</Tag>
                    <Tag color="purple">数据驱动</Tag>
                    <Tag color="orange">实时响应</Tag>
                    <Tag color="magenta">专业诊断</Tag>
                    <Tag color="cyan">多模交互</Tag>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* 右侧：聊天界面 */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
            <div style={{
              background: 'white',
              borderRadius: '16px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
              border: '1px solid #e8e8e8',
              height: '100%',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {/* 聊天标题 */}
              <div style={{
                padding: '20px',
                borderBottom: '1px solid #e8e8e8'
              }}>
                <Space>
                  <div style={{
                    width: '40px',
                    height: '40px',
                    background: `linear-gradient(135deg, ${colors.primary[500]} 0%, ${colors.primary[600]} 100%)`,
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <RobotOutlined style={{ color: 'white', fontSize: '20px' }} />
                  </div>
                  <div>
                    <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#333' }}>教师助手AI</div>
                    <div style={{ fontSize: '12px', color: '#666' }}>
                      {isLoading ? `正在思考${typingDots}` : '在线 · 随时为您服务'}
                    </div>
                  </div>
                </Space>
              </div>

              {/* 消息列表 */}
              <div
                ref={chatContainerRef}
                style={{
                  flex: 1,
                  overflowY: 'auto',
                  padding: '20px',
                  background: '#fafafa',
                  minHeight: 0
                }}
              >
                <Space direction="vertical" size={16} style={{ width: '100%' }}>
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      style={{
                        display: 'flex',
                        justifyContent: message.type === 'user' ? 'flex-end' : 'flex-start'
                      }}
                    >
                      <div
                        style={{
                          maxWidth: '80%',
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: '8px',
                          flexDirection: message.type === 'user' ? 'row-reverse' : 'row'
                        }}
                      >
                        <Avatar
                          icon={message.type === 'user' ? <UserOutlined /> : <RobotOutlined />}
                          style={{
                            backgroundColor: message.type === 'user'
                              ? colors.primary[500]
                              : colors.primary[600],
                            flexShrink: 0
                          }}
                        />
                        <div
                          style={{
                            padding: '12px 16px',
                            borderRadius: '12px',
                            backgroundColor: message.type === 'user'
                              ? colors.primary[500]
                              : 'white',
                            color: message.type === 'user' ? 'white' : 'black',
                            border: message.type === 'assistant' ? '1px solid #e8e8e8' : 'none',
                            boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
                          }}
                        >
                          {message.type === 'user' ? (
                            <Paragraph
                              style={{
                                margin: 0,
                                color: 'white',
                                whiteSpace: 'pre-wrap'
                              }}
                            >
                              {message.content}
                            </Paragraph>
                          ) : (
                            <div>
                              {/* 工具调用状态显示 */}
                              {message.toolCallStatus && (
                                <div style={{
                                  display: 'flex',
                                  alignItems: 'center',
                                  gap: '8px',
                                  padding: '8px 12px',
                                  backgroundColor: '#f8f9fa',
                                  border: '1px solid #e9ecef',
                                  borderRadius: '6px',
                                  fontSize: '12px',
                                  color: '#6c757d',
                                  marginBottom: '8px'
                                }}>
                                  <div
                                    style={{
                                      width: '6px',
                                      height: '6px',
                                      borderRadius: '50%',
                                      backgroundColor: '#007bff',
                                      animation: 'pulse 1.5s infinite'
                                    }}
                                  />
                                  <span>🔍 {message.toolCallStatus}</span>
                                </div>
                              )}

                              {/* 消息内容 */}
                              <div style={{
                                color: 'black',
                                lineHeight: '1.6'
                              }}>
                                {message.isLoading && !message.content ? (
                                  <div style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '4px',
                                    color: '#999'
                                  }}>
                                    <span>正在思考</span>
                                    <div style={{
                                      display: 'flex',
                                      gap: '2px'
                                    }}>
                                      <div style={{
                                        width: '4px',
                                        height: '4px',
                                        borderRadius: '50%',
                                        backgroundColor: '#999',
                                        animation: 'bounce 1.4s infinite ease-in-out both',
                                        animationDelay: '0s'
                                      }} />
                                      <div style={{
                                        width: '4px',
                                        height: '4px',
                                        borderRadius: '50%',
                                        backgroundColor: '#999',
                                        animation: 'bounce 1.4s infinite ease-in-out both',
                                        animationDelay: '0.16s'
                                      }} />
                                      <div style={{
                                        width: '4px',
                                        height: '4px',
                                        borderRadius: '50%',
                                        backgroundColor: '#999',
                                        animation: 'bounce 1.4s infinite ease-in-out both',
                                        animationDelay: '0.32s'
                                      }} />
                                    </div>
                                  </div>
                                ) : (
                                  <ReactMarkdown>
                                    {message.content}
                                  </ReactMarkdown>
                                )}
                              </div>
                            </div>
                          )}
                          <div style={{
                            fontSize: '11px',
                            marginTop: '8px',
                            opacity: 0.7,
                            color: message.type === 'user' ? 'rgba(255,255,255,0.8)' : '#999'
                          }}>
                            {message.timestamp.toLocaleTimeString()}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </Space>
              </div>

              {/* 输入区域 */}
              <div style={{
                padding: '20px',
                borderTop: '1px solid #e8e8e8',
                background: 'white',
                borderRadius: '0 0 16px 16px'
              }}>
                <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end' }}>
                  <TextArea
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onPressEnter={handleKeyPress}
                    placeholder="请输入您的问题或需求..."
                    autoSize={{ minRows: 1, maxRows: 3 }}
                    disabled={isLoading}
                    style={{
                      flex: 1,
                      borderRadius: '12px',
                      border: '2px solid #e8e8e8',
                      fontSize: '14px',
                      minHeight: '40px'
                    }}
                  />
                  <button
                    onClick={handleVoiceInput}
                    disabled={isLoading}
                    style={{
                      width: '44px',
                      height: '44px',
                      borderRadius: '12px',
                      border: '2px solid #e8e8e8',
                      background: isListening ? colors.primary[500] : 'white',
                      color: isListening ? 'white' : colors.primary[500],
                      cursor: isLoading ? 'not-allowed' : 'pointer',
                      opacity: isLoading ? 0.5 : 1,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '16px',
                      transition: 'all 0.3s ease',
                      flexShrink: 0
                    }}
                    title="语音输入"
                  >
                    <AudioOutlined />
                  </button>
                  <button
                    onClick={handleSendMessage}
                    disabled={!inputMessage.trim() || isLoading}
                    style={{
                      width: '44px',
                      height: '44px',
                      borderRadius: '12px',
                      border: 'none',
                      background: `linear-gradient(135deg, ${colors.primary[500]} 0%, ${colors.primary[600]} 100%)`,
                      color: 'white',
                      cursor: inputMessage.trim() && !isLoading ? 'pointer' : 'not-allowed',
                      opacity: inputMessage.trim() && !isLoading ? 1 : 0.5,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '16px',
                      transition: 'all 0.3s ease',
                      flexShrink: 0
                    }}
                  >
                    {isLoading ? <Spin size="small" /> : <SendOutlined />}
                  </button>
                </div>
                <div style={{
                  textAlign: 'center',
                  fontSize: '12px',
                  color: '#999',
                  marginTop: '12px'
                }}>
                  按 Enter 发送消息，Shift + Enter 换行 | 点击麦克风图标进行语音输入
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TeacherAssistantPage;
