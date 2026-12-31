import { useState } from "react";
import type { Question, Regards } from "../api";
import { compter, n, pct } from "../textes";

const Femme = () => (
  <svg viewBox="0 0 20 30">
    <circle cx="10" cy="6" r="5" />
    <path d="M10 12c5 0 7 4 8 17H2c1-13 3-17 8-17z" />
  </svg>
);
const Souris = () => (
  <svg viewBox="0 0 30 30" data-souris="true">
    <circle cx="9" cy="13" r="4.5" />
    <path d="M3 24c0-7 5-11 12-11 6 0 11 5 13 10-1 2-3 2-5 2H4c-1 0-1-1-1-1z" />
    <path d="M4 24c-4 0-3-6 0-6" className="queue" />
  </svg>
);

/** Des comptages simples : l'animal, la participation, les absentes, la lecture, les pays. */
export function Elles({ regards: r, questions }: { regards: Regards; questions: Question[] }) {
  const nom = (id: number) => questions.find((q) => q.id === id)!.court;
  const lignes = [1, 2, 10, 7].map((id) => r.animaux.find((a) => a.id === id)!).filter((a) => a.articles >= 100);
  const moinsLibre = r.gratuits.reduce((x, y) => (y.part < x.part ? y : x));
  const guerir = r.animaux.find((a) => a.id === 1)!;

  return (
    <section className="elles" id="elles" aria-labelledby="titre-elles">
      <div className="cadre">
        <h2 id="titre-elles">Et elles, dans tout ça&nbsp;?</h2>
        <p className="intro">Les pourcentages disent de quoi on parle. Pas avec qui, ni de qui.</p>

        <div className="elles-bloc">
          <div>
            <h3>Femme ou souris&nbsp;?</h3>
            <p>
              Pour «&nbsp;{nom(1)}&nbsp;», {pct(guerir.part)} des articles passent par l'animal. Pour «&nbsp;{nom(7)}&nbsp;»,
              presque aucun. Un article sur la guérison n'est pas encore un traitement pour elle.
            </p>
            <p className="note">
              Mot-clé «&nbsp;animal&nbsp;» posé par PubMed, depuis 2018. Une partie de ces articles étudie aussi des
              cellules ou des données humaines. {pct(guerir.seuls)} ne concernent que l'animal.
            </p>
          </div>
          <ul className="souris">
            {lignes.map((a) => (
              <li key={a.id}>
                <span>{nom(a.id)}</span>
                <span className="souris-rang" aria-hidden="true">
                  {Array.from({ length: 10 }, (_, i) => (i < Math.round(a.part / 10) ? <Souris key={i} /> : <Femme key={i} />))}
                </span>
                <strong>{pct(a.part)}</strong>
              </li>
            ))}
          </ul>
        </div>

        <div className="elles-bloc">
          <div>
            <h3>Avec elles, ou sur elles&nbsp;?</h3>
            <p>
              Sur {n(r.recents)} résumés depuis 2018, nous en avons trouvé {n(r.participation.length)} qui disent que des
              patientes ont aidé à construire le travail.
            </p>
            <p className="note">
              C'est un minimum. Beaucoup d'équipes ne l'écrivent que dans l'article entier, ou pas du tout.
            </p>
          </div>
          <div>
            <p className="elles-grand">{n(r.participation.length)}</p>
            <details>
              <summary>Lire ces {n(r.participation.length)} titres</summary>
              <ul className="elles-titres" lang="en">
                {r.participation.map((a) => (
                  <li key={a.pmid}>
                    <a href={`https://pubmed.ncbi.nlm.nih.gov/${a.pmid}/`} target="_blank" rel="noreferrer">
                      {a.titre}
                    </a>
                  </li>
                ))}
              </ul>
            </details>
          </div>
        </div>

        <div className="elles-bloc">
          <div>
            <h3>Les absentes.</h3>
            <p>Combien d'articles portent leur nom dans le titre, depuis 2018&nbsp;?</p>
            <p className="note">Un article peut parler d'elles sans les nommer dans son titre.</p>
          </div>
          <dl className="absentes">
            {r.absentes.map((a) => (
              <div key={a.cle}>
                <dt>{a.nom}</dt>
                <dd>
                  {n(a.articles)} <small>sur {n(r.recents)}</small>
                </dd>
              </div>
            ))}
          </dl>
        </div>

        <div className="elles-bloc">
          <div>
            <h3>Peut-elle lire la réponse&nbsp;?</h3>
            <p>
              Depuis 2018, {pct(r.gratuits_total)} des articles peuvent être lus sans payer. Pour «&nbsp;
              {nom(moinsLibre.id)}&nbsp;», {pct(moinsLibre.part)}.
            </p>
            <p className="note">D'après PubMed. Un article récent peut devenir gratuit plus tard. Presque tous sont en anglais.</p>
          </div>
          <dl className="libres">
            {r.gratuits.map((a) => (
              <div key={a.id}>
                <dt>{nom(a.id)}</dt>
                <dd>
                  <span aria-hidden="true">
                    <span style={{ inlineSize: `${a.part}%` }} />
                  </span>
                  {pct(a.part)}
                </dd>
              </div>
            ))}
          </dl>
        </div>

        <ParPays regards={r} questions={questions} />
      </div>
    </section>
  );
}

function ParPays({ regards: r, questions }: { regards: Regards; questions: Question[] }) {
  const noms = r.pays.map((p) => p.nom).sort((x, y) => x.localeCompare(y, "fr"));
  const [choisi, setChoisi] = useState("Tunisie");
  const p = r.pays.find((x) => x.nom === choisi) ?? r.pays[0]!;
  const vides = questions.filter((q) => q.apres && !p.questions[q.id]).map((q) => q.court);

  return (
    <div className="elles-bloc">
      <div>
        <h3>Et dans ton pays&nbsp;?</h3>
        <label className="choix-pays">
          <span>Pays des équipes</span>
          <select value={p.nom} onChange={(e) => setChoisi(e.target.value)}>
            {noms.map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
        <p className="note">
          D'après l'adresse des auteurs dans PubMed, de 2008 à 2026. Avant 2014, souvent seule celle du premier auteur est
          donnée. Les revues absentes de PubMed ne sont pas comptées.
        </p>
      </div>
      <div className="pays" aria-live="polite">
        <p className="elles-grand">{n(p.articles)}</p>
        <p>
          {p.articles === 0
            ? "Aucun article trouvé avec cette méthode."
            : `${p.articles === 1 ? "article" : "articles"}, dont ${compter(p.cas_isoles, "cas isolé", "cas isolés")} et ${compter(p.essais, "essai tiré au sort", "essais tirés au sort")}.`}
        </p>
        {p.articles > 0 && vides.length > 0 && (
          <p>
            <strong>Rien trouvé sur{"\u00a0:"}</strong> {vides.join(", ")}.
          </p>
        )}
      </div>
    </div>
  );
}
