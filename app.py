import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from urllib.parse import quote
import re
import unicodedata
import html
import os
from difflib import SequenceMatcher

# --------------------------------------------------
# CONFIG BÁSICA
# --------------------------------------------------
st.set_page_config(
    page_title="Kelvin Imports — Gestão da Loja",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# URL da sua planilha (gravado)
URL_PLANILHA = os.environ.get("KELVIN_PLANILHA_URL", "https://docs.google.com/spreadsheets/d/1TsRjsfw1TVfeEWBBvhKvsGQ5YUCktn2b/export?format=xlsx")

# custo unitário máximo plausível (acima disso é dado zoado)
CUSTO_MAX_PLAUSIVEL = 500.0

# --------------------------------------------------
# IDENTIDADE VISUAL — Kelvin Imports, tema Midnight / alto contraste
# --------------------------------------------------
GLOBAL_CSS = """
<style>
/* Kelvin Imports — Midnight. Todas as superfícies e textos são explícitos. */
:root{
  color-scheme:dark;
  --bg:#0B1019;
  --surface:#141D2B;
  --surface-2:#101824;
  --ink:#F4F7FC;
  --muted:#B9C6D7;
  --line:#344359;
  --navy:#203D61;
  --petrol:#72C7FF;
  --petrol-soft:#1A344C;
  --copper:#F0AE73;
  --copper-soft:#3E2B20;
  --green:#7DE6B5;
  --amber:#FFD18A;
  --red:#FFA5AD;
  --shadow:0 5px 20px rgba(0,0,0,.22);
  --page-gutter:clamp(9px,1vw,18px);
}
html,body,.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  background:var(--bg)!important;color:var(--ink)!important;color-scheme:dark;
  font-family:"Inter","Segoe UI",system-ui,-apple-system,sans-serif;
}
/* Sem largura máxima; pequeno respiro lateral para não colar na borda. */
[data-testid="stMainBlockContainer"],.main .block-container,.block-container{
  width:100%!important;max-width:none!important;min-width:0!important;
  padding:3.1rem var(--page-gutter) 1.6rem!important;box-sizing:border-box!important;
}
[data-testid="stMain"],[data-testid="stVerticalBlock"],[data-testid="stHorizontalBlock"],
[data-testid="stColumn"],[data-testid="column"],[data-testid="stElementContainer"],
[data-testid="stMarkdownContainer"],.element-container{
  min-width:0!important;max-width:100%;
}
[data-testid="stVerticalBlock"]{gap:.65rem!important;}
[data-testid="stHorizontalBlock"]{gap:12px!important;align-items:stretch!important;}
[data-testid="stHeader"],[data-testid="stToolbar"]{background:var(--bg)!important;color:var(--ink)!important;}
[data-testid="stHeader"] button,[data-testid="stToolbar"] button,
[data-testid="stHeader"] svg,[data-testid="stToolbar"] svg{color:var(--ink)!important;}
[data-testid="stSidebar"]{background:var(--surface-2)!important;color:var(--ink)!important;}
/* Texto padrão, controles, caixas de ajuda; não depende do tema do navegador. */
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"]>p,
[data-testid="stMarkdownContainer"]>ul,[data-testid="stMarkdownContainer"]>ol,
[data-testid="stMarkdownContainer"] li,[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,[data-testid="stMarkdownContainer"] h4,
[data-testid="stWidgetLabel"],[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label{color:var(--ink)!important;}
[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,[data-testid="stMarkdownContainer"] h4{letter-spacing:-.028em;}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p,
.stCaption,.stCaption p{color:var(--muted)!important;}
[data-testid="stWidgetLabel"] p{font-weight:650;font-size:13px;}
a{color:var(--petrol);text-underline-offset:3px;}
a:hover{color:#B4E0FF;}
hr{border:0!important;border-top:1px solid var(--line)!important;margin:1rem 0!important;}
:focus-visible{outline:2px solid var(--petrol);outline-offset:3px;}
::selection{background:#275582;color:#FFF;}
/* Cabeçalho com identidade Midnight e detalhe quente. */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:16px;
  background:linear-gradient(108deg,#14253C 0%,#172E45 60%,#153642 100%);
  color:var(--ink);padding:16px 20px;border:1px solid #344D67;border-radius:12px;
  box-shadow:var(--shadow);margin-bottom:2px;}
.topbar-left{display:flex;align-items:center;gap:13px;min-width:0;}
.logo-pill{display:grid;place-items:center;width:48px;height:48px;flex:0 0 48px;
  border:1px solid #5F7795;border-radius:10px;background:#243E5F;color:#FFF;
  font-size:20px;font-weight:850;letter-spacing:-1.1px;}
.top-kicker{font-weight:720;font-size:10px;letter-spacing:.13em;text-transform:uppercase;color:var(--copper);}
.top-title{font-size:clamp(21px,2vw,29px);font-weight:820;letter-spacing:-.035em;line-height:1.12;color:#FFF;}
.top-subtitle{font-size:12px;color:#D1DEED;margin-top:4px;line-height:1.4;}
.top-right-badge{display:flex;align-items:center;gap:7px;flex-wrap:wrap;justify-content:flex-end;}
.top-chip{display:inline-flex;align-items:center;gap:5px;padding:6px 10px;border-radius:7px;
  color:#DCE9F7;font-size:11px;line-height:1.4;font-weight:600;background:#10283B;
  border:1px solid #476279;white-space:nowrap;}
.top-chip span{color:#FFF;font-weight:720;}
.sync-info{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:12px;color:var(--muted);line-height:1.45;padding:7px 0;}
.sync-dot{height:8px;width:8px;background:var(--green);border-radius:50%;display:inline-block;flex:0 0 8px;}
.sync-info b{color:var(--ink);font-weight:650;}
/* Navegação adaptável: os sete destinos se distribuem na largura disponível. */
[data-testid="stRadio"] div[role="radiogroup"]{
  display:flex!important;flex-wrap:wrap!important;gap:5px!important;
  width:100%!important;background:var(--surface)!important;border:1px solid var(--line)!important;
  padding:5px!important;border-radius:11px!important;box-sizing:border-box;box-shadow:var(--shadow);
}
[data-testid="stRadio"] div[role="radiogroup"]>label{
  flex:1 1 110px!important;justify-content:center!important;align-items:center!important;
  min-width:0!important;min-height:43px!important;box-sizing:border-box;
  background:transparent!important;border:1px solid transparent!important;
  border-radius:8px!important;padding:7px 9px!important;margin:0!important;
}
[data-testid="stRadio"] div[role="radiogroup"]>label:hover{background:#1F3045!important;}
[data-testid="stRadio"] div[role="radiogroup"]>label p,
[data-testid="stRadio"] div[role="radiogroup"]>label span{color:var(--ink)!important;font-weight:650;font-size:13px;}
[data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked){
  background:var(--navy)!important;border-color:#628FC0!important;
}
[data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked) p{color:#FFF!important;}
/* Cartões responsivos, sem texto estourado ou alturas fixas. */
.kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:10px;margin:5px 0 10px;}
.kpi-card{background:var(--surface);border:1px solid var(--line);border-radius:11px;
  padding:15px 15px 14px;min-width:0;min-height:105px;position:relative;
  box-shadow:var(--shadow);overflow:hidden;box-sizing:border-box;}
.kpi-card::before{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:#3E6C99;}
.kpi-card.kpi-primary{background:#182D46;border-color:#3D6088;}
.kpi-card.kpi-primary::before{background:var(--petrol);}
.kpi-card.kpi-warm::before{background:var(--copper);}
.kpi-card.kpi-danger::before{background:var(--red);}
.kpi-label{color:var(--muted);font-size:11px;font-weight:720;line-height:1.35;letter-spacing:.035em;text-transform:uppercase;margin-bottom:7px;overflow-wrap:anywhere;}
.kpi-value{color:#FFF;font-size:clamp(21px,2.1vw,31px);font-weight:800;line-height:1.17;
  letter-spacing:-.035em;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}
.kpi-pill{color:var(--muted);font-size:12px;line-height:1.45;margin-top:6px;overflow-wrap:anywhere;}
.kpi-pill b{color:var(--ink);}
.kpi-delta{display:inline-flex;align-items:center;border-radius:5px;font-size:11px;font-weight:720;padding:4px 7px;margin-top:8px;line-height:1.3;}
.delta-pos{background:#17382D;color:var(--green);}
.delta-neg{background:#42232B;color:var(--red);}
.delta-neutral{background:#273248;color:var(--muted);}
.section-title{font-size:19px;color:var(--ink);font-weight:780;letter-spacing:-.025em;margin:15px 0 3px;overflow-wrap:anywhere;}
.section-sub{font-size:13px;color:var(--muted);line-height:1.5;margin-bottom:8px;overflow-wrap:anywhere;}
/* Campos, selects, números e botões: cor de texto e fundo sempre juntas. */
[data-baseweb="base-input"],[data-baseweb="input"],[data-baseweb="select"]>div,
.stTextInput>div>div,.stNumberInput>div>div{
  background:var(--surface-2)!important;color:var(--ink)!important;border-color:var(--line)!important;border-radius:8px!important;
}
[data-baseweb="select"] [role="combobox"],[data-baseweb="select"] span,
[data-baseweb="select"] svg,[data-baseweb="input"] svg,
[data-baseweb="input"] input,[data-baseweb="select"] input,[data-baseweb="input"] textarea,
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input{
  color:var(--ink)!important;caret-color:var(--petrol);
}
[data-baseweb="input"] input,[data-baseweb="select"] input,
[data-baseweb="input"] textarea,[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input{
  background:transparent!important;-webkit-text-fill-color:var(--ink)!important;
}
input::placeholder,textarea::placeholder{color:#A5B4C8!important;opacity:1!important;}
input:-webkit-autofill{-webkit-text-fill-color:var(--ink)!important;box-shadow:0 0 0 1000px var(--surface-2) inset!important;}
[data-baseweb="popover"],[role="listbox"],[data-baseweb="menu"],[data-baseweb="menu"] li,[role="option"],
[data-testid="stTooltipContent"]{
  background:var(--surface)!important;color:var(--ink)!important;border-color:var(--line)!important;
}
[role="option"] *,[data-baseweb="menu"] li *,[data-testid="stTooltipContent"] *{color:var(--ink)!important;}
[role="option"]:hover,[role="option"][aria-selected="true"]{background:#263B53!important;}
[data-baseweb="tag"]{background:var(--petrol-soft)!important;color:var(--ink)!important;}
[data-testid="stCheckbox"] label p,[data-testid="stCheckbox"] label span{color:var(--ink)!important;}
[data-testid="stNumberInput"] button,[data-testid="stNumberInput"] button svg{color:var(--ink)!important;}
.stButton>button,[data-testid="stDownloadButton"]>button,.stDownloadButton>button,
[data-testid="stBaseButton-secondary"],[data-testid="stBaseButton-primary"]{
  background:#1B2B40!important;color:#FFF!important;font-weight:650!important;border:1px solid #435D7A!important;
  border-radius:8px!important;min-height:42px;box-shadow:none;white-space:normal!important;
}
.stButton>button *,[data-testid="stDownloadButton"]>button *,[data-testid="stBaseButton-secondary"] *,
[data-testid="stBaseButton-primary"] *{color:#FFF!important;}
.stButton>button:hover,[data-testid="stDownloadButton"]>button:hover{
  background:#263D58!important;border-color:var(--petrol)!important;color:#FFF!important;
}
button[kind="primary"],[data-testid="stBaseButton-primary"]{background:#20548B!important;border-color:#6198CA!important;color:#FFF!important;}
button[kind="primary"]:hover{background:#285F96!important;}
[data-testid="stSlider"] [role="slider"]{background:#72C7FF!important;border-color:#72C7FF!important;}
[data-testid="stSlider"] p,[data-testid="stSlider"] [data-testid="stTickBarMin"],
[data-testid="stSlider"] [data-testid="stTickBarMax"]{color:var(--ink)!important;}
/* Mensagens e expansores conservam contraste até com tema claro do Streamlit. */
[data-testid="stAlert"],div[data-baseweb="notification"]{
  background:#1A2C40!important;border:1px solid #405A77!important;border-radius:9px!important;color:var(--ink)!important;
}
[data-testid="stAlert"] p,[data-testid="stAlert"] span,[data-testid="stAlert"] li,
div[data-baseweb="notification"] p,div[data-baseweb="notification"] span{color:var(--ink)!important;}
[data-testid="stExpander"] details{background:var(--surface)!important;border-color:var(--line)!important;border-radius:9px!important;}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary p,[data-testid="stExpander"] summary svg{color:#FFF!important;}
[data-testid="stDataFrame"],[data-testid="stPlotlyChart"]{
  width:100%!important;max-width:100%!important;min-width:0!important;border:1px solid var(--line);
  border-radius:10px;overflow:hidden;background:var(--surface);box-shadow:var(--shadow);box-sizing:border-box;
}
[data-testid="stPlotlyChart"]{padding:3px;}
/* Tabelas: rolagem fica dentro da tabela e não na página. */
.table-mobile-hint{display:none;}
.compact-wrap{width:100%;max-width:100%;min-width:0;overflow:auto;overscroll-behavior-inline:contain;
  border:1px solid var(--line);border-radius:10px;background:var(--surface);box-shadow:var(--shadow);
  max-height: min(660px,75vh);scrollbar-width:thin;scrollbar-color:#56718D var(--surface-2);box-sizing:border-box;}
.compact-wrap:focus-visible{outline-offset:-2px;}
.compact-grid{width:100%;min-width:100%;border-collapse:separate;border-spacing:0;font-size:13px;color:var(--ink);line-height:1.4;}
.compact-grid thead th{position:sticky;top:0;z-index:2;background:#223249;color:#E8F1FF;
  font-size:11px;text-transform:uppercase;letter-spacing:.055em;padding:11px 11px;
  border-bottom:1px solid #465C76;text-align:left;font-weight:760;white-space:normal;}
.compact-grid td{padding:10px 11px;border-bottom:1px solid #29374A;vertical-align:middle;line-height:1.4;
  white-space:normal;overflow-wrap:break-word;font-variant-numeric:tabular-nums;}
.compact-grid tbody tr:nth-child(odd) td{background:#141D2B;}
.compact-grid tbody tr:nth-child(even) td{background:#182334;}
.compact-grid tbody tr:hover td{background:#203249!important;}
.compact-grid .prodcell{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:155px;}
.compact-grid .prod-name{font-weight:640;line-height:1.35;overflow-wrap:anywhere;}
.compact-grid a.lens{flex:0 0 28px;display:inline-flex;align-items:center;justify-content:center;
  width:28px;height:28px;border-radius:7px;text-decoration:none;background:#233C57;border:1px solid #45678B;color:var(--ink);}
.compact-grid a.lens:hover{background:#345778;}
.muted,.compact-grid .muted{color:var(--muted)!important;}
.negative{color:var(--red)!important;font-weight:700;}
.positive{color:var(--green)!important;font-weight:700;}
/* Status com contraste elevado, sem cores claras atrás do texto. */
.badge-soft,.pill-soft,.hint-chip{display:inline-flex;align-items:center;gap:5px;padding:5px 8px;border-radius:7px;
  font-size:11px;background:#263449;color:#DBE7F5;border:1px solid #405671;line-height:1.35;}
.badge-red{background:#49252F;color:#FFC4C9;border-color:#74414A;}
.badge-yellow{background:#42311B;color:#FFDA9A;border-color:#755B35;}
.badge-green{background:#183D31;color:#A5F0CB;border-color:#386655;}
.hint-row{display:flex;gap:8px;flex-wrap:wrap;margin:5px 0 9px;}
.hint-icon,.mini-hover{display:inline-flex;align-items:center;justify-content:center;cursor:help;
  width:20px;height:20px;flex-shrink:0;border-radius:50%;background:#22354D;border:1px solid #405D7B;color:#D8E8F8;font-size:11px;}
.mini-hover{width:22px;height:22px;}
.hover-cell,.help-inline{display:inline-flex;align-items:center;gap:6px;}
.badge-action{display:inline-flex;align-items:center;gap:3px;border:1px solid transparent;border-radius:7px;
  padding:5px 8px;font-weight:700;font-size:11px;line-height:1.3;white-space:nowrap;}
.badge-buy{background:#193B31;color:#A5F0CB;border-color:#386655;}
.badge-plan{background:#1E3652;color:#B0D9FF;border-color:#42688E;}
.badge-test{background:#35294C;color:#E4C5FF;border-color:#654B86;}
.badge-watch{background:#41311C;color:#FFDA9A;border-color:#755B35;}
.badge-skip{background:#49252F;color:#FFC4C9;border-color:#74414A;}
.badge-hold{background:#263449;color:#D2DEEA;border-color:#41546B;}
.stock-status{font-weight:720;}
/* Tablet: colunas passam para duas por linha; sem cortes nos componentes. */
@media(max-width:900px){
  :root{--page-gutter:10px;}
  [data-testid="stHorizontalBlock"]{display:flex!important;flex-wrap:wrap!important;gap:10px!important;}
  [data-testid="stHorizontalBlock"]>[data-testid="stColumn"],
  [data-testid="stHorizontalBlock"]>[data-testid="column"]{
    flex:1 1 calc(50% - 10px)!important;width:calc(50% - 10px)!important;min-width:0!important;max-width:100%!important;
  }
  .kpi-row{grid-template-columns:repeat(auto-fit,minmax(min(100%,175px),1fr));}
  .table-mobile-hint{display:block;color:var(--muted);font-size:11px;margin:4px 0 5px;}
  .compact-grid{min-width:740px;}
}
/* Celular: controles em uma coluna; cards em duas, ações fáceis de tocar. */
@media(max-width:540px){
  :root{--page-gutter:8px;}
  [data-testid="stMainBlockContainer"],.main .block-container,.block-container{padding-top:2.8rem!important;}
  [data-testid="stVerticalBlock"]{gap:.55rem!important;}
  [data-testid="stHorizontalBlock"]>[data-testid="stColumn"],
  [data-testid="stHorizontalBlock"]>[data-testid="column"]{
    flex:1 1 100%!important;width:100%!important;min-width:0!important;
  }
  [data-testid="stHorizontalBlock"]:has(>div:nth-child(2) .kpi-card):not(:has(>div:not(:has(.kpi-card))))>div{
    flex:1 1 calc(50% - 10px)!important;width:calc(50% - 10px)!important;min-width:0!important;
  }
  .topbar{padding:12px;gap:8px;flex-direction:column;align-items:flex-start;border-radius:10px;}
  .topbar-left{gap:10px;max-width:100%;}
  .top-title{font-size:21px;}
  .top-right-badge{justify-content:flex-start;}
  .logo-pill{width:39px;height:39px;flex-basis:39px;font-size:17px;}
  .top-subtitle{font-size:11px;}
  [data-testid="stRadio"] div[role="radiogroup"]{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;}
  [data-testid="stRadio"] div[role="radiogroup"]>label{width:100%!important;min-height:44px!important;}
  [data-testid="stRadio"] div[role="radiogroup"]>label p{font-size:12px;white-space:normal;}
  .kpi-row{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
  .kpi-card{padding:13px 10px 11px;min-height:104px;}
  .kpi-value{font-size:clamp(17px,4.75vw,22px);line-height:1.2;}
  .kpi-label{font-size:10px;}
  .kpi-pill{font-size:11px;}
  .section-title{font-size:17px;margin-top:13px;}
  .section-sub{font-size:12px;}
  .compact-grid td,.compact-grid thead th{padding:9px 10px;}
  .compact-wrap{max-height:65vh;}
  .compact-grid a.lens{height:36px;width:36px;flex-basis:36px;}
  .stButton>button,[data-testid="stDownloadButton"]>button{min-height:44px;width:100%!important;}
  [data-baseweb="input"] input,[data-baseweb="select"] input,[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input{font-size:16px!important;}
}
@media(max-width:380px){
  [data-testid="stRadio"] div[role="radiogroup"]{grid-template-columns:repeat(2,minmax(0,1fr));}
}
@media(max-width:345px){
  .kpi-row{grid-template-columns:1fr;}
  [data-testid="stHorizontalBlock"]:has(>div:nth-child(2) .kpi-card):not(:has(>div:not(:has(.kpi-card))))>div{flex-basis:100%!important;width:100%!important;}
  .top-title{font-size:19px;}
}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;}}

/* CAMADA FINAL — compatibilidade Streamlit/BaseWeb, inclusive com tema claro
   ativo no navegador. Atinge todos os níveis das caixas de seleção. */
html body .stApp, html body [data-testid="stAppViewContainer"] {
  color-scheme:dark;
  --primary-color:#72C7FF;
  --background-color:#0B1019;
  --secondary-background-color:#141D2B;
  --text-color:#F4F7FC;
}
/* Selectbox: as versões do Streamlit usam diferentes DIVs internos para o valor,
   a caixa de controle e o ícone. Cor e fundo são definidos em cada nível. */
html body :is([data-testid="stSelectbox"],.stSelectbox) {
  color:#F4F7FC!important;
  color-scheme:dark!important;
}
html body :is([data-testid="stSelectbox"],.stSelectbox) :is(div,span,p,label,input,select,option,svg,path) {
  color:#F4F7FC!important;
  border-color:#43536A!important;
}
html body :is([data-testid="stSelectbox"],.stSelectbox) :is([data-baseweb="select"],[data-baseweb="base-input"],[role="combobox"],select),
html body [data-baseweb="select"],
html body :is([data-testid="stSelectbox"],.stSelectbox) > div:not([data-testid="stWidgetLabel"]):not(label) {
  background:#101824!important;
  background-color:#101824!important;
  color:#F4F7FC!important;
  border-color:#43536A!important;
  border-radius:8px!important;
  color-scheme:dark!important;
}
html body [data-baseweb="select"] :is(div,span,input,button,select,option),
html body :is([data-testid="stSelectbox"],.stSelectbox) > div:not([data-testid="stWidgetLabel"]) :is(div,span),
html body :is([data-testid="stSelectbox"],.stSelectbox) [role="combobox"] :is(div,span,input,button) {
  background:#101824!important;
  background-color:#101824!important;
  color:#F4F7FC!important;
  border-color:#43536A!important;
  -webkit-text-fill-color:#F4F7FC!important;
}
html body [data-baseweb="select"] input,
html body :is([data-testid="stSelectbox"],.stSelectbox) [role="combobox"] input {
  background:transparent!important;color:#F4F7FC!important;
}
html body :is([data-testid="stSelectbox"],.stSelectbox) :is(svg,path),
html body [data-baseweb="select"] :is(svg,path) {
  color:#F4F7FC!important;
  fill:currentColor!important;
  opacity:1!important;
}
html body :is([data-testid="stSelectbox"],.stSelectbox) [data-testid="stWidgetLabel"],
html body :is([data-testid="stSelectbox"],.stSelectbox) label {
  background:transparent!important;color:#F4F7FC!important;
}
html body :is([data-testid="stSelectbox"],.stSelectbox) [data-baseweb="select"]:focus-within {
  outline:2px solid #72C7FF!important;outline-offset:-2px;
}
/* Menus suspensos são renderizados em um portal fora do Selectbox. */
html body :is([data-baseweb="popover"],[data-baseweb="menu"],[data-testid="stSelectboxVirtualDropdown"],[role="listbox"],[role="menu"]) {
  background:#141D2B!important;
  background-color:#141D2B!important;
  color:#F4F7FC!important;
  border-color:#43536A!important;
  color-scheme:dark!important;
}
html body :is([data-baseweb="popover"],[data-baseweb="menu"],[data-testid="stSelectboxVirtualDropdown"],[role="listbox"],[role="menu"]) :is(div,span,p,ul,li,button,a,input,svg,path) {
  background-color:transparent!important;color:#F4F7FC!important;
  border-color:#43536A!important;opacity:1!important;
}
html body :is([role="option"],[role="menuitem"],[data-baseweb="menu"] li) {
  background:#141D2B!important;color:#F4F7FC!important;
}
html body :is([role="option"],[role="menuitem"],[data-baseweb="menu"] li):is(:hover,:focus,[aria-selected="true"],[aria-current="true"]) {
  background:#263B53!important;color:#FFFFFF!important;
}
html body :is([role="option"],[role="menuitem"]) * {
  background-color:transparent!important;color:#F4F7FC!important;
}
/* Controles restantes: nenhum fundo claro herdado. */
html body :is([data-testid="stTextInput"],[data-testid="stNumberInput"],.stTextInput,.stNumberInput) :is(input,textarea,button,[data-baseweb="input"],[data-baseweb="base-input"]) {
  background:#101824!important;color:#F4F7FC!important;border-color:#43536A!important;
  -webkit-text-fill-color:#F4F7FC!important;
}
html body :is([data-testid="stSlider"],[data-testid="stCheckbox"],[data-testid="stRadio"]) :is(label,p,span,div,svg) {color:#F4F7FC!important;}
html body :is([data-testid="stCheckbox"],[data-testid="stRadio"]) [data-baseweb="checkbox"] {
  color:#F4F7FC!important;color-scheme:dark!important;
}
html body [data-testid="stSlider"] :is([data-testid="stTickBarMin"],[data-testid="stTickBarMax"],[data-testid="stThumbValue"]) {color:#D5E3F5!important;}
html body :is([data-testid="stTooltipContent"],[role="tooltip"],[data-baseweb="tooltip"]),
html body :is([data-testid="stTooltipContent"],[role="tooltip"],[data-baseweb="tooltip"]) :is(div,p,span) {
  background:#1A2C40!important;color:#F4F7FC!important;border-color:#43536A!important;
}
html body :is([data-testid="stExpander"],[data-testid="stExpanderDetails"]) :is(details,summary) {
  background:#141D2B!important;color:#F4F7FC!important;border-color:#43536A!important;
}
html body :is([data-testid="stAlert"],[data-testid="stAlertContainer"],[data-baseweb="notification"],[role="alert"]) {
  color-scheme:dark;
}
html body :is([data-testid="stAlert"],[data-testid="stAlertContainer"],[data-baseweb="notification"]),
html body :is([data-testid="stAlert"],[data-testid="stAlertContainer"],[data-baseweb="notification"]) :is(div,p,span) {
  background:#1A2C40!important;color:#F4F7FC!important;border-color:#405A77!important;
}
/* Avisos e legendas próprios: não dependem do componente nativo nem do tema. */
.ki-notice {
  display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 10px;width:100%;max-width:100%;
  box-sizing:border-box;margin:4px 0;padding:15px 16px;border:1px solid #405A77;
  border-radius:9px;line-height:1.6;font-size:14px;overflow-wrap:anywhere;
}
.ki-notice-label {font-weight:800;white-space:nowrap;letter-spacing:.005em;}
.ki-notice-message {flex:1 1 180px;min-width:0;}
.ki-caption {font-size:12.5px;line-height:1.6;margin:3px 0 6px;overflow-wrap:anywhere;}
html body .ki-notice :is(span,div),html body .ki-caption {background-color:transparent!important;}
/* Texto de todas as legendas, incluindo versões antigas e novas do Streamlit. */
html body :is([data-testid="stCaptionContainer"],[data-testid="stCaption"],.stCaption) :is(p,div,span) {
  color:#B9C6D7!important;
}
html body .compact-grid thead th,html body .compact-grid td {
  border-left-color:#344359!important;border-right-color:#344359!important;
}
html body .compact-grid :is(th,td) {color:#F4F7FC;}
html body .compact-grid .negative {color:#FFA5AD!important;}
html body .compact-grid .positive {color:#7DE6B5!important;}
html body .compact-grid .muted {color:#B9C6D7!important;}
@media(max-width:540px){
  .ki-notice{padding:11px 12px;gap:3px 8px;font-size:13px;}
  .ki-notice-message{flex-basis:100%;}
  .ki-caption{font-size:12px;}
}


/* Consulta de produtos: busca em primeiro plano, resultados clicáveis, ficha sem ruído. */
.consult-hero{
  padding:17px 20px 14px;border-radius:12px;border:1px solid #3A536E;
  background:linear-gradient(112deg,#16283E,#172F44 68%,#153744);
  margin:4px 0 3px;box-shadow:var(--shadow);
}
.consult-hero-title{font-size:clamp(23px,2.4vw,33px);font-weight:800;letter-spacing:-.035em;color:#FFF!important;line-height:1.12;}
.consult-hero-sub{margin-top:6px;font-size:13px;line-height:1.5;color:#D8E7F8!important;}
html body :is([data-testid="stTextInput"],.stTextInput):has(input[placeholder^="Digite o nome do produto"]) :is([data-baseweb="input"],[data-baseweb="base-input"]){
  background:#152439!important;border:1px solid #6997C2!important;border-radius:12px!important;min-height:53px!important;
  box-shadow:0 4px 18px rgba(15,45,78,.32);
}
html body :is([data-testid="stTextInput"],.stTextInput) input[placeholder^="Digite o nome do produto"]{
  background:#152439!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;
  font-size:17px!important;font-weight:550!important;min-height:52px!important;padding-left:15px!important;
}
html body :is([data-testid="stTextInput"],.stTextInput) input[placeholder^="Digite o nome do produto"]::placeholder{color:#C0CEDE!important;opacity:1!important;-webkit-text-fill-color:#C0CEDE!important;font-weight:450;}
html body :is([data-testid="stTextInput"],.stTextInput):has(input[placeholder^="Digite o nome do produto"]) :is([data-baseweb="input"],[data-baseweb="base-input"]):focus-within{
  border-color:#72C7FF!important;outline:2px solid #72C7FF!important;outline-offset:-2px;
}
.consult-results-title{font-size:17px;font-weight:750;color:#F4F7FC;display:flex;align-items:center;justify-content:space-between;gap:8px;margin:13px 0 8px;}
.consult-results-title span{font-size:12px;color:#B9C6D7;font-weight:500;}
.consult-results{display:grid;gap:7px;max-height:min(610px,68vh);overflow:auto;padding:1px 4px 3px 1px;scrollbar-color:#56718D #101824;scrollbar-width:thin;}
a.consult-result{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,2fr) 18px;align-items:center;gap:12px;padding:13px 15px;background:#141D2B;border:1px solid #344359;border-radius:10px;text-decoration:none!important;color:#F4F7FC!important;box-sizing:border-box;}
a.consult-result:hover,a.consult-result:focus-visible{background:#20344C;border-color:#72C7FF;color:#FFF!important;}
.consult-result-name{font-weight:700;font-size:13.5px;line-height:1.4;color:#F4F7FC!important;overflow-wrap:anywhere;}
.consult-result-meta{display:grid;grid-template-columns:1.25fr 1fr .85fr;align-items:center;gap:12px;font-size:13px;min-width:0;}
.consult-result-meta>span{min-width:0;overflow-wrap:anywhere;}
.consult-result-meta small{display:block;font-size:10.5px;color:#B9C6D7!important;margin-bottom:4px;}
.consult-result-meta b{display:block;font-size:13px;font-variant-numeric:tabular-nums;color:#F4F7FC!important;}
.consult-result-stock{display:inline-flex;align-items:center;justify-content:center;border:1px solid #43536A;border-radius:7px;padding:6px 8px;font-size:11.5px;font-weight:700;line-height:1.3;text-align:center;}
.consult-stock-yes{background:#183D31;color:#A5F0CB!important;border-color:#386655;}
.consult-stock-no{background:#49252F;color:#FFC4C9!important;border-color:#74414A;}
.consult-result-arrow{font-size:25px;color:#72C7FF!important;text-align:right;}
.consult-ficha{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap;background:#141D2B;border:1px solid #3C516C;border-radius:12px;padding:17px 19px;margin:9px 0 2px;}
.consult-ficha>div{min-width:0;flex:1 1 270px;}
.consult-ficha-kicker{font-size:10px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:#72C7FF;}
.consult-ficha-title{font-size:clamp(17px,2vw,25px);font-weight:780;color:#FFF;line-height:1.3;margin-top:4px;overflow-wrap:anywhere;}
@media(max-width:720px){
  a.consult-result{grid-template-columns:minmax(0,1fr) 18px;gap:8px;padding:12px 10px;}
  .consult-result-name{grid-column:1;grid-row:1;}
  .consult-result-meta{grid-column:1;grid-row:2;grid-template-columns:1.1fr 1fr .8fr;gap:8px;font-size:12px;}
  .consult-result-arrow{grid-column:2;grid-row:1 / span 2;}
  .consult-hero{padding:14px;}
  .consult-ficha{padding:13px;}
  .consult-result-stock{font-size:10.5px;padding:5px 6px;}
}

</style>
"""

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


# Avisos completamente independentes da paleta nativa do Streamlit.
# Texto escapado: dados da planilha nunca são interpretados como HTML.
_NOTICE_COLORS = {
    "warning": ("Atenção", "#352819", "#C08B46", "#FFD18A", "#FFF4DD"),
    "error": ("Erro", "#3B222B", "#B65F6C", "#FFADB6", "#FFE9ED"),
    "info": ("Informação", "#192C42", "#577FAB", "#ABD7FF", "#EDF6FF"),
    "success": ("Tudo certo", "#18362C", "#519477", "#9DEFC2", "#E8FFF2"),
}

def _ui_notice(message, kind):
    title, bg, border, accent, foreground = _NOTICE_COLORS[kind]
    role = "alert" if kind in ("warning", "error") else "status"
    content = html.escape(str(message)).replace("\n", "<br>")
    st.markdown(
        f'<div class="ki-notice ki-notice-{kind}" role="{role}" '
        f'style="background:{bg}!important;color:{foreground}!important;border-color:{border}!important;">'
        f'<span class="ki-notice-label" style="color:{accent}!important;">{title}</span>'
        f'<span class="ki-notice-message" style="color:{foreground}!important;">{content}</span></div>',
        unsafe_allow_html=True,
    )

def ui_warning(message):
    _ui_notice(message, "warning")

def ui_error(message):
    _ui_notice(message, "error")

def ui_info(message):
    _ui_notice(message, "info")

def ui_success(message):
    _ui_notice(message, "success")

def ui_caption(message):
    st.markdown(
        '<div class="ki-caption" style="color:#B9C6D7!important;">'
        + html.escape(str(message)).replace("\n", "<br>") + "</div>",
        unsafe_allow_html=True,
    )


st.markdown(
    """
<div class="topbar">
  <div class="topbar-left">
    <div class="logo-pill">KI</div>
    <div>
      <div class="top-kicker">Gestão da loja</div>
      <div class="top-title">KELVIN IMPORTS</div>
      <div class="top-subtitle">Vendas, estoque e decisões de compra</div>
    </div>
  </div>
  <div class="top-right-badge">
    <div class="top-chip"><span>Google Sheets</span></div>
    <div class="top-chip">Método <span>FIFO</span></div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# HELPERS
# --------------------------------------------------
def parse_money(x):
    """Converte valores da planilha para float em reais com saneamento."""
    if isinstance(x, (int, float)):
        if pd.isna(x):
            return 0.0
        return float(x)

    if pd.isna(x):
        return 0.0

    s = str(x).strip()
    if s == "" or s.lower() == "nan":
        return 0.0

    s = s.replace("R$", "").replace("r$", "").replace(" ", "")

    digits = "".join(ch for ch in s if ch.isdigit())
    if len(digits) >= 12 and ("," not in s and "." not in s):
        return 0.0

    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")

    try:
        return float(s)
    except Exception:
        return 0.0


def format_reais(v):
    try:
        v = float(v)
        if not np.isfinite(v):
            return "—"
    except Exception:
        return "—"
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"




def calcular_saldo_a_receber(row):
    """Saldo real do fiado. RESTANTE vazio = deve VALOR_TOTAL; preenchido = deve RESTANTE."""
    valor_total = parse_money(row.get("VALOR_TOTAL", row.get("VALOR TOTAL", 0)))
    restante_raw = row.get("RESTANTE", "")
    if pd.isna(restante_raw) or str(restante_raw).strip() == "":
        return float(valor_total)
    return max(0.0, float(parse_money(restante_raw)))


def calcular_lucro_a_receber(row):
    """Lucro proporcional ao saldo que ainda falta receber."""
    valor_total = parse_money(row.get("VALOR_TOTAL", row.get("VALOR TOTAL", 0)))
    lucro_total = parse_money(row.get("LUCRO", 0))
    saldo = calcular_saldo_a_receber(row)
    if valor_total <= 0:
        return 0.0
    return float(lucro_total) * min(1.0, saldo / float(valor_total))


def calcular_custo_proporcional_a_receber(row):
    """Custo proporcional ao saldo que ainda falta receber."""
    valor_total = parse_money(row.get("VALOR_TOTAL", row.get("VALOR TOTAL", 0)))
    custo_total = parse_money(row.get("CUSTO_TOTAL", 0))
    saldo = calcular_saldo_a_receber(row)
    if valor_total <= 0:
        return 0.0
    return float(custo_total) * min(1.0, saldo / float(valor_total))

def ensure_df(obj):
    """Garante um DataFrame (mesmo se vier torto)."""
    if isinstance(obj, pd.DataFrame):
        return obj
    try:
        return pd.DataFrame(obj)
    except Exception:
        return pd.DataFrame()

def ensure_datetime_series(df: pd.DataFrame, col: str):
    """Converte uma coluna para datetime sem quebrar."""
    df = ensure_df(df)
    if col not in df.columns:
        df[col] = pd.NaT
    try:
        df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
    except Exception:
        df[col] = pd.to_datetime(pd.Series([pd.NaT] * len(df)), errors="coerce")
    
    return df

def ensure_col_from_aliases(df: pd.DataFrame, target: str, aliases, default=0):
    """Garante df[target]. Se não existir, tenta copiar de aliases, senão cria com default."""
    df = ensure_df(df).copy()
    if target in df.columns:
        return df
    for a in aliases:
        if a in df.columns:
            df[target] = df[a]
            return df
    df[target] = default
    return df

def normalize_sales_like(df: pd.DataFrame):
    """Normaliza nomes/alias comuns em VENDAS ou dataframes derivados."""
    df = ensure_df(df).copy()
    # nomes com espaço -> underscore (apenas alguns críticos)
    df = df.rename(columns={
        "VALOR TOTAL": "VALOR_TOTAL",
        "VALOR TOTAL (R$)": "VALOR_TOTAL",
        "VALOR VENDA": "VALOR_VENDA",
        "LUCRO TOTAL": "LUCRO",
        "QTD.": "QTD",
        "QTDE": "QTD",
        "QUANTIDADE": "QTD",
        "QUANT": "QTD",
        "QNT": "QTD",
        "VALOR RESTANTE": "RESTANTE",
        "SALDO RESTANTE": "RESTANTE",
        "RESTA": "RESTANTE",
    })
    # garante colunas essenciais
    df = ensure_col_from_aliases(df, "DATA", ["DATA", "DATA_VENDA", "DIA"], default=pd.NaT)
    df = ensure_col_from_aliases(df, "PRODUTO", ["PRODUTO", "ITEM", "DESCRICAO"], default="")
    df = ensure_col_from_aliases(df, "QTD", ["QTD", "QTD.", "QTDE", "QUANTIDADE", "QUANT", "QNT", "QTY"], default=0)

    # valor total: prioriza VALOR_TOTAL; fallback em VALOR_VENDA; se existir VALOR (genérico) usa
    if "VALOR_TOTAL" not in df.columns:
        if "VALOR_VENDA" in df.columns:
            df["VALOR_TOTAL"] = df["VALOR_VENDA"]
        elif "VALOR" in df.columns:
            df["VALOR_TOTAL"] = df["VALOR"]
        else:
            df["VALOR_TOTAL"] = 0.0

    # cliente/status (não quebra se não existir)
    df = ensure_col_from_aliases(df, "CLIENTE", ["CLIENTE", "NOME", "COMPRADOR"], default="")
    df = ensure_col_from_aliases(df, "STATUS", ["STATUS", "SITUACAO"], default="")
    df = ensure_col_from_aliases(df, "RESTANTE", ["RESTANTE", "VALOR RESTANTE", "SALDO RESTANTE", "RESTA"], default="")

    # lucro (se faltar, cria 0)
    df = ensure_col_from_aliases(df, "LUCRO", ["LUCRO", "LUCRO_TOTAL", "LUCRO TOTAL"], default=0.0)
    return df


# --------------------------------------------------
# LEITURA DO GOOGLE SHEETS — compatível com os cabeçalhos
# antigos e com a planilha KELVIN IMPORTS / Gestão da Loja
# --------------------------------------------------
def _norm_col(c):
    """Normaliza rótulos sem transformar células vazias em cabeçalhos."""
    if pd.isna(c):
        return ""
    s = str(c).strip().upper()
    return "" if s in ("", "NAN", "NONE", "NAT") else s


def _chave_cabecalho(c):
    """Uma mesma chave para QTD., qtd, espaços, sublinhados e acentos."""
    s = unicodedata.normalize("NFKD", _norm_col(c))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


_ALIASES_COMUNS = {
    "DATA": ("DATA", "DIA", "DATA COMPRA", "DATA DA COMPRA", "DATA VENDA", "DATA DA VENDA"),
    "PRODUTO": ("PRODUTO", "ITEM", "DESCRIÇÃO", "DESCRICAO", "NOME DO PRODUTO"),
    "STATUS": ("STATUS", "SITUAÇÃO", "SITUACAO"),
    "OBSERVAÇÃO": ("OBS", "OBSERVACAO", "OBSERVAÇÃO", "OBSERVAÇÕES", "OBSERVACOES"),
}

_ALIASES_ABAS = {
    "COMPRAS": {
        "QUANTIDADE": ("QUANTIDADE", "QUANT", "QTD", "QTD.", "QTDE", "QNT", "QTY", "QUANTIDADE COMPRADA"),
        "CUSTO UNITÁRIO": (
            "CUSTO UNITÁRIO", "CUSTO UNITARIO", "CUSTO UNIT", "CUSTO UNIT.",
            "CUSTO POR UNIDADE", "CUSTO UNITÁRIO (R$)", "VALOR UNITÁRIO",
            "VALOR UNITARIO", "VALOR UNIT.", "PREÇO UNITÁRIO", "PRECO UNITARIO",
            "COLUNA1", "COLUNA_1", "COLUNA 1",
        ),
        "CUSTO TOTAL": ("CUSTO TOTAL", "CUSTO TOTAL (R$)", "VALOR TOTAL", "TOTAL DA COMPRA"),
    },
    "VENDAS": {
        "QTD": ("QTD", "QTD.", "QUANT", "QUANTIDADE", "QTDE", "QNT", "QTY", "QUANTIDADE VENDIDA"),
        "VALOR VENDA": (
            "VALOR VENDA", "VALOR DA VENDA", "VALOR UNIT.", "VALOR UNIT",
            "VALOR UNITÁRIO", "VALOR UNITARIO", "PREÇO UNITÁRIO", "PRECO UNITARIO",
            "PREÇO DE VENDA", "PRECO DE VENDA", "PREÇO VENDA", "VALOR VENDA (R$)",
        ),
        "VALOR TOTAL": ("VALOR TOTAL", "VALOR TOTAL (R$)", "TOTAL DA VENDA", "TOTAL VENDA"),
        "MEDIA CUSTO UNITARIO": ("MEDIA CUSTO UNITARIO", "MÉDIA CUSTO UNITÁRIO", "CUSTO MÉDIO", "CUSTO MEDIO"),
        "LUCRO TOTAL": ("LUCRO TOTAL", "LUCRO BRUTO", "LUCRO"),
        "MARKUP": ("MARKUP", "MAKEUP"),
        "% DE LUCRO SOBRE CUSTO": ("% DE LUCRO SOBRE CUSTO", "LUCRO / CUSTO", "LUCRO SOBRE CUSTO (%)"),
        "CLIENTE": ("CLIENTE", "NOME", "COMPRADOR"),
        "RESTANTE": ("RESTANTE", "VALOR RESTANTE", "SALDO RESTANTE", "SALDO A RECEBER", "RESTA"),
    },
}


def _canonizar_cabecalho(c, aba):
    """Traduz o nome visível para o nome interno exigido pelo FIFO."""
    chave = _chave_cabecalho(c)
    if not chave:
        return ""
    tabela = {**_ALIASES_COMUNS, **_ALIASES_ABAS.get(aba, {})}
    for destino, nomes in tabela.items():
        if chave in {_chave_cabecalho(v) for v in (destino, *nomes)}:
            return destino
    return _norm_col(c)


def detectar_linha_cabecalho(df_raw: pd.DataFrame, aba):
    """Reconhece colunas reais, não apenas palavras em títulos ou instruções."""
    aba = aba.strip().upper()
    for i in range(min(200, len(df_raw))):
        cols = {_canonizar_cabecalho(c, aba) for c in df_raw.iloc[i].tolist()}
        if aba == "COMPRAS":
            if {"DATA", "PRODUTO", "STATUS", "QUANTIDADE"}.issubset(cols) and (
                {"CUSTO UNITÁRIO", "CUSTO TOTAL"} & cols
            ):
                return i
        elif aba == "VENDAS":
            # A planilha antiga deixava o rótulo de DATA vazio.
            if {"PRODUTO", "STATUS", "QTD"}.issubset(cols) and (
                {"VALOR TOTAL", "VALOR VENDA"} & cols
            ):
                return i
        elif "PRODUTO" in cols:
            return i
    return None


def _vazio_serie(s):
    return s.isna() | s.astype(str).str.strip().str.lower().isin(["", "nan", "none", "nat"])


def _numero_planilha(valor):
    """Diferencia número inválido de zero verdadeiro (inclusive venda grátis)."""
    if pd.isna(valor):
        return np.nan
    if isinstance(valor, (int, float, np.integer, np.floating)):
        return float(valor) if np.isfinite(valor) else np.nan
    s = re.sub(r"[\s\u00a0]+", "", str(valor)).replace("R$", "").replace("r$", "")
    if not s:
        return np.nan
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    if "." in s and "," in s:
        # A última pontuação é o separador decimal (BR ou EN).
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        n = float(s)
        return n if np.isfinite(n) else np.nan
    except (TypeError, ValueError):
        return np.nan


def _data_planilha(valor):
    """Aceita datas do XLSX, texto brasileiro e números seriais do Excel."""
    if pd.isna(valor):
        return pd.NaT
    if isinstance(valor, (int, float, np.integer, np.floating)):
        if 20000 <= valor <= 100000:
            return pd.to_datetime(valor, unit="D", origin="1899-12-30", errors="coerce")
        return pd.NaT
    if isinstance(valor, str):
        valor = valor.strip()
        if not valor:
            return pd.NaT
        # Aceita a grafia incompleta DDMM/AAAA que existe no histórico
        # (por exemplo, 0611/2026 é 06/11/2026).
        compacta = re.fullmatch(r"(\d{2})(\d{2})[/-](\d{4})", valor)
        if compacta:
            dia, mes, ano = compacta.groups()
            valor = f"{dia}/{mes}/{ano}"
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[ T].*)?", valor):
            return pd.to_datetime(valor, errors="coerce", yearfirst=True)
    return pd.to_datetime(valor, errors="coerce", dayfirst=True)


def _ler_aba(xls, nome_aba):
    # Tolera maiúsculas/minúsculas e espaços no nome da guia, mantendo
    # a leitura por nome (a nova aba PAINEL não interfere).
    alvo = _chave_cabecalho(nome_aba)
    nome_real = next((n for n in xls.sheet_names if _chave_cabecalho(n) == alvo), None)
    if nome_real is None:
        ui_error(f"Não encontrei a aba {nome_aba}. Abas disponíveis: {', '.join(xls.sheet_names)}.")
        st.stop()
    return pd.read_excel(xls, sheet_name=nome_real, header=None)


def limpar_aba(xls, nome_aba):
    aba = nome_aba.upper().strip()
    df_raw = _ler_aba(xls, nome_aba)
    linha_header = detectar_linha_cabecalho(df_raw, aba)
    if linha_header is None:
        esperado = (
            "DATA, PRODUTO, STATUS, QTD./QUANTIDADE e CUSTO UNITÁRIO ou CUSTO TOTAL"
            if aba == "COMPRAS" else
            "PRODUTO, STATUS, QTD./QUANTIDADE e VALOR TOTAL ou VALOR UNIT."
        )
        ui_error(f"Não encontrei o cabeçalho da aba {nome_aba}. Campos esperados: {esperado}.")
        st.stop()

    cabecalho = [_canonizar_cabecalho(c, aba) for c in df_raw.iloc[linha_header].tolist()]
    dados = df_raw.iloc[linha_header + 1:].copy()

    # Corrige somente a antiga VENDAS que não tinha título de DATA.
    # Se DATA já existe (novo layout), jamais atribuímos DATA à coluna de margem.
    if aba == "VENDAS" and "DATA" not in cabecalho and "PRODUTO" in cabecalho:
        idx_produto = cabecalho.index("PRODUTO")
        for j in range(idx_produto - 1, -1, -1):
            if not cabecalho[j] and dados.iloc[:, j].map(_data_planilha).notna().any():
                cabecalho[j] = "DATA"
                break
        # Compatibilidade com abas vazias que já têm a posição reservada.
        if "DATA" not in cabecalho and idx_produto > 0 and not cabecalho[idx_produto - 1]:
            cabecalho[idx_produto - 1] = "DATA"

    # Conserva campos com cabeçalho, ainda que todos os valores estejam vazios.
    # Descarta só margens/colunas decorativas sem título. Aliases duplicados
    # podem completar valores vazios, mas não sobrescrevem o primeiro valor.
    colunas = {}
    for pos, nome in enumerate(cabecalho):
        if not nome:
            continue
        serie = dados.iloc[:, pos].copy()
        if nome in colunas:
            colunas[nome] = colunas[nome].where(~_vazio_serie(colunas[nome]), serie)
        else:
            colunas[nome] = serie
    df = pd.DataFrame(colunas).dropna(how="all")
    if "DATA" not in df.columns:
        ui_error(f"A aba {nome_aba} não contém uma coluna de DATA identificável.")
        st.stop()

    # Linhas decorativas, linhas reservadas e anotações sem produto não são
    # transações. Mantém o índice original temporariamente para diagnosticar.
    df = df.loc[~_vazio_serie(df["PRODUTO"])].copy()
    df["PRODUTO"] = df["PRODUTO"].astype(str).str.strip()
    df["DATA"] = df["DATA"].map(_data_planilha)
    df["STATUS"] = df["STATUS"].fillna("").astype(str).str.strip().str.upper()
    df["STATUS"] = df["STATUS"].replace({"NAO FATURADO": "NÃO FATURADO"})

    if aba == "COMPRAS":
        df["QUANTIDADE"] = df["QUANTIDADE"].map(_numero_planilha)
        if "CUSTO UNITÁRIO" not in df.columns:
            df["CUSTO UNITÁRIO"] = np.nan
        else:
            df["CUSTO UNITÁRIO"] = df["CUSTO UNITÁRIO"].map(_numero_planilha)
        # Quando o Google exporta um valor em branco ou o histórico contém
        # apenas CUSTO TOTAL, recupera o custo unitário sem confundir os dois.
        if "CUSTO TOTAL" in df.columns:
            total = df["CUSTO TOTAL"].map(_numero_planilha)
            faltante = total / df["QUANTIDADE"].where(df["QUANTIDADE"] > 0)
            df["CUSTO UNITÁRIO"] = df["CUSTO UNITÁRIO"].fillna(faltante)
        df["CUSTO TOTAL"] = df["QUANTIDADE"] * df["CUSTO UNITÁRIO"]
        # Uma compra entregue incompleta não deve virar estoque gratuito.
        invalidas = (
            df["STATUS"].eq("ENTREGUE")
            & (df["DATA"].isna() | df["QUANTIDADE"].isna() | df["CUSTO UNITÁRIO"].isna())
        )
    elif aba == "VENDAS":
        df["QTD"] = df["QTD"].map(_numero_planilha)
        if "VALOR TOTAL" not in df.columns:
            df["VALOR TOTAL"] = np.nan
        else:
            df["VALOR TOTAL"] = df["VALOR TOTAL"].map(_numero_planilha)
        # Recalcula apenas totais ausentes. Totais manuais, inclusive 0,
        # continuam sendo a fonte de verdade (descontos e ajustes históricos).
        if "VALOR VENDA" in df.columns:
            unitario = df["VALOR VENDA"].map(_numero_planilha)
            df["VALOR TOTAL"] = df["VALOR TOTAL"].fillna(df["QTD"] * unitario)
        for opcional in ("CLIENTE", "RESTANTE"):
            if opcional not in df.columns:
                df[opcional] = ""
        invalidas = df["DATA"].isna() | df["QTD"].isna() | df["VALOR TOTAL"].isna()
    else:
        invalidas = pd.Series(False, index=df.index)

    if invalidas.any():
        linhas = ", ".join(str(int(i) + 1) for i in df.index[invalidas][:8])
        ui_warning(
            f"{nome_aba}: {int(invalidas.sum())} lançamento(s) incompleto(s) "
            f"não entraram no cálculo. Confira a(s) linha(s) {linhas} da planilha."
        )
        df = df.loc[~invalidas].copy()

    return df.reset_index(drop=True)


def _ler_catalogo(xls):
    nome = next((n for n in xls.sheet_names if _chave_cabecalho(n) == "ESTOQUE"), None)
    if nome is None:
        return []
    try:
        bruto = pd.read_excel(xls, sheet_name=nome, header=None)
        header = detectar_linha_cabecalho(bruto, "ESTOQUE")
        if header is None:
            return []
        cols = [_canonizar_cabecalho(c, "ESTOQUE") for c in bruto.iloc[header].tolist()]
        valores = bruto.iloc[header+1:, cols.index("PRODUTO")].dropna().astype(str).str.strip()
        return sorted({v for v in valores if v and v.lower() not in ("nan","none","nat")})
    except Exception:
        return []


@st.cache_data(ttl=300, show_spinner=False)
def carregar_dados(fonte=URL_PLANILHA, incluir_catalogo=False):
    """Usa uma exportação da planilha para todas as áreas; aceita XLSX local."""
    try:
        xls = pd.ExcelFile(fonte, engine="openpyxl")
    except Exception:
        ui_error("Não foi possível abrir a planilha. Confira o acesso ao Google Planilhas e à exportação XLSX.")
        st.stop()
    with xls:
        df_compras = limpar_aba(xls, "COMPRAS")
        df_vendas = limpar_aba(xls, "VENDAS")
        if incluir_catalogo:
            return df_compras, df_vendas, _ler_catalogo(xls)
    return df_compras, df_vendas


# --------------------------------------------------
# FIFO
# --------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def calcular_fifo(df_compras_raw: pd.DataFrame, df_vendas_raw: pd.DataFrame):
    compras = df_compras_raw.copy()
    vendas = df_vendas_raw.copy()

    compras.columns = [c.strip().upper() for c in compras.columns]
    vendas.columns = [c.strip().upper() for c in vendas.columns]

    cols_compras_obrig = ["DATA", "PRODUTO", "STATUS", "QUANTIDADE", "CUSTO UNITÁRIO"]
    cols_vendas_obrig = ["DATA", "PRODUTO", "QTD", "VALOR TOTAL", "STATUS", "CLIENTE"]

    faltando_compras = [c for c in cols_compras_obrig if c not in compras.columns]
    faltando_vendas = [c for c in cols_vendas_obrig if c not in vendas.columns]

    if faltando_compras:
        ui_error(
            f"Aba COMPRAS após limpeza ainda está sem colunas: {faltando_compras}. "
            f"Colunas atuais: {list(compras.columns)}"
        )
        st.stop()
    if faltando_vendas:
        ui_error(
            f"Aba VENDAS após limpeza ainda está sem colunas: {faltando_vendas}. "
            f"Colunas atuais: {list(vendas.columns)}"
        )
        st.stop()

    compras = compras[compras["STATUS"].astype(str).str.upper() == "ENTREGUE"].copy()
    if compras.empty:
        ui_warning("Nenhuma compra com STATUS = ENTREGUE encontrada.")
        return pd.DataFrame(), pd.DataFrame()

    compras["DATA"] = pd.to_datetime(compras["DATA"], errors="coerce", dayfirst=True)
    vendas["DATA"] = pd.to_datetime(vendas["DATA"], errors="coerce", dayfirst=True)
    compras = compras.sort_values("DATA")
    vendas = vendas.sort_values("DATA")

    compras["QUANTIDADE"] = compras["QUANTIDADE"].apply(parse_money).astype(float)
    compras["CUSTO UNITÁRIO"] = compras["CUSTO UNITÁRIO"].apply(parse_money).astype(float)
    compras["CUSTO TOTAL"] = compras["QUANTIDADE"] * compras["CUSTO UNITÁRIO"]
    compras["CUSTO_UNIT_CALC"] = compras["CUSTO TOTAL"] / compras["QUANTIDADE"].replace(0, pd.NA)

    compras = compras[
        (compras["CUSTO_UNIT_CALC"].notna())
        & (compras["CUSTO_UNIT_CALC"] >= 0)
        & (compras["CUSTO_UNIT_CALC"] <= CUSTO_MAX_PLAUSIVEL)
    ].copy()

    if compras.empty:
        ui_warning("Todas as linhas de COMPRAS ficaram inválidas após o filtro de custo.")
        return pd.DataFrame(), pd.DataFrame()

    vendas["QTD"] = vendas["QTD"].apply(parse_money).astype(float)
    vendas["VALOR TOTAL"] = vendas["VALOR TOTAL"].apply(parse_money).astype(float)

    if vendas.empty:
        ui_warning("Nenhuma venda válida encontrada para calcular o FIFO.")
        return pd.DataFrame(), pd.DataFrame()

    estoque = {}
    for _, row in compras.iterrows():
        produto = str(row["PRODUTO"])
        qtd = float(row["QUANTIDADE"])
        if qtd <= 0:
            continue
        custo_unit = float(row["CUSTO_UNIT_CALC"])

        if produto not in estoque:
            estoque[produto] = []
        estoque[produto].append({"qtd": qtd, "custo": custo_unit})

    registros_venda = []
    for _, row in vendas.iterrows():
        produto = str(row["PRODUTO"])
        qtd_venda = float(row["QTD"])
        valor_total = float(row["VALOR TOTAL"])
        data_venda = row["DATA"]

        restante = qtd_venda
        custo_total = 0.0

        if produto in estoque:
            lotes = estoque[produto]
            while restante > 0 and lotes:
                lote = lotes[0]
                if lote["qtd"] <= restante:
                    custo_total += lote["qtd"] * lote["custo"]
                    restante -= lote["qtd"]
                    lotes.pop(0)
                else:
                    custo_total += restante * lote["custo"]
                    lote["qtd"] -= restante
                    restante = 0
        else:
            custo_total = 0.0

        registros_venda.append(
            {
                "DATA": data_venda,
                "PRODUTO": produto,
                "QTD": qtd_venda,
                "VALOR_TOTAL": valor_total,
                "CUSTO_TOTAL": custo_total,
                "CLIENTE": row.get("CLIENTE"),
                "STATUS": row.get("STATUS"),
                "RESTANTE": row.get("RESTANTE", ""),
            }
        )

    df_fifo = pd.DataFrame(registros_venda)
    df_fifo["CUSTO_UNIT"] = df_fifo["CUSTO_TOTAL"] / df_fifo["QTD"].replace(0, pd.NA)

    mask_insano = df_fifo["CUSTO_UNIT"] > CUSTO_MAX_PLAUSIVEL
    df_fifo.loc[mask_insano, "CUSTO_TOTAL"] = 0.0
    df_fifo.loc[mask_insano, "CUSTO_UNIT"] = 0.0

    df_fifo["LUCRO"] = df_fifo["VALOR_TOTAL"] - df_fifo["CUSTO_TOTAL"]
    df_fifo["MES_ANO"] = df_fifo["DATA"].dt.strftime("%Y-%m")

    estoque_reg = []
    for produto, lotes in estoque.items():
        saldo = sum(l["qtd"] for l in lotes)
        if saldo <= 0:
            continue
        valor = sum(l["qtd"] * l["custo"] for l in lotes)
        custo_medio = valor / saldo if saldo else 0.0
        estoque_reg.append(
            {
                "PRODUTO": produto,
                "SALDO_QTD": saldo,
                "VALOR_ESTOQUE": valor,
                "CUSTO_MEDIO_FIFO": custo_medio,
            }
        )
    df_estoque = pd.DataFrame(estoque_reg)

    return df_fifo, df_estoque


@st.cache_data(ttl=300, show_spinner=False)
def calcular_lotes_remanescentes_fifo(df_compras_raw: pd.DataFrame, df_vendas_raw: pd.DataFrame) -> pd.DataFrame:
    compras = df_compras_raw.copy()
    vendas = df_vendas_raw.copy()

    compras.columns = [c.strip().upper() for c in compras.columns]
    vendas.columns = [c.strip().upper() for c in vendas.columns]

    cols_compras_obrig = ["DATA", "PRODUTO", "STATUS", "QUANTIDADE", "CUSTO UNITÁRIO"]
    cols_vendas_obrig = ["DATA", "PRODUTO", "QTD"]

    if any(c not in compras.columns for c in cols_compras_obrig) or any(c not in vendas.columns for c in cols_vendas_obrig):
        return pd.DataFrame(columns=["PRODUTO", "QTD_REMANESCENTE", "DATA_LOTE", "CUSTO_UNIT", "VALOR_LOTE", "DIAS_PARADO_LOTE"])

    compras = compras[compras["STATUS"].astype(str).str.upper() == "ENTREGUE"].copy()
    if compras.empty:
        return pd.DataFrame(columns=["PRODUTO", "QTD_REMANESCENTE", "DATA_LOTE", "CUSTO_UNIT", "VALOR_LOTE", "DIAS_PARADO_LOTE"])

    compras["DATA"] = pd.to_datetime(compras["DATA"], errors="coerce", dayfirst=True)
    vendas["DATA"] = pd.to_datetime(vendas["DATA"], errors="coerce", dayfirst=True)

    compras["QUANTIDADE"] = compras["QUANTIDADE"].apply(parse_money).astype(float)
    compras["CUSTO UNITÁRIO"] = compras["CUSTO UNITÁRIO"].apply(parse_money).astype(float)
    compras["CUSTO TOTAL"] = compras["QUANTIDADE"] * compras["CUSTO UNITÁRIO"]
    compras["CUSTO_UNIT_CALC"] = compras["CUSTO TOTAL"] / compras["QUANTIDADE"].replace(0, pd.NA)
    compras = compras[
        (compras["CUSTO_UNIT_CALC"].notna())
        & (compras["CUSTO_UNIT_CALC"] >= 0)
        & (compras["CUSTO_UNIT_CALC"] <= CUSTO_MAX_PLAUSIVEL)
        & (compras["QUANTIDADE"] > 0)
        & (compras["DATA"].notna())
    ].sort_values(["PRODUTO", "DATA"]).copy()

    vendas["QTD"] = vendas["QTD"].apply(parse_money).astype(float)
    vendas = vendas[(vendas["QTD"] > 0) & (vendas["DATA"].notna())].sort_values(["PRODUTO", "DATA"]).copy()

    estoque = {}
    for _, row in compras.iterrows():
        produto = str(row["PRODUTO"])
        estoque.setdefault(produto, []).append({
            "qtd": float(row["QUANTIDADE"]),
            "custo": float(row["CUSTO_UNIT_CALC"]),
            "data": row["DATA"],
        })

    for _, row in vendas.iterrows():
        produto = str(row["PRODUTO"])
        restante = float(row["QTD"])
        lotes = estoque.get(produto, [])
        while restante > 0 and lotes:
            lote = lotes[0]
            if lote["qtd"] <= restante:
                restante -= lote["qtd"]
                lotes.pop(0)
            else:
                lote["qtd"] -= restante
                restante = 0

    today = pd.Timestamp.now().normalize()
    registros = []
    for produto, lotes in estoque.items():
        for lote in lotes:
            qtd = float(lote.get("qtd", 0))
            if qtd <= 0:
                continue
            data_lote = lote.get("data")
            dias = (today - data_lote.normalize()).days if pd.notna(data_lote) else pd.NA
            custo_unit = float(lote.get("custo", 0))
            registros.append({
                "PRODUTO": produto,
                "QTD_REMANESCENTE": qtd,
                "DATA_LOTE": data_lote,
                "CUSTO_UNIT": custo_unit,
                "VALOR_LOTE": qtd * custo_unit,
                "DIAS_PARADO_LOTE": dias,
            })

    return pd.DataFrame(registros)


# --------------------------------------------------
# CARREGAMENTO + BOTÃO ATUALIZAR
# --------------------------------------------------
df_compras, df_vendas, catalogo = carregar_dados(incluir_catalogo=True)
df_fifo, df_estoque = calcular_fifo(df_compras, df_vendas)
df_lotes_fifo = calcular_lotes_remanescentes_fifo(df_compras, df_vendas)

col_sync, col_btn = st.columns([4, 1])
datas_reg = pd.concat([pd.to_datetime(df_compras["DATA"],errors="coerce"),pd.to_datetime(df_vendas["DATA"],errors="coerce")]).dropna()
ultima_reg = datas_reg.max().strftime("%d/%m/%Y") if not datas_reg.empty else "—"
with col_sync:
    st.markdown(
        f'<div class="sync-info"><span class="sync-dot"></span><b>Planilha conectada</b> · '
        f'{len(df_compras)} compras · {len(df_vendas)} vendas · Último lançamento: {ultima_reg}</div>',
        unsafe_allow_html=True,
    )
with col_btn:
    if st.button("Atualizar dados", key="atualizar_dados", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

if df_fifo.empty:
    ui_warning("Não foi possível calcular FIFO (sem vendas ou sem compras ENTREGUE válidas).")
    st.stop()

# -----------------------------
# MAPA: ESTOQUE ATUAL POR PRODUTO
# -----------------------------
if not df_estoque.empty and ("PRODUTO" in df_estoque.columns) and ("SALDO_QTD" in df_estoque.columns):
    estoque_atual_map = df_estoque.set_index("PRODUTO")["SALDO_QTD"].to_dict()
else:
    estoque_atual_map = {}

def add_estoque_atual(df, col_produto="PRODUTO", nome_col="ESTOQUE_ATUAL"):
    out = df.copy()
    if col_produto in out.columns:
        out[nome_col] = out[col_produto].map(estoque_atual_map).fillna(0)
        # garante numérico bonitinho
        out[nome_col] = out[nome_col].apply(lambda x: int(round(float(x))) if pd.notna(x) else 0)
    else:
        out[nome_col] = 0
    return out

def _render_compact_table(rows, headers):
    """Renderiza uma tabela HTML compacta com hover e links na coluna Produto."""
    thead = "".join([f"<th>{h}</th>" for h in headers])
    tbody = "".join(rows)
    return f'''
<div class="table-mobile-hint">Deslize a tabela para ver mais colunas →</div>
<div class="compact-wrap" tabindex="0" role="region" aria-label="Tabela de dados com rolagem">
  <table class="compact-grid">
    <thead><tr>{thead}</tr></thead>
    <tbody>{tbody}</tbody>
  </table>
</div>
'''

def dataframe_dark(df, *, table_key, **kwargs):
    """Tabela de histórico/resumo 100% escura, sem canvas do tema do Streamlit.
    Mantém os dados, ajuste de ordem e exportação, e rolagem no celular."""
    if not isinstance(df, pd.DataFrame) or df.empty:
        ui_info("Nenhum registro para exibir.")
        return
    view = df.copy()
    with st.expander("Ordenar ou exportar tabela", expanded=False):
        opcoes = ["Ordem original"] + list(view.columns)
        coluna = st.selectbox("Ordenar por", opcoes, key=table_key + "_sort")
        if coluna != "Ordem original":
            crescente = st.selectbox("Direção", ["Crescente", "Decrescente"], key=table_key + "_dir") == "Crescente"
            # Datas e valores já formatados em pt-BR recebem chave numérica adequada.
            def chave(serie):
                if pd.api.types.is_numeric_dtype(serie) or pd.api.types.is_datetime64_any_dtype(serie):
                    return serie
                texto = serie.astype(str).str.strip()
                moeda = texto.str.match(r"^-?\s*R\$").all()
                if moeda:
                    return texto.map(parse_money)
                if texto.str.match(r"^\d{2}/\d{2}/\d{4}").all():
                    return pd.to_datetime(texto.str[:10], format="%d/%m/%Y", errors="coerce")
                return texto.str.casefold()
            view = view.sort_values(coluna, ascending=crescente, kind="stable", key=chave)
        st.download_button(
            "Baixar tabela em CSV", data=csv_loja(view),
            file_name=f"kelvin_{table_key}.csv", mime="text/csv", key=table_key + "_csv",
        )
    rows = []
    for registro in view.itertuples(index=False, name=None):
        rows.append("<tr>" + "".join(_td(_safe(v)) for v in registro) + "</tr>")
    st.markdown(_render_compact_table(rows, [_safe(c) for c in view.columns]), unsafe_allow_html=True)


def _td(txt, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<td{c}>{txt}</td>"

def _safe(s):
    if s is None or (not isinstance(s,(list,dict,tuple,set)) and pd.isna(s)):
        return ""
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _attr_safe(s):
    if s is None:
        return ""
    s = html.escape(str(s), quote=True)
    s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "&#10;")
    return s



def criar_link_lupa(produto, title="Abrir detalhes do produto"):
    prod = "" if produto is None else str(produto)
    origem = st.session_state.get("nav_tab", "📊 Dashboard")
    link = f"?produto={quote(prod)}&origem={quote(str(origem))}"
    return f'<a class="lens" href="{link}" target="_self" title="{_attr_safe(title)}">🔍</a>'


def produto_cell_html(produto, before_lens=False, title="Abrir detalhes do produto"):
    prod = "" if produto is None else str(produto)
    nome = _safe(prod)
    lupa = criar_link_lupa(prod, title=title)
    if before_lens:
        return f'<div class="prodcell"><span class="prod-name">{nome}</span>{lupa}</div>'
    return f'<div class="prodcell"><span class="prod-name">{nome}</span>{lupa}</div>'


def _hint_icon(text, icon="⚠️"):
    return f'<span class="hint-icon" title="{_attr_safe(text)}">{icon}</span>'


def _mini_hover(text, icon="🧠"):
    return f'<span class="mini-hover" title="{_attr_safe(text)}">{icon}</span>'


def _acao_badge(acao):
    acao = "" if acao is None else str(acao)
    mapa = {
        "Comprar já": "badge-buy",
        "Planejar compra": "badge-plan",
        "Teste leve": "badge-test",
        "Monitorar": "badge-watch",
        "Não comprar agora": "badge-skip",
        "Segurar estoque": "badge-hold",
    }
    cls = mapa.get(acao, "badge-hold")
    return f'<span class="badge-action {cls}">{_safe(acao)}</span>'


def _painel_resultado_text(row):
    produto = _safe(row.get("PRODUTO", "")) or "Produto"
    acao = _safe(row.get("ACAO", "Monitorar")) or "Monitorar"

    qtd_total = float(row.get("QTD_VENDIDA_TOTAL", 0) or 0)
    v30 = float(row.get("V30", 0) or 0)
    v60 = float(row.get("V60", 0) or 0)
    v90 = float(row.get("V90", 0) or 0)

    estoque = float(row.get("ESTOQUE_ATUAL", 0) or 0)

    hoje = pd.Timestamp.now().normalize()
    ultima_venda_data = pd.to_datetime(row.get("ULTIMA_VENDA"), errors="coerce")
    dias_desde_ult_venda = None
    dias_ate_prox_venda = None
    if pd.notna(ultima_venda_data):
        ultima_norm = ultima_venda_data.normalize()
        diff = int((hoje - ultima_norm).days)
        if diff >= 0:
            dias_desde_ult_venda = diff
        else:
            dias_ate_prox_venda = abs(diff)

    dias_para_vender = row.get("DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA")

    pontos = []
    if qtd_total <= 1:
        pontos.append("vendeu pouco")
    elif v30 > 0:
        pontos.append("tem venda recente")
    elif v60 > 0 or v90 > 0:
        pontos.append("tem algum histórico de venda")
    else:
        pontos.append("não teve venda recente")

    if qtd_total >= 4 or v30 >= 2:
        pontos.append("histórico bom para tomar decisão")
    elif qtd_total >= 2:
        pontos.append("histórico razoável, mas ainda observando")
    else:
        pontos.append("histórico ainda fraco para cravar compra")

    if acao == "Comprar já":
        pontos.append("vale comprar agora")
    elif acao == "Planejar compra":
        pontos.append("vale planejar a próxima compra")
    elif acao == "Teste leve":
        pontos.append("melhor repor pouco e testar")
    elif acao == "Monitorar":
        pontos.append("melhor não comprar agora")
    elif acao == "Não comprar agora":
        pontos.append("não vale repor neste momento")
    elif acao == "Segurar estoque":
        pontos.append("já tem estoque suficiente por enquanto")

    extras = []
    if dias_desde_ult_venda is not None:
        extras.append(f"Última venda há {dias_desde_ult_venda} dias")
    elif dias_ate_prox_venda is not None:
        extras.append(f"Há venda lançada para daqui a {dias_ate_prox_venda} dias")

    try:
        if pd.notna(dias_para_vender):
            extras.append(f"Demorou cerca de {int(round(float(dias_para_vender)))} dias da compra até vender")
    except Exception:
        pass

    if estoque <= 0:
        extras.append("Estoque atual zerado")

    linhas = [
        "📦 Resultado no painel",
        "",
        f"Produto: {produto}",
        "",
        f"Ação: {acao}",
        "",
    ]

    for p in pontos[:3]:
        linhas.append(f"• {p}")

    if extras:
        linhas.append("")
        linhas.extend(extras[:2])

    return "\n".join(linhas)



def _nivel_confianca(row):
    qtd = float(row.get("QTD_VENDIDA_TOTAL", 0) or 0)
    v30 = float(row.get("V30", 0) or 0)
    v60 = float(row.get("V60", 0) or 0)
    intervalo = row.get("INTERVALO_ESPERADO")
    lag = row.get("DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA")
    sim = float(row.get("V30_SIMILARES", 0) or 0)
    pontos = 0
    if qtd >= 6:
        pontos += 45
    elif qtd >= 4:
        pontos += 36
    elif qtd >= 2:
        pontos += 24
    elif qtd >= 1:
        pontos += 10
    if v30 >= 3:
        pontos += 25
    elif v60 >= 4:
        pontos += 18
    elif v60 >= 2:
        pontos += 10
    if pd.notna(intervalo):
        pontos += 15
    if pd.notna(lag) and float(lag) >= 90:
        pontos -= 18
    elif pd.notna(lag) and float(lag) >= 60:
        pontos -= 10
    if qtd <= 1:
        pontos -= 18
    if qtd <= 1 and sim > 0:
        pontos -= 8
    pontos = max(0, min(100, int(round(pontos))))
    if pontos >= 70:
        return "Alta"
    if pontos >= 45:
        return "Média"
    return "Baixa"


def _risco_analise(row):
    conf = _nivel_confianca(row)
    qtd = float(row.get("QTD_VENDIDA_TOTAL", 0) or 0)
    sim = float(row.get("V30_SIMILARES", 0) or 0)
    if conf == "Alta":
        risco = "Baixo"
    elif conf == "Média":
        risco = "Médio"
    else:
        risco = "Alto"
    if qtd <= 1 and sim > 0:
        risco = "Alto"
    return risco


def normalize_name(s):
    s = "" if s is None else str(s)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8")
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


STOPWORDS_NOME = {
    "de", "do", "da", "dos", "das", "para", "pro", "plus", "com", "sem", "e", "a", "o",
    "wireless", "bluetooth", "usb", "rgb", "led", "gamer", "fone", "mouse", "teclado", "caixa",
    "som", "tws", "pro", "max", "mini", "ultra", "novo", "nova"
}


def tokenizar_produto(s):
    s = normalize_name(s)
    tokens = [t for t in s.split() if t and t not in STOPWORDS_NOME and not t.isdigit()]
    return tokens


def similaridade_produto(a, b):
    ta = set(tokenizar_produto(a))
    tb = set(tokenizar_produto(b))
    if not ta or not tb:
        na, nb = normalize_name(a), normalize_name(b)
        if not na or not nb:
            return 0.0
        return 1.0 if na == nb else 0.0
    inter = len(ta & tb)
    union = len(ta | tb)
    jacc = inter / union if union else 0.0
    prefix_bonus = 0.15 if normalize_name(a)[:10] == normalize_name(b)[:10] else 0.0
    return min(1.0, jacc + prefix_bonus)


def top_similares(produto, universo, limite=3, min_score=0.34):
    sims = []
    for other in universo:
        if other == produto:
            continue
        score = similaridade_produto(produto, other)
        if score >= min_score:
            sims.append((other, score))
    sims.sort(key=lambda x: (-x[1], x[0]))
    return sims[:limite]


def _score_busca_produto(produto, consulta):
    produto_norm = normalize_name(produto)
    consulta_norm = normalize_name(consulta)
    if not consulta_norm:
        return 0.0

    tokens_consulta = [t for t in consulta_norm.split() if t]
    tokens_produto = [t for t in produto_norm.split() if t]
    if not tokens_produto:
        return 0.0

    score = 0.0

    if consulta_norm == produto_norm:
        score += 200
    if consulta_norm in produto_norm:
        score += 90
        if produto_norm.startswith(consulta_norm):
            score += 20

    if tokens_consulta:
        matches = sum(1 for t in tokens_consulta if any(t in tp for tp in tokens_produto))
        score += matches * 28
        cobertura = matches / len(tokens_consulta)
        score += cobertura * 30

    for t in tokens_consulta:
        if len(t) >= 3 and any(tp.startswith(t) for tp in tokens_produto):
            score += 8

    score += SequenceMatcher(None, consulta_norm, produto_norm).ratio() * 35
    return score


def buscar_produtos_relacionados(consulta, produtos, estoque_map, limite=80):
    produtos = list(produtos or [])
    consulta_txt = "" if consulta is None else str(consulta).strip()
    busca_exata = len(consulta_txt) >= 2 and consulta_txt.startswith('"') and consulta_txt.endswith('"')
    consulta_core = consulta_txt[1:-1].strip() if busca_exata else consulta_txt
    consulta_norm = normalize_name(consulta_core)

    resultados = []
    for prod in produtos:
        estoque = float(estoque_map.get(prod, 0) or 0)
        nome_original = "" if prod is None else str(prod)
        nome_norm = normalize_name(nome_original)

        if busca_exata:
            if not consulta_norm:
                score = 0.0
            elif consulta_norm in nome_norm:
                score = 1000.0
                if nome_norm.startswith(consulta_norm):
                    score += 25.0
            else:
                continue
        else:
            score = _score_busca_produto(nome_original, consulta_norm) if consulta_norm else 0.0
            if consulta_norm and score < 18:
                continue

        resultados.append({
            'PRODUTO': nome_original,
            'ESTOQUE': estoque,
            'TEM_ESTOQUE': 1 if estoque > 0 else 0,
            'SCORE': score,
        })

    if not resultados and consulta_norm and not busca_exata:
        for prod in produtos:
            estoque = float(estoque_map.get(prod, 0) or 0)
            resultados.append({
                'PRODUTO': prod,
                'ESTOQUE': estoque,
                'TEM_ESTOQUE': 1 if estoque > 0 else 0,
                'SCORE': SequenceMatcher(None, consulta_norm, normalize_name(prod)).ratio() * 35,
            })

    df_res = pd.DataFrame(resultados)
    if df_res.empty:
        return df_res

    df_res = df_res.sort_values(
        ['TEM_ESTOQUE', 'SCORE', 'ESTOQUE', 'PRODUTO'],
        ascending=[False, False, False, True]
    ).head(limite).reset_index(drop=True)
    return df_res
def label_produto_busca(produto, estoque_map):
    estoque = float(estoque_map.get(produto, 0) or 0)
    status = 'com estoque' if estoque > 0 else 'sem estoque'
    qtd = int(round(estoque)) if float(estoque).is_integer() else round(estoque, 2)
    return f'{produto} — {status} ({qtd})'


def enriquecer_vendas_com_giro_parado(df_sales: pd.DataFrame, df_compras_raw: pd.DataFrame) -> pd.DataFrame:
    """Marca vendas que destravaram produto parado por muito tempo.

    Regra dura e sem inventar moda:
    - calcula SOMENTE pela venda anterior real do mesmo produto;
    - normaliza nome do produto para reduzir erro por acento, espaço ou caixa;
    - NÃO usa compra como fallback, porque isso confunde "dias sem vender" com "dias desde a compra".
    """
    df_sales = ensure_df(df_sales).copy()
    if df_sales.empty:
        return df_sales

    def _produto_key(s):
        return normalize_name(s)

    df_sales = ensure_datetime_series(df_sales, "DATA")
    df_sales["PRODUTO"] = df_sales.get("PRODUTO", "").astype(str).str.strip()
    df_sales["PRODUTO_KEY"] = df_sales["PRODUTO"].apply(_produto_key)
    df_sales["DIAS_PARADO_ANTES_VENDA"] = pd.NA

    partes = []
    for _, grupo in df_sales.groupby("PRODUTO_KEY", sort=False, dropna=False):
        g = grupo.sort_values(["DATA", "PRODUTO"], kind="stable").copy()
        g["_prev_venda"] = g["DATA"].shift(1)
        dias_prev = (g["DATA"] - g["_prev_venda"]).dt.days
        dias_prev = dias_prev.where(g["_prev_venda"].notna(), pd.NA)
        g["DIAS_PARADO_ANTES_VENDA"] = dias_prev.round().astype("Int64")
        partes.append(g.drop(columns=["_prev_venda"], errors="ignore"))

    if not partes:
        return df_sales.drop(columns=["PRODUTO_KEY"], errors="ignore")

    out = pd.concat(partes, axis=0).sort_index()

    def _faixa(dias):
        if pd.isna(dias):
            return ""
        dias = int(dias)
        if dias >= 270:
            return "🎉🎂🎊"
        if dias >= 180:
            return "🎉🎊"
        if dias >= 90:
            return "🎉"
        return ""

    def _legenda(dias):
        if pd.isna(dias):
            return ""
        dias = int(dias)
        if dias >= 270:
            return f"sem vender por {dias} dias — relíquia ressuscitada"
        if dias >= 180:
            return f"sem vender por {dias} dias"
        if dias >= 90:
            return f"voltou a girar após {dias} dias sem vender"
        return ""

    out["EMOJI_GIRO_PARADO"] = out["DIAS_PARADO_ANTES_VENDA"].apply(_faixa)
    out["GIRO_PARADO_LABEL"] = out["DIAS_PARADO_ANTES_VENDA"].apply(_legenda)
    return out.drop(columns=["PRODUTO_KEY"], errors="ignore")


def _media_intervalo_em_dias(df_vendas_prod):
    if df_vendas_prod is None or df_vendas_prod.empty or "DATA" not in df_vendas_prod.columns:
        return np.nan
    datas = (
        pd.to_datetime(df_vendas_prod["DATA"], errors="coerce")
        .dropna()
        .sort_values()
        .dt.normalize()
        .drop_duplicates()
    )
    if len(datas) <= 1:
        return np.nan
    diffs = datas.diff().dt.days.dropna()
    if diffs.empty:
        return np.nan
    return float(diffs.mean())


def _dias_entre_compra_e_venda(c_df, v_df):
    """Mede quanto tempo o item levou para começar a girar.
    Para cada compra, procura a primeira venda no mesmo dia ou depois.
    Retorna média e mediana em dias, quando existir histórico suficiente.
    """
    if c_df is None or v_df is None or c_df.empty or v_df.empty or "DATA" not in c_df.columns or "DATA" not in v_df.columns:
        return np.nan, np.nan

    compras_datas = pd.to_datetime(c_df["DATA"], errors="coerce").dropna().sort_values().dt.normalize().tolist()
    vendas_datas = pd.to_datetime(v_df["DATA"], errors="coerce").dropna().sort_values().dt.normalize().tolist()
    if not compras_datas or not vendas_datas:
        return np.nan, np.nan

    diffs = []
    for dc in compras_datas:
        prox_venda = next((dv for dv in vendas_datas if dv >= dc), None)
        if prox_venda is not None:
            diffs.append((prox_venda - dc).days)

    if not diffs:
        return np.nan, np.nan
    return float(np.mean(diffs)), float(np.median(diffs))


@st.cache_data(ttl=300, show_spinner=False)
def build_reposicao_inteligente(df_fifo, df_estoque, df_compras):
    produtos = sorted(set(df_fifo.get("PRODUTO", pd.Series(dtype=str)).dropna().astype(str).tolist()) |
                      set(df_estoque.get("PRODUTO", pd.Series(dtype=str)).dropna().astype(str).tolist()) |
                      set(df_compras.get("PRODUTO", pd.Series(dtype=str)).dropna().astype(str).tolist()))
    if not produtos:
        return pd.DataFrame()

    fifo = df_fifo.copy()
    fifo = ensure_datetime_series(fifo, "DATA")
    fifo["QTD"] = fifo.get("QTD", 0).apply(parse_money).astype(float)
    fifo["VALOR_TOTAL"] = fifo.get("VALOR_TOTAL", 0).apply(parse_money).astype(float)
    fifo["CUSTO_TOTAL"] = fifo.get("CUSTO_TOTAL", 0).apply(parse_money).astype(float)
    fifo["LUCRO"] = fifo.get("LUCRO", 0).apply(parse_money).astype(float)

    compras = df_compras.copy()
    compras.columns = [str(c).strip().upper() for c in compras.columns]
    compras = ensure_datetime_series(compras, "DATA")
    if "STATUS" in compras.columns:
        compras = compras[compras["STATUS"].astype(str).str.upper() == "ENTREGUE"].copy()
    compras["QUANTIDADE"] = compras.get("QUANTIDADE", 0).apply(parse_money).astype(float)
    compras["CUSTO UNITÁRIO"] = compras.get("CUSTO UNITÁRIO", 0).apply(parse_money).astype(float)
    compras["CUSTO_TOTAL"] = compras["QUANTIDADE"] * compras["CUSTO UNITÁRIO"]

    estoque = df_estoque.copy() if isinstance(df_estoque, pd.DataFrame) else pd.DataFrame()
    if not estoque.empty:
        estoque["SALDO_QTD"] = estoque.get("SALDO_QTD", 0).apply(parse_money).astype(float)
        estoque["VALOR_ESTOQUE"] = estoque.get("VALOR_ESTOQUE", 0).apply(parse_money).astype(float)
        estoque["CUSTO_MEDIO_FIFO"] = estoque.get("CUSTO_MEDIO_FIFO", 0).apply(parse_money).astype(float)

    hoje = pd.Timestamp.now().normalize()
    linhas = []

    for prod in produtos:
        v = fifo[fifo["PRODUTO"] == prod].copy()
        c = compras[compras["PRODUTO"] == prod].copy() if "PRODUTO" in compras.columns else pd.DataFrame()
        e = estoque[estoque["PRODUTO"] == prod].copy() if not estoque.empty and "PRODUTO" in estoque.columns else pd.DataFrame()

        estoque_atual = float(e["SALDO_QTD"].iloc[0]) if not e.empty else 0.0
        valor_estoque = float(e["VALOR_ESTOQUE"].iloc[0]) if not e.empty else 0.0
        custo_fifo = float(e["CUSTO_MEDIO_FIFO"].iloc[0]) if not e.empty else 0.0

        qtd_vendida = float(v["QTD"].sum()) if not v.empty else 0.0
        receita_total = float(v["VALOR_TOTAL"].sum()) if not v.empty else 0.0
        lucro_total = float(v["LUCRO"].sum()) if not v.empty else 0.0
        qtd_comprada = float(c["QUANTIDADE"].sum()) if not c.empty else 0.0

        primeira_venda = v["DATA"].min() if not v.empty else pd.NaT
        ultima_venda = v["DATA"].max() if not v.empty else pd.NaT
        primeira_compra = c["DATA"].min() if not c.empty else pd.NaT
        ultima_compra = c["DATA"].max() if not c.empty else pd.NaT

        media_dias_compra_venda, mediana_dias_compra_venda = _dias_entre_compra_e_venda(c, v)
        dias_primeira_compra_ate_primeira_venda = int((primeira_venda.normalize() - primeira_compra.normalize()).days) if pd.notna(primeira_compra) and pd.notna(primeira_venda) and primeira_venda >= primeira_compra else np.nan
        dias_ultima_compra_ate_ultima_venda = int((ultima_venda.normalize() - ultima_compra.normalize()).days) if pd.notna(ultima_compra) and pd.notna(ultima_venda) and ultima_venda >= ultima_compra else np.nan

        dias_com_historico = max(1, int(((hoje - primeira_venda.normalize()).days + 1)) if pd.notna(primeira_venda) else 1)
        dias_desde_ult_venda = max(0, int((hoje - ultima_venda.normalize()).days)) if pd.notna(ultima_venda) else 9999
        dias_desde_ult_compra = max(0, int((hoje - ultima_compra.normalize()).days)) if pd.notna(ultima_compra) else 9999

        v30 = v[v["DATA"] >= (hoje - pd.Timedelta(days=30))]["QTD"].sum() if not v.empty else 0.0
        v60 = v[v["DATA"] >= (hoje - pd.Timedelta(days=60))]["QTD"].sum() if not v.empty else 0.0
        v90 = v[v["DATA"] >= (hoje - pd.Timedelta(days=90))]["QTD"].sum() if not v.empty else 0.0

        vel_30 = v30 / 30.0
        vel_60 = v60 / 60.0
        vel_90 = v90 / 90.0
        vel_hist = qtd_vendida / dias_com_historico if dias_com_historico else 0.0
        intervalo_medio_vendas = _media_intervalo_em_dias(v)
        intervalo_esperado = float(intervalo_medio_vendas) if pd.notna(intervalo_medio_vendas) else np.nan

        velocidade_base = (vel_30 * 0.50) + (vel_60 * 0.22) + (vel_90 * 0.13) + (vel_hist * 0.15)

        fator_recencia = 1.0
        if pd.notna(intervalo_esperado) and intervalo_esperado > 0:
            relacao = dias_desde_ult_venda / max(intervalo_esperado, 1.0)
            if relacao >= 3.0:
                fator_recencia = 0.35
            elif relacao >= 2.0:
                fator_recencia = 0.55
            elif relacao >= 1.2:
                fator_recencia = 0.80
            elif relacao <= 0.5:
                fator_recencia = 1.12
        else:
            if dias_desde_ult_venda > 90:
                fator_recencia = 0.40
            elif dias_desde_ult_venda > 45:
                fator_recencia = 0.65

        similares = top_similares(prod, produtos, limite=3, min_score=0.34)
        similares_txt = ", ".join([f"{nome} ({score:.0%})" for nome, score in similares])
        boost_similares = 0.0
        ultima_venda_similar = pd.NaT
        ultima_compra_similar = pd.NaT
        intervalo_similar = np.nan
        v30_similares = 0.0

        for nome, score in similares:
            vv = fifo[fifo["PRODUTO"] == nome].copy()
            cc = compras[compras["PRODUTO"] == nome].copy() if "PRODUTO" in compras.columns else pd.DataFrame()
            if not vv.empty:
                vv30 = vv[vv["DATA"] >= (hoje - pd.Timedelta(days=30))]["QTD"].sum() / 30.0
                boost_similares += vv30 * score
                v30_similares += vv[vv["DATA"] >= (hoje - pd.Timedelta(days=30))]["QTD"].sum() * score
                cand_ult_venda = vv["DATA"].max()
                if pd.notna(cand_ult_venda) and (pd.isna(ultima_venda_similar) or cand_ult_venda > ultima_venda_similar):
                    ultima_venda_similar = cand_ult_venda
                cand_intervalo = _media_intervalo_em_dias(vv)
                if pd.notna(cand_intervalo):
                    if pd.isna(intervalo_similar):
                        intervalo_similar = cand_intervalo * score
                    else:
                        intervalo_similar += cand_intervalo * score
            if not cc.empty:
                cand_ult_compra = cc["DATA"].max()
                if pd.notna(cand_ult_compra) and (pd.isna(ultima_compra_similar) or cand_ult_compra > ultima_compra_similar):
                    ultima_compra_similar = cand_ult_compra

        demanda_ajustada = velocidade_base * fator_recencia
        if boost_similares > 0:
            sem_saida_recente = (v30 <= 0 and v60 <= 0)
            if sem_saida_recente and estoque_atual <= 0:
                demanda_ajustada += boost_similares * 0.35
            elif sem_saida_recente:
                demanda_ajustada += boost_similares * 0.18
            else:
                demanda_ajustada += boost_similares * 0.10

        cobertura_dias = (estoque_atual / demanda_ajustada) if demanda_ajustada > 0 else 999.0
        preco_medio = (receita_total / qtd_vendida) if qtd_vendida > 0 else 0.0
        margem_pct = (lucro_total / receita_total) if receita_total > 0 else 0.0
        sell_through = (qtd_vendida / qtd_comprada) if qtd_comprada > 0 else 0.0
        dias_desde_ult_venda_similar = max(0, int((hoje - ultima_venda_similar.normalize()).days)) if pd.notna(ultima_venda_similar) else 9999
        dias_desde_ult_compra_similar = max(0, int((hoje - ultima_compra_similar.normalize()).days)) if pd.notna(ultima_compra_similar) else 9999

        if pd.isna(intervalo_esperado) and pd.notna(intervalo_similar):
            intervalo_esperado = float(intervalo_similar)

        linhas.append({
            "PRODUTO": prod,
            "ESTOQUE_ATUAL": estoque_atual,
            "VALOR_ESTOQUE": valor_estoque,
            "CUSTO_MEDIO_FIFO": custo_fifo,
            "QTD_VENDIDA_TOTAL": qtd_vendida,
            "QTD_COMPRADA_TOTAL": qtd_comprada,
            "RECEITA_TOTAL": receita_total,
            "LUCRO_TOTAL": lucro_total,
            "PRECO_MEDIO": preco_medio,
            "MARGEM_PCT": margem_pct,
            "SELL_THROUGH": sell_through,
            "PRIMEIRA_VENDA": primeira_venda,
            "ULTIMA_VENDA": ultima_venda,
            "PRIMEIRA_COMPRA": primeira_compra,
            "ULTIMA_COMPRA": ultima_compra,
            "ULTIMA_VENDA_SIMILAR": ultima_venda_similar,
            "ULTIMA_COMPRA_SIMILAR": ultima_compra_similar,
            "DIAS_DESDE_ULT_VENDA": dias_desde_ult_venda,
            "DIAS_DESDE_ULT_COMPRA": dias_desde_ult_compra,
            "MEDIA_DIAS_COMPRA_VENDA": media_dias_compra_venda,
            "MEDIANA_DIAS_COMPRA_VENDA": mediana_dias_compra_venda,
            "DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA": dias_primeira_compra_ate_primeira_venda,
            "DIAS_ULTIMA_COMPRA_ATE_ULTIMA_VENDA": dias_ultima_compra_ate_ultima_venda,
            "DIAS_DESDE_ULT_VENDA_SIMILAR": dias_desde_ult_venda_similar,
            "DIAS_DESDE_ULT_COMPRA_SIMILAR": dias_desde_ult_compra_similar,
            "INTERVALO_MEDIO_VENDAS": intervalo_medio_vendas,
            "INTERVALO_MEDIO_SIMILAR": intervalo_similar,
            "INTERVALO_ESPERADO": intervalo_esperado,
            "V30": v30,
            "V60": v60,
            "V90": v90,
            "V30_SIMILARES": v30_similares,
            "VEL_DIA": velocidade_base,
            "FATOR_RECENCIA": fator_recencia,
            "DEMANDA_AJUSTADA_DIA": demanda_ajustada,
            "COBERTURA_DIAS": cobertura_dias,
            "SIMILARES": similares_txt,
            "SCORE_SIMILARES": boost_similares,
        })

    return pd.DataFrame(linhas)


def classificar_reposicao(row, alvo_dias=30, lead_time=10, seguranca=0.20):
    demanda = float(row.get("DEMANDA_AJUSTADA_DIA", 0.0) or 0.0)
    estoque = float(row.get("ESTOQUE_ATUAL", 0.0) or 0.0)
    cobertura = float(row.get("COBERTURA_DIAS", 999.0) or 999.0)
    dias_sem_vender = float(row.get("DIAS_DESDE_ULT_VENDA", 9999) or 9999)
    dias_sem_vender_similar = float(row.get("DIAS_DESDE_ULT_VENDA_SIMILAR", 9999) or 9999)
    dias_sem_comprar = float(row.get("DIAS_DESDE_ULT_COMPRA", 9999) or 9999)
    margem = float(row.get("MARGEM_PCT", 0.0) or 0.0)
    sell_through = float(row.get("SELL_THROUGH", 0.0) or 0.0)
    qtd_vendida_total = float(row.get("QTD_VENDIDA_TOTAL", 0.0) or 0.0)
    qtd_comprada_total = float(row.get("QTD_COMPRADA_TOTAL", 0.0) or 0.0)
    v30 = float(row.get("V30", 0.0) or 0.0)
    v60 = float(row.get("V60", 0.0) or 0.0)
    v90 = float(row.get("V90", 0.0) or 0.0)
    v30_similares = float(row.get("V30_SIMILARES", 0.0) or 0.0)
    intervalo_esperado = float(row.get("INTERVALO_ESPERADO", np.nan)) if pd.notna(row.get("INTERVALO_ESPERADO", np.nan)) else np.nan
    media_dias_compra_venda = float(row.get("MEDIA_DIAS_COMPRA_VENDA", np.nan)) if pd.notna(row.get("MEDIA_DIAS_COMPRA_VENDA", np.nan)) else np.nan
    mediana_dias_compra_venda = float(row.get("MEDIANA_DIAS_COMPRA_VENDA", np.nan)) if pd.notna(row.get("MEDIANA_DIAS_COMPRA_VENDA", np.nan)) else np.nan
    dias_primeira_compra_ate_primeira_venda = float(row.get("DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA", np.nan)) if pd.notna(row.get("DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA", np.nan)) else np.nan
    dias_ultima_compra_ate_ultima_venda = float(row.get("DIAS_ULTIMA_COMPRA_ATE_ULTIMA_VENDA", np.nan)) if pd.notna(row.get("DIAS_ULTIMA_COMPRA_ATE_ULTIMA_VENDA", np.nan)) else np.nan

    # Base de venda mensal: primeiro olha janela recente, mas sem se deixar enganar por 1 venda isolada.
    venda_mensal_bruta = max(v30, v60 / 2.0, v90 / 3.0, demanda * 30.0)
    historico_fraco = qtd_vendida_total <= 1.0 or qtd_comprada_total <= 1.0
    historico_muito_fraco = qtd_vendida_total <= 1.0 and qtd_comprada_total <= 2.0
    venda_isolada_recente = historico_muito_fraco and v30 > 0 and v90 <= 1.0

    lag_compra_venda_ref = np.nan
    for cand in [mediana_dias_compra_venda, media_dias_compra_venda, dias_ultima_compra_ate_ultima_venda, dias_primeira_compra_ate_primeira_venda]:
        if pd.notna(cand):
            lag_compra_venda_ref = float(cand)
            break

    giro_lote_lento = pd.notna(lag_compra_venda_ref) and lag_compra_venda_ref >= 60
    giro_lote_muito_lento = pd.notna(lag_compra_venda_ref) and lag_compra_venda_ref >= 90

    if venda_isolada_recente and pd.notna(lag_compra_venda_ref):
        venda_mensal_ref = min(venda_mensal_bruta, 30.0 / max(lag_compra_venda_ref, 1.0))
    elif historico_muito_fraco and pd.notna(lag_compra_venda_ref):
        venda_mensal_ref = min(venda_mensal_bruta, 30.0 / max(lag_compra_venda_ref, 1.0))
    else:
        venda_mensal_ref = venda_mensal_bruta

    estoque_meses = (estoque / venda_mensal_ref) if venda_mensal_ref > 0 else (999.0 if estoque > 0 else 0.0)
    similar_quente = v30_similares > 1.5 and dias_sem_vender_similar <= 35

    lento = (
        (pd.notna(intervalo_esperado) and intervalo_esperado >= 45)
        or (v90 <= 2 and dias_sem_vender >= 45)
        or venda_mensal_ref < 1.2
        or giro_lote_lento
    )
    muito_lento = (
        (pd.notna(intervalo_esperado) and intervalo_esperado >= 75)
        or (v90 <= 1 and dias_sem_vender >= 80)
        or venda_mensal_ref < 0.55
        or giro_lote_muito_lento
    )
    bom_giro = (
        v30 >= 3
        or venda_mensal_ref >= 3.2
        or (pd.notna(intervalo_esperado) and intervalo_esperado <= 14 and qtd_vendida_total >= 3)
    )
    otimo_giro = (
        v30 >= 6
        or venda_mensal_ref >= 6
        or (pd.notna(intervalo_esperado) and intervalo_esperado <= 7 and qtd_vendida_total >= 4)
    )
    excesso = (
        estoque > 0
        and (
            cobertura >= max(alvo_dias * 2.2, 75)
            or estoque_meses >= 3.0
            or (lento and estoque >= max(2.0, venda_mensal_ref * 2.5))
        )

    )
    janela_planejada = max(7, int(alvo_dias + lead_time))
    janela_enxuta = max(lead_time + 7, int(alvo_dias * 0.65) + lead_time)
    if muito_lento:
        janela_repor = max(lead_time + 5, min(janela_enxuta, 20))
    elif lento:
        janela_repor = max(lead_time + 7, min(janela_enxuta, 28))
    else:
        janela_repor = janela_planejada

    estoque_seguranca = demanda * janela_repor * seguranca
    ponto_pedido = (demanda * lead_time) + estoque_seguranca
    estoque_alvo = (demanda * janela_repor) + estoque_seguranca
    comprar = max(0.0, estoque_alvo - estoque)

    urgencia = 0.0
    motivo = []

    if bom_giro:
        urgencia += 18.0
        motivo.append("tem giro real")
    if otimo_giro:
        urgencia += 12.0
        motivo.append("gira rápido")
    if margem >= 0.22:
        urgencia += 5.0
        motivo.append("margem boa")
    if sell_through >= 0.75 and qtd_comprada_total >= 3:
        urgencia += 5.0
        motivo.append("vende boa parte do que compra")
    if estoque <= 0 and bom_giro:
        urgencia += 22.0
        motivo.append("zerou mas continua com saída")
    if cobertura <= max(lead_time, 7) and venda_mensal_ref >= 2:
        urgencia += 20.0
        motivo.append("estoque curto para o ritmo atual")
    elif cobertura <= max(alvo_dias * 0.55, lead_time + 7) and venda_mensal_ref >= 1.2:
        urgencia += 10.0
    if dias_sem_comprar >= 45 and venda_mensal_ref >= 2 and qtd_vendida_total >= 3:
        urgencia += 6.0
        motivo.append("faz tempo que não recompra")
    if similar_quente and estoque <= 0 and not bom_giro and not historico_muito_fraco:
        urgencia += 8.0
        motivo.append("itens parecidos seguem vendendo")

    if pd.notna(intervalo_esperado) and intervalo_esperado > 0:
        relacao = dias_sem_vender / max(intervalo_esperado, 1.0)
        if relacao >= 2.8:
            urgencia -= 24.0
            motivo.append("já passou muito do ritmo normal de venda")
        elif relacao >= 1.8:
            urgencia -= 14.0
            motivo.append("venda recente esfriou")
        elif relacao >= 1.2:
            urgencia -= 6.0
    else:
        if dias_sem_vender > 60:
            urgencia -= 10.0
        if dias_sem_vender > 120:
            urgencia -= 14.0

    if lento:
        urgencia -= 10.0
        motivo.append("giro lento")
    if muito_lento:
        urgencia -= 16.0
        motivo.append("vende muito devagar")
    if giro_lote_lento:
        urgencia -= 16.0
        motivo.append("demorou muito para girar depois da compra")
    if giro_lote_muito_lento:
        urgencia -= 20.0
        motivo.append("primeiro giro do lote foi muito demorado")
    if historico_fraco:
        urgencia -= 8.0
        motivo.append("histórico ainda fraco")
    if historico_muito_fraco:
        urgencia -= 10.0
    if venda_isolada_recente:
        urgencia -= 14.0
        motivo.append("1 venda isolada recente não prova giro")
    if excesso:
        urgencia -= 30.0
        motivo.append("já tem estoque suficiente por bastante tempo")
        comprar = 0.0

    if estoque <= 0 and muito_lento and not similar_quente:
        comprar = 0.0
    elif estoque <= 0 and lento and not bom_giro:
        comprar = 0.0 if historico_muito_fraco else min(comprar, 1.0)
    elif lento:
        comprar = min(comprar, max(0.0, round(venda_mensal_ref * 0.8)))

    if historico_muito_fraco and giro_lote_muito_lento:
        comprar = 0.0
    if venda_isolada_recente and giro_lote_lento:
        comprar = 0.0
    if not bom_giro and similar_quente and estoque <= 0 and comprar <= 0 and not historico_muito_fraco:
        comprar = 1.0

    urgencia = max(0.0, min(100.0, urgencia))

    if excesso:
        acao = "Não comprar agora"
        urgencia = min(urgencia, 18.0)
        comprar = 0.0
    elif historico_muito_fraco and giro_lote_muito_lento:
        acao = "Não comprar agora"
        urgencia = min(urgencia, 10.0)
        comprar = 0.0
        motivo.append("zerou, mas levou meses para vender")
    elif estoque <= 0 and muito_lento and not similar_quente:
        acao = "Não comprar agora"
        urgencia = min(urgencia, 15.0)
        comprar = 0.0
        motivo.append("zerou, mas o histórico é fraco")
    elif estoque <= 0 and bom_giro and not giro_lote_lento:
        acao = "Comprar já"
        comprar = max(comprar, max(1.0, round(venda_mensal_ref * 0.9)))
        urgencia = max(urgencia, 82.0)
    elif cobertura <= max(lead_time, 7) and bom_giro and not giro_lote_lento:
        acao = "Comprar já"
        urgencia = max(urgencia, 76.0)
    elif cobertura <= max(alvo_dias * 0.55, lead_time + 7) and venda_mensal_ref >= 1.2 and not giro_lote_muito_lento:
        acao = "Planejar compra"
        urgencia = max(urgencia, 56.0)
    elif estoque <= 0 and similar_quente and not historico_muito_fraco:
        acao = "Teste leve"
        comprar = max(1.0, min(2.0, comprar if comprar > 0 else 1.0))
        urgencia = max(urgencia, 40.0)
    elif lento and estoque > 0:
        acao = "Segurar estoque"
        comprar = 0.0
        urgencia = min(urgencia, 28.0)
    else:
        acao = "Monitorar"

    leitura = []
    if estoque <= 0:
        leitura.append("sem estoque hoje")
    else:
        leitura.append(f"estoque atual de {int(round(estoque))} unid.")

    if v30 > 0:
        leitura.append(f"vendeu {int(round(v30))} unid. nos últimos 30 dias")
    elif v90 > 0:
        leitura.append(f"vendeu {int(round(v90))} unid. nos últimos 90 dias")
    else:
        leitura.append("sem venda recente no histórico")

    if pd.notna(intervalo_esperado) and qtd_vendida_total >= 2:
        leitura.append(f"este item costuma sair a cada {float(intervalo_esperado):.0f} dias")
    if pd.notna(lag_compra_venda_ref):
        leitura.append(f"levou cerca de {float(lag_compra_venda_ref):.0f} dias da compra até vender")
    if dias_sem_vender < 9999:
        leitura.append(f"última venda há {int(dias_sem_vender)} dias")
    if dias_sem_comprar < 9999:
        leitura.append(f"última compra há {int(dias_sem_comprar)} dias")
    if similar_quente:
        leitura.append("há item parecido com saída recente")
    if excesso:
        leitura.append("já tem estoque para vários meses")

    resumo = " • ".join(leitura[:6]) if leitura else "sem histórico suficiente"
    motivo_txt = ", ".join(dict.fromkeys(motivo)) if motivo else "combinação de estoque, giro e recência"

    return pd.Series({
        "PONTO_PEDIDO": ponto_pedido,
        "ESTOQUE_ALVO": estoque_alvo,
        "QTD_RECOMENDADA": int(max(0, round(comprar))),
        "URGENCIA": urgencia,
        "ACAO": acao,
        "RESUMO_IA": resumo,
        "MOTIVO_IA": motivo_txt,
    })


def consultar_catalogo(consulta, produtos, estoque_map):
    """Busca estrita por termos; correspondência exata tem prioridade, mesmo sem estoque."""
    original = str(consulta or "").strip()
    exata = len(original) >= 2 and original.startswith('"') and original.endswith('"')
    termo = normalize_name(original[1:-1] if exata else original)
    if not termo:
        return [], []
    termos = termo.split()
    encontrados, sugestoes = [], []
    for prod in sorted(set(str(p) for p in produtos if pd.notna(p))):
        nome = normalize_name(prod)
        if not nome:
            continue
        estoque = float(estoque_map.get(prod, 0) or 0)
        match = termo in nome if exata else all(t in nome for t in termos)
        if match:
            score = (1000 if nome == termo else 200 if termo in nome else 100)
            score += 20 if nome.startswith(termo) else 0
            score += SequenceMatcher(None, termo, nome).ratio() * 10
            encontrados.append((prod, score, estoque))
        elif not exata and len(termo) >= 3:
            # Sugestões de grafia somente quando não há resultados diretos.
            tokens = nome.split()
            similaridades = [max((SequenceMatcher(None, t, p).ratio() for p in tokens), default=0) for t in termos]
            if similaridades and min(similaridades) >= .68:
                sugestoes.append((prod, sum(similaridades)/len(similaridades), estoque))
    chave = lambda x: (-x[1], -int(x[2] > 0), -x[2], x[0])
    encontrados.sort(key=chave)
    sugestoes.sort(key=chave)
    return [p for p,_,_ in encontrados], [p for p,_,_ in sugestoes[:8]] if not encontrados else []


def compras_validas_consulta(compras):
    """Compras entregues com custo registrado válido, sem ocultar valores acima do limite FIFO."""
    c = compras.copy()
    c["DATA"] = pd.to_datetime(c["DATA"], errors="coerce")
    c["QUANTIDADE"] = pd.to_numeric(c["QUANTIDADE"], errors="coerce")
    c["CUSTO UNITÁRIO"] = pd.to_numeric(c["CUSTO UNITÁRIO"], errors="coerce")
    c["CUSTO_TOTAL"] = c["QUANTIDADE"] * c["CUSTO UNITÁRIO"]
    return c.loc[c["STATUS"].astype(str).str.strip().str.upper().eq("ENTREGUE")
                 & c["DATA"].notna() & c["QUANTIDADE"].gt(0)
                 & np.isfinite(c["CUSTO UNITÁRIO"]) & c["CUSTO UNITÁRIO"].ge(0)].sort_values("DATA",kind="stable")


def preparar_vendas_consulta(vendas):
    """Valores lançados: venda faturada = recebida; fiado segue RESTANTE da planilha."""
    v = vendas.copy()
    v["DATA"] = pd.to_datetime(v["DATA"], errors="coerce")
    for c in ["QTD","VALOR_TOTAL","CUSTO_TOTAL","LUCRO"]:
        v[c] = pd.to_numeric(v[c],errors="coerce").fillna(0.0)
    faturado = v["STATUS"].astype(str).str.strip().str.upper().eq("FATURADO")
    v["A_RECEBER"] = 0.0
    if (~faturado).any():
        v.loc[~faturado,"A_RECEBER"] = v.loc[~faturado].apply(calcular_saldo_a_receber,axis=1)
    v["RECEBIDO"] = (v["VALOR_TOTAL"] - v["A_RECEBER"]).clip(lower=0)
    v["PRECO_UNIT"] = v["VALOR_TOTAL"].div(v["QTD"].replace(0,np.nan))
    v["CUSTO_UNITARIO"] = v["CUSTO_TOTAL"].div(v["QTD"].replace(0,np.nan))
    return v.sort_values("DATA",ascending=False,kind="stable")


def filtrar_vendas_consulta(v, periodo, hoje=None):
    if periodo == "Todo o histórico":
        return v.copy()
    hoje = pd.Timestamp.now(tz="America/Cuiaba").tz_localize(None).normalize() if hoje is None else pd.Timestamp(hoje).normalize()
    if periodo == "Este mês":
        inicio = hoje.replace(day=1)
    else:
        dias = {"Últimos 30 dias":30,"Últimos 90 dias":90,"Últimos 12 meses":365}[periodo]
        inicio = hoje-pd.Timedelta(days=dias-1) if dias != 365 else hoje-pd.DateOffset(months=12)+pd.Timedelta(days=1)
    return v.loc[v["DATA"].dt.normalize().between(inicio,hoje)].copy()


def resumo_vendas_consulta(v):
    qtd = float(v["QTD"].sum())
    total = float(v["VALOR_TOTAL"].sum())
    return {"qtd":qtd,"registros":len(v),"total":total,"custo":float(v["CUSTO_TOTAL"].sum()),
            "lucro":float(v["LUCRO"].sum()),"recebido":float(v["RECEBIDO"].sum()),
            "a_receber":float(v["A_RECEBER"].sum()),"preco_medio":total/qtd if qtd > 0 else np.nan}


def _consulta_link(prod):
    origem = st.session_state.get("nav_tab","🔎 Pesquisa de produto")
    return f"?produto={quote(str(prod),safe='')}&amp;origem={quote(str(origem),safe='')}"


def render_resultados_consulta(nomes, df_fifo, df_estoque, df_compras, sugestao=False):
    """Lista clicável com custo e estoque, sem exigir outro seletor."""
    c = compras_validas_consulta(df_compras)
    ultimo = c.drop_duplicates("PRODUTO",keep="last").set_index("PRODUTO")["CUSTO UNITÁRIO"].to_dict()
    if not df_estoque.empty:
        disponiveis = df_estoque.set_index("PRODUTO")["SALDO_QTD"].to_dict()
    else:
        disponiveis = {}
    vendidos = df_fifo.groupby("PRODUTO")["QTD"].sum().to_dict() if not df_fifo.empty else {}
    st.markdown(
        f'<div class="consult-results-title">{"Produtos parecidos" if sugestao else "Resultados da busca"}'
        f'<span>{len(nomes)} {"sugestão(ões)" if sugestao else "produto(s)"}</span></div>',
        unsafe_allow_html=True,
    )
    rows = []
    for prod in nomes:
        qtd = float(disponiveis.get(prod,0))
        custo = ultimo.get(prod,np.nan)
        badge = "consult-stock-yes" if qtd > 0 else "consult-stock-no"
        rows.append(
            f'<a class="consult-result" href="{_consulta_link(prod)}" target="_self" '
            f'aria-label="Consultar {_attr_safe(prod)}">'
            f'<div class="consult-result-name">{_safe(prod)}</div>'
            f'<div class="consult-result-meta"><span class="consult-result-stock {badge}">{numero_br(qtd)} em estoque</span>'
            f'<span><small>Último custo</small><b>{format_reais(custo)}</b></span>'
            f'<span><small>Vendidas</small><b>{numero_br(vendidos.get(prod,0))} un.</b></span></div>'
            f'<span class="consult-result-arrow" aria-hidden="true">›</span></a>'
        )
    st.markdown('<div class="consult-results">'+''.join(rows)+'</div>',unsafe_allow_html=True)


def tabela_consulta(df, chave, moeda=(), inteiros=(), datas=()):
    """Tabela escura, valores legíveis; CSV com dados numéricos, sem limite oculto."""
    if df.empty:
        ui_info("Nenhum registro para exibir.")
        return
    rows = []
    for registro in df.itertuples(index=False,name=None):
        cells = []
        for col, val in zip(df.columns,registro):
            cls = ""
            if col in moeda:
                texto = format_reais(val)
                if "Lucro" in col and pd.notna(val):
                    cls = "positive" if float(val)>0 else "negative" if float(val)<0 else ""
            elif col in inteiros:
                texto = numero_br(val,0 if pd.notna(val) and float(val).is_integer() else 2)
            elif col in datas:
                dt = pd.to_datetime(val,errors="coerce")
                texto = dt.strftime("%d/%m/%Y") if pd.notna(dt) else "—"
            else:
                texto = str(val) if pd.notna(val) and str(val).strip() else "—"
            cells.append(_td(_safe(texto),cls))
        rows.append("<tr>"+"".join(cells)+"</tr>")
    st.markdown(_render_compact_table(rows,[_safe(c) for c in df.columns]),unsafe_allow_html=True)
    ui_caption(f"{len(df)} registro(s) · todos os registros desta seleção estão disponíveis no CSV.")
    st.download_button("Exportar CSV",data=csv_loja(df),file_name=f"kelvin_{chave}.csv",mime="text/csv",key="consulta_csv_"+chave)


def render_product_details(prod_sel, busca_produto, todos_produtos, df_fifo, df_estoque, df_compras, estoque_atual_map):
    """Ficha objetiva: apenas dados observados, custos FIFO e histórico de movimentações."""
    compras_prod = df_compras.loc[df_compras["PRODUTO"].eq(prod_sel)].copy()
    compras_prod["DATA"] = pd.to_datetime(compras_prod["DATA"],errors="coerce")
    compras_prod["QUANTIDADE"] = pd.to_numeric(compras_prod["QUANTIDADE"],errors="coerce")
    compras_prod["CUSTO UNITÁRIO"] = pd.to_numeric(compras_prod["CUSTO UNITÁRIO"],errors="coerce")
    compras_prod["CUSTO_TOTAL"] = compras_prod["QUANTIDADE"]*compras_prod["CUSTO UNITÁRIO"]
    compras_entregues = compras_validas_consulta(compras_prod)
    vendas_todas = preparar_vendas_consulta(df_fifo.loc[df_fifo["PRODUTO"].eq(prod_sel)])
    linha_est = df_estoque.loc[df_estoque["PRODUTO"].eq(prod_sel)] if not df_estoque.empty else pd.DataFrame()
    saldo = float(linha_est["SALDO_QTD"].iloc[0]) if not linha_est.empty else 0.0
    valor_estoque = float(linha_est["VALOR_ESTOQUE"].iloc[0]) if not linha_est.empty else 0.0
    custo_fifo = float(linha_est["CUSTO_MEDIO_FIFO"].iloc[0]) if saldo > 0 else np.nan
    qtd_entregue = compras_prod.loc[compras_prod["STATUS"].astype(str).str.strip().str.upper().eq("ENTREGUE"),"QUANTIDADE"].sum()
    saldo_registros = float(qtd_entregue - vendas_todas["QTD"].sum())
    ult_compra = compras_entregues.iloc[-1] if not compras_entregues.empty else None
    custo_ultimo = ult_compra["CUSTO UNITÁRIO"] if ult_compra is not None else np.nan
    data_ult_compra = ult_compra["DATA"].strftime("%d/%m/%Y") if ult_compra is not None else "Sem compra entregue"
    status = "Saldo negativo nos registros" if saldo_registros < -1e-6 else "Estoque disponível" if saldo>0 else "Sem estoque"
    stock_class = "consult-stock-no" if saldo<=0 or saldo_registros<0 else "consult-stock-yes"
    st.markdown(
        f'<div class="consult-ficha"><div><div class="consult-ficha-kicker">Consulta do produto</div>'
        f'<div class="consult-ficha-title">{_safe(prod_sel)}</div></div>'
        f'<span class="consult-result-stock {stock_class}">{_safe(status)}</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section-title">Estoque e custo atual</div>',unsafe_allow_html=True)
    render_kpis([
        ("Disponível agora",numero_br(saldo)+" un.","Saldo FIFO atual","primary"),
        ("Último custo de compra",format_reais(custo_ultimo),data_ult_compra,"warm"),
        ("Custo médio unitário FIFO",format_reais(custo_fifo),"Dos lotes que ainda restam",""),
        ("Capital em estoque",format_reais(valor_estoque),"Soma do custo dos lotes disponíveis",""),
    ])
    if saldo_registros < -1e-6 or abs(max(saldo_registros,0)-saldo)>1e-6:
        ui_warning(f"Saldo pelos lançamentos: {numero_br(saldo_registros)} un. · Saldo FIFO: {numero_br(saldo)} un. Confira compras e vendas. A falta de custo pode superestimar o lucro FIFO.")
    if compras_entregues["CUSTO UNITÁRIO"].gt(CUSTO_MAX_PLAUSIVEL).any():
        ui_warning(f"Há compra(s) acima de {format_reais(CUSTO_MAX_PLAUSIVEL)} por unidade. A consulta mostra o valor registrado, mas o cálculo FIFO existente desconsidera esse custo. Confira os lançamentos.")
    if not vendas_todas.empty and (vendas_todas["CUSTO_TOTAL"].eq(0) & vendas_todas["QTD"].gt(0)).any():
        ui_caption("Há venda(s) com custo FIFO zerado. Confira se houve lançamento de compra ou se o custo era realmente zero.")
    st.markdown('<div class="section-title">Vendas e resultado</div>',unsafe_allow_html=True)
    periodo = st.selectbox("Período das vendas",["Todo o histórico","Este mês","Últimos 30 dias","Últimos 90 dias","Últimos 12 meses"],key="consulta_periodo_vendas")
    vendas = filtrar_vendas_consulta(vendas_todas,periodo)
    r = resumo_vendas_consulta(vendas)
    ultima = vendas_todas.iloc[0] if not vendas_todas.empty else None
    preco_ultima = ultima["PRECO_UNIT"] if ultima is not None else np.nan
    data_ultima = ultima["DATA"].strftime("%d/%m/%Y") if ultima is not None and pd.notna(ultima["DATA"]) else "Sem vendas registradas"
    render_kpis([
        ("Unidades vendidas",numero_br(r["qtd"])+" un.",f"{r['registros']} lançamento(s)", "primary"),
        ("Valor vendido",format_reais(r["total"]),"Inclui vendas faturadas e fiadas",""),
        ("Recebido registrado",format_reais(r["recebido"]),"Faturado + valores já pagos","primary"),
        ("A receber",format_reais(r["a_receber"]),"Saldo em aberto das vendas","warm"),
    ])
    render_kpis([
        ("Lucro bruto FIFO",format_reais(r["lucro"]),"Valor vendido menos custo FIFO","primary" if r["lucro"]>=0 else "danger"),
        ("Custo dos produtos vendidos",format_reais(r["custo"]),"Custo FIFO das unidades vendidas",""),
        ("Preço médio de venda",format_reais(r["preco_medio"]),"Valor vendido ÷ quantidade",""),
        ("Último preço de venda",format_reais(preco_ultima),data_ultima+" · histórico completo",""),
    ])
    ui_caption("Recebido é inferido do status FATURADO e do campo RESTANTE da planilha (por data da venda, não do pagamento). Lucro bruto inclui fiados e não desconta despesas externas ao custo FIFO.")
    if not vendas.empty:
        st.markdown('<div class="section-title">Histórico mensal de vendas</div>',unsafe_allow_html=True)
        mensal = vendas.assign(MES=vendas["DATA"].dt.to_period("M")).groupby("MES",as_index=False).agg(
            Unidades=("QTD","sum"),Vendido=("VALOR_TOTAL","sum"),Recebido=("RECEBIDO","sum"),
            A_receber=("A_RECEBER","sum"),Custo_FIFO=("CUSTO_TOTAL","sum"),Lucro_bruto=("LUCRO","sum"))
        mensal = mensal.sort_values("MES",ascending=False)
        mensal["MES"] = mensal["MES"].map(lambda m:m.strftime("%m/%Y"))
        mensal = mensal.rename(columns={"MES":"Mês","A_receber":"A receber","Custo_FIFO":"Custo FIFO","Lucro_bruto":"Lucro bruto"})
        tabela_consulta(mensal,"vendas_mensais_produto",moeda=["Vendido","Recebido","A receber","Custo FIFO","Lucro bruto"],inteiros=["Unidades"])
        st.markdown('<div class="section-title">Histórico de vendas · por lançamento</div>',unsafe_allow_html=True)
        hist = vendas[["DATA","CLIENTE","STATUS","QTD","PRECO_UNIT","VALOR_TOTAL","CUSTO_UNITARIO","CUSTO_TOTAL","LUCRO","RECEBIDO","A_RECEBER"]].rename(columns={
            "DATA":"Data","CLIENTE":"Cliente","STATUS":"Status","QTD":"Qtd.","PRECO_UNIT":"Preço un.","VALOR_TOTAL":"Total vendido","CUSTO_UNITARIO":"Custo un. FIFO","CUSTO_TOTAL":"Custo total FIFO","LUCRO":"Lucro bruto","RECEBIDO":"Recebido","A_RECEBER":"A receber"})
        tabela_consulta(hist,"vendas_produto",moeda=["Preço un.","Total vendido","Custo un. FIFO","Custo total FIFO","Lucro bruto","Recebido","A receber"],inteiros=["Qtd."],datas=["Data"])
    else:
        ui_info("Nenhuma venda registrada para este produto no período selecionado.")
    st.markdown('<div class="section-title">Histórico completo de compras</div>',unsafe_allow_html=True)
    qtd_comp = float(compras_entregues["QUANTIDADE"].sum())
    total_comp = float(compras_entregues["CUSTO_TOTAL"].sum())
    render_kpis([
        ("Unidades compradas",numero_br(qtd_comp)+" un.","Compras entregues com custo válido",""),
        ("Total investido em compras",format_reais(total_comp),"Compras entregues com custo válido","primary"),
        ("Custo médio das compras",format_reais(total_comp/qtd_comp if qtd_comp>0 else np.nan),"Média ponderada pela quantidade",""),
        ("Menor / maior custo",format_reais(compras_entregues["CUSTO UNITÁRIO"].min())+" / "+format_reais(compras_entregues["CUSTO UNITÁRIO"].max()),"Histórico válido de compras entregues",""),
    ])
    if not compras_prod.empty:
        cp = compras_prod.sort_values("DATA",ascending=False,kind="stable")[["DATA","STATUS","QUANTIDADE","CUSTO UNITÁRIO","CUSTO_TOTAL"]].rename(columns={
            "DATA":"Data","STATUS":"Status","QUANTIDADE":"Qtd.","CUSTO UNITÁRIO":"Custo unitário","CUSTO_TOTAL":"Custo total"})
        tabela_consulta(cp,"compras_produto",moeda=["Custo unitário","Custo total"],inteiros=["Qtd."],datas=["Data"])
    else:
        ui_info("Nenhuma compra registrada para este produto.")
    if not df_lotes_fifo.empty:
        lotes = df_lotes_fifo.loc[df_lotes_fifo["PRODUTO"].eq(prod_sel)].copy()
        if not lotes.empty:
            st.markdown('<div class="section-title">Lotes que ainda estão no estoque</div>',unsafe_allow_html=True)
            lotes = lotes.sort_values("DATA_LOTE",kind="stable")[["DATA_LOTE","QTD_REMANESCENTE","CUSTO_UNIT","VALOR_LOTE","DIAS_PARADO_LOTE"]].rename(columns={
                "DATA_LOTE":"Data de compra","QTD_REMANESCENTE":"Qtd. restante","CUSTO_UNIT":"Custo unitário","VALOR_LOTE":"Valor do lote","DIAS_PARADO_LOTE":"Dias em estoque"})
            tabela_consulta(lotes,"lotes_produto",moeda=["Custo unitário","Valor do lote"],inteiros=["Qtd. restante","Dias em estoque"],datas=["Data de compra"])



# --------------------------------------------------
# UTILIDADES DE GESTÃO E RELATÓRIOS
# --------------------------------------------------
def numero_br(valor, casas=0):
    try:
        n = float(valor)
        if not np.isfinite(n):
            return "—"
        return f"{n:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    except (TypeError, ValueError):
        return "—"


def csv_loja(df):
    """CSV para Excel/Sheets em pt-BR; protege células de texto com fórmula."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        out[col] = out[col].map(
            lambda x: "'" + x if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@")) else x
        )
    return out.to_csv(index=False, sep=";", decimal=",", date_format="%d/%m/%Y").encode("utf-8-sig")


def render_kpis(items):
    """Cada item: (rótulo, valor, contexto, tom, [delta, classe])."""
    cards = []
    for item in items:
        label, valor, desc, tone = item[:4]
        delta_html = ""
        if len(item) > 4 and item[4]:
            texto, classe = item[4]
            classe = classe if classe in ("delta-pos", "delta-neg", "delta-neutral") else "delta-neutral"
            delta_html = f'<span class="kpi-delta {classe}">{_safe(texto)}</span>'
        tone = tone if tone in ("primary", "warm", "danger") else ""
        cards.append(
            f'<div class="kpi-card {"kpi-"+tone if tone else ""}">'
            f'<div class="kpi-label">{_safe(label)}</div>'
            f'<div class="kpi-value">{_safe(valor)}</div>'
            f'<div class="kpi-pill">{_safe(desc)}</div>{delta_html}</div>'
        )
    st.markdown('<div class="kpi-row">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def comparar_periodo_faturado(df_fifo, mes, hoje=None):
    """Mês completo vs anterior; mês em andamento vs mesmos dias anteriores."""
    if mes == "Todos":
        return None
    try:
        atual = pd.Period(mes, freq="M")
    except (ValueError, TypeError):
        return None
    hoje = pd.Timestamp.now(tz="America/Cuiaba").tz_localize(None).normalize() if hoje is None else pd.Timestamp(hoje).normalize()
    anterior = atual - 1
    inicio_atual = atual.start_time
    fim_atual = atual.end_time.normalize()
    fim_anterior = anterior.end_time.normalize()
    parcial = atual == hoje.to_period("M")
    if parcial:
        fim_atual = min(fim_atual, hoje)
        fim_anterior = min(fim_anterior, anterior.start_time + pd.Timedelta(days=hoje.day - 1))
    vendas = df_fifo.loc[df_fifo["STATUS"].astype(str).str.strip().str.upper().eq("FATURADO")].copy()
    datas = pd.to_datetime(vendas["DATA"], errors="coerce").dt.normalize()
    base_atual = vendas.loc[datas.between(inicio_atual, fim_atual)]
    base_ant = vendas.loc[datas.between(anterior.start_time, fim_anterior)]
    if base_ant.empty:
        return None
    anterior_rec = float(base_ant["VALOR_TOTAL"].sum())
    anterior_lucro = float(base_ant["LUCRO"].sum())
    atual_rec = float(base_atual["VALOR_TOTAL"].sum())
    atual_lucro = float(base_atual["LUCRO"].sum())
    def delta(cur, prev):
        if prev <= 0:
            return None
        pct = (cur - prev) / prev * 100
        return (f'{"+" if pct > 0 else ""}{numero_br(pct,1)}%', "delta-pos" if pct > 0 else "delta-neg" if pct < 0 else "delta-neutral")
    return {
        "faturamento": delta(atual_rec, anterior_rec),
        "lucro": delta(atual_lucro, anterior_lucro),
        "rotulo": f"vs. {anterior.month:02d}/{anterior.year}" + (f" até dia {fim_anterior.day}" if parcial else ""),
    }


def lista_reposicao_exportavel(view, compras):
    """Usa último custo entregue (referência), nunca custo zero para item sem preço conhecido."""
    lista = view.loc[view["QTD_RECOMENDADA"].fillna(0)>0, ["PRODUTO","ACAO","URGENCIA","ESTOQUE_ATUAL","QTD_RECOMENDADA","CUSTO_MEDIO_FIFO"]].copy()
    c = compras.loc[compras["STATUS"].astype(str).str.strip().str.upper().eq("ENTREGUE")].copy()
    c["DATA"] = pd.to_datetime(c["DATA"],errors="coerce")
    c["_CUSTO"] = c["CUSTO UNITÁRIO"].map(_numero_planilha)
    c = c.loc[c["DATA"].notna() & c["_CUSTO"].notna() & c["_CUSTO"].between(0,CUSTO_MAX_PLAUSIVEL)]
    ult = c.sort_values("DATA",kind="stable").drop_duplicates("PRODUTO",keep="last").set_index("PRODUTO")
    lista["CUSTO_REFERENCIA"] = lista["PRODUTO"].map(ult["_CUSTO"])
    lista["DATA_CUSTO_REFERENCIA"] = lista["PRODUTO"].map(ult["DATA"])
    lista["ORIGEM_CUSTO"] = np.where(lista["CUSTO_REFERENCIA"].notna(),"Última compra entregue","Sem custo disponível")
    fallback = lista["CUSTO_REFERENCIA"].isna() & lista["CUSTO_MEDIO_FIFO"].gt(0)
    lista.loc[fallback,"CUSTO_REFERENCIA"] = lista.loc[fallback,"CUSTO_MEDIO_FIFO"]
    lista.loc[fallback,"ORIGEM_CUSTO"] = "Custo médio FIFO"
    lista["CAPITAL_ESTIMADO"] = lista["QTD_RECOMENDADA"]*lista["CUSTO_REFERENCIA"]
    return lista.drop(columns="CUSTO_MEDIO_FIFO")


def montar_inventario(df_compras, df_vendas, df_estoque, df_lotes_fifo, catalogo=(), limite_baixo=3):
    """Concilia saldo de lançamentos e saldo FIFO sem modificar nenhum deles."""
    c = df_compras.copy()
    v = df_vendas.copy()
    produtos = set(str(x).strip() for x in catalogo if pd.notna(x) and str(x).strip())
    produtos |= set(c["PRODUTO"].dropna().astype(str).str.strip())
    produtos |= set(v["PRODUTO"].dropna().astype(str).str.strip())
    produtos.discard("")
    if not produtos:
        return pd.DataFrame(columns=["PRODUTO","COMPRADO","VENDIDO","SALDO_REGISTROS","SALDO_FIFO","VALOR_FIFO","CUSTO_FIFO","DIAS_LOTE","ULTIMA_VENDA","SITUACAO"])
    base = pd.DataFrame({"PRODUTO": sorted(produtos)})
    c = c.loc[c["STATUS"].astype(str).str.strip().str.upper().eq("ENTREGUE")].copy()
    c["QUANTIDADE"] = c["QUANTIDADE"].map(parse_money)
    v["QTD"] = v["QTD"].map(parse_money)
    c_agg = c.groupby("PRODUTO")["QUANTIDADE"].sum()
    v_agg = v.groupby("PRODUTO")["QTD"].sum()
    base["COMPRADO"] = base["PRODUTO"].map(c_agg).fillna(0.0)
    base["VENDIDO"] = base["PRODUTO"].map(v_agg).fillna(0.0)
    base["SALDO_REGISTROS"] = base["COMPRADO"] - base["VENDIDO"]
    for src, dst in [("SALDO_QTD","SALDO_FIFO"),("VALOR_ESTOQUE","VALOR_FIFO"),("CUSTO_MEDIO_FIFO","CUSTO_FIFO")]:
        if not df_estoque.empty and "PRODUTO" in df_estoque.columns and src in df_estoque.columns:
            base[dst] = base["PRODUTO"].map(df_estoque.set_index("PRODUTO")[src]).fillna(0.0)
        else:
            base[dst] = 0.0
    if not df_lotes_fifo.empty and {"PRODUTO","DIAS_PARADO_LOTE"}.issubset(df_lotes_fifo.columns):
        base["DIAS_LOTE"] = base["PRODUTO"].map(df_lotes_fifo.groupby("PRODUTO")["DIAS_PARADO_LOTE"].max())
    else:
        base["DIAS_LOTE"] = np.nan
    if not v.empty:
        ultima = v.assign(DATA=pd.to_datetime(v["DATA"], errors="coerce")).groupby("PRODUTO")["DATA"].max()
        base["ULTIMA_VENDA"] = pd.to_datetime(base["PRODUTO"].map(ultima), errors="coerce")
    else:
        base["ULTIMA_VENDA"] = pd.NaT
    saldo = base["SALDO_REGISTROS"]
    diferenca = (saldo.clip(lower=0) - base["SALDO_FIFO"]).abs() > 1e-6
    base["SITUACAO"] = np.select(
        [saldo < -1e-6, diferenca, saldo.abs() < 1e-6, saldo <= limite_baixo],
        ["Saldo negativo", "Divergência FIFO", "Sem estoque", "Estoque baixo"],
        default="Disponível",
    )
    ordem = {"Saldo negativo":0,"Divergência FIFO":1,"Estoque baixo":2,"Sem estoque":3,"Disponível":4}
    base["_ORDEM"] = base["SITUACAO"].map(ordem)
    return base.sort_values(["_ORDEM","SALDO_REGISTROS","PRODUTO"], kind="stable").drop(columns="_ORDEM").reset_index(drop=True)


def render_inventario(df_compras, df_vendas, df_estoque, df_lotes_fifo, catalogo):
    st.markdown(
        '<div class="section-title">Inventário</div>'
        '<div class="section-sub">Saldo registrado, disponibilidade FIFO e custo de estoque — com conferência dos produtos cadastrados.</div>',
        unsafe_allow_html=True,
    )
    a,b,c = st.columns([2.6,1.5,1])
    with a:
        busca = st.text_input("Buscar produto", placeholder="Ex.: fone, cabo, smartwatch", key="inventario_busca")
    with b:
        filtro = st.selectbox("Situação", ["Todos","Saldo negativo","Divergência FIFO","Estoque baixo","Sem estoque","Disponível"], key="inventario_situacao")
    with c:
        limite = st.number_input("Estoque baixo até", min_value=1, max_value=30, value=3, step=1, key="inventario_limite")
    base = montar_inventario(df_compras,df_vendas,df_estoque,df_lotes_fifo,catalogo,limite)
    if base.empty:
        ui_info("Ainda não há produtos no catálogo ou nos lançamentos.")
        return
    neg = int(base["SITUACAO"].eq("Saldo negativo").sum())
    div = int(base["SITUACAO"].eq("Divergência FIFO").sum())
    baixos = int(base["SITUACAO"].eq("Estoque baixo").sum())
    zerados = int(base["SITUACAO"].eq("Sem estoque").sum())
    render_kpis([
        ("Capital em estoque",format_reais(base["VALOR_FIFO"].sum()),"Valorização pelo saldo FIFO","primary"),
        ("Unidades disponíveis",numero_br(base["SALDO_FIFO"].sum()),f"{int((base['SALDO_FIFO']>0).sum())} produtos com saldo FIFO",""),
        ("Estoque baixo",numero_br(baixos),f"De 1 a {int(limite)} unidade(s)","warm"),
        ("Conferir saldo",numero_br(neg+div),f"{neg} negativos · {div} divergências", "danger" if neg+div else ""),
    ])
    if neg+div:
        ui_warning(f"{neg} produto(s) com saldo negativo e {div} divergência(s) entre lançamentos e FIFO. Confira as entradas e saídas na planilha; nenhum saldo foi corrigido automaticamente.")
    view = base.copy()
    if busca.strip():
        termo = normalize_name(busca)
        view = view.loc[view["PRODUTO"].map(lambda p: termo in normalize_name(p))]
    if filtro != "Todos":
        view = view.loc[view["SITUACAO"].eq(filtro)]
    ui_caption(f"{len(view)} de {len(base)} produtos · {zerados} sem estoque no catálogo · saldo de registros = compras ENTREGUES − vendas.")
    ordem = st.selectbox("Ordenar por", ["Prioridade de conferência","Maior valor em estoque","Nome do produto","Maior saldo FIFO"], key="inventario_ordem")
    if ordem != "Prioridade de conferência":
        col, asc = {"Maior valor em estoque":("VALOR_FIFO",False),"Nome do produto":("PRODUTO",True),"Maior saldo FIFO":("SALDO_FIFO",False)}[ordem]
        view = view.sort_values([col,"PRODUTO"] if col!="PRODUTO" else [col],ascending=[asc,True] if col!="PRODUTO" else [asc],kind="stable")
    if view.empty:
        ui_info("Não há produtos com os filtros selecionados.")
        return
    x,y = st.columns([1,2])
    with x:
        tamanho = st.selectbox("Itens por página",[25,50,100],key="inventario_tamanho")
    n_paginas = max(1,(len(view)+tamanho-1)//tamanho)
    with y:
        pagina = st.selectbox("Página",list(range(1,n_paginas+1)),format_func=lambda p:f"{p} de {n_paginas}",key="inventario_pagina")
    rows = []
    badge_map={"Saldo negativo":"badge-red","Divergência FIFO":"badge-yellow","Estoque baixo":"badge-yellow","Sem estoque":"badge-soft","Disponível":"badge-green"}
    for _, linha in view.iloc[(pagina-1)*tamanho:pagina*tamanho].iterrows():
        situacao = linha["SITUACAO"]
        badge = f'<span class="badge-soft {badge_map.get(situacao,"")}">{_safe(situacao)}</span>'
        dias = "—" if pd.isna(linha["DIAS_LOTE"]) else numero_br(linha["DIAS_LOTE"])
        custo = format_reais(linha["CUSTO_FIFO"]) if linha["SALDO_FIFO"]>0 else "—"
        ultimo = linha["ULTIMA_VENDA"].strftime("%d/%m/%Y") if pd.notna(linha["ULTIMA_VENDA"]) else "—"
        rows.append("<tr>"+_td(produto_cell_html(linha["PRODUTO"]))+_td(badge)
            +_td(numero_br(linha["SALDO_REGISTROS"]),"negative" if linha["SALDO_REGISTROS"]<0 else "")
            +_td(numero_br(linha["SALDO_FIFO"]))+_td(custo)+_td(format_reais(linha["VALOR_FIFO"]))
            +_td(dias,"muted")+_td(ultimo,"muted")+"</tr>")
    st.markdown(_render_compact_table(rows,["Produto","Situação","Saldo registrado","Saldo FIFO","Custo un. FIFO","Valor FIFO","Lote mais antigo (dias)","Última venda"]),unsafe_allow_html=True)
    st.download_button("Exportar inventário filtrado",data=csv_loja(view),file_name="kelvin_inventario.csv",mime="text/csv",key="baixar_inventario")
    ui_caption("O saldo que consta nos registros é uma referência de conferência e não substitui a contagem física. O FIFO continua usando a regra de custo do sistema.")


# --------------------------------------------------
# NAVEGAÇÃO (no lugar de st.tabs, pra permitir ir pra Pesquisa via 🔍)
# --------------------------------------------------
if "nav_tab" not in st.session_state:
    st.session_state.nav_tab = "📊 Dashboard"
if "produto_pesquisa" not in st.session_state:
    st.session_state.produto_pesquisa = None

# Se veio de um link da 🔍, abre a página normal de pesquisa e guarda de onde veio
if "voltar_para_tab" not in st.session_state:
    st.session_state.voltar_para_tab = "📊 Dashboard"

try:
    qp = st.query_params
    qp_prod = qp.get("produto", None)
    qp_origem = qp.get("origem", None)
    if isinstance(qp_prod, list):
        qp_prod = qp_prod[0] if qp_prod else None
    if isinstance(qp_origem, list):
        qp_origem = qp_origem[0] if qp_origem else None
    if qp_prod:
        st.session_state.produto_pesquisa = str(qp_prod)
        st.session_state.busca_produto_digitada = str(qp_prod)
        st.session_state.voltar_para_tab = str(qp_origem) if qp_origem else st.session_state.get("nav_tab", "📊 Dashboard")
        st.session_state["consulta_veio_de_link"] = st.session_state.voltar_para_tab != "🔎 Pesquisa de produto"
        st.session_state["_nav_pending"] = "🔎 Pesquisa de produto"
        try:
            st.query_params.clear()
        except Exception:
            pass
except Exception:
    pass


# aplica navegação pendente (evita erro de setar session_state do rádio após o widget existir)
if "_nav_pending" in st.session_state:
    st.session_state.nav_tab = st.session_state["_nav_pending"]
    del st.session_state["_nav_pending"]

NAV_OPTS = ["📊 Dashboard", "📦 Inventário", "🧾 Compras", "🔎 Pesquisa de produto", "💵 Fiados / Não faturados", "🧠 IA de reposição", "⚠️ Alertas"]
NAV_LABELS = {"📊 Dashboard":"Visão geral", "📦 Inventário":"Inventário", "🧾 Compras":"Compras", "🔎 Pesquisa de produto":"Consultar", "💵 Fiados / Não faturados":"A receber", "🧠 IA de reposição":"Reposição", "⚠️ Alertas":"Alertas"}
if st.session_state.nav_tab not in NAV_OPTS:
    st.session_state.nav_tab = "📊 Dashboard"

nav_index = NAV_OPTS.index(st.session_state.nav_tab)

st.radio(
    "Navegação",
    options=NAV_OPTS,
    format_func=lambda n: NAV_LABELS.get(n,n),
    index=nav_index,
    key="nav_tab",
    horizontal=True,
    label_visibility="collapsed",
)

nav = st.session_state.nav_tab

# --------------------------------------------------
# TELAS
# --------------------------------------------------
if nav == "📊 Dashboard":

    st.markdown(
        """
<div class="section-title">Visão geral do período selecionado</div>
<div class="section-sub">Resumo financeiro real, já considerando custo FIFO.</div>
""",
        unsafe_allow_html=True,
    )

    meses = ["Todos"]
    meses_disp = sorted(df_fifo["MES_ANO"].dropna().unique().tolist(), reverse=True)
    meses += meses_disp

    mes_atual = pd.Timestamp.now().strftime("%Y-%m")
    idx_padrao = meses.index(mes_atual) if mes_atual in meses else 0

    mes_selecionado = st.selectbox("Período de análise", meses, index=idx_padrao, format_func=lambda x: "Todo o histórico" if x == "Todos" else f"{x[5:7]}/{x[:4]}", key="dashboard_periodo")

    if mes_selecionado == "Todos":
        df_fifo_filt = df_fifo.copy()
    else:
        df_fifo_filt = df_fifo[df_fifo["MES_ANO"] == mes_selecionado].copy()

    # Faturamento real: considera somente vendas com STATUS = FATURADO.
    # O valor a receber fica geral, sem filtro de mês, somando tudo que NÃO está faturado.
    status_filtro_periodo = df_fifo_filt.get("STATUS", "").astype(str).str.strip().str.upper()
    df_fifo_faturado_filt = df_fifo_filt[status_filtro_periodo == "FATURADO"].copy()

    status_geral = df_fifo.get("STATUS", "").astype(str).str.strip().str.upper()
    df_receber_geral = normalize_sales_like(df_fifo.loc[status_geral != "FATURADO"].copy())
    valor_a_receber_nao_faturado = df_receber_geral.apply(calcular_saldo_a_receber, axis=1).sum() if not df_receber_geral.empty else 0.0

    qtd_total = df_fifo_faturado_filt["QTD"].sum()
    total_vendido = df_fifo_faturado_filt["VALOR_TOTAL"].sum()
    total_custo = df_fifo_faturado_filt["CUSTO_TOTAL"].sum()
    total_lucro = df_fifo_faturado_filt["LUCRO"].sum()
    ticket_medio = total_vendido / qtd_total if qtd_total else 0.0
    num_vendas = len(df_fifo_faturado_filt)

    # Indicadores de não faturados
    lucro_previsto = df_receber_geral.apply(calcular_lucro_a_receber, axis=1).sum() if not df_receber_geral.empty else 0.0
    custo_preso = df_receber_geral.apply(calcular_custo_proporcional_a_receber, axis=1).sum() if not df_receber_geral.empty else 0.0
    qtd_nao_faturadas = len(df_receber_geral)
    clientes_devendo = df_receber_geral["CLIENTE"].astype(str).nunique() if (not df_receber_geral.empty and "CLIENTE" in df_receber_geral.columns) else 0

    st.markdown('<div class="section-title">Resultado do período</div>',unsafe_allow_html=True)
    comparacao = comparar_periodo_faturado(df_fifo,mes_selecionado)
    rotulo_cmp = comparacao["rotulo"] if comparacao is not None else ""
    delta_rec = comparacao["faturamento"] if comparacao else None
    delta_lucro = comparacao["lucro"] if comparacao else None
    margem_bruta = total_lucro / total_vendido * 100 if total_vendido > 0 else np.nan
    render_kpis([
        ("Faturamento",format_reais(total_vendido),f"{num_vendas} lançamentos faturados" + (f" · {rotulo_cmp}" if delta_rec else ""),"primary",delta_rec),
        ("Lucro bruto FIFO",format_reais(total_lucro),"Receita − custo dos produtos" + (f" · {rotulo_cmp}" if delta_lucro else ""),"",delta_lucro),
        ("Margem bruta",numero_br(margem_bruta,1)+"%" if pd.notna(margem_bruta) else "—","Lucro bruto ÷ faturamento",""),
        ("Custo dos produtos",format_reais(total_custo),"Custo FIFO do que foi faturado","warm"),
    ])
    st.markdown('<div class="section-title">Valores a receber — todo o histórico</div>',unsafe_allow_html=True)
    render_kpis([
        ("Saldo em aberto",format_reais(valor_a_receber_nao_faturado),f"{qtd_nao_faturadas} lançamentos não faturados","warm"),
        ("Lucro a receber",format_reais(lucro_previsto),"Estimativa proporcional ao saldo em aberto",""),
        ("Custo ainda preso",format_reais(custo_preso),"Custo proporcional a receber",""),
    ])

    # A análise completa dos fiados fica na aba própria "💵 Fiados / Não faturados".

    # Valor de estoque total (FIFO) e compras no período
    if not df_estoque.empty and "VALOR_ESTOQUE" in df_estoque.columns:
        valor_estoque_total = df_estoque["VALOR_ESTOQUE"].sum()
    else:
        valor_estoque_total = 0.0

    dfc = df_compras.copy()
    dfc.columns = [c.strip().upper() for c in dfc.columns]

    if "DATA" in dfc.columns:
        dfc["DATA"] = pd.to_datetime(dfc["DATA"], errors="coerce", dayfirst=True)
        dfc["MES_ANO"] = dfc["DATA"].dt.strftime("%Y-%m")
    if "STATUS" in dfc.columns:
        dfc = dfc[dfc["STATUS"].astype(str).str.upper() == "ENTREGUE"].copy()

    if "QUANTIDADE" in dfc.columns:
        dfc["QUANTIDADE"] = dfc["QUANTIDADE"].apply(parse_money).astype(float)
    if "CUSTO UNITÁRIO" in dfc.columns:
        dfc["CUSTO UNITÁRIO"] = dfc["CUSTO UNITÁRIO"].apply(parse_money).astype(float)

    dfc["CUSTO_TOTAL"] = dfc.get("QUANTIDADE", 0) * dfc.get("CUSTO UNITÁRIO", 0)

    if mes_selecionado == "Todos":
        total_compras_periodo = dfc["CUSTO_TOTAL"].sum()
    else:
        total_compras_periodo = dfc.loc[dfc["MES_ANO"] == mes_selecionado, "CUSTO_TOTAL"].sum()

    # Resultado Líquido de Caixa: dinheiro faturado que efetivamente permaneceu
    # após descontar as compras ENTREGUES no período selecionado.
    resultado_liquido_caixa = total_vendido - total_compras_periodo

    st.markdown(
        """
<div class="section-title">Operação</div>
<div class="section-sub">Estoque, compras, caixa e ritmo médio das vendas faturadas.</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="kpi-row">
  <div class="kpi-card">
    <div class="kpi-label">Saldo após compras</div>
    <div class="kpi-value">{format_reais(resultado_liquido_caixa)}</div>
    <div class="kpi-pill">Faturamento − compras entregues (sem outras despesas)</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Estoque a custo</div>
    <div class="kpi-value">{format_reais(valor_estoque_total)}</div>
    <div class="kpi-pill">Valor FIFO atual</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Compras entregues</div>
    <div class="kpi-value">{format_reais(total_compras_periodo)}</div>
    <div class="kpi-pill">No período selecionado</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Venda média por unidade</div>
    <div class="kpi-value">{format_reais(ticket_medio)}</div>
    <div class="kpi-pill">Faturamento ÷ quantidade vendida</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    
    # --------------------------------------------------
    # GRÁFICOS – RESULTADO + REPOSIÇÃO (mês atual e 2 anteriores)
    # --------------------------------------------------
    st.markdown('<div class="section-title">Evolução de vendas e lucro</div><div class="section-sub">O histórico termina no período selecionado ou no último mês registrado.</div>',unsafe_allow_html=True)
    janela_meses = st.selectbox("Histórico dos gráficos", [3,6,12], index=1, format_func=lambda n:f"{n} meses", key="dashboard_janela")

    df_mes = df_fifo.dropna(subset=["MES_ANO"]).copy()
    if "STATUS" in df_mes.columns:
        df_mes = df_mes[df_mes["STATUS"].astype(str).str.strip().str.upper() == "FATURADO"].copy()

    if df_mes.empty:
        ui_info("Sem dados suficientes para montar o gráfico mensal.")
    else:
        resumo_vendas = (
            df_mes.groupby("MES_ANO", as_index=False)[["VALOR_TOTAL", "LUCRO", "QTD"]]
            .sum()
            .sort_values("MES_ANO")
        )

        # Compras ENTREGUES + custo médio ponderado por produto.
        # Esse custo médio serve como referência de quanto custaria repor o que foi vendido.
        dfc_graf = df_compras.copy()
        dfc_graf.columns = [str(c).strip().upper() for c in dfc_graf.columns]
        if "STATUS" in dfc_graf.columns:
            dfc_graf = dfc_graf[dfc_graf["STATUS"].astype(str).str.strip().str.upper() == "ENTREGUE"].copy()
        if "DATA" in dfc_graf.columns:
            dfc_graf["DATA"] = pd.to_datetime(dfc_graf["DATA"], errors="coerce", dayfirst=True)
            dfc_graf["MES_ANO"] = dfc_graf["DATA"].dt.strftime("%Y-%m")
        if "QUANTIDADE" in dfc_graf.columns:
            dfc_graf["QUANTIDADE"] = dfc_graf["QUANTIDADE"].apply(parse_money).astype(float)
        else:
            dfc_graf["QUANTIDADE"] = 0.0
        if "CUSTO UNITÁRIO" in dfc_graf.columns:
            dfc_graf["CUSTO UNITÁRIO"] = dfc_graf["CUSTO UNITÁRIO"].apply(parse_money).astype(float)
        else:
            dfc_graf["CUSTO UNITÁRIO"] = 0.0
        dfc_graf["CUSTO_TOTAL"] = dfc_graf["QUANTIDADE"] * dfc_graf["CUSTO UNITÁRIO"]

        compras_validas = dfc_graf[
            (dfc_graf["QUANTIDADE"] > 0)
            & (dfc_graf["CUSTO UNITÁRIO"] >= 0)
            & (dfc_graf["CUSTO UNITÁRIO"] <= CUSTO_MAX_PLAUSIVEL)
        ].copy()

        if compras_validas.empty:
            custo_medio_produto = pd.DataFrame(columns=["PRODUTO", "CUSTO_MEDIO_COMPRA"])
            resumo_compras = pd.DataFrame(columns=["MES_ANO", "COMPRAS"])
        else:
            custo_medio_produto = (
                compras_validas.groupby("PRODUTO", as_index=False)
                .agg(QTD_COMPRADA=("QUANTIDADE", "sum"), VALOR_COMPRADO=("CUSTO_TOTAL", "sum"))
            )
            custo_medio_produto["CUSTO_MEDIO_COMPRA"] = (
                custo_medio_produto["VALOR_COMPRADO"]
                / custo_medio_produto["QTD_COMPRADA"].replace(0, pd.NA)
            ).fillna(0.0)

            resumo_compras = (
                compras_validas.groupby("MES_ANO", as_index=False)["CUSTO_TOTAL"]
                .sum()
                .rename(columns={"CUSTO_TOTAL": "COMPRAS"})
            )

        # Reposição de referência: quantidade faturada vendida × custo médio de compra do produto.
        vendas_reposicao = df_mes[["MES_ANO", "PRODUTO", "QTD"]].copy()
        vendas_reposicao = vendas_reposicao.merge(
            custo_medio_produto[["PRODUTO", "CUSTO_MEDIO_COMPRA"]],
            on="PRODUTO",
            how="left",
        )
        vendas_reposicao["CUSTO_MEDIO_COMPRA"] = vendas_reposicao["CUSTO_MEDIO_COMPRA"].fillna(0.0)
        vendas_reposicao["REPOSICAO_REFERENCIA"] = vendas_reposicao["QTD"] * vendas_reposicao["CUSTO_MEDIO_COMPRA"]
        resumo_reposicao = (
            vendas_reposicao.groupby("MES_ANO", as_index=False)["REPOSICAO_REFERENCIA"].sum()
        )

        resumo_mes = (
            resumo_vendas
            .merge(resumo_compras,on="MES_ANO",how="outer")
            .merge(resumo_reposicao,on="MES_ANO",how="outer")
        )
        mes_final = mes_selecionado if mes_selecionado != "Todos" else resumo_mes["MES_ANO"].dropna().max()
        calendario = pd.period_range(end=pd.Period(mes_final,freq="M"),periods=int(janela_meses),freq="M").astype(str)
        resumo_mes = resumo_mes.set_index("MES_ANO").reindex(calendario).rename_axis("MES_ANO").reset_index()
        for col in ["VALOR_TOTAL","LUCRO","QTD","COMPRAS","REPOSICAO_REFERENCIA"]:
            resumo_mes[col] = pd.to_numeric(resumo_mes[col],errors="coerce").fillna(0.0)

        _month_map = {
            1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
            7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
        }
        resumo_mes["_MES_DT"] = pd.to_datetime(resumo_mes["MES_ANO"] + "-01", errors="coerce")
        resumo_mes["MES_LABEL"] = resumo_mes["_MES_DT"].apply(
            lambda d: f"{_month_map.get(int(d.month), '')}/{int(d.year)}" if pd.notna(d) else ""
        )
        ordem_x = resumo_mes["MES_LABEL"].tolist()

        # Gráfico principal: só resultado financeiro.
        plot_resultado = resumo_mes.melt(
            id_vars=["MES_ANO", "MES_LABEL"],
            value_vars=["VALOR_TOTAL", "LUCRO"],
            var_name="MÉTRICA",
            value_name="VALOR",
        )
        plot_resultado["MÉTRICA"] = plot_resultado["MÉTRICA"].map(
            {"VALOR_TOTAL": "Faturamento", "LUCRO": "Lucro (FIFO)"}
        )
        plot_resultado["VALOR_FMT"] = plot_resultado["VALOR"].map(format_reais)

        fig = px.bar(
            plot_resultado,
            x="MES_LABEL",
            y="VALOR",
            color="MÉTRICA",
            barmode="group",
            text="VALOR_FMT",
            labels={"MES_LABEL": "Mês", "VALOR": "Valor (R$)"},
            category_orders={"MES_LABEL": ordem_x},
            color_discrete_map={"Faturamento": "#3468A9", "Lucro (FIFO)": "#147F70"},
        )
        fig.update_traces(textposition="inside", texttemplate="<b>%{text}</b>", insidetextanchor="middle", textfont_size=12, textfont_color="#FFFFFF")
        fig.update_layout(
            height=365, yaxis_title="R$", xaxis_title="", bargap=0.24, bargroupgap=0.10,
            uniformtext_minsize=9, uniformtext_mode="hide", template="plotly_dark", plot_bgcolor="#141D2B", paper_bgcolor="#141D2B",
            font=dict(family="system-ui, -apple-system, 'Segoe UI', sans-serif", color="#F4F7FC"),
            legend_title_text="", legend=dict(orientation="h", y=1.02, x=0, font=dict(size=11, color="#F4F7FC")), margin=dict(l=10, r=8, t=45, b=30), hoverlabel=dict(bgcolor="#223249",font_color="#F4F7FC",bordercolor="#526985"),
        )
        fig.update_xaxes(showgrid=False, tickfont=dict(color="#D5DEEC",size=11), automargin=True)
        fig.update_yaxes(showgrid=True, gridcolor="#344359", zeroline=False, tickfont=dict(color="#D5DEEC",size=11), automargin=True)
        st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False, "responsive": True})

        # Segundo gráfico: disciplina de compras/reposição. Separado para não confundir com lucro.
        st.markdown(
            """
<div class="section-title">🛒 Compras x reposição necessária</div>
<div class="section-sub">Compara o que você comprou com o custo médio estimado para repor exatamente o que vendeu. Idealmente, compras acompanham essa referência ao longo do tempo — podendo ficar acima ou abaixo em meses específicos.</div>
""",
            unsafe_allow_html=True,
        )

        plot_reposicao = resumo_mes.melt(
            id_vars=["MES_ANO", "MES_LABEL"],
            value_vars=["COMPRAS", "REPOSICAO_REFERENCIA"],
            var_name="MÉTRICA",
            value_name="VALOR",
        )
        plot_reposicao["MÉTRICA"] = plot_reposicao["MÉTRICA"].map(
            {"COMPRAS": "Compras realizadas", "REPOSICAO_REFERENCIA": "Reposição de referência"}
        )
        plot_reposicao["VALOR_FMT"] = plot_reposicao["VALOR"].map(format_reais)

        fig_rep = px.bar(
            plot_reposicao,
            x="MES_LABEL",
            y="VALOR",
            color="MÉTRICA",
            barmode="group",
            text="VALOR_FMT",
            labels={"MES_LABEL": "Mês", "VALOR": "Valor (R$)"},
            category_orders={"MES_LABEL": ordem_x},
            color_discrete_map={"Compras realizadas": "#9C5B38", "Reposição de referência": "#3468A9"},
        )
        fig_rep.update_traces(textposition="inside", texttemplate="<b>%{text}</b>", insidetextanchor="middle", textfont_size=12, textfont_color="#FFFFFF")
        fig_rep.update_layout(
            height=350, yaxis_title="R$", xaxis_title="", bargap=0.24, bargroupgap=0.10,
            uniformtext_minsize=9, uniformtext_mode="hide", template="plotly_dark", plot_bgcolor="#141D2B", paper_bgcolor="#141D2B",
            font=dict(family="system-ui, -apple-system, 'Segoe UI', sans-serif", color="#F4F7FC"),
            legend_title_text="", legend=dict(orientation="h", y=1.02, x=0, font=dict(size=11, color="#F4F7FC")), margin=dict(l=10, r=8, t=45, b=30), hoverlabel=dict(bgcolor="#223249",font_color="#F4F7FC",bordercolor="#526985"),
        )
        fig_rep.update_xaxes(showgrid=False, tickfont=dict(color="#D5DEEC",size=11), automargin=True)
        fig_rep.update_yaxes(showgrid=True, gridcolor="#344359", zeroline=False, tickfont=dict(color="#D5DEEC",size=11), automargin=True)
        st.plotly_chart(fig_rep, use_container_width=True, theme=None, config={"displayModeBar": False, "responsive": True})

        # Leitura rápida do mês mais recente exibido.
        if not resumo_mes.empty:
            ult = resumo_mes.iloc[-1]
            compras_ult = float(ult.get("COMPRAS", 0) or 0)
            repos_ult = float(ult.get("REPOSICAO_REFERENCIA", 0) or 0)
            diferenca_ult = compras_ult - repos_ult
            if repos_ult > 0:
                cobertura_pct = (compras_ult / repos_ult) * 100
                leitura = "acima" if diferenca_ult > 0 else "abaixo" if diferenca_ult < 0 else "em linha"
                ui_caption(
                    f"No último mês exibido, você comprou {format_reais(compras_ult)} para uma reposição de referência de "
                    f"{format_reais(repos_ult)} — {leitura} em {format_reais(abs(diferenca_ult))} "
                    f"({cobertura_pct:.0f}% da referência)."
                )


    st.markdown("---")

    # Top produtos mais vendidos
    st.markdown(
        """
<div class="section-title">🥇 Produtos mais vendidos</div>
<div class="section-sub">Top 6 produtos por quantidade vendida, com custo FIFO, preço médio de venda e estoque atual.</div>
""",
        unsafe_allow_html=True,
    )

    if df_fifo_filt.empty:
        ui_info("Nenhuma venda no período selecionado para montar o ranking de produtos.")
    else:
        # Rankings usam somente vendas FATURADAS
        base_rankings = df_fifo_faturado_filt.copy()

        top_prod = (
            base_rankings.groupby("PRODUTO", as_index=False)
            .agg(
                QTD_VENDIDA=("QTD", "sum"),
                RECEITA=("VALOR_TOTAL", "sum"),
                CUSTO=("CUSTO_TOTAL", "sum"),
                LUCRO=("LUCRO", "sum"),
            )
        )

        if not df_estoque.empty:
            top_prod = top_prod.merge(
                df_estoque[["PRODUTO", "SALDO_QTD"]],
                on="PRODUTO",
                how="left",
            )
        else:
            top_prod["SALDO_QTD"] = 0

        top_prod["SALDO_QTD"] = top_prod["SALDO_QTD"].fillna(0)
        top_prod["CUSTO_MEDIO_FIFO"] = top_prod["CUSTO"] / top_prod["QTD_VENDIDA"].replace(0, pd.NA)
        top_prod["PRECO_MEDIO_VENDA"] = top_prod["RECEITA"] / top_prod["QTD_VENDIDA"].replace(0, pd.NA)

        top_view = top_prod.sort_values("QTD_VENDIDA", ascending=False).head(6).copy()


        top_view["CUSTO_MEDIO_FIFO_FMT"] = top_view["CUSTO_MEDIO_FIFO"].map(format_reais)
        top_view["PRECO_MEDIO_VENDA_FMT"] = top_view["PRECO_MEDIO_VENDA"].map(format_reais)
        top_view["LUCRO_FMT"] = top_view["LUCRO"].map(format_reais)
        top_view["RECEITA_FMT"] = top_view["RECEITA"].map(format_reais)

        tabela_top = top_view[
            [
                "PRODUTO",
                "QTD_VENDIDA",
                "SALDO_QTD",
                "CUSTO_MEDIO_FIFO_FMT",
                "PRECO_MEDIO_VENDA_FMT",
                "RECEITA_FMT",
                "LUCRO_FMT",
            ]
        ].rename(
            columns={
                "PRODUTO": "Produto",
                "QTD_VENDIDA": "Qtd vendida",
                "SALDO_QTD": "Estoque atual",
                "CUSTO_MEDIO_FIFO_FMT": "Custo médio FIFO (unid.)",
                "PRECO_MEDIO_VENDA_FMT": "Preço médio venda (unid.)",
                "RECEITA_FMT": "Receita total",
                "LUCRO_FMT": "Lucro total (FIFO)",
            }
        )
        # --- Tabela compacta (🔍 abre na Pesquisa) ---
        headers = ["Produto", "Qtd", "Estoque", "Custo FIFO", "Preço médio", "Receita", "Lucro"]
        rows = []
        for _, r in tabela_top.iterrows():
            prod = _safe(r.get("Produto", ""))
            link = f"?produto={quote(prod)}"
            prod_html = produto_cell_html(prod, before_lens=True)
            rows.append(
                "<tr>"
                + _td(prod_html)
                + _td(_safe(int(r.get("Qtd vendida", 0))))
                + _td(_safe(int(r.get("Estoque atual", 0))))
                + _td(_safe(r.get("Custo médio FIFO (unid.)", "")))
                + _td(_safe(r.get("Preço médio venda (unid.)", "")))
                + _td(_safe(r.get("Receita total", "")))
                + _td(_safe(r.get("Lucro total (FIFO)", "")))
                + "</tr>"
            )

        st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)


        # Top produtos com maior lucro total
        st.markdown(
            """
<div class="section-title">💰 Top produtos com maior lucro</div>
<div class="section-sub">Top 6 por lucro total real do produto no período. Aqui a quantidade já entra na conta: se vendeu mais unidades e somou mais lucro, ele sobe no ranking.</div>
""",
            unsafe_allow_html=True,
        )

        # Usa top_prod, que já foi montado a partir de df_fifo_filt (ou seja, respeita o mês selecionado)
        lucro_view = top_prod.sort_values(["LUCRO", "QTD_VENDIDA", "RECEITA"], ascending=[False, False, False]).head(6).copy()
        lucro_view["LUCRO_POR_UNID"] = lucro_view["LUCRO"] / lucro_view["QTD_VENDIDA"].replace(0, pd.NA)

        lucro_view["CUSTO_MEDIO_FIFO_FMT"] = lucro_view["CUSTO_MEDIO_FIFO"].map(format_reais)
        lucro_view["PRECO_MEDIO_VENDA_FMT"] = lucro_view["PRECO_MEDIO_VENDA"].map(format_reais)
        lucro_view["LUCRO_FMT"] = lucro_view["LUCRO"].map(format_reais)
        lucro_view["RECEITA_FMT"] = lucro_view["RECEITA"].map(format_reais)
        lucro_view["LUCRO_POR_UNID_FMT"] = lucro_view["LUCRO_POR_UNID"].fillna(0).map(format_reais)

        tabela_lucro = lucro_view[
            [
                "PRODUTO",
                "QTD_VENDIDA",
                "SALDO_QTD",
                "LUCRO_POR_UNID_FMT",
                "RECEITA_FMT",
                "LUCRO_FMT",
            ]
        ].rename(
            columns={
                "PRODUTO": "Produto",
                "QTD_VENDIDA": "Qtd vendida",
                "SALDO_QTD": "Estoque atual",
                "LUCRO_POR_UNID_FMT": "Lucro por unid.",
                "RECEITA_FMT": "Receita total",
                "LUCRO_FMT": "Lucro total (FIFO)",
            }
        )

        headers_lucro = ["Produto", "Qtd", "Estoque", "Lucro/unid.", "Receita", "Lucro total"]
        rows_lucro = []
        for _, r in tabela_lucro.iterrows():
            prod = _safe(r.get("Produto", ""))
            link = f"?produto={quote(prod)}"
            prod_html = produto_cell_html(prod, before_lens=True)
            rows_lucro.append(
                "<tr>"
                + _td(prod_html)
                + _td(_safe(int(r.get("Qtd vendida", 0))))
                + _td(_safe(int(r.get("Estoque atual", 0))))
                + _td(_safe(r.get("Lucro por unid.", "")))
                + _td(_safe(r.get("Receita total", "")))
                + _td(_safe(r.get("Lucro total (FIFO)", "")))
                + "</tr>"
            )

        st.markdown(_render_compact_table(rows_lucro, headers_lucro), unsafe_allow_html=True)

    st.markdown("---")

    # Vendas detalhadas + explicação FIFO
    st.markdown(
        """
<div class="section-title">🧾 Vendas detalhadas (com custo FIFO)</div>
<div class="section-sub">Cada linha já traz o custo correto de acordo com o giro do estoque — e agora com o estoque atual do item.</div>
""",
        unsafe_allow_html=True,
    )

    df_fifo_view = df_fifo_filt.copy()
    if not df_fifo_view.empty:
        # Calcula o giro parado no histórico completo e só depois aplica o filtro visual.
        # Assim, uma venda de abril ainda consegue olhar a venda anterior de novembro.
        df_sales_full = normalize_sales_like(df_fifo).copy()
        df_sales_full = ensure_datetime_series(df_sales_full, 'DATA')
        df_sales_full = enriquecer_vendas_com_giro_parado(df_sales_full, df_compras)

        # Lista compacta de vendas (🔍 abre o produto na Pesquisa)
        df_sales = normalize_sales_like(df_fifo_view).copy()

        # adiciona estoque atual por produto (se não der, segue com 0)
        try:
            df_sales = add_estoque_atual(df_sales, col_produto='PRODUTO', nome_col='ESTOQUE_ATUAL')
        except Exception:
            df_sales['ESTOQUE_ATUAL'] = 0

        # DATA -> datetime antes de qualquer .dt
        df_sales = ensure_datetime_series(df_sales, 'DATA')

        # O índice identifica uma venda individual. Evita multiplicar linhas
        # quando o mesmo cliente compra o mesmo produto no mesmo dia e valor.
        _cols_giro = [c for c in ['DIAS_PARADO_ANTES_VENDA', 'EMOJI_GIRO_PARADO', 'GIRO_PARADO_LABEL'] if c in df_sales_full.columns]
        if _cols_giro and df_sales_full.index.is_unique:
            df_sales = df_sales.join(df_sales_full[_cols_giro], how="left")
        else:
            df_sales = enriquecer_vendas_com_giro_parado(df_sales, df_compras)

        for _col in ['DIAS_PARADO_ANTES_VENDA', 'EMOJI_GIRO_PARADO', 'GIRO_PARADO_LABEL']:
            if _col not in df_sales.columns:
                df_sales[_col] = pd.NA if _col == 'DIAS_PARADO_ANTES_VENDA' else ''

        df_sales['DATA_FMT'] = df_sales['DATA'].dt.strftime('%d/%m/%Y').fillna('')

        # numéricos
        df_sales['QTD_NUM'] = df_sales['QTD'].apply(parse_money).astype(float)
        df_sales['QTD_INT'] = df_sales['QTD_NUM'].apply(lambda x: int(round(float(x))) if pd.notna(x) else 0)

        # normaliza ESTOQUE_ATUAL (garante Series)
        if 'ESTOQUE_ATUAL' in df_sales.columns:
            _est = df_sales['ESTOQUE_ATUAL']
        else:
            _est = pd.Series(0, index=df_sales.index)
        df_sales['ESTOQUE_ATUAL'] = _est.apply(lambda x: int(round(float(x))) if pd.notna(x) else 0)

        df_sales['VALOR_TOTAL'] = df_sales['VALOR_TOTAL'].apply(parse_money).astype(float)
        df_sales['LUCRO'] = df_sales['LUCRO'].apply(parse_money).astype(float)

        # custo total e custo unitário FIFO (blindado)
        if 'CUSTO_TOTAL' in df_sales.columns:
            df_sales['CUSTO_TOTAL'] = df_sales['CUSTO_TOTAL'].apply(parse_money).astype(float)
        else:
            df_sales['CUSTO_TOTAL'] = 0.0

        df_sales['CUSTO_UNIT_FIFO'] = df_sales['CUSTO_TOTAL'] / df_sales['QTD_NUM'].replace(0, pd.NA)
        df_sales['CUSTO_UNIT_FIFO'] = df_sales['CUSTO_UNIT_FIFO'].fillna(0.0)

        df_sales['VALOR_FMT'] = df_sales['VALOR_TOTAL'].map(format_reais)
        df_sales['LUCRO_FMT'] = df_sales['LUCRO'].map(format_reais)
        df_sales['CUSTO_UNIT_FIFO_FMT'] = df_sales['CUSTO_UNIT_FIFO'].map(format_reais)

        a,b,c = st.columns([2.4,1.5,1])
        with a:
            busca_venda = st.text_input("Buscar produto ou cliente",placeholder="Digite para filtrar as vendas",key="vendas_busca")
        with b:
            status_venda = st.selectbox("Status da venda",["Todos"]+sorted(df_sales["STATUS"].dropna().astype(str).unique().tolist()),key="vendas_status")
        with c:
            limite_vendas = st.selectbox("Linhas na tabela",[25,50,100,220],index=1,key="vendas_limite")
        if busca_venda.strip():
            termo = normalize_name(busca_venda)
            df_sales = df_sales.loc[
                df_sales["PRODUTO"].map(lambda x:termo in normalize_name(x))
                | df_sales["CLIENTE"].map(lambda x:termo in normalize_name(x if pd.notna(x) else ""))
            ]
        if status_venda != "Todos":
            df_sales = df_sales.loc[df_sales["STATUS"].astype(str).eq(status_venda)]
        df_sales = df_sales.sort_values("DATA", ascending=False)
        export_cols = [c for c in ["DATA","PRODUTO","CLIENTE","STATUS","QTD","ESTOQUE_ATUAL","CUSTO_TOTAL","VALOR_TOTAL","LUCRO","RESTANTE"] if c in df_sales.columns]
        st.download_button("Exportar vendas filtradas",data=csv_loja(df_sales[export_cols]),file_name="kelvin_vendas.csv",mime="text/csv",key="baixar_vendas")
        ui_caption(f"{len(df_sales)} vendas encontradas. A tabela exibe até {limite_vendas}; o CSV contém todas as filtradas.")
        df_sales = df_sales.head(limite_vendas)

        st.markdown(
            f"""
<div class="hint-row">
  <span class="hint-chip">🎉 Venda que destravou item parado por 90+ dias {_hint_icon('Quando um produto volta a vender depois de pelo menos 90 dias sem giro, ele ganha emoji de festa na lista.')}</span>
  <span class="hint-chip">🎉🎊 180+ dias {_hint_icon('Se estava parado há mais de 6 meses, o destaque sobe um nível.')}</span>
  <span class="hint-chip">🎉🎂🎊 270+ dias {_hint_icon('Se passou de 9 meses sem vender, eu marquei ainda mais forte para gritar: saiu do túmulo.')}</span>
</div>
""",
            unsafe_allow_html=True,
        )

        headers = ['Data', 'Produto', 'Cliente', 'Status', 'Qtd', 'Estoque', 'Custo un. (FIFO)', 'Valor', 'Lucro']
        rows = []
        for i, r in df_sales.iterrows():
            prod = _safe(r.get('PRODUTO', ''))
            emoji_giro = _safe(r.get('EMOJI_GIRO_PARADO', ''))
            giro_label = _safe(r.get('GIRO_PARADO_LABEL', ''))
            dias_parado = r.get('DIAS_PARADO_ANTES_VENDA', pd.NA)
            data_html = _safe(r.get('DATA_FMT', ''))
            if emoji_giro:
                title_data = giro_label or 'venda de item que ficou muito tempo parado'
                if pd.notna(dias_parado):
                    data_html = f"<span title='{_attr_safe(title_data)}'>{data_html} {emoji_giro}</span>"
                else:
                    data_html = f"<span title='{_attr_safe(title_data)}'>{data_html} {emoji_giro}</span>"

            prod_base_html = produto_cell_html(prod, before_lens=True)
            if emoji_giro:
                prod_html = f"<div title='{_attr_safe(giro_label)}'>{prod_base_html}<div class='muted' style='font-size:11px;margin-top:4px;'>{emoji_giro} {_safe(giro_label)}</div></div>"
            else:
                prod_html = prod_base_html

            rows.append(
                '<tr>'
                + _td(data_html, 'muted')
                + _td(prod_html)
                + _td(_safe(r.get('CLIENTE', '')))
                + _td(_safe(r.get('STATUS', '')), 'muted')
                + _td(_safe(r.get('QTD_INT', 0)))
                + _td(_safe(r.get('ESTOQUE_ATUAL', 0)), 'muted')
                + _td(_safe(r.get('CUSTO_UNIT_FIFO_FMT', '')), 'muted')
                + _td(_safe(r.get('VALOR_FMT', '')))
                + _td(_safe(r.get('LUCRO_FMT', '')))
                + '</tr>'
            )

        st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)

    else:
        ui_info("Nenhuma venda no período selecionado.")


elif nav == "📦 Inventário":
    render_inventario(df_compras, df_vendas, df_estoque, df_lotes_fifo, catalogo)


elif nav == "💵 Fiados / Não faturados":
    st.markdown(
        """
<div class="section-title">💵 Fiados</div>
<div class="section-sub">Controle direto do que falta receber: saldo, custo, lucro e atraso por cliente.</div>
""",
        unsafe_allow_html=True,
    )

    DIAS_PARA_CONSIDERAR_ATRASO = st.number_input("Prazo de referência (dias)",min_value=1,max_value=365,value=30,step=1,key="fiados_prazo")
    ui_caption("A referência conta dias desde a venda; não representa vencimento contratual, pois a planilha não contém datas de vencimento.")

    df_receber = normalize_sales_like(df_fifo).copy()
    df_receber = ensure_datetime_series(df_receber, "DATA")

    for _col in ["QTD", "VALOR_TOTAL", "CUSTO_TOTAL", "LUCRO"]:
        if _col not in df_receber.columns:
            df_receber[_col] = 0
        df_receber[_col] = df_receber[_col].apply(parse_money).astype(float)

    if "STATUS" not in df_receber.columns:
        df_receber["STATUS"] = ""
    if "CLIENTE" not in df_receber.columns:
        df_receber["CLIENTE"] = ""

    df_receber["STATUS_NORM"] = df_receber["STATUS"].astype(str).str.strip().str.upper()
    df_receber = df_receber[df_receber["STATUS_NORM"] != "FATURADO"].copy()

    if df_receber.empty:
        ui_success("✅ Sem fiados no momento. Todas as vendas estão faturadas.")
    else:
        hoje = pd.Timestamp.now().normalize()
        df_receber["DIAS_EM_ABERTO"] = (hoje - df_receber["DATA"].dt.normalize()).dt.days
        df_receber["DIAS_EM_ABERTO"] = df_receber["DIAS_EM_ABERTO"].fillna(0).clip(lower=0).astype(int)
        df_receber["DIAS_ATRASO_REAL"] = (df_receber["DIAS_EM_ABERTO"] - DIAS_PARA_CONSIDERAR_ATRASO).clip(lower=0).astype(int)
        df_receber["CLIENTE_VIEW"] = df_receber["CLIENTE"].fillna("").astype(str).str.strip()
        df_receber.loc[df_receber["CLIENTE_VIEW"].eq(""), "CLIENTE_VIEW"] = "SEM CLIENTE"

        df_receber["SALDO_A_RECEBER"] = df_receber.apply(calcular_saldo_a_receber, axis=1).astype(float)
        df_receber["VALOR_JA_PAGO"] = (df_receber["VALOR_TOTAL"] - df_receber["SALDO_A_RECEBER"]).clip(lower=0)
        df_receber["CUSTO_PROPORCIONAL"] = df_receber.apply(calcular_custo_proporcional_a_receber, axis=1).astype(float)
        df_receber["LUCRO_A_RECEBER"] = df_receber.apply(calcular_lucro_a_receber, axis=1).astype(float)

        total_venda = float(df_receber["VALOR_TOTAL"].sum())
        total_a_receber = float(df_receber["SALDO_A_RECEBER"].sum())
        total_ja_pago = float(df_receber["VALOR_JA_PAGO"].sum())
        total_custo = float(df_receber["CUSTO_TOTAL"].sum())
        custo_saldo = float(df_receber["CUSTO_PROPORCIONAL"].sum())
        lucro_previsto = float(df_receber["LUCRO"].sum())
        lucro_a_receber = float(df_receber["LUCRO_A_RECEBER"].sum())
        margem = (lucro_previsto / total_venda * 100) if total_venda else 0.0
        qtd_fiados = int(len(df_receber))
        dias_mais_antigo = int(df_receber["DIAS_EM_ABERTO"].max()) if qtd_fiados else 0
        vendas_vencidas = int((df_receber["DIAS_ATRASO_REAL"] > 0).sum())
        valor_vencido = float(df_receber.loc[df_receber["DIAS_ATRASO_REAL"] > 0, "SALDO_A_RECEBER"].sum())

        resumo_cliente = (
            df_receber.groupby("CLIENTE_VIEW", as_index=False)
            .agg(
                VENDAS=("VALOR_TOTAL", "count"),
                ITENS=("QTD", "sum"),
                PRECO_VENDA=("VALOR_TOTAL", "sum"),
                JA_PAGO=("VALOR_JA_PAGO", "sum"),
                A_RECEBER=("SALDO_A_RECEBER", "sum"),
                CUSTO_TOTAL=("CUSTO_TOTAL", "sum"),
                CUSTO_SALDO=("CUSTO_PROPORCIONAL", "sum"),
                LUCRO_PREVISTO=("LUCRO", "sum"),
                LUCRO_A_RECEBER=("LUCRO_A_RECEBER", "sum"),
                DIAS_EM_ABERTO=("DIAS_EM_ABERTO", "max"),
                ATRASO_REAL=("DIAS_ATRASO_REAL", "max"),
            )
        )
        resumo_cliente["MARGEM"] = np.where(
            resumo_cliente["PRECO_VENDA"] > 0,
            resumo_cliente["LUCRO_PREVISTO"] / resumo_cliente["PRECO_VENDA"] * 100,
            0,
        )

        maior_devedor = resumo_cliente.sort_values(["A_RECEBER", "DIAS_EM_ABERTO"], ascending=[False, False]).iloc[0]
        clientes_atrasados = resumo_cliente[resumo_cliente["ATRASO_REAL"] > 0].copy()
        if clientes_atrasados.empty:
            cliente_critico_nome = "Nenhum crítico"
            cliente_critico_info = f"Nenhum cliente passou de {DIAS_PARA_CONSIDERAR_ATRASO} dias"
        else:
            cliente_critico = clientes_atrasados.sort_values(["ATRASO_REAL", "PRECO_VENDA"], ascending=[False, False]).iloc[0]
            cliente_critico_nome = str(cliente_critico["CLIENTE_VIEW"])
            cliente_critico_info = f"{int(cliente_critico['ATRASO_REAL'])} dias acima do prazo de referência • {format_reais(float(cliente_critico['A_RECEBER']))} em aberto"

        st.markdown(
            f"""
<div class="kpi-row">
  <div class="kpi-card">
    <div class="kpi-label">Saldo em aberto</div>
    <div class="kpi-value">{format_reais(total_a_receber)}</div>
    <div class="kpi-pill">Já pago: {format_reais(total_ja_pago)}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Custo preso</div>
    <div class="kpi-value">{format_reais(custo_saldo)}</div>
    <div class="kpi-pill">Custo total original: {format_reais(total_custo)}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Lucro ao receber</div>
    <div class="kpi-value">{format_reais(lucro_a_receber)}</div>
    <div class="kpi-pill">Lucro final da venda: {format_reais(lucro_previsto)} • {margem:.1f}%</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Atrasado +{DIAS_PARA_CONSIDERAR_ATRASO} dias</div>
    <div class="kpi-value">{format_reais(valor_vencido)}</div>
    <div class="kpi-pill">{vendas_vencidas} venda(s) • mais antigo: {dias_mais_antigo} dias</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
<div class="kpi-row">
  <div class="kpi-card">
    <div class="kpi-label">Maior valor a receber</div>
    <div class="kpi-value" style="font-size:20px;line-height:1.15;">{_safe(str(maior_devedor['CLIENTE_VIEW']))}</div>
    <div class="kpi-pill">Saldo {format_reais(float(maior_devedor['A_RECEBER']))} • já pagou {format_reais(float(maior_devedor['JA_PAGO']))}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Cliente mais antigo acima do prazo</div>
    <div class="kpi-value" style="font-size:20px;line-height:1.15;">{_safe(cliente_critico_nome)}</div>
    <div class="kpi-pill">{_safe(cliente_critico_info)}</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown("<div class='section-title'>🧮 Somatório por cliente</div>", unsafe_allow_html=True)
        resumo_fmt = resumo_cliente.sort_values(["ATRASO_REAL", "PRECO_VENDA"], ascending=[False, False]).copy()
        resumo_fmt = resumo_fmt.rename(columns={
            "CLIENTE_VIEW": "CLIENTE",
            "PRECO_VENDA": "PREÇO VENDA",
            "JA_PAGO": "JÁ PAGO",
            "A_RECEBER": "A RECEBER",
            "CUSTO_TOTAL": "CUSTO TOTAL",
            "CUSTO_SALDO": "CUSTO DO SALDO",
            "LUCRO_PREVISTO": "LUCRO FINAL",
            "LUCRO_A_RECEBER": "LUCRO DO SALDO",
            "DIAS_EM_ABERTO": "DIAS EM ABERTO",
            "ATRASO_REAL": "DIAS ALÉM DO PRAZO",
        })
        for col in ["PREÇO VENDA", "JÁ PAGO", "A RECEBER", "CUSTO TOTAL", "CUSTO DO SALDO", "LUCRO FINAL", "LUCRO DO SALDO"]:
            resumo_fmt[col] = resumo_fmt[col].map(format_reais)
        resumo_fmt["MARGEM"] = resumo_fmt["MARGEM"].apply(lambda x: f"{float(x):.1f}%")
        resumo_fmt["ITENS"] = resumo_fmt["ITENS"].apply(lambda x: int(round(float(x))) if pd.notna(x) else 0)
        dataframe_dark(
            resumo_fmt[["CLIENTE", "VENDAS", "ITENS", "PREÇO VENDA", "JÁ PAGO", "A RECEBER", "CUSTO TOTAL", "LUCRO FINAL", "DIAS EM ABERTO", "DIAS ALÉM DO PRAZO"]],
            table_key="resumo_clientes",
        )

        st.markdown("<div class='section-title'>Vendas fiadas</div>", unsafe_allow_html=True)
        a,b = st.columns([2,1])
        with a:
            cliente_fiado = st.selectbox("Cliente",["Todos"]+sorted(df_receber["CLIENTE_VIEW"].unique().tolist()),key="fiados_cliente")
        with b:
            apenas_acima = st.checkbox("Somente acima do prazo",value=False,key="fiados_somente_acima")
        df_visual = df_receber.copy()
        if cliente_fiado != "Todos":
            df_visual = df_visual.loc[df_visual["CLIENTE_VIEW"].eq(cliente_fiado)]
        if apenas_acima:
            df_visual = df_visual.loc[df_visual["DIAS_ATRASO_REAL"].gt(0)]
        df_view = df_visual.sort_values(["DIAS_ATRASO_REAL", "DIAS_EM_ABERTO", "SALDO_A_RECEBER"], ascending=[False, False, False]).copy()
        df_view["DATA"] = df_view["DATA"].dt.strftime("%d/%m/%Y").fillna("")
        df_view["PREÇO VENDA"] = df_view["VALOR_TOTAL"].map(format_reais)
        df_view["JÁ PAGO"] = df_view["VALOR_JA_PAGO"].map(format_reais)
        df_view["A RECEBER"] = df_view["SALDO_A_RECEBER"].map(format_reais)
        df_view["CUSTO"] = df_view["CUSTO_TOTAL"].map(format_reais)
        df_view["LUCRO FINAL"] = df_view["LUCRO"].map(format_reais)
        df_view["QTD"] = df_view["QTD"].apply(lambda x: int(round(float(x))) if pd.notna(x) else 0)
        df_view = df_view.rename(columns={"DIAS_EM_ABERTO": "DIAS EM ABERTO", "DIAS_ATRASO_REAL": "DIAS ALÉM DO PRAZO"})
        cols = ["DATA", "CLIENTE", "PRODUTO", "QTD", "PREÇO VENDA", "JÁ PAGO", "A RECEBER", "CUSTO", "LUCRO FINAL", "DIAS EM ABERTO", "DIAS ALÉM DO PRAZO", "STATUS"]
        cols = [c for c in cols if c in df_view.columns]
        dataframe_dark(df_view[cols].head(300), table_key="vendas_fiadas")

        csv_cols = [c for c in ["DATA", "CLIENTE", "PRODUTO", "QTD", "VALOR_TOTAL", "VALOR_JA_PAGO", "SALDO_A_RECEBER", "CUSTO_TOTAL", "LUCRO", "DIAS EM ABERTO", "DIAS ALÉM DO PRAZO", "STATUS", "RESTANTE"] if c in df_view.columns]
        csv = csv_loja(df_view[csv_cols])
        st.download_button(
            "⬇️ Baixar fiados em CSV",
            data=csv,
            file_name="fiados_resumo.csv",
            mime="text/csv",
        )

elif nav == "🔎 Pesquisa de produto":
    st.markdown(
        '<div class="consult-hero"><div class="consult-hero-title">Consultar</div>'
        '<div class="consult-hero-sub">Busque um produto para conferir estoque, custos, vendas e todo o seu histórico.</div></div>',
        unsafe_allow_html=True,
    )
    produtos_estoque = df_estoque["PRODUTO"].tolist() if not df_estoque.empty else []
    produtos_vendas = df_fifo["PRODUTO"].tolist() if not df_fifo.empty else []
    produtos_compras = df_compras["PRODUTO"].dropna().astype(str).tolist()
    todos_produtos = sorted(set(produtos_estoque) | set(produtos_vendas) | set(produtos_compras) | set(catalogo))
    if "busca_produto_digitada" not in st.session_state:
        st.session_state["busca_produto_digitada"] = ""
    busca_produto = st.text_input(
        "Buscar produto",
        placeholder="Digite o nome do produto e pressione Enter",
        key="busca_produto_digitada",
        label_visibility="collapsed",
    )
    if not busca_produto.strip():
        st.session_state.produto_pesquisa = None
        st.session_state["consulta_veio_de_link"] = False
        ui_caption("Ex.: fone, smartwatch, cabo iphone. Você pode pesquisar por qualquer parte do nome. Use aspas para buscar uma frase exata.")
    else:
        encontrados, sugestoes = consultar_catalogo(busca_produto,todos_produtos,estoque_atual_map)
        normal_busca = normalize_name(busca_produto.strip().strip('"'))
        selecionado = None
        # Link de qualquer tabela abre exatamente o item solicitado, inclusive sem estoque.
        anterior = st.session_state.get("produto_pesquisa")
        if anterior in encontrados and normalize_name(anterior)==normal_busca:
            selecionado = anterior
        elif busca_produto.strip().strip('"') in encontrados:
            selecionado = busca_produto.strip().strip('"')
        else:
            correspondencia = [p for p in encontrados if normalize_name(p)==normal_busca]
            if len(correspondencia)==1:
                selecionado = correspondencia[0]
            elif len(encontrados)==1:
                selecionado = encontrados[0]
        if selecionado:
            st.session_state.produto_pesquisa = selecionado
            origem = st.session_state.get("voltar_para_tab","📊 Dashboard")
            if st.session_state.get("consulta_veio_de_link",False) and origem in NAV_OPTS and origem != "🔎 Pesquisa de produto":
                if st.button("← Voltar à tela anterior",key="btn_voltar_pesquisa"):
                    st.session_state["_nav_pending"] = origem
                    st.rerun()
            render_product_details(selecionado,busca_produto,todos_produtos,df_fifo,df_estoque,df_compras,estoque_atual_map)
        elif encontrados:
            st.session_state.produto_pesquisa = None
            render_resultados_consulta(encontrados,df_fifo,df_estoque,df_compras)
        else:
            st.session_state.produto_pesquisa = None
            ui_info("Nenhum produto encontrado com todos os termos digitados. Tente uma palavra mais curta ou outro nome.")
            if sugestoes:
                render_resultados_consulta(sugestoes,df_fifo,df_estoque,df_compras,sugestao=True)


elif nav == "⚠️ Alertas":
    st.markdown(
        """
<div class="section-title">⚠️ Alertas de estoque</div>
<div class="section-sub">Veja o que está vendendo forte com pouco estoque e o que está encalhado.</div>
""",
        unsafe_allow_html=True,
    )

    if df_estoque.empty:
        ui_info("Sem dados de estoque para gerar alertas.")
    else:
        LIM_VENDE_BEM = st.slider("Vende bem a partir de (unid.)", 5, 50, 10, 1)
        LIM_ESTOQUE_BAIXO = st.slider("Considerar estoque baixo abaixo de (unid.)", 1, 20, 3, 1)
        max_dias_fifo_parado = 0
        if "df_lotes_fifo" in globals() and not df_lotes_fifo.empty and "DIAS_PARADO_LOTE" in df_lotes_fifo.columns:
            max_dias_fifo_parado = int(pd.to_numeric(df_lotes_fifo["DIAS_PARADO_LOTE"], errors="coerce").fillna(0).max())

        if max_dias_fifo_parado >= 30:
            topo_redondo = (max_dias_fifo_parado // 30) * 30
            opcoes_dias_parado = list(range(30, topo_redondo + 1, 30)) if topo_redondo >= 30 else []
            if not opcoes_dias_parado or opcoes_dias_parado[-1] != max_dias_fifo_parado:
                opcoes_dias_parado.append(max_dias_fifo_parado)
        elif max_dias_fifo_parado > 0:
            opcoes_dias_parado = [max_dias_fifo_parado]
        else:
            opcoes_dias_parado = [30]

        def _label_dias_parado(dias):
            dias = int(dias)
            meses = max(1, dias // 30)
            if max_dias_fifo_parado > 0 and dias == max_dias_fifo_parado and dias % 30 != 0:
                meses_txt = f"{meses} meses" if meses > 1 else "1 mês"
                return f"{meses_txt} ou mais (máx. atual: {dias} dias)"
            if dias == 30:
                return "1 mês ou mais"
            if dias % 30 == 0:
                return f"{meses} meses ou mais"
            return f"{dias} dias ou mais"

        LIM_DIAS_PARADO = st.select_slider(
            "Estoque parado a partir de",
            options=opcoes_dias_parado,
            value=opcoes_dias_parado[-1],
            format_func=_label_dias_parado,
        )

        # Base para "vendendo bem e com pouco estoque"
        vendas_tot = (
            df_fifo.groupby("PRODUTO", as_index=False)["QTD"]
            .sum()
            .rename(columns={"QTD": "QTD_VENDIDA_TOTAL"})
        )
        base_alerta = df_estoque.merge(vendas_tot, on="PRODUTO", how="left")
        base_alerta["QTD_VENDIDA_TOTAL"] = base_alerta["QTD_VENDIDA_TOTAL"].fillna(0)

        st.markdown("### 🔥 Vendendo bem e com pouco estoque")

        vendendo_bem_baixo_estoque = base_alerta[
            (base_alerta["QTD_VENDIDA_TOTAL"] >= LIM_VENDE_BEM)
            & (base_alerta["SALDO_QTD"] > 0)
            & (base_alerta["SALDO_QTD"] <= LIM_ESTOQUE_BAIXO)
        ].copy()

        if vendendo_bem_baixo_estoque.empty:
            ui_info("Nenhum produto com vendas fortes e estoque muito baixo pelos critérios atuais.")
        else:
            df_vb = vendendo_bem_baixo_estoque.copy()
            df_vb["VALOR_ESTOQUE_FMT"] = df_vb["VALOR_ESTOQUE"].map(format_reais)
            df_vb = df_vb.sort_values(["SALDO_QTD", "QTD_VENDIDA_TOTAL"], ascending=[True, False])

            headers = ["Produto", "Estoque atual", "Qtd vendida (histórico)", "Valor em estoque (FIFO)", "Abrir"]
            rows = []
            for _, r in df_vb.iterrows():
                prod = r.get("PRODUTO", "")
                rows.append(
                    "<tr>"
                    + _td(produto_cell_html(prod))
                    + _td(_safe(r.get("SALDO_QTD", 0)))
                    + _td(_safe(r.get("QTD_VENDIDA_TOTAL", 0)))
                    + _td(_safe(r.get("VALOR_ESTOQUE_FMT", "")), "muted")
                    + _td(criar_link_lupa(prod, title="Abrir detalhes do produto"))
                    + "</tr>"
                )
            st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)

        valor_estoque_total_geral = float(df_estoque["VALOR_ESTOQUE"].sum()) if (not df_estoque.empty and "VALOR_ESTOQUE" in df_estoque.columns) else 0.0
        st.markdown("### 🐌 Estoque parado há muito tempo")
        ui_caption("FIFO do saldo atual: a venda consome os lotes mais antigos primeiro, então o tempo parado olha só para o que realmente sobrou no estoque.")
        ui_caption(f"Corte em blocos de 30 dias, indo até o máximo encontrado no saldo remanescente por FIFO: {max_dias_fifo_parado} dias.")

        if df_lotes_fifo.empty:
            parado_filtrado = pd.DataFrame()
            ui_info("Sem lotes remanescentes para analisar no estoque parado.")
        else:
            lotes_alerta = df_lotes_fifo.copy()
            lotes_alerta = lotes_alerta[
                (lotes_alerta["QTD_REMANESCENTE"] > 0)
                & (lotes_alerta["DIAS_PARADO_LOTE"].notna())
            ].copy()

            if lotes_alerta.empty:
                parado_filtrado = pd.DataFrame()
                ui_info("Sem lotes remanescentes válidos para analisar.")
            else:
                lotes_alerta["DATA_LOTE"] = pd.to_datetime(lotes_alerta["DATA_LOTE"], errors="coerce")
                lotes_filtrados = lotes_alerta[lotes_alerta["DIAS_PARADO_LOTE"] >= LIM_DIAS_PARADO].copy()

                if lotes_filtrados.empty:
                    parado_filtrado = pd.DataFrame()
                    ui_info(f"Nenhum produto com saldo remanescente parado a partir de {LIM_DIAS_PARADO} dias pelo FIFO.")
                else:
                    resumo_parado = (
                        lotes_filtrados.groupby("PRODUTO", as_index=False)
                        .agg(
                            SALDO_QTD=("QTD_REMANESCENTE", "sum"),
                            VALOR_ESTOQUE=("VALOR_LOTE", "sum"),
                            DIAS_PARADO=("DIAS_PARADO_LOTE", "max"),
                            DIAS_MEDIO_PONDERADO=("DIAS_PARADO_LOTE", lambda s: 0),
                            LOTES_ABERTOS=("QTD_REMANESCENTE", "size"),
                            DATA_LOTE_ANTIGO=("DATA_LOTE", "min"),
                            DATA_LOTE_RECENTE=("DATA_LOTE", "max"),
                        )
                    )

                    media_ponderada = (
                        lotes_filtrados.assign(PESO_DIAS=lotes_filtrados["QTD_REMANESCENTE"] * lotes_filtrados["DIAS_PARADO_LOTE"])
                        .groupby("PRODUTO", as_index=False)
                        .agg(PESO_DIAS=("PESO_DIAS", "sum"), QTD_TOTAL=("QTD_REMANESCENTE", "sum"))
                    )
                    media_ponderada["DIAS_MEDIO_PONDERADO"] = (
                        media_ponderada["PESO_DIAS"] / media_ponderada["QTD_TOTAL"].replace(0, pd.NA)
                    )

                    parado_filtrado = resumo_parado.drop(columns=["DIAS_MEDIO_PONDERADO"]).merge(
                        media_ponderada[["PRODUTO", "DIAS_MEDIO_PONDERADO"]],
                        on="PRODUTO",
                        how="left",
                    )
                    parado_filtrado["PCT_ESTOQUE_TOTAL"] = (
                        parado_filtrado["VALOR_ESTOQUE"] / max(valor_estoque_total_geral, 1e-9) * 100
                        if 'valor_estoque_total_geral' in locals() else 0.0
                    )

                    def faixa_parado(dias):
                        if dias >= 120:
                            return "Crítico"
                        if dias >= 90:
                            return "Alto"
                        if dias >= 60:
                            return "Atenção"
                        return "Moderado"

                    parado_filtrado["FAIXA"] = parado_filtrado["DIAS_PARADO"].apply(faixa_parado)
                    parado_filtrado["VALOR_ESTOQUE_FMT"] = parado_filtrado["VALOR_ESTOQUE"].map(format_reais)
                    parado_filtrado["DATA_LOTE_ANTIGO_FMT"] = parado_filtrado["DATA_LOTE_ANTIGO"].dt.strftime("%d/%m/%Y")
                    parado_filtrado["DATA_LOTE_RECENTE_FMT"] = parado_filtrado["DATA_LOTE_RECENTE"].dt.strftime("%d/%m/%Y")
                    parado_filtrado["DIAS_MEDIO_PONDERADO"] = parado_filtrado["DIAS_MEDIO_PONDERADO"].fillna(0).round(0).astype(int)
                    parado_filtrado["PCT_ESTOQUE_TOTAL"] = parado_filtrado["PCT_ESTOQUE_TOTAL"].fillna(0)
                    parado_filtrado = parado_filtrado.sort_values(["DIAS_PARADO", "VALOR_ESTOQUE"], ascending=[False, False])

                    total_parado_valor = float(parado_filtrado["VALOR_ESTOQUE"].sum())
                    total_parado_qtd = float(parado_filtrado["SALDO_QTD"].sum())
                    pct_total_parado = (total_parado_valor / valor_estoque_total_geral * 100) if valor_estoque_total_geral > 0 else 0.0
                    item_mais_antigo = parado_filtrado.iloc[0]

                    a1, a2, a3, a4 = st.columns(4)
                    with a1:
                        st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Valor parado na tela</div>
  <div class="kpi-value">{format_reais(total_parado_valor)}</div>
  <div class="kpi-pill">Soma dos lotes que passaram do corte atual</div>
</div>
""", unsafe_allow_html=True)
                    with a2:
                        st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Unidades paradas</div>
  <div class="kpi-value">{int(round(total_parado_qtd))}</div>
  <div class="kpi-pill">Quantidade remanescente analisada por FIFO</div>
</div>
""", unsafe_allow_html=True)
                    with a3:
                        st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Peso no estoque</div>
  <div class="kpi-value">{pct_total_parado:,.1f}%</div>
  <div class="kpi-pill">Parte do valor total do estoque presa nessa lista</div>
</div>
""", unsafe_allow_html=True)
                    with a4:
                        st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Mais antigo</div>
  <div class="kpi-value">{int(item_mais_antigo['DIAS_PARADO'])} dias</div>
  <div class="kpi-pill">{item_mais_antigo['PRODUTO']}</div>
</div>
""", unsafe_allow_html=True)

                    headers = ["Produto", "Estoque atual", "Valor parado (FIFO)", "Maior idade", "Idade média", "Lotes", "Faixa", "% do estoque", "Lote mais antigo", "Lote mais recente", "Abrir"]
                    rows = []
                    for _, r in parado_filtrado.iterrows():
                        prod = r.get("PRODUTO", "")
                        pct = float(r.get("PCT_ESTOQUE_TOTAL", 0) or 0)
                        rows.append(
                            "<tr>"
                            + _td(produto_cell_html(prod))
                            + _td(_safe(r.get("SALDO_QTD", 0)))
                            + _td(_safe(r.get("VALOR_ESTOQUE_FMT", "")), "muted")
                            + _td(_safe(r.get("DIAS_PARADO", 0)))
                            + _td(_safe(r.get("DIAS_MEDIO_PONDERADO", 0)), "muted")
                            + _td(_safe(r.get("LOTES_ABERTOS", 0)))
                            + _td(_safe(r.get("FAIXA", "")))
                            + _td(f"{pct:.1f}%", "muted")
                            + _td(_safe(r.get("DATA_LOTE_ANTIGO_FMT", "")), "muted")
                            + _td(_safe(r.get("DATA_LOTE_RECENTE_FMT", "")), "muted")
                            + _td(criar_link_lupa(prod, title="Abrir detalhes do produto"))
                            + "</tr>"
                        )
                    st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)

        # ----------------------------------------
        # PAINEL SAÚDE DA LOJA
        # ----------------------------------------
        st.markdown("---")
        st.markdown(
            """
<div class="section-title">🩺 Saúde da loja</div>
<div class="section-sub">
Indicadores de concentração de vendas, estoque parado e risco de dependência em poucos produtos.
</div>
""",
            unsafe_allow_html=True,
        )

        valor_estoque_total_alert = df_estoque["VALOR_ESTOQUE"].sum() if "VALOR_ESTOQUE" in df_estoque.columns else 0.0
        valor_estoque_parado = parado_filtrado["VALOR_ESTOQUE"].sum() if "VALOR_ESTOQUE" in parado_filtrado.columns else 0.0
        pct_estoque_parado = (
            (valor_estoque_parado / valor_estoque_total_alert) * 100
            if valor_estoque_total_alert > 0
            else 0.0
        )

        receita_por_prod = (
            df_fifo.groupby("PRODUTO", as_index=False)["VALOR_TOTAL"]
            .sum()
            .rename(columns={"VALOR_TOTAL": "RECEITA_TOTAL"})
        )
        receita_total_geral = receita_por_prod["RECEITA_TOTAL"].sum()
        top5_receita = (
            receita_por_prod.sort_values("RECEITA_TOTAL", ascending=False)
            .head(5)["RECEITA_TOTAL"]
            .sum()
        )
        pct_receita_top5 = (
            (top5_receita / receita_total_geral) * 100 if receita_total_geral > 0 else 0.0
        )

        if not df_estoque.empty and "VALOR_ESTOQUE" in df_estoque.columns:
            top5_estoque = (
                df_estoque.sort_values("VALOR_ESTOQUE", ascending=False)
                .head(5)["VALOR_ESTOQUE"]
                .sum()
            )
            pct_estoque_top5 = (
                (top5_estoque / valor_estoque_total_alert) * 100
                if valor_estoque_total_alert > 0
                else 0.0
            )
        else:
            pct_estoque_top5 = 0.0

        h1, h2, h3 = st.columns(3)
        with h1:
            st.markdown(
                f"""
<div class="kpi-card">
  <div class="kpi-label">Estoque parado</div>
  <div class="kpi-value">{pct_estoque_parado:,.1f}%</div>
  <div class="kpi-pill">
    Valor em estoque parado ≥ {LIM_DIAS_PARADO} dias / estoque total
  </div>
</div>
""",
                unsafe_allow_html=True,
            )
        with h2:
            st.markdown(
                f"""
<div class="kpi-card">
  <div class="kpi-label">Vendas concentradas</div>
  <div class="kpi-value">{pct_receita_top5:,.1f}%</div>
  <div class="kpi-pill">
    Receita vinda dos 5 produtos que mais faturam (histórico)
  </div>
</div>
""",
                unsafe_allow_html=True,
            )
        with h3:
            st.markdown(
                f"""
<div class="kpi-card">
  <div class="kpi-label">Estoque concentrado</div>
  <div class="kpi-value">{pct_estoque_top5:,.1f}%</div>
  <div class="kpi-pill">
    Valor do estoque nos 5 produtos mais caros em estoque
  </div>
</div>
""",
                unsafe_allow_html=True,
            )

        st.markdown(
            f"*Critérios atuais:* vende bem ≥ **{LIM_VENDE_BEM} unid.**, estoque baixo ≤ **{LIM_ESTOQUE_BAIXO} unid.**, parado ≥ **{LIM_DIAS_PARADO} dias**."
        )

elif nav == "🧠 IA de reposição":
    st.markdown(
        """
<div class="section-title">🧠 IA de reposição de estoque</div>
<div class="section-sub">
Agora a leitura ficou mais humana: estoque zerado não significa comprar no automático, e estoque alto também não. A IA tenta separar o que gira bem do que só ocupa espaço, olhando tempo entre vendas, última compra, última venda, estoque atual e produtos parecidos.
</div>
""",
        unsafe_allow_html=True,
    )

    base_ia = build_reposicao_inteligente(df_fifo, df_estoque, df_compras)

    if base_ia.empty:
        ui_info("Ainda não há base suficiente para sugerir reposição.")
    else:
        st.markdown(
            """
<div class="section-sub">
Passe o mouse nos ícones de atenção para entender cada parte sem poluir a tela.
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
<div class="hint-row">
  <span class="hint-chip">Cobertura desejada {_hint_icon('Por quantos dias você quer ficar abastecido nos itens que realmente giram. Quanto menor, mais enxuto fica o estoque.')}</span>
  <span class="hint-chip">Prazo do fornecedor {_hint_icon('Em quantos dias a reposição costuma chegar. Se seu fornecedor demora, o sistema sobe a necessidade de cobertura.')}</span>
  <span class="hint-chip">Reserva extra {_hint_icon('É um colchão de segurança para não faltar produto que vende bem quando a procura aperta.')}</span>
  <span class="hint-chip">Nível mínimo de prioridade {_hint_icon('Serve para esconder itens fracos e mostrar primeiro o que mais merece seu dinheiro agora.')}</span>
  <span class="hint-chip">Importante {_hint_icon('Produto zerado não significa compra automática. Se ele gira devagar ou demorou muito para vender, a IA pode marcar Não comprar agora.')}</span>
</div>
""",
            unsafe_allow_html=True,
        )

        perfis = {
            "Estoque enxuto": {"alvo_dias": 20, "seguranca": 0.10},
            "Equilibrado (recomendado)": {"alvo_dias": 30, "seguranca": 0.20},
            "Protegido (evita faltar)": {"alvo_dias": 45, "seguranca": 0.35},
        }
        prazos = {
            "Rápido — até 7 dias": 7,
            "Normal — até 15 dias": 15,
            "Demorado — até 30 dias": 30,
            "Muito demorado — até 45 dias": 45,
        }
        filtros_prioridade = {
            "Mostrar tudo": 0,
            "Só o que merece atenção": 35,
            "Só o mais urgente": 60,
            "Só compra imediata": 80,
        }

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            perfil_sel = st.selectbox("Estratégia de reposição", list(perfis.keys()), index=0)
        with c2:
            prazo_sel = st.selectbox("Prazo do fornecedor", list(prazos.keys()), index=1)
        with c3:
            cobertura_dias = st.number_input(
                "Cobertura desejada (dias)",
                min_value=10,
                max_value=120,
                value=60,
                step=5,
                help="Quantos dias de estoque você quer ter depois da compra.",
            )
        with c4:
            prioridade_sel = st.selectbox("Nível mínimo de prioridade", list(filtros_prioridade.keys()), index=0)

        c5, c6 = st.columns([1.2, 2.8])
        with c5:
            reserva_extra = st.selectbox(
                "Reserva extra",
                ["Baixa", "Média", "Alta"],
                index=1,
                help="Colchão adicional para evitar falta quando o giro aperta.",
            )
        mapa_reserva = {"Baixa": 0.10, "Média": 0.20, "Alta": 0.35}
        seguranca = max(perfis[perfil_sel]["seguranca"], mapa_reserva[reserva_extra])
        lead_time = prazos[prazo_sel]
        min_urgencia = filtros_prioridade[prioridade_sel]

        with c6:
            st.markdown(
                f"""
<div class="kpi-card" style="min-height:94px; display:flex; flex-direction:column; justify-content:center;">
  <div class="kpi-label">Leitura ativa do motor</div>
  <div class="kpi-pill">Meta de cobertura: <b>{int(cobertura_dias)} dias</b> · Prazo do fornecedor: <b>{lead_time} dias</b> · Reserva extra: <b>{int(seguranca*100)}%</b></div>
</div>
""",
                unsafe_allow_html=True,
            )

        calc = base_ia.apply(
            lambda row: classificar_reposicao(
                row,
                alvo_dias=int(cobertura_dias),
                lead_time=int(lead_time),
                seguranca=float(seguranca),
            ),
            axis=1,
        )
        base_ia = pd.concat([base_ia, calc], axis=1)

        base_ia["SCORE_FINAL"] = (
            base_ia["URGENCIA"]
            + (base_ia["MARGEM_PCT"].clip(lower=0) * 18)
            + (base_ia["SELL_THROUGH"].clip(lower=0, upper=2) * 8)
            + ((base_ia["V30_SIMILARES"].fillna(0) > 0).astype(int) * 4)
        )

        ordem_acoes = ["Comprar já", "Planejar compra", "Teste leve", "Monitorar", "Não comprar agora", "Segurar estoque"]
        ordem_map = {acao: i + 1 for i, acao in enumerate(ordem_acoes)}
        base_ia["ORDEM_ACAO_NUM"] = base_ia["ACAO"].map(ordem_map).fillna(99).astype(int)
        base_ia["ORDEM_ACAO"] = pd.Categorical(base_ia["ACAO"], categories=ordem_acoes, ordered=True)
        base_ia["CONFIANCA_IA"] = base_ia.apply(_nivel_confianca, axis=1)
        base_ia["RISCO_IA"] = base_ia.apply(_risco_analise, axis=1)

        def _numero_seguro(valor, padrao=0.0):
            try:
                n = float(valor)
                if pd.isna(n) or np.isinf(n):
                    return float(padrao)
                return n
            except Exception:
                return float(padrao)

        def _capital_parado_dias(row):
            cobertura = _numero_seguro(row.get("COBERTURA_DIAS", np.nan), np.nan)
            primeira_saida = _numero_seguro(row.get("DIAS_PRIMEIRA_COMPRA_ATE_PRIMEIRA_VENDA", 0), 0)

            if pd.notna(cobertura) and cobertura < 999:
                return int(round(max(cobertura, 0)))
            return int(round(max(primeira_saida, 0)))

        base_ia["CAPITAL_PARADO_DIAS"] = base_ia.apply(_capital_parado_dias, axis=1)

        universo_acoes = ["Todos"] + [a for a in ordem_acoes if a in base_ia["ACAO"].dropna().unique().tolist()]
        f1, f2 = st.columns([1.2, 2.8])
        with f1:
            acao_sel = st.selectbox("Filtrar por ação", universo_acoes, index=0)
        with f2:
            busca = st.text_input("Buscar produto ou família", value="")

        view = base_ia.copy()
        if acao_sel != "Todos":
            view = view[view["ACAO"] == acao_sel].copy()
        if busca.strip():
            termo = normalize_name(busca)
            view = view[view["PRODUTO"].astype(str).apply(lambda x: termo in normalize_name(x))].copy()

        view = view[view["URGENCIA"] >= min_urgencia].copy()

        view = view.sort_values(["ORDEM_ACAO_NUM", "QTD_RECOMENDADA", "URGENCIA", "SCORE_FINAL", "PRODUTO"], ascending=[True, False, False, False, True], kind="mergesort")

        total_para_comprar = int(view["QTD_RECOMENDADA"].fillna(0).sum()) if not view.empty else 0
        produtos_criticos = int((view["ACAO"].isin(["Comprar já"])).sum()) if not view.empty else 0
        lista_compra = lista_reposicao_exportavel(view,df_compras)
        sem_custo = int(lista_compra["CUSTO_REFERENCIA"].isna().sum())
        capital_estimado = float(lista_compra["CAPITAL_ESTIMADO"].sum(skipna=True))
        itens_teste = int((view["ACAO"] == "Teste leve").sum()) if not view.empty else 0
        capital_parado_medio = int(view["CAPITAL_PARADO_DIAS"].clip(lower=0).mean()) if not view.empty else 0

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Comprar agora</div>
  <div class="kpi-value">{produtos_criticos}</div>
  <div class="kpi-pill">Itens realmente fortes que pedem recompra imediata</div>
</div>
""", unsafe_allow_html=True)
        with k2:
            st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Qtd sugerida</div>
  <div class="kpi-value">{total_para_comprar} unid.</div>
  <div class="kpi-pill">Soma das recomendações no filtro</div>
</div>
""", unsafe_allow_html=True)
        with k3:
            st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Capital estimado</div>
  <div class="kpi-value">{format_reais(capital_estimado)}</div>
  <div class="kpi-pill">Último custo entregue ou FIFO. {sem_custo} item(ns) sem custo de referência.</div>
</div>
""", unsafe_allow_html=True)
        with k4:
            st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Teste leve</div>
  <div class="kpi-value">{itens_teste}</div>
  <div class="kpi-pill">Produtos sem histórico forte, mas com sinais na família</div>
</div>
""", unsafe_allow_html=True)
        with k5:
            st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-label">Capital parado</div>
  <div class="kpi-value">{capital_parado_medio} dias</div>
  <div class="kpi-pill">Média de quanto o dinheiro tende a ficar preso nesse grupo</div>
</div>
""", unsafe_allow_html=True)

        if not lista_compra.empty:
            if sem_custo:
                ui_warning(f"Capital parcial: {sem_custo} item(ns) recomendado(s) sem custo confiável. Confira o preço com o fornecedor.")
            st.download_button("Exportar lista de compras sugeridas",data=csv_loja(lista_compra),file_name="kelvin_reposicao.csv",mime="text/csv",key="baixar_reposicao")
        top_repor = view.head(18).copy()
        st.markdown("---")
        st.markdown(
            """
<div class="section-title">🎯 Prioridade de compra</div>
<div class="section-sub">
A ordem olha quatro coisas ao mesmo tempo: o que vendeu, há quantos dias vendeu, há quanto tempo você não recompra e quanto ainda sobrou em estoque hoje.
</div>
""",
            unsafe_allow_html=True,
        )

        if top_repor.empty:
            ui_info("Nenhum item bateu o filtro atual. Hoje o estoque conseguiu dormir sem susto.")
        else:
            tabela = top_repor.copy()
            tabela["ESTOQUE_ATUAL"] = tabela["ESTOQUE_ATUAL"].round(0).astype(int)
            tabela["QTD_RECOMENDADA"] = tabela["QTD_RECOMENDADA"].round(0).astype(int)
            tabela["COBERTURA_DIAS_FMT"] = tabela["COBERTURA_DIAS"].apply(lambda x: f"{x:,.1f} dias" if x < 999 else "sem giro")
            tabela["ULTIMA_COMPRA_FMT"] = pd.to_datetime(tabela["ULTIMA_COMPRA"], errors="coerce").dt.strftime("%d/%m/%Y").fillna("—")
            tabela["ULTIMA_VENDA_FMT"] = pd.to_datetime(tabela["ULTIMA_VENDA"], errors="coerce").dt.strftime("%d/%m/%Y").fillna("—")
            tabela["LEITURA_FMT"] = tabela["RESUMO_IA"].fillna("")
            tabela["PRIORIDADE_FMT"] = tabela["URGENCIA"].apply(lambda x: f"{float(x):.0f}/100")

            headers = ["Ação sugerida", "Produto", "Prioridade", "Sugestão", "Estoque", "Cobertura", "Leitura da IA"]
            rows = []
            for _, r in tabela.iterrows():
                prod = _safe(r.get("PRODUTO", ""))
                link = f"?produto={quote(prod)}"
                prod_html = produto_cell_html(prod, before_lens=True)
                leitura_hover = f'<span class="hover-cell">{_mini_hover(_painel_resultado_text(r), icon="🧠")}<span class="muted">passar mouse</span></span>'
                rows.append(
                    "<tr>"
                    + _td(_acao_badge(r.get("ACAO", "")))
                    + _td(prod_html)
                    + _td(_safe(r.get("PRIORIDADE_FMT", "")), "muted")
                    + _td(_safe(r.get("QTD_RECOMENDADA", 0)))
                    + _td(_safe(r.get("ESTOQUE_ATUAL", 0)))
                    + _td(_safe(r.get("COBERTURA_DIAS_FMT", "")), "muted")
                    + _td(leitura_hover, "muted")
                    + "</tr>"
                )
            st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)

        st.markdown("---")
        st.markdown(
            """
<div class="section-title">🧬 Explicação item por item</div>
<div class="section-sub">
Aqui o sistema abre o raciocínio em português claro, para você bater o olho e entender o porquê da sugestão.
</div>
""",
            unsafe_allow_html=True,
        )

        detalhe_cols = [
            "PRODUTO", "ACAO", "QTD_RECOMENDADA", "URGENCIA", "ESTOQUE_ATUAL", "V30", "V60",
            "DIAS_DESDE_ULT_VENDA", "DIAS_DESDE_ULT_COMPRA", "DIAS_DESDE_ULT_VENDA_SIMILAR",
            "INTERVALO_ESPERADO", "COBERTURA_DIAS", "SIMILARES", "MOTIVO_IA", "RESUMO_IA", "ORDEM_ACAO", "ORDEM_ACAO_NUM",
            "CAPITAL_PARADO_DIAS"
        ]
        detalhe = view[detalhe_cols].copy() if not view.empty else pd.DataFrame(columns=detalhe_cols)
        if not detalhe.empty:
            detalhe = detalhe.sort_values(
                ["ORDEM_ACAO_NUM", "QTD_RECOMENDADA", "URGENCIA", "PRODUTO"],
                ascending=[True, False, False, True],
                kind="mergesort"
            ).copy()
            detalhe["PRIORIDADE_FMT"] = detalhe["URGENCIA"].apply(lambda x: f"{float(x):.0f}/100")
            detalhe["QTD_FMT"] = detalhe["QTD_RECOMENDADA"].round(0).astype(int)
            detalhe["ESTOQUE_FMT"] = detalhe["ESTOQUE_ATUAL"].round(0).astype(int)
            detalhe["V30_FMT"] = detalhe["V30"].round(0).astype(int)
            detalhe["V60_FMT"] = detalhe["V60"].round(0).astype(int)
            detalhe["DIAS_VENDA_FMT"] = detalhe["DIAS_DESDE_ULT_VENDA"].apply(lambda x: "—" if pd.isna(x) or float(x) >= 9999 else int(round(float(x))))
            detalhe["DIAS_COMPRA_FMT"] = detalhe["DIAS_DESDE_ULT_COMPRA"].apply(lambda x: "—" if pd.isna(x) or float(x) >= 9999 else int(round(float(x))))
            detalhe["DIAS_SIMILAR_FMT"] = detalhe["DIAS_DESDE_ULT_VENDA_SIMILAR"].apply(lambda x: "—" if pd.isna(x) or float(x) >= 9999 else int(round(float(x))))
            detalhe["INTERVALO_FMT"] = detalhe["INTERVALO_ESPERADO"].apply(lambda x: "—" if pd.isna(x) else round(float(x), 1))
            detalhe["COBERTURA_FMT"] = detalhe["COBERTURA_DIAS"].apply(lambda x: "sem giro" if pd.isna(x) or float(x) >= 999 else f"{float(x):.1f} dias")

            headers = ["Ação", "Produto", "Prioridade", "Est./Sug.", "Movimento", "Datas", "Ritmo", "Motivo", "IA"]
            rows = []
            for _, r in detalhe.iterrows():
                prod = _safe(r.get("PRODUTO", ""))
                link = f"?produto={quote(prod)}"
                prod_html = produto_cell_html(prod, before_lens=True)
                motivo_hover = f'<span class="hover-cell">{_mini_hover(r.get("MOTIVO_IA", "Sem motivo disponível"), icon="⚠️")}<span class="muted">ver</span></span>'
                resumo_hover = f'<span class="hover-cell">{_mini_hover(_painel_resultado_text(r), icon="🧠")}<span class="muted">ver</span></span>'
                estoque_sug_html = (
                    f'<div style="line-height:1.25">'
                    f'<div><strong>{_safe(r.get("ESTOQUE_FMT", 0))}</strong> em estoque</div>'
                    f'<div class="muted">sugestão: {_safe(r.get("QTD_FMT", 0))}</div>'
                    f'</div>'
                )
                movimento_html = (
                    f'<div style="line-height:1.25">'
                    f'<div>30d: <strong>{_safe(r.get("V30_FMT", 0))}</strong></div>'
                    f'<div class="muted">60d: {_safe(r.get("V60_FMT", 0))}</div>'
                    f'</div>'
                )
                datas_html = (
                    f'<div style="line-height:1.25">'
                    f'<div>venda: <strong>{_safe(r.get("DIAS_VENDA_FMT", "—"))}</strong>d</div>'
                    f'<div class="muted">compra: {_safe(r.get("DIAS_COMPRA_FMT", "—"))}d • parecido: {_safe(r.get("DIAS_SIMILAR_FMT", "—"))}d</div>'
                    f'</div>'
                )
                ritmo_html = (
                    f'<div style="line-height:1.25">'
                    f'<div>médio: <strong>{_safe(r.get("INTERVALO_FMT", "—"))}</strong>d</div>'
                    f'<div class="muted">cobertura: {_safe(r.get("COBERTURA_FMT", ""))}</div>'
                    f'</div>'
                )
                rows.append(
                    "<tr>"
                    + _td(_acao_badge(r.get("ACAO", "")))
                    + _td(prod_html)
                    + _td(_safe(r.get("PRIORIDADE_FMT", "")), "muted")
                    + _td(estoque_sug_html)
                    + _td(movimento_html)
                    + _td(datas_html, "muted")
                    + _td(ritmo_html, "muted")
                    + _td(motivo_hover, "muted")
                    + _td(resumo_hover, "muted")
                    + "</tr>"
                )
            st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)
        else:
            ui_info("Nada para detalhar com o filtro atual.")

        st.markdown("---")
        st.markdown(
            """
<div class="section-title">🪄 Como essa IA pensa</div>
<div class="section-sub">
Nada de mágica de fumaça: ela segue sinais reais da sua operação.
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
- **O que vende de verdade:** usa vendas dos últimos 30, 60 e 90 dias, dando mais peso ao que aconteceu agora.  
- **Tempo entre vendas:** tenta descobrir em quantos dias aquele item costuma girar. Se já passou muito desse ritmo, ela esfria a recomendação.  
- **Última venda x última compra:** compara há quantos dias vendeu pela última vez e há quantos dias você não recompra. Isso evita comprar cedo demais ou tarde demais.  
- **Produtos parecidos:** quando um item tem pouco histórico, a IA olha a família parecida como pista extra — não manda no resultado sozinha, só ajuda a iluminar a trilha.  
- **Estoque atual hoje:** se a cobertura não aguenta o prazo do fornecedor e sua meta de {int(cobertura_dias)} dias, a compra sobe na fila.  
- **Leitura da IA:** passe o mouse no ícone para ver o resumo do raciocínio sem ocupar espaço na tela.  
- **Capital parado:** o painel estima quantos dias seu dinheiro tende a ficar preso naquele item para ajudar no estoque enxuto.  
- **Reserva extra:** foi configurada em **{int(seguranca*100)}%**, para segurar o tranco se a procura apertar.  
"""
        )

elif nav == "🧾 Compras":
    st.markdown(
        """
<div class="section-title">🧾 Compras</div>
<div class="section-sub">
Visão das compras da loja por mês, com foco no que realmente importa para o caixa — e com estoque atual do item comprado.
</div>
""",
        unsafe_allow_html=True,
    )

    dfc = df_compras.copy()
    dfc.columns = [c.strip().upper() for c in dfc.columns]

    if "DATA" not in dfc.columns:
        ui_info("A aba COMPRAS da planilha precisa ter uma coluna 'DATA'.")
    else:
        dfc["DATA"] = pd.to_datetime(dfc["DATA"], errors="coerce", dayfirst=True)

        dfc["STATUS"] = dfc["STATUS"].fillna("").astype(str).str.strip().str.upper()
        status_opcoes = ["Todas"] + sorted(stt for stt in dfc["STATUS"].unique().tolist() if stt)
        status_compra = st.selectbox("Situação das compras", status_opcoes, index=status_opcoes.index("ENTREGUE") if "ENTREGUE" in status_opcoes else 0, key="compras_status")
        if status_compra != "Todas":
            dfc = dfc.loc[dfc["STATUS"].eq(status_compra)].copy()
        if status_compra != "ENTREGUE":
            ui_caption("Os valores exibidos são dos lançamentos selecionados. Apenas compras ENTREGUES entram no estoque e no FIFO.")

        if "QUANTIDADE" in dfc.columns:
            dfc["QUANTIDADE"] = dfc["QUANTIDADE"].apply(parse_money).astype(float)
        else:
            dfc["QUANTIDADE"] = 0.0

        if "CUSTO UNITÁRIO" in dfc.columns:
            dfc["CUSTO UNITÁRIO"] = dfc["CUSTO UNITÁRIO"].apply(parse_money).astype(float)
        else:
            dfc["CUSTO UNITÁRIO"] = 0.0

        dfc["CUSTO_TOTAL"] = dfc["QUANTIDADE"] * dfc["CUSTO UNITÁRIO"]
        dfc["MES_ANO"] = dfc["DATA"].dt.strftime("%Y-%m")

        if dfc["MES_ANO"].dropna().empty:
            ui_info("Não encontrei compras com DATA válida para montar a aba de Compras.")
        else:
            meses_comp = ["Todos"]
            meses_disp_comp = sorted(
                dfc["MES_ANO"].dropna().unique().tolist(),
                reverse=True
            )
            meses_comp += meses_disp_comp

            mes_atual = pd.Timestamp.now().strftime("%Y-%m")
            idx_padrao_comp = meses_comp.index(mes_atual) if mes_atual in meses_comp else 0

            mes_sel_comp = st.selectbox(
                "Filtrar compras por mês (AAAA-MM):",
                meses_comp,
                index=idx_padrao_comp,
            )

            if mes_sel_comp == "Todos":
                dfc_filt = dfc.copy()
            else:
                dfc_filt = dfc[dfc["MES_ANO"] == mes_sel_comp].copy()

            if dfc_filt.empty:
                ui_info("Não há compras no período selecionado.")
            else:
                total_compras = dfc_filt["CUSTO_TOTAL"].sum()
                qtd_total_comp = dfc_filt["QUANTIDADE"].sum()
                custo_medio_geral = (
                    total_compras / qtd_total_comp if qtd_total_comp > 0 else 0.0
                )
                num_prod_dif = (
                    dfc_filt["PRODUTO"].nunique()
                    if "PRODUTO" in dfc_filt.columns
                    else 0
                )

                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.markdown(
                        f"""
<div class="kpi-card">
  <div class="kpi-label">Total em compras</div>
  <div class="kpi-value">{format_reais(total_compras)}</div>
  <div class="kpi-pill">Somatório de CUSTO_TOTAL no período</div>
</div>
""",
                        unsafe_allow_html=True,
                    )
                with c2:
                    st.markdown(
                        f"""
<div class="kpi-card">
  <div class="kpi-label">Qtd comprada</div>
  <div class="kpi-value">{int(qtd_total_comp)} unid.</div>
  <div class="kpi-pill">Somatório de QUANTIDADE</div>
</div>
""",
                        unsafe_allow_html=True,
                    )
                with c3:
                    st.markdown(
                        f"""
<div class="kpi-card">
  <div class="kpi-label">Custo médio por unidade</div>
  <div class="kpi-value">{format_reais(custo_medio_geral)}</div>
  <div class="kpi-pill">CUSTO_TOTAL / QUANTIDADE</div>
</div>
""",
                        unsafe_allow_html=True,
                    )
                with c4:
                    st.markdown(
                        f"""
<div class="kpi-card">
  <div class="kpi-label">Produtos comprados</div>
  <div class="kpi-value">{num_prod_dif}</div>
  <div class="kpi-pill">Produtos diferentes no período</div>
</div>
""",
                        unsafe_allow_html=True,
                    )

                st.markdown("---")

                st.markdown(
                    """
<div class="section-title">📥 Top produtos comprados no período</div>
<div class="section-sub">
Veja onde está indo o dinheiro das compras, em quantidade e valor.
</div>
""",
                    unsafe_allow_html=True,
                )

                if "PRODUTO" in dfc_filt.columns:
                    top_comp = (
                        dfc_filt.groupby("PRODUTO", as_index=False)
                        .agg(
                            QTD_COMP=("QUANTIDADE", "sum"),
                            VALOR_COMP=("CUSTO_TOTAL", "sum"),
                        )
                        .sort_values("VALOR_COMP", ascending=False)
                    )

                    # adiciona estoque atual do item comprado
                    top_comp["ESTOQUE_ATUAL"] = top_comp["PRODUTO"].map(estoque_atual_map).fillna(0).astype(int)

                    top_comp["VALOR_COMP_FMT"] = top_comp["VALOR_COMP"].map(format_reais)

                    headers = ["Produto", "Qtd comprada", "Valor em compras", "Estoque atual", "Abrir"]
                    rows = []
                    for _, r in top_comp.head(20).iterrows():
                        prod = r.get("PRODUTO", "")
                        rows.append(
                            "<tr>"
                            + _td(produto_cell_html(prod))
                            + _td(int(round(float(r.get("QTD_COMP", 0) or 0))))
                            + _td(_safe(r.get("VALOR_COMP_FMT", "")), "muted")
                            + _td(int(round(float(r.get("ESTOQUE_ATUAL", 0) or 0))))
                            + _td(criar_link_lupa(prod, title="Abrir detalhes do produto"))
                            + "</tr>"
                        )
                    st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)
                else:
                    ui_info("Não encontrei coluna 'PRODUTO' na aba de COMPRAS.")

                st.markdown("---")

                st.markdown(
                    """
<div class="section-title">🧾 Compras detalhadas</div>
<div class="section-sub">
Cada lançamento com data, produto, quantidade e custo — e o estoque atual do item.
</div>
""",
                    unsafe_allow_html=True,
                )

                dfc_view = ensure_df(dfc_filt).copy()

                # Blindagem: se por algum motivo não for DataFrame, não quebra
                if not isinstance(dfc_view, pd.DataFrame):
                    ui_error("Erro interno: compras detalhadas inválidas (dfc_view não é DataFrame).")
                    st.stop()

                # adiciona estoque atual em cada linha da compra
                try:
                    dfc_view = add_estoque_atual(dfc_view, col_produto="PRODUTO", nome_col="ESTOQUE_ATUAL")
                except Exception:
                    dfc_view["ESTOQUE_ATUAL"] = 0

                if "DATA" in dfc_view.columns:
                    dfc_view = ensure_datetime_series(dfc_view, "DATA")
                    dfc_view["DATA_FMT"] = dfc_view["DATA"].dt.strftime("%d/%m/%Y").fillna("")
                else:
                    dfc_view["DATA_FMT"] = ""
                dfc_view["CUSTO_UNIT_FMT"] = dfc_view["CUSTO UNITÁRIO"].map(format_reais)
                dfc_view["CUSTO_TOTAL_FMT"] = dfc_view["CUSTO_TOTAL"].map(format_reais)

                cols_comp = ["DATA_FMT"]
                if "PRODUTO" in dfc_view.columns:
                    cols_comp.append("PRODUTO")
                if "STATUS" in dfc_view.columns:
                    cols_comp.append("STATUS")
                cols_comp += ["QUANTIDADE", "CUSTO_UNIT_FMT", "CUSTO_TOTAL_FMT", "ESTOQUE_ATUAL", "MES_ANO"]
                cols_comp = [c for c in cols_comp if c in dfc_view.columns]

                busca_compra = st.text_input("Filtrar compras por produto",placeholder="Digite parte do nome",key="compras_busca")
                if busca_compra.strip():
                    termo_compra = normalize_name(busca_compra)
                    dfc_view = dfc_view.loc[dfc_view["PRODUTO"].map(lambda x:termo_compra in normalize_name(x))]
                dfc_view = dfc_view.sort_values("DATA",ascending=False,kind="stable")
                col_export = [x for x in ["DATA","PRODUTO","STATUS","QUANTIDADE","CUSTO UNITÁRIO","CUSTO_TOTAL","ESTOQUE_ATUAL","OBSERVAÇÃO"] if x in dfc_view.columns]
                st.download_button("Exportar compras filtradas",data=csv_loja(dfc_view[col_export]),file_name="kelvin_compras.csv",mime="text/csv",key="baixar_compras")
                tamanho_compra = st.selectbox("Linhas na tabela",[25,50,100,200],index=1,key="compras_limite")
                dfc_compact = (
                    dfc_view[cols_comp]
                    .rename(
                        columns={
                            "DATA_FMT": "Data",
                            "PRODUTO": "Produto",
                            "STATUS": "Status",
                            "QUANTIDADE": "Qtd",
                            "CUSTO_UNIT_FMT": "Custo unitário",
                            "CUSTO_TOTAL_FMT": "Custo total",
                            "ESTOQUE_ATUAL": "Estoque atual",
                            "MES_ANO": "Mês/ano",
                        }
                    )
                    # Ordem pela data real já aplicada antes de formatar.
                )
                headers = ["Data", "Produto", "Status", "Qtd", "Custo unitário", "Custo total", "Estoque atual", "Mês/ano", "Abrir"]
                rows = []
                for _, r in dfc_compact.head(tamanho_compra).iterrows():
                    prod = r.get("Produto", "")
                    rows.append(
                        "<tr>"
                        + _td(_safe(r.get("Data", "")), "muted")
                        + _td(produto_cell_html(prod))
                        + _td(_safe(r.get("Status", "")))
                        + _td(_safe(r.get("Qtd", 0)))
                        + _td(_safe(r.get("Custo unitário", "")), "muted")
                        + _td(_safe(r.get("Custo total", "")), "muted")
                        + _td(_safe(r.get("Estoque atual", 0)))
                        + _td(_safe(r.get("Mês/ano", "")), "muted")
                        + _td(criar_link_lupa(prod, title="Abrir detalhes do produto"))
                        + "</tr>"
                    )
                st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)
                ui_caption(f"{len(dfc_compact)} compras encontradas; exibindo até {tamanho_compra}. O CSV contém todas as filtradas.")


