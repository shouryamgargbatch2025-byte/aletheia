import React, { useEffect, useRef } from 'react';

export default function MatrixRain({
  opacity = 0.28,
  fontSize = 14,
  color = '#10b981', // Matrix Emerald
  headColor = '#ffffff', // Bright white/cyan lead drip
  speed = 1.0,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationFrameId;
    let width = (canvas.width = canvas.parentElement.offsetWidth);
    let height = (canvas.height = canvas.parentElement.offsetHeight);

    // Characters: Matrix Katakana + Hex + Greek logic symbols + Binary
    const chars =
      '01010101XYZVERIFYAUDIT0123456789ABCDEF' +
      'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン' +
      'λξπΩΨΣ∆∇⊕⊗';

    const charArray = chars.split('');
    let columns = Math.floor(width / fontSize);
    let drops = Array.from({ length: columns }, () => Math.floor(Math.random() * -50));
    let speeds = Array.from({ length: columns }, () => (0.6 + Math.random() * 0.8) * speed);

    const handleResize = () => {
      if (!canvas.parentElement) return;
      width = canvas.width = canvas.parentElement.offsetWidth;
      height = canvas.height = canvas.parentElement.offsetHeight;
      columns = Math.floor(width / fontSize);
      drops = Array.from({ length: columns }, () => Math.floor(Math.random() * -50));
      speeds = Array.from({ length: columns }, () => (0.6 + Math.random() * 0.8) * speed);
    };

    const resizeObserver = new ResizeObserver(handleResize);
    resizeObserver.observe(canvas.parentElement);

    let lastTime = performance.now();
    const fpsInterval = 1000 / 30; // 30 FPS smooth matrix drip

    const draw = (currentTime) => {
      animationFrameId = requestAnimationFrame(draw);

      const elapsed = currentTime - lastTime;
      if (elapsed < fpsInterval) return;
      lastTime = currentTime - (elapsed % fpsInterval);

      // Semi-transparent fade background creates dripping light trails
      ctx.fillStyle = 'rgba(7, 10, 18, 0.12)';
      ctx.fillRect(0, 0, width, height);

      ctx.font = `${fontSize}px 'VT323', monospace`;

      for (let i = 0; i < drops.length; i++) {
        const char = charArray[Math.floor(Math.random() * charArray.length)];
        const x = i * fontSize;
        const y = drops[i] * fontSize;

        if (y > 0 && y < height + fontSize) {
          // Lead dripping head is bright
          ctx.fillStyle = headColor;
          ctx.shadowBlur = 8;
          ctx.shadowColor = color;
          ctx.fillText(char, x, y);

          // Trailing shadow
          ctx.fillStyle = color;
          ctx.shadowBlur = 0;
          ctx.fillText(char, x, y - fontSize);
        }

        // Reset drop to top with randomized delay when it hits bottom
        if (y > height && Math.random() > 0.975) {
          drops[i] = 0;
          speeds[i] = (0.6 + Math.random() * 0.8) * speed;
        }

        drops[i] += speeds[i];
      }
    };

    animationFrameId = requestAnimationFrame(draw);

    return () => {
      cancelAnimationFrame(animationFrameId);
      resizeObserver.disconnect();
    };
  }, [fontSize, color, headColor, speed]);

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 w-full h-full pointer-events-none transition-opacity duration-1000"
      style={{ opacity }}
    />
  );
}
