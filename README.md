# Promesse tenue ?

En 2017, des patientes et des soignants ont choisi les **10 questions les plus importantes** pour la recherche sur l'endométriose. Ce projet mesure ce que la recherche a étudié depuis.

![Le site](docs/images/accueil.jpg)

## Résultats

- **Former les soignants** est la 3e demande des patientes : environ 0,3 % des articles depuis 2018, et aucune étude en cours trouvée.
- **Émotions et fatigue** a triplé : de 1,8 % à 5,9 % des articles.
- **87 pistes de traitement** promises dans des titres d'articles, 19 essayées chez des femmes.

## Comment ça marche

1. 16 369 articles PubMed, de 2008 à 2026.
2. 22 modèles comparés, suivis avec MLflow. Le meilleur : embeddings BGE et SVM, précision moyenne (AP) de 0,74 en validation croisée, corrigée du choix du modèle.
3. Une hausse n'est dite « nette » que si l'intervalle à 95 % et les mots-clés de PubMed la confirment.
4. Un site React, une API FastAPI et DuckDB, et une recherche sémantique : « mon idée répond à quelle question ? »

## Lancer

```bash
pip install -e ".[dev]"
cd web && npm ci && npm run build && cd ..
python src/top10/lancer.py        # http://localhost:8000
```

Ou `docker build -t promesse . && docker run -p 8000:8000 promesse`.

Pour l'outil « Mon idée » : `pip install -e ".[outil]"`, puis `python src/top10/preparer_essais.py`. Le résumé des articles demande une clé Gemini dans `.env` (`GEMINI_API_KEY=`).

## Limites

- Les 254 exemples qui ont servi à entraîner le modèle ont été **classés par une IA**, pas encore vérifiés par un médecin.
- Sur les questions rares, le modèle se trompe souvent : pour « Former les soignants », 22 des 109 articles repérés étaient justes. Tout a été relu.
- Une hausse après 2017 ne prouve pas qu'elle vient de cette liste.
- Ce projet ne donne pas d'avis médical.

Le code a été écrit avec l'aide d'une IA. Détails : [règles de classement](docs/guide_top10.md) et [notebooks](notebooks/). Le premier pilote du projet, sur les affirmations de santé en ligne, est dans `src/claims`.

Eya Othmani, licence [MIT](LICENSE).
