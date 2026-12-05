import { TituloSecao, Selo, seloObjetivo } from "../components/ui";
import { Bloco, semNumero } from "../components/blocos";
import { Explicacao } from "../components/Explicacao";

/* Aba do plano: mostra uma seção por vez (conteudo/abas/<aba>/<simples|completo>/<seção>.yaml). As seções aparecem
   como selos que quebram linha (sem rolagem lateral), sem a numeração do trabalho, que fica na linha de fonte. As tabelas vêm de tabelas.json. */
export default function Secao({ aba, secoes, atual, irPara }) {
  const s = secoes[atual] ?? secoes[0];
  const total = secoes.length;
  const titulo = semNumero(s.titulo);
  const repete = !titulo || titulo.toLowerCase() === aba.titulo.toLowerCase() || /^Resumo$/i.test(titulo);
  const descricao = s.descricao && !/^Resultado do objetivo/i.test(s.descricao) ? s.descricao : null;

  return (
    <>
      <TituloSecao id={aba.id} />
      {total > 1 && (
        <nav aria-label="Seções da aba" className="no-print -mt-6 mb-12">
          <div className="flex flex-wrap gap-2">
            {secoes.map((x, i) => (
              <button
                key={x.arquivo}
                onClick={() => irPara(i)}
                aria-current={i === atual ? "step" : undefined}
                className={`toque inline-flex min-h-controle-pequeno cursor-pointer items-center rounded-full px-controle-x py-0.5 text-apoio transition-colors ${
                  i === atual ? "bg-selo font-semibold text-sobre-destaque" : "bg-superficie font-medium text-texto-sub hover:bg-primaria-suave hover:text-primaria-forte"
                }`}
              >
                {semNumero(x.rotulo ?? x.titulo)}
              </button>
            ))}
          </div>
        </nav>
      )}

      <section key={s.arquivo}>
        {(!repete || descricao) && (
          <div className="mb-6">
            {!repete ? (
              <h2 id="secao-atual" data-indice={titulo} className="scroll-mt-24 font-display text-titulo font-bold text-texto ">
                {titulo}
                {seloObjetivo(s.titulo) && <Selo forte className="ml-2 align-middle">{seloObjetivo(s.titulo)}</Selo>}
                {descricao && <Explicacao texto={descricao} titulo="Sobre esta seção" rotuloAcessivel={`Sobre: ${titulo}`} className="ml-2 -my-1 align-middle" />}
              </h2>
            ) : (
              <Explicacao texto={descricao} titulo="Sobre esta seção" rotulo="Sobre esta seção" />
            )}
          </div>
        )}
        <div className="space-y-6">
          {s.blocos.map((b, i) => <Bloco key={i} b={b} />)}
        </div>
        {s.fonte && <p className="mt-6 text-apoio text-texto-sub">Fonte: {s.fonte}</p>}
      </section>
    </>
  );
}
