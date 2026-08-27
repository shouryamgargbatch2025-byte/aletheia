import React from 'react';
import './UiverseLoader.css';

export default function UiverseLoader({
  size = 1,
  label = 'EXTRACTING CLAIMS & RETRIEVING EVIDENCE...',
}) {
  return (
    <div className="uiverse-loader-container">
      {/* From Uiverse.io by andrew-manzyk */}
      <div className="loader" style={{ '--size': size }}>
        <svg width="100" height="100" viewBox="0 0 100 100">
          <defs>
            <mask id="clipping">
              <polygon points="0,0 100,0 100,100 0,100" fill="black" />
              <polygon points="25,25 75,25 50,75" fill="white" />
              <polygon points="50,25 75,75 25,75" fill="white" />
              <polygon points="35,35 65,35 50,65" fill="white" />
              <polygon points="35,35 65,35 50,65" fill="white" />
              <polygon points="35,35 65,35 50,65" fill="white" />
              <polygon points="35,35 65,35 50,65" fill="white" />
            </mask>
          </defs>
        </svg>
        <div className="box" />
      </div>

      {label && (
        <div className="flex flex-col items-center space-y-1 text-center font-mono">
          <span
            style={{ fontFamily: "'VT323', monospace" }}
            className="text-xl tracking-widest text-amber-300 drop-shadow-[0_0_8px_rgba(245,158,11,0.5)] animate-pulse"
          >
            {label}
          </span>
          <span className="text-[11px] text-slate-400 font-mono tracking-wider uppercase">
            [ Running RAG Entailment Classifier ]
          </span>
        </div>
      )}
    </div>
  );
}
