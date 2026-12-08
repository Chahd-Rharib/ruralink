"""Installe la base RURALINK dans Neon (ou n'importe quel PostgreSQL en ligne), en une commande.

Ce script fait, dans l'ordre :
  1. exécute les fichiers data/sql/00_init.sql ... 16_comptes_beneficiaires.sql (tables, fonctions, sécurité) ;
  2. charge les CSV de data/raw dans la base (pipeline/charger_csv_dwh.py) : douars, communes, etc. ;
  3. calcule l'indice et le publie dans la base (pipeline/build_data.py --source dwh --publier).
     Si cette étape échoue, ce n'est pas grave : le site utilise alors le fichier data/data.json.

Préparation (une seule fois) :
    pip install "psycopg[binary]"

Usage (dans PowerShell, depuis le dossier ruralink) :
    python pipeline/installer_neon.py "postgresql://neondb_owner:MOTDEPASSE@ep-xxxx.eu-central-1.aws.neon.tech/neondb?sslmode=require"

Options :
    --sans-sql      ne pas réexécuter les fichiers SQL (base déjà créée)
    --sans-publier  ne pas lancer l'étape 3
"""
import argparse
import glob
import os
import subprocess
import sys
import time

try:
    import psycopg
except ImportError:
    sys.exit('Il manque psycopg. Tapez d\'abord :  pip install "psycopg[binary]"')

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_SQL = os.path.join(RACINE, "data", "sql")


def masquer(url):
    """Cache le mot de passe dans les messages."""
    if "@" in url and "://" in url:
        debut, fin = url.split("://", 1)
        if ":" in fin.split("@", 1)[0]:
            user = fin.split(":", 1)[0]
            return f"{debut}://{user}:****@{fin.split('@', 1)[1]}"
    return url


def executer_sql(url):
    fichiers = sorted(glob.glob(os.path.join(DOSSIER_SQL, "[0-9][0-9]_*.sql")))
    if not fichiers:
        sys.exit(f"Aucun fichier SQL trouvé dans {DOSSIER_SQL}. Êtes-vous bien dans le dossier ruralink ?")
    print(f"\n[1/3] Création des tables ({len(fichiers)} fichiers SQL)")
    with psycopg.connect(url, connect_timeout=20) as conn:
        for f in fichiers:
            nom = os.path.basename(f)
            texte = open(f, encoding="utf-8").read()
            t0 = time.time()
            try:
                with conn.transaction():
                    conn.execute(texte)  # plusieurs instructions d'un coup (sans paramètres)
            except Exception as e:
                print(f"   ERREUR dans {nom} :\n   {str(e).strip()}")
                print("\nEnvoyez une capture de ce message pour qu'on corrige le fichier.")
                sys.exit(1)
            print(f"   ok  {nom}  ({time.time() - t0:.1f} s)")


def lancer(etape, script, *args, obligatoire=True):
    print(f"\n{etape}")
    env = dict(os.environ)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "pipeline", script), *args], cwd=RACINE, env=env)
    if r.returncode != 0:
        if obligatoire:
            print(f"\n{script} s'est arrêté avec une erreur (voir ci-dessus).")
            sys.exit(1)
        print(f"   {script} n'a pas abouti : pas grave, le site utilisera data/data.json.")
        return False
    return True


def main():
    ap = argparse.ArgumentParser(description="Installe la base RURALINK dans Neon")
    ap.add_argument("url", help="adresse de connexion copiée depuis Neon (entre guillemets)")
    ap.add_argument("--sans-sql", action="store_true")
    ap.add_argument("--sans-publier", action="store_true")
    a = ap.parse_args()
    url = a.url.strip().strip('"').strip("'")
    if url.startswith("psql "):
        url = url[5:].strip().strip("'").strip('"')
    if not url.startswith(("postgresql://", "postgres://")):
        sys.exit("L'adresse doit commencer par postgresql:// (copiez-la depuis le bouton « Connect » de Neon).")

    print(f"Base : {masquer(url)}")
    try:
        with psycopg.connect(url, connect_timeout=20) as conn:
            v = conn.execute("SHOW server_version").fetchone()[0]
        print(f"Connexion réussie (PostgreSQL {v})")
    except Exception as e:
        sys.exit(f"Connexion impossible : {e}\nVérifiez l'adresse (mot de passe compris) et votre connexion Internet.")

    os.environ["DATABASE_URL"] = url
    if not a.sans_sql:
        executer_sql(url)
    lancer("[2/3] Chargement des données (CSV -> base)", "charger_csv_dwh.py")
    if not a.sans_publier:
        lancer("[3/3] Calcul et publication de l'indice", "build_data.py", "--source", "dwh", "--publier",
               obligatoire=False)

    with psycopg.connect(url) as conn:
        n = conn.execute("SELECT count(*) FROM ref.douar").fetchone()[0]
    print(f"\nTerminé : {n} douars dans la base.")
    print("Copiez maintenant la même adresse dans Render, variable DATABASE_URL.")


if __name__ == "__main__":
    main()
