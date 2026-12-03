import { Cartao, Reveal } from "./ui";
import { Icone } from "../icones";
import { slug } from "../auxiliares";
import { Explicacao, DicaTermo } from "./Explicacao";

/* Cartão de gráfico: título (16 px), subtítulo visível opcional (12 px, a conclusão nos gráficos v3), descrição
   na dica "i" ao lado do título, controle opcional à direita, o gráfico, a legenda (abaixo, ou acima e centralizada
   com legendaAcima) e a fonte. O id do título alimenta o índice "Nesta página" da barra lateral. */
export function CartaoGrafico({ titulo, subtitulo, descricao, children, fonte, controle, legenda, legendaAcima = false, className = "" }) {
  return (
    <Reveal className={className}>
      <Cartao className="h-full p-6">
        <div id={slug(titulo)} data-indice={titulo} className="flex scroll-mt-24 flex-wrap items-center justify-between gap-x-4 gap-y-3">
          <div className="min-w-60 flex-1">
            <h3 className="font-display text-base font-semibold text-azul-950">
              {titulo}
              {descricao && <Explicacao texto={descricao} titulo="Como ler" rotuloAcessivel="Como ler este gráfico" className="ml-1.5 -my-1" />}
            </h3>
            {subtitulo && <p className="mt-0.5 text-xs text-azul-700">{subtitulo}</p>}
          </div>
          {controle}
        </div>
        {legenda && legendaAcima && <Legenda itens={legenda} centro />}
        <div className="mt-4">{children}</div>
        {legenda && !legendaAcima && <Legenda itens={legenda} />}
        {fonte && <p className="mt-4 text-xs text-azul-700">{fonte}</p>}
      </Cartao>
    </Reveal>
  );
}

export function Legenda({ itens, centro = false }) {
  return (
    <div className={`mt-4 flex flex-wrap gap-x-4 gap-y-1.5 ${centro ? "justify-center" : ""}`}>
      {itens.map(([cor, texto]) => (
        <span key={texto} className="inline-flex items-center gap-1.5 text-xs text-azul-700">
          <span className="h-2.5 w-2.5 rounded-sm" style={{ background: cor }} />
          {texto}
        </span>
      ))}
    </div>
  );
}

/* Valor de indicador com o "R$" e a unidade em cerca de 60% do tamanho do número. */
const UNIDADE = /^(R\$\s)?(.*?)(\s(?:mil\/mês|mil|anos|pessoas\/h|mesas|h|min)|%)?$/;
export function ValorGrande({ valor, className = "" }) {
  const t = String(valor);
  const [, pre, meio, suf] = t === "3 + 1" ? [null, null, t, null] : t.match(UNIDADE) ?? [null, null, t, null];
  return (
    <span className={className}>
      {pre && <span className="text-[0.6em]">{pre}</span>}
      {meio}
      {suf && <span className="text-[0.6em]">{suf}</span>}
    </span>
  );
}

export function Kpi({ rotulo, valor, detalhe, explicacao }) {
  return (
    <Cartao className="h-full p-6 text-center">
      <p className="text-xs font-semibold tracking-[0.08em] text-roxo-600 uppercase">
        {rotulo}
        <DicaTermo rotulo={rotulo} explicacao={explicacao} />
      </p>
      <p className="mt-2 font-display text-[2rem] font-bold text-azul-950 sm:text-[2.125rem]">
        <ValorGrande valor={valor} />
      </p>
      {detalhe && <p className="mt-2 text-xs text-azul-700">{detalhe}</p>}
    </Cartao>
  );
}

/* Colunas de um grupo de cartões: até quatro numa linha; acima disso, três se a conta fechar, senão quatro.
   Na grade, todos os cartões do grupo ficam com a mesma largura e a mesma altura. */
export function gradeCartoes(n) {
  const cols = n <= 4 ? n : n % 3 === 0 ? 3 : 4;
  return {
    1: "grid-cols-1",
    2: "grid-cols-1 sm:grid-cols-2",
    3: "grid-cols-1 sm:grid-cols-3",
    4: "grid-cols-2 lg:grid-cols-4",
  }[cols];
}

export function Achados({ titulo, itens }) {
  return (
    <Reveal>
      <Cartao className="p-6">
        <p className="text-xs font-semibold tracking-[0.08em] text-roxo-600 uppercase">{titulo}</p>
        <ul className="mt-4 space-y-3">
          {itens.map((t) => (
            <li key={t} className="flex items-start gap-3 text-sm text-azul-900">
              <Icone nome="ArrowRight" className="mt-0.5 h-4 w-4 shrink-0 text-roxo-600" />
              {t}
            </li>
          ))}
        </ul>
      </Cartao>
    </Reveal>
  );
}

/* Tabela com rolagem horizontal própria (a página nunca rola de lado). */
export function Tabela({ colunas, linhas, destaque }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-papel-200 bg-white">
      <table className="w-full text-left text-xs sm:text-sm">
        <thead className="bg-papel-100 text-azul-900">
          <tr>
            {colunas.map((c, i) => (
              <th key={c.rotulo} className={`px-3 py-2 font-semibold ${i ? "text-right whitespace-nowrap" : "sticky left-0 z-10 bg-papel-100"}`}>
                {c.rotulo}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {linhas.map((l, j) => {
            const marcada = destaque?.(l);
            return (
              <tr key={j} className={`border-t border-papel-200 ${marcada ? "bg-destaque-50" : ""}`}>
                {colunas.map((c, i) => (
                  <td
                    key={c.rotulo}
                    className={`px-3 py-2 tabular-nums ${
                      i ? "text-right whitespace-nowrap" : `sticky left-0 z-10 min-w-[8rem] max-w-[11rem] font-semibold text-azul-950 sm:max-w-[16rem] ${marcada ? "bg-destaque-50 text-destaque-700" : "bg-white"}`
                    }`}
                  >
                    {c.valor(l)}
                  </td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

/* Dica de gráfico: caixa escura com a primeira linha em negrito, como nas telas do Figma. */
export function Dica({ active, payload, formatar }) {
  if (!active || !payload?.length) return null;
  return <CaixaDica linhas={formatar(payload[0].payload)} />;
}

export function CaixaDica({ linhas, className = "", style }) {
  return (
    <div className={`pointer-events-none z-30 rounded-lg bg-azul-950 px-2.5 py-2 text-xs text-on-ink ${className}`} style={style}>
      {linhas.map((linha, i) => (
        <p key={i} className={i ? "" : "font-semibold"}>{linha}</p>
      ))}
    </div>
  );
}

/* Controle segmentado: `opcoes` = [{ id, rotulo }]. */
export function Pilulas({ opcoes, valor, aoMudar, rotulo }) {
  return (
    <div role="tablist" aria-label={rotulo} className="inline-flex gap-0.5 rounded-lg border border-papel-200 bg-papel-50 p-[3px]">
      {opcoes.map((o) => {
        const ativo = o.id === valor;
        return (
          <button
            key={o.id}
            role="tab"
            aria-selected={ativo}
            onClick={() => aoMudar(o.id)}
            className={`cursor-pointer rounded-md border px-3 py-1.5 text-xs transition-colors ${
              ativo ? "border-papel-200 bg-white font-semibold text-azul-950" : "border-transparent font-medium text-azul-700 hover:text-azul-950"
            }`}
          >
            {o.rotulo}
          </button>
        );
      })}
    </div>
  );
}
