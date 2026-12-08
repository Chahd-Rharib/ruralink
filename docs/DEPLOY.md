# Mettre RURALINK en ligne (facultatif — pour un usage local, voir README.md)

En local, rien de tout cela n'est nécessaire : `start.bat` suffit.

## Important : la base de données est un fichier SQLite
Les comptes, besoins et interventions sont dans `database/ruralink.db`. En ligne, ce fichier doit être sur un **disque qui persiste** :
- l'hébergement gratuit de Render (disque éphémère) **efface la base à chaque redémarrage ou mise à jour** ;
- sur Render, ajoutez un *Disk* (plan payant) monté sur `/var/data`, puis définissez `DB_FILE=/var/data/ruralink.db` ;
- ou utilisez un hébergeur avec volume persistant (Fly.io, Railway, un petit VPS).

## 1. Mettre le dossier sur GitHub
Dépôt **privé**. `.env`, `js/config.js` et `database/*.db` sont déjà exclus par `.gitignore`.

## 2. Clé Gemini du site (gratuite)
https://aistudio.google.com/apikey → créer une clé, à coller dans les variables de l'hébergeur (jamais dans le code).

## 3. Hébergement (exemple : Render)
1. https://render.com → *New → Blueprint* → choisir le dépôt (`render.yaml` configure tout).
2. Renseigner `GEMINI_API_KEY`, `RURALINK_ADMIN_CODE` et, si vous avez un disque, `DB_FILE`.
3. Render donne une adresse `https://ruralink-xxxx.onrender.com` : c'est le site complet (pages, comptes, IA).
4. Servez toujours le site en **HTTPS**.

## Notes
- Les comptes de test (`aidant@demo.ma`, `habitant@demo.ma`) ne sont jamais créés en production (`NODE_ENV=production`, déjà réglé dans `render.yaml`).
- Sans serveur de mail (SMTP), les comptes sont validés automatiquement et « Mot de passe oublié » ne peut pas envoyer de code. Pour l'activer : variables `SMTP_*` (voir `.env.example`).
- Le plan gratuit de Render s'endort après inactivité : la première visite peut prendre ~1 minute.
- `js/config.js` (clés Gemini et Google côté navigateur) est lisible par tous les visiteurs : en ligne, laissez-le vide ou utilisez des clés restreintes.
