import type { Resultats } from "../api";
import { compter, d, n } from "../textes";

export function Methode({ meta, retires }: { meta: Resultats["meta"]; retires: number }) {
  return (
    <section className="methode" id="methode" aria-labelledby="titre-methode">
      <div className="cadre">
        <h2 id="titre-methode">Ce que ces chiffres disent. Et ce qu'ils ne disent pas.</h2>
        <div className="colonnes">
          <div>
            <h3>Une liste officielle</h3>
            <p>
              Elle vient d'une <a href={meta.source}>enquête menée au Royaume-Uni et en Irlande</a>, publiée dans{" "}
              <a href={meta.publication}>The Lancet</a>. Les questions sont reformulées ici en français.
            </p>
          </div>
          <div>
            <h3>Un modèle qui lit</h3>
            <p>
              Nous avons comparé {meta.candidats} modèles sur les mêmes {compter(meta.exemples, "exemple", "exemples")}. Le
              meilleur a classé le reste. Son score est de {d(meta.score_moyen * 100)} sur 100.
            </p>
          </div>
          <div>
            <h3>Un second contrôle</h3>
            <p>
              Une hausse est dite nette seulement si les mots-clés posés par PubMed, sans lien avec notre modèle, la
              montrent aussi.
            </p>
          </div>
        </div>
        <div className="limites">
          <h3>Les limites</h3>
          <ul>
            <li>
              <strong>Les {n(meta.exemples)} exemples ont été classés par une IA</strong>, pas encore vérifiés par un
              médecin. Le score dit que le modèle imite bien ces réponses, pas qu'elles sont justes.
            </li>
            <li>Une hausse après 2017 ne prouve pas qu'elle vient de cette liste.</li>
            <li>Beaucoup d'articles sur une question ne veut pas dire qu'on y a répondu.</li>
            <li>
              Le score est mesuré sur des exemples choisis. Dans la vraie liste, le modèle se trompe plus souvent sur les questions
              rares. Pour «&nbsp;Former les soignants&nbsp;», nous avons donc tout relu.
            </li>
            <li>Le modèle lit les titres et les résumés, pas les articles entiers.</li>
            {retires > 0 && (
              <li>
                {compter(retires, "article a été retiré", "articles ont été retirés")} par leur revue après publication. Ils
                restent comptés, avec une mention dans la liste.
              </li>
            )}
            <li>Les études en cours et la participation des patientes ont aussi été lues par une IA, pas par un médecin.</li>
          </ul>
        </div>
      </div>
    </section>
  );
}
