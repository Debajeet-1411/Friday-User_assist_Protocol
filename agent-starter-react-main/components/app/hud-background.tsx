'use client';

import React from 'react';

export function HudBackground() {
  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden bg-[#010813] select-none">
      {/* Deep dark radial gradient background */}
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,_#021830_0%,_#010813_60%,_#000308_100%)] opacity-90" />

      {/* Custom keyframe styles for smooth sci-fi animations */}
      <style dangerouslySetInnerHTML={{ __html: `
        @keyframes hud-spin-cw {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        @keyframes hud-spin-ccw {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(-360deg); }
        }
        @keyframes hud-pulse {
          0%, 100% { opacity: 0.3; transform: scale(0.98); }
          50% { opacity: 0.8; transform: scale(1.02); }
        }
        @keyframes hud-blink {
          0%, 100% { opacity: 0.2; }
          50% { opacity: 0.9; }
        }
        @keyframes hud-wave {
          0% { stroke-dashoffset: 100; }
          100% { stroke-dashoffset: 0; }
        }
        @keyframes hud-float {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-6px); }
        }
        .animate-spin-cw-slow { animation: hud-spin-cw 40s linear infinite; }
        .animate-spin-cw-medium { animation: hud-spin-cw 25s linear infinite; }
        .animate-spin-ccw-slow { animation: hud-spin-ccw 35s linear infinite; }
        .animate-spin-ccw-fast { animation: hud-spin-ccw 15s linear infinite; }
        .animate-hud-pulse { animation: hud-pulse 4s ease-in-out infinite; }
        .animate-hud-blink { animation: hud-blink 2s ease-in-out infinite; }
        .animate-hud-float { animation: hud-float 6s ease-in-out infinite; }
      ` }} />

      {/* Main animated HUD elements container - slightly blurred as requested */}
      <div className="absolute inset-0 flex items-center justify-center blur-[2px] opacity-75">
        
        {/* CENTER RADAR & TARGETING SYSTEM */}
        <div className="relative flex items-center justify-center">
          {/* Outer Crosshairs */}
          <div className="absolute w-[700px] h-[700px] border border-[#00f0ff]/10 rounded-full flex items-center justify-center animate-hud-pulse">
            <div className="absolute w-full h-[1px] bg-gradient-to-r from-transparent via-[#00f0ff]/30 to-transparent" />
            <div className="absolute h-full w-[1px] bg-gradient-to-b from-transparent via-[#00f0ff]/30 to-transparent" />
          </div>

          {/* Rotating Ring 1 (Outer Dashed) */}
          <div className="absolute w-[550px] h-[550px] rounded-full border-2 border-dashed border-[#00f0ff]/25 animate-spin-cw-slow" />

          {/* Rotating Ring 2 (Segmented) */}
          <svg className="absolute w-[480px] h-[480px] animate-spin-ccw-slow" viewBox="0 0 480 480">
            <circle cx="240" cy="240" r="230" fill="none" stroke="#0ea5e9" strokeWidth="2" strokeDasharray="40 15 10 15 80 20" opacity="0.4" />
            <circle cx="240" cy="240" r="210" fill="none" stroke="#00f0ff" strokeWidth="1" strokeDasharray="4 8" opacity="0.5" />
          </svg>

          {/* Rotating Ring 3 (Inner Tick Marks) */}
          <svg className="absolute w-[380px] h-[380px] animate-spin-cw-medium" viewBox="0 0 380 380">
            <circle cx="190" cy="190" r="180" fill="none" stroke="#00f0ff" strokeWidth="3" strokeDasharray="1 10" opacity="0.6" />
            <circle cx="190" cy="190" r="160" fill="none" stroke="#38bdf8" strokeWidth="1.5" strokeDasharray="50 30" opacity="0.4" />
          </svg>

          {/* Rotating Ring 4 (Inner Fast Counter-Clockwise) */}
          <div className="absolute w-[280px] h-[280px] rounded-full border border-[#00f0ff]/30 animate-spin-ccw-fast flex items-center justify-center">
            <div className="w-2 h-2 rounded-full bg-[#00f0ff] absolute -top-1 shadow-[0_0_8px_#00f0ff]" />
            <div className="w-2 h-2 rounded-full bg-[#00f0ff] absolute -bottom-1 shadow-[0_0_8px_#00f0ff]" />
          </div>

          {/* Center Target Eye */}
          <div className="absolute w-[140px] h-[140px] rounded-full border border-[#00f0ff]/40 flex items-center justify-center animate-hud-pulse">
            <div className="w-[80px] h-[80px] rounded-full border border-[#00f0ff]/60 flex items-center justify-center">
              <div className="w-3 h-3 rounded-full bg-[#00f0ff] shadow-[0_0_12px_#00f0ff] animate-ping" />
              <div className="absolute w-2 h-2 rounded-full bg-[#00f0ff]" />
            </div>
          </div>
        </div>

        {/* TOP LEFT: Globe & Data Panel */}
        <div className="absolute top-12 left-12 flex items-center gap-6 animate-hud-float">
          <div className="relative w-24 h-24 border border-[#00f0ff]/40 rounded-lg p-2 flex items-center justify-center bg-[#00f0ff]/5">
            <svg className="w-16 h-16 animate-spin-cw-slow text-[#00f0ff]/70" viewBox="0 0 100 100" fill="none" stroke="currentColor" strokeWidth="1.5">
              <circle cx="50" cy="50" r="45" />
              <ellipse cx="50" cy="50" rx="45" ry="18" />
              <ellipse cx="50" cy="50" rx="18" ry="45" />
              <line x1="5" y1="50" x2="95" y2="50" />
            </svg>
            <div className="absolute -top-1 -right-1 w-2 h-2 bg-[#00f0ff]" />
            <div className="absolute -bottom-1 -left-1 w-2 h-2 bg-[#00f0ff]" />
          </div>
          <div className="flex flex-col gap-2.5 w-44">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-[#00f0ff] animate-hud-blink" />
              <div className="h-1 bg-gradient-to-r from-[#00f0ff]/80 to-transparent w-full rounded" />
            </div>
            <div className="h-1.5 bg-[#00f0ff]/30 w-3/4 rounded overflow-hidden">
              <div className="h-full bg-[#00f0ff] w-1/2 animate-hud-pulse" />
            </div>
            <div className="h-1 bg-[#00f0ff]/20 w-5/6 rounded" />
            <div className="h-1 bg-[#00f0ff]/40 w-full rounded" />
            <div className="flex justify-between text-[10px] font-mono text-[#00f0ff]/60 tracking-widest mt-1">
              <span>SYS.LOCAL</span>
              <span className="animate-hud-blink">ONLINE</span>
            </div>
          </div>
        </div>

        {/* TOP RIGHT: Circular Scanner & Meter */}
        <div className="absolute top-12 right-12 flex flex-col items-end gap-4 animate-hud-float" style={{ animationDelay: '1s' }}>
          <div className="relative w-28 h-28 flex items-center justify-center">
            <svg className="w-full h-full animate-spin-cw-medium" viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="45" fill="none" stroke="#00f0ff" strokeWidth="3" strokeDasharray="60 30" opacity="0.6" />
              <circle cx="50" cy="50" r="35" fill="none" stroke="#0ea5e9" strokeWidth="6" strokeDasharray="20 40" opacity="0.8" />
              <circle cx="50" cy="50" r="20" fill="#00f0ff" opacity="0.1" />
            </svg>
            <div className="absolute w-8 h-8 rounded-full border border-[#00f0ff] flex items-center justify-center">
              <div className="w-2 h-2 bg-[#00f0ff] rounded-full animate-ping" />
            </div>
          </div>
          <div className="flex gap-1.5">
            {[...Array(6)].map((_, i) => (
              <div
                key={i}
                className="w-3 h-3 bg-[#00f0ff]/40 border border-[#00f0ff] animate-hud-blink"
                style={{ animationDelay: `${i * 0.3}s` }}
              />
            ))}
          </div>
        </div>

        {/* MID LEFT: Hexagonal Lattice Grid */}
        <div className="absolute left-16 top-1/2 -translate-y-1/2 flex flex-col gap-8 items-center animate-hud-pulse">
          <svg className="w-28 h-32 text-[#00f0ff]/50" viewBox="0 0 100 120" fill="none" stroke="currentColor" strokeWidth="1.5">
            <polygon points="50,5 90,27 90,72 50,95 10,72 10,27" />
            <polygon points="50,25 75,40 75,70 50,85 25,70 25,40" stroke="#00f0ff" strokeWidth="1" opacity="0.7" />
            <circle cx="50" cy="50" r="4" fill="#00f0ff" />
            <line x1="50" y1="5" x2="50" y2="25" />
            <line x1="90" y1="27" x2="75" y2="40" />
            <line x1="90" y1="72" x2="75" y2="70" />
            <line x1="50" y1="95" x2="50" y2="85" />
            <line x1="10" y1="72" x2="25" y2="70" />
            <line x1="10" y1="27" x2="25" y2="40" />
          </svg>
          <div className="relative flex items-center justify-center">
            <div className="w-8 h-[1px] bg-[#00f0ff]/60" />
            <div className="h-8 w-[1px] bg-[#00f0ff]/60 absolute" />
          </div>
        </div>

        {/* MID RIGHT: Data Matrix Grid & Crosshair */}
        <div className="absolute right-16 top-1/2 -translate-y-1/2 flex flex-col gap-10 items-center">
          <div className="grid grid-cols-4 gap-2 bg-[#00f0ff]/5 p-3 rounded border border-[#00f0ff]/20">
            {[...Array(16)].map((_, i) => (
              <div
                key={i}
                className="w-2.5 h-2.5 bg-[#00f0ff] rounded-sm animate-hud-blink"
                style={{ animationDelay: `${(i % 5) * 0.4}s`, opacity: (i % 3 === 0) ? 0.8 : 0.2 }}
              />
            ))}
          </div>
          <div className="relative w-16 h-16 rounded-full border border-[#00f0ff]/50 flex items-center justify-center animate-spin-cw-slow">
            <div className="w-1.5 h-1.5 rounded-full bg-[#00f0ff]" />
            <div className="absolute w-full h-[1px] bg-[#00f0ff]/40" />
            <div className="absolute h-full w-[1px] bg-[#00f0ff]/40" />
          </div>
        </div>

        {/* BOTTOM LEFT: Sine Wave / Graph */}
        <div className="absolute bottom-12 left-12 flex flex-col gap-3 w-64 animate-hud-float" style={{ animationDelay: '2s' }}>
          <div className="flex items-center justify-between font-mono text-[11px] text-[#00f0ff]/70 tracking-wider">
            <span>FREQ.WAVE</span>
            <span className="text-[#00f0ff] animate-hud-blink">84.2 GHz</span>
          </div>
          <div className="relative h-16 border-l border-b border-[#00f0ff]/40 flex items-end p-1 bg-[#00f0ff]/5">
            <svg className="w-full h-full overflow-visible" viewBox="0 0 200 50" fill="none" stroke="#00f0ff" strokeWidth="2">
              <path d="M 0 35 Q 25 5, 50 25 T 100 20 T 150 40 T 200 15" className="animate-hud-pulse" />
              <circle cx="50" cy="25" r="3" fill="#00f0ff" className="animate-ping" />
              <circle cx="150" cy="40" r="3" fill="#00f0ff" />
              <circle cx="200" cy="15" r="3" fill="#00f0ff" />
            </svg>
          </div>
          <div className="flex gap-2">
            <div className="h-1 w-12 bg-[#00f0ff]/60 rounded" />
            <div className="h-1 w-6 bg-[#00f0ff]/30 rounded" />
            <div className="h-1 flex-1 bg-[#00f0ff]/10 rounded" />
          </div>
        </div>

        {/* BOTTOM RIGHT: Bar Charts & Mini Radar */}
        <div className="absolute bottom-12 right-12 flex items-end gap-8 animate-hud-float" style={{ animationDelay: '1.5s' }}>
          <div className="flex items-end gap-2 h-20 border-b border-[#00f0ff]/40 pb-1 px-2 bg-[#00f0ff]/5">
            {[40, 70, 30, 85, 50, 95, 60].map((val, idx) => (
              <div
                key={idx}
                className="w-2.5 bg-gradient-to-t from-[#0ea5e9] to-[#00f0ff] rounded-t animate-hud-pulse"
                style={{
                  height: `${val}%`,
                  animationDelay: `${idx * 0.25}s`,
                }}
              />
            ))}
          </div>
          <div className="relative w-20 h-20 rounded-full border border-[#00f0ff]/40 flex items-center justify-center">
            <div className="absolute inset-2 rounded-full border border-dashed border-[#00f0ff]/60 animate-spin-ccw-medium" />
            <div className="w-2 h-2 rounded-full bg-[#00f0ff] shadow-[0_0_8px_#00f0ff]" />
          </div>
        </div>

        {/* SCATTERED SCI-FI CROSSHAIRS & PLUS MARKS */}
        <div className="absolute top-1/4 left-1/3 text-[#00f0ff]/30 font-light text-2xl animate-hud-blink">+</div>
        <div className="absolute top-1/3 right-1/4 text-[#00f0ff]/30 font-light text-2xl animate-hud-blink" style={{ animationDelay: '1s' }}>+</div>
        <div className="absolute bottom-1/3 left-1/4 text-[#00f0ff]/30 font-light text-2xl animate-hud-blink" style={{ animationDelay: '2s' }}>+</div>
        <div className="absolute bottom-1/4 right-1/3 text-[#00f0ff]/30 font-light text-2xl animate-hud-blink" style={{ animationDelay: '0.5s' }}>+</div>

      </div>

      {/* FINAL OVERLAY: Darken and blur slightly more as requested ("background should also be slightly blurred out, make it slightly darker than in the image") */}
      <div className="absolute inset-0 bg-[#010813]/40 backdrop-blur-[1px] pointer-events-none" />
    </div>
  );
}
