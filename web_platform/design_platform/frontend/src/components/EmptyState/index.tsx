import React from 'react';
import { Button, Spin, Typography, Space, Empty } from 'antd';
import { InboxOutlined, DatabaseOutlined, ExperimentOutlined } from '@ant-design/icons';

interface EmptyStateProps {
  loading?: boolean;
  title?: string;
  description?: string;
  actionText?: string;
  onAction?: () => void;
  variant?: 'default' | 'minimal' | 'illustration';
  size?: 'small' | 'default' | 'large';
  icon?: React.ReactNode;
  loadingText?: string;
}

const { Text } = Typography;

const EmptyState: React.FC<EmptyStateProps> = ({
  loading,
  title = '暂无数据',
  description,
  actionText,
  onAction,
  variant = 'default',
  size = 'default',
  icon,
  loadingText = '加载中...',
}) => {
  // 根据大小设置内边距
  const getPadding = () => {
    switch (size) {
      case 'small':
        return '32px 16px';
      case 'large':
        return '80px 24px';
      default:
        return '60px 20px';
    }
  };

  // 根据变体设置图标
  const getIcon = () => {
    if (icon) return icon;
    if (variant === 'illustration') return <InboxOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />;
    return null;
  };

  if (loading) {
    return (
      <div style={{
        textAlign: 'center',
        padding: getPadding(),
        background: variant === 'minimal' ? 'transparent' : '#fafafa',
        borderRadius: variant === 'minimal' ? 0 : '8px'
      }}>
        <Spin size={size === 'small' ? 'default' : 'large'} />
        <div style={{
          marginTop: size === 'small' ? 8 : 12,
          color: '#666',
          fontSize: size === 'small' ? '12px' : '14px'
        }}>
          {loadingText}
        </div>
        {description && (
          <div style={{
            marginTop: 8,
            color: '#8c8c8c',
            fontSize: size === 'small' ? '11px' : '12px'
          }}>
            {description}
          </div>
        )}
      </div>
    );
  }

  if (variant === 'illustration') {
    return (
      <Empty
        image={getIcon()}
        description={
          <Space direction="vertical" size={4}>
            <Text style={{
              color: '#666',
              fontSize: size === 'small' ? '13px' : '14px',
              fontWeight: 500
            }}>
              {title}
            </Text>
            {description && (
              <Text type="secondary" style={{ fontSize: size === 'small' ? '12px' : '13px' }}>
                {description}
              </Text>
            )}
          </Space>
        }
        style={{ padding: getPadding() }}
      >
        {actionText && (
          <Button
            type="primary"
            onClick={onAction}
            size={size === 'small' ? 'small' : 'middle'}
            style={{ borderRadius: '6px' }}
          >
            {actionText}
          </Button>
        )}
      </Empty>
    );
  }

  return (
    <div style={{
      textAlign: 'center',
      padding: getPadding(),
      background: variant === 'minimal' ? 'transparent' : '#fafafa',
      borderRadius: variant === 'minimal' ? 0 : '8px',
      border: variant === 'minimal' ? 'none' : '1px solid #f0f0f0'
    }}>
      <Space direction="vertical" size={size === 'small' ? 6 : 8} style={{ width: '100%' }}>
        {getIcon()}
        <Text style={{
          color: '#666',
          fontSize: size === 'small' ? '13px' : '14px',
          fontWeight: 500
        }}>
          {title}
        </Text>
        {description && (
          <Text type="secondary" style={{ fontSize: size === 'small' ? '12px' : '13px' }}>
            {description}
          </Text>
        )}
        {actionText && (
          <div style={{ marginTop: size === 'small' ? 6 : 8 }}>
            <Button
              type="primary"
              onClick={onAction}
              size={size === 'small' ? 'small' : 'middle'}
              style={{ borderRadius: '6px' }}
            >
              {actionText}
            </Button>
          </div>
        )}
      </Space>
    </div>
  );
};

export default EmptyState;

