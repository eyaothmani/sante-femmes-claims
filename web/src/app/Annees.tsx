import type { Question } from "../api";
import { hauteurBarre, n, pct } from "../textes";

export function Annees({ annees }: { annees: NonNullable<Question["annees"]> }) {
  const max = Math.max(...annees.map((a) => a.part));
  return (
    <section aria-labelledby="titre-annees">
      <h2 id="titre-annees">Année par année</h2>
      <p className="intro">
        Part des articles de l'année. En rose foncé, depuis la liste de 2017. Le plus haut{"\u00a0: "}
        {pct(max)}.
      </p>
      <div className="annees" aria-hidden="true">
        {annees.map((a) => (
          <div key={a.annee} data-apres={a.annee >= 2017} title={`${a.annee} : ${pct(a.part)}`}>
            <span style={{ blockSize: hauteurBarre(a.part, max) }} />
            <small>{a.annee % 3 === 1 ? a.annee : ""}</small>
          </div>
        ))}
      </div>
      <details>
        <summary>Voir les chiffres</summary>
        <table>
          <thead>
            <tr>
              <th scope="col">Année</th>
              <th scope="col">Part</th>
              <th scope="col">Articles</th>
            </tr>
          </thead>
          <tbody>
            {annees.map((a) => (
              <tr key={a.annee}>
                <th scope="row">{a.annee}</th>
                <td>{pct(a.part)}</td>
                <td>{n(a.articles)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </section>
  );
}
