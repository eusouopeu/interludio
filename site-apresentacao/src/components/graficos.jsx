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
            <h3 className="font-display text-corpo font-semibold text-texto">
              {titulo}
              {descricao && <Explicacao texto={descricao} titulo="Como ler" rotuloAcessivel="Como ler este gráfico" className="ml-2 -my-1" />}
            </h3>
            {subtitulo && <p className="mt-1 text-apoio text-texto-sub">{subtitulo}</p>}
          </div>
          {controle}
        </div>
        {legenda && legendaAcima && <Legenda itens={legenda} centro />}
        <div className="mt-4">{children}</div>
        {legenda && !legendaAcima && <Legenda itens={legenda} />}
        {fonte && <p className="mt-4 text-apoio text-texto-sub">{fonte}</p>}
      </Cartao>
    </Reveal>
  );
}

export function Legenda({ itens, centro = false }) {
  return (
    <div className={`mt-4 flex flex-wrap gap-x-4 gap-y-2 ${centro ? "justify-center" : ""}`}>
      {itens.map(([cor, texto]) => (
        <span key={texto} className="inline-flex items-center gap-2 text-apoio text-texto-sub">
          <span className="h-2.5 w-2.5 rounded-marca" style={{ background: cor }} />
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
      {pre && <span className="text-unidade">{pre}</span>}
      {meio}
      {suf && <span className="text-unidade">{suf}</span>}
    </span>
  );
}

export function Kpi({ rotulo, valor, detalhe, explicacao }) {
  return (
    <Cartao className="h-full p-6 text-center">
      <p className="text-apoio font-semibold tracking-rotulo text-primaria uppercase">
        {rotulo}
        <DicaTermo rotulo={rotulo} explicacao={explicacao} />
      </p>
      <p className="mt-2 font-display text-numero-chave font-bold text-texto">
        <ValorGrande valor={valor} />
      </p>
      {detalhe && <p className="mt-2 text-apoio text-texto-sub">{detalhe}</p>}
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
        <p className="text-apoio font-semibold tracking-rotulo text-primaria uppercase">{titulo}</p>
        <ul className="mt-4 space-y-3">
          {itens.map((t) => (
            <li key={t} className="flex items-start gap-3 text-apoio text-texto-2">
              <Icone nome="ArrowRight" className="mt-1 h-4 w-4 shrink-0 text-primaria" />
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
    <div className="overflow-x-auto rounded-card border border-borda-card bg-superficie">
      <table className="w-full text-left text-apoio">
        <thead className="bg-suave text-texto-2">
          <tr>
            {colunas.map((c, i) => (
              <th key={c.rotulo} className={`px-3 py-2 font-semibold ${i ? "text-right whitespace-nowrap" : "sticky left-0 z-10 bg-suave"}`}>
                {c.rotulo}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {linhas.map((l, j) => {
            const marcada = destaque?.(l);
            return (
              <tr key={j} className={`border-t border-borda ${marcada ? "bg-primaria-suave" : ""}`}>
                {colunas.map((c, i) => (
                  <td
                    key={c.rotulo}
                    className={`px-3 py-2 tabular-nums ${
                      i ? "text-right whitespace-nowrap" : `sticky left-0 z-10 min-w-[8rem] max-w-[11rem] font-semibold text-texto sm:max-w-[16rem] ${marcada ? "bg-primaria-suave text-primaria-forte" : "bg-superficie"}`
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
    <div className={`pointer-events-none z-30 rounded-controle bg-texto px-3 py-2 text-apoio text-sobre-primaria shadow-camada ${className}`} style={style}>
      {linhas.map((linha, i) => (
        <p key={i} className={i ? "" : "font-semibold"}>{linha}</p>
      ))}
    </div>
  );
}

/* Controle segmentado: `opcoes` = [{ id, rotulo }]. */
export function Pilulas({ opcoes, valor, aoMudar, rotulo }) {
  return (
    <div role="tablist" aria-label={rotulo} className="inline-flex gap-1 rounded-controle bg-fundo p-1">
      {opcoes.map((o) => {
        const ativo = o.id === valor;
        return (
          <button
            key={o.id}
            role="tab"
            aria-selected={ativo}
            onClick={() => aoMudar(o.id)}
            className={`cursor-pointer rounded-controle border px-3 py-2 text-apoio transition-colors ${
              ativo ? "border-transparent bg-superficie font-semibold text-texto" : "border-transparent font-medium text-texto-sub hover:text-texto"
            }`}
          >
            {o.rotulo}
          </button>
        );
      })}
    </div>
  );
}
