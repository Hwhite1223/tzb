import React, { useState } from 'react';
import { Button, ButtonProps } from 'antd';

interface EnhancedButtonProps extends Omit<ButtonProps, 'variant'> {
  variant?: 'default' | 'gradient' | 'glass' | 'minimal';
  ripple?: boolean;
  glowOnHover?: boolean;
}

const EnhancedButton: React.FC<EnhancedButtonProps> = ({
  variant = 'default',
  ripple = true,
  glowOnHover = false,
  children,
  style,
  className,
  ...props
}) => {
  const [isPressed, setIsPressed] = useState(false);

  const getButtonStyle = () => {
    const baseStyle = {
      borderRadius: '8px',
      fontWeight: 500,
      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
      position: 'relative' as const,
      overflow: 'hidden' as const,
      ...style,
    };

    switch (variant) {
      case 'gradient':
        return {
          ...baseStyle,
          background: props.type === 'primary' 
            ? 'linear-gradient(135deg, #1677ff 0%, #69b1ff 100%)'
            : 'linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%)',
          border: 'none',
          boxShadow: props.type === 'primary' 
            ? '0 4px 12px rgba(22,119,255,0.3)'
            : '0 2px 8px rgba(0,0,0,0.1)',
        };
      
      case 'glass':
        return {
          ...baseStyle,
          background: 'rgba(255, 255, 255, 0.1)',
          backdropFilter: 'blur(10px)',
          border: '1px solid rgba(255, 255, 255, 0.2)',
          color: props.type === 'primary' ? '#1677ff' : 'inherit',
        };
      
      case 'minimal':
        return {
          ...baseStyle,
          background: 'transparent',
          border: 'none',
          boxShadow: 'none',
          padding: '4px 8px',
        };
      
      default:
        return {
          ...baseStyle,
          boxShadow: isPressed 
            ? '0 2px 4px rgba(0,0,0,0.1)' 
            : '0 4px 8px rgba(0,0,0,0.1)',
          transform: isPressed ? 'translateY(1px)' : 'translateY(0)',
        };
    }
  };

  const getHoverStyle = () => {
    if (!glowOnHover) return {};
    
    return {
      ':hover': {
        boxShadow: props.type === 'primary' 
          ? '0 8px 25px rgba(22,119,255,0.4)'
          : '0 8px 25px rgba(0,0,0,0.15)',
        transform: 'translateY(-2px)',
      }
    };
  };

  const handleMouseDown = () => {
    if (ripple) setIsPressed(true);
  };

  const handleMouseUp = () => {
    if (ripple) setIsPressed(false);
  };

  const handleMouseLeave = () => {
    if (ripple) setIsPressed(false);
  };

  return (
    <Button
      {...props}
      style={getButtonStyle()}
      className={`enhanced-button ${className || ''}`}
      onMouseDown={handleMouseDown}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseLeave}
    >
      {children}
      
      {/* 涟漪效果 */}
      {ripple && (
        <style>
          {`
            .enhanced-button::after {
              content: '';
              position: absolute;
              top: 50%;
              left: 50%;
              width: 0;
              height: 0;
              border-radius: 50%;
              background: rgba(255, 255, 255, 0.3);
              transform: translate(-50%, -50%);
              transition: width 0.3s, height 0.3s;
            }
            
            .enhanced-button:active::after {
              width: 200px;
              height: 200px;
            }
          `}
        </style>
      )}
    </Button>
  );
};

export default EnhancedButton;
