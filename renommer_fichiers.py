#!/usr/bin/env python3
"""Renommage de fichiers via LLM local (Ollama)."""

import re
import sys
import json
import argparse
import unicodedata
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

MODELE_OLLAMA = "qwen2.5:0.5b"
PATTERN_NOM = "{client}_{nature}_{sujet}_{annee}{ext}"
EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
MAX_CHARS = 800

NATURES_VALIDES = frozenset({
    "releve_banque", "contrat", "tableau_amortissement",
    "facture", "plaquette", "liasse_fiscale", "inconnu",
})

INSTRUCTIONS_NOMMAGE = """
Tu es un assistant de classement de documents comptables et juridiques.
Analyse le texte ci-dessous et retourne UNIQUEMENT un objet JSON valide
(aucun texte avant ou après) avec les champs suivants :

- "client"  : société ou client principal, MAJUSCULES, sans accents, max 25 car.,
              underscores à la place des espaces. Si inconnu : "INCONNU"
- "nature"  : EXACTEMENT une valeur parmi :
              releve_banque | contrat | tableau_amortissement | facture | plaquette | liasse_fiscale
              Sinon : "inconnu"
- "sujet"   : précision en minuscules, max 30 car., underscores. Ex: "loyer_bureau"
- "annee"   : année sur 4 chiffres. Si inconnue : "SANS-DATE"

Exemple : {"client": "DUPONT_SA", "nature": "facture", "sujet": "loyer_bureau", "annee": "2024"}
"""


def extraire_texte(chemin: Path) -> str:
    ext = chemin.suffix.lower()
    try:
        if ext == ".pdf":
            from pdfminer.high_level import extract_text
            return extract_text(str(chemin)).strip()[:MAX_CHARS]
        if ext == ".docx":
            from docx import Document
            texte = "\n".join(p.text for p in Document(str(chemin)).paragraphs if p.text.strip())
            return texte[:MAX_CHARS]
        if ext in (".txt", ".md"):
            for encoding in ("utf-8", "latin-1", "cp1252"):
                try:
                    return chemin.read_text(encoding=encoding)[:MAX_CHARS]
                except Exception:
                    continue
            return "[Impossible de lire le fichier texte]"
    except ImportError:
        return "[Dépendance manquante — pip install ollama pdfminer.six python-docx]"
    except Exception as e:
        return f"[Erreur lecture : {e}]"
    return "[Format non pris en charge]"


def analyser_avec_llm(texte: str, modele: str) -> dict:
    try:
        import ollama
        prompt = INSTRUCTIONS_NOMMAGE + "\n\nCONTENU DU DOCUMENT :\n" + texte
        reponse = ollama.chat(
            model=modele,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 120},
        )
        contenu = reponse["message"]["content"].strip()
        match = re.search(r"\{[^}]+\}", contenu, re.DOTALL)
        return json.loads(match.group()) if match else {}
    except ImportError:
        print("  x Ollama non installe — pip install ollama")
        return {}
    except Exception as e:
        print(f"  x Erreur LLM : {e}")
        return {}


def nettoyer(valeur: str) -> str:
    valeur = unicodedata.normalize("NFD", valeur)
    valeur = "".join(c for c in valeur if unicodedata.category(c) != "Mn")
    valeur = re.sub(r'[<>:"/\\|?*]', "_", valeur)
    return re.sub(r"_+", "_", valeur).strip("_")


def normaliser_nature(valeur: str) -> str:
    valeur = nettoyer(valeur).lower().replace("-", "_")
    return valeur if valeur in NATURES_VALIDES else "inconnu"


def construire_nom(champs: dict, chemin_original: Path) -> str:
    return PATTERN_NOM.format(
        client=nettoyer(champs.get("client", "INCONNU")),
        nature=normaliser_nature(champs.get("nature", "inconnu")),
        sujet=nettoyer(champs.get("sujet", "document")),
        annee=nettoyer(champs.get("annee", "SANS-DATE")),
        ext=chemin_original.suffix.lower(),
    )


def nom_unique(dossier: Path, nom: str) -> str:
    if not (dossier / nom).exists():
        return nom
    base, ext = Path(nom).stem, Path(nom).suffix
    i = 2
    while (dossier / f"{base}_{i}{ext}").exists():
        i += 1
    return f"{base}_{i}{ext}"


def traiter_fichiers(fichiers: list[Path], executer: bool, modele: str):
    fichiers = [f.resolve() for f in fichiers if f.is_file() and f.suffix.lower() in EXTENSIONS]

    if not fichiers:
        print("Aucun fichier compatible dans la selection.")
        return

    print(f"\n{'='*60}")
    print(f"  Modèle : {modele}")
    print(f"  Mode   : {'RENOMMAGE RÉEL' if executer else 'DRY-RUN (aperçu)'}")
    print(f"  Fichiers : {len(fichiers)}")
    print(f"{'='*60}\n")

    renommes = echecs = 0

    for fichier in fichiers:
        dossier = fichier.parent
        print(f"  > {fichier.name}")

        texte = extraire_texte(fichier)
        if texte.startswith("["):
            print(f"  ! {texte}\n")
            echecs += 1
            continue

        champs = analyser_avec_llm(texte, modele)
        if not champs:
            print("  ! LLM n'a pas retourne de JSON valide\n")
            echecs += 1
            continue

        nouveau_nom = nom_unique(dossier, construire_nom(champs, fichier))
        nature = normaliser_nature(champs.get("nature", ""))

        print(f"  → {nouveau_nom}")
        print(f"     client={champs.get('client')} | nature={nature} | sujet={champs.get('sujet')} | année={champs.get('annee')}")

        if executer and fichier.name != nouveau_nom:
            fichier.rename(dossier / nouveau_nom)
            print("  OK Renomme")
            renommes += 1
        elif not executer:
            print("  (dry-run — pas de modification)")
        print()

    print(f"{'='*60}")
    print(f"  Résultat : {renommes} renommé(s), {echecs} échec(s)")
    if not executer:
        print("  i Relancez avec --executer pour appliquer les changements.")
    print(f"{'='*60}\n")


def traiter_dossier(dossier: Path, executer: bool, modele: str):
    fichiers = [
        f for f in dossier.iterdir()
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]
    traiter_fichiers(fichiers, executer, modele)


def main():
    parser = argparse.ArgumentParser(description="Renommage intelligent via Ollama")
    parser.add_argument("chemins", nargs="+", help="Un ou plusieurs fichiers/dossiers")
    parser.add_argument("--executer", action="store_true", help="Applique les renommages")
    parser.add_argument("--modele", default=MODELE_OLLAMA, help=f"Modèle Ollama (défaut : {MODELE_OLLAMA})")
    args = parser.parse_args()

    fichiers = []
    dossiers = []

    chemins = [c for c in args.chemins if c.strip().strip('"')]

    for arg in chemins:
        chemin = Path(arg).expanduser().resolve()
        if chemin.is_file():
            fichiers.append(chemin)
        elif chemin.is_dir():
            dossiers.append(chemin)
        else:
            print(f"Erreur : '{chemin}' introuvable.")
            sys.exit(1)

    if fichiers:
        traiter_fichiers(fichiers, args.executer, args.modele)
    for dossier in dossiers:
        traiter_dossier(dossier, args.executer, args.modele)

    if not fichiers and not dossiers:
        print("Aucun fichier ou dossier valide.")
        sys.exit(1)


if __name__ == "__main__":
    main()
