# Contrat des séries

prices.csv est un échantillon synthétique hors ligne. Une ligne par séance américaine, dates ISO AAAA-MM-JJ croissantes et uniques, sans heure. Aucune ligne ajoutée le week-end.

| Champ | Valeur |
| --- | --- |
| Date | Date locale de séance, index pandas |
| ^GSPC | Niveau de clôture du S&P 500 en points |
| JPM, GS | Clôtures ajustées en USD |

Les nombres sont strictement positifs. Une cellule vide représente une observation absente (NaN). Le 6 janvier 2025 manque pour JPM. Ne pas interpoler. Après intersection il reste les 2, 3, 7 et 8 janvier. Les trois bases commencent à 100 et finissent respectivement à 103, 104 et 105.
