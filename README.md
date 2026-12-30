# MarketPulse — JPMorgan et Goldman Sachs face au S&P 500

Sur un an, laquelle des deux banques surperforme le S&P 500, et de combien ? Le tableau de bord Dash compare les trois trajectoires en base 100, les performances cumulées et les écarts à l’indice.

[Cahier des charges](docs/PROJECT_SCOPE.md) · [Données de démonstration](data/fixtures/prices.csv) · [Méthode de calcul](src/analytics/metrics.py)

## Démarrage rapide

Utiliser Git et Python 3.12. La première installation nécessite Internet. Le lancement par défaut lit un échantillon local sans clé API.

```bash
git clone https://github.com/batj1509-cloud/python-git-linux-projet-final.git
cd python-git-linux-projet-final
```

### Linux ou Codespaces

```bash
bash scripts/run.sh
```

Le script crée ou réutilise `.venv`, installe les dépendances et démarre Dash. Dans Codespaces, ouvrir le port 8050 depuis l’onglet **Ports**.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.app.main
```

Ouvrir [le tableau de bord local](http://127.0.0.1:8050). Arrêter le serveur avec **Ctrl+C**. Pour les commandes suivantes, rester à la racine du dépôt et activer l’environnement avec `source .venv/bin/activate` sous Linux ou `.\.venv\Scripts\Activate.ps1` sous PowerShell.

## Lire le tableau de bord

Les boutons **3M**, **6M** et **1A** retiennent respectivement les 63, 126 et 252 dernières séances communes au maximum. Le menu permet de changer de métrique. Survoler les courbes pour comparer les valeurs à la même date.

L’échantillon est synthétique. Il contient cinq dates du 2 au 8 janvier 2025, dont le 6 janvier sans cours pour JPM. Les trois périodes affichent donc les mêmes quatre séances communes. Les résultats suivants permettent de vérifier le fonctionnement du tableau de bord.

| Série | Base finale | Performance cumulée | Écart au S&P 500 |
| --- | ---: | ---: | ---: |
| S&P 500 | 103 | +3 % | Référence |
| JPMorgan Chase | 104 | +4 % | +1 point |
| Goldman Sachs | 105 | +5 % | +2 points |

## Lancer le dashboard avec Yahoo Finance

Arrêter le serveur de démonstration, puis exécuter cette commande dans l’environnement activé.

```bash
python -c "from src.app.main import create_app; from src.data import load_prices; create_app(data=load_prices('live'), is_live=True).run()"
```

Le mode LIVE télécharge un historique au démarrage. Relancer la commande pour actualiser les cours. En cas d’échec, le chargement signale une erreur sans basculer automatiquement sur les données fictives.

## Sources, places de cotation et gestion des dates

`yfinance` demande un an de clôtures journalières ajustées. JPM et GS sont cotées au NYSE en dollars américains. Le S&P 500 (`^GSPC`) est exprimé en points.

Le module de données trie les dates, refuse les doublons et signale les cours absents ou invalides. Il ne crée aucune séance et ne remplit pas les trous. Deux séances communes au minimum sont nécessaires.

## Méthodologie financière et limites

On garde les dates où les trois séries ont une valeur valide. Les calculs commencent à la première séance commune de la période choisie.

- **Rendement (%)** = (cours / cours précédent − 1) × 100. Il est indéfini le premier jour et peut couvrir plusieurs séances si une date manque.
- **Base 100** = 100 × cours / premier cours. Les trois courbes partent de 100.
- **Performance cumulée (%)** = base 100 − 100.
- **Écart (points)** = performance cumulée de la banque moins celle du S&P 500.

Dans l’échantillon, JPM termine à 104 et GS à 105 contre 103 pour l’indice. Les écarts sont donc de +1 et +2 points. Ces écarts ne tiennent compte ni des frais ni de la fiscalité. Les dividendes inclus dans les cours ajustés des actions peuvent avantager les banques face à l’indice de prix.

## Tests et intégration continue

Dans l’environnement activé, lancer les contrôles depuis la racine du dépôt.

```bash
ruff check .
ruff format --check .
python -m pytest -q
```

Les tests simulent les réponses de Yahoo Finance et les pannes réseau. Ils vérifient le traitement des données, les calculs et le dashboard sans dépendre de la disponibilité de Yahoo.

Le [workflow CI](.github/workflows/ci.yml) se déclenche sur les pull requests et les push hors de `main`. Il vérifie d’abord le code et son format avec Ruff. Le job de tests exécute ensuite `pytest -q` si les deux contrôles réussissent.

## Versions

Le [workflow de publication](.github/workflows/release.yml) se déclenche sur les push vers `main` ou manuellement. Le [script de versionnage](scripts/next_version.sh) examine les messages de commit depuis le dernier tag stable. Une rupture de compatibilité reconnue entraîne une version majeure, `feat:` une version mineure et `fix:` un correctif. Une modification documentaire seule ne crée pas de version.

Pour vérifier la version de remise, comparer le commit du tag retenu avec celui qui a été testé sur un clone propre.

## Essai LIVE sous Windows

Si la bibliothèque signale une erreur de certificat alors que Windows dispose des autorités nécessaires, exporter les certificats publics de confiance dans l’environnement virtuel et les utiliser pour cette session PowerShell. Conserver la vérification TLS activée.

```powershell
.\.venv\Scripts\python.exe -c "import ssl,pathlib; pathlib.Path('.venv/windows.pem').write_text(''.join(ssl.DER_cert_to_PEM_cert(c) for c in ssl.create_default_context().get_ca_certs(binary_form=True)))"
$env:CURL_CA_BUNDLE = (Resolve-Path .venv/windows.pem).Path
$env:SSL_CERT_FILE = $env:CURL_CA_BUNDLE
.\.venv\Scripts\python.exe -c "from src.data import load_prices; d=load_prices('live'); print(d.shape, len(d.dropna()))"
```
