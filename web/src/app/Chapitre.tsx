import type { CSSProperties } from "react";
import type { Question } from "../api";
import { d, hauteurBarre, pct } from "../textes";

/**
 * Le seul moment sombre de la page. La scène reste fixe et le défilement fait passer les années.
 * Tout est en CSS (animation-timeline). Sans ce support, ou si la personne préfère moins de
 * mouvement, la scène s'affiche entière et immobile.
 */
export function Chapitre({ question: q }: { question: Question }) {
  const annees = q.annees!;
  const max = Math.max(...annees.map((a) => a.part));
  return (
    <section className="chapitre" aria-labelledby="titre-chapitre">
      <div className="scene">
        <h2 id="titre-chapitre">
          {q.court}. <span>{d(q.rapport!)}&nbsp;fois plus de place.</span>
        </h2>
        <div className="scene-barres" aria-hidden="true">
          {annees.map((a, i) => (
            <div key={a.annee} data-apres={a.annee >= 2017} style={{ "--i": i } as CSSProperties}>
              <span style={{ blockSize: hauteurBarre(a.part, max) }} />
              <small>{a.annee === annees[0]!.annee || a.annee === 2017 || i === annees.length - 1 ? a.annee : ""}</small>
            </div>
          ))}
        </div>
        <div className="scene-faits">
          <p>
            <strong>{pct(q.avant!.part)}</strong> des articles avant 2017
          </p>
          <p>
            <strong>{pct(q.apres!.part)}</strong> depuis 2018
          </p>
          <a href={`#/question/${q.id}`} className="suite">
            Voir les articles
          </a>
        </div>
      </div>
    </section>
  );
}
