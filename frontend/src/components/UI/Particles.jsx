import React, { useRef, useEffect } from 'react';
import './Particles.css';

// Global particles: higher defaults for denser background
const Particles = ({ ashDensity = 140, fireflyDensity = 40 }) => {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    let ratio = Math.min(window.devicePixelRatio || 1, 1.5);
    let w = canvas.offsetWidth;
    let h = canvas.offsetHeight;
    canvas.width = Math.max(1, Math.floor(w * ratio));
    canvas.height = Math.max(1, Math.floor(h * ratio));
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

    const ashes = [];
    const fireflies = [];

    for (let i = 0; i < ashDensity; i++) {
      ashes.push({
        x: Math.random() * w,
        y: Math.random() * h,
        r: Math.random() * 1.5 + 0.3,
        vx: (Math.random() - 0.5) * 0.25,
        vy: -Math.random() * 0.5 - 0.05,
        alpha: Math.random() * 0.5 + 0.12,
        tilt: Math.random() * 0.5 - 0.25,
      });
    }

    for (let i = 0; i < fireflyDensity; i++) {
      fireflies.push({
        x: Math.random() * w,
        y: Math.random() * h,
        r: Math.random() * 2 + 0.8,
        vx: (Math.random() - 0.5) * 0.12,
        vy: (Math.random() - 0.5) * 0.12 - 0.02,
        alpha: Math.random() * 0.9 + 0.1,
        phase: Math.random() * Math.PI * 2,
      });
    }

    let rafId;
    let lastTime = performance.now();

    const draw = (t) => {
      const delta = Math.min(50, t - lastTime);
      lastTime = t;

      ctx.clearRect(0, 0, w, h);

      // Draw ashes
      for (const p of ashes) {
        p.x += p.vx * (delta * 0.06);
        p.y += p.vy * (delta * 0.06);
        p.tilt += 0.002;
        if (p.y < -10) {
          p.x = Math.random() * w;
          p.y = h + 10;
          p.alpha = Math.random() * 0.5 + 0.12;
        }
        ctx.beginPath();
        ctx.fillStyle = `rgba(0,0,0,${p.alpha * 0.6})`;
        ctx.globalCompositeOperation = 'source-over';
        ctx.ellipse(p.x, p.y, p.r, p.r * 0.7, p.tilt, 0, Math.PI * 2);
        ctx.fill();
      }

      // Draw fireflies
      for (const f of fireflies) {
        f.x += f.vx * (delta * 0.04) + Math.sin((t + f.phase) * 0.001) * 0.08;
        f.y += f.vy * (delta * 0.04) + Math.cos((t + f.phase) * 0.001) * 0.06;
        f.phase += 0.02;
        const twinkle = (Math.sin(f.phase) + 1) / 2;
        const alpha = Math.max(0.06, Math.min(1, f.alpha * (0.5 + twinkle * 0.9)));
        if (f.x < -10 || f.x > w + 10 || f.y < -10 || f.y > h + 10) {
          f.x = Math.random() * w;
          f.y = Math.random() * h;
        }

        const grad = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * 6);
        grad.addColorStop(0, `rgba(20,20,20,${alpha})`);
        grad.addColorStop(0.6, `rgba(20,20,20,${alpha * 0.22})`);
        grad.addColorStop(1, `rgba(20,20,20,0)`);
        ctx.globalCompositeOperation = 'lighter';
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r * (1 + twinkle * 0.6), 0, Math.PI * 2);
        ctx.fill();
      }

      rafId = requestAnimationFrame(draw);
    };

    const handleResize = () => {
      ratio = Math.min(window.devicePixelRatio || 1, 1.5);
      w = canvas.offsetWidth;
      h = canvas.offsetHeight;
      canvas.width = Math.max(1, Math.floor(w * ratio));
      canvas.height = Math.max(1, Math.floor(h * ratio));
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    };

    window.addEventListener('resize', handleResize);
    draw(performance.now());

    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(rafId);
    };
  }, [ashDensity, fireflyDensity]);

  return <canvas className="particles-canvas" ref={canvasRef} />;
};

export default Particles;
