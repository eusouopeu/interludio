import { Cartao, Reveal } from "./ui";
import { Icone } from "../icones";
import { slug } from "../auxiliares";
import { Explicacao, DicaTermo } from "./Explicacao";
import { TabelaVisual } from "./TabelaVisual";

/* Cartão de gráfico: título (16 px), subtítulo visível opcional (12 px, a conclusão nos gráficos v3), descrição
   na dica "i" ao lado do título, controle opcional à direita, o gráfico, a legenda (acima do gráfico, centralizada)
   e a fonte. O id do título serve de âncora para a busca. */
export function CartaoGrafico({ titulo, subtitulo, descricao, children, fonte, controle, legenda, className = "" }) {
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
        {/* Legenda sempre acima do gráfico, centrada na linha. */}
        {legenda && <Legenda itens={legenda} centro />}
        <div className="mt-4">{children}</div>
        {fonte && <p className="mt-4 text-apoio text-texto-sub">{fonte}</p>}
      </Cartao>
    </Reveal>
  );
}

export function Legenda({ itens, centro = true }) {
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

/* Valor de indicador: o número no tamanho cheio; sinal, "R$", "%" e sufixos (mi, /mês, pessoas, horas) na metade
   (text-unidade). Uma faixa "X a Y" vira três linhas: o primeiro valor, o "a" e o segundo valor. */
function PartesValor({ texto }) {
  // Valor só de texto (Ltda., Simples Nacional) fica inteiro no tamanho do número.
  if (!/\d/.test(texto)) return texto;
  return texto.split(/(\d[\d.,]*)/).map((p, i) =>
    /^\d/.test(p) ? p : p.trim() ? <span key={i} className="text-unidade">{p}</span> : p,
  );
}
export function ValorGrande({ valor, className = "", emLinha = false }) {
  const t = String(valor);
  const faixa = t.split(/\s+a\s+/);
  // emLinha: a partir de 1440 px, a faixa fica numa linha só.
  const parte = emLinha ? "block largo:inline" : "block";
  if (faixa.length === 2)
    return (
      <span className={`block ${className}`}>
        <span className={parte}><PartesValor texto={faixa[0]} /></span>
        <span className={`${parte} text-unidade font-semibold text-texto-sub ${emLinha ? "largo:mx-1.5" : ""}`}>a</span>
        <span className={`${parte} whitespace-nowrap`}><PartesValor texto={faixa[1]} /></span>
      </span>
    );
  return <span className={className}><PartesValor texto={t} /></span>;
}

/* Cartão de indicador. Ocupa três linhas da grade do grupo (subgrid): rótulo, valor e detalhe ficam alinhados
   entre os cartões vizinhos, mesmo quando um rótulo quebra em duas linhas. `destaque` pinta o cartão em roxo
   escuro com textura (um por grupo). */
export function Kpi({ rotulo, valor, detalhe, explicacao, destaque = false, largo = false, textura }) {
  return (
    <Cartao
      tom={destaque ? "destaque" : "claro"}
      textura={textura}
      className={`row-span-3 grid grid-rows-subgrid gap-y-2 p-6 text-center ${largo ? "largo:col-span-2" : ""}`}
    >
      <p className={`self-center text-apoio font-semibold tracking-rotulo uppercase ${destaque ? "text-sobre-destaque-2" : "text-rotulo-cartao"}`}>
        {rotulo}
        <DicaTermo rotulo={rotulo} explicacao={explicacao} claro={destaque ? "destaque" : false} />
      </p>
      <p className={`self-center font-display text-numero-chave font-bold ${destaque ? "text-sobre-destaque" : "text-texto"}`}>
        <ValorGrande valor={valor} emLinha={largo} />
      </p>
      <p className={`self-start text-apoio ${destaque ? "text-sobre-destaque-2" : "text-texto-sub"}`}>{detalhe}</p>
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
    4: "grid-cols-1 sm:grid-cols-2 lg:grid-cols-4",
  }[cols];
}

export function Achados({ titulo, itens }) {
  return (
    <Reveal>
      <Cartao className="p-6">
        <p className="text-apoio font-semibold tracking-rotulo text-rotulo-cartao uppercase">{titulo}</p>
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

/* Tabela das abas de dados, no padrão de TabelaVisual. Cada coluna: { rotulo, valor(l) } e, opcionais,
   num(l) (número para ordenar, barra e calor) e tipo ("barra", "selo", "texto"; padrão: número). */
export function Tabela({ colunas, linhas, destaque, conclusao, ordenavel = linhas.length >= 4, celular }) {
  const cols = colunas.map((c, j) => ({ rotulo: c.rotulo, tipo: c.tipo ?? (j === 0 ? "texto" : "numero"), curta: c.curta }));
  const dados = linhas.map((l) => ({
    tipo: "normal",
    marcada: !!destaque?.(l),
    celulas: colunas.map((c) => {
      const v = c.valor(l);
      const valor = c.num ? c.num(l) : typeof v === "number" ? v : null;
      return { conteudo: v, valor: valor ?? null, texto: typeof v === "string" || typeof v === "number" ? String(v) : c.texto?.(l) ?? "" };
    }),
  }));
  return <TabelaVisual colunas={cols} linhas={dados} ordenavel={ordenavel} conclusao={conclusao} celular={celular} />;
}

/* Dica de gráfico: caixa escura com a primeira linha em negrito, como nas telas do Figma. */
export function Dica({ active, payload, formatar }) {
  if (!active || !payload?.length) return null;
  return <CaixaDica linhas={formatar(payload[0].payload)} />;
}

export function CaixaDica({ linhas, className = "", style }) {
  return (
    <div className={`pointer-events-none z-30 rounded-controle bg-texto px-3 py-2 text-micro text-sobre-primaria shadow-camada ${className}`} style={style}>
      {linhas.map((linha, i) => (
        <p key={i} className={i ? "" : "text-apoio font-semibold"}>{linha}</p>
      ))}
    </div>
  );
}

/* Controle segmentado: `opcoes` = [{ id, rotulo }]. */
export function Pilulas({ opcoes, valor, aoMudar, rotulo }) {
  return (
    <div role="tablist" aria-label={rotulo} className="inline-flex gap-0.5 rounded-full bg-fundo p-0.5">
      {opcoes.map((o) => {
        const ativo = o.id === valor;
        return (
          <button
            key={o.id}
            role="tab"
            aria-selected={ativo}
            onClick={() => aoMudar(o.id)}
            className={`toque min-h-controle-pequeno cursor-pointer rounded-full border px-controle-x text-apoio whitespace-nowrap transition-colors ${
              ativo ? "border-borda-forte bg-superficie font-semibold text-texto" : "border-transparent font-medium text-texto-sub hover:text-texto"
            }`}
          >
            {o.rotulo}
          </button>
        );
      })}
    </div>
  );
}
