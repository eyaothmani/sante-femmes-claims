# Guide d'annotation

## Avant d'annoter

Une affirmation porte **une seule idée**. « Le SOPK donne de l'acné et empêche la grossesse » devient deux lignes.

Les affirmations marquées `ia` viennent d'un résumé automatique de la page. Il faut ouvrir la source, vérifier que la phrase dit bien la même chose, avec le même degré de certitude, puis passer `checked_against_source` à `True`. Sans cela, `claims validate` refuse l'annotation.

Garder les conditions et les listes de la phrase d'origine : couper « X, Y et parfois Z » en « Z » change le sens.

## Les propositions de l'IA

`data/annotations/ia.csv` contient des propositions. Elles ne comptent ni dans l'accord ni dans l'étiquette finale. Chaque annotatrice remplit d'abord son fichier **sans les ouvrir**, sinon elle risque de les recopier. Ensuite, on compare.

## Les quatre étiquettes

| Étiquette | Quand l'utiliser |
|---|---|
| `correcte` | Une référence dit la même chose, avec la même certitude |
| `incorrecte` | Une référence dit le contraire |
| `trompeuse` | Il y a du vrai, mais il manque une condition importante, ou la certitude est exagérée |
| `non_verifiable` | Aucune référence de la liste ne permet de trancher |

En cas de doute entre `incorrecte` et `non_verifiable` : si la référence n'en parle pas, c'est `non_verifiable`. L'absence de preuve ne rend pas une phrase fausse.

## La preuve

Pour toute étiquette sauf `non_verifiable`, il faut `reference_id` et `reference_location` (page, section ou numéro de recommandation).

Si deux références se contredisent, la plus récente des guides internationaux passe avant : R01 pour l'endométriose, R03 pour le SOPK.

## Les vieux articles

On juge par rapport aux références d'aujourd'hui, car c'est aujourd'hui que quelqu'un lit la page. Si la phrase était juste à sa publication, on l'écrit dans `comment`.

## Deux personnes, sans se consulter

1. Chaque annotatrice travaille seule, sans voir les réponses de l'autre.
2. `claims agreement` calcule l'accord et le kappa de Cohen.
3. Si le kappa est sous 0,6, on clarifie ce guide avant de continuer.
4. Une médecin ou une sage-femme tranche les désaccords, avec `arbitre` dans la colonne `annotator`. Elle relit aussi un échantillon des accords.

Tant que l'étape 4 n'est pas faite, les étiquettes sont provisoires et ne doivent pas être présentées comme un avis médical.
