"""Futuristic Streamlit design system — CSS, color palette, SVG logo, and UI helpers."""

from __future__ import annotations

import streamlit as st
from typing import Literal

# ---------------------------------------------------------------------------
# Color palette — bright futuristic dark navy / neon red / electric blue
# ---------------------------------------------------------------------------
COLORS = {
    "bg":              "#0F172A",
    "bg_secondary":    "#111827",
    "content":         "#172033",
    "surface":         "#1E293B",
    "surface_light":   "#243047",
    "sidebar":         "#0B1120",
    "hover":           "#26344D",
    "border":          "rgba(148,163,184,0.20)",
    "border_accent":   "rgba(255,59,92,0.18)",
    "text_primary":    "#F8FAFC",
    "text_secondary":  "#CBD5E1",
    "text_muted":      "#94A3B8",
    "red":             "#FF3B5C",
    "red_bright":      "#FF5A6F",
    "blue":            "#38BDF8",
    "cyan":            "#22D3EE",
    "purple":          "#A78BFA",
    "green":           "#34D399",
    "orange":          "#FBBF24",
    "glow_red":        "rgba(255,59,92,0.10)",
    "glow_blue":       "rgba(56,189,248,0.12)",
}

PALETTE_NEON = [
    "#FF3B5C", "#38BDF8", "#22D3EE", "#A78BFA",
    "#34D399", "#FBBF24", "#F472B6", "#34D399",
]


# ---------------------------------------------------------------------------
# Inline SVG logo — "AI" monogram with upward chart + neural nodes
# ---------------------------------------------------------------------------
_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">
  <defs>
    <linearGradient id="g1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF3B5C"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
    <filter id="glow">
      <feGaussianBlur stdDeviation="1.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="2" y="2" width="44" height="44" rx="10" fill="#1E293B" stroke="url(#g1)" stroke-width="1.2" opacity="0.95"/>
  <text x="14" y="28" font-family="Inter,sans-serif" font-size="16" font-weight="700" fill="url(#g1)" filter="url(#glow)">AI</text>
  <line x1="28" y1="32" x2="28" y2="16" stroke="#38BDF8" stroke-width="1.8" stroke-linecap="round" opacity="0.8"/>
  <line x1="33" y1="32" x2="33" y2="20" stroke="#22D3EE" stroke-width="1.8" stroke-linecap="round" opacity="0.8"/>
  <line x1="38" y1="32" x2="38" y2="12" stroke="#FF3B5C" stroke-width="1.8" stroke-linecap="round" opacity="0.85"/>
  <polyline points="28,32 33,28 38,20" fill="none" stroke="#A78BFA" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>
  <circle cx="28" cy="14" r="1.5" fill="#38BDF8" opacity="0.85"/>
  <circle cx="33" cy="18" r="1.5" fill="#22D3EE" opacity="0.85"/>
  <circle cx="38" cy="10" r="1.5" fill="#FF3B5C" opacity="0.9"/>
  <circle cx="28" cy="32" r="2" fill="#1E293B" stroke="#38BDF8" stroke-width="1"/>
  <circle cx="33" cy="28" r="2" fill="#1E293B" stroke="#22D3EE" stroke-width="1"/>
  <circle cx="38" cy="20" r="2" fill="#1E293B" stroke="#FF3B5C" stroke-width="1"/>
</svg>"""


# ---------------------------------------------------------------------------
# Global CSS — futuristic dark navy theme (polished + responsive)
# ---------------------------------------------------------------------------
_GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg:             #0F172A;
    --bg-secondary:   #111827;
    --content:        #172033;
    --surface:        #1E293B;
    --surface-lt:     #243047;
    --sidebar-bg:     #0B1120;
    --hover:          #26344D;
    --border:         rgba(148,163,184,0.20);
    --border-accent:  rgba(255,59,92,0.18);
    --text:           #F8FAFC;
    --text-sec:       #CBD5E1;
    --text-muted:     #94A3B8;
    --red:            #FF3B5C;
    --red-bright:     #FF5A6F;
    --blue:           #38BDF8;
    --cyan:           #22D3EE;
    --purple:         #A78BFA;
    --green:          #34D399;
    --orange:         #FBBF24;
}

/* ═══════════════════════════════════════════════════════════════════════
   Background
   ═══════════════════════════════════════════════════════════════════════ */
.stApp {
    background: radial-gradient(circle at top right, rgba(56,189,248,0.08) 0%, transparent 30%),
                radial-gradient(circle at bottom left, rgba(255,59,92,0.08) 0%, transparent 30%),
                radial-gradient(circle at 50% 50%, rgba(167,139,250,0.04) 0%, transparent 40%),
                #0F172A !important;
}
.stApp > header { background: transparent !important; }
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(148,163,184,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148,163,184,0.03) 1px, transparent 1px);
    background-size: 60px 60px;
    pointer-events: none;
    z-index: 0;
}

/* ═══════════════════════════════════════════════════════════════════════
   Layout
   ═══════════════════════════════════════════════════════════════════════ */
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* ═══════════════════════════════════════════════════════════════════════
   Typography
   ═══════════════════════════════════════════════════════════════════════ */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif !important;
    color: var(--text) !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Sidebar
   ═══════════════════════════════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1120 0%, #111827 100%) !important;
    border-right: 1px solid rgba(255,59,92,0.15) !important;
}
section[data-testid="stSidebar"]::after {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 1px;
    height: 100%;
    background: linear-gradient(180deg, transparent, rgba(56,189,248,0.25), rgba(255,59,92,0.25), transparent);
    pointer-events: none;
}
section[data-testid="stSidebar"] .stMarkdown { color: #CBD5E1 !important; }
section[data-testid="stSidebar"] .stMarkdown p { color: #CBD5E1 !important; }
section[data-testid="stSidebar"] .stRadio > div { gap: 2px; }
section[data-testid="stSidebar"] .stRadio > div > label {
    background: rgba(255,255,255,0.03);
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 9px 14px;
    margin: 2px 0;
    color: #CBD5E1;
    transition: all 0.25s ease;
}
section[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: rgba(56,189,248,0.10);
    border-color: rgba(56,189,248,0.20);
    color: #F8FAFC;
}
section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
    background: rgba(255,59,92,0.12);
    border-left: 3px solid var(--red);
    border-color: rgba(255,59,92,0.25);
    color: #FFFFFF;
}
section[data-testid="stSidebar"] hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,59,92,0.18), transparent);
    margin: 14px 0;
}
section[data-testid="stSidebar"] .stFileUploader { margin-top: 4px; }
section[data-testid="stSidebar"] .stDownloadButton button,
section[data-testid="stSidebar"] .stButton button {
    border-radius: 8px !important;
}
.nav-section-label {
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--red);
    margin: 18px 0 5px 2px;
    font-family: 'Inter', sans-serif;
    opacity: 0.9;
}

/* ═══════════════════════════════════════════════════════════════════════
   Hero header
   ═══════════════════════════════════════════════════════════════════════ */
.hero-header {
    position: relative;
    background: rgba(30,41,59,0.70);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(0,0,0,0.20);
}
.hero-header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -15%;
    width: 280px;
    height: 280px;
    background: radial-gradient(circle, rgba(255,59,92,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.hero-header::after {
    content: '';
    position: absolute;
    bottom: -30%;
    left: 15%;
    width: 240px;
    height: 240px;
    background: radial-gradient(circle, rgba(56,189,248,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.hero-greeting {
    font-size: 0.78rem;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--cyan);
    margin-bottom: 2px;
    font-family: 'Inter', sans-serif;
}
.hero-header h2 {
    margin: 0 0 4px 0;
    font-size: 1.65rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.03em;
    position: relative;
    z-index: 1;
}
.hero-header p {
    margin: 0;
    font-size: 0.88rem;
    color: #CBD5E1;
    position: relative;
    z-index: 1;
}

/* ═══════════════════════════════════════════════════════════════════════
   KPI cards
   ═══════════════════════════════════════════════════════════════════════ */
.kpi-card {
    position: relative;
    background: rgba(30,41,59,0.85);
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 14px;
    padding: 1.1rem 1rem;
    text-align: center;
    min-height: 95px;
    transition: all 0.3s ease;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}
.kpi-card::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 14px;
    padding: 1px;
    background: linear-gradient(135deg, rgba(255,59,92,0.18), rgba(56,189,248,0.15));
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
}
.kpi-card:hover {
    border-color: rgba(148,163,184,0.30);
    box-shadow: 0 8px 32px rgba(0,0,0,0.25), 0 0 25px rgba(56,189,248,0.12);
    transform: translateY(-2px);
}
.kpi-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border-radius: 8px;
    margin-bottom: 6px;
    font-size: 0.9rem;
}
.kpi-icon-red     { background: rgba(255,59,92,0.14); color: #FF3B5C; }
.kpi-icon-blue    { background: rgba(56,189,248,0.14); color: #38BDF8; }
.kpi-icon-purple  { background: rgba(167,139,250,0.14); color: #A78BFA; }
.kpi-icon-cyan    { background: rgba(34,211,238,0.14); color: #22D3EE; }
.kpi-icon-green   { background: rgba(52,211,153,0.14); color: #34D399; }
.kpi-icon-orange  { background: rgba(251,191,36,0.14); color: #FBBF24; }
.kpi-label {
    font-size: 0.65rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    margin-bottom: 3px;
    font-family: 'Inter', sans-serif;
}
.kpi-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: #F8FAFC;
    font-family: 'Inter', sans-serif;
    line-height: 1.2;
}
.kpi-delta-pos { color: #34D399; font-size: 0.72rem; font-weight: 600; margin-top: 2px; }
.kpi-delta-neg { color: #FF3B5C; font-size: 0.72rem; font-weight: 600; margin-top: 2px; }

/* ═══════════════════════════════════════════════════════════════════════
   Section headers
   ═══════════════════════════════════════════════════════════════════════ */
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(148,163,184,0.20), transparent);
    margin: 1.8rem 0 1.2rem 0;
    border: none;
}
.section-header {
    font-size: 1.05rem;
    font-weight: 700;
    color: #E2E8F0;
    margin: 1.4rem 0 0.6rem 0;
    padding-bottom: 5px;
    border-bottom: 2px solid rgba(255,59,92,0.22);
    font-family: 'Inter', sans-serif;
    letter-spacing: 0.01em;
    text-transform: uppercase;
}
.section-subheader {
    font-size: 0.88rem;
    font-weight: 600;
    color: #CBD5E1;
    margin: 0.8rem 0 0.35rem 0;
    font-family: 'Inter', sans-serif;
}

/* ═══════════════════════════════════════════════════════════════════════
   Insight cards
   ═══════════════════════════════════════════════════════════════════════ */
.insight-card {
    background: rgba(30,41,59,0.65);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.5rem;
    border-left: 4px solid var(--blue);
    font-size: 0.85rem;
    line-height: 1.55;
    color: #CBD5E1;
    transition: all 0.25s ease;
}
.insight-card:hover {
    border-color: rgba(148,163,184,0.22);
    box-shadow: 0 4px 12px rgba(0,0,0,0.12);
}
.insight-card-positive { border-left-color: #34D399; }
.insight-card-warning  { border-left-color: #FBBF24; }
.insight-card-danger   { border-left-color: #FF3B5C; }
.insight-card strong { color: #F8FAFC; }

/* ═══════════════════════════════════════════════════════════════════════
   Recommendation cards
   ═══════════════════════════════════════════════════════════════════════ */
.rec-card {
    background: rgba(30,41,59,0.70);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 0.8rem;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}
.rec-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 3px;
    height: 100%;
    background: linear-gradient(180deg, var(--red), var(--blue));
    opacity: 0.6;
}
.rec-card:hover {
    border-color: rgba(148,163,184,0.25);
    box-shadow: 0 8px 32px rgba(0,0,0,0.20), 0 0 25px rgba(56,189,248,0.08);
}
.rec-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 0.35rem;
}
.rec-body {
    font-size: 0.82rem;
    color: #CBD5E1;
    line-height: 1.6;
}
.rec-label {
    font-size: 0.62rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--cyan);
    margin-top: 0.6rem;
    margin-bottom: 0.15rem;
    font-family: 'Inter', sans-serif;
}

/* Priority badges */
.badge-high   { background: rgba(255,59,92,0.15); color: #FF8A9B; border: 1px solid rgba(255,59,92,0.30); padding: 2px 12px; border-radius: 9999px; font-size: 0.65rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }
.badge-medium { background: rgba(251,191,36,0.15); color: #FCD34D; border: 1px solid rgba(251,191,36,0.30); padding: 2px 12px; border-radius: 9999px; font-size: 0.65rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }
.badge-low    { background: rgba(56,189,248,0.15); color: #7DD3FC; border: 1px solid rgba(56,189,248,0.30); padding: 2px 12px; border-radius: 9999px; font-size: 0.65rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }

/* ═══════════════════════════════════════════════════════════════════════
   Quality score ring
   ═══════════════════════════════════════════════════════════════════════ */
.quality-ring {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 140px;
    height: 140px;
    border-radius: 50%;
    padding: 5px;
    position: relative;
}
.quality-ring::before {
    content: '';
    position: absolute;
    inset: -6px;
    border-radius: 50%;
    background: conic-gradient(from 0deg, rgba(255,59,92,0.20), rgba(56,189,248,0.20), rgba(167,139,250,0.20), rgba(255,59,92,0.20));
    filter: blur(8px);
    z-index: -1;
}
.quality-ring-inner {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: #0F172A;
}
.quality-ring-content { text-align: center; line-height: 1.15; }
.quality-ring-num {
    font-size: 1.9rem;
    font-weight: 800;
    color: #F8FAFC;
    font-family: 'Inter', sans-serif;
}
.quality-ring-cat {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.qs-excellent { color: #34D399; }
.qs-good      { color: #38BDF8; }
.qs-attention { color: #FBBF24; }
.qs-poor      { color: #FF3B5C; }

/* ═══════════════════════════════════════════════════════════════════════
   AI assistant
   ═══════════════════════════════════════════════════════════════════════ */
.ai-answer-box {
    background: linear-gradient(135deg, rgba(30,41,59,0.90), rgba(23,32,51,0.85));
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin: 0.8rem 0;
    line-height: 1.65;
    position: relative;
    box-shadow: 0 4px 16px rgba(0,0,0,0.15), 0 0 25px rgba(56,189,248,0.06);
}
.ai-answer-box::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 3px;
    height: 100%;
    background: linear-gradient(180deg, var(--red), var(--blue));
    border-radius: 14px 0 0 14px;
}
.ai-answer-box p, .ai-answer-box li { color: #E2E8F0; font-size: 0.88rem; }
.ai-answer-box strong { color: var(--cyan); }

/* Suggestion chips */
.suggestion-chip {
    display: inline-block;
    background: rgba(30,41,59,0.75);
    border: 1px solid rgba(148,163,184,0.20);
    border-radius: 9999px;
    padding: 6px 16px;
    font-size: 0.78rem;
    color: #CBD5E1;
    margin: 3px 4px 3px 0;
    cursor: pointer;
    transition: all 0.25s ease;
    font-family: 'Inter', sans-serif;
}
.suggestion-chip:hover {
    border-color: rgba(56,189,248,0.40);
    background: rgba(56,189,248,0.10);
    color: var(--cyan);
    box-shadow: 0 0 16px rgba(56,189,248,0.12);
}

/* ═══════════════════════════════════════════════════════════════════════
   Status badges
   ═══════════════════════════════════════════════════════════════════════ */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 9999px;
    font-family: 'Inter', sans-serif;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
.status-excellent { background: rgba(52,211,153,0.14); color: #6EE7B7; border: 1px solid rgba(52,211,153,0.28); }
.status-good      { background: rgba(56,189,248,0.14); color: #7DD3FC; border: 1px solid rgba(56,189,248,0.28); }
.status-attention { background: rgba(251,191,36,0.14); color: #FCD34D; border: 1px solid rgba(251,191,36,0.28); }
.status-poor      { background: rgba(255,59,92,0.14); color: #FF8A9B; border: 1px solid rgba(255,59,92,0.28); }

/* ═══════════════════════════════════════════════════════════════════════
   Buttons
   ═══════════════════════════════════════════════════════════════════════ */
.stDownloadButton > div > button,
.stDownloadButton button {
    background: rgba(30,41,59,0.85) !important;
    border: 1px solid rgba(148,163,184,0.22) !important;
    color: #CBD5E1 !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.8rem !important;
    transition: all 0.25s ease !important;
}
.stDownloadButton > div > button:hover {
    border-color: rgba(255,59,92,0.35) !important;
    color: #FF5A6F !important;
    box-shadow: 0 0 16px rgba(255,59,92,0.10) !important;
}
.stButton > div > button[kind="primary"],
.stButton > div > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, rgba(255,59,92,0.85), rgba(255,59,92,0.65)) !important;
    border: 1px solid rgba(255,59,92,0.40) !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.25s ease !important;
}
.stButton > div > button[kind="primary"]:hover,
.stButton > div > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, rgba(255,59,92,0.95), rgba(255,59,92,0.80)) !important;
    box-shadow: 0 0 20px rgba(255,59,92,0.20) !important;
}
.stButton > div > button[kind="secondary"],
.stButton > div > button[data-testid="stBaseButton-secondary"] {
    background: rgba(30,41,59,0.85) !important;
    border: 1px solid rgba(148,163,184,0.22) !important;
    color: #CBD5E1 !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.25s ease !important;
}
.stButton > div > button[kind="secondary"]:hover,
.stButton > div > button[data-testid="stBaseButton-secondary"]:hover {
    border-color: rgba(56,189,248,0.35) !important;
    color: #F8FAFC !important;
    box-shadow: 0 0 16px rgba(56,189,248,0.10) !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Empty state
   ═══════════════════════════════════════════════════════════════════════ */
.empty-state {
    text-align: center;
    padding: 3.5rem 2rem;
    color: #94A3B8;
}
.empty-state-icon { font-size: 2.5rem; margin-bottom: 0.5rem; }
.empty-state-title { font-size: 1.1rem; font-weight: 700; color: #E2E8F0; margin-bottom: 0.3rem; font-family: 'Inter', sans-serif; }
.empty-state-text { font-size: 0.85rem; color: #94A3B8; max-width: 420px; margin: 0 auto; line-height: 1.5; }

/* ═══════════════════════════════════════════════════════════════════════
   Forecast legend
   ═══════════════════════════════════════════════════════════════════════ */
.forecast-legend {
    display: flex;
    gap: 1.5rem;
    margin-bottom: 0.8rem;
    font-size: 0.8rem;
    font-family: 'Inter', sans-serif;
}
.forecast-legend span {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    color: #94A3B8;
}
.forecast-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
.forecast-line { display: inline-block; width: 24px; height: 2px; }

/* ═══════════════════════════════════════════════════════════════════════
   Status bar
   ═══════════════════════════════════════════════════════════════════════ */
.status-bar {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    padding: 0.5rem 1rem;
    background: rgba(30,41,59,0.55);
    border: 1px solid rgba(148,163,184,0.12);
    border-radius: 10px;
    font-size: 0.72rem;
    color: #94A3B8;
    font-family: 'Inter', sans-serif;
    margin-bottom: 1rem;
}
.status-bar span { display: inline-flex; align-items: center; gap: 4px; }
.status-bar .sb-dot { width: 6px; height: 6px; border-radius: 50%; background: #34D399; }

/* ═══════════════════════════════════════════════════════════════════════
   Tabs
   ═══════════════════════════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: rgba(30,41,59,0.40);
    border-radius: 10px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    font-size: 0.85rem;
    padding: 8px 16px;
    transition: all 0.25s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    background: rgba(56,189,248,0.08);
}
div[data-baseweb="tab-highlight"] { background-color: #FF3B5C; }

/* ═══════════════════════════════════════════════════════════════════════
   Dataframe / Table
   ═══════════════════════════════════════════════════════════════════════ */
.stDataFrame {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(148,163,184,0.12);
}
.stDataFrame [data-testid="stDataFrame"] {
    border-radius: 10px;
}
div[data-testid="stDataFrame"] div[role="grid"] {
    background: rgba(15,23,42,0.95) !important;
}
div[data-testid="stDataFrame"] div[role="row"] {
    background: rgba(30,41,59,0.55) !important;
    border-bottom: 1px solid rgba(148,163,184,0.08) !important;
}
div[data-testid="stDataFrame"] div[role="row"]:hover {
    background: rgba(56,189,248,0.06) !important;
}
div[data-testid="stDataFrame"] div[role="columnheader"] {
    background: rgba(17,24,39,0.95) !important;
    color: #F8FAFC !important;
    font-weight: 600 !important;
    border-bottom: 2px solid rgba(255,59,92,0.20) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.78rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
}
div[data-testid="stDataFrame"] div[role="gridcell"] {
    color: #CBD5E1 !important;
    font-size: 0.82rem !important;
}
div[data-testid="stDataFrame"] div[aria-selected="true"] {
    background: rgba(56,189,248,0.12) !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Streamlit metric
   ═══════════════════════════════════════════════════════════════════════ */
[data-testid="stMetric"] {
    background: rgba(30,41,59,0.60);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 10px;
    padding: 0.8rem;
    transition: all 0.25s ease;
}
[data-testid="stMetric"]:hover {
    border-color: rgba(148,163,184,0.25);
    box-shadow: 0 4px 12px rgba(0,0,0,0.10);
}
[data-testid="stMetric"] label { color: #94A3B8 !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.06em; }
[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #F8FAFC !important; }

/* ═══════════════════════════════════════════════════════════════════════
   Expander
   ═══════════════════════════════════════════════════════════════════════ */
details[data-testid="stExpander"] {
    background: rgba(30,41,59,0.55);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 10px;
    transition: all 0.25s ease;
}
details[data-testid="stExpander"]:hover {
    border-color: rgba(148,163,184,0.22);
}

/* ═══════════════════════════════════════════════════════════════════════
   Alerts
   ═══════════════════════════════════════════════════════════════════════ */
.stAlert { border-radius: 10px; }

/* ═══════════════════════════════════════════════════════════════════════
   Code blocks
   ═══════════════════════════════════════════════════════════════════════ */
.stCodeBlock {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(148,163,184,0.12);
}
div[data-testid="stCode"] pre {
    background: rgba(15,23,42,0.95) !important;
    color: #CBD5E1 !important;
    font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace !important;
    font-size: 0.82rem !important;
    border-radius: 10px !important;
    padding: 1rem !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Inputs — text, select, multiselect
   ═══════════════════════════════════════════════════════════════════════ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: rgba(30,41,59,0.70) !important;
    border: 1px solid rgba(148,163,184,0.20) !important;
    border-radius: 8px !important;
    color: #F8FAFC !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.25s ease !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: rgba(56,189,248,0.40) !important;
    box-shadow: 0 0 0 1px rgba(56,189,248,0.20) !important;
}
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: rgba(30,41,59,0.70) !important;
    border: 1px solid rgba(148,163,184,0.20) !important;
    border-radius: 8px !important;
    transition: border-color 0.25s ease !important;
}
.stSelectbox > div > div:focus-within,
.stMultiSelect > div > div:focus-within {
    border-color: rgba(56,189,248,0.40) !important;
    box-shadow: 0 0 0 1px rgba(56,189,248,0.20) !important;
}
.stSelectbox > div > div > div,
.stMultiSelect > div > div > div {
    color: #F8FAFC !important;
    font-family: 'Inter', sans-serif !important;
}
.stSelectbox [data-baseweb="select"] {
    background-color: transparent !important;
}
.stMultiSelect [data-baseweb="tag"] {
    background: rgba(56,189,248,0.12) !important;
    color: #7DD3FC !important;
    border: 1px solid rgba(56,189,248,0.25) !important;
    border-radius: 6px !important;
}
.stMultiSelect [data-baseweb="tag"] button {
    color: #7DD3FC !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Slider
   ═══════════════════════════════════════════════════════════════════════ */
.stSlider > div > div > div > div {
    background-color: #FF3B5C !important;
}
.stSlider > div > div > div > div > div {
    background-color: #F8FAFC !important;
    border: 2px solid #FF3B5C !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   File uploader
   ═══════════════════════════════════════════════════════════════════════ */
section[data-testid="stSidebar"] .stFileUploader [data-baseweb="file uploader"] {
    border-color: rgba(148,163,184,0.20) !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] .stFileUploader [data-baseweb="file uploader"]:hover {
    border-color: rgba(56,189,248,0.30) !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Spinner
   ═══════════════════════════════════════════════════════════════════════ */
.stSpinner > div {
    border-top-color: #FF3B5C !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Progress bar
   ═══════════════════════════════════════════════════════════════════════ */
.stProgress > div > div > div > div {
    background-color: #FF3B5C !important;
}

/* ═══════════════════════════════════════════════════════════════════════
   Responsive — tablet / small laptop
   ═══════════════════════════════════════════════════════════════════════ */
@media (max-width: 1024px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .hero-header {
        padding: 1.5rem 1.8rem;
    }
    .hero-header h2 {
        font-size: 1.4rem;
    }
    .kpi-card {
        padding: 0.9rem 0.8rem;
    }
    .kpi-value {
        font-size: 1.3rem;
    }
    .rec-card {
        padding: 1rem 1.2rem;
    }
}
@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        padding-left: 0.75rem;
        padding-right: 0.75rem;
    }
    .hero-header {
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .hero-header h2 {
        font-size: 1.2rem;
    }
    .hero-header p {
        font-size: 0.82rem;
    }
    .kpi-card {
        padding: 0.8rem 0.7rem;
        border-radius: 12px;
        min-height: 80px;
    }
    .kpi-value {
        font-size: 1.15rem;
    }
    .kpi-label {
        font-size: 0.6rem;
    }
    .section-header {
        font-size: 0.95rem;
    }
    .rec-card {
        padding: 1rem;
        border-radius: 12px;
    }
    .insight-card {
        padding: 0.7rem 0.9rem;
    }
    .quality-ring {
        width: 110px;
        height: 110px;
    }
    .quality-ring-num {
        font-size: 1.5rem;
    }
    .forecast-legend {
        flex-wrap: wrap;
        gap: 0.8rem;
    }
    .status-bar {
        flex-wrap: wrap;
        gap: 0.8rem;
    }
}
</style>
"""


def inject_global_css() -> None:
    """Inject the global futuristic stylesheet once per session."""
    st.markdown(_GLOBAL_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Reusable component helpers
# ---------------------------------------------------------------------------
def render_logo(size: int = 48) -> str:
    """Return the inline SVG logo as an HTML string."""
    return _LOGO_SVG.replace('width="48" height="48"', f'width="{size}" height="{size}"')


def render_sidebar_brand() -> None:
    """Render the futuristic sidebar branding."""
    logo = render_logo(44)
    st.markdown(f"""
    <div style="padding:0.2rem 0 1.2rem 0;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
            {logo}
            <div>
                <div style="font-size:0.82rem;font-weight:800;color:#F8FAFC;letter-spacing:-0.02em;font-family:'Inter',sans-serif;line-height:1.1;">
                    AI BUSINESS<br>INTELLIGENCE ANALYST
                </div>
            </div>
        </div>
        <div style="font-size:0.65rem;font-weight:500;color:#94A3B8;letter-spacing:0.08em;text-transform:uppercase;font-family:'Inter',sans-serif;margin-top:4px;">
            Turn Data Into Actionable Insights
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_hero(title: str, subtitle: str = "", badge: str = "", show_greeting: bool = False) -> None:
    """Render a futuristic hero header block."""
    greeting = '<div class="hero-greeting">Welcome back, Analyst</div>' if show_greeting else ""
    badge_html = f'<span class="status-badge status-excellent" style="margin-left:10px;vertical-align:middle;">{badge}</span>' if badge else ""
    sub_html = f'<p>{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div class="hero-header">
        {greeting}
        <h2>{title}{badge_html}</h2>
        {sub_html}
    </div>
    """, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, delta: str | None = None,
                    delta_positive: bool | None = None, icon: str = "",
                    color: str = "red") -> None:
    """Render a single futuristic KPI card directly into the current Streamlit container."""
    color_cls = f"kpi-icon-{color}"
    icon_html = f'<div class="kpi-icon {color_cls}">{icon}</div>' if icon else ""
    delta_html = ""
    if delta and delta_positive is not None:
        cls = "kpi-delta-pos" if delta_positive else "kpi-delta-neg"
        arrow = "▲" if delta_positive else "▼"
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'
    html = (
        '<div class="kpi-card">'
        f'{icon_html}'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{delta_html}'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_row(kpis: list[tuple[str, str, str | None, bool | None]]) -> None:
    """Render a row of KPI cards. Each tuple: (label, value, delta, delta_positive)."""
    cols = st.columns(len(kpis))
    for col, (label, value, delta, positive) in zip(cols, kpis):
        with col:
            render_kpi_card(label, value, delta, positive)


def render_insight(text: str, variant: Literal["default", "positive", "warning", "danger"] = "default") -> None:
    """Render a single insight card."""
    cls = f"insight-card insight-card-{variant}" if variant != "default" else "insight-card"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def render_section_header(title: str, subtitle: str = "") -> None:
    """Render a styled futuristic section divider + header."""
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    sub = f'<br><span style="font-size:0.78rem;font-weight:400;color:#94A3B8;">{subtitle}</span>' if subtitle else ""
    st.markdown(f'<div class="section-header">{title}{sub}</div>', unsafe_allow_html=True)


def render_quality_score(score: float, category: str) -> None:
    """Render a futuristic circular quality score indicator."""
    cat_cls = {
        "Excellent": "qs-excellent",
        "Good": "qs-good",
        "Needs Attention": "qs-attention",
        "Poor": "qs-poor",
    }.get(category, "qs-poor")
    border_color = {
        "Excellent": "#34D399",
        "Good": "#38BDF8",
        "Needs Attention": "#FBBF24",
        "Poor": "#FF3B5C",
    }.get(category, "#FF3B5C")
    st.markdown(f"""
    <div class="quality-ring" style="border: 4px solid {border_color};">
        <div class="quality-ring-inner">
            <div class="quality-ring-content">
                <div class="quality-ring-num">{score}</div>
                <div class="quality-ring-cat {cat_cls}">{category}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_empty_state(icon: str, title: str, text: str) -> None:
    """Render a futuristic centered empty state."""
    st.markdown(f"""
    <div class="empty-state">
        <div class="empty-state-icon">{icon}</div>
        <div class="empty-state-title">{title}</div>
        <div class="empty-state-text">{text}</div>
    </div>
    """, unsafe_allow_html=True)


def render_badge(text: str, variant: Literal["high", "medium", "low"]) -> str:
    """Return HTML string for a priority badge."""
    return f'<span class="badge-{variant}">{text}</span>'


def render_status_badge(text: str, variant: Literal["excellent", "good", "attention", "poor"]) -> str:
    """Return HTML string for a quality status badge."""
    return f'<span class="status-badge status-{variant}">{text}</span>'


def render_forecast_legend() -> None:
    """Render a futuristic forecast chart legend."""
    st.markdown("""
    <div class="forecast-legend">
        <span><span class="forecast-dot" style="background:#38BDF8;"></span> Historical Data</span>
        <span><span class="forecast-line" style="background:repeating-linear-gradient(90deg, #FF3B5C 0 4px, transparent 4px 7px);"></span> Forecast</span>
    </div>
    """, unsafe_allow_html=True)


def render_status_bar(dataset_name: str = "", rows: int = 0, cols: int = 0) -> None:
    """Render a subtle futuristic status bar."""
    parts = []
    if dataset_name:
        parts.append(f'<span><span class="sb-dot"></span> {dataset_name}</span>')
    if rows and cols:
        parts.append(f'<span>{rows:,} rows × {cols} cols</span>')
    if parts:
        st.markdown(f'<div class="status-bar">{"".join(parts)}</div>', unsafe_allow_html=True)
