import type { Resultats } from "../api";
import { Argent } from "./Argent";
import { Bento } from "./Bento";
import { Chapitre } from "./Chapitre";
import { Choisir } from "./Choisir";
import { Demain } from "./Demain";
import { Elles } from "./Elles";
import { Foule } from "./Foule";
import { Liste } from "./Liste";
import { Maladies } from "./Maladies";
import { Methode } from "./Methode";
import { Pente } from "./Pente";
import { Promesses } from "./Promesses";
import { Savoir } from "./Savoir";

export function Accueil({ resultats: { meta, questions, regards, etudes, maladies, argent } }: { resultats: Resultats }) {
  const hausses = questions.filter((q) => q.verdict === "progresse").sort((x, y) => y.rapport! - x.rapport!);

  return (
    <>
      <Foule questions={questions} articles={meta.articles} />
      <Choisir questions={questions} />
      <Pente questions={questions} />
      {hausses[0] && <Chapitre question={hausses[0]} />}
      <Bento questions={questions} meta={meta} />
      {regards && <Elles regards={regards} questions={questions} />}
      {regards && <Savoir ignorance={regards.ignorance} meta={meta} />}
      {regards && <Promesses regards={regards} />}
      <Demain questions={questions} etudes={etudes} />
      {argent && <Argent argent={argent} questions={questions} />}
      {maladies && <Maladies comparaison={maladies} />}
      <Liste questions={questions} meta={meta} />
      <Methode meta={meta} retires={regards?.retires ?? 0} />
    </>
  );
}
