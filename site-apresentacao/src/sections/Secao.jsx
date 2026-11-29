import { TituloSecao } from "../components/ui";
import { Bloco } from "../components/blocos";

/* Aba do plano: mostra uma seção por vez (conteudo/abas/<aba>/<simples|completo>/<seção>.yaml). A navegação de cima escolhe a seção
   e passa para a anterior e a próxima. As tabelas vêm de tabelas.json. */
export default function Secao({ aba, secoes, atual, irPara }) {
  const s = secoes[atual] ?? secoes[0];
  const total = secoes.length;

  return (
    <>
      <TituloSecao id={aba.id} />
      {total > 1 && (
        <nav aria-label="Seções da aba" className="no-print -mt-4 mb-8 border-b border-papel-200 pb-6">
          <p className="mb-3 text-center text-[11px] font-semibold tracking-[0.14em] text-azul-700 uppercase tabular-nums">
            Seções · {atual + 1}/{total}
          </p>
          <div className="flex items-center gap-3">
            <button
              onClick={() => irPara(atual - 1)}
              disabled={atual === 0}
              className="shrink-0 cursor-pointer rounded-lg border border-papel-200 bg-white px-3 py-2 text-xs font-semibold text-azul-900 transition-colors hover:border-roxo-600 disabled:cursor-default disabled:opacity-30 sm:text-sm"
            >
              ← Anterior
            </button>
            <div className="flex min-w-0 flex-1 flex-wrap items-center justify-center gap-2">
              {secoes.map((x, i) => (
                <button
                  key={x.arquivo}
                  onClick={() => irPara(i)}
                  aria-current={i === atual ? "step" : undefined}
                  className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-semibold transition-colors ${
                    i === atual
                      ? "border-roxo-600 bg-roxo-600 text-on-ink"
                      : "border-papel-200 bg-white text-azul-800 hover:border-roxo-600 hover:text-roxo-600"
                  }`}
                >
                  {x.rotulo ?? x.titulo}
                </button>
              ))}
            </div>
            <button
              onClick={() => irPara(atual + 1)}
              disabled={atual === total - 1}
              className="shrink-0 cursor-pointer rounded-lg border border-azul-900 bg-white px-3 py-2 text-xs font-semibold text-azul-950 transition-colors hover:border-roxo-600 hover:text-roxo-600 disabled:cursor-default disabled:opacity-30 sm:text-sm"
            >
              Próxima →
            </button>
          </div>
        </nav>
      )}

      <section key={s.arquivo}>
        <div className="mb-4">
          <h2 className="font-display text-2xl font-bold text-azul-950 sm:text-[1.7rem]">{s.titulo}</h2>
          {s.descricao && <p className="mt-1 max-w-3xl text-sm leading-relaxed text-azul-700">{s.descricao}</p>}
        </div>
        <div className="space-y-6">
          {s.blocos.map((b, i) => <Bloco key={i} b={b} />)}
        </div>
        {s.fonte && <p className="mt-4 text-xs text-azul-700/80">Fonte: {s.fonte}</p>}
      </section>

    </>
  );
}
