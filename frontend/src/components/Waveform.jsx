// Canvas-based waveform visualization reacting to voice activity

import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';

function Waveform({ isActive }) {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const dataRef = useRef(Array(24).fill(0.15));

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    
    // Set canvas size
    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      ctx.scale(dpr, dpr);
    };
    resize();
    window.addEventListener('resize', resize);

    // Animation loop
    const animate = () => {
      const rect = canvas.getBoundingClientRect();
      const width = rect.width;
      const height = rect.height;

      ctx.clearRect(0, 0, width, height);

      const barCount = dataRef.current.length;
      const barWidth = width / barCount;
      const gap = 3;

      dataRef.current = dataRef.current.map((value) => {
        if (isActive) {
          // Animated values when active
          return Math.max(0.15, Math.min(0.85, value + (Math.random() - 0.5) * 0.25));
        } else {
          // Decay to baseline when inactive
          return Math.max(0.15, value * 0.92);
        }
      });

      dataRef.current.forEach((value, i) => {
        const barHeight = value * height * 0.7;
        const x = i * barWidth;
        const y = (height - barHeight) / 2;

        // Subtle gradient
        const gradient = ctx.createLinearGradient(x, y, x, y + barHeight);
        if (isActive) {
          gradient.addColorStop(0, 'rgba(40, 247, 206, 0.6)');
          gradient.addColorStop(1, 'rgba(0, 184, 255, 0.4)');
        } else {
          gradient.addColorStop(0, 'rgba(40, 247, 206, 0.2)');
          gradient.addColorStop(1, 'rgba(0, 184, 255, 0.1)');
        }

        ctx.fillStyle = gradient;
        ctx.fillRect(x + gap / 2, y, barWidth - gap, barHeight);
      });

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      window.removeEventListener('resize', resize);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isActive]);

  return (
    <motion.div
      className="glass-card overflow-hidden rounded-xl p-2"
      animate={isActive ? { 
        borderColor: 'rgba(40, 247, 206, 0.25)',
        backgroundColor: 'rgba(40, 247, 206, 0.03)'
      } : { 
        borderColor: 'rgba(255,255,255,0.05)',
        backgroundColor: 'rgba(255,255,255,0.02)'
      }}
      transition={{ duration: 0.3 }}
    >
      <canvas
        ref={canvasRef}
        className="h-12 w-full"
        style={{ display: 'block' }}
      />
      {isActive && (
        <motion.p 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="text-micro text-center text-primary mt-1"
        >
          Active
        </motion.p>
      )}
    </motion.div>
  );
}

export default Waveform;
