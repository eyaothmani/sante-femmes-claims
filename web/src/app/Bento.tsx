import type { Question, Resultats } from "../api";
import { n, pct } from "../textes";

export function Bento({ questions, meta }: { questions: Question[]; meta: Resultats["meta"] }) {
  const mesurees = questions.filter((q) => q.apres);
  const premiere = mesurees.reduce((x, y) => (y.apres!.part > x.apres!.part ? y : x));
  const essais = [...mesurees].sort((x, y) => y.essais_apres! - x.essais_apres!);
  const maxEssais = essais[0]!.essais_apres!;
  const enHausse = questions.filter((q) => q.verdict === "progresse").length;
  const enBaisse = questions.filter((q) => q.verdict === "recule").map((q) => q.court);
  const pleins = Math.round(premiere.apres!.part);

  return (
    <section className="bento" aria-labelledby="titre-bento">
      <div className="cadre">
        <h2 id="titre-bento">L'essentiel.</h2>
        <div className="grille">
          <article className="carte large">
            <div>
              <p className="grand">{pct(premiere.apres!.part)}</p>
              <h3>{premiere.court}, toujours en tête.</h3>
              <p>C'est la question la plus étudiée depuis 2018, et de loin.</p>
            </div>
            <div className="points" role="img" aria-label={`${pleins} silhouettes sur 100`}>
              {Array.from({ length: 100 }, (_, i) => (
                <svg key={i} viewBox="0 0 20 30" data-plein={i < pleins}>
                  <circle cx="10" cy="6" r="5" />
                  <path d="M10 12c5 0 7 4 8 17H2c1-13 3-17 8-17z" />
                </svg>
              ))}
            </div>
          </article>
          <article className="carte">
            <p className="grand">{enHausse} sur 10</p>
            <h3>En nette hausse.</h3>
            <p>
              {enBaisse.length
                ? `En baisse\u00a0: ${enBaisse.join(" et ")}. Les autres ont peu bougé, ou restent à confirmer.`
                : "Les autres ont peu bougé, ou restent à confirmer."}
            </p>
          </article>
          <article className="carte">
            <p className="grand">{n(meta.articles)}</p>
            <h3>Articles classés.</h3>
            <p>Tous ceux de PubMed, de 2008 à 2026, avec l'endométriose dans le titre et un résumé.</p>
          </article>
          <article className="carte large">
            <div>
              <h3>Où sont les essais ?</h3>
              <p>Un essai tiré au sort est la preuve la plus solide. Voici combien il y en a depuis 2018.</p>
            </div>
            <dl className="essais">
              {essais.map((q) => (
                <div key={q.id}>
                  <dt>{q.court}</dt>
                  <dd>
                    <span style={{ inlineSize: `${(100 * q.essais_apres!) / maxEssais}%` }} aria-hidden="true" />
                    {n(q.essais_apres!)}
                  </dd>
                </div>
              ))}
            </dl>
          </article>
        </div>
      </div>
    </section>
  );
}
