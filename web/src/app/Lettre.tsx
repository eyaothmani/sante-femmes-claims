import { useState } from "react";
import type { Question, Resultats } from "../api";
import { DESTINATAIRES, type Destinataire, ecrireLettre } from "../lettre";
import { Bouton } from "../ui";

export function Lettre({ question, resultats }: { question: Question; resultats: Resultats }) {
  const [destinataire, setDestinataire] = useState<Destinataire>("ministere");
  const [association, setAssociation] = useState("");
  const [pays, setPays] = useState("");
  // Une correction faite à la main n'est effacée que si la personne le demande.
  const [corrigee, setCorrigee] = useState<string | null>(null);
  const [etat, setEtat] = useState("");
  const modele = ecrireLettre({ question, resultats, destinataire, association, pays });
  const texte = corrigee ?? modele;
  const noms = (resultats.regards?.pays ?? []).map((p) => p.nom).sort((x, y) => x.localeCompare(y, "fr"));

  async function copier() {
    try {
      await navigator.clipboard.writeText(texte);
      setEtat("Lettre copiée.");
    } catch {
      setEtat("La copie n'a pas marché. Sélectionne le texte et copie-le.");
    }
  }

  return (
    <section className="lettre" aria-labelledby="titre-lettre">
      <h2 id="titre-lettre">Demander une réponse.</h2>
      <p className="intro">
        Une lettre prête pour une association, avec les chiffres de cette page. Relis-la et change ce que tu veux. Rien
        n'est enregistré.
      </p>
      <div className="lettre-choix">
        <label>
          <span>À qui</span>
          <select value={destinataire} disabled={corrigee !== null} onChange={(e) => setDestinataire(e.target.value as Destinataire)}>
            {Object.entries(DESTINATAIRES).map(([cle, [nom]]) => (
              <option key={cle} value={cle}>
                {nom}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Nom de l'association</span>
          <input value={association} maxLength={120} disabled={corrigee !== null} onChange={(e) => setAssociation(e.target.value)} />
        </label>
        <label>
          <span>Ajouter un pays</span>
          <select value={pays} disabled={corrigee !== null} onChange={(e) => setPays(e.target.value)}>
            <option value="">Aucun</option>
            {noms.map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
      </div>
      <label className="lettre-texte">
        <span>La lettre</span>
        <textarea
          rows={22}
          value={texte}
          onChange={(e) => {
            setCorrigee(e.target.value);
            setEtat("");
          }}
        />
      </label>
      <div className="lettre-actions">
        <button type="button" className="pilule" onClick={() => void copier()}>
          Copier la lettre
        </button>
        {corrigee !== null && <Bouton onClick={() => setCorrigee(null)}>Revenir au modèle</Bouton>}
        <span role="status">{etat}</span>
      </div>
    </section>
  );
}
