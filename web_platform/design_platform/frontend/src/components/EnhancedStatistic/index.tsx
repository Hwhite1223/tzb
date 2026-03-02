import React from 'react';
import { Card, Statistic, StatisticProps } from 'antd';
import { CardProps } from 'antd/es/card';

interface EnhancedStatisticProps extends StatisticProps {
  cardProps?: CardProps;
  variant?: 'default' | 'gradient' | 'minimal' | 'highlight';
  size?: 'small' | 'default' | 'large';
  trend?: {
    value: number;
    isPositive: boolean;
    label?: string;
  };
}

const EnhancedStatistic: React.FC<EnhancedStatisticProps> = ({
  cardProps,
  variant = 'default',
  size = 'default',
  trend,
  title,
  value,
  prefix,
  suffix,
  precision,
  valueStyle,
  ...props
}) => {
  // 根据变体设置样式
  const getCardStyle = () => {
    const baseStyle = {
      borderRadius: '12px',
      border: '1px solid #f0f0f0',
      transition: 'all 0.3s ease',
    };

    switch (variant) {
      case 'gradient':
        return {
          ...baseStyle,
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          border: 'none',
          color: 'white',
        };
      case 'minimal':
        return {
          ...baseStyle,
          boxShadow: 'none',
          border: '1px solid #f5f5f5',
          background: '#fafafa',
        };
      case 'highlight':
        return {
          ...baseStyle,
          border: '2px solid #1677ff',
          background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
          boxShadow: '0 4px 12px rgba(22,119,255,0.1)',
        };
      default:
        return {
          ...baseStyle,
          boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
        };
    }
  };

  // 根据大小设置内边距
  const getPadding = () => {
    switch (size) {
      case 'small':
        return '12px 16px';
      case 'large':
        return '24px 24px';
      default:
        return '16px 20px';
    }
  };

  // 统一的标题样式
  const getTitleStyle = () => {
    const baseStyle = {
      fontSize: size === 'small' ? '12px' : size === 'large' ? '16px' : '14px',
      fontWeight: 500,
      marginBottom: size === 'small' ? '4px' : '8px',
    };

    if (variant === 'gradient') {
      return { ...baseStyle, color: 'rgba(255,255,255,0.85)' };
    }
    return { ...baseStyle, color: '#8c8c8c' };
  };

  // 统一的数值样式
  const getValueStyle = () => {
    const baseStyle = {
      fontSize: size === 'small' ? '20px' : size === 'large' ? '32px' : '24px',
      fontWeight: 600,
      lineHeight: 1.2,
    };

    if (variant === 'gradient') {
      return { ...baseStyle, color: 'white', ...valueStyle };
    }
    if (variant === 'highlight') {
      return { ...baseStyle, color: '#1677ff', ...valueStyle };
    }
    return { ...baseStyle, color: '#262626', ...valueStyle };
  };

  return (
    <Card
      {...cardProps}
      style={{
        ...getCardStyle(),
        ...cardProps?.style,
      }}
      bodyStyle={{
        padding: getPadding(),
        ...cardProps?.bodyStyle,
      }}
      hoverable={cardProps?.hoverable !== false}
    >
      <Statistic
        {...props}
        title={
          <div style={getTitleStyle()}>
            {title}
          </div>
        }
        value={value}
        prefix={prefix}
        suffix={suffix}
        precision={precision}
        valueStyle={getValueStyle()}
      />
      
      {trend && (
        <div style={{ 
          marginTop: '8px', 
          fontSize: '12px',
          color: variant === 'gradient' ? 'rgba(255,255,255,0.75)' : '#8c8c8c'
        }}>
          <span style={{ 
            color: trend.isPositive ? '#52c41a' : '#ff4d4f',
            fontWeight: 500
          }}>
            {trend.isPositive ? '↗' : '↘'} {Math.abs(trend.value)}%
          </span>
          {trend.label && <span style={{ marginLeft: '4px' }}>{trend.label}</span>}
        </div>
      )}
    </Card>
  );
};

export default EnhancedStatistic;
