import React from 'react';
import WarpText from './WarpText';
import MatrixRain from './MatrixRain';

export default function HeroSection() {
  return (
    <section className="relative w-full rounded-2xl overflow-hidden border border-slate-800/90 bg-[#070b14] shadow-2xl shadow-indigo-950/30">
      {/* 1. Matrix Digital Rain Dripping Background */}
      <MatrixRain opacity={0.32} fontSize={15} color="#22c55e" headColor="#86efac" speed={0.9} />

      {/* 2. Radial vignette and ambient glows to soften edges */}
      <div className="absolute inset-0 pointer-events-none bg-gradient-to-b from-transparent via-[#070b14]/40 to-[#070b14]/90" />
      <div className="absolute -top-24 left-1/2 -translate-x-1/2 w-[600px] h-[300px] bg-emerald-600/10 blur-[110px] rounded-full pointer-events-none" />
      <div className="absolute top-1/2 left-1/4 w-[300px] h-[200px] bg-indigo-600/10 blur-[90px] rounded-full pointer-events-none" />

      {/* 3. Native WebGL WarpText Hero Heading & Supporting Copy */}
      <div className="relative z-10 w-full py-4 flex flex-col items-center justify-center">
        <WarpText
          text="Verify with confidence."
          color="#f8f5ff"
          warpStrength={0.08}
          warpScale={1.7}
          speed={0.55}
          pointerInfluence={0.42}
          pointerStrength={0.38}
          refraction={0.018}
          ripple={true}
          fontSize={108}
          fontWeight={800}
          style={{ height: '260px', width: '100%' }}
          fontFamily="'Manrope', sans-serif"
          letterSpacing={-0.06}
          lineHeight={0.9}
        />

        <p className="max-w-2xl mx-auto text-center text-slate-300/90 text-sm sm:text-base px-4 -mt-2 mb-2 font-normal leading-relaxed drop-shadow-sm">
          Aletheia decomposes AI-generated text into factual claims, retrieves verifiable evidence from your local corpus, and produces an auditable verification breakdown with suggested revisions.
        </p>
      </div>
    </section>
  );
}
