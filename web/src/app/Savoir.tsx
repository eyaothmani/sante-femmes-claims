import type { Regards, Resultats } from "../api";
import { hauteurBarre, n, pct } from "../textes";

/** Ce que les auteurs disent eux-mêmes ne pas savoir. */
export function Savoir({ ignorance, meta }: { ignorance: Regards["ignorance"]; meta: Resultats["meta"] }) {
  const cause = ignorance.sujets.find((s) => s.cle === "cause")!;
  const autres = ignorance.sujets.filter((s) => s !== cause);
  const max = Math.max(...cause.annees.map((a) => a.part));
  const somme = (de: number, a: number) => cause.annees.reduce((t, x) => (x.annee >= de && x.annee <= a ? t + x.articles : t), 0);
  const avant = (100 * somme(...meta.periodes.avant)) / meta.avant;
  const apres = (100 * somme(...meta.periodes.apres)) / meta.apres;

  return (
    <section className="savoir" id="savoir" aria-labelledby="titre-savoir">
      <div className="cadre">
        <h2 id="titre-savoir">«&nbsp;On ne sait pas encore.&nbsp;»</h2>
        <p className="intro">
          {n(cause.articles)} articles l'écrivent au sujet de la cause de la maladie. Chaque année, depuis{" "}
          {cause.annees[0]!.annee}.
        </p>
        <div
          className="promesses-annees savoir-annees"
          role="img"
          aria-label={`Part des articles qui disent que la cause n'est pas connue : ${pct(avant)} de 2008 à 2016, ${pct(apres)} depuis 2018`}
        >
          {cause.annees.map((a, i) => (
            <div key={a.annee} data-apres={a.annee >= 2017}>
              <span style={{ blockSize: hauteurBarre(a.part, max) }} />
              <small>{i % 3 === 0 ? a.annee : ""}</small>
            </div>
          ))}
        </div>
        <p className="savoir-phrase">
          {pct(avant)} des articles avant 2017, {pct(apres)} depuis 2018. Cela ne veut pas dire qu'on en sait moins{"\u00a0: "}
          les chercheurs le disent plus souvent.
        </p>
        <dl className="absentes savoir-autres">
          {autres.map((s) => (
            <div key={s.cle}>
              <dt>{s.nom}</dt>
              <dd>
                {n(s.articles)} <small>articles</small>
              </dd>
            </div>
          ))}
        </dl>
        <p className="note">
          Phrases repérées par des règles de mots dans les résumés. Sur 20 phrases relues au sujet de la cause, 17 étaient
          justes. C'est un minimum, car beaucoup d'articles le disent autrement.
        </p>
      </div>
    </section>
  );
}
