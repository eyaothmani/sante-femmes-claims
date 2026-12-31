import type { Question, Resultats } from "../api";
import { mesure, pct, VERDICTS } from "../textes";

export function Liste({ questions, meta }: { questions: Question[]; meta: Resultats["meta"] }) {
  return (
    <section className="liste" id="questions" aria-labelledby="titre-liste">
      <div className="cadre">
        <h2 id="titre-liste">Les 10 questions, avant et après.</h2>
        <p className="intro">
          La part des articles qui parlent de chaque question, de {meta.periodes.avant.join(" à ")} puis de{" "}
          {meta.periodes.apres.join(" à ")}.
        </p>
        <ul className="groupe">
          {questions.map((q) => (
            <li key={q.id}>
              <a href={`#/question/${q.id}`}>
                <span className="rang">{q.id}</span>
                <span className="nom">
                  {q.court}
                  <small data-verdict={q.verdict}>{VERDICTS[q.verdict]}</small>
                </span>
                {q.avant && q.apres && (
                  <span className="valeurs">
                    <span className="cache">avant </span>
                    <span>{pct(mesure(q, "avant").part)}</span>
                    <span className="cache">, après </span>
                    <strong>{pct(mesure(q, "apres").part)}</strong>
                  </span>
                )}
                <svg className="chevron" viewBox="0 0 8 14" aria-hidden="true">
                  <path d="M1 1l6 6-6 6" />
                </svg>
              </a>
            </li>
          ))}
        </ul>
        <p className="note">Un article peut parler de deux questions, ou d'aucune.</p>
      </div>
    </section>
  );
}
