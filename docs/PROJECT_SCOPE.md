# MarketPulse — Deux banques face au S&P 500

**ESILV · IF7 · Groupe 4 — Nantais** · 30 décembre 2026  
Référent : Yanis Oufriha · [Dépôt GitHub](https://github.com/batj1509-cloud/python-git-linux-projet-final)

## Question financière

Sur un an, JPMorgan Chase et Goldman Sachs ont-elles fait mieux que le S&P 500 ? De combien ?

L’application aide les étudiants en finance à comparer deux banques américaines du même indice. JPMorgan est une banque universelle, tandis que Goldman Sachs est davantage orientée vers la banque d’investissement et les marchés.

| Série | Symbole Yahoo Finance | Marché et unité |
|---|---|---|
| S&P 500, référence du marché américain | `^GSPC` | Indice américain en points |
| JPMorgan Chase | `JPM` | NYSE, USD |
| Goldman Sachs | `GS` | NYSE, USD |

## Données et calculs

On récupère un an de clôtures quotidiennes avec yfinance. On garde seulement les dates où les trois valeurs sont disponibles et positives, sans remplir les jours manquants. Il faut au moins deux dates communes.

- **Rendement** = (cours / cours commun précédent − 1) × 100. Il peut couvrir plusieurs séances si une date manque.
- **Performance cumulée** = (cours / premier cours commun − 1) × 100.
- **Base 100** = 100 × cours / premier cours commun.
- **Écart à l’indice** = performance cumulée de la banque moins celle de l’indice. Un gain de 5 % contre 3 % donne un écart de +2 points.

Les actions sont ajustées des dividendes et des divisions de titres. Le S&P 500 utilisé exclut les dividendes réinvestis, ce qui peut avantager les actions. Les frais, la fiscalité et les prévisions sont exclus.

## Page Dash

1. Afficher la source (LIVE ou échantillon synthétique), les dates et la fréquence quotidienne.
2. Choisir la période (3 mois, 6 mois ou 1 an) et recalculer les bases au début de la sélection.
3. Afficher les trois performances en %, les deux écarts en points et les trois courbes en base 100.
4. Signaler les dates écartées. En cas de panne de Yahoo Finance ou de données insuffisantes, afficher un message explicite.

## Répartition

| Issue | Responsable | Relecture | Résultat attendu |
|---|---|---|---|
| [#1 Cadrage](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/1) | Daphné | Yanis | Le README renvoie au cadrage, aux hypothèses, au croquis et aux tâches. |
| [#2 Fondations](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/2) | Yanis | Baptiste | La CI Linux lance Ruff et pytest sur chaque PR. |
| [#3 Échantillon](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/3) | Baptiste | Daphné | Le CSV documenté se lit hors ligne et contient une observation manquante. |
| [#4 Acquisition](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/4) | Baptiste | Daphné | Les trois colonnes sont normalisées et une panne simulée est testée sans réseau. |
| [#5 Calculs](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/5) | Daphné | Yanis | Les tests couvrent trois séries, dates décalées, valeurs absentes, base 100, rendements, cumul et écarts. Le README explique les limites. |
| [#6 Dash](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/6) | Yanis | Baptiste | Trois courbes, indicateurs, filtre fonctionnel et erreur explicite en l’absence de données. |
| [#7 Lancement et version](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/7) | Yanis | Baptiste | Le script Linux lance l’application et la procédure de création du tag SemVer est documentée. |
| [#8 Remise](https://github.com/batj1509-cloud/python-git-linux-projet-final/issues/8) | Baptiste | Daphné | Les trois sections du README permettent de reproduire les tests et le lancement sur un clone propre sans secret. |

## Lancement prévu sous Linux

Depuis la racine du dépôt avec Python 3.12, une fois les modules intégrés :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ruff check .
ruff format --check .
pytest -q
python -m src.app.main
```

Les tests utilisent des données locales et fonctionnent sans accès à Yahoo Finance.
