"""Génère docs/RURALINK_Documentation_Projet.pdf : le projet expliqué de A à Z.
Usage (depuis la racine) :  python docs/build_documentation.py      (nécessite reportlab)
Les chiffres sont lus dans data/data.json et data/analysis.json : le document reste exact après un recalcul."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _pdfkit import *  # noqa: E402,F401,F403
from reportlab.platypus import NextPageTemplate  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RACINE, "data", "data.json"), encoding="utf-8"))
A = json.load(open(os.path.join(RACINE, "data", "analysis.json"), encoding="utf-8"))
ROWS = D["rows"]
N = len(ROWS)
POP = sum(r[7] for r in ROWS)
MEN = sum(r[6] for r in ROWS)
EXACTS = sum(1 for r in ROWS if r[9] and r[9][2] == 1)
NIV = A["niveaux"]
NOMS_NIV = ["Critique", "Fragile", "Correct", "Bien desservi"]
fmt = lambda n: f"{int(n):,}".replace(",", " ")  # noqa: E731

_T = [("ruralink/", ""), ("├─ index.html", "Page unique du site (charge les scripts)"),
      ("├─ package.json", "Dépendances Node et commandes npm"), ("├─ README.md", "Prise en main rapide"),
      ("├─ .env  /  .env.example", "Configuration locale (clés, port)  /  modèle"),
      ("├─ start.bat  /  start.sh", "Lancement en un double-clic (Windows / Mac-Linux)"),
      ("├─ render.yaml", "Déploiement Render (facultatif)"), ("├─ .vscode/", "F5 = lancer le serveur"),
      ("├─ assets/", "Logo"), ("├─ css/", "style.css (tout le design), chatbot.css"),
      ("├─ js/", "Code du site (navigateur)"),
      ("│   ├─ app.js", "Application : carte, tableau, formulaires, comptes"),
      ("│   ├─ chatbot.js", "Fenêtre de l'assistant IA"), ("│   ├─ gemini-direct.js", "Assistant IA sans serveur (mode direct)"),
      ("│   ├─ langue.js", "Bouton FR / AR (langue)"), ("│   ├─ serveur.js", "Adresse du serveur en ligne"),
      ("│   └─ config.js", "Clés côté navigateur (facultatif)"),
      ("├─ vendor/leaflet/", "Bibliothèque de carte (incluse, hors ligne)"),
      ("├─ data/", "Données calculées lues par le site"),
      ("│   ├─ data.json, data.js", "Douars + indice (même contenu, 2 formats)"),
      ("│   ├─ analysis.json", "Statistiques de validation"), ("│   ├─ risque_pluie.js", "Risque de pluie par douar"),
      ("│   └─ raw/", "CSV sources (non publics)"), ("├─ server/", "Serveur Node"),
      ("│   ├─ server.js", "Routes, assistant IA, fichiers publics"), ("│   ├─ auth.js", "Comptes, sessions, mots de passe"),
      ("│   ├─ db.js", "Base SQLite et règles métier"), ("│   ├─ demo.js", "Comptes de test du premier lancement"),
      ("│   └─ verifier-sqlite.js", "Vérifie SQLite avant le démarrage"),
      ("├─ database/schema.sql", "Structure de la base (ruralink.db créé tout seul)"),
      ("├─ pipeline/", "Calcul de l'indice (Python)"), ("├─ docs/", "PDF, DEPLOY.md, scripts de génération"),
      ("└─ archive/", "Éléments inutilisés (ancienne base PostgreSQL…)")]
ARBRE = "\n".join(a.ljust(30) + b for a, b in _T)

S = []  # histoire du document

# ====================================================================== COUVERTURE
S += [SP(8.6 * cm), P("Documentation complète du projet", "coverh"),
      P("Ce document explique RURALINK de A à Z : à quoi sert l'application, d'où viennent les données, comment l'indice "
        "est calculé, comment la base de données est construite, comment le serveur, les comptes et l'assistant IA "
        "fonctionnent, et comment chaque dossier du code source est organisé."),
      SP(6),
      *TABLE([["Projet", "RURALINK — indice d'accès des douars de la province de Chefchaouen (Maroc)"],
              ["Contenu", f"{N} douars · 27 communes · {len(D['cercles'])} cercles · {fmt(POP)} habitants"],
              ["Technologies", "JavaScript (navigateur), Node.js + Express (serveur), SQLite (base), Python (calcul de l'indice), "
                               "Gemini (assistant IA), Leaflet (carte)"],
              ["Version du dossier", "ruralink_final v10 (réorganisé)"]], [3.6, 13], header=False),
      NextPageTemplate("std"), PageBreak(),
      P("Table des matières", "coverh"), toc(), PageBreak()]

# ====================================================================== 1. PRÉSENTATION
S += [H1("1. Présentation du projet"),
      P("<b>RURALINK</b> est une application web d'aide à la décision destinée aux donateurs, associations et bénévoles. "
        "Elle répond à trois questions : <i>quels douars (hameaux ruraux) ont le plus besoin d'aide ? quel type d'aide ? "
        "par où commencer ?</i>"),
      P("Pour cela, l'application mesure l'<b>accès physique</b> de chaque douar à six services de base (centre de santé, école "
        "primaire, collège, lycée, route goudronnée, piste carrossable), en kilomètres. Ces distances sont transformées en "
        "un <b>indice d'accès de 0 à 99</b> (bas = besoin élevé), puis en un <b>rang de priorité</b> qui tient aussi compte du "
        "nombre d'habitants."),
      H2("1.1 Chiffres clés"),
      *TABLE([["Indicateur", "Valeur"],
              ["Douars analysés", f"{N}"],
              ["Population / ménages", f"{fmt(POP)} habitants / {fmt(MEN)} ménages"],
              ["Communes / cercles", f"27 communes / {len(D['cercles'])} cercles ({', '.join(D['cercles'])})"],
              ["Distances mesurées / estimées", f"{A['n_mesures']} mesurées / {A['n_estimes']} estimées ({fmt(A['pop_estimes'])} habitants)"],
              ["Positions GPS exactes / approximatives", f"{EXACTS} exactes / {N - EXACTS} approximatives (appariement par nom avec OpenStreetMap)"],
              ["Douars « multi-privés » (au moins 1/3 du poids en privation)", f"{A['multi_prives']} douars ({fmt(A['pop_multi'])} habitants)"],
              ["Cohérence interne (alpha de Cronbach)", f"{A['alpha']:.2f}"]], [8, 8.6]),
      H2("1.2 Répartition par niveau"),
      *TABLE([["Niveau (indice renforcé)", "Seuil", "Douars", "Habitants"]] +
             [[NOMS_NIV[i], ["< 36", "36 à 59", "60 à 78", "≥ 79"][i], str(NIV[str(i)]["n"]), fmt(NIV[str(i)]["pop"])] for i in range(4)],
             [5, 3, 3.6, 5]),
      H2("1.3 Ce que fait l'application"),
      *BUL(["<b>Explorer</b> : carte interactive, tableau triable, vue par commune, page « Comprendre l'indice », page « Pluie et alertes ».",
            "<b>Agir</b> : « Que donner ? » (type d'aide conseillé selon le point faible du douar), « Besoin d'aide » (les habitants "
            "déclarent un besoin), « Interventions » (les aidants prennent en charge, planifient, clôturent).",
            "<b>Assistant IA</b> (Gemini) : répond sur les douars, l'indice, et guide un utilisateur localisé vers une destination.",
            "<b>Comptes</b> : deux types — « j'ai besoin d'aide » (bénéficiaire) et aidant — avec sécurité des mots de passe et des sessions.",
            "<b>Bilingue</b> : français et arabe (traduction automatique Google), thème clair / sombre."]),
      PageBreak()]

# ====================================================================== 2. ARCHITECTURE
d = Drawing(470, 235)
box(d, 0, 170, 135, 55, "Pipeline Python", ["pipeline/*.py", "lit data/raw/*.csv"])
box(d, 175, 170, 150, 55, "Données calculées", ["data/data.json · data.js", "analysis.json · risque_pluie.js"])
box(d, 0, 70, 135, 62, "Navigateur (le site)", ["index.html · js/ · css/", "carte Leaflet · onglets"], BLEU_CLAIR, BLEU)
box(d, 175, 70, 150, 62, "Serveur Node + Express", ["server/server.js · auth.js", "db.js · demo.js"], BLEU_CLAIR, BLEU)
box(d, 365, 70, 105, 62, "Base SQLite", ["database/", "ruralink.db"], ORANGE_CLAIR, ORANGE)
box(d, 175, 0, 150, 38, "API Gemini (Google)", ["assistant IA"], GRIS_CLAIR, GRIS)
box(d, 365, 0, 105, 38, "Routes API (Google)", ["trajets, facultatif"], GRIS_CLAIR, GRIS)
fleche(d, 135, 197, 175, 197, "génère")
fleche(d, 215, 170, 80, 132, "lit (data.js)")
fleche(d, 250, 170, 250, 132, "lit (data.json)", dx=-34)
fleche(d, 135, 100, 175, 100, "HTTP / JSON", double=True)
fleche(d, 325, 100, 365, 100, "SQL", double=True)
fleche(d, 225, 70, 225, 38, "")
fleche(d, 300, 70, 400, 38, "")
fleche(d, 60, 70, 175, 20, "mode direct", col=BLEU, dx=-22, dy=-12)
S += [H1("2. Architecture générale"),
      P("RURALINK sépare trois mondes : le <b>calcul</b> de l'indice (Python, hors ligne), le <b>site</b> (JavaScript pur dans le "
        "navigateur) et le <b>serveur</b> (Node.js) qui gère les comptes, les besoins, les interventions et l'assistant IA."),
      d, P("Figure 1 — Vue d'ensemble des composants et de leurs échanges.", "cap"),
      H2("2.1 Rôle de chaque composant"),
      *TABLE([["Composant", "Rôle", "Remarque"],
              ["Pipeline Python", "Lit les CSV sources, impute les distances manquantes, calcule indices, niveaux, privations, priorité, profils, "
                                  "incertitude. Écrit data.json, data.js, analysis.json.", "Exécuté à la demande, pas par le site."],
              ["Données calculées", "Lues par le navigateur (data.js) et par le serveur (data.json).", "Le site fonctionne sans base de données pour tout ce qui est lecture."],
              ["Navigateur", "Affiche carte, tableau, communes, formulaires. Recalcule en direct l'indice quand on change les poids.", "JavaScript pur, aucune dépendance."],
              ["Serveur Express", "Sert le site, expose /api/…, applique les règles métier, appelle Gemini et Google Routes.", "Node 22+ (SQLite intégré)."],
              ["SQLite", "Comptes, sessions, besoins, interventions, journal des statuts.", "Un seul fichier, créé automatiquement."],
              ["Gemini / Routes API", "Réponses de l'assistant ; distances par la route pour le guidage.", "Facultatifs : le reste marche sans."]],
             [3.3, 8.6, 4.7]),
      H2("2.2 Deux modes de fonctionnement"),
      *BUL(["<b>Mode serveur</b> (<font face='DVM'>npm start</font>, http://localhost:3000) : tout fonctionne — comptes, besoins, "
            "interventions, export, assistant IA via <font face='DVM'>/api/chat</font>.",
            "<b>Mode direct</b> (ouverture de <font face='DVM'>index.html</font> sans serveur, Live Server, aperçu) : carte, tableau, "
            "communes, pluie fonctionnent. L'assistant IA appelle Gemini directement depuis le navigateur avec la clé de "
            "<font face='DVM'>js/config.js</font>. Les interventions restent dans le navigateur (démonstration) et les comptes sont indisponibles."]),
      PageBreak()]

# ====================================================================== 3. ARBORESCENCE
S += [H1("3. Organisation du code source"),
      P("Le dossier a été rangé pour que chaque chose ait une place unique. Le site public, le serveur, la base, le calcul, la "
        "documentation et l'archive sont dans des dossiers séparés."),
      CODE(ARBRE),
      H2("3.1 Ce qui est public et ce qui ne l'est pas"),
      P("Le serveur ne publie que <font face='DVM'>index.html</font> et les dossiers <font face='DVM'>css, js, vendor, assets, data</font>. "
        "Les dossiers <font face='DVM'>server, database, pipeline, docs, archive</font> et le fichier <font face='DVM'>.env</font> ne sont "
        "jamais servis ; <font face='DVM'>data/raw</font> renvoie une erreur 404."),
      H2("3.2 Nettoyage effectué sur ce dossier"),
      *BUL(["<font face='DVM'>database/postgres-archive</font>, <font face='DVM'>extras/</font> → regroupés dans <font face='DVM'>archive/</font> (aucun fichier supprimé).",
            "<font face='DVM'>DEPLOY.md</font> → <font face='DVM'>docs/</font>. Références obsolètes corrigées (anciens chemins <i>chatbot/.env</i>, "
            "<i>postgres-archive</i>).",
            "Chiffres corrigés dans le README : 5 cercles (et non 6), 456 positions exactes / 336 approximatives.",
            "Tous les fichiers JavaScript et Python vérifiés (syntaxe), création de la base et des comptes de test vérifiée après la réorganisation.",
            "<font face='DVM'>js/app.js</font> (≈ 4 700 lignes) a volontairement été laissé d'un seul tenant : il fonctionne et le découper "
            "sans tests automatiques risquerait de casser le site (voir §9)."]),
      PageBreak()]

# ====================================================================== 4. DONNÉES ET INDICE
S += [H1("4. Données et calcul de l'indice"),
      H2("4.1 Sources (data/raw/)"),
      *TABLE([["Fichier(s)", "Contenu"],
              ["chefchaouen_population.csv", "792 douars : code à 13 chiffres, nom, commune, cercle, fraction, type d'habitat, ménages, population, "
                                              "6 distances en km"],
              ["douars_rgph2024.csv / _detail.csv", "Recensement 2024 : douars par commune (noms arabes et français)"],
              ["villages.csv", "Positions OpenStreetMap (nom, longitude, latitude, statut de vérification)"],
              ["ecoles.csv, hopitaux_sante.csv, marches.csv, routes.csv", "Services et réseau routier (couches de la carte)"],
              ["hydro*.csv, montagnes_chefchaouen.csv, meteo*.csv", "Hydrographie, relief, climat et pluviométrie"],
              ["communes_indicateurs.csv", "Indicateurs par commune"]], [6.2, 10.4], mono_cols=(0,)),
      H2("4.2 Chaîne de calcul (pipeline/)"),
      *TABLE([["Étape", "Fonction (indexation.py)", "Ce qu'elle fait"],
              ["1. Chargement", "charger()", "Lit les CSV, associe commune / cercle / type d'habitat."],
              ["2. Imputation", "imputer()", f"Distances manquantes → médiane de la fraction (≥ 2 douars mesurés), sinon de la commune, sinon de la province. "
                                              f"{A['sources_imputation']['1']} douars par la fraction, {A['sources_imputation']['2']} par la commune."],
              ["3. Notation", "notes()", "Chaque distance devient une note de 5 à 99 (linéaire entre « bonne » et « mauvaise » distance)."],
              ["4. Indice", "indice_arith(), indice_geo()", "Indice arithmétique et indice <b>renforcé</b> (moyenne géométrique pondérée, non compensatoire)."],
              ["5. Niveaux", "jenks(), niveau()", "Seuils 36 / 60 / 79 issus des ruptures naturelles de Jenks : Critique, Fragile, Correct, Bien desservi."],
              ["6. Privations", "privations(), m0()", "Méthode Alkire-Foster : note < 55 = privation ; douar multi-privé si la part pondérée ≥ 1/3."],
              ["7. Priorité", "priorite()", "45 % déficit d'indice + 25 % intensité de privation + 30 % rang de population."],
              ["8. Profils", "profils()", "k-means (6 groupes) sur les notes standardisées ; chaque groupe reçoit un nom lisible."],
              ["9. Incertitude", "monte_carlo(), fiabilite()", "2 000 tirages de poids (Dirichlet) → stabilité du niveau → fiabilité faible / moyenne / haute."],
              ["10. Validation", "critic(), acp(), alpha_cronbach(), gini(), sensibilite_seuils()", "Poids objectifs (CRITIC), ACP, cohérence, inégalités, sensibilité aux seuils."],
              ["11. Positions", "positions(), couches()", "Appariement par nom avec OpenStreetMap pour placer les douars sur la carte."]],
             [2.6, 4.6, 9.4], mono_cols=(1,)),
      H2("4.3 Paramètres des six services"),
      *TABLE([["Code", "Service", "Distance « bonne » (note 99)", "Distance « mauvaise » (note 5)", "Poids expert"]] +
             [[s["k"], s["name"], f"≤ {s['good']} km", f"≥ {s['bad']} km", f"{s['w']} %"] for s in D["meta"]["stats"]],
             [1.6, 3, 4.6, 4.6, 2.8]),
      P("Les poids « experts » (25 / 15 / 15 / 15 / 20 / 10) sont un choix normatif. Les poids CRITIC (objectifs) et égaux (16,7 % chacun) "
        "sont proposés en comparaison ; l'utilisateur peut modifier les poids dans l'application, et l'indice est recalculé en direct par "
        "le navigateur avec les mêmes formules que le Python."),
      H2("4.4 Formules"),
      CODE("""note        = 99 - 94 × clamp((d - bon) / (mauvais - bon), 0, 1)      (arrondie à l'entier)
indice      = exp( Σ poids_i × ln(note_i) / Σ poids )                  (moyenne géométrique pondérée)
privation   = note_i < 55
c           = Σ poids_i des privations / Σ poids                       (intensité de privation)
priorité    = 100 × (0,45 × (100 - indice)/100 + 0,25 × c + 0,30 × rang_pop)"""),
      H2("4.5 Profils de douars (k-means)"),
      *TABLE([["Profil", "Douars", "Habitants", "Indice moyen"]] +
             [[p["nom"], str(p["n"]), fmt(p["pop"]), f"{p['ir']:.0f}"] for p in A["profils"]], [8.2, 2.4, 3, 3]),
      H2("4.6 Format de data/data.json"),
      P("Un seul fichier contient tout ce dont le site a besoin. Chaque douar est une ligne compacte :"),
      CODE("""meta      : stats (6 services), cuts, weights {expert, critic, egaux}, profils, priorite, seuils...
communes  : [[nom arabe, nom français], ...]            cercles : [noms]
geo       : couches de la carte (écoles, pistes, cascades, lacs, centres, villes)
rows[i]   = [ code (13 chiffres), nom, index commune, index cercle, fraction, type d'habitat,
              ménages, population,
              [6 distances en km],
              [latitude, longitude, 1 = exacte | 0 = approximative],
              [estimé, source d'imputation, profil, rang pop., fiabilité, ...] ]"""),
      P("<font face='DVM'>data.js</font> contient les mêmes données dans un fichier chargé directement par la page (variable "
        "<font face='DVM'>window.RURALINK_DATA</font>) : c'est pourquoi le site marche même sans serveur."),
      PageBreak()]

# ====================================================================== 5. BASE DE DONNÉES
e = Drawing(470, 262)
W_, H_ = 140, 58
box(e, 0, 200, W_, H_, "utilisateur", ["utilisateur_id (PK)", "email (unique) · mot_de_passe_hash", "role_app · profil · est_actif"], tsize=8.4)
box(e, 165, 200, W_, H_, "session", ["token_hash (PK)", "utilisateur_id (FK)", "persistante · expire_le"], BLEU_CLAIR, BLEU)
box(e, 330, 200, W_, H_, "code_email", ["code_id (PK)", "utilisateur_id (FK) · objet", "code_hash · essais · expire_le"], BLEU_CLAIR, BLEU)
box(e, 0, 105, W_, H_, "acteur", ["acteur_id (PK)", "utilisateur_id (FK) · role_acteur", "type_acteur · code_douar · competences"])
box(e, 165, 105, W_, H_, "acteur_contact", ["acteur_id (PK, FK)", "nom_complet · telephone", "email · adresse · consentement"], ORANGE_CLAIR, ORANGE)
box(e, 330, 105, W_, H_, "type_intervention", ["code (PK) · libelle", "famille · unite_defaut", "(10 types, liste fixe)"], GRIS_CLAIR, GRIS)
box(e, 0, 5, W_, H_, "demande_aide", ["demande_id (PK) · code_douar", "type · urgence · statut", "cree_par · beneficiaire_id (FK)"])
box(e, 165, 5, W_, H_, "intervention", ["intervention_id (PK) · code_douar", "type · statut · responsable_id (FK)", "demande_id (FK) · dates · quantités"])
box(e, 330, 5, W_, H_, "journal_statut", ["id (PK) · entite · entite_id", "ancien · nouveau", "change_par · change_le"], GRIS_CLAIR, GRIS)
fleche(e, 140, 229, 165, 229, "1 — n")
fleche(e, 305, 229, 330, 229, "")
d_ = 70
fleche(e, 70, 200, 70, 163, "1 — 1")
fleche(e, 140, 134, 165, 134, "1 — 1")
fleche(e, 70, 105, 70, 63, "bénéficiaire")
fleche(e, 110, 105, 190, 63, "responsable")
fleche(e, 140, 34, 165, 34, "répond à")
fleche(e, 400, 105, 280, 63, "")
fleche(e, 400, 105, 120, 63, "")
fleche(e, 305, 34, 330, 34, "")
S += [H1("5. Base de données (SQLite)"),
      P("La base est un <b>fichier unique</b>, <font face='DVM'>database/ruralink.db</font>, créé automatiquement au premier lancement par "
        "<font face='DVM'>server/db.js</font> qui exécute <font face='DVM'>database/schema.sql</font>. Le moteur est le module SQLite intégré à "
        "Node.js 22 (<font face='DVM'>node:sqlite</font>) ; avec un Node plus ancien, <font face='DVM'>verifier-sqlite.js</font> installe "
        "<font face='DVM'>better-sqlite3</font>. Réglages : mode WAL, clés étrangères activées, délai d'attente de 5 s en cas de verrou."),
      e, P("Figure 2 — Schéma des 9 tables (rectangle vert : cœur métier ; bleu : sécurité ; orange : données personnelles ; gris : références et journal).", "cap"),
      H2("5.1 Les tables"),
      *TABLE([["Table", "Rôle", "Colonnes principales"],
              ["utilisateur", "Un compte de connexion.", "email (unique, insensible à la casse), mot_de_passe_hash (scrypt), role_app (aidant | beneficiaire), "
                                                         "prenom, nom, profil, organisation, est_actif, email_verifie_le, derniere_connexion, dates."],
              ["acteur", "L'identité métier d'un compte, sans donnée personnelle.", "role_acteur, type_acteur (foyer, communauté, association, bénévole…), "
                                                                                    "nom_affiche, code_douar (bénéficiaires), competences (liste JSON de types d'aide)."],
              ["acteur_contact", "Coordonnées privées.", "nom_complet, telephone, email, adresse, consentement, consentement_le. "
                                                          "<b>Jamais envoyé</b> aux aidants, au chatbot ni à l'API publique."],
              ["session", "Sessions ouvertes.", "token_hash (SHA-256 du jeton ; le jeton n'est jamais stocké), persistante, cree_le, vu_le, expire_le."],
              ["code_email", "Codes à 6 chiffres.", "objet (verification | reinitialisation), code_hash, essais, expire_le, utilise_le."],
              ["type_intervention", "Liste fixe des types d'aide.", "code, libelle, famille, unite_defaut — 10 lignes insérées au démarrage."],
              ["demande_aide", "Un besoin déclaré.", "code_douar, type, description, nb_personnes, urgence (1 à 5), statut, motif_retrait, satisfaite_le, cree_par, beneficiaire_id."],
              ["intervention", "Une action d'un aidant.", "code_douar, type, responsable_id, titre, statut, date_planifiee, debut_reel, fin_reelle, nb_beneficiaires, "
                                                          "quantite_livree, unite, cout_estime_mad, notes, motif_annulation, demande_id."],
              ["journal_statut", "Historique des changements de statut.", "entite (intervention | demande), entite_id, ancien, nouveau, change_par, change_le."]],
             [3.5, 3.8, 9.3], mono_cols=(0,)),
      H2("5.2 Les 10 types d'aide"),
      *TABLE([["Code", "Libellé", "Famille", "Unité"],
              ["panier_alimentaire", "Paniers alimentaires", "matérielle", "panier"],
              ["couvertures_chauffage", "Couvertures / bois / chauffage", "matérielle", "kit"],
              ["eau_potable", "Distribution d'eau potable", "matérielle", "litre"],
              ["vetements", "Vêtements", "matérielle", "kit"],
              ["caravane_medicale", "Caravane médicale / soins", "sanitaire", "consultation"],
              ["medicaments", "Médicaments", "sanitaire", "boîte"],
              ["fournitures_scolaires", "Fournitures / soutien scolaire", "éducation", "kit"],
              ["transport_evacuation", "Transport / évacuation", "logistique", "personne"],
              ["desenclavement_route", "Désenclavement / réparation de piste", "infrastructure", "km"],
              ["aide_financiere", "Aide financière", "financière", "MAD"]], [4.4, 6.2, 3, 3], mono_cols=(0,)),
      H2("5.3 Statuts et transitions autorisées"),
      P("Les changements de statut sont vérifiés par le serveur (<font face='DVM'>TRANSITIONS</font> dans db.js). Une transition interdite renvoie "
        "une erreur 409. Un statut final ne peut plus changer."),
      ]
f = Drawing(470, 130)
def etat(x, y, t, final=False):
    box(f, x, y, 78, 26, t, [], VERT_CLAIR if not final else GRIS_CLAIR, VERT if not final else GRIS, 7.6)
f.add(String(0, 118, "Intervention", fontName="DV-B", fontSize=8.5))
etat(0, 82, "planifiee"); etat(130, 82, "en_cours"); etat(260, 82, "realisee", True); etat(130, 40, "annulee", True)
fleche(f, 78, 95, 130, 95); fleche(f, 208, 95, 260, 95); fleche(f, 169, 82, 169, 66, "")
fleche(f, 39, 82, 130, 53, "")
f.add(String(340, 118, "Besoin déclaré (demande_aide)", fontName="DV-B", fontSize=8.5))
f.add(String(340, 95, "ouverte → en_cours → satisfaite", fontName="DV", fontSize=7.6))
f.add(String(340, 83, "ouverte → annulee (retrait avec motif)", fontName="DV", fontSize=7.6))
f.add(String(340, 71, "en_cours → ouverte (intervention annulée)", fontName="DV", fontSize=7.6))
f.add(String(340, 59, "« en_relation » : statut prévu, intermédiaire", fontName="DV", fontSize=7.6))
S += [f, P("Figure 3 — Cycles de vie d'une intervention et d'un besoin.", "cap"),
      H2("5.4 Règles métier appliquées par db.js"),
      *BUL(["<b>Transaction</b> : chaque écriture composée (créer une intervention + journaliser + mettre à jour le besoin) est faite dans une "
            "transaction <font face='DVM'>BEGIN IMMEDIATE</font> : tout réussit ou rien n'est enregistré.",
            "<b>Besoin</b> : au plus <b>10 déclarations par compte et par jour</b> ; pas de doublon (même douar + même type encore en attente depuis moins de 24 h) ; "
            "urgence de 1 à 5 ; le douar doit exister dans data.json ; le type doit exister dans type_intervention.",
            "<b>Intervention</b> : un aidant peut répondre à un besoin du même douar encore « en attente » ; l'intervention passe "
            "<i>planifiée → en cours → réalisée</i>, ou <i>annulée</i> avec un <b>motif obligatoire</b>.",
            "<b>Propagation</b> : intervention en cours → besoin « en cours » ; intervention réalisée → besoin « satisfait » (date enregistrée) ; "
            "intervention annulée → le besoin redevient « en attente », sauf si une autre intervention active s'en occupe.",
            "<b>Retrait</b> : un besoin encore en attente peut être retiré avec un motif ; un bénéficiaire ne retire que <i>ses</i> besoins.",
            "<b>Journal</b> : chaque changement de statut est inscrit dans journal_statut (ancien, nouveau, qui, quand).",
            "<b>Acteurs</b> : quand un aidant intervient sous un autre nom (association…), l'acteur correspondant est retrouvé ou créé, et ses "
            "<i>compétences</i> s'enrichissent du type d'aide réalisé.",
            "<b>Liste publique des besoins</b> : besoins en attente ou en cours, plus les besoins clos depuis moins de 90 jours. Aucun nom ni téléphone "
            "n'apparaît (conformité loi 09-08)."]),
      PageBreak()]

# ====================================================================== 6. SERVEUR
S += [H1("6. Le serveur (server/)"),
      H2("6.1 Les cinq fichiers"),
      *TABLE([["Fichier", "Responsabilité"],
              ["server.js", "Démarre Express ; charge .env et data.json ; applique CORS, limites de débit, taille maximale des requêtes (50 ko) ; "
                            "sert les fichiers publics ; déclare les routes /api ; construit le contexte de l'assistant IA ; appelle Gemini."],
              ["auth.js", "Inscription, vérification du mail, connexion, mot de passe oublié, sessions, validations, limiteurs d'essais."],
              ["db.js", "Ouvre SQLite, exécute le schéma, contient toutes les règles métier (besoins, interventions, journal, transitions)."],
              ["demo.js", "Crée les deux comptes de test au premier lancement (voir le Guide de lancement)."],
              ["verifier-sqlite.js", "Lancé par « npm start » (prestart) : vérifie que SQLite est disponible ; ne bloque jamais le démarrage."]],
             [3.4, 13.2], mono_cols=(0,)),
      H2("6.2 Routes de l'API"),
      *TABLE([["Méthode et chemin", "Accès", "Fonction"],
              ["GET /api/health", "public", "État du serveur : IA active, modèle, nombre de douars."],
              ["GET /api/app/data", "public", "Données complètes (même format que data.json)."],
              ["GET /api/auth/etat", "public", "Comptes disponibles ? mail activé ? listes de profils."],
              ["POST /api/auth/inscription", "public", "Crée un compte (aidant ou bénéficiaire)."],
              ["POST /api/auth/verifier · renvoyer-code", "public", "Valide / renvoie le code à 6 chiffres du mail."],
              ["POST /api/auth/connexion", "public", "Ouvre une session (option « se souvenir de moi »)."],
              ["POST /api/auth/mot-de-passe-oublie · reinitialiser", "public", "Code par mail puis nouveau mot de passe."],
              ["GET /api/auth/moi · POST /api/auth/deconnexion", "compte", "Compte courant / fermeture de session."],
              ["GET /api/demandes", "aidant", "Besoins à traiter (sans coordonnées)."],
              ["GET /api/demandes/miennes", "compte", "« Mes besoins » du compte connecté."],
              ["POST /api/demandes", "compte", "Déclarer un besoin (60 écritures / min / IP)."],
              ["PATCH /api/demandes/:id/retirer", "compte", "Retirer un besoin en attente avec motif."],
              ["GET /api/interventions", "aidant", "Liste des interventions (filtre ?douar=)."],
              ["POST /api/interventions", "aidant", "Planifier, éventuellement en réponse à un besoin."],
              ["PATCH /api/interventions/:id/statut", "aidant", "en_cours | realisee | annulee."],
              ["GET /api/interventions/export.csv", "admin", "Export CSV (code RURALINK_ADMIN_CODE)."],
              ["GET /api/admin/verifier", "admin", "Vérifie le code administrateur."],
              ["POST /api/chat", "public", "Assistant IA (15 requêtes / min / IP)."]],
             [6.4, 1.9, 8.3], mono_cols=(0,)),
      H2("6.3 Codes d'erreur"),
      P("db.js renvoie des erreurs métier typées que server.js traduit en codes HTTP : <b>22023</b> donnée invalide → 400 ; <b>23514</b> transition "
        "de statut interdite → 409 ; <b>P0002</b> introuvable → 404 ; autre → 500 (message générique, détail dans la console du serveur). "
        "Si la base est indisponible, les routes de données répondent 503 et le site garde les interventions dans le navigateur."),
      PageBreak()]

# ====================================================================== 7. COMPTES ET SÉCURITÉ
S += [H1("7. Comptes, authentification et sécurité"),
      H2("7.1 Les deux types de compte"),
      *TABLE([["", "« J'ai besoin d'aide » (bénéficiaire)", "Aidant"],
              ["Page", "Besoin d'aide", "Interventions"],
              ["Profils possibles", "Habitant(e) du douar · Chef de douar / moqaddem · Association locale · Enseignant(e) ou agent de santé · Autorité locale",
               "Étudiant(e) · Bénévole · Membre d'une association · Donateur · Professionnel de santé · Enseignant(e) · Autorité locale · Entreprise · Autre"],
              ["Douar", "Obligatoire (choisi dans la liste des 792)", "Non"],
              ["Actions", "Déclarer des besoins (10 / jour), suivre « Mes besoins », retirer un besoin en attente",
               "Prendre en charge un besoin, planifier librement, démarrer, clôturer, annuler (motif)"],
              ["Voit les coordonnées des autres", "Non", "Non"]], [3.2, 6.7, 6.7]),
      H2("7.2 Inscription"),
      P("Champs demandés : prénom, nom, mail, téléphone, adresse ou lieu-dit, profil, mot de passe, consentement à la conservation des "
        "coordonnées (obligatoire), et le douar pour un bénéficiaire. Validations côté serveur :"),
      *BUL(["mail : format valide, 254 caractères au plus ; prénom et nom : lettres, espaces, apostrophes, tirets (60 caractères) ;",
            "téléphone : normalisé en +212… pour le Maroc (fixe 05, mobile 06/07), ou format international ;",
            "mot de passe : 8 à 128 caractères, au moins une lettre et un chiffre ;",
            "adresse : 5 à 200 caractères."]),
      P("Les informations sont réparties en trois tables : <i>utilisateur</i> (connexion), <i>acteur</i> (identité métier) et <i>acteur_contact</i> "
        "(coordonnées privées). Le mail est ensuite validé : <b>sans serveur de mail (SMTP)</b>, le compte est validé immédiatement et la "
        "session s'ouvre ; <b>avec SMTP</b>, un code à 6 chiffres (valable 15 minutes, 5 essais) est envoyé."),
      H2("7.3 Mesures de sécurité"),
      *TABLE([["Menace", "Protection"],
              ["Vol de la base", "Mots de passe hachés avec scrypt (N=16384, r=8, p=1, sel aléatoire de 16 octets). Jetons de session de 256 bits : seule leur empreinte "
                                  "SHA-256 est stockée. Codes de mail stockés hachés."],
              ["Devinette de mot de passe", "5 essais par compte et par 15 minutes ; 30 actions sensibles par IP et par 10 minutes ; comparaison en temps constant."],
              ["Énumération des comptes", "Réponses identiques que le mail existe ou non ; un faux hachage est calculé pour garder le même temps de réponse ; "
                                           "le titulaire d'un compte existant est prévenu par mail."],
              ["Session volée", "Session de 12 h au plus, ou 30 jours avec « se souvenir de moi » (jeton en localStorage, sinon sessionStorage) ; "
                                "après un mot de passe oublié, toutes les sessions du compte sont fermées."],
              ["Fuite de données personnelles", "Coordonnées isolées dans acteur_contact, jamais renvoyées par l'API des besoins ni envoyées à Gemini. "
                                                "Aucun nom ni téléphone publié (loi 09-08)."],
              ["Abus / spam", "Besoins : 10 par jour et par compte, anti-doublon 24 h. Écritures : 60 par minute et par IP. Chat : 15 par minute et par IP. "
                              "Corps de requête limité à 50 ko."],
              ["Accès administrateur", "Export CSV protégé par RURALINK_ADMIN_CODE (8 caractères minimum), comparaison en temps constant, 10 essais par minute et par IP."],
              ["Injection de formule Excel", "Dans l'export CSV, toute cellule commençant par = + - @ est préfixée."],
              ["Fichiers sensibles", "Seuls les dossiers du site sont publics ; .env, base, serveur et CSV sources ne sont jamais servis."]], [4.4, 12.2]),
      NOTE("<b>Limite à connaître.</b> Les limiteurs d'essais sont gardés en mémoire du serveur : ils sont remis à zéro à chaque redémarrage. "
           "C'est suffisant pour un serveur unique ; avec plusieurs instances, il faudrait les déplacer dans la base ou dans un cache partagé.", "warn"),
      PageBreak()]

# ====================================================================== 8. ASSISTANT IA
S += [H1("8. L'assistant IA (Gemini)"),
      P("L'assistant est une fenêtre de discussion (bouton « Assistant IA » du menu) qui répond en français ou dans la langue de l'utilisateur. "
        "Il est <b>ancré dans les données RURALINK</b> : il ne doit citer que les chiffres qui existent."),
      H2("8.1 Comment une réponse est construite"),
      *BUL(["<b>Instruction système</b> : rôle de l'assistant, style (clair, concis), interdits (conseil politique ou religieux, promesse de financement).",
            "<b>Contexte statique</b> : description de l'indice, des niveaux, des poids ; <b>top 25</b> des douars prioritaires ; résumé des 27 communes.",
            "<b>Recherche ciblée</b> (<font face='DVM'>retrieve()</font>) : si la question cite un douar ou une commune, leur fiche est ajoutée ; "
            "si elle parle de santé, école, collège, lycée, route ou piste, les douars les plus éloignés de ce service sont ajoutés.",
            "<b>Contexte de page</b> : l'onglet affiché (800 caractères maximum).",
            "<b>Localisation (si l'utilisateur l'accepte)</b> : position GPS et moyen de déplacement ; le serveur calcule le trajet via Google Routes "
            "(la clé reste sur le serveur) et ne transmet à Gemini que le résultat (distance, durée, étapes).",
            "<b>Historique</b> : 12 messages au plus, 1 500 caractères chacun ; le premier doit venir de l'utilisateur."]),
      H2("8.2 Fiabilité de l'appel"),
      *BUL(["Modèle principal défini par <font face='DVM'>GEMINI_MODEL</font>, modèle de secours <font face='DVM'>GEMINI_FALLBACK_MODEL</font> : "
            "si le principal est surchargé (503), nouvel essai après une courte pause, puis bascule sur le modèle de secours.",
            "Délai maximal de 90 s ; réglage « thinking » pour Gemini 3 ; en cas d'erreur 400 liée à ce réglage, nouvel essai sans.",
            "Les coordonnées personnelles ne sont jamais envoyées au modèle."]),
      H2("8.3 Mode serveur et mode direct"),
      P("<font face='DVM'>js/chatbot.js</font> appelle d'abord <font face='DVM'>/api/chat</font>. Si le serveur est absent ou en échec, "
        "<font face='DVM'>js/gemini-direct.js</font> prend le relais : il refait la même construction de contexte dans le navigateur (à partir de data.js) "
        "et appelle Gemini avec la clé de <font face='DVM'>js/config.js</font> ou celle que l'utilisateur colle via le bouton « Clé API » "
        "(mémorisée dans son navigateur)."),
      NOTE("<b>Attention aux clés.</b> Tout ce qui est dans <font face='DVM'>js/config.js</font> est lisible par quiconque ouvre le site. Une clé Gemini y figure "
           "actuellement pour que l'assistant marche chez tout le monde sans configuration : c'est pratique pour une démonstration, mais en ligne elle peut être "
           "copiée et utilisée par d'autres. Voir le Guide de lancement pour les précautions (restriction ou révocation de la clé, quotas).", "warn"),
      PageBreak()]

# ====================================================================== 9. FRONT-END
S += [H1("9. Le site (navigateur)"),
      H2("9.1 Les huit onglets"),
      *TABLE([["Onglet", "Contenu"],
              ["Carte", "Douars colorés par niveau sur fond Leaflet (satellite Google facultatif) ; calques : écoles, pistes, cascades, lacs, interventions ; fiche détaillée au clic."],
              ["Que donner ?", "Pour chaque douar, type d'aide conseillé d'après son point faible ; liste des douars prioritaires ; onglet « État et collectivités »."],
              ["Tableau", "Les 792 douars : indice, six notes, niveau, privations, priorité, profil ; tri et filtres (commune, cercle, type, niveau)."],
              ["Communes", "Indice moyen pondéré par la population, nombre de douars critiques par commune."],
              ["Besoin d'aide", "Inscription / connexion bénéficiaire, déclaration d'un besoin, « Mes besoins » (en attente, pris en charge, satisfait)."],
              ["Interventions", "Espace aidants : besoins à traiter, prise en charge, planification, démarrage, clôture, annulation ; export administrateur."],
              ["Comprendre l'indice", "Méthode expliquée, poids modifiables (experts / CRITIC / égaux) avec recalcul en direct, sensibilité."],
              ["Pluie et alertes", "Risque d'isolement par la pluie (données CHIRPS 1995-2025) : seuils de vigilance et d'alerte, calendrier mensuel."]], [3.4, 13.2]),
      H2("9.2 Les fichiers JavaScript"),
      *TABLE([["Fichier", "Lignes", "Rôle"],
              ["app.js", "≈ 4 700", "Application complète : formules de l'indice, carte, tableau, fiches, interventions, besoins, comptes (authInit, authConnecte…), pluie, rendu des onglets."],
              ["chatbot.js", "≈ 600", "Interface de l'assistant : bouton flottant, plein écran, suggestions, localisation, appel /api/chat."],
              ["gemini-direct.js", "≈ 490", "Assistant sans serveur : contexte RURALINK + appel direct à Gemini."],
              ["langue.js", "≈ 220", "Bascule FR / arabe : charge Google Traduction seulement si l'arabe est choisi ; choix gardé dans le navigateur."],
              ["serveur.js", "3", "Une seule variable : l'adresse du serveur en ligne (vide en local)."],
              ["config.js", "10", "Clés et modèles côté navigateur (facultatif)."]], [3.2, 2, 11.4], mono_cols=(0,)),
      H2("9.3 Ce que le navigateur garde"),
      *BUL(["<b>localStorage</b> : langue, thème, jeton « se souvenir de moi », clé Gemini personnelle, interventions et besoins en mode démonstration (sans serveur).",
            "<b>sessionStorage</b> : jeton de session non persistant, cache des données de pluie.",
            "Si le serveur ou la base s'arrête, le site bascule en mode « local » : les actions restent possibles mais ne sont enregistrées que dans ce navigateur."]),
      H2("9.4 Pistes d'amélioration du code"),
      P("Le code est organisé et documenté par des commentaires d'en-tête, mais <font face='DVM'>app.js</font> reste un fichier unique, dans une fonction "
        "englobante dont toutes les parties partagent des variables. Le découper en modules (carte, tableau, comptes, interventions, pluie) est "
        "recommandé <b>à condition d'ajouter d'abord des tests automatiques</b> (par exemple Playwright) pour garantir qu'aucune fonction ne casse. "
        "De même, les limiteurs d'essais pourraient passer dans la base si plusieurs serveurs sont utilisés."),
      PageBreak()]

# ====================================================================== 10. LIMITES, GLOSSAIRE
S += [H1("10. Limites, hypothèses et glossaire"),
      H2("10.1 Limites à connaître"),
      *BUL([f"Les distances mesurent l'accès physique, pas la qualité des services (un centre de santé proche peut être mal équipé).",
            f"{A['n_estimes']} douars ({fmt(A['pop_estimes'])} habitants) ont des distances <b>estimées</b> ; ils sont signalés dans l'application.",
            f"{N - EXACTS} positions GPS sont approximatives (appariement par nom avec OpenStreetMap) ; {EXACTS} sont exactes.",
            "Poids, seuils et formule de priorité sont des choix normatifs ; la page « Comprendre l'indice » et les tests de sensibilité montrent leur effet.",
            "La base SQLite est un fichier : en ligne, il faut un disque persistant (sinon les comptes sont effacés à chaque redémarrage).",
            "Les limiteurs d'essais sont en mémoire (voir §7)."]),
      H2("10.2 Glossaire"),
      *TABLE([["Terme", "Définition"],
              ["Douar", "Hameau rural ; unité d'analyse du projet (code à 13 chiffres)."],
              ["Fraction / commune / cercle", "Niveaux administratifs au-dessus du douar."],
              ["Indice renforcé", "Moyenne géométrique pondérée des six notes : un très mauvais service pèse davantage qu'avec une moyenne simple."],
              ["Privation", "Note de service inférieure à 55."],
              ["Multi-privé", "Douar dont la part pondérée de privations atteint 1/3."],
              ["Aidant", "Personne ou organisation qui apporte une aide."],
              ["Bénéficiaire", "Compte « j'ai besoin d'aide » : habitant ou représentant local."],
              ["Acteur", "Identité métier rattachée à un compte (sans donnée personnelle)."],
              ["Besoin / demande", "Déclaration d'un manque dans un douar (table demande_aide)."],
              ["Intervention", "Action planifiée puis réalisée par un aidant (table intervention)."],
              ["WAL", "Mode de journalisation de SQLite qui permet lecture et écriture simultanées."],
              ["scrypt", "Fonction de hachage lente et coûteuse en mémoire, conçue pour protéger les mots de passe."]], [4.4, 12.2])]

if __name__ == "__main__":
    sortie = os.path.join(RACINE, "docs", "RURALINK_Documentation_Projet.pdf")
    doc = Doc(sortie, "Documentation du projet", "De A à Z : données, indice, base de données, serveur, comptes, assistant IA")
    doc.multiBuild(S)
    print("écrit :", sortie)
