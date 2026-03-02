import React from 'react';
import { Spin } from 'antd';
import './index.css';

interface LoadingAnimationProps {
  type?: 'brain' | 'dots' | 'pulse' | 'wave';
  size?: 'small' | 'default' | 'large';
  color?: string;
  text?: string;
}

const LoadingAnimation: React.FC<LoadingAnimationProps> = ({
  type = 'brain',
  size = 'default',
  color = '#1677ff',
  text
}) => {
  const getSize = () => {
    switch (size) {
      case 'small': return 24;
      case 'large': return 64;
      default: return 40;
    }
  };

  const renderBrainAnimation = () => (
    <div className="brain-loading" style={{ '--color': color } as any}>
      <div className="brain-hemisphere left">
        <div className="brain-wave"></div>
      </div>
      <div className="brain-hemisphere right">
        <div className="brain-wave"></div>
      </div>
      <div className="brain-connection"></div>
    </div>
  );

  const renderDotsAnimation = () => (
    <div className="dots-loading">
      {[1, 2, 3].map(i => (
        <div 
          key={i}
          className="dot" 
          style={{ 
            backgroundColor: color,
            animationDelay: `${i * 0.2}s`
          }}
        />
      ))}
    </div>
  );

  const renderPulseAnimation = () => (
    <div className="pulse-loading">
      <div className="pulse-ring" style={{ borderColor: color }}></div>
      <div className="pulse-ring" style={{ borderColor: color }}></div>
      <div className="pulse-ring" style={{ borderColor: color }}></div>
    </div>
  );

  const renderWaveAnimation = () => (
    <div className="wave-loading">
      {[1, 2, 3, 4, 5].map(i => (
        <div 
          key={i}
          className="wave-bar" 
          style={{ 
            backgroundColor: color,
            animationDelay: `${i * 0.1}s`
          }}
        />
      ))}
    </div>
  );

  const renderAnimation = () => {
    switch (type) {
      case 'dots': return renderDotsAnimation();
      case 'pulse': return renderPulseAnimation();
      case 'wave': return renderWaveAnimation();
      default: return renderBrainAnimation();
    }
  };

  return (
    <div className={`loading-container ${size}`}>
      <div className="loading-animation" style={{ width: getSize(), height: getSize() }}>
        {renderAnimation()}
      </div>
      {text && (
        <div className="loading-text" style={{ color }}>
          {text}
        </div>
      )}
    </div>
  );
};

export default LoadingAnimation;
