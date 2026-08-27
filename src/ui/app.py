from __future__ import annotations

import json
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from src.core.schemas import AnswerInput, VerdictLabel, VerificationReport
from src.pipeline.orchestrator import PipelineResult, create_pipeline

st.set_page_config(page_title="Aletheia · Answer verification", page_icon="✦", layout="wide")


FIXTURES = {
    "Contradicted Python example": "fixtures/example.json",
    "Supported Python example": "fixtures/example_supported.json",
}
VERDICT_META = {
    VerdictLabel.SUPPORTED: ("Supported", "#0f9f6e", "✓"),
    VerdictLabel.CONTRADICTED: ("Contradicted", "#e85462", "×"),
    VerdictLabel.UNVERIFIABLE: ("Needs review", "#a66c12", "?"),
}


def inject_styles() -> None:
    st.markdown(
        """<style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
        :root {
            --ink:#17243d; --body:#4e5d74; --surface:#ffffff; --canvas:#f5f7fb;
            --line:#e3e8f1; --indigo:#6957e8; --deep:#121b31; --green:#0f9f6e;
            --transition: 0.3s; --spark: 1.8s; --cut: 0.1em;
        }
        .stApp { background:var(--canvas); color:var(--ink); font-family:Manrope, sans-serif; }
        .block-container { max-width:1220px; padding:2rem 2.25rem 4rem; }
        [data-testid="stSidebar"] { background:#121b31; border-right:1px solid #27334f; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] label { color:#edf2ff !important; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#aeb9d0 !important; }
        h1, h2, h3 { color:var(--ink) !important; font-family:Manrope, sans-serif !important; letter-spacing:-.04em; }
        .topbar { display:flex; justify-content:space-between; align-items:center; margin-bottom:1.35rem; }
        .brand { color:var(--ink); font-size:1.05rem; font-weight:800; letter-spacing:-.03em; }
        .brand i { display:inline-grid; place-items:center; width:1.75rem; height:1.75rem; margin-right:.55rem; border-radius:8px; color:white; background:linear-gradient(135deg,#7d6cf4,#4e9eff); font-style:normal; }
        .status-dot { color:#71809a; font-family:'DM Mono',monospace; font-size:.7rem; letter-spacing:.06em; text-transform:uppercase; }
        .status-dot b { color:var(--green); font-size:1rem; vertical-align:-.08rem; }
        .hero-shell { border:1px solid #202c4b; border-radius:18px; overflow:hidden; box-shadow:0 16px 36px rgba(20,35,65,.12); }
        .supporting-copy { color:var(--body); font-size:1rem; line-height:1.7; margin:1.25rem 0 2rem; max-width:740px; }
        .section-row { display:flex; align-items:end; justify-content:space-between; margin-bottom:1rem; }
        .eyebrow { color:#7d6cf4; font-family:'DM Mono',monospace; font-size:.7rem; font-weight:500; letter-spacing:.1em; text-transform:uppercase; }
        .section-row h2 { margin:.25rem 0 0; font-size:1.8rem; }
        .workspace-card, .guide-card, .metric-card { background:var(--surface); border:1px solid var(--line); border-radius:16px; }
        .workspace-card { padding:1.45rem; }
        .guide-card { padding:1.45rem; background:linear-gradient(155deg,#1b2848,#111a30); border-color:#223251; color:#edf2ff; min-height:100%; }
        .guide-card h3 { color:#fff !important; font-size:1.16rem; margin:.55rem 0 .75rem; }
        .guide-card p { color:#bdc8dc !important; font-size:.9rem; line-height:1.65; margin:0; }
        .guide-steps { display:grid; gap:.68rem; margin-top:1.35rem; padding-top:1.2rem; border-top:1px solid #344565; color:#dce5f8; font-family:'DM Mono',monospace; font-size:.71rem; }
        .guide-steps span { color:#93a5c9; margin-right:.65rem; }
        .stTextInput label, .stTextArea label, .stSelectbox label { color:var(--ink) !important; font-size:.84rem !important; font-weight:700 !important; }
        .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div { background:#fbfcff !important; border:1px solid #d6deeb !important; border-radius:10px !important; color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; }
        .stTextInput input::placeholder, .stTextArea textarea::placeholder { color:#8c99ad !important; -webkit-text-fill-color:#8c99ad !important; opacity:1; }
        .stTextInput input:focus, .stTextArea textarea:focus { background:white !important; border-color:#7d6cf4 !important; box-shadow:0 0 0 4px rgba(105,87,232,.12) !important; }
        .stButton > button, .stDownloadButton > button { min-height:2.7rem; border-radius:9px; border:1px solid #d5ddeb; background:white; color:var(--ink); font-weight:700; transition:transform .16s ease, box-shadow .16s ease, border-color .16s ease; }
        .stButton > button:hover, .stDownloadButton > button:hover { border-color:#8b7df0; color:#5a49d7; transform:translateY(-2px); box-shadow:0 8px 18px rgba(68,55,168,.12); }
        .metric-card { padding:1.2rem 1.25rem; min-height:142px; transition:transform .18s ease, box-shadow .18s ease; }
        .metric-card:hover { transform:translateY(-4px); box-shadow:0 14px 25px rgba(24,38,67,.1); }
        .metric-card.primary { background:linear-gradient(145deg,#1c294a,#111a30); border-color:#1c294a; }
        .metric-label { color:#71809a; font-family:'DM Mono',monospace; font-size:.68rem; letter-spacing:.08em; text-transform:uppercase; }
        .primary .metric-label { color:#aebddd; }
        .metric-value { color:var(--ink); font-size:2.5rem; font-weight:800; letter-spacing:-.07em; line-height:1; margin:.62rem 0 .45rem; }
        .primary .metric-value { color:#f7f9ff; }
        .metric-foot { color:#697891; font-size:.8rem; }
        .primary .metric-foot { color:#c2cee4; }
        .result-title { margin-top:3.4rem; }
        .stTabs [data-baseweb="tab-list"] { border-bottom:1px solid var(--line); gap:1.55rem; }
        .stTabs [data-baseweb="tab"] { color:#728098 !important; font-weight:700; padding:0 0 .75rem; transition:color .15s ease; }
        .stTabs [data-baseweb="tab"] * { color:inherit !important; }
        .stTabs [data-baseweb="tab"]:hover { color:#6957e8 !important; }
        .stTabs [aria-selected="true"] { color:var(--ink) !important; border-bottom:2px solid #6957e8; }
        [data-testid="stText"] pre { color:var(--ink) !important; background:#fff; border:1px solid var(--line); border-radius:12px; padding:1.1rem; font-family:Manrope,sans-serif !important; white-space:pre-wrap; line-height:1.65; }
        [data-testid="stExpander"] { background:white; border:1px solid var(--line); border-radius:12px; transition:border-color .16s ease, box-shadow .16s ease; }
        [data-testid="stExpander"]:hover { border-color:#bbb3f7; box-shadow:0 8px 20px rgba(36,45,81,.07); }
        .verdict { display:inline-flex; gap:.35rem; align-items:center; border-radius:999px; padding:.3rem .58rem; font-family:'DM Mono',monospace; font-size:.68rem; font-weight:500; }
        .evidence { background:#f8faff; border:1px solid #e0e6f0; border-left:3px solid #6957e8; border-radius:10px; margin:.7rem 0; padding:.8rem .9rem; color:#3c4c66; font-size:.9rem; line-height:1.55; }
        .evidence strong { color:#4e3ed2; }

        /* ══════════════════════════════════════════════════════════════════════
           SPARKLE BUTTON — exact port of UIverse.io / JkHuger
           ══════════════════════════════════════════════════════════════════════ */
        [data-testid="stFormSubmitButton"] { position: relative; }

        .sparkle-button {
            --active: 0;
            --bg:
                radial-gradient(
                    40% 50% at center 100%,
                    hsl(270 calc(var(--active) * 97%) 72% / var(--active)),
                    transparent
                ),
                radial-gradient(
                    80% 100% at center 120%,
                    hsl(260 calc(var(--active) * 97%) 70% / var(--active)),
                    transparent
                ),
                hsl(260 calc(var(--active) * 97%) calc((var(--active) * 44%) + 12%));
            background: var(--bg) !important;
            font-size: 0.95rem !important;
            font-weight: 500 !important;
            border: 0 !important;
            cursor: pointer;
            padding: 0.65em 1em !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 0.2em;
            white-space: nowrap;
            border-radius: 100px !important;
            position: relative;
            box-shadow:
                0 0 calc(var(--active) * 2.5em) calc(var(--active) * 0.8em) hsl(260 97% 61% / 0.75),
                0 0em 0 0 hsl(260 calc(var(--active) * 97%) calc((var(--active) * 50%) + 30%)) inset,
                0 -0.05em 0 0 hsl(260 calc(var(--active) * 97%) calc(var(--active) * 60%)) inset !important;
            transition: box-shadow var(--transition), scale var(--transition), background var(--transition) !important;
            scale: calc(1 + (var(--active) * 0.08));
            min-height: 2.65rem !important;
            width: 100% !important;
        }
        .sparkle-button:active { scale: 1; transition: .3s; }

        .sparkle-button:before {
            content: "";
            position: absolute;
            inset: -0.2em;
            z-index: -1;
            border: 0.25em solid hsl(260 97% 50% / 0.5);
            border-radius: 100px;
            opacity: var(--active, 0);
            transition: opacity var(--transition);
        }

        .sparkle path {
            color: hsl(0 0% calc((var(--active, 0) * 70%) + var(--base)));
            transform-box: fill-box;
            transform-origin: center;
            fill: currentColor;
            stroke: currentColor;
            animation-delay: calc((var(--transition) * 1.5) + (var(--delay) * 1s));
            animation-duration: 0.6s;
            transition: color var(--transition);
        }
        .sparkle-button:is(:hover, :focus-visible) .sparkle path { animation-name: bounce; }
        @keyframes bounce { 35%, 65% { scale: var(--scale); } }
        .sparkle path:nth-of-type(1) { --scale: 0.5;  --delay: 0.1;  --base: 40%; }
        .sparkle path:nth-of-type(2) { --scale: 1.5;  --delay: 0.2;  --base: 20%; }
        .sparkle path:nth-of-type(3) { --scale: 2.5;  --delay: 0.35; --base: 30%; }

        .spark {
            position: absolute; inset: 0; border-radius: 100px; rotate: 0deg;
            overflow: hidden; mask: linear-gradient(white, transparent 50%);
            animation: flip calc(var(--spark) * 2) infinite steps(2, end);
        }
        @keyframes flip { to { rotate: 360deg; } }
        .spark:before {
            content: ""; position: absolute; width: 200%; aspect-ratio: 1;
            top: 0%; left: 50%; z-index: -1; translate: -50% -15%; rotate: 0;
            transform: rotate(-90deg);
            opacity: calc((var(--active)) + 0.4);
            background: conic-gradient(from 0deg, transparent 0 340deg, white 360deg);
            transition: opacity var(--transition);
            animation: rotate var(--spark) linear infinite both;
        }
        .spark:after {
            content: ""; position: absolute; inset: var(--cut); border-radius: 100px;
        }
        .backdrop {
            position: absolute; inset: var(--cut);
            background: var(--bg); border-radius: 100px;
            transition: background var(--transition);
        }
        @keyframes rotate { to { transform: rotate(90deg); } }

        .particle-pen {
            position: absolute; width: 200%; aspect-ratio: 1;
            top: 50%; left: 50%; translate: -50% -50%;
            -webkit-mask: radial-gradient(white, transparent 65%);
            z-index: -1; pointer-events: none;
            opacity: var(--active, 0);
            transition: opacity var(--transition);
        }
        .particle {
            fill: white;
            width: calc(var(--size, 0.25) * 1rem); aspect-ratio: 1;
            position: absolute;
            top:  calc(var(--y) * 1%);
            left: calc(var(--x) * 1%);
            opacity: var(--alpha, 1);
            animation: float-out calc(var(--duration, 1) * 1s) calc(var(--delay) * -1s) infinite linear;
            transform-origin: var(--origin-x, 1000%) var(--origin-y, 1000%);
            z-index: -1;
            animation-play-state: var(--play-state, paused);
        }
        .particle path { fill: hsl(0 0% 90%); stroke: none; }
        .particle:nth-of-type(even) { animation-direction: reverse; }
        @keyframes float-out { to { rotate: 360deg; } }

        .text {
            translate: 2% -6%; letter-spacing: 0.01ch;
            background: linear-gradient(90deg,
                hsl(0 0% calc((var(--active) * 100%) + 65%)),
                hsl(0 0% calc((var(--active) * 100%) + 26%)));
            -webkit-background-clip: text; color: transparent;
            transition: background var(--transition);
        }
        .sparkle-button svg.sparkle { inline-size: 1.25em; translate: -25% -5%; }

        @media(max-width:800px) {
            .block-container { padding:1rem 1rem 3rem; }
            .topbar { margin-top:2.8rem; }
            .supporting-copy { font-size:.93rem; }
        }
        </style>""",
        unsafe_allow_html=True,
    )


def render_warp_hero() -> None:
    """Pure vanilla WebGL2 WarpText — no external CDN libraries required.
    Same GLSL shaders, same animation loop, same uniforms as the React WarpText component.
    """
    components.html(
        """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;overflow:hidden;background:#111a30}
#warp{position:relative;width:100%;height:100%;overflow:hidden}
#warp canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
</style>
</head>
<body>
<div id="warp" role="img" aria-label="Verify with confidence"></div>
<script>
/* ── Shaders — verbatim from WarpText.jsx ─────────────────────────────── */
var VERT_SRC = [
  '#version 300 es',
  'in vec2 aPos; in vec2 aUv; out vec2 vUv;',
  'void main(){ vUv = aUv; gl_Position = vec4(aPos, 0.0, 1.0); }'
].join('\n');

var FRAG_SRC = [
  '#version 300 es',
  'precision highp float;',
  'uniform sampler2D uTextTexture;',
  'uniform vec2  uResolution;',
  'uniform vec2  uPointer;',
  'uniform float uPointerActive;',
  'uniform float uTime;',
  'uniform float uWarpStrength;',
  'uniform float uWarpScale;',
  'uniform float uSpeed;',
  'uniform float uPointerInfluence;',
  'uniform float uPointerStrength;',
  'uniform float uRefraction;',
  'uniform float uRipple;',
  'uniform float uMotion;',
  'in vec2 vUv; out vec4 fragColor;',

  'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}',
  'float noise(vec2 p){vec2 i=floor(p);vec2 f=fract(p);vec2 u=f*f*(3.0-2.0*f);float a=hash(i),b=hash(i+vec2(1,0)),c=hash(i+vec2(0,1)),d=hash(i+vec2(1,1));return mix(mix(a,b,u.x),mix(c,d,u.x),u.y);}',
  'float fbm(vec2 p){float v=0.0,a=0.5;for(int i=0;i<4;i++){v+=a*noise(p);p*=2.02;a*=0.5;}return v;}',
  'vec4 sampleText(vec2 uv){if(uv.x<0.0||uv.x>1.0||uv.y<0.0||uv.y>1.0)return vec4(0.0);return texture(uTextTexture,uv);}',

  'void main(){',
  '  vec2 uv=vUv;',
  '  float aspect=uResolution.x/max(uResolution.y,1.0);',
  '  float time=uTime*uSpeed;',
  '  float scale=max(uWarpScale,0.001);',
  '  vec2 drift=vec2(time*0.055,-time*0.045);',
  '  float n1=fbm(uv*scale*3.1+drift);',
  '  float n2=fbm((uv+19.17)*scale*3.4-drift.yx);',
  '  vec2 ambient=(vec2(n1,n2)-0.5)*uWarpStrength*0.045*uMotion;',
  '  vec2 pointerDelta=uv-uPointer;',
  '  vec2 aspectDelta=vec2(pointerDelta.x*aspect,pointerDelta.y);',
  '  float dist=length(aspectDelta);',
  '  float radius=max(uPointerInfluence,0.001);',
  '  float t=clamp(dist/radius,0.0,1.0);',
  '  float lens=smoothstep(radius,0.0,dist)*uPointerActive;',
  '  float bulge=t*(1.0-t)*(1.0-t)*6.75*uPointerActive;',
  '  vec2 dir=dist>0.0001?vec2(aspectDelta.x/aspect,aspectDelta.y)/dist:vec2(0.0);',
  '  float rippleWave=sin(dist*28.0-time*4.2)*0.5+0.5;',
  '  float rippleRing=(rippleWave-0.5)*uRipple;',
  '  vec2 pointerWarp=-dir*bulge*uPointerStrength*0.045;',
  '  pointerWarp+=dir*rippleRing*bulge*uPointerStrength*0.016;',
  '  vec2 displaced=uv+ambient+pointerWarp;',
  '  vec2 splitDir=ambient+pointerWarp;',
  '  float splitLen=length(splitDir);',
  '  splitDir=splitLen>0.00001?splitDir/splitLen:vec2(0.7071,0.7071);',
  '  vec2 split=splitDir*uRefraction*0.16*(0.35+lens*1.65);',
  '  vec4 base=sampleText(displaced);',
  '  float r=sampleText(displaced+split).r;',
  '  float g=base.g;',
  '  float b=sampleText(displaced-split).b;',
  '  float a=max(max(sampleText(displaced+split).a,base.a),sampleText(displaced-split).a);',
  '  vec3 color=vec3(r,g,b)+lens*base.a*0.055;',
  '  fragColor=vec4(color,a);',
  '}'
].join('\n');

/* ── Text rasteriser (port of buildTextCanvas) ───────────────────────── */
var CFG = {
  text: 'Verify with\nconfidence.',
  color: '#f8f5ff',
  fontSize: 96,
  fontWeight: 800,
  fontFamily: 'Manrope, sans-serif',
  letterSpacing: -5.5,
  lineHeight: 0.92,
};

function measureLine(ctx, line, ls) {
  var chars = Array.from(line);
  return chars.reduce(function(w,c){ return w + ctx.measureText(c).width; }, 0)
       + Math.max(0, chars.length - 1) * ls;
}
function drawLine(ctx, line, x, y, ls) {
  var chars = Array.from(line);
  var cur = x - measureLine(ctx, line, ls) / 2;
  chars.forEach(function(c, i) {
    ctx.fillText(c, cur, y);
    cur += ctx.measureText(c).width + (i < chars.length - 1 ? ls : 0);
  });
}
function buildTextCanvas(w, h, dpr) {
  var tc = document.createElement('canvas');
  tc.width  = Math.max(1, Math.floor(w * dpr));
  tc.height = Math.max(1, Math.floor(h * dpr));
  var ctx = tc.getContext('2d');
  if (!ctx) return tc;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = CFG.color;
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = 'high';

  var fz = CFG.fontSize, ls = CFG.letterSpacing, lh = fz * CFG.lineHeight;
  var lines = CFG.text.split('\n');
  function setFont() { ctx.font = CFG.fontWeight + ' ' + fz + 'px ' + CFG.fontFamily; }
  setFont();

  var widest = Math.max.apply(null, lines.map(function(l){ return measureLine(ctx, l, ls); }).concat([1]));
  var blockH = Math.max(lh * lines.length, 1);
  var fit = Math.min(1, (w * 0.86) / widest, (h * 0.78) / blockH);
  if (fit < 1) { fz *= fit; ls *= fit; lh *= fit; setFont(); }

  var startY = h / 2 - (lh * (lines.length - 1)) / 2;
  lines.forEach(function(line, i) { drawLine(ctx, line, w / 2, startY + i * lh, ls); });
  return tc;
}

/* ── WebGL2 bootstrap ────────────────────────────────────────────────── */
var container = document.getElementById('warp');
var glCanvas  = document.createElement('canvas');
Object.assign(glCanvas.style, {position:'absolute',inset:'0',width:'100%',height:'100%',display:'block'});
container.appendChild(glCanvas);

var gl = glCanvas.getContext('webgl2', { alpha:true, premultipliedAlpha:false, antialias:true });
if (!gl) {
  /* WebGL2 unavailable — render plain text fallback */
  container.style.cssText = 'display:flex;align-items:center;justify-content:center;background:#111a30';
  container.innerHTML = '<div style="color:#f8f5ff;font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(2rem,8vw,5.5rem);line-height:.92;text-align:center;letter-spacing:-.06em">Verify with<br>confidence.</div>';
} else {

  /* compile helper */
  function compileShader(type, src) {
    var sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      console.error('WarpText shader error:', gl.getShaderInfoLog(sh));
      gl.deleteShader(sh); return null;
    }
    return sh;
  }
  var vs  = compileShader(gl.VERTEX_SHADER,   VERT_SRC);
  var fs  = compileShader(gl.FRAGMENT_SHADER, FRAG_SRC);
  var prog = gl.createProgram();
  gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
    console.error('WarpText link error:', gl.getProgramInfoLog(prog));
  }
  gl.useProgram(prog);

  /* ── Full-screen triangle VAO ─────────────────────────────────── */
  var vao    = gl.createVertexArray();
  gl.bindVertexArray(vao);

  var posLoc = gl.getAttribLocation(prog, 'aPos');
  var uvLoc  = gl.getAttribLocation(prog, 'aUv');

  var posBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(posLoc);
  gl.vertexAttribPointer(posLoc, 2, gl.FLOAT, false, 0, 0);

  var uvBuf  = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, uvBuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0,0, 2,0, 0,2]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(uvLoc);
  gl.vertexAttribPointer(uvLoc, 2, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(null);

  /* ── Texture ─────────────────────────────────────────────────── */
  var tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S,     gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T,     gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.bindTexture(gl.TEXTURE_2D, null);

  /* ── Uniform locations ───────────────────────────────────────── */
  var uLoc = {
    tex: gl.getUniformLocation(prog, 'uTextTexture'),
    res: gl.getUniformLocation(prog, 'uResolution'),
    ptr: gl.getUniformLocation(prog, 'uPointer'),
    pA:  gl.getUniformLocation(prog, 'uPointerActive'),
    t:   gl.getUniformLocation(prog, 'uTime'),
    wS:  gl.getUniformLocation(prog, 'uWarpStrength'),
    wSc: gl.getUniformLocation(prog, 'uWarpScale'),
    sp:  gl.getUniformLocation(prog, 'uSpeed'),
    pI:  gl.getUniformLocation(prog, 'uPointerInfluence'),
    pSt: gl.getUniformLocation(prog, 'uPointerStrength'),
    ref: gl.getUniformLocation(prog, 'uRefraction'),
    rip: gl.getUniformLocation(prog, 'uRipple'),
    mot: gl.getUniformLocation(prog, 'uMotion'),
  };

  /* set static uniforms */
  gl.uniform1i(uLoc.tex, 0);
  gl.uniform1f(uLoc.wS,  0.08);
  gl.uniform1f(uLoc.wSc, 1.7);
  gl.uniform1f(uLoc.sp,  0.55);
  gl.uniform1f(uLoc.pI,  0.42);
  gl.uniform1f(uLoc.pSt, 0.38);
  gl.uniform1f(uLoc.ref, 0.018);
  gl.uniform1f(uLoc.rip, 1.0);
  gl.uniform1f(uLoc.mot, 1.0);

  /* ── State ───────────────────────────────────────────────────── */
  var raf = 0;
  var t0  = performance.now();
  var ptr = { x:.5, y:.5, tx:.5, ty:.5, active:0, activeTarget:0 };
  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion:reduce)').matches);
  var texReady = false;

  function dpr() { return Math.min(window.devicePixelRatio || 1, 2); }

  /* ── Upload text texture ─────────────────────────────────────── */
  function uploadTexture() {
    var rect = container.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    var tc = buildTextCanvas(rect.width, rect.height, dpr());
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);   /* canvas y=0 is top; GL y=0 is bottom */
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tc);
    gl.bindTexture(gl.TEXTURE_2D, null);
    texReady = true;
  }

  /* ── Resize ──────────────────────────────────────────────────── */
  function resize() {
    var rect = container.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    var d = dpr();
    glCanvas.width  = Math.floor(rect.width  * d);
    glCanvas.height = Math.floor(rect.height * d);
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    gl.useProgram(prog);
    gl.uniform2f(uLoc.res, glCanvas.width, glCanvas.height);
    uploadTexture();
  }

  /* ── Render one frame ────────────────────────────────────────── */
  function renderFrame(now) {
    if (!texReady) { raf = requestAnimationFrame(renderFrame); return; }
    var elapsed = (now - t0) * 0.001;

    /* idle drift when pointer is away */
    var idleX = 0.5 + Math.sin(elapsed * 0.33) * 0.12;
    var idleY = 0.5 + Math.cos(elapsed * 0.27) * 0.10;
    var tX = ptr.activeTarget > 0 ? ptr.tx : idleX;
    var tY = ptr.activeTarget > 0 ? ptr.ty : idleY;
    var damp = ptr.activeTarget > 0 ? 0.12 : 0.035;

    ptr.x += (tX - ptr.x) * damp;
    ptr.y += (tY - ptr.y) * damp;
    ptr.active += ((ptr.activeTarget > 0 ? 1 : 0.18) - ptr.active) * 0.06;

    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

    gl.useProgram(prog);
    gl.bindVertexArray(vao);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, tex);

    gl.uniform2f(uLoc.ptr, ptr.x, ptr.y);
    gl.uniform1f(uLoc.pA,  reduceMotion ? ptr.active * 0.35 : ptr.active);
    gl.uniform1f(uLoc.t,   reduceMotion ? 0 : elapsed);
    gl.uniform1f(uLoc.mot, reduceMotion ? 0 : 1);

    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindVertexArray(null);

    raf = requestAnimationFrame(renderFrame);
  }

  /* ── Events ──────────────────────────────────────────────────── */
  glCanvas.addEventListener('pointermove', function(e) {
    if (e.pointerType === 'touch') return;
    var r = glCanvas.getBoundingClientRect();
    ptr.tx = (e.clientX - r.left) / r.width;
    ptr.ty = 1 - (e.clientY - r.top) / r.height;
    ptr.activeTarget = 1;
  });
  glCanvas.addEventListener('pointerleave', function() { ptr.activeTarget = 0; });

  if (window.matchMedia) {
    window.matchMedia('(prefers-reduced-motion:reduce)').addEventListener('change', function(e) {
      reduceMotion = e.matches;
    });
  }

  new ResizeObserver(resize).observe(container);

  /* First render: immediate (may use fallback font) then re-rasterise after fonts load */
  setTimeout(function() {
    resize();
    /* re-rasterise with Manrope once loaded */
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function() { uploadTexture(); });
    }
    raf = requestAnimationFrame(renderFrame);
  }, 30);
}
</script>
</body>
</html>""",
        height=320,
        scrolling=False,
    )


def inject_sparkle_button() -> None:
    """Inject a 1-px invisible iframe whose JS reaches into window.parent.document
    and restructures the Streamlit form submit button into the UIverse sparkle button.
    Works via MutationObserver so it survives Streamlit re-renders.
    """
    components.html(
        """<!doctype html>
<html>
<head><style>html,body{margin:0;padding:0;overflow:hidden;height:0}</style></head>
<body>
<script>
(function () {
  'use strict';
  var pdoc = window.parent.document;

  /* ── Sparkle SVG (inner star icon) ──────────────────────────────────── */
  var SPARKLE_SVG =
    '<svg class="sparkle" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
    + '<path d="M14.187 8.096L15 5.25L15.813 8.096C16.0231 8.83114 16.4171 9.50062 16.9577 10.0413C17.4984 10.5819 18.1679 10.9759 18.903 11.186L21.75 12L18.904 12.813C18.1689 13.0231 17.4994 13.4171 16.9587 13.9577C16.4181 14.4984 16.0241 15.1679 15.814 15.903L15 18.75L14.187 15.904C13.9769 15.1689 13.5829 14.4994 13.0423 13.9587C12.5016 13.4181 11.8321 13.0241 11.097 12.814L8.25 12L11.096 11.187C11.8311 10.9769 12.5006 10.5829 13.0413 10.0423C13.5819 9.50162 13.9759 8.83214 14.186 8.097L14.187 8.096Z" fill="black" stroke="black" stroke-linecap="round" stroke-linejoin="round"></path>'
    + '<path d="M6 14.25L5.741 15.285C5.59267 15.8785 5.28579 16.4206 4.85319 16.8532C4.42059 17.2858 3.87853 17.5927 3.285 17.741L2.25 18L3.285 18.259C3.87853 18.4073 4.42059 18.7142 4.85319 19.1468C5.28579 19.5794 5.59267 20.1215 5.741 20.715L6 21.75L6.259 20.715C6.40725 20.1216 6.71398 19.5796 7.14639 19.147C7.5788 18.7144 8.12065 18.4075 8.714 18.259L9.75 18L8.714 17.741C8.12065 17.5925 7.5788 17.2856 7.14639 16.853C6.71398 16.4204 6.40725 15.8784 6.259 15.285L6 14.25Z" fill="black" stroke="black" stroke-linecap="round" stroke-linejoin="round"></path>'
    + '<path d="M6.5 4L6.303 4.5915C6.24777 4.75718 6.15472 4.90774 6.03123 5.03123C5.90774 5.15472 5.75718 5.24777 5.5915 5.303L5 5.5L5.5915 5.697C5.75718 5.75223 5.90774 5.84528 6.03123 5.96877C6.15472 6.09226 6.24777 6.24282 6.303 6.4085L6.5 7L6.697 6.4085C6.75223 6.24282 6.84528 6.09226 6.96877 5.96877C7.09226 5.84528 7.24282 5.75223 7.4085 5.697L8 5.5L7.4085 5.303C7.24282 5.24777 7.09226 5.15472 6.96877 5.03123C6.84528 4.90774 6.75223 4.75718 6.697 4.5915L6.5 4Z" fill="black" stroke="black" stroke-linecap="round" stroke-linejoin="round"></path>'
    + '</svg>';

  /* ── Particle star path ──────────────────────────────────────────────── */
  var PPATH = 'M6.937 3.846L7.75 1L8.563 3.846C8.77313 4.58114 9.1671 5.25062 9.70774 5.79126C10.2484 6.3319 10.9179 6.72587 11.653 6.936L14.5 7.75L11.654 8.563C10.9189 8.77313 10.2494 9.1671 9.70874 9.70774C9.1681 10.2484 8.77413 10.9179 8.564 11.653L7.75 14.5L6.937 11.654C6.72687 10.9189 6.3329 10.2494 5.79226 9.70874C5.25162 9.1681 4.58214 8.77413 3.847 8.564L1 7.75L3.846 6.937C4.58114 6.72687 5.25062 6.3329 5.79126 5.79226C6.3319 5.25162 6.72587 4.58214 6.936 3.847L6.937 3.846Z';

  /* ── 18 orbital particles — sizes and positions matching UIverse demo ── */
  var PARTICLES = [
    {x:50, y:9,  size:0.40, alpha:1.0, dur:5.0, delay:0.3, ox:'50%', oy:'50%'},
    {x:67, y:13, size:0.30, alpha:0.7, dur:4.0, delay:0.8, ox:'40%', oy:'55%'},
    {x:82, y:25, size:0.20, alpha:0.9, dur:6.0, delay:1.5, ox:'30%', oy:'65%'},
    {x:91, y:43, size:0.35, alpha:0.6, dur:3.5, delay:0.2, ox:'20%', oy:'55%'},
    {x:91, y:61, size:0.25, alpha:0.8, dur:5.0, delay:1.1, ox:'20%', oy:'40%'},
    {x:82, y:76, size:0.30, alpha:1.0, dur:4.5, delay:0.6, ox:'28%', oy:'30%'},
    {x:67, y:87, size:0.20, alpha:0.7, dur:3.0, delay:1.4, ox:'40%', oy:'22%'},
    {x:50, y:91, size:0.40, alpha:0.9, dur:5.5, delay:0.4, ox:'52%', oy:'20%'},
    {x:33, y:87, size:0.15, alpha:0.6, dur:4.0, delay:1.2, ox:'62%', oy:'24%'},
    {x:18, y:76, size:0.35, alpha:0.8, dur:3.5, delay:0.7, ox:'72%', oy:'32%'},
    {x:9,  y:61, size:0.25, alpha:1.0, dur:5.0, delay:0.1, ox:'80%', oy:'45%'},
    {x:9,  y:43, size:0.30, alpha:0.7, dur:4.5, delay:1.6, ox:'80%', oy:'58%'},
    {x:18, y:25, size:0.20, alpha:0.9, dur:3.0, delay:0.5, ox:'72%', oy:'68%'},
    {x:33, y:13, size:0.15, alpha:0.5, dur:6.0, delay:1.3, ox:'60%', oy:'76%'},
    {x:58, y:20, size:0.25, alpha:0.7, dur:4.0, delay:0.9, ox:'45%', oy:'75%'},
    {x:75, y:52, size:0.20, alpha:0.8, dur:5.0, delay:0.2, ox:'25%', oy:'48%'},
    {x:42, y:78, size:0.30, alpha:0.6, dur:3.5, delay:1.5, ox:'56%', oy:'22%'},
    {x:25, y:50, size:0.35, alpha:0.9, dur:4.0, delay:0.8, ox:'75%', oy:'48%'}
  ];

  function createParticlePen() {
    var ns  = 'http://www.w3.org/2000/svg';
    var pen = pdoc.createElement('span');
    pen.className = 'particle-pen';
    pen.setAttribute('aria-hidden', 'true');
    pen.style.setProperty('--active',     '0');
    pen.style.setProperty('--play-state', 'paused');

    PARTICLES.forEach(function (p) {
      var svg  = pdoc.createElementNS(ns, 'svg');
      svg.setAttribute('class',   'particle');
      svg.setAttribute('viewBox', '0 0 15 15');
      svg.setAttribute('fill',    'none');
      /* set all CSS custom properties inline so they override the sheet defaults */
      svg.style.cssText =
        '--x:'        + p.x        + ';' +
        '--y:'        + p.y        + ';' +
        '--size:'     + p.size     + ';' +
        '--alpha:'    + p.alpha    + ';' +
        '--duration:' + p.dur      + ';' +
        '--delay:'    + p.delay    + ';' +
        '--origin-x:' + p.ox       + ';' +
        '--origin-y:' + p.oy       + ';';

      var path = pdoc.createElementNS(ns, 'path');
      path.setAttribute('d',                PPATH);
      path.setAttribute('fill',             'black');
      path.setAttribute('stroke',           'black');
      path.setAttribute('stroke-linecap',   'round');
      path.setAttribute('stroke-linejoin',  'round');
      svg.appendChild(path);
      pen.appendChild(svg);
    });
    return pen;
  }

  function sparkleify(wrapper) {
    var btn = wrapper.querySelector('button');
    /* guard: if our .spark child already exists, skip */
    if (!btn || btn.querySelector('.spark')) return;

    /* capture original button label before clearing */
    var label = (btn.textContent || '').trim() || '\u2756  Generate evidence review';

    /* add sparkle-button class and CSS custom props */
    btn.classList.add('sparkle-button');
    btn.style.setProperty('--active', '0');

    /* rebuild button interior */
    btn.innerHTML = '';

    var spark    = pdoc.createElement('span');  spark.className = 'spark';
    var backdrop = pdoc.createElement('span');  backdrop.className = 'backdrop';
    btn.appendChild(spark);
    btn.appendChild(backdrop);
    btn.insertAdjacentHTML('beforeend', SPARKLE_SVG);

    var textSpan = pdoc.createElement('span');
    textSpan.className   = 'text';
    textSpan.textContent = label;
    btn.appendChild(textSpan);

    /* attach the floating particle pen inside the wrapper (sibling to button) */
    wrapper.style.position = 'relative';
    var pen = createParticlePen();
    wrapper.appendChild(pen);

    /* toggle --active via pointer events (mirrors CSS :has() / ~ fallback) */
    function setActive(val) {
      btn.style.setProperty('--active', val);
      pen.style.setProperty('--active', val);
      pen.style.setProperty('--play-state', val === '1' ? 'running' : 'paused');
    }
    btn.addEventListener('pointerenter', function () { setActive('1'); });
    btn.addEventListener('pointerleave', function () { setActive('0'); });
    btn.addEventListener('blur',         function () { setActive('0'); });
  }

  /* ── Watch for Streamlit re-renders that recreate the button ─────────── */
  var observer = new MutationObserver(function () {
    var wrapper = pdoc.querySelector('[data-testid="stFormSubmitButton"]');
    if (wrapper) sparkleify(wrapper);
  });
  observer.observe(pdoc.body, { childList: true, subtree: true });

  /* initial pass */
  var wrapper = pdoc.querySelector('[data-testid="stFormSubmitButton"]');
  if (wrapper) sparkleify(wrapper);
})();
</script>
</body>
</html>""",
        height=1,
        scrolling=False,
    )


@st.cache_resource
def get_pipeline() -> object:
    return create_pipeline(retriever_type="local", classifier_type="heuristic")


def run_review(answer_input: AnswerInput) -> None:
    with st.spinner("Verifying claims against the local evidence corpus…"):
        st.session_state.result   = get_pipeline().run(answer_input)
        st.session_state.question = answer_input.question


def safe_file_stem(question: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", question).strip("_")[:40]
    return stem or "aletheia_review"


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown("## Aletheia")
        st.caption("Evidence-first answer verification")
        st.divider()
        mode = st.radio("REVIEW MODE", ("Compose", "Examples", "Import"))
        st.divider()
        st.markdown("**About this review**")
        st.caption("Aletheia uses the bundled reference corpus. A claim without matching evidence is flagged for review, not declared false.")
        if "result" in st.session_state and st.button("New review", use_container_width=True):
            st.session_state.pop("result", None)
            st.session_state.pop("question", None)
            st.rerun()
    return mode


def render_input(mode: str) -> None:
    form_col, guide_col = st.columns([1.72, 0.78], gap="large")
    with form_col:
        st.markdown('<div class="workspace-card">', unsafe_allow_html=True)
        st.markdown('<div class="eyebrow">01 / Create review</div><h2>Bring an answer into review</h2>', unsafe_allow_html=True)
        if mode == "Compose":
            with st.form("review_form"):
                question  = st.text_input("Original question", placeholder="What was the answer responding to?")
                answer    = st.text_area("Answer to verify", height=190, placeholder="Paste the AI answer here. We will isolate factual claims and compare them with available evidence.")
                context   = st.text_area("Context (optional)", height=72, placeholder="Requirements, source notes, or useful context…")
                submitted = st.form_submit_button("✦  Generate evidence review")
            if submitted:
                if question.strip() and answer.strip():
                    run_review(AnswerInput(question=question.strip(), answer=answer.strip(), context=context.strip() or None))
                    st.rerun()
                st.error("Please provide both the original question and the answer.")
        elif mode == "Examples":
            choice  = st.selectbox("Choose a scenario", FIXTURES)
            example = json.loads(Path(FIXTURES[choice]).read_text(encoding="utf-8"))
            st.text_area("Answer preview", example["answer"], height=160, disabled=True)
            if st.button("Use this example", type="primary", use_container_width=True):
                run_review(AnswerInput.from_dict(example))
                st.rerun()
        else:
            file = st.file_uploader("Import AnswerInput JSON", type="json")
            if file:
                try:
                    answer_input = AnswerInput.from_dict(json.load(file))
                    st.success("Valid input. Ready to verify.")
                    if st.button("Verify imported answer", type="primary", use_container_width=True):
                        run_review(answer_input)
                        st.rerun()
                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    st.error(f"The file is not a valid answer input: {error}")
        st.markdown("</div>", unsafe_allow_html=True)
    with guide_col:
        st.markdown("""<div class="guide-card"><div class="eyebrow" style="color:#a99bff">HOW IT WORKS</div><h3>Evidence, not guesswork.</h3><p>Each factual claim is checked against the configured corpus, then given a clear verdict and an auditable rationale.</p><div class="guide-steps"><div><span>01</span>EXTRACT CLAIMS</div><div><span>02</span>RETRIEVE EVIDENCE</div><div><span>03</span>ASSESS VERDICTS</div><div><span>04</span>EXPORT AUDIT</div></div></div>""", unsafe_allow_html=True)


def render_metrics(result: PipelineResult) -> None:
    metrics = result.metrics
    data = [
        ("Integrity score",  f"{metrics.integrity_score:.0%}",       "Estimated answer reliability",            True),
        ("Claims reviewed",  str(metrics.total_claims),               f"{metrics.supported_claims} supported",   False),
        ("Contradictions",   str(metrics.contradicted_claims),        f"{metrics.contradicted_ratio:.0%} of claims", False),
        ("Needs review",     str(metrics.unverifiable_claims),        f"{metrics.average_confidence:.0%} avg confidence", False),
    ]
    for column, (label, value, foot, primary) in zip(st.columns(4), data, strict=True):
        with column:
            card_class = "metric-card primary" if primary else "metric-card"
            st.markdown(f'<div class="{card_class}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-foot">{foot}</div></div>', unsafe_allow_html=True)


def verdict_badge(label: VerdictLabel) -> str:
    text, color, icon = VERDICT_META[label]
    return f'<span class="verdict" style="color:{color};background:{color}16">{icon} {text}</span>'


def render_claims(report: VerificationReport) -> None:
    verdicts = {item.claim_id: item for item in report.verdicts}
    evidence = {item.id: item for item in report.evidence}
    for index, claim in enumerate(report.claims, 1):
        verdict = verdicts.get(claim.id)
        if verdict is None:
            continue
        name = f"{index:02d}  ·  {claim.text[:100]}{'…' if len(claim.text) > 100 else ''}"
        with st.expander(name, expanded=index == 1):
            st.markdown(verdict_badge(verdict.label), unsafe_allow_html=True)
            st.markdown(f"### {claim.text}")
            st.caption(f"{claim.claim_type.title()} claim · {verdict.confidence:.0%} confidence")
            st.write(verdict.reasoning)
            for evidence_id in verdict.evidence_ids:
                item = evidence.get(evidence_id)
                if item:
                    title = item.metadata.get("title") or item.doc_id or item.source
                    st.markdown(f'<div class="evidence"><strong>{title}</strong> · {item.source} · relevance {item.retrieval_score:.0%}<br>{item.text}</div>', unsafe_allow_html=True)


def render_results(result: PipelineResult, question: str) -> None:
    st.markdown('<div class="result-title"><div class="eyebrow">02 / Review output</div><div class="section-row"><h2>Verification results</h2><div class="status-dot"><b>●</b> review complete</div></div></div>', unsafe_allow_html=True)
    render_metrics(result)
    st.markdown("<br>", unsafe_allow_html=True)
    summary, ledger, revision, export = st.tabs(["Summary", "Claim ledger", "Suggested revision", "Export"])
    with summary:
        st.subheader("Review summary")
        st.text(result.audit_report.summary)
    with ledger:
        render_claims(result.verification_report)
    with revision:
        st.subheader("Evidence-informed revision")
        st.info(result.correction.corrected_answer)
        if result.correction.corrections:
            st.json(result.correction.corrections)
    with export:
        st.subheader("Download the audit trail")
        stem = safe_file_stem(question)
        audit_col, raw_col = st.columns(2)
        with audit_col:
            st.download_button("Download audit package",       result.audit_report.to_json(),        f"{stem}_audit.json",        "application/json", use_container_width=True)
        with raw_col:
            st.download_button("Download verification data",   result.verification_report.to_json(), f"{stem}_verification.json", "application/json", use_container_width=True)


def main() -> None:
    inject_styles()
    mode = render_sidebar()

    # ── topbar ────────────────────────────────────────────────────────────
    st.markdown('<div class="topbar"><div class="brand"><i>✦</i>Aletheia</div><div class="status-dot"><b>●</b> Local corpus active</div></div>', unsafe_allow_html=True)

    # ── hero: full OGL WarpText ───────────────────────────────────────────
    st.markdown('<div class="hero-shell">', unsafe_allow_html=True)
    render_warp_hero()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<p class="supporting-copy">Aletheia turns an AI answer into a traceable decision: which claims are backed by evidence, which conflict with it, and which still need a human review.</p>', unsafe_allow_html=True)

    # ── input panel ───────────────────────────────────────────────────────
    render_input(mode)

    # ── sparkle-button injection (runs after form is in DOM) ──────────────
    inject_sparkle_button()

    # ── results ───────────────────────────────────────────────────────────
    if "result" in st.session_state:
        render_results(st.session_state.result, st.session_state.question)


if __name__ == "__main__":
    main()
