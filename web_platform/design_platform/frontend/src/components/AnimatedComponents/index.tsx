import React, { useState, useEffect } from 'react';

// 淡入动画组件
interface FadeInProps {
  children: React.ReactNode;
  delay?: number;
  duration?: number;
  className?: string;
}

export const FadeIn: React.FC<FadeInProps> = ({
  children,
  delay = 0,
  duration = 300,
  className = '',
}) => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(true);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <div
      className={className}
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? 'translateY(0)' : 'translateY(20px)',
        transition: `all ${duration}ms cubic-bezier(0.4, 0, 0.2, 1)`,
      }}
    >
      {children}
    </div>
  );
};

// 滑入动画组件
interface SlideInProps {
  children: React.ReactNode;
  direction?: 'left' | 'right' | 'up' | 'down';
  delay?: number;
  duration?: number;
  distance?: number;
}

export const SlideIn: React.FC<SlideInProps> = ({
  children,
  direction = 'up',
  delay = 0,
  duration = 400,
  distance = 30,
}) => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(true);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay]);

  const getTransform = () => {
    if (isVisible) return 'translate(0, 0)';
    
    switch (direction) {
      case 'left':
        return `translateX(-${distance}px)`;
      case 'right':
        return `translateX(${distance}px)`;
      case 'up':
        return `translateY(${distance}px)`;
      case 'down':
        return `translateY(-${distance}px)`;
      default:
        return `translateY(${distance}px)`;
    }
  };

  return (
    <div
      style={{
        opacity: isVisible ? 1 : 0,
        transform: getTransform(),
        transition: `all ${duration}ms cubic-bezier(0.4, 0, 0.2, 1)`,
      }}
    >
      {children}
    </div>
  );
};

// 缩放动画组件
interface ScaleInProps {
  children: React.ReactNode;
  delay?: number;
  duration?: number;
  initialScale?: number;
}

export const ScaleIn: React.FC<ScaleInProps> = ({
  children,
  delay = 0,
  duration = 300,
  initialScale = 0.8,
}) => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(true);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <div
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? 'scale(1)' : `scale(${initialScale})`,
        transition: `all ${duration}ms cubic-bezier(0.34, 1.56, 0.64, 1)`,
      }}
    >
      {children}
    </div>
  );
};

// 交错动画容器
interface StaggeredAnimationProps {
  children: React.ReactNode[];
  staggerDelay?: number;
  animationType?: 'fade' | 'slide' | 'scale';
}

export const StaggeredAnimation: React.FC<StaggeredAnimationProps> = ({
  children,
  staggerDelay = 100,
  animationType = 'fade',
}) => {
  return (
    <>
      {React.Children.map(children, (child, index) => {
        const delay = index * staggerDelay;
        
        switch (animationType) {
          case 'slide':
            return (
              <SlideIn key={index} delay={delay}>
                {child}
              </SlideIn>
            );
          case 'scale':
            return (
              <ScaleIn key={index} delay={delay}>
                {child}
              </ScaleIn>
            );
          default:
            return (
              <FadeIn key={index} delay={delay}>
                {child}
              </FadeIn>
            );
        }
      })}
    </>
  );
};

// 悬浮动画组件
interface FloatingProps {
  children: React.ReactNode;
  intensity?: number;
  duration?: number;
}

export const Floating: React.FC<FloatingProps> = ({
  children,
  intensity = 10,
  duration = 3000,
}) => {
  return (
    <div
      style={{
        animation: `floating ${duration}ms ease-in-out infinite`,
      }}
    >
      {children}
      <style>
        {`
          @keyframes floating {
            0%, 100% {
              transform: translateY(0px);
            }
            50% {
              transform: translateY(-${intensity}px);
            }
          }
        `}
      </style>
    </div>
  );
};

// 脉冲动画组件
interface PulseProps {
  children: React.ReactNode;
  color?: string;
  duration?: number;
}

export const Pulse: React.FC<PulseProps> = ({
  children,
  color = '#1677ff',
  duration = 2000,
}) => {
  return (
    <div
      style={{
        position: 'relative',
        display: 'inline-block',
      }}
    >
      {children}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          borderRadius: 'inherit',
          animation: `pulse ${duration}ms ease-in-out infinite`,
          pointerEvents: 'none',
        }}
      />
      <style>
        {`
          @keyframes pulse {
            0% {
              box-shadow: 0 0 0 0 ${color}40;
            }
            70% {
              box-shadow: 0 0 0 10px ${color}00;
            }
            100% {
              box-shadow: 0 0 0 0 ${color}00;
            }
          }
        `}
      </style>
    </div>
  );
};

export default {
  FadeIn,
  SlideIn,
  ScaleIn,
  StaggeredAnimation,
  Floating,
  Pulse,
};
