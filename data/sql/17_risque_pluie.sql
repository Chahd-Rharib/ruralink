-- =============================================================================
-- RURALINK DWH — 17 : risque d'isolement par la pluie (CHIRPS 1995-2026 + prévisions)
--
-- Contenu (schéma ml = modèles et prédictions, schéma mart = vues prêtes à l'emploi) :
--   ml.pluie_douar_cellule     lien douar -> case CHIRPS de 0,05° (≈ 5 km) la plus proche
--   ml.pluie_annuelle_douar    indicateurs annuels de pluie par douar (1 ligne = 1 douar × 1 année)
--   ml.pluie_mensuelle_douar   pluie mensuelle par douar (1 ligne = 1 douar × 1 mois)
--   ml.pluie_seuil_douar       seuils de vigilance / d'alerte à 72 h, pluies de retour (loi de Gumbel)
--   ml.pluie_risque_douar      score et niveau de risque d'isolement (aléa × vulnérabilité)
--   ml.pluie_calendrier_douar  probabilité d'un épisode fort / extrême pour chaque mois
--   ml.pluie_evaluation        test du modèle d'apprentissage contre la climatologie
--   ml.pluie_prevision         historique des prévisions à 72 h (Open-Meteo) et statut calculé
--   ml.fn_statut_pluie()       même règle que la page « Pluie et alertes » (0 normal, 1 vigilance, 2 alerte)
--   ml.v_pluie_douar           1 ligne par douar : seuils + risque + dernière prévision
--   mart.v_pluie_commune       synthèse par commune (douars à risque, habitants exposés, mois le plus risqué)
--   mart.v_pluie_calendrier_province  calendrier de la province (moyenne pondérée par la population)
--   api.pluie_douar(code)      fiche pluie d'un douar en JSON (assistant IA, serveur)
--
-- Les tables sont remplies par :  python pipeline/charger_pluie_dwh.py
-- (à partir des CSV de data/chirps/fusion et data/chirps/modele produits par les scripts CHIRPS).
--
-- À exécuter après 16 :  psql -U postgres -d ruralink -f data/sql/17_risque_pluie.sql
-- Le fichier peut être relancé sans risque (IF NOT EXISTS / CREATE OR REPLACE).
-- =============================================================================

-- Paramètres du modèle (mêmes valeurs que pipeline/modele_risque_pluie.py)
INSERT INTO meta.parametre (cle, valeur, description) VALUES
 ('pluie_episode_fort_mm',     '60',  'Épisode fort : au moins 60 mm de pluie en 3 jours'),
 ('pluie_episode_extreme_mm',  '100', 'Épisode extrême : au moins 100 mm de pluie en 3 jours'),
 ('pluie_part_sol_sature',     '0.6', 'Vigilance si la semaine passée dépasse le seuil et la prévision atteint 60 % du seuil'),
 ('pluie_periode_climat',      '1995-2025', 'Années complètes CHIRPS utilisées pour les seuils et le risque')
ON CONFLICT (cle) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 1. Données de pluie (CHIRPS v2.0, pluie journalière par satellite)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ml.pluie_douar_cellule (
    code_douar          text PRIMARY KEY REFERENCES ref.douar(code_douar),
    cellule             text NOT NULL,              -- identifiant de la case CHIRPS (ex. c007_012)
    lat_cellule         numeric(7,3) NOT NULL,      -- centre de la case
    lon_cellule         numeric(7,3) NOT NULL,
    distance_cellule_km numeric(6,2),               -- distance douar -> centre de la case
    position_exacte     boolean,                    -- false = position du douar approximative
    charge_le           timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_pluie_cellule ON ml.pluie_douar_cellule (cellule);

CREATE TABLE IF NOT EXISTS ml.pluie_annuelle_douar (
    code_douar                  text     NOT NULL REFERENCES ref.douar(code_douar),
    annee                       smallint NOT NULL CHECK (annee BETWEEN 1981 AND 2100),
    cumul_annuel_mm             numeric(7,1),
    cumul_oct_avr_mm            numeric(7,1),       -- saison des pluies
    max_1j_mm                   numeric(6,1),
    max_3j_mm                   numeric(6,1),       -- variable utilisée pour les seuils (sol saturé)
    max_5j_mm                   numeric(6,1),
    p95_jours_pluie_mm          numeric(6,1),
    plus_long_episode_pluvieux_j smallint,
    jours_manquants             smallint,           -- > 0 : année incomplète (ex. 2026)
    jours_sup_1mm               smallint,
    jours_sup_10mm              smallint,
    jours_sup_20mm              smallint,
    jours_sup_50mm              smallint,
    charge_le                   timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (code_douar, annee)
);

CREATE TABLE IF NOT EXISTS ml.pluie_mensuelle_douar (
    code_douar      text     NOT NULL REFERENCES ref.douar(code_douar),
    annee           smallint NOT NULL,
    mois            smallint NOT NULL CHECK (mois BETWEEN 1 AND 12),
    cumul_mm        numeric(7,1),
    max_1j_mm       numeric(6,1),
    max_3j_mm       numeric(6,1),
    jours_sup_20mm  smallint,
    charge_le       timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (code_douar, annee, mois)
);
CREATE INDEX IF NOT EXISTS ix_pluie_mensuelle_periode ON ml.pluie_mensuelle_douar (annee, mois);

-- -----------------------------------------------------------------------------
-- 2. Résultats du modèle (pipeline/modele_risque_pluie.py)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ml.pluie_seuil_douar (
    code_douar                      text PRIMARY KEY REFERENCES ref.douar(code_douar),
    cumul_annuel_moyen_mm           numeric(7,1),
    cumul_oct_avr_moyen_mm          numeric(7,1),
    pluie_3j_retour_2ans_mm         numeric(6,1),   -- loi de Gumbel sur le maximum annuel en 3 jours
    pluie_3j_retour_10ans_mm        numeric(6,1),
    pluie_3j_retour_25ans_mm        numeric(6,1),
    annees_avec_episode_fort_pct    numeric(5,1),
    annees_avec_episode_extreme_pct numeric(5,1),
    seuil_vigilance_72h_mm          numeric(6,1) NOT NULL,   -- min(retour 2 ans ; 60 mm)
    seuil_alerte_72h_mm             numeric(6,1) NOT NULL,   -- min(retour 10 ans ; 100 mm)
    tendance_cumul_mm_par_decennie  numeric(6,1),            -- pente de Sen
    tendance_significative          boolean,                 -- test de Mann-Kendall (p < 0,05)
    calcule_le                      timestamptz NOT NULL DEFAULT now(),
    CHECK (seuil_alerte_72h_mm >= seuil_vigilance_72h_mm)
);

CREATE TABLE IF NOT EXISTS ml.pluie_risque_douar (
    code_douar      text PRIMARY KEY REFERENCES ref.douar(code_douar),
    population      integer,
    score_risque    numeric(5,1) NOT NULL CHECK (score_risque BETWEEN 0 AND 100),
    niveau_risque   text NOT NULL CHECK (niveau_risque IN ('très élevé','élevé','modéré','faible')),
    alea            numeric(5,3),       -- part des années avec un épisode extrême (ramenée à 0-1)
    vulnerabilite   numeric(5,3),       -- 0,35 route + 0,30 piste + 0,25 santé + 0,10 habitat dispersé (rangs)
    dist_route_km   numeric(7,2),
    dist_piste_km   numeric(7,2),
    dist_sante_km   numeric(7,2),
    calcule_le      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_pluie_risque_niveau ON ml.pluie_risque_douar (niveau_risque);

CREATE TABLE IF NOT EXISTS ml.pluie_calendrier_douar (
    code_douar                text     NOT NULL REFERENCES ref.douar(code_douar),
    mois                      smallint NOT NULL CHECK (mois BETWEEN 1 AND 12),
    cumul_moyen_mm            numeric(7,1),
    proba_episode_fort_pct    numeric(5,1),   -- (k + 0,5) / (n + 1)
    proba_episode_extreme_pct numeric(5,1),
    calcule_le                timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (code_douar, mois)
);

CREATE TABLE IF NOT EXISTS ml.pluie_evaluation (
    evaluation_id         serial PRIMARY KEY,
    calcule_le            timestamptz NOT NULL DEFAULT now(),
    cible                 text NOT NULL,      -- ex. épisode fort le mois suivant
    periode_apprentissage text,
    periode_test          text,
    auc_climatologie      numeric(5,3),
    brier_climatologie    numeric(6,4),
    auc_modele            numeric(5,3),
    brier_modele          numeric(6,4),
    brier_skill_score     numeric(6,3),       -- < 0 : le modèle fait moins bien que la climatologie
    conclusion            text
);

-- -----------------------------------------------------------------------------
-- 3. Prévisions à 72 h et statut d'alerte
-- -----------------------------------------------------------------------------
-- Même règle que plStatut() dans js/app.js
CREATE OR REPLACE FUNCTION ml.fn_statut_pluie(p_code_douar text, p_pluie_72h numeric, p_pluie_7j numeric DEFAULT 0)
RETURNS smallint LANGUAGE sql STABLE AS $$
  SELECT CASE
           WHEN s.code_douar IS NULL THEN NULL
           WHEN p_pluie_72h >= s.seuil_alerte_72h_mm THEN 2
           WHEN p_pluie_72h >= s.seuil_vigilance_72h_mm
             OR (coalesce(p_pluie_7j, 0) >= s.seuil_vigilance_72h_mm
                 AND p_pluie_72h >= coalesce(meta.param('pluie_part_sol_sature')::numeric, 0.6) * s.seuil_vigilance_72h_mm)
             THEN 1
           ELSE 0
         END::smallint
  FROM (SELECT p_code_douar AS code) x
  LEFT JOIN ml.pluie_seuil_douar s ON s.code_douar = x.code
$$;
COMMENT ON FUNCTION ml.fn_statut_pluie(text, numeric, numeric) IS
  '0 = normal, 1 = vigilance, 2 = alerte ; NULL si le douar n''a pas de seuil';

CREATE TABLE IF NOT EXISTS ml.pluie_prevision (
    prevision_id   bigserial PRIMARY KEY,
    code_douar     text NOT NULL REFERENCES ref.douar(code_douar),
    emis_le        timestamptz NOT NULL DEFAULT now(),   -- moment où la prévision a été récupérée
    source         text NOT NULL DEFAULT 'open-meteo',
    pluie_72h_mm   numeric(6,1) NOT NULL CHECK (pluie_72h_mm >= 0),   -- pluie prévue sur les 3 prochains jours
    pluie_7j_mm    numeric(6,1) CHECK (pluie_7j_mm >= 0),             -- pluie observée les 7 derniers jours
    pluie_jours_mm numeric(6,1)[],                                    -- détail jour par jour (J, J+1, J+2)
    statut         smallint CHECK (statut IN (0,1,2))
);
CREATE INDEX IF NOT EXISTS ix_pluie_prevision_douar ON ml.pluie_prevision (code_douar, emis_le DESC);

-- Le statut est calculé automatiquement à l'insertion si on ne le donne pas
CREATE OR REPLACE FUNCTION ml.tg_pluie_prevision_statut() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.statut IS NULL THEN
    NEW.statut := ml.fn_statut_pluie(NEW.code_douar, NEW.pluie_72h_mm, NEW.pluie_7j_mm);
  END IF;
  RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS tg_pluie_prevision_statut ON ml.pluie_prevision;
CREATE TRIGGER tg_pluie_prevision_statut BEFORE INSERT ON ml.pluie_prevision
  FOR EACH ROW EXECUTE FUNCTION ml.tg_pluie_prevision_statut();

-- -----------------------------------------------------------------------------
-- 4. Vues
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ml.v_pluie_douar AS
WITH derniere AS (
  SELECT DISTINCT ON (code_douar) code_douar, emis_le, pluie_72h_mm, pluie_7j_mm, statut
  FROM ml.pluie_prevision ORDER BY code_douar, emis_le DESC
), mois_max AS (
  SELECT DISTINCT ON (code_douar) code_douar, mois AS mois_plus_risque, proba_episode_extreme_pct
  FROM ml.pluie_calendrier_douar ORDER BY code_douar, proba_episode_extreme_pct DESC, mois
)
SELECT s.code_douar,
       d.nom_ar, d.nom_fr, d.code_commune, c.nom_fr AS commune_fr, c.nom_ar AS commune_ar,
       r.population, r.score_risque, r.niveau_risque, r.alea, r.vulnerabilite,
       s.seuil_vigilance_72h_mm, s.seuil_alerte_72h_mm,
       s.pluie_3j_retour_2ans_mm, s.pluie_3j_retour_10ans_mm, s.cumul_annuel_moyen_mm,
       s.annees_avec_episode_extreme_pct, s.tendance_cumul_mm_par_decennie, s.tendance_significative,
       m.mois_plus_risque, m.proba_episode_extreme_pct AS proba_mois_plus_risque_pct,
       p.emis_le AS prevision_emise_le, p.pluie_72h_mm, p.pluie_7j_mm,
       CASE WHEN p.emis_le > now() - interval '24 hours' THEN p.statut END AS statut_actuel  -- prévision récente uniquement
FROM ml.pluie_seuil_douar s
LEFT JOIN ml.pluie_risque_douar r USING (code_douar)
LEFT JOIN dwh.dim_douar d ON d.code_douar = s.code_douar AND d.est_courant
LEFT JOIN dwh.dim_commune c ON c.commune_sk = d.commune_sk
LEFT JOIN mois_max m ON m.code_douar = s.code_douar
LEFT JOIN derniere p ON p.code_douar = s.code_douar;

CREATE OR REPLACE VIEW mart.v_pluie_commune AS
WITH base AS (
  SELECT v.*, coalesce(v.commune_fr, v.code_commune) AS commune FROM ml.v_pluie_douar v
), cal AS (
  SELECT coalesce(c.nom_fr, d.code_commune) AS commune, k.mois,
         sum(k.proba_episode_extreme_pct * coalesce(r.population, 0)) / nullif(sum(coalesce(r.population, 0)), 0) AS proba
  FROM ml.pluie_calendrier_douar k
  JOIN ml.pluie_risque_douar r USING (code_douar)
  LEFT JOIN dwh.dim_douar d ON d.code_douar = k.code_douar AND d.est_courant
  LEFT JOIN dwh.dim_commune c ON c.commune_sk = d.commune_sk
  GROUP BY 1, 2
), mois_max AS (
  SELECT DISTINCT ON (commune) commune, mois, round(proba, 1) AS proba FROM cal ORDER BY commune, proba DESC NULLS LAST, mois
)
SELECT b.commune,
       count(*)                                                    AS nb_douars,
       count(*) FILTER (WHERE b.niveau_risque = 'très élevé')      AS nb_risque_tres_eleve,
       count(*) FILTER (WHERE b.niveau_risque = 'élevé')           AS nb_risque_eleve,
       coalesce(sum(b.population) FILTER (WHERE b.niveau_risque IN ('très élevé','élevé')), 0) AS habitants_exposes,
       count(*) FILTER (WHERE b.statut_actuel = 1)                 AS nb_vigilance_actuelle,
       count(*) FILTER (WHERE b.statut_actuel = 2)                 AS nb_alerte_actuelle,
       round(avg(b.cumul_annuel_moyen_mm), 0)                      AS cumul_annuel_moyen_mm,
       m.mois                                                      AS mois_plus_risque,
       m.proba                                                     AS proba_mois_plus_risque_pct
FROM base b
LEFT JOIN mois_max m ON m.commune = b.commune
GROUP BY b.commune, m.mois, m.proba;

CREATE OR REPLACE VIEW mart.v_pluie_calendrier_province AS
SELECT k.mois,
       round(sum(k.proba_episode_fort_pct    * coalesce(r.population, 0)) / nullif(sum(coalesce(r.population, 0)), 0), 1) AS proba_episode_fort_pct,
       round(sum(k.proba_episode_extreme_pct * coalesce(r.population, 0)) / nullif(sum(coalesce(r.population, 0)), 0), 1) AS proba_episode_extreme_pct,
       round(avg(k.cumul_moyen_mm), 1) AS cumul_moyen_mm
FROM ml.pluie_calendrier_douar k
JOIN ml.pluie_risque_douar r USING (code_douar)
GROUP BY k.mois
ORDER BY k.mois;

-- -----------------------------------------------------------------------------
-- 5. Fiche pluie d'un douar en JSON (assistant IA, serveur)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION api.pluie_douar(p_code_douar text) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp AS $$
  SELECT jsonb_build_object(
           'douar', v.code_douar, 'nom_ar', v.nom_ar, 'commune', v.commune_fr,
           'niveau_risque', v.niveau_risque, 'score_risque', v.score_risque,
           'seuil_vigilance_72h_mm', v.seuil_vigilance_72h_mm, 'seuil_alerte_72h_mm', v.seuil_alerte_72h_mm,
           'pluie_retour_10ans_mm', v.pluie_3j_retour_10ans_mm, 'cumul_annuel_moyen_mm', v.cumul_annuel_moyen_mm,
           'mois_plus_risque', v.mois_plus_risque, 'proba_mois_plus_risque_pct', v.proba_mois_plus_risque_pct,
           'prevision', CASE WHEN v.prevision_emise_le IS NOT NULL THEN jsonb_build_object(
               'emise_le', v.prevision_emise_le, 'pluie_72h_mm', v.pluie_72h_mm,
               'pluie_7j_mm', v.pluie_7j_mm, 'statut', v.statut_actuel) END,
           'calendrier', (SELECT jsonb_agg(jsonb_build_object('mois', k.mois,
                              'fort_pct', k.proba_episode_fort_pct, 'extreme_pct', k.proba_episode_extreme_pct) ORDER BY k.mois)
                          FROM ml.pluie_calendrier_douar k WHERE k.code_douar = v.code_douar))
  FROM ml.v_pluie_douar v
  WHERE v.code_douar = btrim(p_code_douar)
$$;

-- -----------------------------------------------------------------------------
-- 6. Droits (mêmes rôles que 09_api_securite.sql)
-- -----------------------------------------------------------------------------
GRANT USAGE ON SCHEMA ml TO rl_backend;
GRANT SELECT ON ml.pluie_douar_cellule, ml.pluie_annuelle_douar, ml.pluie_mensuelle_douar,
                ml.pluie_seuil_douar, ml.pluie_risque_douar, ml.pluie_calendrier_douar,
                ml.pluie_evaluation, ml.pluie_prevision, ml.v_pluie_douar TO rl_backend;
GRANT INSERT ON ml.pluie_prevision TO rl_backend;                 -- le serveur peut enregistrer les prévisions
GRANT USAGE ON SEQUENCE ml.pluie_prevision_prevision_id_seq TO rl_backend;
GRANT SELECT ON mart.v_pluie_commune, mart.v_pluie_calendrier_province TO rl_backend;
GRANT EXECUTE ON FUNCTION ml.fn_statut_pluie(text, numeric, numeric) TO rl_backend;
GRANT EXECUTE ON FUNCTION api.pluie_douar(text) TO rl_backend, rl_chatbot;

GRANT ALL ON ml.pluie_douar_cellule, ml.pluie_annuelle_douar, ml.pluie_mensuelle_douar,
             ml.pluie_seuil_douar, ml.pluie_risque_douar, ml.pluie_calendrier_douar,
             ml.pluie_evaluation, ml.pluie_prevision TO rl_etl;
GRANT ALL ON SEQUENCE ml.pluie_evaluation_evaluation_id_seq, ml.pluie_prevision_prevision_id_seq TO rl_etl;
