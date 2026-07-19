# Renommage par IA

Renommage automatique de documents (PDF, DOCX, TXT, MD) via un modèle de langage local [Ollama](https://ollama.com/).

Le script extrait le texte du document, l'analyse avec le LLM, puis propose un nom structuré :

```
{client}_{nature}_{sujet}_{annee}.ext
```

Exemple : `DUPONT_SA_facture_loyer_bureau_2024.pdf`

## Prérequis

- **Python 3.10+** — [python.org](https://www.python.org/downloads/) (cochez « Add Python to PATH » à l'installation)
- **Ollama** — [ollama.com](https://ollama.com/download)

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/Fabrice-Heuvrard/renommage-par-ia.git
cd renommage-par-ia
```

### 2. Installer les dépendances Python

```bash
pip install -r requirements.txt
```

### 3. Télécharger le modèle Ollama

Le modèle par défaut est `qwen2.5:0.5b` (léger et rapide) :

```bash
ollama pull qwen2.5:0.5b
```

Pour utiliser un autre modèle, passez l'option `--modele` (voir [Utilisation](#utilisation)).

Assurez-vous qu'Ollama tourne en arrière-plan avant d'utiliser l'outil (`ollama serve` si nécessaire).

### 4. Installation Windows (menu contextuel)

Sous Windows, double-cliquez sur `renommer.bat` pour installer l'outil dans `Documents\Renommage IA` et ajouter deux entrées au menu contextuel :

- **Renommer avec IA - Apercu** — affiche les noms proposés sans modifier les fichiers
- **Renommer avec IA - Appliquer** — renomme réellement les fichiers sélectionnés

Clic droit sur un ou plusieurs fichiers (PDF, DOCX, TXT, MD) → **Afficher d'autres options**.

Pour réinstaller (mise à jour ou réparation du menu) :

```bat
renommer.bat --reinstaller
```

## Utilisation

### Ligne de commande

Aperçu (dry-run, sans modification) :

```bash
python renommer_fichiers.py document.pdf
python renommer_fichiers.py dossier/
```

Appliquer les renommages :

```bash
python renommer_fichiers.py document.pdf --executer
python renommer_fichiers.py dossier/ --executer
```

Changer de modèle :

```bash
python renommer_fichiers.py facture.pdf --modele mistral
```

### Formats supportés

| Extension | Extraction |
|-----------|------------|
| `.pdf`    | pdfminer.six |
| `.docx`   | python-docx |
| `.txt`, `.md` | lecture directe |

### Natures de document reconnues

`releve_banque`, `contrat`, `tableau_amortissement`, `facture`, `plaquette`, `liasse_fiscale`, `inconnu`

## Dépannage

| Problème | Solution |
|----------|----------|
| `Python introuvable` | Réinstallez Python en cochant « Add to PATH », ou relancez le terminal |
| `Ollama non installe` | `pip install ollama` puis vérifiez qu'Ollama est lancé |
| Erreur de modèle | `ollama pull qwen2.5:0.5b` (ou le modèle indiqué par `--modele`) |
| Menu contextuel absent | Relancez `renommer.bat --reinstaller` |

## Licence

License: CC BY-NC 4.0
✅ Libre d'utilisation et modification personnelle/non-profit
❌ Interdit commercial sans accord
📄 Simple à mettre en place : ajouter LICENSE au dépôt
