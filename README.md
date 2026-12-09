# Lea AI Agent

Lea est un agent conversationnel en ligne de commande, écrit en Python. Il utilise l'API Chat Completions d'OpenAI (ou tout service compatible) et peut appeler des outils locaux pour répondre à l'utilisateur. Il répond toujours en français.

## Fonctionnalités

Lea dispose de quatre outils :

| Outil | Défini dans | Description |
|-------|-------------|-------------|
| `get_current_time` | `tools.py` | Donne la date et l'heure actuelles à Paris. |
| `get_weather` | `tools.py` | Donne la météo actuelle d'une ville, via [Open-Meteo](https://open-meteo.com/) (aucune clé API requise). |
| `read_file` | `tools.py` | Lit un fichier `.txt` ou `.md` du dossier `documents/`, pour le lire, l'expliquer ou le résumer. |
| `retrieve_top_k` | `semantic_search.py` | Recherche sémantique (RAG) dans la base de connaissances `knowledge/` et renvoie les passages les plus pertinents. |

L'interface utilise `rich` pour afficher un indicateur d'attente pendant que le modèle réfléchit.

## Prérequis

- Python 3.13 ou plus récent
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) avec le modèle de chat `gemma4:e2b` et le modèle d'embedding `nomic-embed-text` (ou un autre service compatible OpenAI et une clé API)

## Installation

```bash
git clone <url-du-depot>
cd lea
uv sync
```

## Configuration

Créez un fichier `.env` à la racine du projet :

```env
BASE_URL=http://localhost:11434/v1
API_KEY=ollama
MODEL=gemma4:e2b
EMBEDDING_MODEL=nomic-embed-text:latest
```

Le projet utilise le modèle **`gemma4:e2b`**, exécuté en local avec [Ollama](https://ollama.com/) (API compatible OpenAI sur `http://localhost:11434/v1`). Ollama ignore la clé API, mais le client OpenAI en exige une : n'importe quelle valeur convient. Le modèle doit supporter l'appel d'outils.

Pour le télécharger et lancer Ollama :

```bash
ollama pull gemma4:e2b
ollama pull nomic-embed-text
ollama serve
```

| Variable | Rôle |
|----------|------|
| `BASE_URL` | URL de l'API compatible OpenAI. |
| `API_KEY` | Clé d'accès à l'API. |
| `MODEL` | Nom du modèle de chat à utiliser. |
| `EMBEDDING_MODEL` | Nom du modèle d'embedding, utilisé pour la recherche sémantique. |

Le fichier `.env` est ignoré par git : ne le publiez jamais.

## Utilisation

```bash
uv run main.py
```

Exemples de questions :

```
You: Quelle heure est-il ?
You: Quel temps fait-il à Lyon ?
You: Peux-tu lire article.txt et le résumer ?
You: How many annual leave days do employees get?
```

Tapez `/exit` pour quitter.

## Recherche sémantique (RAG)

Lea peut répondre à partir des fichiers `.txt` du dossier `knowledge/` (politique de l'entreprise, Python, machine learning…). Le principe :

1. **Découpage** (`chunking.py`) : chaque fichier est découpé en morceaux de 100 mots, avec 20 mots de recouvrement entre deux morceaux consécutifs.
2. **Embeddings** (`embedding.py`) : chaque morceau est transformé en vecteur par le modèle `EMBEDDING_MODEL`.
3. **Similarité** (`similarity.py`) : la question est vectorisée, puis comparée à chaque morceau par similarité cosinus (`cosine_similarity_np`, version NumPy ; `cosine_similarity` est la version en Python pur).
4. **Sélection** (`semantic_search.py`) : `retrieve_top_k(question, top_k=3, min_score=0.6)` garde les `top_k` morceaux dont le score atteint `min_score`. Si aucun morceau n'atteint le seuil, Lea répond qu'elle n'a pas trouvé d'information pertinente.

Les embeddings sont calculés au premier appel puis gardés en mémoire (`lru_cache`) : la première question est donc plus lente. Les fichiers vides sont ignorés, et seuls les `.txt` sont lus (le PDF `knowledge/demo.pdf` est ignoré).

Le prompt système demande à Lea de privilégier la base de connaissances, d'utiliser ses connaissances générales sinon, et de ne jamais inventer d'informations sur l'entreprise.

`retriever.py` est une ancienne version de la recherche, par mots-clés. `main.py` ne l'utilise plus.

Chaque module peut aussi se lancer seul pour être testé, par exemple `uv run embedding.py` ou `uv run similarity.py`.

## Structure du projet

```
lea/
├── main.py             # Boucle de conversation et déclaration des outils
├── tools.py            # Outils : heure, météo, lecture de fichier
├── semantic_search.py  # Recherche sémantique dans knowledge/
├── embedding.py        # Calcul des embeddings via l'API
├── chunking.py         # Découpage des textes en morceaux
├── similarity.py       # Similarité cosinus
├── retriever.py        # Ancienne recherche par mots-clés (non utilisée)
├── knowledge/          # Base de connaissances (fichiers .txt)
├── documents/          # Fichiers que Lea peut lire (ex. article.txt)
├── pyproject.toml      # Dépendances du projet
└── .env                # Configuration (non versionné)
```

## Sécurité de `read_file`

- Seuls les fichiers situés dans `documents/` sont accessibles. Toute tentative de sortir de ce dossier est refusée.
- Seules les extensions `.txt` et `.md` sont autorisées.
- Les fichiers de plus de 6 000 caractères sont refusés, pour limiter la taille du contexte envoyé au modèle.

## Ajouter un outil

1. Écrivez la fonction dans `tools.py`.
2. Importez-la dans `main.py` et déclarez son schéma dans la liste `tools`.
3. Ajoutez un `elif function_name == "mon_outil":` dans la boucle de traitement des appels d'outils.

## Dépendances

`openai`, `httpx`, `numpy`, `python-dotenv`, `rich`, `arabic-reshaper` et `python-bidi`.
