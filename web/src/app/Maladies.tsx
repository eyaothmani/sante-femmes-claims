import type { Comparaison } from "../api";
import { d, n, pct } from "../textes";

export function Maladies({ comparaison: c }: { comparaison: Comparaison }) {
  return (
    <section className="maladies" id="autres" aria-labelledby="titre-maladies">
      <div className="cadre">
        <h2 id="titre-maladies">Et les autres&nbsp;?</h2>
        <p className="intro">Les mêmes comptages pour sept sujets de santé des femmes, depuis {c.depuis}.</p>
        <div className="defile" tabIndex={0} role="region" aria-label="Tableau des sept sujets">
          <table>
            <thead>
              <tr>
                <th scope="col">Sujet</th>
                <th scope="col">Articles</th>
                <th scope="col">Essais tirés au sort, pour 100 articles</th>
                <th scope="col">Passent par l'animal</th>
                <th scope="col">Études en cours</th>
                <th scope="col">Articles avec une équipe en Tunisie</th>
              </tr>
            </thead>
            <tbody>
              {c.maladies.map((m) => (
                <tr key={m.nom} data-actif={m.nom === "Endométriose"}>
                  <th scope="row">{m.nom}</th>
                  <td>{n(m.articles)}</td>
                  <td>{d((100 * m.essais) / m.articles)}</td>
                  <td>{pct(m.animal)}</td>
                  <td>{n(m.etudes)}</td>
                  <td>{n(m.tunisie)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          Recherche simple sur le mot du titre, sans notre modèle. Le total de l'endométriose est donc un peu différent du
          reste du site. Ces sujets ne touchent pas le même nombre de femmes, alors ce tableau ne dit pas lequel est le plus
          oublié.
        </p>
      </div>
    </section>
  );
}
