"""Génère docs/RURALINK_Guide_Lancement.pdf : processus de lancement et comptes créés avant la mise en ligne.
Usage (depuis la racine) :  python docs/build_guide_lancement.py      (nécessite reportlab)"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _pdfkit import *  # noqa: E402,F401,F403
from reportlab.platypus import NextPageTemplate  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RACINE, "data", "data.json"), encoding="utf-8"))
PREMIER = D["rows"][0]  # le compte de test « habitant » est rattaché au premier douar de data.json
M = lambda t: f"<font face='DVM'>{t}</font>"  # noqa: E731

S = []
S += [SP(8.6 * cm), P("Guide de lancement", "coverh"),
      P("Ce guide décrit, dans l'ordre, tout ce qui se passe <b>avant</b> et <b>au moment</b> du lancement de RURALINK : "
        "ce qu'il faut installer, ce que le serveur crée tout seul au premier démarrage, quels comptes existent (et lesquels "
        "n'existent pas), comment les tester, et ce qu'il faut régler avant de mettre le site en ligne."),
      SP(6),
      *TABLE([["Public", "Toute personne qui lance, teste ou met en ligne RURALINK"],
              ["À lire avec", "RURALINK_Documentation_Projet.pdf (architecture, base de données) et README.md"],
              ["Durée du lancement local", "environ 3 minutes la première fois (installation des dépendances), quelques secondes ensuite"]],
             [4, 12.6], header=False),
      NextPageTemplate("std"), PageBreak(),
      P("Table des matières", "coverh"), toc(), PageBreak()]

# ================================================================== 1. VUE D'ENSEMBLE
f = Drawing(470, 78)
noms = [("1. Prérequis", "Node.js 22+"), ("2. Préparation", ".env et clés"), ("3. Démarrage", "base + comptes test"),
        ("4. Vérification", "parcours de test"), ("5. Mise en ligne", "check-list")]
for i, (t, sub) in enumerate(noms):
    x = i * 96
    box(f, x, 10, 86, 52, t, [sub], VERT_CLAIR if i < 4 else ORANGE_CLAIR, VERT if i < 4 else ORANGE, 7.6)
    if i < 4:
        fleche(f, x + 86, 36, x + 96, 36)
S += [H1("1. Vue d'ensemble"),
      P("Le lancement se fait en cinq phases. Les quatre premières se font sur votre ordinateur (« en local ») ; la cinquième concerne la "
        "mise en ligne et n'est nécessaire que si le site doit être accessible à d'autres personnes."),
      f, P("Figure 1 — Les cinq phases du lancement.", "cap"),
      *TABLE([["Phase", "Objectif", "Résultat attendu"],
              ["1. Prérequis", "Installer Node.js (version LTS 22 ou plus).", "La commande " + M("node --version") + " affiche v22 ou plus."],
              ["2. Préparation", "Ouvrir le dossier, vérifier le fichier .env et les clés.", "Le fichier .env existe ; la clé Gemini est renseignée."],
              ["3. Premier démarrage", "Lancer le serveur : il crée la base et les comptes de test.", "Le terminal affiche l'adresse http://localhost:3000 et le cadre « COMPTES DE TEST »."],
              ["4. Vérifications", "Tester la connexion, un besoin, une intervention, l'assistant IA.", "Le besoin passe « en attente » → « pris en charge » → « satisfait »."],
              ["5. Mise en ligne", "Héberger, sécuriser, désactiver les comptes de test.", "Site en HTTPS, base persistante, aucun compte de test."]],
             [3.2, 6.4, 7]),
      PageBreak()]

# ================================================================== 2. PRÉREQUIS
S += [H1("2. Avant de commencer : prérequis"),
      H2("2.1 Logiciels"),
      *TABLE([["Élément", "Nécessaire ?", "Détail"],
              ["Node.js 22 LTS ou plus", "<b>Oui</b>", "https://nodejs.org. Contient SQLite : aucune base à installer. Avec Node 18 ou 20, le script de démarrage installe "
                                                       "automatiquement le paquet " + M("better-sqlite3") + " (connexion Internet requise, une fois)."],
              ["Navigateur récent", "<b>Oui</b>", "Chrome, Edge, Firefox ou Safari."],
              ["VS Code", "Non", "Pratique : la touche F5 lance le serveur (configuration dans .vscode/)."],
              ["Python 3 + bibliothèques", "Non", "Seulement pour recalculer l'indice (pipeline/). Les données calculées sont déjà dans data/."],
              ["Serveur de mail (SMTP)", "Non (local)", "Recommandé en ligne : sans lui, les adresses mail ne sont pas vérifiées."]], [4.2, 2.4, 10]),
      H2("2.2 Accès Internet"),
      P("Le serveur et le site démarrent sans Internet une fois les dépendances installées, mais certaines fonctions s'appuient sur des services externes :"),
      *BUL(["<b>Installation</b> (" + M("npm install") + ", une seule fois) : téléchargement d'Express, Gemini SDK, dotenv, nodemailer.",
            "<b>Assistant IA</b> : API Gemini (Google). <b>Guidage par la route</b> : Google Routes API (facultatif).",
            "<b>Carte</b> : fonds de carte OpenStreetMap / CARTO / OpenFreeMap (la bibliothèque Leaflet est incluse dans le dossier).",
            "<b>Polices</b> : Google Fonts. <b>Traduction arabe</b> : Google Traduction, chargée seulement si on choisit l'arabe."]),
      H2("2.3 Fichiers de configuration présents dans le dossier"),
      *TABLE([["Fichier", "Rôle", "Secret ?"],
              [".env", "Configuration du serveur (clé Gemini, modèles, port…). Lu par server.js au démarrage.", "<b>Oui</b> — ne jamais partager"],
              [".env.example", "Modèle vide à copier en .env.", "Non"],
              ["js/config.js", "Clés lues par le navigateur (assistant IA en mode direct, guidage). Déjà rempli.", "<b>Visible par tout visiteur du site</b>"],
              ["js/config.example.js", "Modèle vide de config.js.", "Non"],
              ["js/serveur.js", "Adresse du serveur en ligne (vide en local).", "Non"]], [3.6, 8.6, 4.4], mono_cols=(0,)),
      PageBreak()]

# ================================================================== 3. LANCER
S += [H1("3. Lancer le projet"),
      H2("3.1 Trois façons de démarrer"),
      *TABLE([["Méthode", "Étapes"],
              ["Double-clic (le plus simple)", "Windows : " + M("start.bat") + " — Mac / Linux : " + M("start.sh") + ". Le script vérifie Node, installe les dépendances "
                                              "si besoin, crée .env à partir du modèle, propose de coller une clé Gemini si elle manque, ouvre le navigateur et lance le serveur."],
              ["VS Code", "Fichier ▸ Ouvrir le dossier… ▸ ruralink, puis touche <b>F5</b> (« Lancer RURALINK »)."],
              ["Terminal", M("npm install") + " (première fois seulement) puis " + M("npm start") + ". Ouvrir http://localhost:3000. Arrêter : Ctrl+C."]], [4.2, 12.4]),
      H2("3.2 Ce qui se passe au démarrage, dans l'ordre"),
      *TABLE([["#", "Étape", "Détail"],
              ["1", "Vérification de SQLite", M("npm start") + " exécute d'abord " + M("server/verifier-sqlite.js") + " (script « prestart »). Il ne bloque jamais le démarrage."],
              ["2", "Lecture de la configuration", M("server/server.js") + " charge " + M(".env") + ". Sans clé Gemini : avertissement, le site marche mais l'assistant IA est désactivé."],
              ["3", "Chargement des données", "Lecture de " + M("data/data.json") + " : 792 douars en mémoire (indice, rang de priorité, communes)."],
              ["4", "Ouverture de la base", M("db.js") + " crée le dossier " + M("database/") + " si besoin, ouvre " + M("ruralink.db") + " (créé s'il n'existe pas), active le mode WAL et les clés étrangères."],
              ["5", "Création de la structure", "Exécution de " + M("database/schema.sql") + " : 9 tables et 10 types d'aide. Ce script est idempotent : relancé, il ne détruit rien."],
              ["6", "Installation des comptes", M("auth.js") + " déclare les routes " + M("/api/auth/…") + ", prépare le faux hachage anti-énumération et, si " + M("SMTP_HOST") + " est défini, le transport mail."],
              ["7", "Fichiers publics et API", "Publication de index.html, css, js, vendor, assets, data ; routes " + M("/api/…") + ". Les dossiers server, database, pipeline, docs, .env restent privés."],
              ["8", "Écoute du port", "Le terminal affiche " + M("RURALINK : http://localhost:3000") + " (port par défaut 3000, modifiable par " + M("PORT") + ")."],
              ["9", "Comptes de test", "Juste après l'écoute, " + M("demo.js") + " crée les deux comptes de test <b>si les conditions sont réunies</b> (voir §4.1)."]],
             [0.8, 4.2, 11.6]),
      H2("3.3 Ce qui est créé sur le disque"),
      *TABLE([["Élément", "Quand", "Contenu"],
              ["node_modules/", "npm install", "Dépendances Node (Express, @google/genai, dotenv, nodemailer)."],
              [".env", "start.bat / start.sh si absent", "Copie de .env.example."],
              ["database/ruralink.db", "1er démarrage", "La base SQLite (tables vides + 10 types d'aide)."],
              ["database/ruralink.db-wal, -shm", "pendant l'exécution", "Fichiers du mode WAL : normaux, ne pas les supprimer serveur allumé."]], [4.8, 4.4, 7.4], mono_cols=(0,)),
      NOTE("<b>Test sans serveur.</b> Ouvrir directement " + M("index.html") + " (ou Live Server) affiche carte, tableau, communes et pluie, et l'assistant IA fonctionne en mode direct. "
           "En revanche, il n'y a pas de comptes ni de base : les interventions restent dans le navigateur (démonstration).", "bleu"),
      PageBreak()]

# ================================================================== 4. COMPTES
S += [H1("4. Les comptes créés avant le lancement"),
      P("Ce chapitre répond à la question : <i>« quels comptes existent au moment où le site démarre ? »</i>"),
      *TABLE([["Situation", "Comptes présents au départ"],
              ["Local, premier lancement, sans SMTP", "<b>2 comptes de test</b> (aidant et habitant), créés automatiquement."],
              ["Local, base déjà utilisée", "Ceux qui existent déjà ; rien n'est ajouté (la base n'est plus vide)."],
              ["Production (NODE_ENV=production)", "<b>Aucun</b> : base vide. Les premiers comptes sont de vrais utilisateurs."],
              ["SMTP configuré ou RURALINK_DEMO=0", "<b>Aucun</b> compte de test."],
              ["Administrateur", "<b>Pas de compte</b> : accès par un code secret (RURALINK_ADMIN_CODE), voir §4.2."]], [6.2, 10.4]),
      H2("4.1 Les deux comptes de test"),
      *TABLE([["", "Compte aidant", "Compte habitant (« j'ai besoin d'aide »)"],
              ["Adresse mail", M("aidant@demo.ma"), M("habitant@demo.ma")],
              ["Mot de passe", M("Demo1234"), M("Demo1234")],
              ["Rôle (role_app)", "aidant", "beneficiaire"],
              ["Profil", "bénévole", "habitant"],
              ["Nom affiché", "Amine Demo", "Fatima Demo"],
              ["Type d'acteur", "benevole", "foyer"],
              ["Douar rattaché", "aucun", f"premier douar de data.json (code {PREMIER[0]})"],
              ["À utiliser dans la page", "Interventions", "Besoin d'aide"],
              ["Mail vérifié", "oui (immédiatement)", "oui (immédiatement)"],
              ["Coordonnées (acteur_contact)", "+212600000000, « Adresse de démonstration », consentement donné", "idem"]], [4, 6, 6.6]),
      P("<b>Lignes créées dans la base</b> : pour chaque compte, 1 ligne " + M("utilisateur") + " (mot de passe haché avec scrypt, jamais en clair), 1 ligne " + M("acteur") +
        " et 1 ligne " + M("acteur_contact") + " — soit 6 lignes au total. Aucune session, aucun besoin, aucune intervention n'est créé."),
      P("<b>Conditions de création</b> (" + M("server/demo.js") + "). Les comptes sont créés seulement si <b>les quatre</b> conditions sont vraies :"),
      *BUL(["la table " + M("utilisateur") + " est vide (aucun compte n'existe encore) ;",
            M("RURALINK_DEMO") + " n'est pas égal à " + M("0") + " dans .env ;",
            M("NODE_ENV") + " n'est pas " + M("production") + " ;",
            M("SMTP_HOST") + " n'est pas défini."]),
      P("Quand ils sont créés, le terminal affiche un cadre « COMPTES DE TEST » avec les adresses et le mot de passe."),
      NOTE("<b>Les mots de passe des comptes de test sont publics</b> (ils sont écrits dans ce guide et dans le README). Ils ne doivent jamais exister sur un site accessible "
           "à d'autres personnes. En production, ils ne sont de toute façon pas créés ; si une base de test a été copiée en ligne, il faut la réinitialiser (§6).", "warn"),
      H2("4.2 L'administrateur : pas un compte, un code"),
      P("Il n'existe pas de compte administrateur. L'<b>export CSV des interventions</b> est protégé par un code défini dans " + M(".env") + " : " + M("RURALINK_ADMIN_CODE=…") +
        " (8 caractères minimum). Ce code est <b>désactivé par défaut</b> (ligne commentée) : tant qu'il n'est pas défini, l'export est refusé à tout le monde. "
        "Pour l'utiliser : définir le code, relancer le serveur, puis ouvrir l'onglet Interventions ▸ lien « Accès administrateur » en bas de page. "
        "Limite : 10 essais par minute et par adresse IP."),
      H2("4.3 Comptes créés par de vrais utilisateurs"),
      *TABLE([["Étape", "Ce qui se passe"],
              ["1. Formulaire", "L'utilisateur choisit « Besoin d'aide » (bénéficiaire) ou « Interventions » (aidant) et remplit : prénom, nom, mail, téléphone, adresse, profil, "
                                "mot de passe, consentement (et douar pour un bénéficiaire)."],
              ["2. Validation", "Le serveur contrôle chaque champ (§7.2 de la documentation). En cas d'erreur, un message clair est renvoyé et rien n'est créé."],
              ["3. Création", "Dans une transaction : lignes utilisateur + acteur + acteur_contact. Si le mail existe déjà et est validé, <b>le titulaire est prévenu par mail</b> "
                              "et l'auteur de la demande reçoit la même réponse neutre."],
              ["4a. Sans SMTP", "Le compte est <b>validé immédiatement</b> et la session s'ouvre : aucun code à saisir. Rappel : l'adresse mail n'est alors pas vérifiée."],
              ["4b. Avec SMTP", "Un code à 6 chiffres est envoyé (valable 15 minutes, 5 essais). Le compte ne peut pas se connecter avant validation."],
              ["5. Connexion", "Sessions de 12 heures, ou 30 jours avec « se souvenir de moi ». 5 mauvais mots de passe par compte et par 15 minutes au maximum."]], [3, 13.6]),
      P("<b>Mot de passe oublié</b> : un code est envoyé par mail ; sans SMTP, il s'affiche dans le terminal du serveur (développement uniquement) ; après changement, toutes les sessions du compte sont fermées."),
      H2("4.4 Les « acteurs » créés sans compte"),
      P("Quand un aidant connecté enregistre une intervention au nom d'une organisation (par exemple « Association Tamount »), le serveur retrouve ou crée un <i>acteur</i> pour cette "
        "organisation. Cet acteur n'a ni mot de passe ni coordonnées : c'est seulement une étiquette qui regroupe les interventions de l'organisation."),
      PageBreak()]

# ================================================================== 5. PARCOURS DE TEST
S += [H1("5. Vérifier que tout fonctionne"),
      H2("5.1 Parcours de test complet (5 minutes)"),
      *TABLE([["#", "Action", "Résultat attendu"],
              ["1", "Ouvrir http://localhost:3000", "Le site s'affiche ; la carte montre les douars colorés ; le menu ☰ propose 8 onglets."],
              ["2", "Ouvrir " + M("http://localhost:3000/api/health"), "Réponse " + M('{"ok":true,"ia":true,…,"douars":792}') + " (ia = false si la clé Gemini manque)."],
              ["3", "Onglet « Besoin d'aide » ▸ se connecter avec " + M("habitant@demo.ma"), "Accès à la déclaration de besoin et à « Mes besoins »."],
              ["4", "Déclarer un besoin (douar, type, urgence, personnes)", "Le besoin apparaît dans « Mes besoins » : <b>en attente</b>. Un doublon dans les 24 h est refusé."],
              ["5", "Se déconnecter, puis se connecter avec " + M("aidant@demo.ma") + " ▸ onglet « Interventions »", "Le besoin est visible dans la liste des besoins à traiter, sans nom ni téléphone."],
              ["6", "« Prendre en charge », choisir une date, enregistrer", "Intervention <b>planifiée</b> ; le besoin passe « pris en charge »."],
              ["7", "« Démarrer » puis « Clôturer » (nombre de bénéficiaires, quantité)", "Intervention <b>réalisée</b> ; plus aucun changement possible sur elle."],
              ["8", "Se reconnecter en habitant ▸ « Mes besoins »", "Le besoin est <b>satisfait</b>."],
              ["9", "Ouvrir l'assistant IA : « Quels sont les 5 douars prioritaires ? »", "Réponse citant des douars du top de la priorité, avec indice et niveau."],
              ["10", "Boutons FR / AR (langue) et Thème", "La page change de langue (Internet requis) et de thème."]], [0.8, 7.4, 8.4]),
      H2("5.2 Variantes utiles"),
      *BUL(["<b>Annulation</b> : annuler une intervention sans motif est refusé ; avec motif, le besoin redevient « en attente ».",
            "<b>Création d'un vrai compte</b> : l'inscription valide immédiatement le compte (sans SMTP) et ouvre la session.",
            "<b>Contrôle de la base</b> : la table " + M("journal_statut") + " contient une ligne par changement de statut (qui, quand)."]),
      PageBreak()]

# ================================================================== 6. CONFIG .env
S += [H1("6. Configuration et réinitialisation"),
      H2("6.1 Variables du fichier .env"),
      *TABLE([["Variable", "Valeur par défaut", "Rôle"],
              ["GEMINI_API_KEY", "(vide)", "Clé de l'assistant IA côté serveur. Sans clé : le reste fonctionne."],
              ["GEMINI_MODEL / GEMINI_FALLBACK_MODEL", "gemini-2.5-flash / gemini-2.5-flash-lite", "Modèle principal et modèle de secours (si surcharge 503)."],
              ["GEMINI_THINKING, GEMINI_TIMEOUT_MS", "(vide) / 90000", "Réglage Gemini 3 ; délai maximal d'une réponse."],
              ["GOOGLE_ROUTES_KEY", "(vide)", "Distances par la route pour le guidage. Sans elle : distances à vol d'oiseau."],
              ["PORT", "3000", "Port du site."],
              ["RURALINK_ADMIN_CODE", "(désactivé)", "Active l'export CSV des interventions (8 caractères minimum)."],
              ["RURALINK_DEMO", "(actif)", "0 = ne pas créer les comptes de test."],
              ["RURALINK_AUTO_VERIFY", "(actif sans SMTP)", "0 = exiger un code mail même sans SMTP."],
              ["SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM", "(vide)", "Envoi des codes par mail ; active la vérification des adresses."],
              ["DB_FILE", "database/ruralink.db", "Autre emplacement du fichier SQLite (obligatoire avec un disque persistant)."],
              ["ALLOWED_ORIGINS", "(toutes)", "Liste d'origines autorisées (CORS), si le site est hébergé à part du serveur."],
              ["NODE_ENV", "(vide)", "production : jamais de comptes de test."]], [5.2, 4.2, 7.2], mono_cols=(0,)),
      H2("6.2 Repartir de zéro"),
      *BUL(["Arrêter le serveur (Ctrl+C).",
            "Supprimer " + M("database/ruralink.db") + " (et " + M("ruralink.db-wal") + ", " + M("ruralink.db-shm") + " s'ils existent).",
            "Relancer : la base est recréée vide, et les comptes de test sont recréés (si les conditions du §4.1 sont remplies).",
            "<b>Tout est perdu</b> : comptes, besoins, interventions, journal. Faire une copie du fichier avant si nécessaire."]),
      H2("6.3 Supprimer seulement les comptes de test"),
      P("Il n'y a pas de page d'administration des comptes. Si les comptes de test n'ont créé aucun besoin ni aucune intervention, ils peuvent être supprimés avec un outil SQLite "
        "(" + M("DELETE FROM utilisateur WHERE email LIKE '%@demo.ma'") + ", serveur arrêté) : les lignes acteur, acteur_contact et session liées disparaissent automatiquement. "
        "Si ces comptes ont déjà créé des besoins, la suppression est refusée par les clés étrangères : réinitialiser la base (§6.2). Pour qu'ils ne soient pas recréés : "
        + M("RURALINK_DEMO=0") + "."),
      H2("6.4 Sauvegarde"),
      P("Toute la vie du site tient dans " + M("ruralink.db") + ". Pour sauvegarder : arrêter le serveur puis copier le fichier (avec ses éventuels fichiers -wal et -shm). "
        "Pour restaurer : serveur arrêté, remettre le fichier à sa place."),
      PageBreak()]

# ================================================================== 7. CLÉS ET SECRETS
S += [H1("7. Clés et secrets"),
      P("Le projet utilise trois clés Google, à des endroits différents. Cette distinction est la plus importante avant de partager ou d'héberger le dossier."),
      *TABLE([["Clé", "Où elle est", "Qui peut la lire", "Usage"],
              ["Clé Gemini (serveur)", M(".env") + " → GEMINI_API_KEY", "Le serveur seulement", "Assistant IA via /api/chat."],
              ["Clé Gemini (navigateur)", M("js/config.js") + " → GEMINI_API_KEY", "<b>Tout visiteur du site</b> (le fichier est servi tel quel)", "Assistant IA en mode direct."],
              ["Clé Google Routes", M(".env") + " et " + M("js/config.js") + " → GOOGLE_ROUTES_KEY", "Serveur ; <b>et tout visiteur</b> via config.js", "Distances et étapes de trajet pour le guidage."]],
             [3.4, 5, 4.6, 3.6]),
      P("Dans ce dossier, les clés sont déjà renseignées pour que l'assistant fonctionne immédiatement chez toute personne qui ouvre le projet : c'est un choix pratique pour une "
        "démonstration. Il a une conséquence : <b>quiconque reçoit le dossier (ou visite le site en ligne) peut lire ces clés et les utiliser</b>, aux frais et sur les quotas de leur propriétaire."),
      H2("7.1 Précautions recommandées"),
      *BUL(["<b>Avant de partager le zip</b> à des personnes que vous ne connaissez pas, ou avant la mise en ligne : créer des clés dédiées à ce usage, puis révoquer les clés actuelles "
            "dans Google AI Studio / Google Cloud Console.",
            "<b>Restreindre chaque clé</b> : clé du navigateur limitée aux domaines du site (référents HTTP) et à l'API concernée ; clé Routes limitée à la seule Routes API.",
            "<b>Fixer des quotas et une alerte de budget</b> dans Google Cloud pour limiter un éventuel abus.",
            "<b>En ligne</b> : laisser " + M("js/config.js") + " vide (l'assistant passe alors par le serveur, qui garde la clé) ; ne mettre les clés que dans les variables de l'hébergeur.",
            "<b>GitHub</b> : le fichier " + M(".gitignore") + " exclut " + M(".env") + ", " + M("js/config.js") + " et " + M("database/*.db") + ". Utiliser un dépôt <b>privé</b> et vérifier avec " + M("git status") + " avant chaque envoi.",
            "Une clé exposée par erreur doit être considérée comme compromise : la révoquer immédiatement."]),
      PageBreak()]

# ================================================================== 8. CHECK-LIST PRODUCTION
S += [H1("8. Check-list avant la mise en ligne"),
      P("À parcourir dans l'ordre. L'hébergement décrit dans " + M("docs/DEPLOY.md") + " (Render) sert d'exemple ; les mêmes points valent pour tout hébergeur."),
      *TABLE([["☐", "Point à vérifier", "Pourquoi"],
              ["☐", "<b>Disque persistant</b> pour la base, et " + M("DB_FILE") + " pointant dessus (ex. /var/data/ruralink.db)", "Sans disque persistant (offre gratuite de Render), la base est effacée à chaque redémarrage : tous les comptes disparaissent."],
              ["☐", M("NODE_ENV=production"), "Empêche la création des comptes de test (déjà réglé dans render.yaml)."],
              ["☐", "Aucune ancienne base de test copiée en ligne", "Une base copiée de votre ordinateur contiendrait les comptes de test et leur mot de passe public."],
              ["☐", "<b>HTTPS</b> actif", "Les mots de passe et jetons de session transitent par le réseau."],
              ["☐", "Variables de l'hébergeur : GEMINI_API_KEY, RURALINK_ADMIN_CODE, GOOGLE_ROUTES_KEY", "Les secrets restent côté serveur, jamais dans le code."],
              ["☐", "<b>SMTP configuré</b> (SMTP_HOST, PORT, USER, PASS, FROM)", "Sans lui : adresses mail non vérifiées (n'importe qui peut créer un compte avec une fausse adresse) et « mot de passe oublié » inutilisable."],
              ["☐", M("js/config.js") + " vidé ou clés restreintes", "Ce fichier est lisible par tous les visiteurs (voir §7)."],
              ["☐", M("js/serveur.js") + " : adresse du serveur, si le site est hébergé séparément ; " + M("ALLOWED_ORIGINS") + " renseigné", "Autorise le site à appeler l'API ; évite que n'importe quel domaine l'utilise."],
              ["☐", "Dépôt GitHub <b>privé</b> ; .env, config.js, *.db absents de l'historique", "Évite de publier des secrets et des données personnelles."],
              ["☐", M("/api/health") + " répond " + M("ok:true") + " et " + M("ia:true"), "Confirme que le serveur, les données et l'IA sont opérationnels."],
              ["☐", "Parcours de test du §5 refait en ligne avec de vrais comptes, puis comptes d'essai supprimés ou base réinitialisée avant l'ouverture au public", "Valide l'ensemble de la chaîne dans les conditions réelles."],
              ["☐", "Sauvegarde régulière de " + M("ruralink.db") + " prévue", "C'est la seule copie des comptes, besoins et interventions."],
              ["☐", "Conformité : consentement affiché à l'inscription, aucune coordonnée publiée", "Loi marocaine 09-08 sur la protection des données personnelles."]],
             [0.8, 8.4, 7.4]),
      NOTE("<b>Hébergement gratuit.</b> Sur Render (offre gratuite), le service s'endort après inactivité : la première visite peut durer environ une minute, et le site "
           "attend jusqu'à 60 secondes que le serveur se réveille avant de signaler une indisponibilité.", "bleu"),
      PageBreak()]

# ================================================================== 9. DÉPANNAGE
S += [H1("9. Dépannage"),
      *TABLE([["Symptôme", "Cause probable", "Solution"],
              ["« Node.js n'est pas installé »", "Node absent ou terminal ouvert avant l'installation.", "Installer Node 22 LTS (nodejs.org), fermer puis rouvrir le terminal."],
              ["« SQLite indisponible »", "Node plus ancien que 22.5 et installation de better-sqlite3 impossible (hors-ligne).", "Installer Node 22 LTS ; en attendant, le site et l'IA marchent, pas les comptes."],
              ["Port déjà utilisé (EADDRINUSE)", "RURALINK tourne déjà dans un autre terminal.", "Fermer l'autre terminal ou changer " + M("PORT") + " dans .env."],
              ["Assistant IA désactivé", "GEMINI_API_KEY absente ou invalide.", "Renseigner la clé dans .env puis relancer ; vérifier " + M("/api/health") + "."],
              ["Assistant IA : « surchargé »", "Modèle principal saturé (503).", "Réessayer : le serveur bascule seul sur le modèle de secours."],
              ["« Trop de requêtes »", "Limite de débit (chat 15 / min, écritures 60 / min, essais de connexion).", "Attendre une minute (ou 15 minutes pour les essais de mot de passe)."],
              ["Pas de connexion / comptes indisponibles", "Site ouvert sans serveur (index.html ou aperçu).", "Lancer " + M("npm start") + " et utiliser http://localhost:3000."],
              ["Code mail jamais reçu", "SMTP non configuré (le code s'affiche dans le terminal) ou mal configuré.", "Lire le terminal du serveur ; vérifier les variables SMTP_*."],
              ["Besoin refusé : « déjà déclaré »", "Même douar et même type encore en attente depuis moins de 24 h.", "Normal (anti-doublon) ; attendre ou choisir un autre type."],
              ["« Limite atteinte : 10 déclarations par jour »", "Plafond quotidien par compte.", "Réessayer le lendemain."],
              ["Arabe qui ne s'affiche pas", "Google Traduction bloqué ou hors ligne.", "Vérifier la connexion Internet."],
              ["Après suppression de la base, comptes de test absents", "RURALINK_DEMO=0, SMTP défini ou NODE_ENV=production.", "Revoir les conditions du §4.1."]], [4.2, 5.6, 6.8])]

if __name__ == "__main__":
    sortie = os.path.join(RACINE, "docs", "RURALINK_Guide_Lancement.pdf")
    doc = Doc(sortie, "Guide de lancement", "Processus de lancement, comptes créés avant la mise en ligne, check-list")
    doc.multiBuild(S)
    print("écrit :", sortie)
