// 设计系统 - 设计令牌 (Design Tokens)
// 统一管理颜色、间距、字体、阴影等设计元素

export const colors = {
  // 主色调
  primary: {
    50: '#f0f9ff',
    100: '#e0f2fe',
    200: '#bae6fd',
    300: '#7dd3fc',
    400: '#38bdf8',
    500: '#1677ff', // 主色
    600: '#0284c7',
    700: '#0369a1',
    800: '#075985',
    900: '#0c4a6e',
  },
  
  // 功能色
  success: {
    50: '#f6ffed',
    100: '#d9f7be',
    500: '#52c41a',
    600: '#389e0d',
  },
  
  warning: {
    50: '#fff7e6',
    100: '#ffd591',
    500: '#faad14',
    600: '#d46b08',
  },
  
  error: {
    50: '#fff2f0',
    100: '#ffccc7',
    500: '#ff4d4f',
    600: '#cf1322',
  },
  
  // 中性色
  gray: {
    50: '#fafafa',
    100: '#f5f5f5',
    200: '#f0f0f0',
    300: '#d9d9d9',
    400: '#bfbfbf',
    500: '#8c8c8c',
    600: '#666666',
    700: '#434343',
    800: '#262626',
    900: '#1f1f1f',
  },
  
  // 背景色
  background: {
    primary: '#ffffff',
    secondary: '#ffffff',
    tertiary: '#ffffff',
  },
};

export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
  xxxxl: 48,
};

export const borderRadius = {
  sm: 4,
  md: 6,
  lg: 8,
  xl: 12,
  xxl: 16,
  round: '50%',
};

export const shadows = {
  sm: '0 1px 3px rgba(0,0,0,0.02)',
  md: '0 2px 8px rgba(0,0,0,0.06)',
  lg: '0 4px 12px rgba(0,0,0,0.08)',
  xl: '0 8px 25px rgba(0,0,0,0.15)',
  
  // 彩色阴影
  primary: '0 4px 12px rgba(22,119,255,0.3)',
  success: '0 4px 12px rgba(82,196,26,0.15)',
  warning: '0 4px 12px rgba(250,140,22,0.15)',
  error: '0 4px 12px rgba(255,77,79,0.15)',
};

export const typography = {
  fontFamily: {
    sans: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    mono: 'SFMono-Regular, Consolas, "Liberation Mono", Menlo, Courier, monospace',
  },
  
  fontSize: {
    xs: 11,
    sm: 12,
    md: 13,
    lg: 14,
    xl: 16,
    xxl: 18,
    xxxl: 20,
    xxxxl: 24,
    xxxxxl: 32,
  },
  
  fontWeight: {
    normal: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
  },
  
  lineHeight: {
    tight: 1.2,
    normal: 1.5,
    relaxed: 1.6,
  },
};

export const breakpoints = {
  xs: 480,
  sm: 576,
  md: 768,
  lg: 992,
  xl: 1200,
  xxl: 1600,
};

export const zIndex = {
  dropdown: 1000,
  sticky: 1020,
  fixed: 1030,
  modal: 1040,
  popover: 1050,
  tooltip: 1060,
  toast: 1070,
};

// 动画配置
export const animation = {
  duration: {
    fast: 150,
    normal: 300,
    slow: 500,
  },
  
  easing: {
    ease: 'cubic-bezier(0.4, 0, 0.2, 1)',
    easeIn: 'cubic-bezier(0.4, 0, 1, 1)',
    easeOut: 'cubic-bezier(0, 0, 0.2, 1)',
    easeInOut: 'cubic-bezier(0.4, 0, 0.2, 1)',
    bounce: 'cubic-bezier(0.34, 1.56, 0.64, 1)',
  },
};

// 组件特定的token
export const components = {
  card: {
    padding: {
      sm: spacing.md,
      md: spacing.lg,
      lg: spacing.xl,
    },
    borderRadius: borderRadius.lg,
    shadow: shadows.md,
  },
  
  button: {
    borderRadius: borderRadius.md,
    padding: {
      sm: `${spacing.xs}px ${spacing.md}px`,
      md: `${spacing.sm}px ${spacing.lg}px`,
      lg: `${spacing.md}px ${spacing.xl}px`,
    },
  },
  
  input: {
    borderRadius: borderRadius.md,
    padding: `${spacing.sm}px ${spacing.md}px`,
  },
  
  table: {
    headerBg: colors.gray[50],
    headerColor: colors.gray[700],
    borderColor: colors.gray[200],
    hoverBg: colors.gray[50],
  },
};

// 渐变色配置
export const gradients = {
  primary: 'linear-gradient(135deg, #3b82f6 0%, #60a5fa 100%)',
  success: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
  warning: 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)',
  error: 'linear-gradient(135deg, #ef4444 0%, #f87171 100%)',

  // 企业版背景渐变
  enterprise: '#ffffff',
  subtle: '#ffffff',
  card: '#ffffff',
};

export default {
  colors,
  spacing,
  borderRadius,
  shadows,
  typography,
  breakpoints,
  zIndex,
  animation,
  components,
  gradients,
};
