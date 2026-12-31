import type { Question, Resultats } from "../api";
import { n } from "../textes";

export function Demain({ questions, etudes }: { questions: Question[]; etudes: Resultats["etudes"] }) {
  const max = Math.max(1, ...questions.map((q) => q.etudes_en_cours));
  // La première question oubliée, dans l'ordre des patientes. « Guérir » dépend trop d'une règle de classement.
  const oubliee = questions.find((q) => q.id > 1 && q.etudes_en_cours === 0);
  return (
    <section className="demain" id="demain" aria-labelledby="titre-demain">
      <div className="cadre">
        <h2 id="titre-demain">
          {oubliee ? `Et demain ? Rien trouvé pour « ${oubliee.court} ».` : "Et demain ?"}
        </h2>
        <p className="intro">
          {n(etudes.total)} études sont en cours dans le registre ClinicalTrials.gov. Voici à quelles questions elles
          cherchent à répondre.
        </p>
        <ol className="demain-liste">
          {questions.map((q) => (
            <li key={q.id} data-vide={q.etudes_en_cours === 0}>
              <a href={`#/question/${q.id}`}>
                <span className="demain-nom">{q.court}</span>
                <span className="demain-barre" aria-hidden="true">
                  <span style={{ inlineSize: `${(100 * q.etudes_en_cours) / max}%` }} />
                </span>
                <strong>
                  {n(q.etudes_en_cours)}
                  <span className="cache"> études en cours</span>
                </strong>
              </a>
            </li>
          ))}
        </ol>
        <p className="note">
          Classées par une IA d'après leur titre et leur objectif. Un médicament qui calme la douleur est compté dans
          «&nbsp;Douleur&nbsp;», pas dans «&nbsp;Guérir&nbsp;». {n(etudes.sans_question)} études ne répondent à aucune des
          10 questions.
          {etudes.a_lire > 0 && ` ${n(etudes.a_lire)} études plus récentes ne sont pas encore classées.`} Une formation peut
          exister sans être inscrite dans ce registre.
        </p>
      </div>
    </section>
  );
}
