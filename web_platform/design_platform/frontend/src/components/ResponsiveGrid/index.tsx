import React from 'react';
import { Row, Col, RowProps, ColProps } from 'antd';

interface ResponsiveGridProps extends RowProps {
  children: React.ReactNode;
  minColWidth?: number;
  maxCols?: number;
  spacing?: number | [number, number];
}

interface ResponsiveColProps extends ColProps {
  minWidth?: number;
  children: React.ReactNode;
}

// 响应式网格容器
export const ResponsiveGrid: React.FC<ResponsiveGridProps> = ({
  children,
  minColWidth = 280,
  maxCols = 4,
  spacing = 16,
  ...props
}) => {
  const gutter = Array.isArray(spacing) ? spacing as [number, number] : [spacing, spacing] as [number, number];

  return (
    <Row gutter={gutter} {...props}>
      {children}
    </Row>
  );
};

// 响应式列组件
export const ResponsiveCol: React.FC<ResponsiveColProps> = ({
  minWidth = 280,
  children,
  ...props
}) => {
  // 根据最小宽度计算响应式断点
  const getResponsiveProps = () => {
    if (minWidth <= 200) {
      return { xs: 24, sm: 12, md: 8, lg: 6, xl: 6, xxl: 4 };
    } else if (minWidth <= 280) {
      return { xs: 24, sm: 12, md: 12, lg: 8, xl: 6, xxl: 6 };
    } else if (minWidth <= 350) {
      return { xs: 24, sm: 24, md: 12, lg: 12, xl: 8, xxl: 6 };
    } else {
      return { xs: 24, sm: 24, md: 24, lg: 12, xl: 12, xxl: 8 };
    }
  };

  return (
    <Col {...getResponsiveProps()} {...props}>
      {children}
    </Col>
  );
};

// 移动端优化的卡片网格
interface MobileOptimizedGridProps {
  children: React.ReactNode;
  cardMinHeight?: number;
  stackOnMobile?: boolean;
}

export const MobileOptimizedGrid: React.FC<MobileOptimizedGridProps> = ({
  children,
  cardMinHeight = 120,
  stackOnMobile = true,
}) => {
  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: stackOnMobile 
          ? 'repeat(auto-fit, minmax(280px, 1fr))'
          : 'repeat(auto-fill, minmax(280px, 1fr))',
        gap: '16px',
        width: '100%',
      }}
    >
      {React.Children.map(children, (child, index) => (
        <div
          key={index}
          style={{
            minHeight: cardMinHeight,
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          {child}
        </div>
      ))}
    </div>
  );
};

// 响应式间距工具
export const useResponsiveSpacing = () => {
  const getSpacing = (base: number = 16) => ({
    xs: Math.max(8, base * 0.5),
    sm: Math.max(12, base * 0.75),
    md: base,
    lg: base * 1.25,
    xl: base * 1.5,
  });

  const getPadding = (base: number = 16) => {
    const spacing = getSpacing(base);
    return {
      xs: `${spacing.xs}px`,
      sm: `${spacing.sm}px`,
      md: `${spacing.md}px`,
      lg: `${spacing.lg}px`,
      xl: `${spacing.xl}px`,
    };
  };

  return { getSpacing, getPadding };
};

export default ResponsiveGrid;
