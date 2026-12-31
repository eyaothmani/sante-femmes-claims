import { useState } from "react";
import type { Question } from "../api";
import { compter } from "../textes";
import { Bouton } from "../ui";

const MAX = 3;
const ASSEZ = 10;
const CLE = "atelier-top10";
// Traduction faite par une IA, à relire par une personne arabophone avant un vrai atelier.
const ARABE: Record<number, string> = {
  1: "علاج يشفي من المرض نهائياً",
  2: "أسباب المرض",
  3: "تكوين الأطباء والممرضين",
  4: "كشف المرض دون جراحة",
  5: "الخصوبة والإنجاب",
  6: "تشخيص أسرع وأدقّ",
  7: "الحالة النفسية والتعب",
  8: "نتائج العلاجات",
  9: "إيقاف تقدّم المرض",
  10: "تخفيف الألم دون جراحة",
};

interface Vote {
  choix: number[];
  manque: string;
}

function lire(): Vote[] {
  try {
    const v: unknown = JSON.parse(localStorage.getItem(CLE) ?? "[]");
    return Array.isArray(v) ? v.filter((x): x is Vote => Array.isArray(x?.choix) && typeof x?.manque === "string") : [];
  } catch {
    return [];
  }
}
function garder(votes: Vote[]): boolean {
  try {
    localStorage.setItem(CLE, JSON.stringify(votes));
    return true;
  } catch {
    return false;
  }
}
// Un ordre différent pour chaque femme : la première ligne ne doit pas gagner parce qu'elle est première.
const melanger = (ids: number[]) =>
  ids
    .map((id) => [Math.random(), id] as const)
    .sort((x, y) => x[0] - y[0])
    .map((x) => x[1]);

/** Un vote en groupe, sur un seul appareil. Rien ne part sur Internet. */
export function Atelier({ questions }: { questions: Question[] }) {
  const ids = questions.map((q) => q.id);
  const [votes, setVotes] = useState(lire);
  const [ordre, setOrdre] = useState(() => melanger(ids));
  const [choix, setChoix] = useState<number[]>([]);
  const [manque, setManque] = useState("");
  const [vue, setVue] = useState<"vote" | "merci" | "resultat">("vote");
  const [efface, setEfface] = useState(false);
  const [garde, setGarde] = useState(true);
  const nom = (id: number) => questions.find((q) => q.id === id)!.court;

  function voter() {
    const suite = [...votes, { choix, manque: manque.trim() }];
    setVotes(suite);
    setGarde(garder(suite));
    setChoix([]);
    setManque("");
    setVue("merci");
  }
  function suivante() {
    setOrdre(melanger(ids));
    setVue("vote");
  }
  function vider() {
    setVotes([]);
    garder([]);
    setEfface(false);
    suivante();
  }

  const points = ids.map((id) => ({ id, voix: votes.filter((v) => v.choix.includes(id)).length })).sort((x, y) => y.voix - x.voix || x.id - y.id);
  // Deux questions à égalité ont le même rang.
  const rang = (voix: number) => points.filter((p) => p.voix > voix).length + 1;
  const max = Math.max(1, points[0]?.voix ?? 0);
  const manques = votes.map((v) => v.manque).filter(Boolean);

  function telecharger() {
    const cellule = (x: string) => `"${(/^[=+\-@\t\r]/.test(x) ? `'${x}` : x).replaceAll('"', '""')}"`;
    const lignes = [
      ["question", "voix", "rang_du_groupe", "rang_2017"],
      ...points.map((p) => [nom(p.id), String(p.voix), String(rang(p.voix)), String(p.id)]),
      [],
      ["questions_qui_manquent"],
      ...manques.map((m) => [m]),
    ];
    const url = URL.createObjectURL(new Blob([`\ufeff${lignes.map((l) => l.map(cellule).join(";")).join("\r\n")}`], { type: "text/csv" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: "notre-top-10.csv" });
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="cadre detail atelier">
      <header>
        <h1 tabIndex={-1}>Faites votre Top 10.</h1>
        <p className="aide">
          La liste de 2017 vient du Royaume-Uni et d'Irlande. Et ici, que choisiraient les femmes&nbsp;? Votez en groupe, sur
          un seul téléphone ou ordinateur, chacune à son tour.
        </p>
        <p className="note">
          Ne donnez ni nom, ni information de santé. Les votes restent dans ce navigateur. {compter(votes.length, "vote", "votes")} pour
          l'instant.
          {!garde && " Attention : ce navigateur ne garde rien, les votes seront perdus si la page se ferme."}
        </p>
      </header>

      {vue === "vote" && (
        <section aria-labelledby="titre-vote">
          <h2 id="titre-vote">
            Choisis {MAX} questions.{" "}
            <span lang="ar" dir="rtl">
              اختاري ثلاثة أسئلة
            </span>
          </h2>
          <fieldset className="bulletin">
            <legend className="cache">Trois questions au maximum</legend>
            {ordre.map((id) => {
              const pris = choix.includes(id);
              return (
                <label key={id}>
                  <input
                    type="checkbox"
                    checked={pris}
                    disabled={choix.length === MAX && !pris}
                    onChange={() => setChoix(pris ? choix.filter((x) => x !== id) : [...choix, id])}
                  />
                  <span>
                    {nom(id)}
                    <span lang="ar" dir="rtl">
                      {ARABE[id]}
                    </span>
                  </span>
                </label>
              );
            })}
          </fieldset>
          <label className="bulletin-manque">
            <span>
              Une question qui manque&nbsp;? <span lang="ar" dir="rtl">سؤال ناقص؟</span>
            </span>
            <input value={manque} maxLength={200} dir="auto" onChange={(e) => setManque(e.target.value)} />
          </label>
          <div className="lettre-actions">
            <button type="button" className="pilule" disabled={choix.length !== MAX} onClick={voter}>
              Voter
            </button>
            {votes.length > 0 && <Bouton onClick={() => setVue("resultat")}>Voir le résultat</Bouton>}
          </div>
        </section>
      )}

      {vue === "merci" && (
        <section className="bilan" aria-live="polite">
          <h2>
            Merci. <span lang="ar" dir="rtl">شكراً</span>
          </h2>
          <p className="note">Passe l'appareil à la suivante. Ton vote ne s'affiche pas.</p>
          <div className="lettre-actions">
            <button type="button" className="pilule" onClick={suivante}>
              Vote suivant
            </button>
            <Bouton onClick={() => setVue("resultat")}>Terminer et voir le résultat</Bouton>
          </div>
        </section>
      )}

      {vue === "resultat" && (
        <section aria-labelledby="titre-resultat">
          <h2 id="titre-resultat">Le résultat de votre groupe.</h2>
          <p className="intro">
            {compter(votes.length, "vote", "votes")}.
            {votes.length < ASSEZ && ` C'est peu : attendez au moins ${ASSEZ} votes avant d'en parler comme d'un résultat.`} Un
            groupe ne représente pas tout un pays.
          </p>
          <ol className="demain-liste urne">
            {points.map((p) => (
              <li key={p.id}>
                <span className="demain-nom">
                  {rang(p.voix)}. {nom(p.id)}
                  <small>{p.id === 1 ? "1re" : `${p.id}e`} en 2017</small>
                </span>
                <span className="demain-barre" aria-hidden="true">
                  <span style={{ inlineSize: `${(100 * p.voix) / max}%` }} />
                </span>
                <strong>
                  {p.voix}
                  <span className="cache"> voix</span>
                </strong>
              </li>
            ))}
          </ol>
          {manques.length > 0 && (
            <>
              <h3 className="neufs">Les questions qui manquent</h3>
              <ul className="elles-titres">
                {manques.map((m, i) => (
                  <li key={i} dir="auto">
                    {m}
                  </li>
                ))}
              </ul>
            </>
          )}
          <div className="lettre-actions urne-actions">
            <button type="button" className="pilule" disabled={!votes.length} onClick={telecharger}>
              Télécharger le résultat
            </button>
            <Bouton onClick={suivante}>Continuer à voter</Bouton>
            {efface ? (
              <>
                <Bouton onClick={vider}>Oui, effacer les {votes.length} votes</Bouton>
                <Bouton onClick={() => setEfface(false)}>Non, garder</Bouton>
              </>
            ) : (
              votes.length > 0 && <Bouton onClick={() => setEfface(true)}>Tout effacer</Bouton>
            )}
          </div>
        </section>
      )}
      <p className="note">Les textes en arabe ont été traduits par une IA. Fais-les relire avant un vrai atelier.</p>
    </div>
  );
}
