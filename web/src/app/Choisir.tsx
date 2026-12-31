import { useState } from "react";
import type { Question } from "../api";
import { compter, mesure, pct } from "../textes";

const MAX = 3;

/** La personne vote avant de comparer. Rien n'est envoyé ni enregistré. */
export function Choisir({ questions }: { questions: Question[] }) {
  const [choix, setChoix] = useState<number[]>([]);
  // Ordre alphabétique : l'ordre des patientes ne doit pas souffler la réponse.
  const melangees = [...questions].sort((x, y) => x.court.localeCompare(y.court, "fr"));
  const complet = choix.length === MAX;
  const communs = choix.filter((id) => id <= MAX).length;

  return (
    <section className="choisir" id="choisir" aria-labelledby="titre-choisir">
      <div className="cadre">
        <h2 id="titre-choisir">Et toi, tu choisirais quoi&nbsp;?</h2>
        <p className="intro">Choisis les trois questions que la recherche devrait traiter en premier.</p>
        <fieldset className="jetons">
          <legend className="cache">Trois questions au maximum</legend>
          {melangees.map((q) => {
            const pris = choix.includes(q.id);
            return (
              <label key={q.id}>
                <input
                  type="checkbox"
                  checked={pris}
                  disabled={complet && !pris}
                  onChange={() => setChoix(pris ? choix.filter((x) => x !== q.id) : [...choix, q.id])}
                />
                <span>{q.court}</span>
              </label>
            );
          })}
        </fieldset>
        <div className="choisir-suite" aria-live="polite">
          {complet ? (
            <>
              <h3>
                {communs === 0
                  ? "Aucun de tes choix n'est dans leurs trois premières."
                  : communs === MAX
                    ? "Tu as choisi exactement leurs trois premières."
                    : `${compter(communs, "de tes choix est", "de tes choix sont")} aussi dans leurs trois premières.`}
              </h3>
              <ul className="choisir-bilan">
                {choix.map((id) => {
                  const q = questions.find((x) => x.id === id)!;
                  return (
                    <li key={id}>
                      <a href={`#/question/${id}`}>{q.court}</a>
                      <dl>
                        <div>
                          <dt>Rang pour les patientes</dt>
                          <dd>{id} sur 10</dd>
                        </div>
                        {q.apres && (
                          <div>
                            <dt>Part des articles depuis 2018</dt>
                            <dd>
                              {pct(mesure(q, "apres").part)}
                              {q.verdict === "trop_faible" && <small> mesure fragile</small>}
                            </dd>
                          </div>
                        )}
                        <div>
                          <dt>Études en cours</dt>
                          <dd>{q.etudes_en_cours}</dd>
                        </div>
                      </dl>
                    </li>
                  );
                })}
              </ul>
              <button type="button" className="bouton" onClick={() => setChoix([])}>
                Recommencer
              </button>
            </>
          ) : (
            <p className="note">
              {choix.length ? `Encore ${MAX - choix.length}.` : "Tes choix restent sur ton écran. Rien n'est enregistré."}{" "}
              <a href="#/atelier" className="suite">
                Voter en groupe, avec une association
              </a>
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
