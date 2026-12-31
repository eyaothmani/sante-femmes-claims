import type { ButtonHTMLAttributes, ReactNode } from "react";

/** Briques d'affichage : elles reçoivent des données, elles n'en cherchent pas. */

export function Bouton(props: ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type="button" className="bouton" {...props} />;
}

export function Message({ titre, texte, action }: { titre: string; texte: string; action?: ReactNode }) {
  return (
    <div className="message" role="status">
      <strong>{titre}</strong>
      <p>{texte}</p>
      {action}
    </div>
  );
}

export function Squelette({ lignes, hauteur }: { lignes: number; hauteur: string }) {
  return (
    <div className="squelette" role="status" aria-label="Chargement">
      {Array.from({ length: lignes }, (_, i) => (
        <span key={i} style={{ blockSize: hauteur }} />
      ))}
    </div>
  );
}

/** Contrôle segmenté : un choix parmi quelques-uns, tous visibles. */
export function Segments<T extends string>(props: {
  nom: string;
  legende: string;
  choix: readonly (readonly [T, string])[];
  valeur: T;
  onChange: (v: T) => void;
}) {
  return (
    <fieldset className="segments">
      <legend className="cache">{props.legende}</legend>
      {props.choix.map(([v, texte]) => (
        <label key={v}>
          <input type="radio" name={props.nom} checked={v === props.valeur} onChange={() => props.onChange(v)} />
          <span>{texte}</span>
        </label>
      ))}
    </fieldset>
  );
}

export function Interrupteur({ actif, onChange, children }: { actif: boolean; onChange: (v: boolean) => void; children: ReactNode }) {
  return (
    <label className="interrupteur">
      <input type="checkbox" role="switch" checked={actif} onChange={(e) => onChange(e.target.checked)} />
      {children}
    </label>
  );
}
