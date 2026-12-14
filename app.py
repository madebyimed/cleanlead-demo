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
VERT_FONCE = "#004225"
VERT = "#2C6B4D"
VERT_MOYEN = "#4F8F6D"
VERT_CLAIR = "#8DBBA3"
MENTHE = "#DCECE4"
GRIS_FOND = "#F5F5F7"
GRIS_TEXTE = "#6E6E73"
ENCRE = "#1D1D1F"
ACCENT = "#0A7B4F"
OR = "#B8860B"
SCORE_COLORS = [VERT_FONCE, VERT, VERT_MOYEN, VERT_CLAIR, MENTHE]

st.set_page_config(
    page_title="CleanLead · Démo",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = f"""
<style>
:root {{ --font: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", Inter, "Helvetica Neue", Arial, sans-serif; }}
html, body, [class*="css"], .stMarkdown, button, input, textarea, select, [data-testid="stSidebar"] {{
    font-family: var(--font) !important; -webkit-font-smoothing: antialiased; }}
.stApp {{ background: #F5F5F7; }}
.block-container {{ padding-top: 3.2rem; max-width: 1280px; }}
h1, h2, h3, h4 {{ color: {ENCRE} !important; font-family: var(--font) !important; font-weight: 700 !important; letter-spacing: -0.022em; }}
h2 {{ font-size: 2.3rem !important; }}
p, li {{ color: {ENCRE}; }}
/* Barre latérale translucide */
[data-testid="stSidebar"] {{ background: rgba(255,255,255,.72); backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px); border-right: 1px solid rgba(0,0,0,.06); }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 8px 12px; border-radius: 10px; margin-bottom: 2px; width: 100%; transition: background .15s; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(0,0,0,.04); }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{ background: #E8E8ED; font-weight: 600; }}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child:not([data-testid="stMarkdownContainer"]) {{ display: none !important; }}
/* Boutons en pilule */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{ border-radius: 980px !important; padding: 6px 20px;
    font-weight: 500; transition: all .15s; }}
.stButton > button[kind="primary"], .stDownloadButton > button, .stFormSubmitButton > button {{ background: {VERT_FONCE}; border: none; color: white; }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{ background: {ACCENT}; color: white; }}
.stButton > button[kind="secondary"] {{ background: white; border: 1px solid #D2D2D7; color: {ENCRE}; }}
.stButton > button[kind="secondary"]:hover {{ border-color: {ACCENT}; color: {ACCENT}; }}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{ border-radius: 18px; }}
div[data-testid="stExpander"] details {{ border-radius: 14px; background: white; border: 1px solid #E5E5EA; }}
[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.04); }}
/* Barre de navigation */
.cl-topbar {{ background: rgba(255,255,255,.8); backdrop-filter: blur(20px); border-radius: 16px; padding: 12px 20px;
    display: flex; align-items: center; gap: 14px; margin-bottom: 26px; box-shadow: 0 1px 2px rgba(0,0,0,.04), 0 4px 16px rgba(0,0,0,.04); }}
.cl-logo {{ width: 26px; height: 26px; border-radius: 8px; background: linear-gradient(135deg, {ACCENT}, {VERT_FONCE});
    color: white; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: .85rem; }}
.cl-topbar .url {{ font-size: .95rem; color: {ENCRE}; font-weight: 600; }}
.cl-topbar .crumb {{ color: {GRIS_TEXTE}; font-weight: 400; }}
.cl-topbar .user {{ margin-left: auto; font-size: .88rem; color: {GRIS_TEXTE}; display: flex; align-items: center; gap: 10px; }}
.cl-avatar {{ width: 30px; height: 30px; border-radius: 50%; background: #E8E8ED; color: {ENCRE}; display: flex; align-items: center;
    justify-content: center; font-size: .78rem; font-weight: 600; }}
.cl-eyebrow {{ color: {ACCENT}; font-size: .95rem; font-weight: 600; margin-bottom: -4px; letter-spacing: -0.01em; }}
/* Cartes */
.cl-kpi {{ background: white; border-radius: 18px; padding: 20px 22px; height: 100%; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.04); }}
.cl-kpi .v {{ color: {ENCRE}; font-size: 2.1rem; font-weight: 700; line-height: 1.1; letter-spacing: -0.03em; }}
.cl-kpi .l {{ color: {GRIS_TEXTE}; font-size: .9rem; margin-top: 6px; }}
.cl-card {{ background: white; border-radius: 18px; padding: 22px 24px; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
.cl-card h4 {{ margin: 0 0 2px 0; }}
.cl-card .sub {{ color: {ACCENT}; margin-bottom: 12px; font-weight: 500; }}
.cl-row {{ display: flex; padding: 7px 0; font-size: .93rem; border-bottom: 1px solid #F2F2F5; }}
.cl-row:last-child {{ border-bottom: none; }}
.cl-row .k {{ color: {GRIS_TEXTE}; width: 36%; flex-shrink: 0; }}
.cl-row .ok {{ color: {ACCENT}; font-weight: 500; }}
.cl-table {{ width: 100%; border-collapse: collapse; font-size: .94rem; border: none !important; background: white; border-radius: 18px;
    overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.04); }}
.cl-table tr, .cl-table th, .cl-table td {{ border-left: none !important; border-right: none !important; border-top: none !important; }}
.cl-table th {{ text-align: left; color: {GRIS_TEXTE}; font-weight: 500; font-size: .82rem; padding: 12px 12px; border-bottom: 1px solid #EDEDF0; background: #FBFBFD; }}
.cl-table td {{ padding: 12px 12px; border-bottom: 1px solid #F2F2F5; white-space: nowrap; }}
.cl-table td.muted {{ color: {GRIS_TEXTE}; }}
.cl-bar {{ display: inline-block; height: 8px; border-radius: 4px; vertical-align: middle; margin-right: 10px; }}
.cl-score {{ color: {ENCRE}; font-weight: 600; }}
.cl-plan {{ border-radius: 22px; padding: 24px; min-height: 340px; background: white; margin-bottom: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
.cl-plan.current {{ box-shadow: 0 0 0 2px {ACCENT}, 0 10px 30px rgba(10,123,79,.12); }}
.cl-plan .name {{ color: {ACCENT}; font-weight: 600; font-size: 1rem; }}
.cl-plan .price {{ color: {ENCRE}; font-size: 2.2rem; font-weight: 700; letter-spacing: -0.03em; }}
.cl-plan .price small {{ font-size: .85rem; color: {GRIS_TEXTE}; font-weight: 400; letter-spacing: 0; }}
.cl-plan .target {{ color: {GRIS_TEXTE}; font-size: .9rem; margin-bottom: 12px; }}
.cl-plan ul {{ padding-left: 18px; margin: 0; font-size: .9rem; line-height: 1.7; }}
.cl-badge {{ display: inline-block; background: #E8F3EE; color: {ACCENT}; border-radius: 980px; padding: 3px 12px; font-size: .8rem; font-weight: 600; }}
.cl-badge.gold {{ background: #F6EBCF; color: {OR}; }}
.cl-lock {{ background: white; border-radius: 18px; padding: 22px 24px; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
.cl-note {{ color: {GRIS_TEXTE}; font-size: .85rem; }}
.cl-hero {{ text-align: center; padding: 56px 20px 30px 20px; }}
.cl-hero .kicker {{ color: {ACCENT}; font-weight: 600; font-size: 1.05rem; }}
.cl-hero h1 {{ font-size: 4.4rem !important; margin: 6px 0 0 0; letter-spacing: -0.04em; line-height: 1.05; }}
.cl-hero .grad {{ background: linear-gradient(90deg, {VERT_FONCE}, {ACCENT} 60%, {VERT_MOYEN}); -webkit-background-clip: text;
    background-clip: text; color: transparent; }}
.cl-hero p {{ color: {GRIS_TEXTE}; font-size: 1.3rem; max-width: 720px; margin: 18px auto 0 auto; line-height: 1.45; }}
.cl-step {{ display:flex; gap:12px; align-items:flex-start; margin-bottom: 12px; }}
.cl-step .n {{ background: #E8F3EE; color: {ACCENT}; border-radius:50%; width:28px; height:28px; display:flex;
    align-items:center; justify-content:center; font-weight:600; flex-shrink:0; font-size: .88rem; }}
.cl-feed div {{ margin-bottom: 12px; font-size: .92rem; }}
.cl-feed .t {{ color: {GRIS_TEXTE}; font-size: .78rem; }}
/* LeadAssistant : bulles façon messagerie */
.la-head {{ text-align: center; margin: 4px 0 22px 0; }}
.la-head .ic {{ width: 64px; height: 64px; border-radius: 20px; margin: 0 auto 10px auto; background: linear-gradient(135deg, {ACCENT}, {VERT_FONCE});
    color: white; display: flex; align-items: center; justify-content: center; font-size: 1.9rem; box-shadow: 0 8px 24px rgba(0,66,37,.25); }}
.la-head h2 {{ margin: 0 !important; }}
.la-head .s {{ color: {GRIS_TEXTE}; font-size: 1.05rem; }}
.la-row {{ display: flex; margin: 6px 0; }}
.la-row.user {{ justify-content: flex-end; }}
.la-bubble {{ max-width: 72%; padding: 11px 16px; border-radius: 20px; font-size: 1rem; line-height: 1.45; }}
.la-row.bot .la-bubble {{ background: #E9E9EB; color: {ENCRE}; border-bottom-left-radius: 6px; }}
.la-row.user .la-bubble {{ background: {ACCENT}; color: white; border-bottom-right-radius: 6px; }}
.la-bubble.wide {{ max-width: 100%; width: 100%; background: white !important; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
.la-bubble.wide .cl-table {{ box-shadow: none; margin-top: 10px; }}
.la-recap {{ display: grid; grid-template-columns: 140px 1fr; gap: 6px 12px; margin-top: 8px; font-size: .95rem; }}
.la-recap .k {{ color: {GRIS_TEXTE}; }}
.la-typing {{ color: {GRIS_TEXTE}; font-size: .85rem; margin: 4px 0 0 6px; }}
[data-testid="stButtonGroup"] > div {{ flex-wrap: wrap !important; overflow: visible !important; row-gap: 8px; }}
[data-testid="stButtonGroup"] button {{ border-radius: 980px !important; background: white; }}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {{ color: inherit !important; }}
.cl-tablewrap {{ overflow-x: auto; border-radius: 18px; }}
[data-testid="stChatInput"] {{ border-radius: 24px !important; }}
/* Page d'accueil */
.st-key-nav {{ background: #ECECEF; border-radius: 980px; padding: 6px 8px 6px 20px; margin-top: -10px; }}
.st-key-nav [data-testid="stHorizontalBlock"] {{ gap: 8px; }}
.st-key-nav button {{ min-height: 36px; padding: 4px 14px; }}
.st-key-nav [data-testid="stMarkdownContainer"] p, .st-key-nav [data-testid="stMarkdownContainer"] div {{ margin-bottom: 0 !important; }}
[data-testid="stHeaderActionElements"] {{ display: none !important; }}
.st-key-nav button[kind="tertiary"] {{ color: {VERT_FONCE}; font-weight: 500; width: 100%; justify-content: flex-end; }}
.lp-brand, .lp-link {{ position: relative; top: -8px; }}
.lp-brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 1.15rem; color: {VERT_FONCE}; letter-spacing: -0.02em; }}
.lp-link {{ color: {VERT_FONCE} !important; text-decoration: none !important; font-weight: 500; font-size: .95rem; display: block; text-align: right; }}
.lp-link:hover {{ color: {ACCENT} !important; }}
.lp-hero {{ text-align: center; padding: 48px 10px 10px 10px; }}
.lp-icon {{ width: 72px; height: 72px; margin: 0 auto 22px auto; border-radius: 20px; background: #E3EFE9; display: flex; align-items: center;
    justify-content: center; box-shadow: inset 0 -6px 0 rgba(0,66,37,.08), 0 6px 18px rgba(0,66,37,.10); }}
.lp-icon span {{ color: {VERT_FONCE}; font-size: 2rem; }}
.lp-hero h1 {{ font-size: 4.6rem !important; line-height: 1.02; letter-spacing: -0.045em; color: {VERT_FONCE} !important; margin: 0; }}
.lp-hero p {{ color: {GRIS_TEXTE}; font-size: 1.18rem; max-width: 640px; margin: 18px auto 10px auto; line-height: 1.5; }}
.lp-hero p b {{ color: {VERT_FONCE}; }}
.lp-small {{ text-align: center; color: {GRIS_TEXTE}; font-size: .82rem; margin-top: 4px; }}
.lp-section {{ text-align: center; margin: 90px 0 26px 0; }}
.lp-section h2 {{ color: {VERT_FONCE} !important; font-size: 2.6rem !important; margin: 4px 0 0 0; }}
.lp-kicker {{ color: {ACCENT}; font-weight: 600; }}
.lp-sub {{ color: {GRIS_TEXTE}; margin-top: 8px; }}
.lp-feat, .lp-step {{ background: white; border-radius: 22px; padding: 26px 24px; height: 100%; min-height: 230px;
    box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
.lp-feat .ic {{ width: 44px; height: 44px; border-radius: 12px; background: #E3EFE9; color: {VERT_FONCE}; display: flex; align-items: center;
    justify-content: center; font-size: 1.3rem; margin-bottom: 14px; }}
.lp-feat h4, .lp-step h4 {{ margin: 0 0 6px 0; font-size: 1.12rem; color: {VERT_FONCE} !important; }}
.lp-feat p, .lp-step p {{ color: {GRIS_TEXTE}; font-size: .95rem; line-height: 1.5; margin: 0; }}
.lp-step {{ min-height: 180px; }}
.lp-step .n {{ font-size: 2.6rem; font-weight: 700; color: {VERT_CLAIR}; letter-spacing: -0.04em; line-height: 1; margin-bottom: 10px; }}
.st-key-cta {{ margin-top: 90px; background: linear-gradient(135deg, {VERT_FONCE}, {ACCENT}); border-radius: 28px; padding: 50px 30px 44px 30px; }}
.lp-cta {{ text-align: center; margin-bottom: 18px; }}
.st-key-cta button {{ background: white !important; color: {VERT_FONCE} !important; border: none !important; }}
.st-key-cta .st-key-cta_demo button {{ background: rgba(255,255,255,.12) !important; color: white !important; border: 1px solid rgba(255,255,255,.5) !important; }}
.lp-cta h2 {{ color: white !important; font-size: 2.6rem !important; margin: 0; }}
.lp-cta p {{ color: {MENTHE}; font-size: 1.1rem; margin: 10px 0 0 0; }}
.lp-foot {{ text-align: center; color: {GRIS_TEXTE}; font-size: .8rem; margin: 60px 0 10px 0; }}
.st-key-wl_card {{ background: white; border-radius: 22px; padding: 26px 26px 18px 26px; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.05); }}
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
    "prenom": "Sami",
    "nom": "Ben Salah",
    "fonction": "Directeur commercial",
    "societe": "Sfax Industrie Services SARL (fictive)",
    "email": "sami.bensalah@demo.cleanlead.tn",
    "tel": "+216 74 000 000",
    "ville": "Sfax",
    "membre_depuis": "avril 2026",
    "equipe": [
        ("Sami Ben Salah", "Administrateur", "Actif"),
        ("Yasmine Kallel", "Commerciale", "Active"),
        ("Bilel Rekik", "Commercial", "Actif"),
    ],
}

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


def kpis(items: list[tuple[str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (v, l) in zip(cols, items):
        col.markdown(f"<div class='cl-kpi'><div class='v'>{v}</div><div class='l'>{l}</div></div>", unsafe_allow_html=True)


def fmt(n: float) -> str:
    return f"{n:,.0f}".replace(",", " ")


def score_color(s: int) -> str:
    return VERT_FONCE if s >= 85 else VERT if s >= 75 else VERT_MOYEN if s >= 65 else VERT_CLAIR if s >= 50 else MENTHE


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


def landing_nav(on_landing: bool = True) -> None:
    _, mid, _ = st.columns([1, 2.4, 1])
    with mid:
        with st.container(key="nav"):
            c1, c2, c3 = st.columns([1.3, 0.7, 1.6], vertical_alignment="center")
            c1.markdown("<div class='lp-brand'><div class='cl-logo'>C</div>CleanLead</div>", unsafe_allow_html=True)
            if on_landing:
                c2.markdown("<a class='lp-link' href='#tarifs'>Tarifs</a>", unsafe_allow_html=True)
            else:
                c2.button("Tarifs", key="nav_home", type="tertiary", on_click=go, args=("landing",))
            c3.button("Rejoindre la liste d'attente", key="nav_wait", type="primary", on_click=go, args=("waitlist",), width="stretch")


def page_landing() -> None:
    landing_nav()
    st.markdown(
        """
        <div class='lp-hero'>
          <div class='lp-icon'><span>✦</span></div>
          <h1>Vos prochains clients,<br>trouvés par l'IA.</h1>
          <p>CleanLead est la plateforme de prospection B2B pensée pour la Tunisie. Décrivez votre client idéal à
          <b>LeadAssistant</b>, notre assistant IA : il trouve les entreprises, vérifie leurs coordonnées, les classe par
          score et prépare vos relances. En français, en dinars.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, b1, b2, _ = st.columns([1, 0.9, 1, 1])
    with b1:
        st.button("Voir comment ça marche", type="primary", key="hero_demo", on_click=go, args=("demo",), width="stretch")
    with b2:
        st.button("Rejoindre la liste d'attente →", key="hero_wait", on_click=go, args=("waitlist",), width="stretch")
    st.markdown("<div class='lp-small'>Démo interactive gratuite · aucune inscription nécessaire</div>", unsafe_allow_html=True)

    st.markdown("<div class='lp-section'><div class='lp-kicker'>Ce que fait CleanLead</div>"
                "<h2>Le grand ménage de la prospection.</h2></div>", unsafe_allow_html=True)
    feats = [
        ("✦", "Un assistant IA qui vous comprend", "Dites à LeadAssistant « PME agroalimentaires du Sahel, 20 à 100 salariés » : la recherche est prête en quelques secondes."),
        ("🔎", "Des fiches propres et vérifiées", "Entreprises sourcées, datées et dédoublonnées. Site, téléphone et e-mail vérifiés avant de vous être livrés."),
        ("📊", "Un score que l'on comprend", "Chaque entreprise reçoit une note sur 100 selon votre profil client idéal, avec le détail du calcul."),
        ("✉️", "Des relances qui partent seules", "Listes d'appels et séquences d'e-mails automatiques qui s'arrêtent dès que le prospect répond."),
    ]
    cols = st.columns(4)
    for col, (ic, t, d) in zip(cols, feats):
        col.markdown(f"<div class='lp-feat'><div class='ic'>{ic}</div><h4>{t}</h4><p>{d}</p></div>", unsafe_allow_html=True)

    st.markdown("<div class='lp-section'><div class='lp-kicker'>Comment ça marche</div>"
                "<h2>Du client idéal au rendez-vous, en trois étapes.</h2></div>", unsafe_allow_html=True)
    steps = [("1", "Décrivez", "Secteur, zone, taille, contact visé : répondez à LeadAssistant ou remplissez le formulaire."),
             ("2", "Recevez", "L'IA trouve, enrichit et classe les entreprises qui vous ressemblent."),
             ("3", "Vendez", "Appelez les meilleurs scores, laissez les séquences relancer les autres.")]
    cols = st.columns(3)
    for col, (n, t, d) in zip(cols, steps):
        col.markdown(f"<div class='lp-step'><div class='n'>{n}</div><h4>{t}</h4><p>{d}</p></div>", unsafe_allow_html=True)

    st.markdown("<div id='tarifs' class='lp-section'><div class='lp-kicker'>Tarifs</div>"
                "<h2>Un abonnement simple, de l'indépendant à l'agence.</h2>"
                "<p class='lp-sub'>Prix mensuels hors taxes · essai gratuit de 14 jours · sans engagement</p></div>",
                unsafe_allow_html=True)
    cols = st.columns(4)
    for col, (name, p) in zip(cols, PLANS.items()):
        feats_html = "".join(f"<li>{f}</li>" for f in p["features"])
        star = " current" if name == "Pro" else ""
        tag = "<span class='cl-badge'>Le plus choisi</span>" if name == "Pro" else ""
        col.markdown(f"<div class='cl-plan{star}'><div class='name' style='display:flex;justify-content:space-between'>{name}{tag}</div><div class='price'>{p['prix']} DT <small>/mois HT</small></div>"
                     f"<div class='target'>{p['cible']}</div><ul>{feats_html}</ul></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='lp-small'>Packs de {PACK_CREDITS} crédits supplémentaires à {PACK_PRIX} DT HT.</div>", unsafe_allow_html=True)

    _, ctac, _ = st.columns([0.15, 1, 0.15])
    with ctac:
        with st.container(key="cta"):
            st.markdown("<div class='lp-cta'><h2>Soyez parmi les premiers.</h2>"
                        "<p>Les inscrits à la liste d'attente reçoivent un accès anticipé et un mois offert au lancement.</p></div>",
                        unsafe_allow_html=True)
            _, b1, b2, _ = st.columns([0.7, 1, 0.8, 0.7])
            b1.button("Rejoindre la liste d'attente", key="cta_wait", on_click=go, args=("waitlist",), width="stretch")
            b2.button("Voir la démo", key="cta_demo", on_click=go, args=("demo",), width="stretch")
    st.markdown("<div class='lp-foot'>© 2026 CleanLead SARL (en constitution) · Tunis · Données traitées conformément à la loi 2004-63 (INPDP)</div>",
                unsafe_allow_html=True)


def page_waitlist() -> None:
    landing_nav(on_landing=False)
    if not st.session_state.get("wl_done"):
        st.markdown("<div class='lp-hero' style='padding:40px 0 18px 0'><h1 style='font-size:3.4rem !important'>Rejoignez la liste d'attente.</h1>"
                    "<p>Accès anticipé, un mois offert au lancement, et une démonstration personnalisée pour votre équipe.</p></div>",
                    unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        if st.session_state.get("wl_done"):
            st.markdown(
                f"<div class='lp-hero' style='padding-top:40px'><div class='lp-icon'><span>✓</span></div>"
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
PAGES = ["LeadAssistant", "Tableau de bord", "Campagnes", "Prospects", "Scoring", "Séquences", "Appels", "Rapports", "Abonnement & crédits", "Profil"]
with st.sidebar:
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:10px;margin-bottom:18px'><div class='cl-logo'>C</div>"
        f"<div style='font-size:1.25rem;font-weight:700;letter-spacing:-0.02em'>CleanLead</div></div>",
        unsafe_allow_html=True,
    )
    page = st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")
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
initiales = DEMO_USER["prenom"][0] + DEMO_USER["nom"].split()[-1][0]
st.markdown(
    f"<div class='cl-topbar'><div class='cl-logo'>C</div><div class='url'>{page}"
    + (f" <span class='crumb'>· {camp['nom']}</span>" if page in ("Tableau de bord", "Prospects") else "")
    + f"</div><div class='user'>{DEMO_USER['prenom']} {DEMO_USER['nom']} · {st.session_state.plan}<div class='cl-avatar'>{initiales}</div></div></div>",
    unsafe_allow_html=True,
)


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
        "<div class='la-head'><div class='ic'>💬</div><h2>LeadAssistant</h2>"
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
    st.markdown(f"## Bonjour {DEMO_USER['prenom']}, voici votre prospection")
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
            color=alt.Color("Statut:N", scale=alt.Scale(domain=STATUTS, range=[VERT_CLAIR, VERT_MOYEN, VERT, VERT_FONCE, "#C9CDD3"]), legend=None),
            tooltip=["Statut", "Entreprises"],
        ).properties(height=220)
        st.altair_chart(theme_chart(ch), width="stretch")
    with c2:
        st.markdown("#### Temps gagné ce mois-ci")
        kpis([("31 h", "de recherche manuelle évitées"), ("6", "rendez-vous obtenus"), ("9", "réponses aux séquences")])
        st.markdown("<div class='cl-note' style='margin-top:10px'>Estimation : 7 minutes de recherche par fiche trouvée et enrichie à la main.</div>", unsafe_allow_html=True)


def page_campaigns() -> None:
    eyebrow("Découverte")
    st.markdown("## Campagnes de prospection")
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
    st.markdown("## Un score de pertinence explicable")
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
        hist = alt.Chart(df).mark_bar(color=VERT, cornerRadiusEnd=2).encode(
            x=alt.X("Score:Q", bin=alt.Bin(step=10), title="Score"), y=alt.Y("count():Q", title="Entreprises"),
        ).properties(height=180, title="Répartition des scores · campagne active")
        st.altair_chart(theme_chart(hist), width="stretch")
    st.markdown("#### Nouveau classement")
    st.markdown(score_table_html(df, 6), unsafe_allow_html=True)


def page_sequences() -> None:
    eyebrow("Relances automatiques")
    st.markdown("## Séquences")
    if not has("sequences"):
        lock("sequences", "Les séquences de relance")
        return
    seqs = st.session_state.sequences
    tot = {k: sum(s[k] for s in seqs) for k in ["inscrits", "envoyes", "ouverts", "reponses", "rdv"]}
    kpis([(fmt(tot["inscrits"]), "prospects inscrits"), (fmt(tot["envoyes"]), "e-mails envoyés"),
          (f"{100 * tot['ouverts'] / max(tot['envoyes'], 1):.0f} %", "taux d'ouverture"),
          (f"{100 * tot['reponses'] / max(tot['envoyes'], 1):.0f} %", "taux de réponse"), (fmt(tot["rdv"]), "rendez-vous")])
    st.write("")
    i = st.radio("Séquence", range(len(seqs)), format_func=lambda j: ("🟢 " if seqs[j]["active"] else "⏸️ ") + seqs[j]["nom"], horizontal=True)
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
            contact=r["Contact"].split()[0], entreprise=r["Entreprise"], expediteur=f"{DEMO_USER['prenom']} {DEMO_USER['nom']}",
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
            color=alt.Color("Étape:N", scale=alt.Scale(range=[VERT_CLAIR, VERT_MOYEN, VERT, VERT_FONCE]), legend=None),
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
    st.markdown("## Liste d'appels du jour")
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
    st.markdown("## Rapports d'équipe")
    if not has("rapports"):
        lock("rapports", "Le reporting d'équipe")
        return
    rng = random.Random(42)
    weeks = [(date.today() - timedelta(weeks=k)).strftime("S%V") for k in range(11, -1, -1)]
    act = pd.DataFrame([{"Semaine": wk, "Commercial": who, "Activité": typ, "Nombre": rng.randint(lo, hi) + k // 2}
                        for k, wk in enumerate(weeks)
                        for who in ["Sami", "Yasmine", "Bilel"]
                        for typ, lo, hi in [("Appels", 8, 22), ("E-mails", 15, 40)]])
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Leads enrichis par semaine")
        leads = pd.DataFrame({"Semaine": weeks, "Leads": [rng.randint(20, 45) + 6 * k for k in range(12)]})
        ch = alt.Chart(leads).mark_area(line={"color": VERT_FONCE}, color=alt.Gradient(
            gradient="linear", stops=[alt.GradientStop(color=MENTHE, offset=0), alt.GradientStop(color=VERT_MOYEN, offset=1)], x1=1, x2=1, y1=1, y2=0)
        ).encode(x=alt.X("Semaine:N", sort=None, title=None), y=alt.Y("Leads:Q", title=None), tooltip=["Semaine", "Leads"]).properties(height=240)
        st.altair_chart(theme_chart(ch), width="stretch")
    with c2:
        st.markdown("#### Activité par commercial (12 semaines)")
        agg = act.groupby(["Commercial", "Activité"], as_index=False)["Nombre"].sum()
        ch = alt.Chart(agg).mark_bar(cornerRadiusEnd=2).encode(
            x=alt.X("Nombre:Q", title=None), y=alt.Y("Commercial:N", title=None),
            color=alt.Color("Activité:N", scale=alt.Scale(range=[VERT_FONCE, VERT_CLAIR]), legend=alt.Legend(orient="bottom")),
            tooltip=["Commercial", "Activité", "Nombre"],
        ).properties(height=240)
        st.altair_chart(theme_chart(ch), width="stretch")
    adf = all_df()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Score moyen par secteur")
        sec = adf.groupby("Secteur", as_index=False)["Score"].mean().sort_values("Score", ascending=False)
        ch = alt.Chart(sec).mark_bar(color=VERT, cornerRadiusEnd=2).encode(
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
    st.markdown("## Un abonnement mensuel, de l'indépendant à l'agence")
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
        ch = alt.Chart(use).mark_bar(color=VERT_MOYEN, cornerRadiusEnd=2).encode(
            x=alt.X("Jour:T", title=None, axis=alt.Axis(format="%d/%m")), y=alt.Y("Crédits:Q", title=None), tooltip=["Jour:T", "Crédits"]).properties(height=180)
        st.altair_chart(theme_chart(ch), width="stretch")


def page_profile() -> None:
    eyebrow("Profil")
    st.markdown(f"## {DEMO_USER['prenom']} {DEMO_USER['nom']}")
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

st.markdown("<div class='cl-note' style='margin-top:40px;text-align:center'>CleanLead · démo de présentation · toutes les entreprises et données sont fictives · aucun service externe appelé</div>", unsafe_allow_html=True)
