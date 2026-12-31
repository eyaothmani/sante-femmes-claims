import type { Argent as Donnees, Question } from "../api";
import { compter, d, n, pct } from "../textes";

export function Argent({ argent: a, questions }: { argent: Donnees; questions: Question[] }) {
  const max = Math.max(...a.questions.map((x) => x.millions));
  const former = a.questions.find((x) => x.id === 3)!;
  return (
    <section className="demain argent" id="argent" aria-labelledby="titre-argent">
      <div className="cadre">
        <h2 id="titre-argent">Et l'argent&nbsp;?</h2>
        <p className="intro">
          Aux États-Unis, les NIH ont payé {n(a.projets)} projets sur l'endométriose depuis {a.depuis}, pour {n(a.millions)} millions
          de dollars.{former.projets === 0 && " Aucun n'a pour but principal de former les soignants."}
        </p>
        <ol className="demain-liste">
          {a.questions.map((x) => (
            <li key={x.id} data-vide={x.projets === 0}>
              <a href={`#/question/${x.id}`}>
                <span className="demain-nom">
                  {questions.find((q) => q.id === x.id)!.court}
                  <small>{x.projets ? compter(x.projets, "projet", "projets") : "Aucun projet trouvé"}</small>
                </span>
                <span className="demain-barre" aria-hidden="true">
                  <span style={{ inlineSize: `${(100 * x.millions) / max}%` }} />
                </span>
                <strong>
                  {d(x.millions)}
                  <small>
                    <span className="cache"> millions de dollars, </span> {pct(x.part)}
                  </small>
                </strong>
              </a>
            </li>
          ))}
        </ol>
        <p className="note">
          En millions de dollars. Projets dont le titre contient «&nbsp;endometriosis&nbsp;», classés par une IA d'après ce titre.
          Un projet peut compter pour deux questions. Un centre de recherche finance aussi un volet d'éducation, compté avec
          le centre. Les autres pays et les entreprises ne sont pas là.
        </p>
      </div>
    </section>
  );
}
