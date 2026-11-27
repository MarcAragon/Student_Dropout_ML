"""Shared visual components and copy for the Streamlit pages."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from .config import APP_NAME

CSS = """
<style>
  :root {
    --obs-ink: #102A3A;
    --obs-cobalt: #1D4E89;
    --obs-porcelain: #F7F9F8;
    --obs-mist: #E3E8E6;
    --obs-signal: #C4533D;
    --obs-moss: #3F6B57;
    --obs-ochre: #9A721F;
    --obs-slate: #5E7370;
    --obs-border: #D4DEDB;
  }

  .obs-hero {
    position: relative;
    overflow: hidden;
    background: var(--obs-ink);
    color: #F4F7F5;
    border-radius: 10px;
    padding: clamp(1.7rem, 3.5vw, 3.2rem);
    margin: 0.2rem 0 1.4rem;
  }
  .obs-hero::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(255,255,255,.055) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255,255,255,.055) 1px, transparent 1px);
    background-size: 28px 28px;
    pointer-events: none;
  }
  .obs-hero::after {
    content: "";
    position: absolute;
    right: -110px;
    top: -110px;
    width: 380px;
    height: 380px;
    border: 1px solid rgba(247,249,248,.18);
    border-radius: 50%;
    pointer-events: none;
  }
  .obs-hero-grid {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(220px, .75fr);
    gap: clamp(1.4rem, 4vw, 4rem);
    align-items: end;
  }
  .obs-brandline {
    display: flex;
    align-items: center;
    gap: .65rem;
    color: #C7D6D2;
    font-size: .82rem;
    letter-spacing: .015em;
    margin-bottom: 1.35rem;
  }
  .obs-brandline.dark {
    color: var(--obs-slate);
    margin-bottom: .2rem;
  }
  .obs-mark {
    display: inline-grid;
    grid-template-columns: repeat(2, 9px);
    grid-template-rows: repeat(2, 9px);
    gap: 2px;
    flex: 0 0 auto;
  }
  .obs-mark span {
    display: block;
    border: 1px solid currentColor;
  }
  .obs-mark span:nth-child(1),
  .obs-mark span:nth-child(4) {
    background: var(--obs-signal);
    border-color: var(--obs-signal);
  }
  .obs-mark span:nth-child(2) {
    background: currentColor;
  }
  .obs-hero h1,
  .obs-login-art h1,
  .obs-admin-head h1 {
    font-family: "Newsreader", Georgia, serif;
    font-weight: 500;
    letter-spacing: -.035em;
    line-height: .98;
    margin: 0;
    text-wrap: balance;
  }
  .obs-hero h1 {
    font-size: clamp(2.7rem, 6.2vw, 5.4rem);
    max-width: 13ch;
  }
  .obs-hero-copy p.obs-lede {
    color: #D7E1DD;
    font-size: clamp(1rem, 1.35vw, 1.15rem);
    line-height: 1.6;
    max-width: 58ch;
    margin: 1.25rem 0 0;
  }
  .obs-hero-facts {
    display: flex;
    flex-wrap: wrap;
    gap: 1.6rem 2.4rem;
    margin-top: 2rem;
    padding-top: 1.25rem;
    border-top: 1px solid rgba(247,249,248,.22);
  }
  .obs-hero-facts div {
    display: flex;
    flex-direction: column;
    gap: .1rem;
  }
  .obs-hero-facts strong {
    font-family: "Newsreader", Georgia, serif;
    font-weight: 500;
    font-size: 1.75rem;
    color: #F7F9F8;
  }
  .obs-hero-facts span {
    color: #AFC3BD;
    font-size: .8rem;
  }
  .obs-hero-aside {
    border-left: 1px solid rgba(247,249,248,.25);
    padding-left: clamp(1rem, 2.4vw, 2rem);
    padding-bottom: .3rem;
  }
  .obs-aside-title {
    margin: 0 0 .45rem;
    color: #F7F9F8;
    font-weight: 600;
    font-size: .95rem;
  }
  .obs-aside-text {
    margin: 0;
    color: #BCD0CA;
    font-size: .9rem;
    line-height: 1.55;
    max-width: 28ch;
  }
  .obs-stamp {
    display: inline-block;
    margin-top: 1.1rem;
    padding: .32rem .55rem;
    border: 1px solid rgba(247,249,248,.3);
    border-radius: 3px;
    color: #D7E1DD;
    font-size: .72rem;
    letter-spacing: .06em;
  }
  .obs-tile-art {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px;
    width: 110px;
    margin-top: 1.6rem;
    opacity: .85;
  }
  .obs-tile-art span {
    aspect-ratio: 1;
    border: 1px solid rgba(247,249,248,.42);
    border-radius: 2px;
  }
  .obs-tile-art span:nth-child(3n),
  .obs-tile-art span:nth-child(7) {
    background: rgba(196,83,61,.8);
    border-color: rgba(196,83,61,.8);
  }
  .obs-tile-art span:nth-child(5),
  .obs-tile-art span:nth-child(10) {
    background: rgba(185,138,47,.65);
    border-color: rgba(185,138,47,.65);
  }

  .obs-admin-head {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 1rem;
    padding: .4rem 0 1.15rem;
    border-bottom: 1px solid var(--obs-border);
    margin-bottom: 1.25rem;
  }
  .obs-admin-head h1 {
    color: var(--obs-ink);
    font-size: clamp(2.1rem, 3.8vw, 3.3rem);
    margin-top: .25rem;
  }
  .obs-live {
    display: inline-flex;
    align-items: center;
    gap: .45rem;
    color: var(--obs-slate);
    font-size: .78rem;
    white-space: nowrap;
    padding-bottom: .35rem;
  }
  .obs-live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--obs-moss);
    box-shadow: 0 0 0 4px rgba(63,107,87,.13);
    animation: obs-pulse 2.4s ease-in-out infinite;
  }
  @keyframes obs-pulse {
    0%, 100% { box-shadow: 0 0 0 3px rgba(63,107,87,.12); }
    50% { box-shadow: 0 0 0 7px rgba(63,107,87,.02); }
  }

  .obs-login-art {
    background: var(--obs-ink);
    color: #F4F7F5;
    border-radius: 10px;
    padding: clamp(1.6rem, 3.2vw, 3rem);
    min-height: 520px;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .obs-login-art::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(135deg, rgba(247,249,248,.06) 25%, transparent 25%),
      linear-gradient(225deg, rgba(247,249,248,.045) 25%, transparent 25%);
    background-size: 38px 38px;
    pointer-events: none;
  }
  .obs-login-art > * { position: relative; z-index: 1; }
  .obs-login-art h1 {
    font-size: clamp(2.4rem, 4.5vw, 4.3rem);
    max-width: 12ch;
    margin-top: 3.5rem;
  }
  .obs-login-art p {
    color: #BCD0CA;
    line-height: 1.6;
    max-width: 40ch;
    font-size: .98rem;
  }
  .obs-login-art .obs-login-foot {
    color: #8FA9A2;
    font-size: .78rem;
    letter-spacing: .02em;
  }

  .obs-pill {
    display: inline-flex;
    align-items: center;
    gap: .4rem;
    padding: .3rem .6rem;
    border-radius: 999px;
    font-size: .75rem;
    font-weight: 600;
    letter-spacing: .015em;
  }
  .obs-pill-risk { background: rgba(196,83,61,.12); color: #9E3F2E; }
  .obs-pill-safe { background: rgba(63,107,87,.12); color: #345A49; }
  .obs-pill-neutral { background: var(--obs-mist); color: var(--obs-slate); }
  .obs-verdict {
    border-left: 3px solid var(--obs-cobalt);
    padding-left: 1rem;
    margin: .2rem 0 .9rem;
  }
  .obs-verdict.risk { border-left-color: var(--obs-signal); }
  .obs-verdict.safe { border-left-color: var(--obs-moss); }
  .obs-verdict h2 {
    font-family: "Newsreader", Georgia, serif;
    font-weight: 500;
    letter-spacing: -.02em;
    font-size: clamp(1.6rem, 2.5vw, 2.2rem);
    color: var(--obs-ink);
    margin: .2rem 0 .35rem;
  }
  .obs-verdict p {
    color: var(--obs-slate);
    line-height: 1.55;
    margin: 0;
    max-width: 62ch;
  }
  .obs-kicker {
    color: var(--obs-slate);
    font-size: .8rem;
    font-weight: 600;
    letter-spacing: .015em;
  }
  .obs-note {
    color: var(--obs-slate);
    font-size: .82rem;
    line-height: 1.5;
  }
  .obs-section-rule {
    height: 1px;
    background: var(--obs-border);
    margin: .4rem 0 1.2rem;
  }
  .obs-source {
    display: inline-flex;
    align-items: center;
    gap: .35rem;
    color: var(--obs-slate);
    font-size: .75rem;
  }
  .obs-source::before {
    content: "";
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--obs-ochre);
  }
  .obs-detail-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: .45rem 1.5rem;
    margin: .6rem 0 .2rem;
  }
  .obs-detail-grid div {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    border-bottom: 1px solid var(--obs-mist);
    padding: .38rem 0;
    font-size: .84rem;
  }
  .obs-detail-grid span:first-child { color: var(--obs-slate); }
  .obs-detail-grid span:last-child { color: var(--obs-ink); text-align: right; font-weight: 500; }
  .obs-footer {
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid var(--obs-border);
    color: var(--obs-slate);
    font-size: .76rem;
    line-height: 1.5;
  }
  @media (max-width: 760px) {
    .obs-hero-grid { grid-template-columns: 1fr; align-items: start; }
    .obs-hero-aside { border-left: none; border-top: 1px solid rgba(247,249,248,.25); padding: 1rem 0 0; }
    .obs-hero h1 { max-width: 15ch; }
    .obs-admin-head { align-items: flex-start; flex-direction: column; }
    .obs-detail-grid { grid-template-columns: 1fr; }
    .obs-login-art { min-height: 360px; }
    .obs-login-art h1 { margin-top: 2rem; }
  }
  @media (prefers-reduced-motion: reduce) {
    .obs-live-dot { animation: none; }
  }
</style>
"""


def inject_styles() -> None:
    st.html(CSS)


def _mark() -> str:
    return (
        '<span class="obs-mark" aria-hidden="true">'
        "<span></span><span></span><span></span><span></span>"
        "</span>"
    )


def student_hero() -> None:
    st.html(
        f"""
        <section class="obs-hero">
          <div class="obs-hero-grid">
            <div class="obs-hero-copy">
              <div class="obs-brandline">{_mark()}<span>{html.escape(APP_NAME)}</span></div>
              <h1>Antes de que el abandono sea una estadística.</h1>
              <p class="obs-lede">
                Una lectura temprana del riesgo de deserción a partir de 28 variables
                académicas y socioeconómicas. Tarda unos cuatro minutos y no pide tu nombre
                ni documentos personales.
              </p>
              <div class="obs-hero-facts">
                <div><strong>28</strong><span>variables del modelo</span></div>
                <div><strong>4</strong><span>bloques de preguntas</span></div>
                <div><strong>1</strong><span>lectura inmediata</span></div>
              </div>
            </div>
            <aside class="obs-hero-aside">
              <p class="obs-aside-title">Qué vas a recibir</p>
              <p class="obs-aside-text">
                Una probabilidad estimada, la confianza de la etiqueta y las señales
                académicas que más pesan en tu caso.
              </p>
              <div class="obs-stamp">XGBoost · 485 árboles</div>
              <div class="obs-tile-art" aria-hidden="true">
                {"".join("<span></span>" for _ in range(12))}
              </div>
            </aside>
          </div>
        </section>
        """
    )


def login_art() -> None:
    st.html(
        f"""
        <div class="obs-login-art">
          <div>
            <div class="obs-brandline">{_mark()}<span>{html.escape(APP_NAME)}</span></div>
            <h1>La sala de lectura del modelo.</h1>
            <p>
              Consulta el pulso de la deserción, revisa cada registro y audita cómo decide
              el modelo que acompaña a los estudiantes.
            </p>
            <div class="obs-tile-art" aria-hidden="true">
              {"".join("<span></span>" for _ in range(16))}
            </div>
          </div>
          <div class="obs-login-foot">Acceso restringido · Administración</div>
        </div>
        """
    )


def admin_header(subtitle: str = "Administración") -> None:
    st.html(
        f"""
        <div class="obs-admin-head">
          <div>
            <div class="obs-brandline dark">{_mark()}<span>{html.escape(APP_NAME)} · {html.escape(subtitle)}</span></div>
            <h1>Panel de permanencia</h1>
          </div>
          <div class="obs-live"><span class="obs-live-dot" aria-hidden="true"></span> Datos en vivo</div>
        </div>
        """
    )


def risk_pill(prob: float, label: str | None = None) -> str:
    tone = "risk" if prob >= 0.5 else "safe"
    text = label or ("Riesgo alto" if prob >= 0.5 else "Permanencia probable")
    return f'<span class="obs-pill obs-pill-{tone}">{html.escape(text)} · {prob * 100:.1f}%</span>'


def verdict_html(prob: float, confidence: float, saved_id: int | None = None) -> str:
    tone = "risk" if prob >= 0.5 else "safe"
    title = "Riesgo alto de deserción" if prob >= 0.5 else "Permanencia probable"
    if prob >= 0.5:
        lead = (
            f"El modelo estima una probabilidad de deserción de {prob * 100:.1f}%. "
            "Es una señal para acompañar el semestre, no una decisión académica."
        )
    else:
        lead = (
            f"El modelo estima una probabilidad de deserción de {prob * 100:.1f}%. "
            "La trayectoria observada apunta a la permanencia; conviene sostener las condiciones que la favorecen."
        )
    saved = (
        f'<div class="obs-source" style="margin-top:.7rem">Registro guardado · ID {saved_id}</div>'
        if saved_id is not None
        else ""
    )
    return f"""
    <div class="obs-verdict {tone}">
      <div class="obs-kicker">Lectura del modelo</div>
      <h2>{title}</h2>
      <p>{lead}</p>
      <p class="obs-note" style="margin-top:.45rem">
        Confianza en la etiqueta: {confidence * 100:.1f}%. No es una probabilidad de acierto
        calibrada; es la probabilidad que el modelo asigna a la etiqueta mostrada.
      </p>
      {saved}
    </div>
    """


def detail_grid(rows: list[tuple[str, Any]]) -> str:
    cells = "".join(
        f"<div><span>{html.escape(str(label))}</span><span>{html.escape(str(value))}</span></div>"
        for label, value in rows
    )
    return f'<div class="obs-detail-grid">{cells}</div>'


def footer_note(text: str) -> None:
    st.html(f'<div class="obs-footer">{text}</div>')