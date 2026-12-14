# CleanLead · démo interactive (Streamlit)

Mini MVP de présentation de la plateforme SaaS **CleanLead** (« Prospectez moins. Vendez plus. »).
L'application est **100 % autonome** : aucune API externe, aucune donnée réelle. Toutes les entreprises,
coordonnées, factures et statistiques sont fictives et générées localement.

## Ce que montre la démo

| Écran | Fonctionnalité |
|---|---|
| Connexion | Profil de démonstration : Sami Ben Salah, directeur commercial, offre Pro, 820 crédits |
| Tableau de bord | Entreprises trouvées, enrichies, doublons retirés, meilleurs scores, activité, pipeline |
| Campagnes | Profil client idéal (secteur, zone, taille) → recherche, dédoublonnage, enrichissement, scoring simulés |
| Prospects | Liste filtrable, fiche entreprise sourcée et datée, enrichissement (1 crédit), export CSV, statuts |
| Scoring | Score sur 100 explicable, poids des critères réglables, classement recalculé en direct |
| Séquences | Relances e-mail et appels (J0, J3, J7, J14), aperçu personnalisé, simulation d'une journée d'envoi |
| Appels | Liste d'appels du jour, résultat d'appel → mise à jour du pipeline |
| Rapports | Leads par semaine, activité par commercial, score par secteur, taux de conversion |
| Abonnement & crédits | Offres Starter 49 DT, Growth 129 DT, Pro 249 DT, Agency 399 DT ; packs de crédits à 30 DT ; factures HT/TTC |
| Profil | Compte, équipe, profil client idéal, préférences, conformité INPDP / RGPD |

Changer d'offre débloque ou verrouille les fonctions (enrichissement et appels dès Growth, séquences et rapports dès Pro,
espaces multi-clients en Agency). Le bouton « Réinitialiser la démo » remet le profil à zéro.

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Déployer sur Streamlit Community Cloud

1. Créez un dépôt GitHub et poussez le contenu de ce dossier **en gardant l'arborescence** :
   ```
   app.py
   requirements.txt
   README.md
   .streamlit/config.toml     ← thème aux couleurs CleanLead (dossier caché, à ne pas oublier)
   static/                    ← police Space Grotesk servie par l'application
   ```
2. Sur https://share.streamlit.io, cliquez « Create app », choisissez le dépôt, la branche et `app.py` comme fichier principal.
3. Déployez. Aucun secret ni variable d'environnement n'est nécessaire.

## Charte graphique

Reprise du rapport et du pitch deck : vert foncé `#004225`, verts `#2C6B4D`, `#4F8F6D`, `#8DBBA3`, menthe `#DCECE4`,
gris `#F5F5F7` / `#737B88`, texte `#202A25`, accent or `#B8860B`, police Space Grotesk (licence SIL OFL, fichier joint dans `static/`).
