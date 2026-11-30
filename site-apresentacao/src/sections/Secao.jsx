import { TituloSecao } from "../components/ui";
import { Bloco, semNumero } from "../components/blocos";
import { Explicacao } from "../components/Explicacao";

/* Aba do plano: mostra uma seção por vez (conteudo/abas/<aba>/<simples|completo>/<seção>.yaml). As seções aparecem
   como abas sublinhadas, sem a numeração do trabalho, que fica na linha de fonte. As tabelas vêm de tabelas.json. */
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
        <nav aria-label="Seções da aba" className="no-print -mt-6 mb-12 overflow-x-auto border-b border-papel-200">
          <div className="flex min-w-max gap-6">
            {secoes.map((x, i) => (
              <button
                key={x.arquivo}
                onClick={() => irPara(i)}
                aria-current={i === atual ? "step" : undefined}
                className={`-mb-px cursor-pointer border-b-2 pt-1 pb-3 text-sm whitespace-nowrap transition-colors ${
                  i === atual ? "border-roxo-600 font-semibold text-azul-950" : "border-transparent font-medium text-azul-700 hover:text-azul-950"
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
              <h2 id="secao-atual" data-indice={titulo} className="scroll-mt-24 font-display text-2xl font-bold text-azul-950 sm:text-[1.75rem]">
                {titulo}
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
        {s.fonte && <p className="mt-6 text-xs text-azul-700">Fonte: {s.fonte}</p>}
      </section>
    </>
  );
}
