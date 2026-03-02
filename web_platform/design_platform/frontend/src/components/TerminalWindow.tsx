import React, { useState, useEffect, useRef } from 'react';
import { Card, Button, Space, Typography, Badge, Spin, Input, Select, Tooltip } from 'antd';
import {
  CodeOutlined,
  PlayCircleOutlined,
  PauseCircleOutlined,
  ClearOutlined,
  DownloadOutlined,
  FullscreenOutlined,
  FullscreenExitOutlined,
  SearchOutlined,
  FilterOutlined
} from '@ant-design/icons';

const { Text } = Typography;

interface TerminalMessage {
  id: string;
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error' | 'system' | 'tool' | 'thought' | 'json';
  agent?: string;
  message: string;
  details?: string;
  toolName?: string;
  toolInput?: any;
  toolOutput?: any;
  jsonData?: any;
}

interface TerminalWindowProps {
  title?: string;
  messages: TerminalMessage[];
  isRunning?: boolean;
  onClear?: () => void;
  onToggleAutoScroll?: (enabled: boolean) => void;
  height?: number;
  showControls?: boolean;
}

const TerminalWindow: React.FC<TerminalWindowProps> = ({
  title = "智能体执行终端",
  messages = [],
  isRunning = false,
  onClear,
  onToggleAutoScroll,
  height = 400,
  showControls = true
}) => {
  const [autoScroll, setAutoScroll] = useState(true);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [levelFilter, setLevelFilter] = useState<string>('all');
  const [newMessageFlash, setNewMessageFlash] = useState(false);
  const terminalRef = useRef<HTMLDivElement>(null);

  // 过滤消息
  const filteredMessages = messages.filter(msg => {
    const matchesSearch = searchTerm === '' ||
      msg.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (msg.agent && msg.agent.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (msg.details && msg.details.toLowerCase().includes(searchTerm.toLowerCase()));

    const matchesLevel = levelFilter === 'all' || msg.level === levelFilter;

    return matchesSearch && matchesLevel;
  });

  // 新消息闪烁效果
  useEffect(() => {
    if (messages.length > 0) {
      setNewMessageFlash(true);
      const timer = setTimeout(() => setNewMessageFlash(false), 500);
      return () => clearTimeout(timer);
    }
  }, [messages.length]);

  // 自动滚动到底部
  useEffect(() => {
    if (autoScroll && terminalRef.current && filteredMessages.length > 0) {
      // 使用 setTimeout 延迟滚动，确保内容完全渲染
      const timer = setTimeout(() => {
        if (terminalRef.current) {
          const container = terminalRef.current;

          // 检查是否需要滚动（用户是否在底部附近）
          const isNearBottom = container.scrollTop + container.clientHeight >= container.scrollHeight - 100;

          if (isNearBottom || filteredMessages.length === 1) {
            // 滚动到最底部
            container.scrollTop = container.scrollHeight;
          }
        }
      }, 300); // 增加延迟时间，确保内容完全渲染

      return () => clearTimeout(timer);
    }
  }, [filteredMessages, autoScroll]);

  // 获取消息颜色
  const getMessageColor = (level: string, agent?: string) => {
    switch (level) {
      case 'success': return '#52c41a';
      case 'warning': return '#faad14';
      case 'error': return '#ff4d4f';
      case 'system': return '#1677ff';
      case 'tool': return '#fa8c16';
      case 'thought': return '#722ed1';
      case 'json': return '#13c2c2';
      default:
        if (agent) {
          // 为不同智能体分配不同颜色
          const colors = ['#1677ff', '#52c41a', '#fa8c16', '#722ed1', '#13c2c2'];
          const hash = agent.split('').reduce((a, b) => a + b.charCodeAt(0), 0);
          return colors[hash % colors.length];
        }
        return '#d4d4d4';
    }
  };

  // 获取消息前缀
  const getMessagePrefix = (level: string, agent?: string, toolName?: string) => {
    if (agent) return `[${agent}]`;
    switch (level) {
      case 'success': return '[✓]';
      case 'warning': return '[⚠]';
      case 'error': return '[✗]';
      case 'system': return '[SYS]';
      case 'tool': return toolName ? `[🔧 ${toolName}]` : '[🔧 TOOL]';
      case 'thought': return '[💭 THOUGHT]';
      case 'json': return '[📄 JSON]';
      default: return '[INFO]';
    }
  };

  // 切换自动滚动
  const handleToggleAutoScroll = () => {
    const newAutoScroll = !autoScroll;
    setAutoScroll(newAutoScroll);
    onToggleAutoScroll?.(newAutoScroll);
  };

  // 下载日志
  const handleDownload = () => {
    const logContent = messages.map(msg => 
      `[${msg.timestamp}] ${getMessagePrefix(msg.level, msg.agent)} ${msg.message}${msg.details ? '\n' + msg.details : ''}`
    ).join('\n');
    
    const blob = new Blob([logContent], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `terminal-log-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  // 切换全屏
  const toggleFullscreen = () => {
    setIsFullscreen(!isFullscreen);
  };

  return (
    <Card
      title={
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
          <div style={{ display: 'flex', alignItems: 'center' }}>
            {/* 模拟终端窗口控制按钮 */}
            <div style={{ display: 'flex', gap: '6px', marginRight: '12px' }}>
              <div style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#ff5f57' }}></div>
              <div style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#ffbd2e' }}></div>
              <div style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#28ca42' }}></div>
            </div>
            <CodeOutlined style={{ color: '#52c41a', marginRight: '8px' }} />
            <span style={{ color: '#d4d4d4', fontFamily: 'Monaco, Consolas, "Courier New", monospace' }}>{title}</span>
            {isRunning && <Badge status="processing" text="运行中" style={{ marginLeft: '12px' }} />}
            <span style={{ color: '#666', fontSize: '11px', marginLeft: '12px' }}>
              {filteredMessages.length}/{messages.length} 条消息
            </span>
          </div>
        </div>
      }
      extra={
        showControls && (
          <Space>
            <Input
              size="small"
              placeholder="搜索消息..."
              prefix={<SearchOutlined style={{ color: '#52c41a' }} />}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                width: 150,
                backgroundColor: '#1e1e1e',
                borderColor: '#52c41a',
                color: '#d4d4d4'
              }}
            />
            <Select
              size="small"
              value={levelFilter}
              onChange={setLevelFilter}
              style={{
                width: 100,
                backgroundColor: '#1e1e1e',
                color: '#d4d4d4'
              }}
              dropdownStyle={{ backgroundColor: '#1e1e1e', color: '#d4d4d4' }}
            >
              <Select.Option value="all" style={{ color: '#d4d4d4' }}>全部</Select.Option>
              <Select.Option value="system" style={{ color: '#1677ff' }}>系统</Select.Option>
              <Select.Option value="info" style={{ color: '#d4d4d4' }}>信息</Select.Option>
              <Select.Option value="success" style={{ color: '#52c41a' }}>成功</Select.Option>
              <Select.Option value="warning" style={{ color: '#faad14' }}>警告</Select.Option>
              <Select.Option value="error" style={{ color: '#ff4d4f' }}>错误</Select.Option>
              <Select.Option value="tool" style={{ color: '#fa8c16' }}>工具</Select.Option>
              <Select.Option value="thought" style={{ color: '#722ed1' }}>思考</Select.Option>
              <Select.Option value="json" style={{ color: '#13c2c2' }}>JSON</Select.Option>
            </Select>
            <Button
              size="small"
              icon={autoScroll ? <PauseCircleOutlined /> : <PlayCircleOutlined />}
              onClick={handleToggleAutoScroll}
              style={{
                color: '#52c41a',
                borderColor: '#52c41a',
                backgroundColor: 'rgba(82, 196, 26, 0.1)'
              }}
            >
              {autoScroll ? '暂停' : '滚动'}
            </Button>
            <Button
              size="small"
              icon={<ClearOutlined />}
              onClick={onClear}
              style={{
                color: '#faad14',
                borderColor: '#faad14',
                backgroundColor: 'rgba(250, 173, 20, 0.1)'
              }}
            >
              清空
            </Button>
            <Button
              size="small"
              icon={<DownloadOutlined />}
              onClick={handleDownload}
              style={{
                color: '#13c2c2',
                borderColor: '#13c2c2',
                backgroundColor: 'rgba(19, 194, 194, 0.1)'
              }}
            >
              下载
            </Button>
            <Tooltip title={isFullscreen ? '退出全屏' : '全屏显示'}>
              <Button
                size="small"
                icon={isFullscreen ? <FullscreenExitOutlined /> : <FullscreenOutlined />}
                onClick={toggleFullscreen}
                style={{
                  color: '#722ed1',
                  borderColor: '#722ed1',
                  backgroundColor: 'rgba(114, 46, 209, 0.1)'
                }}
              />
            </Tooltip>
          </Space>
        )
      }
      style={{
        backgroundColor: '#1e1e1e',
        border: '2px solid #3c3c3c',
        borderRadius: '12px',
        boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3)',
        ...(isFullscreen && {
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          zIndex: 1000,
          margin: 0,
          borderRadius: 0
        })
      }}
      headStyle={{
        backgroundColor: '#2d2d2d',
        borderBottom: '2px solid #3c3c3c',
        color: '#d4d4d4',
        borderRadius: '10px 10px 0 0',
        padding: '12px 20px'
      }}
      bodyStyle={{ 
        padding: 0,
        backgroundColor: '#1e1e1e'
      }}
    >
      <div
        ref={terminalRef}
        style={{
          height: isFullscreen ? 'calc(100vh - 120px)' : height,
          overflow: 'auto',
          backgroundColor: '#1e1e1e',
          color: '#d4d4d4',
          fontFamily: 'Monaco, Consolas, "Courier New", monospace',
          fontSize: '13px',
          lineHeight: '1.4',
          padding: '16px',
          scrollBehavior: 'smooth',
          position: 'relative',
          background: `
            linear-gradient(90deg, transparent 98%, rgba(0, 255, 0, 0.03) 100%),
            linear-gradient(180deg, transparent 98%, rgba(0, 255, 0, 0.03) 100%),
            #1e1e1e
          `,
          backgroundSize: '20px 20px'
        }}
      >
        {filteredMessages.length === 0 ? (
          <div style={{ 
            textAlign: 'center', 
            color: '#666', 
            padding: '40px 0',
            fontSize: '14px'
          }}>
            <CodeOutlined style={{ fontSize: '24px', marginBottom: '8px', display: 'block' }} />
            {searchTerm || levelFilter !== 'all' ? '没有匹配的消息' : '等待智能体执行...'}
          </div>
        ) : (
          messages.map((msg, index) => (
            <div
              key={msg.id}
              style={{
                marginBottom: '6px',
                padding: '4px 8px',
                borderRadius: '4px',
                backgroundColor: msg.level === 'error' ? 'rgba(255, 77, 79, 0.1)' :
                                msg.level === 'success' ? 'rgba(82, 196, 26, 0.1)' :
                                msg.level === 'warning' ? 'rgba(250, 173, 20, 0.1)' :
                                msg.level === 'system' ? 'rgba(22, 119, 255, 0.1)' :
                                'transparent',
                border: msg.level !== 'info' ? `1px solid ${getMessageColor(msg.level, msg.agent)}20` : 'none',
                animation: `fadeInUp 0.3s ease-out ${index * 0.1}s both`
              }}
            >
              <span style={{ color: '#666', fontSize: '11px' }}>
                {msg.timestamp}
              </span>
              <span style={{
                color: getMessageColor(msg.level, msg.agent),
                fontWeight: 'bold',
                marginLeft: '8px'
              }}>
                {getMessagePrefix(msg.level, msg.agent, msg.toolName)}
              </span>
              <span style={{ marginLeft: '8px', color: '#d4d4d4' }}>
                {msg.message}
              </span>

              {/* 工具输入显示 */}
              {msg.toolInput && (
                <div style={{
                  marginLeft: '60px',
                  marginTop: '4px',
                  padding: '8px',
                  backgroundColor: 'rgba(250, 140, 22, 0.1)',
                  border: '1px solid rgba(250, 140, 22, 0.3)',
                  borderRadius: '4px'
                }}>
                  <div style={{ color: '#fa8c16', fontSize: '11px', fontWeight: 'bold', marginBottom: '4px' }}>
                    INPUT:
                  </div>
                  <pre style={{
                    color: '#d4d4d4',
                    fontSize: '11px',
                    whiteSpace: 'pre-wrap',
                    margin: 0,
                    fontFamily: 'Monaco, Consolas, "Courier New", monospace'
                  }}>
                    {typeof msg.toolInput === 'string' ? msg.toolInput : JSON.stringify(msg.toolInput, null, 2)}
                  </pre>
                </div>
              )}

              {/* 工具输出显示 */}
              {msg.toolOutput && (
                <div style={{
                  marginLeft: '60px',
                  marginTop: '4px',
                  padding: '8px',
                  backgroundColor: 'rgba(82, 196, 26, 0.1)',
                  border: '1px solid rgba(82, 196, 26, 0.3)',
                  borderRadius: '4px'
                }}>
                  <div style={{ color: '#52c41a', fontSize: '11px', fontWeight: 'bold', marginBottom: '4px' }}>
                    OUTPUT:
                  </div>
                  {/* 特殊处理多模态分析结果 */}
                  {msg.toolOutput.multimodal_analysis ? (
                    <div style={{ color: '#d4d4d4', fontSize: '12px' }}>
                      <div style={{ marginBottom: '8px' }}>
                        <Text strong style={{ color: '#52c41a' }}>图像描述：</Text>
                        <div style={{ marginTop: '4px', color: '#d4d4d4' }}>
                          {msg.toolOutput.multimodal_analysis.image_description || '暂无描述'}
                        </div>
                      </div>

                      {msg.toolOutput.multimodal_analysis.visual_elements && (
                        <div style={{ marginBottom: '8px' }}>
                          <Text strong style={{ color: '#52c41a' }}>视觉元素：</Text>
                          <div style={{ marginTop: '4px' }}>
                            {msg.toolOutput.multimodal_analysis.visual_elements.map((element: string, index: number) => (
                              <div key={index} style={{ color: '#d4d4d4', marginLeft: '8px' }}>
                                • {element}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {msg.toolOutput.multimodal_analysis.mathematical_objects && (
                        <div style={{ marginBottom: '8px' }}>
                          <Text strong style={{ color: '#52c41a' }}>数学对象：</Text>
                          <div style={{ marginTop: '4px' }}>
                            {msg.toolOutput.multimodal_analysis.mathematical_objects.map((obj: string, index: number) => (
                              <div key={index} style={{ color: '#d4d4d4', marginLeft: '8px' }}>
                                • {obj}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {msg.toolOutput.multimodal_analysis.placeholder_note && (
                        <div style={{
                          marginTop: '8px',
                          padding: '4px 8px',
                          backgroundColor: 'rgba(250, 173, 20, 0.1)',
                          border: '1px solid rgba(250, 173, 20, 0.3)',
                          borderRadius: '4px',
                          fontSize: '11px',
                          color: '#faad14'
                        }}>
                          💡 {msg.toolOutput.multimodal_analysis.placeholder_note}
                        </div>
                      )}
                    </div>
                  ) : (
                    <pre style={{
                      color: '#d4d4d4',
                      fontSize: '11px',
                      whiteSpace: 'pre-wrap',
                      margin: 0,
                      fontFamily: 'Monaco, Consolas, "Courier New", monospace'
                    }}>
                      {typeof msg.toolOutput === 'string' ? msg.toolOutput : JSON.stringify(msg.toolOutput, null, 2)}
                    </pre>
                  )}
                </div>
              )}

              {/* JSON数据显示 */}
              {msg.jsonData && (
                <div style={{
                  marginLeft: '60px',
                  marginTop: '4px',
                  padding: '8px',
                  backgroundColor: 'rgba(19, 194, 194, 0.1)',
                  border: '1px solid rgba(19, 194, 194, 0.3)',
                  borderRadius: '4px'
                }}>
                  <pre style={{
                    color: '#13c2c2',
                    fontSize: '11px',
                    whiteSpace: 'pre-wrap',
                    margin: 0,
                    fontFamily: 'Monaco, Consolas, "Courier New", monospace'
                  }}>
                    {JSON.stringify(msg.jsonData, null, 2)}
                  </pre>
                </div>
              )}

              {/* 详细信息显示 */}
              {msg.details && (
                <div style={{
                  marginLeft: '60px',
                  color: '#999',
                  fontSize: '12px',
                  whiteSpace: 'pre-wrap',
                  marginTop: '4px',
                  fontFamily: 'Monaco, Consolas, "Courier New", monospace'
                }}>
                  {msg.details}
                </div>
              )}
            </div>
          ))
        )}
        
        {isRunning && (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            color: '#52c41a',
            marginTop: '8px',
            animation: 'pulse 2s infinite'
          }}>
            <Spin size="small" style={{ marginRight: '8px' }} />
            <span>智能体正在执行中</span>
            <span style={{
              animation: 'blink 1s infinite',
              marginLeft: '4px',
              fontSize: '16px'
            }}>▋</span>
          </div>
        )}

        <style>{`
          @keyframes blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0; }
          }
          @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
          }
          @keyframes fadeInUp {
            from {
              opacity: 0;
              transform: translateY(10px);
            }
            to {
              opacity: 1;
              transform: translateY(0);
            }
          }
        `}</style>
      </div>
    </Card>
  );
};

export default TerminalWindow;
