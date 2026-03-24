# Acces API Metabase

## But

L'objectif est que Codex puisse piloter Metabase automatiquement pour :
- documenter les tables et les champs ;
- creer des questions sauvegardees ;
- assembler des dashboards ;
- faire evoluer le catalogue sans action manuelle repetee.

## Methode recommandee

Utiliser une **API key** admin.

C'est aussi ce que recommande la documentation Metabase. Les requetes utilisent ensuite l'en-tete :

- `X-API-Key: ...`

Sources officielles :
- API keys : https://www.metabase.com/docs/latest/people-and-groups/api-keys
- Working with the API : https://www.metabase.com/learn/metabase-basics/administration/administration-and-operation/metabase-api

## Pourquoi pas login / mot de passe

Metabase permet aussi un token de session via `POST /api/session`, mais leur doc recommande plutot l'API key.

Donc :
- mieux pour l'automatisation ;
- pas besoin de me donner ton mot de passe ;
- plus propre pour versionner des scripts locaux.

## Ce que tu fais une seule fois

Dans Metabase :

1. `Admin`
2. `Settings`
3. `Authentication`
4. `API Keys`
5. `Create API Key`
6. choisis une cle rattachée au groupe `Administrators`

Puis copie la cle.

## Comment me la rendre utilisable

Option recommandee :

cree un fichier a la racine du repo :

- `.env.local`

avec :

```bash
METABASE_BASE_URL=http://localhost:3000
METABASE_API_KEY=ta_cle_ici
```

Ce fichier est ignore par git.

## Verification locale

Le repo contient maintenant un helper :

- [`metabase_api.py`](/Users/akim/Documents/Donnees_municipales/scripts/metabase_api.py)

Exemples :

```bash
.venv/bin/python scripts/metabase_api.py ping
.venv/bin/python scripts/metabase_api.py me
.venv/bin/python scripts/metabase_api.py databases
.venv/bin/python scripts/metabase_api.py collections
```

## Ce que je pourrai faire ensuite

Une fois la cle accessible dans `.env.local`, je pourrai automatiser :

- creation d'une collection `Municipales 2026`
- documentation des tables `mart_*`
- documentation des champs
- creation des questions sauvegardees
- creation du premier dashboard gauche / LFI

Le script de provisioning est maintenant :

- [`provision_metabase.py`](/Users/akim/Documents/Donnees_municipales/scripts/provision_metabase.py)

Usage :

```bash
.venv/bin/python scripts/provision_metabase.py
```

## Point utile

Metabase precise que son API n'est **pas versionnee**. Donc on peut l'utiliser, mais il faut accepter qu'un script puisse avoir besoin d'etre ajuste lors d'une mise a jour future.
