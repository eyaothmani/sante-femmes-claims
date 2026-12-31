import type { CSSProperties } from "react";
import type { Question } from "../api";
import { n } from "../textes";
import formes from "./formes.json";

const PAR_FEMME = 100;

/** Hasard toujours identique : la foule est la même à chaque visite. */
function hasard(graine: number) {
  const x = Math.sin(graine * 127.1 + 11.7) * 43758.5453;
  return x - Math.floor(x);
}

/** Les points sont rangés pour que les n premiers couvrent toujours toute la forme. */
const point = (forme: number[][], k: number) => forme[(k - 1) % forme.length] as [number, number];

/**
 * L'ouverture. Les silhouettes accourent et forment un cœur qui bat. Puis le défilement leur fait
 * écrire « femme », « امرأة », et les range chacune dans la file de sa question.
 * Tout est en CSS (animation-timeline). Sans ce support,
 * ou si la personne préfère moins de mouvement, le titre et les files s'affichent simplement.
 */
export function Foule({ questions, articles }: { questions: Question[]; articles: number }) {
  const vedette = questions.filter((q) => q.verdict === "progresse").sort((x, y) => y.rapport! - x.rapport!)[0]?.id;
  const plus = Math.max(...questions.map((q) => Math.round((q.apres?.articles ?? 0) / PAR_FEMME)));
  let k = 0;

  return (
    <section className="foule" style={{ "--plus": plus } as CSSProperties}>
      <div className="foule-scene">
        <div className="foule-titre">
          <h1 tabIndex={-1}>
            Dix questions. La&nbsp;recherche a&#8209;t&#8209;elle écouté&nbsp;?
          </h1>
          <p>
            En 2017, des patientes et des soignants ont choisi ce qu'il fallait chercher sur l'endométriose. Nous avons
            classé {n(articles)} articles pour voir la suite.
          </p>
          <div className="actions">
            <a href="#questions" className="pilule">
              Voir les 10 questions
            </a>
            <a href="#/idee" className="suite">
              Tester mon idée de recherche
            </a>
          </div>
        </div>
        <p className="foule-mots">
          Femme. <span lang="ar" dir="rtl">امرأة</span>. Derrière les chiffres, il y a elles.
        </p>
        <div className="foule-files">
          <h2>Où sont allés les articles ?</h2>
          <p className="foule-legende">Une silhouette, c'est {PAR_FEMME} articles parus depuis 2018. Les questions sont dans l'ordre des patientes.</p>
          <ol>
            {questions.map((q, r) => {
              const nb = q.apres ? Math.max(1, Math.round(q.apres.articles / PAR_FEMME)) : 0;
              return (
                <li key={q.id} data-vedette={q.id === vedette} style={{ "--r": r } as CSSProperties}>
                  <a href={`#/question/${q.id}`}>{q.court}</a>
                  <span className="file" aria-hidden="true">
                    {Array.from({ length: nb }, (_, i) => {
                      k += 1;
                      const [cx, cy] = point(formes.coeur, k);
                      const [fx, fy] = point(formes.femme, k);
                      const [ax, ay] = point(formes.arabe, k);
                      const place = {
                        "--i": i, "--k": k,
                        "--cx": cx, "--cy": cy, "--fx": fx, "--fy": fy, "--ax": ax, "--ay": ay,
                        "--ox": hasard(k) * 160 - 80, "--oy": hasard(k + 500) * 120 - 60,
                      };
                      return (
                        <svg key={i} viewBox="0 0 20 30" style={place as CSSProperties}>
                          <circle cx="10" cy="6" r="5" />
                          <path d="M10 12c5 0 7 4 8 17H2c1-13 3-17 8-17z" />
                        </svg>
                      );
                    })}
                  </span>
                  <span className="foule-nombre">
                    {q.apres ? (
                      <>
                        {n(q.apres.articles)} <span className="foule-mot">articles</span>
                      </>
                    ) : (
                      "pas encore mesurée"
                    )}
                  </span>
                </li>
              );
            })}
          </ol>
        </div>
      </div>
    </section>
  );
}
