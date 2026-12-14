"""
CleanLead · démo interactive (MVP de présentation)

Application Streamlit autonome : aucune API externe, aucune donnée réelle.
Toutes les entreprises, coordonnées, factures et statistiques sont fictives
et générées localement pour illustrer le fonctionnement de la plateforme.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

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
GRIS_TEXTE = "#737B88"
ENCRE = "#202A25"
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
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea, select,
[data-testid="stSidebar"], [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
    font-family: 'Space Grotesk', 'Segoe UI', sans-serif !important;
}}
h1, h2, h3, h4 {{ color: {VERT_FONCE} !important; font-family: 'Space Grotesk', sans-serif !important; font-weight: 600 !important; }}
[data-testid="stSidebar"] {{ background: {GRIS_FOND}; border-right: 1px solid #E6E8EB; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 8px 10px; border-radius: 6px; margin-bottom: 2px; width: 100%; }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{ background: {MENTHE}; font-weight: 600; color: {VERT_FONCE}; }}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child:not([data-testid="stMarkdownContainer"]) {{ display: none !important; }}
.stButton > button[kind="primary"], .stDownloadButton > button, .stFormSubmitButton > button {{
    background: {VERT_FONCE}; border: none; color: white; border-radius: 6px; }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {{ background: {VERT}; color: white; }}
.stButton > button[kind="secondary"] {{ border: 1px solid {VERT}; color: {VERT_FONCE}; border-radius: 6px; }}
div[data-testid="stMetric"] {{ background: {GRIS_FOND}; border-radius: 8px; padding: 14px 18px; }}
div[data-testid="stMetricValue"] {{ color: {VERT_FONCE}; font-weight: 600; }}
.cl-topbar {{ background: {VERT_FONCE}; color: white; border-radius: 10px; padding: 14px 22px;
    display: flex; align-items: center; gap: 16px; margin-bottom: 18px; }}
.cl-dots span {{ display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 6px; }}
.cl-topbar .url {{ font-size: 1.02rem; letter-spacing: .2px; }}
.cl-topbar .user {{ margin-left: auto; font-size: .9rem; opacity: .9; }}
.cl-eyebrow {{ color: {GRIS_TEXTE}; text-transform: uppercase; letter-spacing: 1.6px; font-size: .78rem; font-weight: 600; margin-bottom: -6px; }}
.cl-kpi {{ background: {GRIS_FOND}; border-radius: 8px; padding: 16px 18px; height: 100%; }}
.cl-kpi .v {{ color: {VERT_FONCE}; font-size: 2rem; font-weight: 600; line-height: 1.1; }}
.cl-kpi .l {{ color: {GRIS_TEXTE}; font-size: .92rem; margin-top: 6px; }}
.cl-card {{ background: {GRIS_FOND}; border-radius: 10px; padding: 18px 20px; }}
.cl-card h4 {{ margin: 0 0 2px 0; }}
.cl-card .sub {{ color: {VERT}; margin-bottom: 12px; }}
.cl-row {{ display: flex; padding: 5px 0; font-size: .95rem; }}
.cl-row .k {{ color: {GRIS_TEXTE}; width: 38%; flex-shrink: 0; }}
.cl-row .ok {{ color: {VERT}; font-weight: 600; }}
.cl-table {{ width: 100%; border-collapse: collapse; font-size: .96rem; border: none !important; }}
.cl-table tr, .cl-table th, .cl-table td {{ border-left: none !important; border-right: none !important; border-top: none !important; background: transparent; }}
.cl-table tr:first-of-type + tr td {{ background: {MENTHE}; }}
.cl-table th {{ text-align: left; color: {GRIS_TEXTE}; font-weight: 400; padding: 8px 8px; border-bottom: 1px solid #E6E8EB; }}
.cl-table td {{ padding: 10px 8px; border-bottom: 1px solid #F0F1F3; white-space: nowrap; }}
.block-container {{ padding-top: 4rem; }}
.cl-table td.muted {{ color: {GRIS_TEXTE}; }}
.cl-bar {{ display: inline-block; height: 12px; border-radius: 2px; vertical-align: middle; margin-right: 8px; }}
.cl-score {{ color: {VERT_FONCE}; font-weight: 700; }}
.cl-plan {{ border: 1px solid #E6E8EB; border-radius: 10px; padding: 18px; min-height: 330px; background: white; margin-bottom: 8px; }}
.cl-plan.current {{ border: 2px solid {VERT_FONCE}; background: {MENTHE}; }}
.cl-plan .name {{ color: {VERT}; font-weight: 600; font-size: 1.05rem; }}
.cl-plan .price {{ color: {VERT_FONCE}; font-size: 2rem; font-weight: 700; }}
.cl-plan .price small {{ font-size: .85rem; color: {GRIS_TEXTE}; font-weight: 400; }}
.cl-plan .target {{ color: {GRIS_TEXTE}; font-size: .9rem; margin-bottom: 10px; }}
.cl-plan ul {{ padding-left: 18px; margin: 0; font-size: .92rem; }}
.cl-badge {{ display: inline-block; background: {MENTHE}; color: {VERT_FONCE}; border-radius: 20px;
    padding: 2px 10px; font-size: .8rem; font-weight: 600; }}
.cl-badge.gold {{ background: #F6EBCF; color: {OR}; }}
.cl-lock {{ background: {GRIS_FOND}; border-left: 4px solid {OR}; border-radius: 6px; padding: 16px 18px; }}
.cl-note {{ color: {GRIS_TEXTE}; font-size: .85rem; }}
.cl-hero {{ background: {VERT_FONCE}; color: white; border-radius: 14px; padding: 42px 46px; }}
.cl-hero h1 {{ color: white !important; font-size: 3rem; margin: 0; }}
.cl-hero .tag {{ color: {VERT_CLAIR}; font-size: 1.5rem; margin-top: 4px; }}
.cl-hero p {{ color: {MENTHE}; font-size: 1.1rem; max-width: 640px; }}
.cl-step {{ display:flex; gap:12px; align-items:flex-start; margin-bottom: 10px; }}
.cl-step .n {{ background:{VERT}; color:white; border-radius:50%; width:28px; height:28px; display:flex;
    align-items:center; justify-content:center; font-weight:600; flex-shrink:0; }}
.cl-feed {{ border-left: 2px solid {MENTHE}; padding-left: 14px; }}
.cl-feed div {{ margin-bottom: 8px; font-size: .93rem; }}
.cl-feed .t {{ color: {GRIS_TEXTE}; font-size: .8rem; }}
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
    keep_logged = st.session_state.get("logged_in", False)
    st.session_state.clear()
    st.session_state.logged_in = keep_logged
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
        width = int(r["Score"] * 0.8)
        rows += (
            f"<tr><td>{r['Entreprise']}</td><td class='muted'>{r['Secteur']}</td><td class='muted'>{r['Ville']}</td>"
            f"<td><span class='cl-bar' style='width:{width}px;background:{score_color(r['Score'])}'></span>"
            f"<span class='cl-score'>{r['Score']}</span></td></tr>"
        )
    return f"<table class='cl-table'><tr><th>Entreprise</th><th>Secteur</th><th>Ville</th><th>Score</th></tr>{rows}</table>"


def spend(n: int, what: str) -> bool:
    if st.session_state.credits < n:
        st.error(f"Crédits insuffisants ({st.session_state.credits} restants, {n} nécessaires). Achetez un pack dans « Abonnement & crédits ».")
        return False
    st.session_state.credits -= n
    st.session_state.feed.insert(0, ("à l'instant", f"💳 {n} crédit(s) utilisé(s) · {what}"))
    return True


def theme_chart(chart: alt.Chart) -> alt.Chart:
    return chart.configure(font="Space Grotesk").configure_axis(
        labelColor=GRIS_TEXTE, titleColor=GRIS_TEXTE, gridColor="#EEF0F2", domainColor="#E6E8EB"
    ).configure_view(strokeWidth=0).configure_legend(labelColor=ENCRE, titleColor=GRIS_TEXTE)


# ---------------------------------------------------------------------------
# Écran de connexion (profil démo)
# ---------------------------------------------------------------------------
if not st.session_state.get("logged_in"):
    st.markdown(
        """
        <div class='cl-hero'>
          <div class='cl-eyebrow' style='color:#8DBBA3'>Démo interactive · données fictives</div>
          <h1>CleanLead</h1>
          <div class='tag'>Prospectez moins. Vendez plus.</div>
          <p>La plateforme SaaS qui trouve, enrichit et classe les prospects B2B des PME tunisiennes.
          Vos prochains clients sont déjà en Tunisie. CleanLead les trouve.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2 = st.columns([1.1, 1])
    with c1:
        eyebrow("Le parcours")
        st.markdown("### De la recherche au rendez-vous, sans Excel")
        for i, (t, d) in enumerate([
            ("Décrivez votre client idéal", "secteur, zone, taille d'entreprise"),
            ("CleanLead trouve et dédoublonne", "fiches sourcées et datées"),
            ("Enrichissement et score explicable", "site, téléphone, e-mail vérifiés"),
            ("Appels et séquences de relance", "suivi automatique jusqu'au rendez-vous"),
        ], 1):
            st.markdown(f"<div class='cl-step'><div class='n'>{i}</div><div><b>{t}</b><br><span class='cl-note'>{d}</span></div></div>", unsafe_allow_html=True)
    with c2:
        with st.container(border=True):
            eyebrow("Connexion")
            st.markdown("### Profil de démonstration")
            st.text_input("E-mail professionnel", DEMO_USER["email"], disabled=True)
            st.markdown(
                f"<div class='cl-note'>{DEMO_USER['prenom']} {DEMO_USER['nom']} · {DEMO_USER['fonction']}<br>"
                f"{DEMO_USER['societe']} · offre Pro · 820 crédits</div>",
                unsafe_allow_html=True,
            )
            st.write("")
            if st.button("Entrer dans la démo", type="primary", width="stretch"):
                st.session_state.logged_in = True
                st.rerun()
            st.caption("Aucun mot de passe : ce profil est fictif et l'application n'appelle aucun service externe.")
    st.stop()


# ---------------------------------------------------------------------------
# Barre latérale
# ---------------------------------------------------------------------------
PAGES = ["Tableau de bord", "Campagnes", "Prospects", "Scoring", "Séquences", "Appels", "Rapports", "Abonnement & crédits", "Profil"]
with st.sidebar:
    st.markdown(
        f"<div style='font-size:1.6rem;font-weight:700;color:{VERT_FONCE};margin-bottom:-4px'>CleanLead</div>"
        f"<div class='cl-note' style='margin-bottom:14px'>Prospectez moins. Vendez plus.</div>",
        unsafe_allow_html=True,
    )
    page = st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    plan = PLANS[st.session_state.plan]
    st.markdown(f"**Crédits : {fmt(st.session_state.credits)}**")
    st.progress(min(st.session_state.credits / plan["credits"], 1.0))
    st.markdown(f"<span class='cl-badge'>Offre {st.session_state.plan} · {plan['prix']} DT/mois</span>", unsafe_allow_html=True)
    if has("multiclient"):
        st.selectbox("Espace client", ["Sfax Industrie Services", "Client · Agence Pixel", "Client · TransMed Fret"])
    st.write("")
    st.markdown(f"<div class='cl-note'>👤 {DEMO_USER['prenom']} {DEMO_USER['nom']}<br>{DEMO_USER['societe']}</div>", unsafe_allow_html=True)
    st.write("")
    if st.button("Réinitialiser la démo", width="stretch"):
        init_state(force=True)
        st.rerun()
    if st.button("Se déconnecter", width="stretch"):
        st.session_state.logged_in = False
        st.rerun()

camp = st.session_state.campaigns[st.session_state.active_campaign]
st.markdown(
    f"<div class='cl-topbar'><div class='cl-dots'><span style='background:#E2645A'></span><span style='background:#E8B33E'></span>"
    f"<span style='background:#5FBF7A'></span></div><div class='url'>app.cleanlead.tn · {page}"
    + (f" · Campagne « {camp['nom']} »" if page in ("Tableau de bord", "Prospects") else "")
    + f"</div><div class='user'>{DEMO_USER['prenom']} {DEMO_USER['nom']} · {st.session_state.plan}</div></div>",
    unsafe_allow_html=True,
)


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
    left, right = st.columns([1.7, 1])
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
        import time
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
