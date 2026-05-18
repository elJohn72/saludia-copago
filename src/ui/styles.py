CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.hero-banner {
    background: linear-gradient(135deg, #0f766e 0%, #0d9488 50%, #14b8a6 100%);
    padding: 1.5rem 2rem;
    border-radius: 16px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 24px rgba(13, 148, 136, 0.25);
}
.hero-banner h1 { color: white !important; margin: 0; font-size: 1.75rem; font-weight: 700; }
.hero-banner p { color: rgba(255,255,255,0.9); margin: 0.35rem 0 0 0; font-size: 0.95rem; }

.badge-urgency-alta { background:#fef2f2; color:#b91c1c; padding:4px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; }
.badge-urgency-media { background:#fffbeb; color:#b45309; padding:4px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; }
.badge-urgency-baja { background:#ecfdf5; color:#047857; padding:4px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; }

.hospital-card {
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}
.hospital-card-best {
    border: 2px solid #0d9488;
}
.hospital-rank {
    background: #0d9488;
    color: white;
    width: 28px; height: 28px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.85rem;
    margin-right: 8px;
}

/* Métricas — legibles en tema claro y oscuro */
div[data-testid="stMetric"] {
    padding: 14px 16px;
    border-radius: 12px;
    border: 1px solid rgba(128, 128, 128, 0.25);
    background: rgba(128, 128, 128, 0.08);
}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label p,
div[data-testid="stMetric"] [data-testid="stMetricLabel"],
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] div[data-testid="stMetricDelta"] {
    color: var(--text-color) !important;
}

/* Títulos y markdown en paneles de resultados */
div[data-testid="stTabs"] p,
div[data-testid="stTabs"] span,
div[data-testid="stTabs"] label,
div[data-testid="stTabs"] strong {
    color: var(--text-color);
}

.stChatMessage {
    border-radius: 12px;
    animation: chatFadeIn 0.25s ease-out;
}
@keyframes chatFadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}
.typing-indicator {
    color: #64748b;
    font-style: italic;
}
.agent-step-ok { color: #14b8a6; }
.status-pill {
    display: inline-block;
    background: rgba(20, 184, 166, 0.15);
    color: #14b8a6;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 600;
}
</style>
"""
