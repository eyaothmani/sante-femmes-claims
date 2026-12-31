# Classer un résumé dans les 10 questions

Pour chaque article : **son résultat aide-t-il à répondre à une des 10 questions ?**

1. Lis le titre et la conclusion. Le reste du résumé seulement si tu hésites.
2. Regarde ce que l'étude **a cherché**, pas les mots qui passent. Beaucoup de résumés commencent par « l'endométriose cause infertilité et douleur » : ça ne suffit pas pour cocher 5 ou 10.
3. Une seule réponse dans la plupart des cas. Deux si l'étude répond vraiment aux deux.
4. Sinon, « Aucune ». C'est une vraie réponse, pas un échec.
5. Tu hésites : choisis le plus proche et coche « J'ai un doute ».

## Les cas qui se ressemblent

Ces règles sont des choix du projet, pas ceux de la liste de 2017.

| Hésitation | Règle |
|---|---|
| 1 ou 2 | Une étude de gènes ou de cellules va en 2. En 1 seulement si elle teste un traitement qui vise à faire disparaître la maladie, même chez l'animal. |
| 1 ou 8 | Traitement nouveau, encore en laboratoire : 1. Traitement déjà donné à des patientes, avec ses résultats : 8. |
| 3 ou 6 | On forme ou on évalue des soignants : 3. On mesure le retard ou le parcours des patientes : 6. |
| 4 ou 6 | Test sans opération (sang, salive, échographie, IRM) : 4. Tout le reste du diagnostic : 6. |
| 7 ou 10 | Moral ou fatigue : 7. Douleur : 10. Les deux mesurés comme but de l'étude : 7 et 10. |
| 8 ou 9 | Résultat d'une opération : 8. Empêcher que la maladie revienne ou avance : 9. |
| 8 ou 10 | Le médicament calme les symptômes : 10. Il vise les lésions : 8. |

En général « Aucune » : un cas isolé et rare, le lien avec un cancer, une technique chirurgicale sans résultat pour la patiente.

## Qui a classé quoi

- `ia.csv` : les 200, classés par une IA (Claude) à partir du titre et de la conclusion, plus de texte pour les 25 premiers. 57 sont marqués « doute ».
- `ia_complement.csv` : 54 articles de plus, choisis par mots du titre pour les questions 3, 6 et 9, trop rares au départ. Classés par la même IA, sur le titre et la fin du résumé. Ils servent à apprendre, jamais à estimer des pourcentages.
- `eya_verification.csv` : 40 articles tirés parmi les 100 du hasard, contrôlés par une personne qui **voit** la réponse de l'IA. Voir la réponse pousse à dire oui : ce contrôle trouve les erreurs nettes, il ne prouve pas que tout est juste.
- Les réponses de l'IA ne sont jamais présentées comme celles d'une personne.

## L'échantillon

200 articles de 2008 à 2026 : 100 tirés au hasard, 100 choisis par mots-clés (10 par question) pour que les questions rares soient présentes. L'outil ne montre pas lequel est lequel. Seuls les 100 du hasard servent à estimer des pourcentages.
