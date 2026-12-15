# CleanLead · démo interactive (Streamlit)

Mini MVP de présentation de la plateforme SaaS **CleanLead** (« Prospectez moins. Vendez plus. »).
L'application est **100 % autonome** : aucune API externe, aucune donnée réelle. Toutes les entreprises,
coordonnées, factures et statistiques sont fictives et générées localement.

## Parcours

1. **Page d'accueil** : menu (logo, Tarifs, « Rejoindre la liste d'attente »), présentation de CleanLead et de son assistant IA,
   fonctionnalités, étapes, tarifs.
2. **« Voir comment ça marche »** ouvre la démo interactive (profil démo déjà connecté).
3. **« Rejoindre la liste d'attente »** ouvre un formulaire : nom, e-mail, téléphone (obligatoires), entreprise, offre envisagée,
   case d'accord. Contrôle du format de l'e-mail et du téléphone.

Lien direct vers la démo : ajoutez `?view=demo` à l'adresse de l'application (`?view=waitlist` pour le formulaire).

## Où sont enregistrées les inscriptions ?

Chaque inscription est écrite dans `data/waitlist.csv` (créé automatiquement) **et**, si vous l'avez configuré,
envoyée à un webhook.

⚠️ Sur Streamlit Community Cloud, le disque n'est **pas permanent** : le fichier `data/waitlist.csv` est effacé à chaque
redémarrage ou mise à jour de l'application. Pour ne perdre aucune inscription, branchez une Google Sheet (gratuit, 5 minutes) :

1. Créez une Google Sheet, puis **Extensions → Apps Script**, et collez :
   ```javascript
   function doPost(e) {
     const d = JSON.parse(e.postData.contents);
     SpreadsheetApp.getActiveSpreadsheet().getSheets()[0]
       .appendRow([d.date, d.nom, d.email, d.telephone, d.entreprise, d.offre]);
     return ContentService.createTextOutput('{"ok":true}').setMimeType(ContentService.MimeType.JSON);
   }
   ```
2. **Déployer → Nouveau déploiement → Application Web**, exécuter en tant que « Moi », accès « Tout le monde ». Copiez l'URL.
3. Dans Streamlit Cloud : **Settings → Secrets** de l'application, ajoutez :
   ```toml
   WAITLIST_WEBHOOK_URL = "https://script.google.com/macros/s/…/exec"
   ADMIN_PASSWORD = "choisissez-un-mot-de-passe"
   ```

`ADMIN_PASSWORD` (facultatif) affiche sous le formulaire un « Espace administrateur » qui permet de télécharger le CSV du serveur.
Le même webhook fonctionne avec tout service qui accepte un POST JSON (Make, Zapier, n8n, Formspree…).

## Ce que montre la démo

| Écran | Fonctionnalité |
|---|---|
| Accueil | Page d'entrée, profil de démonstration : Imed, directeur commercial, offre Pro, 820 crédits |
| **LeadAssistant** (page principale) | Assistant conversationnel scripté : 5 questions (secteurs, zone, taille, contact visé, volume), réponses par boutons ou en texte libre (« Sfax et le Sahel », « entre 20 et 100 salariés »…), récapitulatif, puis lancement de la recherche et premiers résultats |
| Tableau de bord | Entreprises trouvées, enrichies, doublons retirés, meilleurs scores, activité, pipeline |
| Campagnes | Profil client idéal (secteur, zone, taille) → recherche, dédoublonnage, enrichissement, scoring simulés |
| Prospects | Liste filtrable, fiche entreprise sourcée et datée, enrichissement (1 crédit), export CSV, statuts |
| Scoring | Score sur 100 explicable, poids des critères réglables, classement recalculé en direct |
| Séquences | Relances e-mail et appels (J0, J3, J7, J14), aperçu personnalisé, simulation d'une journée d'envoi |
| Appels | Liste d'appels du jour, résultat d'appel → mise à jour du pipeline |
| Rapports | Leads par semaine, activité par commercial, score par secteur, taux de conversion |
| Abonnement & crédits | Offres Starter 49 DT, Growth 129 DT, Pro 249 DT, Agency 399 DT ; packs de crédits à 30 DT ; factures HT/TTC |
| Profil | Compte, équipe, profil client idéal, préférences, conformité INPDP / RGPD |

LeadAssistant ne fait appel à aucune IA externe ni clé d'API : il suit un scénario fixe et reconnaît des mots-clés
(secteurs, villes, régions, tailles, fonctions, nombres). Les données ne sont pas collectées sur le web : elles restent simulées,
pour éviter toute dépendance réseau et toute question de conformité (INPDP / RGPD) pendant une démonstration.

Changer d'offre débloque ou verrouille les fonctions (enrichissement et appels dès Growth, séquences et rapports dès Pro,
espaces multi-clients en Agency). Le bouton « Réinitialiser la démo » remet le profil à zéro.

## Navigation

- Le logo CleanLead (menu de l'accueil, barre du haut et barre latérale de la démo) ramène toujours à la page d'accueil.
- Dans la démo : fil d'Ariane en haut, menu avec icônes, et boutons « ← écran précédent / écran suivant → » en bas de chaque écran
  pour une présentation guidée.
- Le logo est dans `static/` (`cleanlead_logo.png`, `cleanlead_mark.png`, `cleanlead_lockup.png`), en bleu.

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
   static/                    ← police Inter servie par l'application
   ```
2. Sur https://share.streamlit.io, cliquez « Create app », choisissez le dépôt, la branche et `app.py` comme fichier principal.
3. Déployez. Aucun secret ni variable d'environnement n'est nécessaire.

## Style

Interface minimaliste : fond presque blanc `#FAFAFA`, page encadrée de filets verticaux fins, séparateurs de section avec
repères « + » aux coins, titres à deux tons (première ligne foncée, seconde ligne grise), cartes plates à bordure fine,
chiffres clés en cellules de grille, petits boutons rectangulaires bleu marine. Titres en Space Grotesk, texte en Inter
(licences SIL OFL, fichiers joints dans `static/`). Couleur d'accent : le bleu CleanLead (`#0B2545`, `#1E4E8C`).

