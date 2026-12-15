"""
CleanLead · démo interactive (MVP de présentation)

Application Streamlit autonome : aucune API externe, aucune donnée réelle.
Toutes les entreprises, coordonnées, factures et statistiques sont fictives
et générées localement pour illustrer le fonctionnement de la plateforme.
"""

from __future__ import annotations

import csv
import html as _html
import json
import random
import re
import time
import unicodedata
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Charte graphique (reprise du rapport et du pitch deck CleanLead)
# ---------------------------------------------------------------------------
BLEU_FONCE = "#0B2545"
BLEU = "#1E4E8C"
BLEU_MOYEN = "#3A75B8"
BLEU_CLAIR = "#9DBCE0"
BLEU_PALE = "#E3ECF7"
GRIS_FOND = "#F5F5F7"
GRIS_TEXTE = "#6B6B70"
ENCRE = "#141416"
ACCENT = "#1E4E8C"
OR = "#B8860B"
SCORE_COLORS = [BLEU_FONCE, BLEU, BLEU_MOYEN, BLEU_CLAIR, BLEU_PALE]

st.set_page_config(
    page_title="CleanLead · Démo",
    page_icon="🔵",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = f"""
<style>
:root {{ --font: Inter, -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
         --head: "Space Grotesk", Inter, sans-serif; --line: #EBEBEB; --ink: {ENCRE}; --mute: {GRIS_TEXTE}; --soft: #A1A1AA; }}
html, body, [class*="css"], .stMarkdown, button, input, textarea, select, [data-testid="stSidebar"] {{
    font-family: var(--font) !important; -webkit-font-smoothing: antialiased; }}
.stApp {{ background: #FAFAFA; }}
/* Cadre de page : lignes verticales fines */
.block-container {{ padding: 3.4rem 2.4rem 3rem 2.4rem; max-width: 1240px; border-left: 1px solid var(--line);
    border-right: 1px solid var(--line); min-height: 100vh; }}
h1, h2, h3, h4 {{ color: var(--ink) !important; font-family: var(--head) !important; font-weight: 500 !important; letter-spacing: -0.02em; }}
h2 {{ font-size: 2.2rem !important; line-height: 1.12 !important; }}
h4 {{ font-size: 1.15rem !important; }}
p, li {{ color: var(--ink); }}
/* Titres à deux tons */
.gx-title {{ font-family: var(--head); font-weight: 500; letter-spacing: -0.025em; line-height: 1.08; color: var(--ink); font-size: 2.6rem; margin: 0 0 14px 0; }}
.gx-title .g {{ color: var(--soft); display: block; }}
.gx-title.center {{ text-align: center; }}
.gx-title.small {{ font-size: 2.1rem; }}
.gx-lead {{ color: var(--mute); font-size: 1rem; line-height: 1.55; max-width: 560px; }}
/* Séparateurs de section avec repères + */
.gx-rule {{ position: relative; height: 1px; background: var(--line); margin: 64px -2.4rem 56px -2.4rem; }}
.gx-rule::before, .gx-rule::after {{ content: "+"; position: absolute; top: -11px; font-size: 15px; color: #6B6B6B; font-weight: 300; }}
.gx-rule::before {{ left: -5px; }}
.gx-rule::after {{ right: -5px; }}
/* Barre latérale */
[data-testid="stSidebar"] {{ background: #FFFFFF; border-right: 1px solid var(--line); }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 8px 12px; border-radius: 4px; margin-bottom: 1px; width: 100%; transition: background .15s; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: #F6F6F7; }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{ background: #F1F1F3; font-weight: 600; box-shadow: inset 2px 0 0 {BLEU_FONCE}; }}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child:not([data-testid="stMarkdownContainer"]) {{ display: none !important; }}
/* Boutons : petits rectangles sombres */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{ border-radius: 5px !important; padding: 6px 18px;
    font-weight: 500; font-size: .92rem; transition: all .15s; box-shadow: none !important; }}
.stButton > button[kind="primary"], .stDownloadButton > button, .stFormSubmitButton > button {{ background: {BLEU_FONCE}; border: 1px solid {BLEU_FONCE}; color: white; }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{ background: {BLEU}; border-color: {BLEU}; color: white; }}
.stButton > button[kind="secondary"] {{ background: white; border: 1px solid #DCDCDC; color: var(--ink); }}
.stButton > button[kind="secondary"]:hover {{ border-color: {BLEU_FONCE}; color: {BLEU_FONCE}; }}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {{ color: inherit !important; }}
button[kind="tertiary"] {{ color: var(--ink) !important; font-weight: 400; }}
button[kind="tertiary"]:hover {{ color: {BLEU} !important; }}
div[data-testid="stExpander"] details {{ border-radius: 4px; background: white; border: 1px solid var(--line); }}
[data-testid="stDataFrame"] {{ border-radius: 4px; overflow: hidden; border: 1px solid var(--line); }}
[data-testid="stHeaderActionElements"] {{ display: none !important; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 4px !important; }}
/* Logo cliquable (retour à l'accueil) */
[class*="st-key-logo_"] button {{ background: url('app/static/cleanlead_lockup.png') no-repeat left center / contain !important;
    border: none !important; box-shadow: none !important; width: 150px; min-height: 30px; height: 30px; padding: 0 !important; border-radius: 0 !important; }}
[class*="st-key-logo_"] button p {{ visibility: hidden; }}
[class*="st-key-logo_"] button:hover {{ opacity: .75; }}
.st-key-logo_side {{ margin-bottom: 16px; }}
.st-key-logo_side button {{ width: 170px; height: 34px; }}
/* Barre du haut de la démo */
.st-key-topbar {{ border-bottom: 1px solid var(--line); padding: 0 0 14px 0; margin: -10px 0 30px 0; }}
.st-key-topbar [data-testid="stMarkdownContainer"] p, .st-key-topbar .stMarkdown {{ margin-bottom: 0 !important; }}
.cl-crumb {{ font-size: .92rem; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; position: relative; top: -6px; }}
.cl-crumb span {{ color: var(--mute); }}
.cl-user {{ font-size: .86rem; color: var(--mute); display: flex; align-items: center; justify-content: flex-end; gap: 10px; position: relative; top: -8px; }}
.cl-avatar {{ width: 28px; height: 28px; border-radius: 50%; background: {BLEU_FONCE}; color: white; display: flex; align-items: center;
    justify-content: center; font-size: .75rem; font-weight: 600; }}
.cl-logo {{ width: 26px; height: 26px; border-radius: 6px; background: {BLEU_FONCE}; color: white; display: flex; align-items: center; justify-content: center; font-weight: 700; }}
.cl-eyebrow {{ color: var(--mute); font-size: .78rem; font-weight: 500; text-transform: uppercase; letter-spacing: .08em; margin-bottom: -6px; }}
/* Statistiques en cellules de grille */
.gx-stats {{ display: grid; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: white; margin: 6px 0 8px 0; position: relative; }}
.gx-stats > div {{ padding: 22px 18px; text-align: center; border-right: 1px solid var(--line); }}
.gx-stats > div:last-child {{ border-right: none; }}
.gx-stats .v {{ font-family: var(--head); font-size: 2.3rem; font-weight: 500; color: var(--ink); letter-spacing: -0.03em; line-height: 1.1; }}
.gx-stats .l {{ color: var(--mute); font-size: .88rem; margin-top: 4px; }}
.gx-stats::before, .gx-stats::after {{ content: "+"; position: absolute; top: -12px; font-size: 15px; color: #6B6B6B; font-weight: 300; }}
.gx-stats::before {{ left: -5px; }}
.gx-stats::after {{ right: -5px; }}
.cl-kpi {{ background: white; border: 1px solid var(--line); border-radius: 4px; padding: 18px 20px; height: 100%; }}
.cl-kpi .v {{ font-family: var(--head); color: var(--ink); font-size: 2rem; font-weight: 500; line-height: 1.1; letter-spacing: -0.03em; }}
.cl-kpi .l {{ color: var(--mute); font-size: .88rem; margin-top: 6px; }}
/* Cartes plates */
.cl-card {{ background: white; border: 1px solid var(--line); border-radius: 4px; padding: 22px 24px; }}
.cl-card h4 {{ margin: 0 0 2px 0; }}
.cl-card .sub {{ color: {BLEU}; margin-bottom: 12px; font-weight: 500; }}
.cl-row {{ display: flex; padding: 8px 0; font-size: .92rem; border-bottom: 1px dashed #E4E4E4; }}
.cl-row:last-child {{ border-bottom: none; }}
.cl-row .k {{ color: var(--mute); width: 36%; flex-shrink: 0; }}
.cl-row .ok {{ color: {BLEU}; font-weight: 500; }}
.cl-tablewrap {{ overflow-x: auto; border: 1px solid var(--line); border-radius: 4px; background: white; }}
.cl-table {{ width: 100%; border-collapse: collapse; font-size: .93rem; border: none !important; background: white; }}
.cl-table tr, .cl-table th, .cl-table td {{ border-left: none !important; border-right: none !important; border-top: none !important; }}
.cl-table th {{ text-align: left; color: var(--mute); font-weight: 500; font-size: .78rem; text-transform: uppercase; letter-spacing: .05em;
    padding: 12px 14px; border-bottom: 1px solid var(--line); background: #FCFCFC; }}
.cl-table td {{ padding: 12px 14px; border-bottom: 1px dashed #EDEDED; white-space: nowrap; }}
.cl-table tr:last-child td {{ border-bottom: none; }}
.cl-table td.muted {{ color: var(--mute); }}
.cl-bar {{ display: inline-block; height: 6px; border-radius: 1px; vertical-align: middle; margin-right: 10px; }}
.cl-score {{ color: var(--ink); font-weight: 600; font-family: var(--head); }}
.cl-plan {{ background: white; border: 1px solid var(--line); border-radius: 4px; padding: 22px; min-height: 330px; margin-bottom: 10px; }}
.cl-plan.current {{ border-color: {BLEU_FONCE}; box-shadow: inset 0 2px 0 {BLEU_FONCE}; }}
.cl-plan .name {{ font-family: var(--head); color: var(--ink); font-weight: 500; font-size: 1.15rem; }}
.cl-plan .price {{ font-family: var(--head); color: var(--ink); font-size: 2.3rem; font-weight: 500; letter-spacing: -0.03em; margin-top: 6px; }}
.cl-plan .price small {{ font-family: var(--font); font-size: .85rem; color: var(--mute); font-weight: 400; letter-spacing: 0; }}
.cl-plan .target {{ color: var(--mute); font-size: .9rem; margin-bottom: 12px; }}
.cl-plan ul, ul.gx-check {{ list-style: none; padding-left: 0 !important; margin: 0 !important; font-size: .9rem; }}
[class*="st-key-plan_"] {{ min-height: 560px; }}
.cl-plan li, .gx-check li {{ padding: 9px 0 9px 28px; border-bottom: 1px dashed #E4E4E4; position: relative; color: var(--ink); }}
.cl-plan li::before, .gx-check li::before {{ content: "✓"; position: absolute; left: 0; top: 10px; width: 17px; height: 17px; border: 1px solid #9A9A9A;
    border-radius: 50%; font-size: 10px; display: flex; align-items: center; justify-content: center; color: #555; }}
.cl-badge {{ display: inline-block; background: #EFEFF1; color: var(--ink); border-radius: 2px; padding: 3px 8px; font-size: .7rem;
    font-weight: 500; text-transform: uppercase; letter-spacing: .04em; }}
.cl-badge.gold {{ background: #F6EBCF; color: {OR}; }}
.cl-lock {{ background: white; border: 1px solid var(--line); border-left: 3px solid {OR}; border-radius: 4px; padding: 20px 22px; }}
.cl-note {{ color: var(--mute); font-size: .85rem; }}
.cl-step {{ display:flex; gap:12px; align-items:flex-start; margin-bottom: 12px; }}
.cl-step .n {{ border: 1px solid #CFCFCF; color: var(--ink); border-radius: 4px; width:28px; height:28px; display:flex;
    align-items:center; justify-content:center; font-weight:500; flex-shrink:0; font-size: .85rem; font-family: var(--head); background: white; }}
.cl-feed div {{ margin-bottom: 0; padding: 10px 0; font-size: .91rem; border-bottom: 1px dashed #E4E4E4; }}
.cl-feed .t {{ color: var(--mute); font-size: .78rem; }}
/* LeadAssistant */
.la-head {{ text-align: center; margin: 4px 0 26px 0; }}
.la-head .ic {{ width: 56px; height: 56px; border-radius: 8px; margin: 0 auto 14px auto; background: white; border: 1px solid var(--line);
    display: flex; align-items: center; justify-content: center; }}
.la-head .ic img {{ width: 36px; }}
.la-head .s {{ color: var(--mute); font-size: 1rem; }}
.la-row {{ display: flex; margin: 8px 0; }}
.la-row.user {{ justify-content: flex-end; }}
.la-bubble {{ max-width: 72%; padding: 11px 15px; border-radius: 6px; font-size: .97rem; line-height: 1.5; }}
.la-row.bot .la-bubble {{ background: white; border: 1px solid var(--line); color: var(--ink); }}
.la-row.user .la-bubble {{ background: {BLEU_FONCE}; color: white; }}
.la-bubble.wide {{ max-width: 100%; width: 100%; }}
.la-bubble.wide .cl-tablewrap {{ margin-top: 10px; }}
.la-recap {{ display: grid; grid-template-columns: 140px 1fr; gap: 0; margin-top: 8px; font-size: .93rem; }}
.la-recap span {{ padding: 6px 0; border-bottom: 1px dashed #E4E4E4; }}
.la-recap .k {{ color: var(--mute); }}
[data-testid="stButtonGroup"] > div {{ flex-wrap: wrap !important; overflow: visible !important; row-gap: 8px; }}
[data-testid="stButtonGroup"] button {{ border-radius: 4px !important; background: white; }}
[data-testid="stChatInput"] {{ border-radius: 6px !important; }}
/* Page d'accueil */
.st-key-nav {{ border-bottom: 1px solid var(--line); width: calc(100% + 4.8rem) !important; margin: -0.6rem -2.4rem 0 -2.4rem; padding: 4px 2.4rem 14px 2.4rem; }}
.st-key-nav [data-testid="stMarkdownContainer"] p, .st-key-nav [data-testid="stMarkdownContainer"] div {{ margin-bottom: 0 !important; }}
.st-key-nav button[kind="tertiary"] {{ width: 100%; justify-content: center; }}
.lp-link {{ color: var(--ink) !important; text-decoration: none !important; font-size: .92rem; display: block; text-align: center; position: relative; top: -8px; }}
.lp-link:hover {{ color: {BLEU} !important; }}
.lp-hero {{ text-align: center; padding: 70px 10px 18px 10px; }}
.lp-hero h1 {{ font-size: 4.2rem !important; line-height: 1.04; letter-spacing: -0.035em; color: var(--ink) !important; margin: 0; font-weight: 500 !important; }}
.lp-hero h1 .g {{ color: var(--soft); }}
.lp-hero p {{ color: var(--mute); font-size: 1.08rem; max-width: 620px; margin: 18px auto 12px auto; line-height: 1.55; }}
.lp-hero p b {{ color: var(--ink); font-weight: 600; }}
.lp-tag {{ display: inline-block; border: 1px solid var(--line); background: white; border-radius: 3px; padding: 4px 10px; font-size: .8rem; color: var(--mute); }}
.lp-tag b {{ color: {BLEU}; font-weight: 600; }}
.lp-lattice {{ height: 120px; margin: 34px -2.4rem 0 -2.4rem; border-top: 1px solid var(--line);
    background-image: linear-gradient(45deg, #EEEEEE 1px, transparent 1px), linear-gradient(-45deg, #EEEEEE 1px, transparent 1px);
    background-size: 28px 28px; mask-image: linear-gradient(#000, transparent); -webkit-mask-image: linear-gradient(#000, transparent); }}
.lp-small {{ text-align: center; color: var(--mute); font-size: .8rem; margin-top: 2px; }}
.lp-kicker {{ color: var(--mute); font-size: .82rem; text-align: center; margin-bottom: 6px; }}
.gx-feat {{ padding: 18px 18px; border-radius: 4px; height: 100%; min-height: 150px; }}
.gx-feat.on {{ background: white; border: 1px solid var(--line); }}
.gx-feat h4 {{ margin: 0 0 8px 0; font-weight: 500 !important; }}
.gx-feat:not(.on) h4 {{ color: #8A8A8A !important; }}
.gx-feat p {{ color: var(--mute); font-size: .92rem; line-height: 1.5; margin: 0; }}
.gx-list > div {{ padding: 15px 16px; border-bottom: 1px solid var(--line); font-size: .98rem; color: var(--ink); }}
.gx-list > div.on {{ background: white; border: 1px solid var(--line); }}
.gx-list > div.on p {{ color: var(--mute); font-size: .9rem; margin: 6px 0 0 0; }}
.gx-list > div span {{ color: var(--soft); margin-right: 10px; font-family: var(--head); }}
.gx-mock {{ background: white; border: 1px solid var(--line); border-radius: 4px; padding: 14px; }}
.gx-mock .bar {{ display: flex; gap: 6px; margin-bottom: 12px; }}
.gx-mock .bar span {{ width: 9px; height: 9px; border-radius: 50%; border: 1px solid #BDBDBD; }}
/* Grille des tarifs */
[class*="st-key-plan_"] {{ background: white; border: 1px solid var(--line); margin-left: -1px; padding: 24px 22px 18px 22px; height: 100%; gap: 0.6rem; }}
.st-key-plan_Pro {{ background: #FFFFFF; box-shadow: inset 0 2px 0 {BLEU_FONCE}; }}
.gx-plan-head {{ display: flex; justify-content: space-between; align-items: center; font-family: var(--head); font-size: 1.2rem; color: var(--ink); }}
.gx-plan-desc {{ color: var(--mute); font-size: .9rem; min-height: 42px; margin-top: 6px; }}
.gx-price {{ font-family: var(--head); font-size: 2.5rem; letter-spacing: -0.03em; color: var(--ink); border-top: 1px solid var(--line);
    margin: 10px -22px 0 -22px; padding: 14px 22px 0 22px; }}
.gx-price small {{ font-family: var(--font); font-size: .85rem; color: var(--mute); letter-spacing: 0; }}
.gx-incl {{ border-top: 1px solid var(--line); margin: 8px -22px 0 -22px; padding: 16px 22px 0 22px; font-size: .95rem; color: var(--ink); }}
.lp-cta-row {{ display: flex; justify-content: space-between; align-items: flex-end; }}
.lp-foot {{ display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 20px; color: var(--mute); font-size: .86rem; padding-top: 10px; }}
.lp-foot b {{ color: var(--ink); font-family: var(--head); font-weight: 500; display: block; margin-bottom: 8px; font-size: 1rem; }}
.lp-foot .legal {{ grid-column: 1 / -1; border-top: 1px solid var(--line); padding-top: 14px; font-size: .78rem; }}
.st-key-wl_card {{ background: white; border: 1px solid var(--line); border-radius: 4px; padding: 26px 26px 18px 26px; }}
#MainMenu, footer {{ visibility: hidden; }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Offres (rapport, figure 1.2 et pitch deck, slide 8)
# ---------------------------------------------------------------------------
PLANS = {
    "Starter": {
        "prix": 49, "cible": "Indépendants et freelances B2B", "credits": 150, "users": 1,
        "features": ["Découverte d'entreprises", "Dédoublonnage et score", "Export CSV", "1 utilisateur · 150 crédits/mois"],
        "niveau": 1,
    },
    "Growth": {
        "prix": 129, "cible": "Petites équipes commerciales", "credits": 500, "users": 2,
        "features": ["Tout Starter", "+ Enrichissement vérifié", "+ Suivi et listes d'appels", "2 utilisateurs · 500 crédits/mois"],
        "niveau": 2,
    },
    "Pro": {
        "prix": 249, "cible": "Équipes commerciales de PME", "credits": 1200, "users": 5,
        "features": ["Tout Growth", "+ Séquences de relance e-mail", "+ Reporting d'équipe", "5 utilisateurs · 1 200 crédits/mois"],
        "niveau": 3,
    },
    "Agency": {
        "prix": 399, "cible": "Agences de génération de leads", "credits": 3000, "users": 10,
        "features": ["Tout Pro", "+ Espaces multi-clients", "+ Gestion d'équipe", "10 utilisateurs · 3 000 crédits/mois"],
        "niveau": 4,
    },
}
PACK_PRIX = 30
PACK_CREDITS = 250
TVA = 0.19
FEATURE_MIN = {"enrichissement": "Growth", "appels": "Growth", "sequences": "Pro", "rapports": "Pro", "multiclient": "Agency"}

# ---------------------------------------------------------------------------
# Données fictives
# ---------------------------------------------------------------------------
SECTEURS = {
    "Emballage": ["Atlas Emballages", "Carton Sud", "PackMed", "Embal Plus", "Sahel Pack"],
    "Textile": ["MedTex Industrie", "Tissage Hammami", "Denim Monastir", "Confection Ksibet", "TexNord"],
    "Mécanique": ["Sud Mécanique", "Usinage Chaabane", "MecaPrecis", "Forges du Centre", "Atelier Moalla"],
    "Agroalimentaire": ["Oliveraie Export", "Dattes Kebili Co", "Conserves Cap Bon", "Huilerie Zitouna", "Biscuiterie Lamta"],
    "Électricité": ["ElecPro Systèmes", "Câbles Medina", "Voltex Tunisie", "Tableaux Électro Sahel", "LumiTech"],
    "Plasturgie": ["Nour Plast", "PolyForm Sfax", "Plastiques du Golfe", "Injecto Med", "Tuyaux Chams"],
    "BTP": ["Bâtisseurs du Sahel", "Béton Carthage", "Génie Civil Jlassi", "Carrières El Fahs", "Construct Ariana"],
    "Logistique": ["TransMed Fret", "Logis Port Radès", "Express Sahel", "Entrepôts Mornag", "Cargo Bizerte"],
    "Services numériques": ["Pixel Agence", "CodeMed", "Data Carthage", "Cloud Nord", "WebSfax Studio"],
    "Santé": ["MedLab Diagnostic", "Pharma Sahel", "Clinique Équipements", "OrthoTech", "DentaPro Distribution"],
}
VILLES = ["Sfax", "Tunis", "Sousse", "Ariana", "Ben Arous", "Nabeul", "Monastir", "Bizerte", "Sakiet Ezzit", "Gabès", "Mahdia", "Kairouan"]
FORMES = ["SARL", "SA", "SUARL"]
SOURCES = ["registre + site web", "registre + annuaire pro", "site web + réseaux pro", "annuaire pro"]
PRENOMS = ["Mohamed", "Amel", "Hichem", "Sonia", "Walid", "Leila", "Karim", "Nadia", "Slim", "Rim", "Anis", "Olfa"]
NOMS = ["Ben Ali", "Trabelsi", "Gharbi", "Mejri", "Bouaziz", "Jaziri", "Karray", "Chaabane", "Masmoudi", "Hammami", "Feki", "Zouari"]
FONCTIONS = ["Directeur général", "Responsable achats", "Directeur technique", "Gérant", "Responsable logistique", "Directrice administrative"]
STATUTS = ["Nouveau", "Contacté", "Rendez-vous", "Gagné", "Perdu"]

DEMO_USER = {
    "prenom": "Imed",
    "nom": "",
    "fonction": "Directeur commercial",
    "societe": "Sfax Industrie Services SARL (fictive)",
    "email": "imed@demo.cleanlead.tn",
    "tel": "+216 74 000 000",
    "ville": "Sfax",
    "membre_depuis": "avril 2026",
    "equipe": [
        ("Imed", "Administrateur", "Actif"),
        ("Yasmine Kallel", "Commerciale", "Active"),
        ("Bilel Rekik", "Commercial", "Actif"),
    ],
}

FULL_NAME = f"{DEMO_USER['prenom']} {DEMO_USER['nom']}".strip()

DEFAULT_WEIGHTS = {"secteur": 30, "zone": 25, "taille": 20, "qualite": 15, "signaux": 10}


def slug(name: str) -> str:
    table = str.maketrans("éèêàâîïôûçÉ", "eeeaaiioucE")
    return "".join(ch for ch in name.translate(table).lower() if ch.isalnum())


def make_company(rng: random.Random, secteur: str, ville: str, idx: int, enrich: bool) -> dict:
    base = rng.choice(SECTEURS[secteur])
    suffix = rng.choice(["", "", " Groupe", " Industrie", " Tunisie", " Distribution"])
    nom = f"{base}{suffix} {rng.choice(FORMES)}".replace("  ", " ")
    domaine = f"{slug(base)}.tn"
    effectif = rng.choice([4, 7, 9, 12, 15, 18, 22, 25, 31, 38, 45, 60, 85, 120, 180])
    contact = f"{rng.choice(PRENOMS)} {rng.choice(NOMS)}"
    return {
        "id": idx,
        "Entreprise": nom,
        "Secteur": secteur,
        "Ville": ville,
        "Effectif": effectif,
        "Contact": contact,
        "Fonction": rng.choice(FONCTIONS),
        "Site web": f"www.{domaine}",
        "Téléphone": f"+216 7{rng.randint(0, 4)} {rng.randint(100, 999)} {rng.randint(100, 999)}",
        "E-mail": f"contact@{domaine}",
        "Source": rng.choice(SOURCES),
        "MAJ (jours)": rng.randint(1, 28),
        "Signal": rng.choice(["Recrute des commerciaux", "Nouveau site web", "Export en hausse", "Ouverture d'un dépôt", "—", "—"]),
        "Intention": round(rng.uniform(0.0, 0.7), 2),
        "Enrichi": enrich,
        "Site vérifié": enrich and rng.random() > 0.05,
        "Tél. vérifié": enrich and rng.random() > 0.12,
        "E-mail vérifié": enrich and rng.random() > 0.18,
        "Statut": "Nouveau",
        "Notes": "",
    }


def score_company(c: dict, icp: dict, w: dict) -> int:
    pts = 0.0
    pts += w["secteur"] * (1.0 if c["Secteur"] in icp["secteurs"] else 0.2)
    pts += w["zone"] * (1.0 if c["Ville"] in icp["villes"] else 0.3)
    lo, hi = icp["taille"]
    if lo <= c["Effectif"] <= hi:
        mid, half = (lo + hi) / 2, max((hi - lo) / 2, 1)
        pts += w["taille"] * (1 - 0.45 * abs(c["Effectif"] - mid) / half)
    else:
        ecart = min(abs(c["Effectif"] - lo), abs(c["Effectif"] - hi))
        pts += w["taille"] * max(0.0, 0.5 - ecart / 80)
    fraicheur = 1 - c["MAJ (jours)"] / 60
    q = (c["Site vérifié"] + c["Tél. vérifié"] + c["E-mail vérifié"]) / 3 * fraicheur if c["Enrichi"] else 0.15
    pts += w["qualite"] * q
    pts += w["signaux"] * min(1.0, c["Intention"] + (0.35 if c["Signal"] != "—" else 0))
    total = sum(w.values()) or 1
    return int(round(100 * pts / total))


def score_detail(c: dict, icp: dict, w: dict) -> list[tuple[str, str]]:
    lo, hi = icp["taille"]
    return [
        ("Secteur", "dans le profil" if c["Secteur"] in icp["secteurs"] else "hors profil"),
        ("Zone", "dans la zone" if c["Ville"] in icp["villes"] else "hors zone"),
        ("Taille", f"{c['Effectif']} salariés " + ("✓" if lo <= c["Effectif"] <= hi else "(hors fourchette)")),
        ("Données", "vérifiées" if c["Enrichi"] else "à enrichir"),
        ("Signal", c["Signal"] if c["Signal"] != "—" else "aucun"),
    ]


def build_campaign(name: str, icp: dict, n: int, seed: int, enrich: bool, start_id: int) -> dict:
    rng = random.Random(seed)
    companies = []
    for i in range(n):
        in_icp = rng.random() < 0.6
        secteur = rng.choice(icp["secteurs"]) if in_icp else rng.choice(list(SECTEURS))
        ville = rng.choice(icp["villes"]) if rng.random() < 0.7 else rng.choice(VILLES)
        companies.append(make_company(rng, secteur, ville, start_id + i, enrich))
    if icp.get("fonction"):
        for c in companies:
            if rng.random() < 0.7:
                c["Fonction"] = icp["fonction"]
    # dédoublonnage par nom
    seen, uniques = set(), []
    for c in companies:
        if c["Entreprise"] in seen:
            continue
        seen.add(c["Entreprise"])
        uniques.append(c)
    return {
        "nom": name,
        "icp": icp,
        "trouvees": n,
        "doublons": n - len(uniques),
        "companies": uniques,
        "creee": date.today() - timedelta(days=rng.randint(0, 3)),
    }


def init_state(force: bool = False) -> None:
    if "init" in st.session_state and not force:
        return
    keep_view = st.session_state.get("view")
    st.session_state.clear()
    if keep_view:
        st.session_state.view = keep_view
    st.session_state.init = True
    st.session_state.plan = "Pro"
    st.session_state.credits = 820
    st.session_state.weights = dict(DEFAULT_WEIGHTS)
    st.session_state.next_id = 1
    camps = []
    seeds = [
        ("Industriels B2B · Sfax, 10-49 salariés",
         {"secteurs": ["Emballage", "Textile", "Mécanique", "Agroalimentaire", "Électricité", "Plasturgie"],
          "villes": ["Sfax", "Sakiet Ezzit"], "taille": (10, 49)}, 70, 7),
        ("Logistique · Grand Tunis",
         {"secteurs": ["Logistique"], "villes": ["Tunis", "Ben Arous", "Ariana"], "taille": (10, 200)}, 35, 11),
    ]
    for name, icp, n, seed in seeds:
        camp = build_campaign(name, icp, n, seed, True, st.session_state.next_id)
        st.session_state.next_id += n
        camps.append(camp)
    # Historique fictif des statuts
    rng = random.Random(3)
    for camp in camps:
        for c in camp["companies"]:
            r = rng.random()
            c["Statut"] = "Nouveau" if r < 0.55 else "Contacté" if r < 0.78 else "Rendez-vous" if r < 0.88 else "Gagné" if r < 0.93 else "Perdu"
    st.session_state.campaigns = camps
    st.session_state.active_campaign = 0
    st.session_state.call_list = []
    st.session_state.sequences = [
        {
            "nom": "Premier contact industriels",
            "active": True,
            "jour": 9,
            "etapes": [
                ("J0", "E-mail", "Présentation", "Bonjour {contact},\n\nJe suis {expediteur}, de {societe}. Nous aidons les PME comme {entreprise} à {benefice}.\nAuriez-vous 15 minutes la semaine prochaine pour en parler ?\n\nBien cordialement,\n{expediteur}"),
                ("J3", "E-mail", "Relance douce", "Bonjour {contact},\n\nJe me permets de revenir vers vous au sujet de mon message de lundi. Un court échange vous conviendrait-il jeudi ou vendredi ?\n\n{expediteur}"),
                ("J7", "Appel", "Appel de qualification", "Appeler le standard de {entreprise}, demander {contact}. Objectif : fixer un rendez-vous."),
                ("J14", "E-mail", "Dernier message", "Bonjour {contact},\n\nJe ne voudrais pas encombrer votre boîte : je clôture ce dossier pour l'instant. Si le sujet devient prioritaire, il suffit de répondre à ce message.\n\n{expediteur}"),
            ],
            "inscrits": 46, "envoyes": 112, "ouverts": 61, "reponses": 9, "rdv": 4,
        },
        {
            "nom": "Relance salon Sfax Expo",
            "active": False,
            "jour": 21,
            "etapes": [
                ("J0", "E-mail", "Merci pour la visite", "Bonjour {contact},\n\nMerci pour votre passage sur notre stand. Comme promis, voici notre présentation.\n\n{expediteur}"),
                ("J5", "Appel", "Appel de suivi", "Rappeler {contact} pour fixer une démonstration."),
            ],
            "inscrits": 18, "envoyes": 31, "ouverts": 22, "reponses": 5, "rdv": 2,
        },
    ]
    st.session_state.feed = [
        ("il y a 2 h", "📬 Réponse de Hichem Karray (Atlas Emballages) à « Relance douce »"),
        ("il y a 3 h", "📞 Rendez-vous fixé avec MedTex Industrie SARL par Yasmine"),
        ("hier", "✨ 248 entreprises trouvées pour « Industriels B2B · Sfax »"),
        ("hier", "🧹 37 doublons retirés automatiquement"),
        ("il y a 3 j", "🧾 Facture CL-2026-1187 réglée par carte (249 DT HT)"),
    ]
    st.session_state.invoices = [
        {"N°": "CL-2026-1187", "Date": "01/12/2026", "Libellé": "Abonnement Pro · décembre", "HT (DT)": 249.0, "Statut": "Payée"},
        {"N°": "CL-2026-1102", "Date": "18/11/2026", "Libellé": "Pack de 250 crédits", "HT (DT)": 30.0, "Statut": "Payée"},
        {"N°": "CL-2026-1044", "Date": "01/11/2026", "Libellé": "Abonnement Pro · novembre", "HT (DT)": 249.0, "Statut": "Payée"},
        {"N°": "CL-2026-0957", "Date": "01/10/2026", "Libellé": "Abonnement Growth · octobre", "HT (DT)": 129.0, "Statut": "Payée"},
    ]


init_state()


# ---------------------------------------------------------------------------
# Helpers d'affichage
# ---------------------------------------------------------------------------
def has(feature: str) -> bool:
    return PLANS[st.session_state.plan]["niveau"] >= PLANS[FEATURE_MIN[feature]]["niveau"]


def lock(feature: str, label: str) -> None:
    need = FEATURE_MIN[feature]
    st.markdown(
        f"<div class='cl-lock'><b>🔒 {label}</b> est inclus à partir de l'offre <b>{need}</b> "
        f"({PLANS[need]['prix']} DT/mois HT). Votre offre actuelle : {st.session_state.plan}.</div>",
        unsafe_allow_html=True,
    )
    if st.button(f"Passer à {need}", key=f"up_{feature}", type="primary"):
        change_plan(need)
        st.rerun()


def change_plan(plan: str) -> None:
    old = st.session_state.plan
    st.session_state.plan = plan
    st.session_state.invoices.insert(0, {
        "N°": f"CL-2026-{1200 + len(st.session_state.invoices)}",
        "Date": date.today().strftime("%d/%m/%Y"),
        "Libellé": f"Changement d'offre {old} → {plan} (prorata simulé)",
        "HT (DT)": float(max(PLANS[plan]["prix"] - PLANS[old]["prix"], 0)),
        "Statut": "Payée" if PLANS[plan]["prix"] >= PLANS[old]["prix"] else "Avoir",
    })
    st.session_state.feed.insert(0, ("à l'instant", f"🔄 Offre modifiée : {old} → {plan}"))


def eyebrow(text: str) -> None:
    st.markdown(f"<div class='cl-eyebrow'>{text}</div>", unsafe_allow_html=True)


def stats(items: list[tuple[str, str]]) -> None:
    """Chiffres clés en cellules de grille, séparées par des filets fins."""
    cells = "".join(f"<div><div class='v'>{v}</div><div class='l'>{l}</div></div>" for v, l in items)
    st.markdown(f"<div class='gx-stats' style='grid-template-columns:repeat({len(items)},1fr)'>{cells}</div>", unsafe_allow_html=True)


kpis = stats


def title(main: str, grey: str = "", cls: str = "") -> None:
    """Titre à deux tons : première ligne foncée, seconde ligne grise."""
    g = f"<span class='g'>{grey}</span>" if grey else ""
    st.markdown(f"<div class='gx-title {cls}'>{main}{g}</div>", unsafe_allow_html=True)


def rule() -> None:
    st.markdown("<div class='gx-rule'></div>", unsafe_allow_html=True)


def fmt(n: float) -> str:
    return f"{n:,.0f}".replace(",", " ")


def score_color(s: int) -> str:
    return BLEU_FONCE if s >= 85 else BLEU if s >= 75 else BLEU_MOYEN if s >= 65 else BLEU_CLAIR if s >= 50 else BLEU_PALE


def campaign_df(camp: dict) -> pd.DataFrame:
    w = st.session_state.weights
    rows = []
    for c in camp["companies"]:
        r = dict(c)
        r["Score"] = score_company(c, camp["icp"], w)
        rows.append(r)
    return pd.DataFrame(rows).sort_values("Score", ascending=False).reset_index(drop=True)


def all_df() -> pd.DataFrame:
    frames = []
    for i, camp in enumerate(st.session_state.campaigns):
        df = campaign_df(camp)
        df["Campagne"] = camp["nom"]
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def find_company(cid: int) -> dict | None:
    for camp in st.session_state.campaigns:
        for c in camp["companies"]:
            if c["id"] == cid:
                return c
    return None


def score_table_html(df: pd.DataFrame, n: int = 6) -> str:
    rows = ""
    for _, r in df.head(n).iterrows():
        width = int(r["Score"] * 0.55)
        rows += (
            f"<tr><td>{r['Entreprise']}</td><td class='muted'>{r['Secteur']}</td><td class='muted'>{r['Ville']}</td>"
            f"<td><span class='cl-bar' style='width:{width}px;background:{score_color(r['Score'])}'></span>"
            f"<span class='cl-score'>{r['Score']}</span></td></tr>"
        )
    return f"<div class='cl-tablewrap'><table class='cl-table'><tr><th>Entreprise</th><th>Secteur</th><th>Ville</th><th>Score</th></tr>{rows}</table></div>"


def spend(n: int, what: str) -> bool:
    if st.session_state.credits < n:
        st.error(f"Crédits insuffisants ({st.session_state.credits} restants, {n} nécessaires). Achetez un pack dans « Abonnement & crédits ».")
        return False
    st.session_state.credits -= n
    st.session_state.feed.insert(0, ("à l'instant", f"💳 {n} crédit(s) utilisé(s) · {what}"))
    return True


def theme_chart(chart: alt.Chart) -> alt.Chart:
    return chart.configure(font="-apple-system, BlinkMacSystemFont, Inter, Helvetica Neue, sans-serif").configure_axis(
        labelColor=GRIS_TEXTE, titleColor=GRIS_TEXTE, gridColor="#EEF0F2", domainColor="#E6E8EB"
    ).configure_view(strokeWidth=0).configure_legend(labelColor=ENCRE, titleColor=GRIS_TEXTE)


# ---------------------------------------------------------------------------
# Écran de connexion (profil démo)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Liste d'attente : enregistrement des inscriptions
# ---------------------------------------------------------------------------
WAITLIST_FILE = Path(__file__).parent / "data" / "waitlist.csv"
WAITLIST_FIELDS = ["date", "nom", "email", "telephone", "entreprise", "offre"]


def _secret(name: str) -> str:
    try:
        return str(st.secrets.get(name, ""))
    except Exception:  # aucun fichier secrets.toml
        return ""


def waitlist_count() -> int:
    if not WAITLIST_FILE.exists():
        return 0
    with WAITLIST_FILE.open(encoding="utf-8") as f:
        return max(sum(1 for _ in f) - 1, 0)


def save_waitlist(entry: dict) -> tuple[bool, str]:
    """Écrit l'inscription dans data/waitlist.csv et, si configuré, l'envoie à un webhook (Google Sheets…)."""
    WAITLIST_FILE.parent.mkdir(parents=True, exist_ok=True)
    new = not WAITLIST_FILE.exists()
    with WAITLIST_FILE.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=WAITLIST_FIELDS)
        if new:
            w.writeheader()
        w.writerow(entry)
    url = _secret("WAITLIST_WEBHOOK_URL")
    if not url:
        return True, "fichier"
    try:
        req = urllib.request.Request(url, data=json.dumps(entry).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=8).read()
        return True, "webhook"
    except Exception as exc:  # le fichier local garde l'inscription
        return False, str(exc)


def go(view: str) -> None:
    st.session_state.view = view


def logo_button(key: str) -> None:
    """Logo cliquable : ramène toujours à la page d'accueil."""
    st.button("CleanLead · accueil", key=key, on_click=go, args=("landing",), help="Retour à l'accueil")


def landing_nav(on_landing: bool = True) -> None:
    if True:
        with st.container(key="nav"):
            c1, _, c2, c3, _, c4 = st.columns([1.5, 0.9, 0.55, 0.55, 0.9, 1.6], vertical_alignment="center")
            with c1:
                logo_button("logo_nav")
            if on_landing:
                c2.markdown("<a class='lp-link' href='#tarifs'>Tarifs</a>", unsafe_allow_html=True)
            else:
                c2.button("Tarifs", key="nav_home", type="tertiary", on_click=go, args=("landing",))
            c3.button("Démo", key="nav_demo", type="tertiary", on_click=go, args=("demo",))
            c4.button("Rejoindre la liste d'attente", key="nav_wait", type="primary", on_click=go, args=("waitlist",), width="stretch")


def page_landing() -> None:
    landing_nav()
    st.markdown(
        """
        <div class='lp-hero'>
          <div class='lp-tag'><b>Nouveau</b> · LeadAssistant, l'assistant IA de la prospection B2B</div>
          <h1 style='margin-top:22px'>Vos prochains clients,<br><span class='g'>trouvés par l'IA.</span></h1>
          <p>CleanLead est la plateforme de prospection B2B pensée pour la Tunisie. Décrivez votre client idéal à
          <b>LeadAssistant</b> : il trouve les entreprises, vérifie leurs coordonnées, les classe par score et prépare
          vos relances. En français, en dinars.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, b1, b2, _ = st.columns([1.25, 0.8, 0.95, 1.25])
    b1.button("Voir comment ça marche", type="primary", key="hero_demo", on_click=go, args=("demo",), width="stretch")
    b2.button("Rejoindre la liste d'attente →", key="hero_wait", on_click=go, args=("waitlist",), width="stretch")
    st.markdown("<div class='lp-small'>Démo interactive gratuite · aucune inscription nécessaire</div>"
                "<div class='lp-lattice'></div>", unsafe_allow_html=True)

    # --- Ce que fait CleanLead
    c1, c2 = st.columns([1.05, 1], gap="large")
    with c1:
        title("Un assistant IA,", "des leads propres.")
        st.markdown("<p class='gx-lead'>LeadAssistant pose les bonnes questions, CleanLead fait le reste : recherche, vérification, "
                    "score et relances. Moins de recherche, plus de rendez-vous.</p>", unsafe_allow_html=True)
        feats = [
            ("Un assistant IA qui vous comprend", "« PME agroalimentaires du Sahel, 20 à 100 salariés » : la recherche est prête en quelques secondes."),
            ("Des fiches vérifiées", "Entreprises sourcées, datées, dédoublonnées ; site, téléphone et e-mail vérifiés."),
            ("Un score explicable", "Une note sur 100 selon votre client idéal, avec le détail du calcul."),
            ("Des relances automatiques", "Listes d'appels et séquences d'e-mails qui s'arrêtent dès que le prospect répond."),
        ]
        st.write("")
        r1 = st.columns(2)
        r2 = st.columns(2)
        for i, (col, (t, d)) in enumerate(zip(r1 + r2, feats)):
            col.markdown(f"<div class='gx-feat{' on' if i == 0 else ''}'><h4>{t}</h4><p>{d}</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='gx-mock'><div class='bar'><span></span><span></span><span></span></div>"
                    "<img src='app/static/apercu_produit.png' style='width:100%;border:1px solid #EBEBEB;border-radius:3px'></div>",
                    unsafe_allow_html=True)

    rule()
    # --- Comment ça marche
    c1, c2 = st.columns([1, 1.1], gap="large")
    with c1:
        title("Du client idéal", "au rendez-vous.")
        st.markdown("<p class='gx-lead'>Trois étapes, sans fichier Excel ni copier-coller.</p>", unsafe_allow_html=True)
    with c2:
        st.markdown(
            "<div class='gx-list'>"
            "<div class='on'><span>01</span>Décrivez<p>Secteur, zone, taille, contact visé : répondez à LeadAssistant en quelques clics.</p></div>"
            "<div><span>02</span>Recevez des fiches vérifiées et classées par score</div>"
            "<div><span>03</span>Appelez les meilleurs, laissez les séquences relancer les autres</div>"
            "<div><span>04</span>Suivez vos résultats dans le tableau de bord</div>"
            "</div>", unsafe_allow_html=True)

    rule()
    st.markdown("<h3 style='text-align:center;font-size:2rem !important;margin-bottom:22px'>Pensé pour les PME <span style='color:#A1A1AA'>tunisiennes</span></h3>",
                unsafe_allow_html=True)
    stats([("24 700", "entreprises B2B visées"), ("75 %", "du travail de recherche automatisé"),
           ("14 jours", "d'essai gratuit"), ("49 DT", "pour démarrer, par mois")])

    rule()
    # --- Tarifs
    st.markdown("<div id='tarifs'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.4, 1])
    with c1:
        title("Des tarifs simples", "et transparents.")
    with c2:
        st.markdown("<p class='gx-lead' style='margin-top:14px'>Choisissez l'offre qui suit votre équipe, de l'indépendant à l'agence. "
                    "Prix mensuels hors taxes, essai gratuit de 14 jours, sans engagement.</p>", unsafe_allow_html=True)
    cols = st.columns(4, gap=None)
    for col, (name, p) in zip(cols, PLANS.items()):
        with col:
            with st.container(key=f"plan_{name}"):
                tag = "<span class='cl-badge'>Le plus choisi</span>" if name == "Pro" else ""
                st.markdown(f"<div class='gx-plan-head'>{name}{tag}</div><div class='gx-plan-desc'>{p['cible']}</div>"
                            f"<div class='gx-price'>{p['prix']} DT <small>/ mois HT</small></div>", unsafe_allow_html=True)
                st.button("Rejoindre la liste d'attente →", key=f"lp_plan_{name}", type="primary" if name == "Pro" else "secondary",
                          on_click=go, args=("waitlist",), width="stretch")
                feats_html = "".join(f"<li>{f}</li>" for f in p["features"])
                st.markdown(f"<div class='gx-incl'>Inclus :</div><ul class='gx-check'>{feats_html}</ul>", unsafe_allow_html=True)
    st.markdown(f"<div class='lp-small' style='margin-top:12px'>Packs de {PACK_CREDITS} crédits supplémentaires à {PACK_PRIX} DT HT.</div>",
                unsafe_allow_html=True)

    rule()
    # --- Appel à l'action
    c1, c2 = st.columns([1.3, 1], vertical_alignment="bottom")
    with c1:
        title("Prêt à prospecter", "autrement ?")
        st.markdown("<p class='gx-lead'>Les inscrits à la liste d'attente reçoivent un accès anticipé et un mois offert au lancement.</p>",
                    unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.25, 0.8, 0.6])
        b1.button("Rejoindre la liste d'attente", type="primary", key="cta_wait", on_click=go, args=("waitlist",), width="stretch")
        b2.button("Voir la démo", key="cta_demo", on_click=go, args=("demo",), width="stretch")
    with c2:
        st.markdown("<div style='text-align:right'><img src='app/static/cleanlead_mark.png' style='width:150px;opacity:.12'></div>",
                    unsafe_allow_html=True)
    rule()
    st.markdown(
        "<div class='lp-foot'><div><img src='app/static/cleanlead_lockup.png' style='height:26px'><p style='color:#6B6B70;max-width:320px;margin-top:10px'>"
        "La prospection B2B assistée par l'IA, pensée pour la Tunisie.</p></div>"
        "<div><b>Produit</b>LeadAssistant<br>Tarifs<br>Démo</div>"
        "<div><b>Société</b>CleanLead SARL (en constitution)<br>Tunis</div>"
        "<div class='legal'>© 2026 CleanLead · Données traitées conformément à la loi 2004-63 (INPDP)</div></div>",
        unsafe_allow_html=True,
    )


def page_waitlist() -> None:
    landing_nav(on_landing=False)
    st.button("← Retour à l'accueil", key="wl_back", type="tertiary", on_click=go, args=("landing",))
    if not st.session_state.get("wl_done"):
        st.markdown("<div class='lp-hero' style='padding:30px 0 22px 0'><h1 style='font-size:3.4rem !important'>Rejoignez la liste <span class='g'>d'attente.</span></h1>"
                    "<p>Accès anticipé, un mois offert au lancement, et une démonstration personnalisée pour votre équipe.</p></div>",
                    unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        if st.session_state.get("wl_done"):
            st.markdown(
                f"<div class='lp-hero' style='padding-top:40px'><div class='lp-tag'><b>✓</b> Inscription confirmée</div>"
                f"<h1 style='font-size:3rem !important'>Merci {_html.escape(st.session_state.wl_done)} !</h1>"
                "<p>Votre inscription est enregistrée. Nous vous écrirons dès l'ouverture de l'accès anticipé.</p></div>",
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            c1.button("Voir la démo", type="primary", on_click=go, args=("demo",), width="stretch")
            c2.button("Retour à l'accueil", on_click=go, args=("landing",), width="stretch")
            return
        with st.form("waitlist", border=False):
            with st.container(key="wl_card"):
                nom = st.text_input("Nom et prénom *", placeholder="Ex. : Ines Trabelsi")
                email = st.text_input("E-mail professionnel *", placeholder="vous@entreprise.tn")
                tel = st.text_input("Téléphone *", placeholder="+216 20 123 456")
                c1, c2 = st.columns(2)
                ent = c1.text_input("Entreprise", placeholder="Facultatif")
                offre = c2.selectbox("Offre envisagée", ["Je ne sais pas encore"] + [f"{n} · {p['prix']} DT" for n, p in PLANS.items()])
                ok = st.checkbox("J'accepte que CleanLead me contacte au sujet de son lancement. Mes données ne seront ni vendues "
                                 "ni partagées, et je peux demander leur suppression à tout moment.")
                sent = st.form_submit_button("Rejoindre la liste d'attente", type="primary", width="stretch")
        if sent:
            errs = []
            if len(nom.strip()) < 2:
                errs.append("indiquez votre nom")
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", email.strip()):
                errs.append("l'adresse e-mail n'est pas valide")
            if len(re.sub(r"\D", "", tel)) < 8:
                errs.append("le numéro de téléphone doit compter au moins 8 chiffres")
            if not ok:
                errs.append("cochez la case d'accord")
            if errs:
                st.error("Presque : " + ", ".join(errs) + ".")
            else:
                entry = {"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "nom": nom.strip(), "email": email.strip().lower(),
                         "telephone": tel.strip(), "entreprise": ent.strip(), "offre": offre}
                saved, _ = save_waitlist(entry)
                st.session_state.wl_done = nom.strip().split()[0]
                st.rerun()
        st.markdown("<div class='lp-small'>* champs obligatoires</div>", unsafe_allow_html=True)

        admin_pw = _secret("ADMIN_PASSWORD")
        if admin_pw:
            with st.expander("Espace administrateur"):
                if st.text_input("Mot de passe", type="password") == admin_pw:
                    st.write(f"{waitlist_count()} inscription(s) enregistrée(s) sur ce serveur.")
                    if WAITLIST_FILE.exists():
                        st.download_button("Télécharger waitlist.csv", WAITLIST_FILE.read_bytes(), "waitlist.csv", "text/csv")


# ---------------------------------------------------------------------------
# Routage : accueil, liste d'attente, démo
# ---------------------------------------------------------------------------
if "view" not in st.session_state:
    st.session_state.view = "demo" if st.query_params.get("view") == "demo" else \
        "waitlist" if st.query_params.get("view") == "waitlist" else "landing"
if st.session_state.view == "landing":
    page_landing()
    st.stop()
if st.session_state.view == "waitlist":
    page_waitlist()
    st.stop()


# ---------------------------------------------------------------------------
# Barre latérale
# ---------------------------------------------------------------------------
PAGE_ICONS = {"LeadAssistant": "💬", "Tableau de bord": "🏠", "Campagnes": "🎯", "Prospects": "🏢", "Scoring": "📊",
              "Séquences": "✉️", "Appels": "📞", "Rapports": "📈", "Abonnement & crédits": "💳", "Profil": "👤"}
PAGES = ["LeadAssistant", "Tableau de bord", "Campagnes", "Prospects", "Scoring", "Séquences", "Appels", "Rapports", "Abonnement & crédits", "Profil"]
with st.sidebar:
    logo_button("logo_side")
    page = st.radio("Navigation", PAGES, key="page", label_visibility="collapsed", format_func=lambda p: f"{PAGE_ICONS[p]}  {p}")
    st.divider()
    plan = PLANS[st.session_state.plan]
    st.markdown(f"<div style='font-size:.85rem;color:{GRIS_TEXTE}'>Crédits</div>"
                f"<div style='font-size:1.6rem;font-weight:700;letter-spacing:-0.03em'>{fmt(st.session_state.credits)}</div>",
                unsafe_allow_html=True)
    st.progress(min(st.session_state.credits / plan["credits"], 1.0))
    st.markdown(f"<span class='cl-badge'>{st.session_state.plan} · {plan['prix']} DT/mois</span>", unsafe_allow_html=True)
    if has("multiclient"):
        st.selectbox("Espace client", ["Sfax Industrie Services", "Client · Agence Pixel", "Client · TransMed Fret"])
    st.write("")
    if st.button("Réinitialiser la démo", width="stretch"):
        init_state(force=True)
        st.rerun()
    if st.button("Retour au site", width="stretch"):
        st.session_state.view = "landing"
        st.rerun()

camp = st.session_state.campaigns[st.session_state.active_campaign]
initiales = "".join(w[0] for w in FULL_NAME.split()[:2]).upper()
with st.container(key="topbar"):
    t1, t2, t3, t4 = st.columns([0.9, 3.1, 1.2, 1.0], vertical_alignment="center")
    with t1:
        logo_button("logo_top")
    t2.markdown(
        f"<div class='cl-crumb'><span>Démo</span> › <b>{PAGE_ICONS[page]} {page}</b>"
        + (f" <span>· {camp['nom']}</span>" if page in ("Tableau de bord", "Prospects") else "") + "</div>",
        unsafe_allow_html=True,
    )
    t3.button("Liste d'attente", key="top_wait", type="tertiary", on_click=go, args=("waitlist",))
    t4.markdown(f"<div class='cl-user'>{FULL_NAME} · {st.session_state.plan}<div class='cl-avatar'>{initiales}</div></div>",
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# LeadAssistant : assistant conversationnel scripté (aucune IA externe)
# ---------------------------------------------------------------------------

TAILLES = {"1 à 9 salariés": (1, 9), "10 à 49 salariés": (10, 49), "50 à 199 salariés": (50, 199), "200 salariés et plus": (200, 500)}
VOLUMES = {"20 entreprises": 20, "40 entreprises": 40, "60 entreprises": 60, "100 entreprises": 100}
MOTS_SECTEURS = {
    "Emballage": ["emballage", "carton", "packag"], "Textile": ["textile", "confection", "habill", "denim"],
    "Mécanique": ["mecani", "usinage", "metal"], "Agroalimentaire": ["agro", "aliment", "huile", "olive", "datte", "conserve"],
    "Électricité": ["electri", "cable"], "Plasturgie": ["plast"], "BTP": ["btp", "construction", "batiment", "genie civil"],
    "Logistique": ["logist", "transport", "fret", "entrepot"], "Services numériques": ["numerique", "digital", "informatique", "web", "logiciel"],
    "Santé": ["sante", "medic", "pharma", "clinique"],
}
MOTS_ZONES = {"grand tunis": ["Tunis", "Ariana", "Ben Arous"], "sahel": ["Sousse", "Monastir", "Mahdia"], "cap bon": ["Nabeul"],
              "sud": ["Sfax", "Gabès"], "nord": ["Bizerte", "Tunis"]}
MOTS_FONCTIONS = {"Responsable achats": ["achat", "acheteur", "approvision"], "Directeur technique": ["techni", "production", "usine"],
                  "Responsable logistique": ["logist"], "Directrice administrative": ["admin", "daf", "financ"],
                  "Gérant": ["gerant", "patron", "proprietaire"], "Directeur général": ["general", "dg", "pdg", "direction", "ceo"]}
QUESTIONS = {
    "secteurs": "Quels secteurs visez-vous ? Choisissez-en un ou plusieurs, ou décrivez-les avec vos mots.",
    "villes": "Dans quelle zone ? Une ou plusieurs villes, ou une région comme « Sahel » ou « Grand Tunis ».",
    "taille": "Quelle taille d'entreprise ?",
    "fonction": "Qui voulez-vous joindre en priorité dans ces entreprises ?",
    "volume": "Combien d'entreprises voulez-vous ? Chaque fiche enrichie et vérifiée coûte 1 crédit.",
}
ORDRE = ["secteurs", "villes", "taille", "fonction", "volume", "confirm", "done"]


def norm(t: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(ch) != "Mn")


def la_reset() -> None:
    st.session_state.la_step = "secteurs"
    st.session_state.la_answers = {}
    st.session_state.la_round = st.session_state.get("la_round", 0) + 1
    st.session_state.la_msgs = [
        ("bot", f"Bonjour {DEMO_USER['prenom']} 👋 Je suis <b>LeadAssistant</b>. En cinq questions, je prépare votre recherche "
                "de prospects et je la lance pour vous."),
        ("bot", QUESTIONS["secteurs"]),
    ]


def la_say(role: str, text: str) -> None:
    st.session_state.la_msgs.append((role, text))


def la_parse(step: str, text: str):
    t = norm(text)
    nums = [int(n) for n in re.findall(r"\d+", t)]
    if step == "secteurs":
        if any(w in t for w in ["tous", "toutes", "tout"]):
            return list(SECTEURS)
        found = [s for s, kws in MOTS_SECTEURS.items() if any(k in t for k in kws) or norm(s) in t]
        return found or None
    if step == "villes":
        if any(w in t for w in ["toute la tunisie", "partout", "tout le pays", "toutes"]):
            return list(VILLES)
        found = [v for v in VILLES if norm(v) in t]
        for k, vs in MOTS_ZONES.items():
            if k in t:
                found += [v for v in vs if v not in found]
        return found or None
    if step == "taille":
        if len(nums) >= 2:
            return (min(nums[:2]), max(nums[:2]))
        if len(nums) == 1:
            n = nums[0]
            if "moins" in t:
                return (1, n)
            if "plus" in t:
                return (n, 500)
            return next(v for v in TAILLES.values() if v[0] <= n <= v[1]) if n <= 500 else (200, 500)
        for k, v in {"tpe": (1, 9), "petite": (10, 49), "moyenne": (50, 199), "pme": (10, 199), "grande": (200, 500)}.items():
            if k in t:
                return v
        return None
    if step == "fonction":
        for f, kws in MOTS_FONCTIONS.items():
            if any(k in t for k in kws):
                return f
        return None
    if step == "volume":
        if nums:
            return max(10, min(100, round(nums[0] / 10) * 10))
        return None
    if step == "confirm":
        if any(w in t for w in ["oui", "ok", "lance", "go", "vas-y", "vas y", "d'accord", "yes", "parfait"]):
            return True
        if any(w in t for w in ["non", "modif", "recommenc", "change"]):
            return False
        return None
    return None


def la_answer(step: str, value, label: str) -> None:
    """Enregistre la réponse de l'utilisateur et pose la question suivante."""
    a = st.session_state.la_answers
    la_say("user", _html.escape(label))
    if step == "secteurs":
        a["secteurs"] = value
        la_say("bot", f"Noté : {', '.join(value)}. " + QUESTIONS["villes"])
    elif step == "villes":
        a["villes"] = value
        txt = "toute la Tunisie" if len(value) == len(VILLES) else ", ".join(value)
        la_say("bot", f"Très bien, {txt}. " + QUESTIONS["taille"])
    elif step == "taille":
        a["taille"] = value
        la_say("bot", f"Entendu : de {value[0]} à {value[1]} salariés. " + QUESTIONS["fonction"])
    elif step == "fonction":
        a["fonction"] = value
        la_say("bot", f"Je mettrai en avant les contacts « {value} ». " + QUESTIONS["volume"]
               + f" Il vous reste <b>{fmt(st.session_state.credits)} crédits</b>.")
    elif step == "volume":
        if value > st.session_state.credits:
            la_say("bot", f"Il vous faut {value} crédits et il vous en reste {st.session_state.credits}. "
                          "Choisissez un volume plus petit, ou achetez un pack dans « Abonnement & crédits ».")
            return
        a["volume"] = value
        nom = f"{a['secteurs'][0]}{' +' + str(len(a['secteurs']) - 1) if len(a['secteurs']) > 1 else ''} · " \
              f"{a['villes'][0] if len(a['villes']) < len(VILLES) else 'Tunisie'} · {a['taille'][0]}-{a['taille'][1]} sal."
        a["nom"] = nom
        recap = (
            "Voici votre recherche. Je la lance ?"
            "<div class='la-recap'>"
            f"<span class='k'>Secteurs</span><span>{', '.join(a['secteurs'])}</span>"
            f"<span class='k'>Zone</span><span>{'Toute la Tunisie' if len(a['villes']) == len(VILLES) else ', '.join(a['villes'])}</span>"
            f"<span class='k'>Taille</span><span>{a['taille'][0]} à {a['taille'][1]} salariés</span>"
            f"<span class='k'>Contact visé</span><span>{a['fonction']}</span>"
            f"<span class='k'>Volume</span><span>{value} entreprises · {value} crédits</span>"
            "</div>"
        )
        la_say("bot", recap)
    elif step == "confirm":
        if value:
            st.session_state.la_step = "running"
            return
        la_reset()
        la_say("bot", "Pas de souci, on reprend depuis le début.")
        return
    st.session_state.la_step = ORDRE[ORDRE.index(step) + 1]
    st.session_state.la_round += 1


def la_run() -> None:
    a = st.session_state.la_answers
    box = st.empty()
    for msg in ["Je cherche dans le registre et les annuaires professionnels…", "Je lis les sites web des entreprises…",
                "Je retire les doublons…", "Je vérifie les téléphones et les e-mails…", "Je calcule les scores…"]:
        box.markdown(f"<div class='la-row bot'><div class='la-bubble'>⏳ {msg}</div></div>", unsafe_allow_html=True)
        time.sleep(0.5)
    box.empty()
    icp = {"secteurs": a["secteurs"], "villes": a["villes"], "taille": a["taille"], "fonction": a["fonction"]}
    newc = build_campaign(a["nom"], icp, a["volume"], random.randint(1, 10_000), True, st.session_state.next_id)
    newc["creee"] = date.today()
    st.session_state.next_id += a["volume"]
    st.session_state.campaigns.append(newc)
    st.session_state.active_campaign = len(st.session_state.campaigns) - 1
    spend(len(newc["companies"]), f"enrichissement « {a['nom']} »")
    st.session_state.feed.insert(0, ("à l'instant", f"💬 LeadAssistant : {a['volume']} entreprises trouvées pour « {a['nom']} »"))
    df = campaign_df(newc)
    hot = int((df["Score"] >= 80).sum())
    la_say("bot-wide",
           f"<b>C'est prêt.</b> J'ai trouvé {newc['trouvees']} entreprises, retiré {newc['doublons']} doublons et vérifié "
           f"{len(newc['companies'])} fiches ({len(newc['companies'])} crédits utilisés). "
           f"<b>{hot}</b> ont un score de 80 ou plus. Voici les meilleures :" + score_table_html(df, 5))
    la_say("bot", "Que voulez-vous faire maintenant ? Ouvrir les prospects, préparer une séquence de relance, ou lancer une autre recherche.")
    st.session_state.la_step = "done"


def goto(p: str) -> None:
    st.session_state.page = p


def page_assistant() -> None:
    if "la_step" not in st.session_state:
        la_reset()
    st.markdown(
        "<div class='la-head'><div class='ic'><img src='app/static/cleanlead_mark.png'></div>"
        "<div class='gx-title center small'>LeadAssistant<span class='g'>votre assistant de prospection</span></div>"
        "<div class='s'>Décrivez vos clients idéaux, je m'occupe de la recherche.</div></div>",
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([0.12, 1, 0.12])
    with mid:
        for role, text in st.session_state.la_msgs:
            if role == "bot-wide":
                st.markdown(f"<div class='la-row bot'><div class='la-bubble wide'>{text}</div></div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='la-row {role}'><div class='la-bubble'>{text}</div></div>", unsafe_allow_html=True)

        step = st.session_state.la_step
        if step == "running":
            la_run()
            st.rerun()
        k = f"la_{step}_{st.session_state.la_round}"
        st.write("")
        if step in ("secteurs", "villes"):
            opts = list(SECTEURS) if step == "secteurs" else VILLES + ["Toute la Tunisie"]
            sel = st.pills("Options", opts, selection_mode="multi", key=k, label_visibility="collapsed")
            if st.button("Valider", type="primary", key=k + "_ok", disabled=not sel):
                if "Toute la Tunisie" in sel:
                    sel = list(VILLES)
                la_answer(step, sel, ", ".join(sel) if len(sel) < len(VILLES) else "Toute la Tunisie")
                st.rerun()
        elif step in ("taille", "fonction", "volume"):
            opts = {"taille": list(TAILLES), "fonction": FONCTIONS, "volume": list(VOLUMES)}[step]
            sel = st.pills("Options", opts, key=k, label_visibility="collapsed")
            if sel:
                val = TAILLES[sel] if step == "taille" else VOLUMES[sel] if step == "volume" else sel
                la_answer(step, val, sel)
                st.rerun()
        elif step == "confirm":
            c1, c2, _ = st.columns([1, 1, 2])
            if c1.button("Lancer la recherche", type="primary", key=k + "_go", width="stretch"):
                la_answer("confirm", True, "Oui, lance la recherche")
                st.rerun()
            if c2.button("Modifier", key=k + "_no", width="stretch"):
                la_answer("confirm", False, "Je veux modifier")
                st.rerun()
        elif step == "done":
            c1, c2, c3 = st.columns(3)
            c1.button("Voir les prospects", type="primary", width="stretch", on_click=goto, args=("Prospects",))
            c2.button("Préparer une séquence", width="stretch", on_click=goto, args=("Séquences",))
            if c3.button("Nouvelle recherche", width="stretch"):
                la_reset()
                st.rerun()

    placeholder = {"secteurs": "Ex. : agroalimentaire et emballage", "villes": "Ex. : Sfax et le Sahel",
                   "taille": "Ex. : entre 20 et 100 salariés", "fonction": "Ex. : le responsable des achats",
                   "volume": "Ex. : 40", "confirm": "Répondez oui ou non", "done": "Écrivez « nouvelle recherche »"}.get(step, "")
    text = st.chat_input(placeholder or "Écrivez votre réponse…")
    if text:
        if step == "done":
            if "nouvelle" in norm(text) or "recherche" in norm(text):
                la_reset()
            elif "prospect" in norm(text):
                la_say("user", _html.escape(text)); la_say("bot", "Ouvrez « Prospects » dans le menu : la nouvelle campagne y est sélectionnée.")
            else:
                la_say("user", _html.escape(text)); la_say("bot", "Je peux lancer une nouvelle recherche : écrivez « nouvelle recherche ».")
            st.rerun()
        val = la_parse(step, text)
        if val is None:
            la_say("user", _html.escape(text))
            la_say("bot", "Je n'ai pas bien compris 🙂 Choisissez une option ci-dessus ou reformulez. " + QUESTIONS.get(step, ""))
        else:
            la_answer(step, val, text)
        st.rerun()


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def page_dashboard() -> None:
    eyebrow("Tableau de bord")
    title(f"Bonjour {DEMO_USER['prenom']},", "voici votre prospection.")
    camp = st.session_state.campaigns[st.session_state.active_campaign]
    df = campaign_df(camp)
    kpis([
        (fmt(camp["trouvees"]), "entreprises trouvées"),
        (fmt(int(df["Enrichi"].sum())), "enrichies"),
        (fmt(camp["doublons"]), "doublons retirés"),
        (fmt(int((df["Score"] >= 80).sum())), "score de 80 et plus"),
    ])
    st.write("")
    left, right = st.columns([2, 1], gap="large")
    with left:
        st.markdown("#### Meilleurs prospects")
        st.markdown(score_table_html(df, 7), unsafe_allow_html=True)
        st.markdown("<div class='cl-note' style='margin-top:8px'>Entreprises fictives, pour illustration</div>", unsafe_allow_html=True)
    with right:
        st.markdown("#### Activité récente")
        feed = "".join(f"<div>{m}<br><span class='t'>{t}</span></div>" for t, m in st.session_state.feed[:7])
        st.markdown(f"<div class='cl-feed'>{feed}</div>", unsafe_allow_html=True)
    st.write("")
    adf = all_df()
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Pipeline commercial")
        counts = adf["Statut"].value_counts().reindex(STATUTS, fill_value=0).reset_index()
        counts.columns = ["Statut", "Entreprises"]
        ch = alt.Chart(counts).mark_bar(cornerRadiusEnd=3).encode(
            y=alt.Y("Statut:N", sort=STATUTS, title=None),
            x=alt.X("Entreprises:Q", title=None),
            color=alt.Color("Statut:N", scale=alt.Scale(domain=STATUTS, range=[BLEU_CLAIR, BLEU_MOYEN, BLEU, BLEU_FONCE, "#C9CDD3"]), legend=None),
            tooltip=["Statut", "Entreprises"],
        ).properties(height=220)
        st.altair_chart(theme_chart(ch), width="stretch")
    with c2:
        st.markdown("#### Temps gagné ce mois-ci")
        kpis([("31 h", "de recherche manuelle évitées"), ("6", "rendez-vous obtenus"), ("9", "réponses aux séquences")])
        st.markdown("<div class='cl-note' style='margin-top:10px'>Estimation : 7 minutes de recherche par fiche trouvée et enrichie à la main.</div>", unsafe_allow_html=True)


def page_campaigns() -> None:
    eyebrow("Découverte")
    title("Campagnes", "de prospection.")
    rows = []
    for camp in st.session_state.campaigns:
        df = campaign_df(camp)
        rows.append({
            "Campagne": camp["nom"], "Créée le": camp["creee"].strftime("%d/%m/%Y"),
            "Trouvées": camp["trouvees"], "Doublons retirés": camp["doublons"],
            "Enrichies": int(df["Enrichi"].sum()), "Score ≥ 80": int((df["Score"] >= 80).sum()),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    names = [c["nom"] for c in st.session_state.campaigns]
    idx = st.selectbox("Campagne active", range(len(names)), format_func=lambda i: names[i], index=st.session_state.active_campaign)
    st.session_state.active_campaign = idx

    st.divider()
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    st.markdown("### Nouvelle campagne : décrivez votre client idéal")
    with st.form("new_campaign"):
        c1, c2 = st.columns(2)
        with c1:
            nom = st.text_input("Nom de la campagne", "Agroalimentaire export · Sahel")
            secteurs = st.multiselect("Secteurs", list(SECTEURS), default=["Agroalimentaire", "Emballage"])
            villes = st.multiselect("Zone", VILLES, default=["Sousse", "Monastir", "Mahdia", "Sfax"])
        with c2:
            taille = st.slider("Taille (salariés)", 1, 200, (10, 99))
            volume = st.select_slider("Nombre d'entreprises à rechercher", [20, 40, 60, 80, 100], value=40)
            auto = st.checkbox("Enrichir automatiquement les résultats (1 crédit par entreprise)", value=has("enrichissement"), disabled=not has("enrichissement"))
            if not has("enrichissement"):
                st.caption("🔒 Enrichissement disponible à partir de Growth.")
        go = st.form_submit_button("Lancer la recherche", type="primary")
    if go:
        if not secteurs or not villes:
            st.warning("Choisissez au moins un secteur et une zone.")
            return
        cost = volume if auto else 0
        if cost and st.session_state.credits < cost:
            st.error(f"Il vous faut {cost} crédits, vous en avez {st.session_state.credits}.")
            return
        bar = st.progress(0.0, "Recherche dans le registre et les annuaires professionnels…")
        steps = ["Recherche dans le registre et les annuaires professionnels…", "Lecture des sites web…",
                 "Dédoublonnage…", "Vérification des coordonnées…" if auto else "Préparation des fiches…", "Calcul des scores…"]
        for i, s in enumerate(steps):
            bar.progress((i + 1) / len(steps), s)
            time.sleep(0.45)
        icp = {"secteurs": secteurs, "villes": villes, "taille": taille}
        newc = build_campaign(nom, icp, volume, random.randint(1, 10_000), auto, st.session_state.next_id)
        newc["creee"] = date.today()
        st.session_state.next_id += volume
        st.session_state.campaigns.append(newc)
        st.session_state.active_campaign = len(st.session_state.campaigns) - 1
        if cost:
            spend(len(newc["companies"]), f"enrichissement « {nom} »")
        st.session_state.feed.insert(0, ("à l'instant", f"✨ {volume} entreprises trouvées pour « {nom} » ({newc['doublons']} doublons retirés)"))
        st.session_state.flash = f"Campagne créée : {len(newc['companies'])} entreprises uniques, {newc['doublons']} doublons retirés. Ouvrez « Prospects » pour les voir."
        st.rerun()


def company_card(c: dict, score: int, icp: dict) -> None:
    def row(k, v, ok=False):
        return f"<div class='cl-row'><span class='k'>{k}</span><span class='{'ok' if ok else ''}'>{v}</span></div>"

    hidden = "🔒 à enrichir"
    html = f"<div class='cl-card'><h4>{c['Entreprise']}</h4><div class='sub'>Score {score} · " + (
        "profil client idéal" if score >= 80 else "bon potentiel" if score >= 65 else "à qualifier") + "</div>"
    html += row("Secteur", c["Secteur"]) + row("Ville", c["Ville"]) + row("Effectif", f"{c['Effectif']} salariés")
    html += row("Contact", f"{c['Contact']} · {c['Fonction']}" if c["Enrichi"] else hidden)
    html += row("Site web", (c["Site web"] + (" · vérifié" if c["Site vérifié"] else "")) if c["Enrichi"] else hidden, c["Site vérifié"])
    html += row("Téléphone", (c["Téléphone"] + (" · vérifié" if c["Tél. vérifié"] else " · non vérifié")) if c["Enrichi"] else hidden, c["Tél. vérifié"])
    html += row("E-mail", (c["E-mail"] + (" · vérifié" if c["E-mail vérifié"] else " · non vérifié")) if c["Enrichi"] else hidden, c["E-mail vérifié"])
    html += row("Source", c["Source"]) + row("Mise à jour", f"il y a {c['MAJ (jours)']} jours") + row("Signal", c["Signal"])
    html += row("Statut", f"<span class='cl-badge'>{c['Statut']}</span>") + "</div>"
    st.markdown(html, unsafe_allow_html=True)
    with st.expander("Pourquoi ce score ?"):
        for k, v in score_detail(c, icp, st.session_state.weights):
            st.markdown(f"- **{k}** : {v}")


def page_prospects() -> None:
    eyebrow("Prospects")
    names = [c["nom"] for c in st.session_state.campaigns]
    top = st.columns([2, 1, 1])
    idx = top[0].selectbox("Campagne", range(len(names)), format_func=lambda i: names[i], index=st.session_state.active_campaign)
    st.session_state.active_campaign = idx
    camp = st.session_state.campaigns[idx]
    smin = top[1].slider("Score minimum", 0, 100, 0, 5)
    statut = top[2].multiselect("Statut", STATUTS, default=[], placeholder="Tous les statuts")
    df = campaign_df(camp)
    kpis([
        (fmt(camp["trouvees"]), "entreprises trouvées"), (fmt(int(df["Enrichi"].sum())), "enrichies"),
        (fmt(camp["doublons"]), "doublons retirés"), (fmt(int((df["Score"] >= 80).sum())), "score de 80 et plus"),
    ])
    st.write("")
    view = df[df["Score"] >= smin]
    if statut:
        view = view[view["Statut"].isin(statut)]
    left, right = st.columns([1.6, 1])
    with left:
        st.caption("Cliquez sur une ligne pour ouvrir la fiche.")
        sel = st.dataframe(
            view[["Entreprise", "Secteur", "Ville", "Statut", "Score"]],
            hide_index=True, width="stretch", height=440,
            on_select="rerun", selection_mode="single-row",
            column_config={
                "Entreprise": st.column_config.TextColumn(width="medium"),
                "Secteur": st.column_config.TextColumn(width="small"),
                "Ville": st.column_config.TextColumn(width="small"),
                "Statut": st.column_config.TextColumn(width="small"),
                "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d", width="small"),
            },
        )
        b1, b2, b3 = st.columns(3)
        export = view[["Entreprise", "Secteur", "Ville", "Effectif", "Site web", "Téléphone", "E-mail", "Source", "Score", "Statut"]].copy()
        for col in ["Site web", "Téléphone", "E-mail"]:
            export.loc[~view["Enrichi"], col] = ""
        b1.download_button("Exporter en CSV", export.to_csv(index=False, sep=";").encode("utf-8-sig"),
                           file_name="cleanlead_prospects.csv", mime="text/csv", width="stretch")
        to_enrich = view[~view["Enrichi"]]
        if has("enrichissement"):
            if b2.button(f"Enrichir tout ({len(to_enrich)} cr.)", width="stretch", disabled=to_enrich.empty):
                if spend(len(to_enrich), f"enrichissement de {len(to_enrich)} fiches"):
                    rng = random.Random()
                    for cid in to_enrich["id"]:
                        c = find_company(int(cid))
                        c.update({"Enrichi": True, "Site vérifié": rng.random() > .05, "Tél. vérifié": rng.random() > .12, "E-mail vérifié": rng.random() > .18})
                    st.rerun()
        else:
            b2.button("🔒 Enrichir (Growth)", disabled=True, width="stretch")
        hot = view[view["Score"] >= 80]
        if b3.button(f"≥ 80 → appels ({len(hot)})", width="stretch", disabled=not has("appels") or hot.empty):
            for cid in hot["id"]:
                if int(cid) not in st.session_state.call_list:
                    st.session_state.call_list.append(int(cid))
            st.toast(f"{len(hot)} entreprises ajoutées à la liste d'appels")
    with right:
        rows = sel.selection.rows if sel and sel.selection else []
        r = view.iloc[rows[0]] if rows else (view.iloc[0] if not view.empty else None)
        if r is None:
            st.info("Aucun prospect ne correspond aux filtres.")
            return
        c = find_company(int(r["id"]))
        company_card(c, int(r["Score"]), camp["icp"])
        a1, a2, a3 = st.columns(3)
        if not c["Enrichi"]:
            if a1.button("Enrichir (1 cr.)", type="primary", width="stretch", disabled=not has("enrichissement")):
                if spend(1, f"enrichissement {c['Entreprise']}"):
                    rng = random.Random()
                    c.update({"Enrichi": True, "Site vérifié": True, "Tél. vérifié": rng.random() > .1, "E-mail vérifié": rng.random() > .15})
                    st.rerun()
        else:
            if a1.button("Appeler", type="primary", width="stretch", disabled=not has("appels")):
                if c["id"] not in st.session_state.call_list:
                    st.session_state.call_list.insert(0, c["id"])
                st.toast(f"{c['Entreprise']} ajoutée en tête de la liste d'appels")
        if a2.button("Séquence", width="stretch", disabled=not (has("sequences") and c["Enrichi"])):
            seq = st.session_state.sequences[0]
            seq["inscrits"] += 1
            if c["Statut"] == "Nouveau":
                c["Statut"] = "Contacté"
            st.session_state.feed.insert(0, ("à l'instant", f"✉️ {c['Entreprise']} inscrite à la séquence « {seq['nom']} »"))
            st.toast(f"Inscrite à « {seq['nom']} »")
        key = f"st_{c['id']}"
        st.session_state[key] = c["Statut"]

        def _set_statut(comp=c, k=key):
            comp["Statut"] = st.session_state[k]

        a3.selectbox("Statut", STATUTS, label_visibility="collapsed", key=key, on_change=_set_statut)


def page_scoring() -> None:
    eyebrow("Scoring")
    title("Un score de pertinence", "que l'on comprend.")
    st.write("Chaque entreprise reçoit une note sur 100 selon votre profil client idéal. Ajustez le poids de chaque critère : les classements se mettent à jour immédiatement dans toute l'application.")
    w = st.session_state.weights
    c1, c2 = st.columns([1, 1.3])
    with c1:
        labels = {"secteur": "Secteur dans le profil", "zone": "Zone géographique", "taille": "Taille d'entreprise",
                  "qualite": "Qualité des données (vérifiées)", "signaux": "Signaux d'achat (recrutement, export…)"}
        for k, lab in labels.items():
            w[k] = st.slider(lab, 0, 50, w[k], 5, key=f"w_{k}")
        if st.button("Revenir aux poids par défaut"):
            st.session_state.weights = dict(DEFAULT_WEIGHTS)
            for k in DEFAULT_WEIGHTS:
                st.session_state.pop(f"w_{k}", None)
            st.rerun()
    with c2:
        wd = pd.DataFrame({"Critère": [labels[k].split(" (")[0] for k in w], "Poids": list(w.values())})
        ch = alt.Chart(wd).mark_arc(innerRadius=60).encode(
            theta="Poids:Q",
            color=alt.Color("Critère:N", scale=alt.Scale(range=SCORE_COLORS), legend=alt.Legend(orient="right")),
            tooltip=["Critère", "Poids"],
        ).properties(height=240)
        st.altair_chart(theme_chart(ch), width="stretch")
        df = campaign_df(st.session_state.campaigns[st.session_state.active_campaign])
        hist = alt.Chart(df).mark_bar(color=BLEU, cornerRadiusEnd=2).encode(
            x=alt.X("Score:Q", bin=alt.Bin(step=10), title="Score"), y=alt.Y("count():Q", title="Entreprises"),
        ).properties(height=180, title="Répartition des scores · campagne active")
        st.altair_chart(theme_chart(hist), width="stretch")
    st.markdown("#### Nouveau classement")
    st.markdown(score_table_html(df, 6), unsafe_allow_html=True)


def page_sequences() -> None:
    eyebrow("Relances automatiques")
    title("Séquences", "de relance automatiques.")
    if not has("sequences"):
        lock("sequences", "Les séquences de relance")
        return
    seqs = st.session_state.sequences
    tot = {k: sum(s[k] for s in seqs) for k in ["inscrits", "envoyes", "ouverts", "reponses", "rdv"]}
    kpis([(fmt(tot["inscrits"]), "prospects inscrits"), (fmt(tot["envoyes"]), "e-mails envoyés"),
          (f"{100 * tot['ouverts'] / max(tot['envoyes'], 1):.0f} %", "taux d'ouverture"),
          (f"{100 * tot['reponses'] / max(tot['envoyes'], 1):.0f} %", "taux de réponse"), (fmt(tot["rdv"]), "rendez-vous")])
    st.write("")
    i = st.radio("Séquence", range(len(seqs)), format_func=lambda j: ("🔵 " if seqs[j]["active"] else "⏸️ ") + seqs[j]["nom"], horizontal=True)
    s = seqs[i]
    c1, c2 = st.columns([1, 1.2])
    with c1:
        s["active"] = st.toggle("Séquence active", s["active"], key=f"act_{i}")
        st.markdown("#### Étapes")
        for j, (jour, canal, titre, _) in enumerate(s["etapes"]):
            icon = "✉️" if canal == "E-mail" else "📞"
            st.markdown(f"<div class='cl-step'><div class='n'>{j + 1}</div><div><b>{jour} · {icon} {titre}</b><br><span class='cl-note'>{canal}</span></div></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='cl-note'>Les relances s'arrêtent automatiquement dès qu'un prospect répond. Jour de séquence simulé : J{s['jour']}.</div>", unsafe_allow_html=True)
        st.write("")
        if st.button("▶ Simuler une journée d'envoi", type="primary", disabled=not s["active"]):
            rng = random.Random()
            env = rng.randint(6, 14)
            ouv = rng.randint(env // 3, int(env * 0.7))
            rep = rng.randint(0, max(1, ouv // 4))
            rdv = rng.randint(0, rep)
            s.update({"jour": s["jour"] + 1, "envoyes": s["envoyes"] + env, "ouverts": s["ouverts"] + ouv,
                      "reponses": s["reponses"] + rep, "rdv": s["rdv"] + rdv})
            st.session_state.feed.insert(0, ("à l'instant", f"✉️ « {s['nom']} » : {env} e-mails envoyés, {ouv} ouverts, {rep} réponse(s), {rdv} RDV"))
            st.toast(f"{env} e-mails envoyés · {rep} réponse(s)")
            st.rerun()
        if not s["active"]:
            st.caption("Activez la séquence pour simuler des envois.")
    with c2:
        st.markdown("#### Aperçu personnalisé")
        df = all_df()
        pool = df[df["Enrichi"]].head(15)
        pick = st.selectbox("Prospect", pool["Entreprise"].tolist())
        step = st.selectbox("Étape", range(len(s["etapes"])), format_func=lambda j: f"{s['etapes'][j][0]} · {s['etapes'][j][2]}")
        r = pool[pool["Entreprise"] == pick].iloc[0]
        txt = s["etapes"][step][3].format(
            contact=r["Contact"].split()[0], entreprise=r["Entreprise"], expediteur=FULL_NAME,
            societe=DEMO_USER["societe"].replace(" (fictive)", ""), benefice="réduire leurs coûts de maintenance industrielle",
        )
        with st.container(border=True):
            if s["etapes"][step][1] == "E-mail":
                st.markdown(f"**À :** {r['Contact']} &lt;{r['E-mail']}&gt;  \n**Objet :** {s['etapes'][step][2]} · {r['Entreprise']}")
            else:
                st.markdown(f"**Tâche d'appel :** {r['Téléphone']}")
            st.text(txt)
        st.markdown("<div class='cl-note'>Variables disponibles : {contact}, {entreprise}, {expediteur}, {societe}. Envois simulés : aucun e-mail n'est réellement envoyé.</div>", unsafe_allow_html=True)
        perf = pd.DataFrame({"Étape": ["Envoyés", "Ouverts", "Réponses", "Rendez-vous"],
                             "Nombre": [s["envoyes"], s["ouverts"], s["reponses"], s["rdv"]]})
        ch = alt.Chart(perf).mark_bar(cornerRadiusEnd=3).encode(
            x=alt.X("Nombre:Q", title=None), y=alt.Y("Étape:N", sort=None, title=None),
            color=alt.Color("Étape:N", scale=alt.Scale(range=[BLEU_CLAIR, BLEU_MOYEN, BLEU, BLEU_FONCE]), legend=None),
        ).properties(height=160)
        st.altair_chart(theme_chart(ch), width="stretch")
    with st.expander("➕ Créer une séquence"):
        with st.form("new_seq"):
            nom = st.text_input("Nom", "Relance devis non signés")
            j2 = st.number_input("Relance e-mail après (jours)", 1, 15, 3)
            j3 = st.number_input("Appel après (jours)", 1, 30, 7)
            if st.form_submit_button("Créer", type="primary"):
                seqs.append({"nom": nom, "active": True, "jour": 0, "inscrits": 0, "envoyes": 0, "ouverts": 0, "reponses": 0, "rdv": 0,
                             "etapes": [("J0", "E-mail", "Premier message", s["etapes"][0][3]),
                                        (f"J{j2}", "E-mail", "Relance", seqs[0]["etapes"][1][3]),
                                        (f"J{j3}", "Appel", "Appel", seqs[0]["etapes"][2][3])]})
                st.toast(f"Séquence « {nom} » créée")
                st.rerun()


def page_calls() -> None:
    eyebrow("Appels")
    title("Liste d'appels", "du jour.")
    if not has("appels"):
        lock("appels", "La liste d'appels et le suivi")
        return
    if not st.session_state.call_list:
        df = all_df()
        st.session_state.call_list = df[(df["Enrichi"]) & (df["Statut"].isin(["Nouveau", "Contacté"]))].head(8)["id"].astype(int).tolist()
    items = [find_company(cid) for cid in st.session_state.call_list]
    items = [c for c in items if c]
    done = sum(1 for c in items if c["Statut"] in ("Rendez-vous", "Gagné", "Perdu"))
    kpis([(str(len(items)), "appels prévus"), (str(done), "traités"), (str(sum(c["Statut"] == "Rendez-vous" for c in items)), "rendez-vous fixés")])
    st.write("")
    for c in items:
        with st.container(border=True):
            a, b, d = st.columns([2.2, 1.6, 1.4])
            a.markdown(f"**{c['Entreprise']}**  \n<span class='cl-note'>{c['Contact']} · {c['Fonction']} · {c['Ville']}</span>", unsafe_allow_html=True)
            b.markdown(f"📞 {c['Téléphone']}  \n<span class='cl-note'>{'standard vérifié' if c['Tél. vérifié'] else 'non vérifié'}</span>", unsafe_allow_html=True)
            res = d.selectbox("Résultat", ["—", "Pas de réponse", "À rappeler", "Rendez-vous fixé", "Pas intéressé"], key=f"call_{c['id']}", label_visibility="collapsed")
            if res == "Rendez-vous fixé" and c["Statut"] != "Rendez-vous":
                c["Statut"] = "Rendez-vous"
                st.session_state.feed.insert(0, ("à l'instant", f"📞 Rendez-vous fixé avec {c['Entreprise']}"))
                st.rerun()
            elif res == "Pas intéressé" and c["Statut"] != "Perdu":
                c["Statut"] = "Perdu"
                st.rerun()
            elif res in ("Pas de réponse", "À rappeler") and c["Statut"] == "Nouveau":
                c["Statut"] = "Contacté"
                st.rerun()
    if st.button("Vider la liste"):
        st.session_state.call_list = []
        st.rerun()


def page_reports() -> None:
    eyebrow("Reporting")
    title("Rapports", "d'équipe.")
    if not has("rapports"):
        lock("rapports", "Le reporting d'équipe")
        return
    rng = random.Random(42)
    weeks = [(date.today() - timedelta(weeks=k)).strftime("S%V") for k in range(11, -1, -1)]
    act = pd.DataFrame([{"Semaine": wk, "Commercial": who, "Activité": typ, "Nombre": rng.randint(lo, hi) + k // 2}
                        for k, wk in enumerate(weeks)
                        for who in ["Imed", "Yasmine", "Bilel"]
                        for typ, lo, hi in [("Appels", 8, 22), ("E-mails", 15, 40)]])
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Leads enrichis par semaine")
        leads = pd.DataFrame({"Semaine": weeks, "Leads": [rng.randint(20, 45) + 6 * k for k in range(12)]})
        ch = alt.Chart(leads).mark_area(line={"color": BLEU_FONCE}, color=alt.Gradient(
            gradient="linear", stops=[alt.GradientStop(color=BLEU_PALE, offset=0), alt.GradientStop(color=BLEU_MOYEN, offset=1)], x1=1, x2=1, y1=1, y2=0)
        ).encode(x=alt.X("Semaine:N", sort=None, title=None), y=alt.Y("Leads:Q", title=None), tooltip=["Semaine", "Leads"]).properties(height=240)
        st.altair_chart(theme_chart(ch), width="stretch")
    with c2:
        st.markdown("#### Activité par commercial (12 semaines)")
        agg = act.groupby(["Commercial", "Activité"], as_index=False)["Nombre"].sum()
        ch = alt.Chart(agg).mark_bar(cornerRadiusEnd=2).encode(
            x=alt.X("Nombre:Q", title=None), y=alt.Y("Commercial:N", title=None),
            color=alt.Color("Activité:N", scale=alt.Scale(range=[BLEU_FONCE, BLEU_CLAIR]), legend=alt.Legend(orient="bottom")),
            tooltip=["Commercial", "Activité", "Nombre"],
        ).properties(height=240)
        st.altair_chart(theme_chart(ch), width="stretch")
    adf = all_df()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Score moyen par secteur")
        sec = adf.groupby("Secteur", as_index=False)["Score"].mean().sort_values("Score", ascending=False)
        ch = alt.Chart(sec).mark_bar(color=BLEU, cornerRadiusEnd=2).encode(
            x=alt.X("Score:Q", title=None, scale=alt.Scale(domain=[0, 100])), y=alt.Y("Secteur:N", sort="-x", title=None),
            tooltip=["Secteur", alt.Tooltip("Score:Q", format=".0f")]).properties(height=260)
        st.altair_chart(theme_chart(ch), width="stretch")
    with c4:
        st.markdown("#### Taux de conversion")
        n = len(adf)
        contact = int(adf["Statut"].isin(["Contacté", "Rendez-vous", "Gagné", "Perdu"]).sum())
        rdv = int(adf["Statut"].isin(["Rendez-vous", "Gagné"]).sum())
        won = int((adf["Statut"] == "Gagné").sum())
        kpis([(f"{100 * contact / n:.0f} %", "des leads contactés"), (f"{100 * rdv / max(contact, 1):.0f} %", "contact → rendez-vous"),
              (f"{100 * won / max(rdv, 1):.0f} %", "rendez-vous → client")])
        st.write("")
        st.download_button("Télécharger le rapport (CSV)", act.to_csv(index=False, sep=";").encode("utf-8-sig"),
                           "cleanlead_rapport_equipe.csv", "text/csv")


def page_billing() -> None:
    eyebrow("Abonnement & crédits")
    title("Un abonnement simple,", "de l'indépendant à l'agence.")
    plan = PLANS[st.session_state.plan]
    kpis([(st.session_state.plan, "offre actuelle"), (f"{plan['prix']} DT", "par mois, HT"),
          (fmt(st.session_state.credits), f"crédits restants sur {fmt(plan['credits'])} inclus"), ("01/01/2027", "prochain renouvellement")])
    st.write("")
    cols = st.columns(4)
    for col, (name, p) in zip(cols, PLANS.items()):
        cur = name == st.session_state.plan
        feats = "".join(f"<li>{f}</li>" for f in p["features"])
        col.markdown(
            f"<div class='cl-plan {'current' if cur else ''}'><div class='name'>{name}</div>"
            f"<div class='price'>{p['prix']} DT <small>/mois HT</small></div><div class='target'>{p['cible']}</div><ul>{feats}</ul></div>",
            unsafe_allow_html=True,
        )
        if cur:
            col.button("Offre actuelle", key=f"pl_{name}", disabled=True, width="stretch")
        elif col.button("Choisir " + name, key=f"pl_{name}", width="stretch", type="primary" if p["niveau"] > plan["niveau"] else "secondary"):
            change_plan(name)
            st.rerun()
    st.markdown("<div class='cl-note' style='margin-top:8px'>Prix HT, TVA 19 % en sus · essai gratuit de 14 jours · sans engagement · factures émises à l'entreprise.</div>", unsafe_allow_html=True)
    st.divider()
    c1, c2 = st.columns([1, 1.4])
    with c1:
        st.markdown("#### Recharger des crédits")
        st.markdown(f"1 crédit = 1 fiche enrichie et vérifiée (site, téléphone, e-mail). Pack de **{PACK_CREDITS} crédits à {PACK_PRIX} DT HT**.")
        q = st.number_input("Nombre de packs", 1, 10, 1)
        ht = q * PACK_PRIX
        st.markdown(f"Total : **{ht} DT HT** · {ht * (1 + TVA):.2f} DT TTC")
        if st.button("Acheter (paiement simulé)", type="primary"):
            st.session_state.credits += q * PACK_CREDITS
            st.session_state.invoices.insert(0, {"N°": f"CL-2026-{1200 + len(st.session_state.invoices)}", "Date": date.today().strftime("%d/%m/%Y"),
                                                 "Libellé": f"{q} pack(s) de {PACK_CREDITS} crédits", "HT (DT)": float(ht), "Statut": "Payée"})
            st.session_state.feed.insert(0, ("à l'instant", f"💳 {q * PACK_CREDITS} crédits ajoutés"))
            st.toast(f"+{q * PACK_CREDITS} crédits")
            st.rerun()
        st.toggle("Recharge automatique sous 100 crédits", value=True)
        st.caption("Démo : aucun paiement réel, aucune donnée bancaire demandée.")
        st.markdown("#### Moyen de paiement")
        st.markdown("<div class='cl-card'>💳 Carte professionnelle •••• 0000 (fictive)<br><span class='cl-note'>Facturation : " + DEMO_USER["societe"] + "</span></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("#### Factures")
        inv = pd.DataFrame(st.session_state.invoices)
        inv["TTC (DT)"] = (inv["HT (DT)"] * (1 + TVA)).round(2)
        st.dataframe(inv, hide_index=True, width="stretch",
                     column_config={"HT (DT)": st.column_config.NumberColumn(format="%.2f"), "TTC (DT)": st.column_config.NumberColumn(format="%.2f")})
        st.markdown("#### Consommation de crédits (30 jours)")
        rng = random.Random(5)
        use = pd.DataFrame({"Jour": pd.date_range(end=pd.Timestamp(date.today()), periods=30), "Crédits": [rng.randint(0, 35) for _ in range(30)]})
        ch = alt.Chart(use).mark_bar(color=BLEU_MOYEN, cornerRadiusEnd=2).encode(
            x=alt.X("Jour:T", title=None, axis=alt.Axis(format="%d/%m")), y=alt.Y("Crédits:Q", title=None), tooltip=["Jour:T", "Crédits"]).properties(height=180)
        st.altair_chart(theme_chart(ch), width="stretch")


def page_profile() -> None:
    eyebrow("Profil")
    title(FULL_NAME, "profil et préférences.")
    c1, c2 = st.columns([1, 1])
    with c1:
        st.markdown("#### Compte")
        rows = [("Fonction", DEMO_USER["fonction"]), ("Société", DEMO_USER["societe"]), ("E-mail", DEMO_USER["email"]),
                ("Téléphone", DEMO_USER["tel"]), ("Ville", DEMO_USER["ville"]), ("Client depuis", DEMO_USER["membre_depuis"]),
                ("Offre", f"{st.session_state.plan} · {PLANS[st.session_state.plan]['prix']} DT/mois HT")]
        st.markdown("<div class='cl-card'>" + "".join(f"<div class='cl-row'><span class='k'>{k}</span><span>{v}</span></div>" for k, v in rows) + "</div>", unsafe_allow_html=True)
        st.markdown("#### Profil client idéal enregistré")
        icp = st.session_state.campaigns[0]["icp"]
        st.markdown(f"- **Secteurs** : {', '.join(icp['secteurs'])}\n- **Zone** : {', '.join(icp['villes'])}\n- **Taille** : {icp['taille'][0]} à {icp['taille'][1]} salariés")
    with c2:
        st.markdown("#### Équipe")
        users = PLANS[st.session_state.plan]["users"]
        st.dataframe(pd.DataFrame(DEMO_USER["equipe"], columns=["Membre", "Rôle", "Statut"]), hide_index=True, width="stretch")
        st.caption(f"{len(DEMO_USER['equipe'])} utilisateurs sur {users} inclus dans l'offre {st.session_state.plan}.")
        st.markdown("#### Préférences")
        st.selectbox("Langue", ["Français", "العربية (bientôt)", "English (bientôt)"])
        st.toggle("Résumé hebdomadaire par e-mail", value=True)
        st.toggle("Alerte quand un prospect répond", value=True)
        st.markdown("#### Données et conformité")
        st.markdown("<div class='cl-note'>CleanLead ne traite que des données professionnelles d'entreprises, issues de sources autorisées, "
                    "datées et sourcées. Conformité loi 2004-63 (INPDP) et RGPD : droit d'opposition, journal des sources, suppression sur demande.</div>",
                    unsafe_allow_html=True)


{
    "LeadAssistant": page_assistant,
    "Tableau de bord": page_dashboard,
    "Campagnes": page_campaigns,
    "Prospects": page_prospects,
    "Scoring": page_scoring,
    "Séquences": page_sequences,
    "Appels": page_calls,
    "Rapports": page_reports,
    "Abonnement & crédits": page_billing,
    "Profil": page_profile,
}[page]()

# Navigation précédente / suivante en bas de chaque écran
_i = PAGES.index(page)
st.write("")
st.divider()
n1, _, n2 = st.columns([1, 2, 1])
if _i > 0:
    n1.button(f"← {PAGES[_i - 1]}", key="nav_prev", on_click=goto, args=(PAGES[_i - 1],), width="stretch")
if _i < len(PAGES) - 1:
    n2.button(f"{PAGES[_i + 1]} →", key="nav_next", type="primary", on_click=goto, args=(PAGES[_i + 1],), width="stretch")

st.markdown("<div class='cl-note' style='margin-top:40px;text-align:center'>CleanLead · démo de présentation · toutes les entreprises et données sont fictives · aucun service externe appelé</div>", unsafe_allow_html=True)
