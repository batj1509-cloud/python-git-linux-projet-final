# MarketPulse — module de données

Comment JPMorgan Chase et Goldman Sachs évoluent-elles face au S&P 500 sur un an ?

[Cahier des charges de MarketPulse](docs/PROJECT_SCOPE.md)

## Essai sous PowerShell avec Python 3.12

Depuis le dossier du dépôt, après création de l’environnement avec `py -3.12 -m venv .venv` sur une nouvelle machine :

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -c "from src.data import load_prices; print(load_prices())"
```

## Sources, places de cotation et gestion des dates

- `load_prices("sample")` lit data/fixtures/prices.csv hors ligne. Les cinq séances sont fictives. Le 6 janvier, JPM manque volontairement. Il reste quatre séances communes.
- `load_prices("live")` demande à Yahoo Finance via yfinance un an de clôtures quotidiennes ajustées en une requête. JPM et GS sont cotées au NYSE en USD. ^GSPC représente le S&P 500 en points. L’indice de prix exclut les dividendes réinvestis, ce qui limite la comparaison avec les actions ajustées.
- La fonction renvoie un DataFrame pandas avec un DatetimeIndex Date croissant et unique, sans fuseau, et trois colonnes numériques ^GSPC, JPM, GS. Afficher `df.attrs["source"]` avant tout calcul. Une panne LIVE déclenche DataError sans substitution.
- Aucun ajout de week-end ou jour férié. Les prix non valides restent manquants et sont signalés dans les journaux. Signaler les trous à l’écran puis utiliser `commun = df.dropna()` avant les rendements et la base 100. Deux séances communes au minimum sont nécessaires. Un écart entre deux séances retenues peut couvrir plusieurs jours.
- Les tests remplacent Yahoo par un double local. Ils ne valident pas la disponibilité du service réel.

## Méthodologie financière et limites

On garde les dates où les trois séries ont une valeur valide. Les calculs commencent à la première séance commune de la période choisie.

- **Rendement (%)** = (cours / cours précédent − 1) × 100. Il est indéfini le premier jour et peut couvrir plusieurs séances si une date manque.
- **Base 100** = 100 × cours / premier cours. Les trois courbes partent de 100.
- **Performance cumulée (%)** = base 100 − 100.
- **Écart (points)** = performance cumulée de la banque moins celle du S&P 500.

Dans l’échantillon, JPM termine à 104 et GS à 105 contre 103 pour l’indice. Les écarts sont donc de +1 et +2 points. Ces écarts ne tiennent compte ni des frais ni de la fiscalité. Les dividendes inclus dans les cours ajustés des actions peuvent avantager les banques face à l’indice de prix.

## Vérification Linux sur clone propre

Avec Python 3.12 depuis la racine du clone :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ruff check .
ruff format --check .
pytest -q
python -c 'from src.data import load_prices; print(load_prices().dropna())'
```

La première installation requiert Internet. Ensuite le module de données fonctionne sans clé et sans connexion en mode échantillon. Les trois performances cumulées attendues sur cet exemple sont de 3 %, 4 % et 5 % respectivement pour l’indice, JPM et GS. Ces chiffres servent uniquement à vérifier les calculs.

## Avant la remise

- [x] Intégrer la méthodologie et les limites des calculs de Daphné.
- [ ] Vérifier les commandes de démarrage et le pipeline de Yanis.
- [ ] Refaire les contrôles sur un clone de main et démarrer le dashboard en mode échantillon.
- [ ] Vérifier le tag de remise après validation de la CI.

## Essai LIVE sous Windows

Si la bibliothèque signale une erreur de certificat alors que Windows dispose des autorités nécessaires, exporter les certificats publics de confiance dans l’environnement virtuel et les utiliser pour cette session PowerShell. Conserver la vérification TLS activée.

```powershell
.\.venv\Scripts\python.exe -c "import ssl,pathlib; pathlib.Path('.venv/windows.pem').write_text(''.join(ssl.DER_cert_to_PEM_cert(c) for c in ssl.create_default_context().get_ca_certs(binary_form=True)))"
$env:CURL_CA_BUNDLE = (Resolve-Path .venv/windows.pem).Path
$env:SSL_CERT_FILE = $env:CURL_CA_BUNDLE
.\.venv\Scripts\python.exe -c "from src.data import load_prices; d=load_prices('live'); print(d.shape, len(d.dropna()))"
```
