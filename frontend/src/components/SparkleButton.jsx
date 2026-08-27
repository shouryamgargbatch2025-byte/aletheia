import React from 'react';
import './SparkleButton.css';

const PARTICLES = [
  { x: 50, y: 9,  size: 0.35, alpha: 1.0, dur: 5.0, delay: 0.3, ox: '50%', oy: '50%' },
  { x: 67, y: 13, size: 0.28, alpha: 0.7, dur: 4.0, delay: 0.8, ox: '40%', oy: '55%' },
  { x: 82, y: 25, size: 0.20, alpha: 0.9, dur: 6.0, delay: 1.5, ox: '30%', oy: '65%' },
  { x: 91, y: 43, size: 0.30, alpha: 0.6, dur: 3.5, delay: 0.2, ox: '20%', oy: '55%' },
  { x: 91, y: 61, size: 0.22, alpha: 0.8, dur: 5.0, delay: 1.1, ox: '20%', oy: '40%' },
  { x: 82, y: 76, size: 0.28, alpha: 1.0, dur: 4.5, delay: 0.6, ox: '28%', oy: '30%' },
  { x: 67, y: 87, size: 0.20, alpha: 0.7, dur: 3.0, delay: 1.4, ox: '40%', oy: '22%' },
  { x: 50, y: 91, size: 0.35, alpha: 0.9, dur: 5.5, delay: 0.4, ox: '52%', oy: '20%' },
  { x: 33, y: 87, size: 0.15, alpha: 0.6, dur: 4.0, delay: 1.2, ox: '62%', oy: '24%' },
  { x: 18, y: 76, size: 0.30, alpha: 0.8, dur: 3.5, delay: 0.7, ox: '72%', oy: '32%' },
  { x: 9,  y: 61, size: 0.22, alpha: 1.0, dur: 5.0, delay: 0.1, ox: '80%', oy: '45%' },
  { x: 9,  y: 43, size: 0.28, alpha: 0.7, dur: 4.5, delay: 1.6, ox: '80%', oy: '58%' },
  { x: 18, y: 25, size: 0.20, alpha: 0.9, dur: 3.0, delay: 0.5, ox: '72%', oy: '68%' },
  { x: 33, y: 13, size: 0.15, alpha: 0.5, dur: 6.0, delay: 1.3, ox: '60%', oy: '76%' },
  { x: 58, y: 20, size: 0.22, alpha: 0.7, dur: 4.0, delay: 0.9, ox: '45%', oy: '75%' },
  { x: 75, y: 52, size: 0.20, alpha: 0.8, dur: 5.0, delay: 0.2, ox: '25%', oy: '48%' },
  { x: 42, y: 78, size: 0.28, alpha: 0.6, dur: 3.5, delay: 1.5, ox: '56%', oy: '22%' },
  { x: 25, y: 50, size: 0.30, alpha: 0.9, dur: 4.0, delay: 0.8, ox: '75%', oy: '48%' },
];

const PPATH =
  'M6.937 3.846L7.75 1L8.563 3.846C8.77313 4.58114 9.1671 5.25062 9.70774 5.79126C10.2484 6.3319 10.9179 6.72587 11.653 6.936L14.5 7.75L11.654 8.563C10.9189 8.77313 10.2494 9.1671 9.70874 9.70774C9.1681 10.2484 8.77413 10.9179 8.564 11.653L7.75 14.5L6.937 11.654C6.72687 10.9189 6.3329 10.2494 5.79226 9.70874C5.25162 9.1681 4.58214 8.77413 3.847 8.564L1 7.75L3.846 6.937C4.58114 6.72687 5.25062 6.3329 5.79126 5.79226C6.3319 5.25162 6.72587 4.58214 6.936 3.847L6.937 3.846Z';

export default function SparkleButton({
  children = 'Generate evidence review',
  onClick,
  disabled = false,
  type = 'button',
  className = '',
  style = {},
}) {
  return (
    <div className={`sp inline-block ${className}`.trim()} style={style}>
      <button
        type={type}
        className="sparkle-button"
        onClick={onClick}
        disabled={disabled}
      >
        <span className="spark" />
        <span className="backdrop" />
        <svg
          className="sparkle"
          viewBox="0 0 24 24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <path
            d="M14.187 8.096L15 5.25L15.813 8.096C16.0231 8.83114 16.4171 9.50062 16.9577 10.0413C17.4984 10.5819 18.1679 10.9759 18.903 11.186L21.75 12L18.904 12.813C18.1689 13.0231 17.4994 13.4171 16.9587 13.9577C16.4181 14.4984 16.0241 15.1679 15.814 15.903L15 18.75L14.187 15.904C13.9769 15.1689 13.5829 14.4994 13.0423 13.9587C12.5016 13.4181 11.8321 13.0241 11.097 12.814L8.25 12L11.096 11.187C11.8311 10.9769 12.5006 10.5829 13.0413 10.0423C13.5819 9.50162 13.9759 8.83214 14.186 8.097L14.187 8.096Z"
            fill="black"
            stroke="black"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M6 14.25L5.741 15.285C5.59267 15.8785 5.28579 16.4206 4.85319 16.8532C4.42059 17.2858 3.87853 17.5927 3.285 17.741L2.25 18L3.285 18.259C3.87853 18.4073 4.42059 18.7142 4.85319 19.1468C5.28579 19.5794 5.59267 20.1215 5.741 20.715L6 21.75L6.259 20.715C6.40725 20.1216 6.71398 19.5796 7.14639 19.147C7.5788 18.7144 8.12065 18.4075 8.714 18.259L9.75 18L8.714 17.741C8.12065 17.5925 7.5788 17.2856 7.14639 16.853C6.71398 16.4204 6.40725 15.8784 6.259 15.285L6 14.25Z"
            fill="black"
            stroke="black"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M6.5 4L6.303 4.5915C6.24777 4.75718 6.15472 4.90774 6.03123 5.03123C5.90774 5.15472 5.75718 5.24777 5.5915 5.303L5 5.5L5.5915 5.697C5.75718 5.75223 5.90774 5.84528 6.03123 5.96877C6.15472 6.09226 6.24777 6.24282 6.303 6.4085L6.5 7L6.697 6.4085C6.75223 6.24282 6.84528 6.09226 6.96877 5.96877C7.09226 5.84528 7.24282 5.75223 7.4085 5.697L8 5.5L7.4085 5.303C7.24282 5.24777 7.09226 5.15472 6.96877 5.03123C6.84528 4.90774 6.75223 4.75718 6.697 4.5915L6.5 4Z"
            fill="black"
            stroke="black"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <span className="text">{children}</span>
      </button>

      <div className="bodydrop" />

      <span aria-hidden="true" className="particle-pen">
        {PARTICLES.map((p, idx) => (
          <svg
            key={idx}
            className="particle"
            viewBox="0 0 15 15"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            style={{
              '--x': p.x,
              '--y': p.y,
              '--size': p.size,
              '--alpha': p.alpha,
              '--duration': p.dur,
              '--delay': p.delay,
              '--origin-x': p.ox,
              '--origin-y': p.oy,
            }}
          >
            <path
              d={PPATH}
              fill="black"
              stroke="black"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        ))}
      </span>
    </div>
  );
}
