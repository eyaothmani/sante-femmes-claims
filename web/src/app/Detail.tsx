import type { Question, Resultats } from "../api";
import { d, n, pct, phrase } from "../textes";
import { Annees } from "./Annees";
import { Articles } from "./Articles";
import { EnCours } from "./EnCours";
import { Lettre } from "./Lettre";

export function Detail({ question: q, resultats }: { question: Question; resultats: Resultats }) {
  const { meta } = resultats;
  return (
    <div className="cadre detail">
      <a href="#questions" className="retour">
        <svg className="chevron" viewBox="0 0 8 14" aria-hidden="true">
          <path d="M7 1L1 7l6 6" />
        </svg>
        Les 10 questions
      </a>
      <header>
        <h1 tabIndex={-1}>{q.court}</h1>
        <p className="aide">{q.aide}</p>
      </header>
      <section className="bilan" aria-label="Résultat">
        <h2>{phrase(q)}</h2>
        {q.avant && q.apres && (
          <dl>
            <div>
              <dt>{meta.periodes.avant.join(" à ")}</dt>
              <dd>{pct(q.avant.part)}</dd>
              <dd className="precision">{n(q.avant.articles)} articles</dd>
            </div>
            <div>
              <dt>{meta.periodes.apres.join(" à ")}</dt>
              <dd>{pct(q.apres.part)}</dd>
              <dd className="precision">{n(q.apres.articles)} articles</dd>
            </div>
            <div>
              <dt>Essais tirés au sort</dt>
              <dd>{n(q.essais_apres!)}</dd>
              <dd className="precision">contre {n(q.essais_avant!)} avant 2017</dd>
            </div>
            <div>
              <dt>Fiabilité du modèle</dt>
              <dd>{d(q.score! * 100)}</dd>
              <dd className="precision">sur 100</dd>
            </div>
          </dl>
        )}
        {q.intervalle && (
          <p className="note">
            Marge d'erreur{"\u00a0: "}la part a été multipliée par un nombre entre {d(q.intervalle[0])} et{" "}
            {d(q.intervalle[1])}.
          </p>
        )}
      </section>
      {q.annees && <Annees annees={q.annees} />}
      <EnCours numero={q.id} />
      <Lettre question={q} resultats={resultats} />
      {q.annees && <Articles numero={q.id} />}
    </div>
  );
}
