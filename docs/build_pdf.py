"""Génère docs/methodologie_indexation.pdf (HTML -> PDF via Chromium/Playwright).
Usage : python docs/build_pdf.py   (après pipeline/build_data.py et pipeline/make_figures.py)
Prérequis : pip install playwright && playwright install chromium"""
import base64
import json
import os
import sys

import numpy as np

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "pipeline"))
import indexation as ix  # noqa: E402

A = json.load(open(os.path.join(RACINE, "data", "analysis.json"), encoding="utf-8"))
FIG = os.path.join(RACINE, "docs", "figures")


def img(n, w="100%"):
    b = base64.b64encode(open(os.path.join(FIG, n), "rb").read()).decode()
    return f'<img src="data:image/png;base64,{b}" style="width:{w}">'


f1 = lambda x: f"{x:.1f}".replace(".", ",")  # noqa: E731
f2 = lambda x: f"{x:.2f}".replace(".", ",")  # noqa: E731
f3 = lambda x: f"{x:.3f}".replace(".", ",")  # noqa: E731
sp = lambda n: f"{int(n):,}".replace(",", " ")  # noqa: E731
pc = lambda x: f"{x*100:.1f}".replace(".", ",") + " %"  # noqa: E731

# exemple chiffré (calculé avec le vrai code)
ex_d = np.array([[18.0, 1.0, 20.0, 10.0, 3.0, 0.5]])
ex_s = ix.notes(ex_d)
ex_ia = float(ix.indice_arith(ex_s)[0])
ex_ir = float(ix.indice_geo(ex_s)[0])
ex_nb, ex_c, _ = ix.privations(ex_s)
ex_sig = float(ix.desequilibre(ex_s)[0])
ex_prio = float(ix.priorite(np.floor(ex_ir + .5), ex_c, np.array([0.8]))[0])
NOMS = [s[1] for s in ix.STATS]
ex_rows = "".join(
    f"<tr><td>{s[1]}</td><td>{ex_d[0, i]:g} km</td><td>{s[3]:g} / {s[4]:g}</td><td>{int(ex_s[0, i])}</td><td>{s[5]} %</td>"
    f"<td>{'oui' if ex_s[0, i] < 55 else 'non'}</td></tr>" for i, s in enumerate(ix.STATS))

stats_rows = "".join(
    f"<tr><td>{s[1]}</td><td>{s[2]}</td><td>{s[3]:g} km</td><td>{s[4]:g} km</td><td>{s[5]} %</td>"
    f"<td>{f1(A['quantiles_distances'][s[0]][0])} / {f1(A['quantiles_distances'][s[0]][1])} / {f1(A['quantiles_distances'][s[0]][2])} km</td>"
    f"<td>{f1(A['w_critic'][i]*100)} %</td></tr>" for i, s in enumerate(ix.STATS))

LV = ["Critique", "Élevé", "Modéré", "Faible"]
RANGES = ["0 à 35", "36 à 59", "60 à 78", "79 à 99"]
niv_rows = "".join(
    f"<tr><td><b>{LV[k]}</b></td><td>IR {RANGES[k]}</td><td>{A['niveaux'][str(k)]['n']}</td><td>{sp(A['niveaux'][str(k)]['pop'])}</td></tr>"
    for k in range(4))
prof_rows = "".join(
    f"<tr><td>{p['nom']}</td><td>{p['n']}</td><td>{sp(p['pop'])}</td><td>{f1(p['ir'])}</td></tr>" for p in A["profils"])
com = sorted(A["communes"], key=lambda c: c["ir_moyen"])[:5]
com_rows = "".join(
    f"<tr><td>{c['commune']}</td><td>{c['douars']}</td><td>{sp(c['pop'])}</td><td>{f1(c['ir_moyen'])}</td><td>{f2(c['gini'])}</td><td>{pc(c['M0'])}</td></tr>"
    for c in com)
sens = A["sensibilite_seuils"]
rp = A["rho_priorite"]
sil = A["silhouette"]
fi = A["fiabilite"]
src = A["sources_imputation"]

CSS = """
@page{size:A4;margin:18mm 16mm 18mm 16mm}
*{box-sizing:border-box}
body{font-family:Inter,'Helvetica Neue',Arial,sans-serif;color:#0d0d0d;font-size:10.3pt;line-height:1.5}
h1{font-size:25pt;letter-spacing:-.02em;margin:0 0 6px}
h2{font-size:15pt;margin:22px 0 6px;letter-spacing:-.01em;border-bottom:2px solid #0d0d0d;padding-bottom:3px;break-after:avoid}
h3{font-size:11.2pt;margin:14px 0 3px;break-after:avoid}
p{margin:5px 0}
.cover{height:255mm;display:flex;flex-direction:column;justify-content:center;break-after:page}
.cover .k{color:#6b7280;font-size:11pt;text-transform:uppercase;letter-spacing:.12em}
.cover .sub{font-size:13pt;color:#4b5563;margin-top:10px;max-width:150mm}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:9pt;break-inside:avoid}
th,td{border:1px solid #d4d4d8;padding:4px 6px;text-align:left;vertical-align:top}
th{background:#f4f4f5}
.f{background:#f4f4f5;border-left:4px solid #0d0d0d;padding:8px 12px;margin:8px 0;font-family:'DejaVu Sans Mono',Menlo,monospace;font-size:9pt;break-inside:avoid;white-space:pre-wrap}
.box{background:#eef4ff;border-left:4px solid #2f6fe4;padding:7px 12px;margin:8px 0;break-inside:avoid}
.warn{background:#fff6e5;border-left:4px solid #e08a00;padding:7px 12px;margin:8px 0;break-inside:avoid}
.fig{text-align:center;margin:8px 0;break-inside:avoid}
.fig small{display:block;color:#6b7280;font-size:8.5pt}
code{font-family:'DejaVu Sans Mono',monospace;font-size:9pt;background:#f4f4f5;padding:0 3px}
ul{margin:4px 0 4px 18px;padding:0}
li{margin:2px 0}
.toc li{margin:1px 0}
.pb{break-before:page}
"""

H = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="cover">
<div class="k">RURALINK · province de Chefchaouen</div>
<h1>Système d'indexation des douars :<br>algorithmes et méthodes</h1>
<div class="sub">Comment sont calculés les indices, les niveaux, les privations, les profils, la priorité d'intervention
et la fiabilité de chacun des {A['n_douars']} douars, et comment s'en servir pour aider au mieux.</div>
<p style="margin-top:30px;color:#6b7280">Document de référence · tous les calculs décrits sont exécutés par le code du projet
(<code>pipeline/indexation.py</code>, <code>pipeline/build_data.py</code>) et recalculés en direct dans l'application (<code>js/app.js</code>).</p>
</div>

<h2>Sommaire</h2>
<ol class="toc">
<li>Vue d'ensemble et chaîne de calcul</li><li>Données et qualité</li><li>Imputation hiérarchique des distances manquantes</li>
<li>Fonction de notation (6 notes de 5 à 99)</li><li>Indice d'accès IA et indice renforcé IR</li><li>Niveaux de besoin : ruptures naturelles de Jenks</li>
<li>Nouvelles variables : privations (Alkire-Foster), intensité c, déséquilibre σ</li><li>Priorité d'intervention P</li>
<li>Profils de douars (k-means)</li><li>Incertitude, robustesse (Monte-Carlo) et fiabilité</li><li>Validation statistique : CRITIC, ACP, Cronbach, sensibilité</li>
<li>Inégalités et contexte local (η², Gini, fraction, commune)</li><li>Positions sur la carte</li><li>Exemple complet</li><li>Comment décider de l'aide</li><li>Limites et paramètres</li></ol>

<h2>1. Vue d'ensemble</h2>
<p>L'application répond à une question : <b>quels douars ont besoin d'aide, de quel type, et par où commencer ?</b>
Chaque douar reçoit une « carte » (comme une carte de jeu) avec un score global et des indicateurs détaillés. La chaîne de calcul comprend huit étapes :</p>
<div class="fig">{img('fig_flux.png','100%')}</div>
<p>Le score principal est l'<b>indice renforcé IR</b> (0 à 99, plus c'est haut, mieux le douar est desservi). Il est complété par des variables
dérivées qui répondent à des questions différentes :</p>
<table><tr><th>Variable</th><th>Question à laquelle elle répond</th></tr>
<tr><td>IA, IR</td><td>Globalement, le douar est-il bien ou mal desservi ?</td></tr>
<tr><td>Niveau (Critique → Faible)</td><td>Dans quelle catégorie de besoin se trouve-t-il ?</td></tr>
<tr><td>Privations (nb, c), multi-privé</td><td>Dans combien de domaines manque-t-il de l'essentiel, et avec quel poids ?</td></tr>
<tr><td>Déséquilibre σ</td><td>Le douar a-t-il un seul gros manque ou un manque diffus ?</td></tr>
<tr><td>Priorité P</td><td>Par où commencer, en tenant compte du nombre d'habitants ?</td></tr>
<tr><td>Profil (k-means)</td><td>À quelle « famille » de douars ressemble-t-il (même type d'aide) ?</td></tr>
<tr><td>Intervalle, stabilité, fiabilité</td><td>Peut-on se fier à ce score ?</td></tr></table>

<h2>2. Données et qualité</h2>
<p>La base contient <b>{A['n_douars']} douars</b> de 27 communes et 5 cercles : population, ménages, type d'habitat (groupé, éclaté, dispersé)
et six distances en kilomètres jusqu'au service le plus proche :</p>
<table><tr><th>Service</th><th>Colonne</th><th>Distance « bonne » g</th><th>Distance « mauvaise » b</th><th>Poids expert</th><th>Médiane / p90 / p95 observées</th><th>Poids CRITIC</th></tr>{stats_rows}</table>
<p>Les seuils g et b ont été fixés d'après la distribution observée (médiane, p90, p95) ; le poids expert traduit l'urgence
(santé et route d'abord). <b>{A['n_mesures']} douars ont leurs six distances mesurées ; {A['n_estimes']} ({sp(A['pop_estimes'])} habitants) ont au moins une distance manquante</b> et sont <i>estimés</i> (section 3).
Ces douars sont signalés partout dans l'application.</p>
<h3>Contrôles de qualité</h3>
<ul><li>Taille moyenne des ménages (population / ménages) : médiane entre {f2(A['menage']['q1'])} et {f2(A['menage']['q3'])} (quartiles) ; valeurs extrêmes {f2(A['menage']['min'])} à {f2(A['menage']['max'])}.
Règle de détection : valeur hors de [Q1 − 3·IQR ; Q3 + 3·IQR]. Anomalie signalée : {len(A['menage']['anomalies'])} douar (taille {f1(A['menage']['anomalies'][0][2])} personnes/ménage).</li>
<li>Les noms de douars sont arabes ; la carte les associe aux noms OpenStreetMap par appariement de textes (section 13).</li></ul>

<h2 class="pb">3. Imputation hiérarchique des distances manquantes</h2>
<p><b>Principe</b> : un douar sans distance prend la <i>médiane</i> de ses voisins mesurés, du plus proche au plus large, en s'arrêtant au premier groupe d'au moins 2 douars mesurés.</p>
<div class="f">1. médiane de la fraction (sous-commune) du douar        → source 1
2. sinon médiane de la commune                              → source 2
3. sinon médiane de la province                             → source 3
Intervalle : quartiles Q25 et Q75 du groupe retenu.</div>
<p>Résultat : <b>{src['1']} douars</b> estimés par leur fraction, <b>{src['2']}</b> par leur commune, {src['3']} par la province. La médiane est préférée à la moyenne car elle résiste aux valeurs extrêmes.
Les quartiles servent ensuite à borner l'incertitude (section 10) : un douar estimé ne reçoit jamais le même niveau de fiabilité qu'un douar mesuré.</p>

<h2>4. Fonction de notation</h2>
<p>Chaque distance d (km) est transformée en une note de 5 à 99 par une fonction <b>linéaire entre une distance « bonne » g et une distance « mauvaise » b</b> :</p>
<div class="f">t = min(1 ; max(0 ; (d − g) / (b − g)))
note = arrondi( 99 − 94 · t )           (arrondi « demi vers le haut »)
d ≤ g → 99      d ≥ b → 5</div>
<div class="fig">{img('fig_notation.png','88%')}<small>Une courbe par service, tracée en fonction de la distance exprimée en % de b.</small></div>
<p>La note minimale est 5 (et non 0) pour que la moyenne géométrique (section 5) reste définie. Les six notes (Santé, Primaire, Collège, Lycée, Route, Piste) sont lisibles directement : 99 = accès excellent, 5 = quasi-inaccessible.</p>

<h2>5. Indice d'accès IA et indice renforcé IR</h2>
<p>Avec les poids w<sub>i</sub> (somme = 100 %) et les notes S<sub>i</sub> :</p>
<div class="f">IA = Σ w_i · S_i / Σ w_i                    (moyenne arithmétique pondérée)
IR = exp( Σ w_i · ln(S_i) / Σ w_i )          (moyenne géométrique pondérée)</div>
<p><b>Pourquoi ajouter IR ?</b> La moyenne arithmétique est <i>compensatoire</i> : un excellent accès à la route peut masquer l'absence totale de centre de santé.
La moyenne géométrique est <i>non compensatoire</i> : une note très basse tire fortement le score vers le bas. On a toujours IR ≤ IA (inégalité arithmético-géométrique), et l'écart IA − IR mesure le déséquilibre du douar.</p>
<div class="fig">{img('fig_ia_ir.png','55%')}<small>Chaque point est un douar ; sous la diagonale, la pénalité de déséquilibre.</small></div>
<p>Dans la province : IA moyen {f1(A['ir_stats']['ia_moy'])}, IR moyen {f1(A['ir_stats']['moy'])}, médiane {f1(A['ir_stats']['med'])} ; pénalité moyenne {f1(A['penalite_moy'])} points, maximale {f1(A['penalite_max'])} points.
Le classement reste cohérent (corrélation de Spearman IA/IR = {f3(A['rho_ia_ir'])}), mais IR change la place des douars très inégaux. <b>La note affichée sur chaque carte (OVR) est IR arrondi.</b></p>

<h2 class="pb">6. Niveaux de besoin : ruptures naturelles de Jenks</h2>
<p>Les niveaux ne sont plus fixés à la main (45/62/80) mais <b>calculés sur la distribution</b> d'IR par la méthode de Jenks (Fisher) : on choisit les 3 coupures qui <i>minimisent la variance à l'intérieur des 4 classes</i> (et maximisent celle entre classes), par programmation dynamique.</p>
<div class="f">minimiser  Σ_classes Σ_{{x dans la classe}} (x − moyenne de la classe)²
sur toutes les façons de découper les IR triés en 4 groupes contigus</div>
<div class="fig">{img('fig_jenks.png','90%')}<small>Coupures brutes : {", ".join(f1(c) for c in A['jenks_brut'])} → arrondies à {A['cuts'][0]}, {A['cuts'][1]}, {A['cuts'][2]}.</small></div>
<table><tr><th>Niveau</th><th>Règle (OVR)</th><th>Douars</th><th>Habitants</th></tr>{niv_rows}</table>
<p>Les coupures sont exportées dans <code>data.json</code> ; l'application lit ces valeurs, donc changer la méthode n'exige aucune modification du code d'affichage.</p>

<h2>7. Nouvelles variables : privations, intensité, déséquilibre</h2>
<h3>7.1 Privations (méthode d'Alkire-Foster)</h3>
<p>Un douar est <b>privé</b> d'un service si sa note est inférieure au seuil z = {ix.SEUIL_PRIVATION} (≈ distance supérieure à la moitié du trajet entre « bonne » et « mauvaise »).</p>
<div class="f">privation_i = 1 si S_i &lt; 55, sinon 0
nb  = Σ privation_i                              (nombre de privations, 0 à 6)
c   = Σ w_i · privation_i / Σ w_i               (intensité pondérée, 0 à 1)
multi-privé  ⇔  c ≥ 1/3</div>
<p>Contrairement à l'indice, ces variables comptent les <b>manques réels</b> sans les compenser. À l'échelle de la province : <b>{A['multi_prives']} douars multi-privés ({sp(A['pop_multi'])} habitants)</b>.</p>
<h3>7.2 Indice de pauvreté multidimensionnelle ajusté M0</h3>
<div class="f">H  = population des douars multi-privés / population totale        (incidence)
A  = moyenne de c chez les multi-privés, pondérée par la population (intensité)
M0 = H × A</div>
<p>Province : H = {pc(A['m0_province']['H'])}, A = {pc(A['m0_province']['A'])}, <b>M0 = {f3(A['m0_province']['M0'])}</b>. M0 permet de comparer les communes avec <i>une seule valeur</i> qui combine « combien de personnes » et « à quel point ».</p>
<h3>7.3 Déséquilibre σ</h3>
<div class="f">m = Σ w_i S_i / Σ w_i
σ = √( Σ w_i (S_i − m)² / Σ w_i )          (écart-type pondéré des six notes)</div>
<p>σ élevé = un douar contrasté (ex. route excellente, santé introuvable) : l'aide doit être <i>ciblée</i> sur le service manquant. σ faible = situation homogène : soit tout va bien, soit tout manque (aide <i>globale</i>).</p>

<h2 class="pb">8. Priorité d'intervention P</h2>
<p>L'indice dit <i>qui</i> est mal desservi ; la priorité dit <i>par où commencer</i>, en comptant aussi le nombre de personnes touchées.</p>
<div class="f">sévérité   = (100 − OVR) / 100
rang_pop   = rang percentile de la population (0 = plus petit douar, 1 = plus grand)
P = 100 × ( 0,45 × sévérité + 0,25 × c + 0,30 × rang_pop )</div>
<p>Le rang percentile (plutôt que la population brute) évite qu'un très gros douar écrase tous les autres. Les poids 45 / 25 / 30 sont un choix normatif : la gravité compte le plus,
la population assure que l'aide touche beaucoup de monde. Sensibilité du classement P (Spearman) : poids égaux = {f3(rp['égaux (1/3 chacun)'])} ;
sans population = {f3(rp['sans population'])} ; population forte (50 %) = {f3(rp['population forte'])}. Le classement est stable, mais le choix de donner plus de poids à la population déplace réellement certains douars : c'est une décision à assumer et à expliquer aux donateurs.</p>

<h2>9. Profils de douars (k-means)</h2>
<p>Pour regrouper les douars qui ont <b>le même type de manque</b>, on applique la classification <i>k-means</i> aux six notes standardisées (z-scores).</p>
<div class="f">z_ij = (S_ij − moyenne_j) / écart-type_j            (sur les douars mesurés)
k-means (k = 6, 50 initialisations, graine {ix.SEED}) → minimise Σ distance(z, centre)²
Les douars estimés sont rattachés au centre le plus proche.
Les profils sont ordonnés du plus en besoin au mieux desservi (moyenne géométrique des notes du centre).</div>
<p><b>Choix de k</b> : coefficient de silhouette pour k = 3…8 : {", ".join(f"k={k} → {f2(v)}" for k, v in sil.items())}. La silhouette est la plus élevée à k = 3 mais ne distingue alors pas assez de types d'aide ;
k = 6 est un compromis de lisibilité (silhouette {f2(sil['6'])}, du même ordre que k = 5 et k = 7), chaque profil ayant une recommandation d'aide distincte.</p>
<div class="fig">{img('fig_profils.png','94%')}<small>Notes moyennes de chaque profil (rouge = manque, vert = bien desservi).</small></div>
<table><tr><th>Profil</th><th>Douars</th><th>Habitants</th><th>IR moyen</th></tr>{prof_rows}</table>
<p>Le nom du profil est généré automatiquement : on liste (jusqu'à 3) les services dont la note moyenne du centre est inférieure à 50.</p>

<h2 class="pb">10. Incertitude, robustesse et fiabilité</h2>
<h3>10.1 Monte-Carlo sur les poids</h3>
<p>Les poids experts sont un jugement : on teste si le niveau d'un douar change quand on les modifie légèrement. On tire {sp(ix.MC_DRAWS)} jeux de poids W suivant une <b>loi de Dirichlet</b> centrée sur les poids experts :</p>
<div class="f">W ~ Dirichlet( κ · w ),  κ = {ix.MC_KAPPA}        (κ grand = peu de variation autour de w)
IR_t = exp( Σ W_ti · ln S_i )                t = 1…{sp(ix.MC_DRAWS)}
stabilité = part des tirages où le niveau de Jenks du douar reste le même
intervalle [lo ; hi] = percentiles 5 et 95 de IR_t</div>
<h3>10.2 Incertitude due à l'imputation</h3>
<p>Pour un douar estimé, on recalcule IR avec les distances Q75 (bornes basses de l'indice) puis Q25 (bornes hautes). L'intervalle final est l'union des deux intervalles.</p>
<div class="fig">{img('fig_robustesse.png','94%')}<small>Les points rouges (douars estimés) ont des intervalles nettement plus larges.</small></div>
<h3>10.3 Niveau de fiabilité</h3>
<table><tr><th>Cas</th><th>Fiabilité</th></tr>
<tr><td>Mesuré et stabilité ≥ 90 %</td><td><b>Haute</b></td></tr>
<tr><td>Mesuré et stabilité entre 70 % et 90 %</td><td>Moyenne</td></tr>
<tr><td>Mesuré et stabilité &lt; 70 %</td><td>Faible</td></tr>
<tr><td>Estimé, même niveau aux bornes de l'intervalle et stabilité ≥ 70 %</td><td>Moyenne</td></tr>
<tr><td>Estimé dans les autres cas</td><td>Faible</td></tr></table>
<p>Répartition : <b>{fi['2']} douars à fiabilité haute</b>, {fi['1']} moyenne, {fi['0']} faible. Un donateur doit <i>vérifier sur place</i> avant d'engager une dépense importante dans un douar à fiabilité faible.</p>

<h2>11. Validation statistique</h2>
<h3>11.1 Poids objectifs CRITIC</h3>
<p>Pour contrôler les poids experts, on calcule des poids « objectifs » par la méthode CRITIC (Diakoulaki, 1995) : un indicateur pèse davantage s'il est <i>contrasté</i> (grand écart-type) et <i>peu redondant</i> avec les autres (faible corrélation).</p>
<div class="f">Z_ij = (S_ij − min_j)/(max_j − min_j)
C_j  = σ_j · Σ_k (1 − r_jk)          (r = corrélation de Pearson)
poids_j = C_j / Σ C</div>
<p>Poids CRITIC (tableau section 2) : de {f1(min(A['w_critic'])*100)} % à {f1(max(A['w_critic'])*100)} %. Le classement obtenu avec CRITIC est quasi identique au classement expert (Spearman = {f3(A['rho_poids']['critic'])}) ; avec des poids égaux : {f3(A['rho_poids']['egaux'])}.
<b>Conclusion : le classement ne dépend pas fortement du jeu de poids</b>, ce qui renforce la confiance. L'application permet de basculer entre les trois jeux de poids (page « Comprendre l'indice »).</p>
<h3>11.2 Corrélations et ACP</h3>
<div class="fig">{img('fig_correlation.png','48%')} {img('fig_acp.png','100%')}</div>
<p>L'analyse en composantes principales (valeurs propres de la matrice de corrélation des notes standardisées) montre que la 1<sup>re</sup> composante explique {pc(A['acp_variance'][0])} de la variance et les deux premières {pc(A['acp_variance'][0]+A['acp_variance'][1])}.
Les notes d'enseignement et de santé sont fortement liées (« isolement des services »), tandis que la piste ({f2(A['acp_charges_pc1'][5])}) et le primaire ({f2(A['acp_charges_pc1'][1])}) apportent une information différente. Le score de la composante 1 est presque identique à IA (Spearman = {f3(A['rho_pc1_ia'])}) : l'indice synthétise bien l'essentiel de l'information.</p>
<h3>11.3 Cohérence interne (alpha de Cronbach)</h3>
<div class="f">α = k/(k−1) · (1 − Σ variances des notes standardisées / variance de leur somme)</div>
<p>α = <b>{f2(A['alpha'])}</b> : acceptable (&gt; 0,7). Les six notes mesurent une dimension commune (l'accès aux services), tout en gardant des facettes distinctes, ce qui justifie à la fois un score global et des indicateurs séparés.</p>
<h3>11.4 Sensibilité aux seuils g et b</h3>
<p>On refait le calcul en variant de ±20 % toutes les distances g ou b, et on compare les classements (Spearman) : b −20 % : {f3(sens['b -20 %'])} ; b +20 % : {f3(sens['b +20 %'])} ; g −20 % : {f3(sens['g -20 %'])} ; g +20 % : {f3(sens['g +20 %'])}. Le classement est donc très robuste au choix des seuils.</p>

<h2 class="pb">12. Inégalités et contexte local</h2>
<h3>12.1 Rapport de corrélation η²</h3>
<div class="f">η² = variance inter-groupes / variance totale</div>
<p>Part de la variation d'IR expliquée par le lieu : cercle {pc(A['eta2']['cercle'])}, commune {pc(A['eta2']['commune'])}, <b>fraction {pc(A['eta2']['fraction'])}</b>.
Le territoire <i>très local</i> (la fraction) explique l'essentiel : les besoins se concentrent par poches, et non par grandes zones. C'est la raison pour laquelle l'application compare chaque douar à sa fraction et propose des <b>actions groupées</b> (un seul projet pour plusieurs douars voisins).</p>
<h3>12.2 Indice de Gini intra-commune</h3>
<div class="f">G = 1 − Σ (F_k − F_(k−1)) · (L_k + L_(k−1))          (courbe de Lorenz, pondérée par la population)</div>
<p>G mesure l'inégalité <i>à l'intérieur</i> d'une commune : une commune dont la moyenne est correcte peut cacher des douars très isolés (Gini élevé).</p>
<div class="fig">{img('fig_communes.png','78%')}<small>Barres : IR moyen pondéré par la population. Points noirs : Gini.</small></div>
<table><tr><th>Cinq communes les plus en besoin</th><th>Douars</th><th>Habitants</th><th>IR moyen</th><th>Gini</th><th>M0</th></tr>{com_rows}</table>
<h3>12.3 Contexte local d'un douar</h3>
<p>Pour chaque douar, l'application calcule l'indice moyen des autres douars de sa fraction et l'écart (delta) avec le douar. Un delta ≤ −10 signale un douar nettement plus isolé que ses voisins ; si la moyenne de toute la fraction (au moins 2 douars) est au niveau « Élevé » ou pire, la fraction est signalée comme <b>zone prioritaire</b> et une recommandation d'action groupée est proposée.</p>

<h2>13. Positions sur la carte</h2>
<p>Les coordonnées ne figurent pas dans les données sources. Elles proviennent de l'appariement des noms de douars avec ceux d'OpenStreetMap : <b>{A['exacts']} positions exactes</b> (nom identique) et {A['n_douars']-A['exacts']} approximatives
(placées près du centre de leur commune). Les positions approximatives ne doivent pas servir à naviguer : elles sont marquées dans la carte, et le lien « Chercher ce douar sur Google Maps » (ou « Ouvrir en vue satellite » pour les positions exactes) ouvre Google Maps pour la vérification visuelle.</p>

<h2 class="pb">14. Exemple complet</h2>
<p>Douar fictif, avec les distances ci-dessous (la population est supposée au 80<sup>e</sup> percentile) :</p>
<table><tr><th>Service</th><th>Distance</th><th>g / b</th><th>Note</th><th>Poids</th><th>Privé (&lt; 55)</th></tr>{ex_rows}</table>
<ul><li><b>IA</b> = {f1(ex_ia)} · <b>IR</b> = {f1(ex_ir)} → OVR = {int(ex_ir+.5)}  (pénalité de {f1(ex_ia-ex_ir)} points)</li>
<li>Privations : <b>{int(ex_nb[0])}</b> sur 6, intensité c = {f2(ex_c[0])} → {"multi-privé" if ex_c[0] >= 1/3 else "non multi-privé"}</li>
<li>Déséquilibre σ = {f1(ex_sig)} → manque ciblé plutôt que diffus</li>
<li>Priorité P = 100 × (0,45 × {f2((100-int(ex_ir+.5))/100)} + 0,25 × {f2(ex_c[0])} + 0,30 × 0,80) = <b>{f1(ex_prio)}</b></li></ul>
<p>Lecture : le douar paraît correct en moyenne (IA {f1(ex_ia)}), mais l'isolement sanitaire et la distance au collège révèlent un besoin ciblé que la moyenne arithmétique cache. C'est exactement le rôle de IR et des privations.</p>

<h2>15. Comment décider de l'aide</h2>
<table><tr><th>Constat dans l'application</th><th>Décision recommandée</th></tr>
<tr><td>Niveau Critique + multi-privé + fiabilité haute</td><td>Intervention prioritaire, projet intégré (santé, transport, école)</td></tr>
<tr><td>σ élevé, 1 ou 2 privations</td><td>Aide ciblée sur le service manquant (ex. unité mobile de soins, transport scolaire)</td></tr>
<tr><td>σ faible et IR bas (manque diffus)</td><td>Désenclavement : piste/route d'abord, puis services</td></tr>
<tr><td>Douar isolé par rapport à ses voisins (delta ≤ −10)</td><td>Rattacher au service de la fraction voisine, mutualiser</td></tr>
<tr><td>Plusieurs douars voisins du même profil</td><td>Action groupée (un équipement pour plusieurs douars)</td></tr>
<tr><td>Fiabilité faible ou douar estimé</td><td>Vérification de terrain avant tout engagement financier</td></tr>
<tr><td>Classement par priorité P</td><td>Ordre de passage ; à doser avec la fiabilité</td></tr></table>
<div class="box"><b>Règle simple</b> : le niveau dit « quel degré d'urgence », le profil dit « quel type d'aide », la priorité dit « par où commencer » et la fiabilité dit « avec quelle certitude ».</div>

<h2>16. Limites et paramètres</h2>
<div class="warn"><ul>
<li>Les distances mesurent l'<b>accès physique</b>, pas la qualité ni l'offre des services (personnel, horaires, équipement) ni la pauvreté des ménages.</li>
<li>{A['n_estimes']} douars ({sp(A['pop_estimes'])} habitants) reposent sur des distances estimées ; leurs résultats sont indicatifs.</li>
<li>Les poids experts, les seuils g/b, le seuil de privation (55) et les poids de la priorité (45/25/30) sont des <b>choix normatifs</b> ; les analyses de sensibilité montrent que le classement est stable, mais pas que ces choix sont « vrais ».</li>
<li>{A['n_douars']-A['exacts']} positions sont approximatives ; l'imagerie satellite n'est pas intégrée dans l'application (liens vers Google Maps).</li>
<li>Les profils dépendent du choix k = 6 ; d'autres valeurs donnent d'autres regroupements.</li></ul></div>
<h3>Paramètres du projet (fichier <code>pipeline/indexation.py</code>)</h3>
<table><tr><th>Paramètre</th><th>Valeur</th><th>Rôle</th></tr>
<tr><td>NOTE_MIN / NOTE_MAX</td><td>5 / 99</td><td>Bornes des notes</td></tr>
<tr><td>SEUIL_PRIVATION</td><td>{ix.SEUIL_PRIVATION}</td><td>Note en dessous de laquelle il y a privation</td></tr>
<tr><td>SEUIL_MULTI</td><td>1/3</td><td>Intensité à partir de laquelle un douar est multi-privé</td></tr>
<tr><td>PRIORITE</td><td>{ix.PRIORITE}</td><td>Poids sévérité, intensité, population</td></tr>
<tr><td>K_PROFILS</td><td>{ix.K_PROFILS}</td><td>Nombre de profils k-means</td></tr>
<tr><td>MC_DRAWS / MC_KAPPA</td><td>{sp(ix.MC_DRAWS)} / {ix.MC_KAPPA}</td><td>Tirages Monte-Carlo, concentration de Dirichlet</td></tr>
<tr><td>SEED</td><td>{ix.SEED}</td><td>Graine aléatoire (résultats reproductibles)</td></tr></table>
<h3>Pour recalculer</h3>
<div class="f">pip install numpy pandas scipy scikit-learn matplotlib playwright
python pipeline/build_data.py      # données + analysis.json
python pipeline/make_figures.py    # figures
python docs/build_pdf.py           # ce document</div>
<p>Références : Alkire &amp; Foster (2011), <i>Counting and multidimensional poverty measurement</i> ; Jenks (1967) ; Diakoulaki, Mavrotas &amp; Papayannakis (1995), CRITIC ; Lloyd (1982) et Rousseeuw (1987) pour k-means et la silhouette ; Cronbach (1951) ; OCDE/JRC (2008), <i>Handbook on Constructing Composite Indicators</i>.</p>
</body></html>"""

html_path = os.path.join(RACINE, "docs", "methodologie_indexation.html")
open(html_path, "w", encoding="utf-8").write(H)

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto("file://" + html_path)
    pg.wait_for_timeout(300)
    out = os.path.join(RACINE, "docs", "methodologie_indexation.pdf")
    pg.pdf(path=out, format="A4", print_background=True, display_header_footer=True,
           header_template="<span></span>",
           footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#888">RURALINK · méthodologie d\'indexation · <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
           margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
    b.close()
os.remove(html_path)
print("PDF écrit :", out)
