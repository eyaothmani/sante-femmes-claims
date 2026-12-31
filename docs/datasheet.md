# Fiche du dataset

**Version** : 0.1, pilote. Aucune étiquette validée pour le moment.

## Pourquoi

Mesurer si ce que le public lit et regarde sur l'endométriose et le SOPK correspond aux guides médicaux, selon la langue et le type de source.

## Contenu

- `sources.csv` : 31 sources, dont 9 références médicales, 1 étude pour contrôler un chiffre cité (`R11`), 1 article de méthode, 10 vidéos et 10 articles.
- `claims.csv` : affirmations reformulées en français, avec leur emplacement dans la source. Pour le moment, elles viennent de 9 articles.
- `annotations/` : les jugements, un fichier par personne.

## Comment les sources ont été choisies

À la main, parmi les premiers résultats de recherche, pour couvrir plusieurs langues et plusieurs types d'éditeurs. **Ce n'est pas un échantillon aléatoire** : les pourcentages du pilote décrivent ces sources, pas Internet.

Pour la version complète, il faudra fixer les mots-clés, la date et le nombre de résultats avant de regarder le contenu.

## Limites connues

- Les affirmations extraites par IA peuvent s'écarter du texte d'origine et doivent être relues.
- Toutes les affirmations sauf celles de `A09` (page protégée contre les robots) ont été comparées au texte de la page par l'IA, pas encore par une personne.
- Reformuler en français peut effacer une nuance de l'arabe, de la derja ou de l'anglais.
- La langue des vidéos en derja vient du titre et de la chaîne ; elle reste à confirmer à l'écoute.
- Les références sont surtout européennes et internationales.
- Le SOPK (PCOS) a changé de nom en anglais en 2026 (PMOS). Une source plus ancienne qui utilise l'ancien nom n'est pas fausse pour cela.

## Droits et vie privée

- On publie les liens, les reformulations et les étiquettes. Jamais les vidéos, les transcriptions ou les articles entiers.
- On ne collecte aucun commentaire : des femmes y parlent de leur santé.
- Les résultats sont donnés par groupe, jamais par médecin ou par créatrice.

## Usage interdit

Ce dataset ne sert pas à diagnostiquer, ni à choisir un traitement.
