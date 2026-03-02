import React, { useEffect, useState } from 'react';
import './index.css';

interface CelebrationEffectProps {
  show: boolean;
  onComplete?: () => void;
  type?: 'confetti' | 'fireworks' | 'sparkles';
  duration?: number;
}

const CelebrationEffect: React.FC<CelebrationEffectProps> = ({
  show,
  onComplete,
  type = 'confetti',
  duration = 3000
}) => {
  const [particles, setParticles] = useState<Array<{
    id: number;
    x: number;
    y: number;
    color: string;
    size: number;
    delay: number;
  }>>([]);

  useEffect(() => {
    if (show) {
      // 生成粒子
      const newParticles = Array.from({ length: 50 }, (_, i) => ({
        id: i,
        x: Math.random() * 100,
        y: Math.random() * 100,
        color: ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3'][Math.floor(Math.random() * 6)],
        size: Math.random() * 8 + 4,
        delay: Math.random() * 2000
      }));
      
      setParticles(newParticles);

      // 自动清理
      const timer = setTimeout(() => {
        setParticles([]);
        onComplete?.();
      }, duration);

      return () => clearTimeout(timer);
    }
  }, [show, duration, onComplete]);

  if (!show) return null;

  return (
    <div className="celebration-overlay">
      <div className="celebration-container">
        {type === 'confetti' && particles.map(particle => (
          <div
            key={particle.id}
            className="confetti-particle"
            style={{
              left: `${particle.x}%`,
              top: `${particle.y}%`,
              backgroundColor: particle.color,
              width: `${particle.size}px`,
              height: `${particle.size}px`,
              animationDelay: `${particle.delay}ms`
            }}
          />
        ))}
        
        {type === 'fireworks' && (
          <div className="fireworks-container">
            {[1, 2, 3].map(i => (
              <div key={i} className={`firework firework-${i}`}>
                {Array.from({ length: 12 }, (_, j) => (
                  <div key={j} className="firework-spark" />
                ))}
              </div>
            ))}
          </div>
        )}

        {type === 'sparkles' && particles.map(particle => (
          <div
            key={particle.id}
            className="sparkle"
            style={{
              left: `${particle.x}%`,
              top: `${particle.y}%`,
              animationDelay: `${particle.delay}ms`
            }}
          >
            ✨
          </div>
        ))}
      </div>
      
      <div className="celebration-text">
        <h2>🎉 演示完成！</h2>
        <p>多智能体协同诊断系统运行成功</p>
      </div>
    </div>
  );
};

export default CelebrationEffect;
