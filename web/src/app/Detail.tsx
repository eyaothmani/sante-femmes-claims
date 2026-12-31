import type { Question, Resultats } from "../api";
import { d, mesure, n, pct, phrase } from "../textes";
import { Annees } from "./Annees";
import { Articles } from "./Articles";
import { EnCours } from "./EnCours";

export function Detail({ question: q, meta }: { question: Question; meta: Resultats["meta"] }) {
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
              <dd>{pct(mesure(q, "avant").part)}</dd>
              <dd className="precision">{n(mesure(q, "avant").articles)} articles</dd>
            </div>
            <div>
              <dt>{meta.periodes.apres.join(" à ")}</dt>
              <dd>{pct(mesure(q, "apres").part)}</dd>
              <dd className="precision">{n(mesure(q, "apres").articles)} articles</dd>
            </div>
            <div>
              <dt>Essais tirés au sort</dt>
              <dd>{n(q.essais_apres!)}</dd>
              <dd className="precision">contre {n(q.essais_avant!)} avant 2017</dd>
            </div>
            <div>
              <dt>Score du modèle</dt>
              <dd>{d(q.score! * 100)}</dd>
              <dd className="precision">sur 100, sur nos exemples</dd>
            </div>
          </dl>
        )}
        {q.controle && (
          <p className="relecture">
            Le modèle a repéré {n(q.controle.apres.reperes)} articles depuis 2018. Une IA les a relus un par un{"\u00a0: "}
            {n(q.controle.apres.justes)} parlent vraiment de former ou d'évaluer des soignants. Avec{" "}
            {n(q.controle.apres.rates)} autres qu'il avait ratés, cela fait <strong>{pct(q.controle.apres.part)} des articles</strong>,
            contre {pct(q.controle.avant.part)} avant 2017. C'est trop peu pour parler d'une hausse.
          </p>
        )}
        {q.intervalle && !q.controle && (
          <p className="note">
            Marge d'erreur{"\u00a0: "}la part a été multipliée par un nombre entre {d(q.intervalle[0])} et{" "}
            {d(q.intervalle[1])}.
          </p>
        )}
      </section>
      {q.annees && !q.controle && <Annees annees={q.annees} />}
      <EnCours numero={q.id} />
      {q.annees && <Articles numero={q.id} />}
    </div>
  );
}
