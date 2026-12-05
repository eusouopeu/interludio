import { useState } from "react";
import { Icone } from "../icones";
import { ABAS } from "../conteudo";
import { Explicacao } from "./Explicacao";
import { CabecalhoClaro } from "./TabelaVisual";

/* Agrupador dos blocos. Antes revelava o conteúdo ao rolar; o padrão único proíbe animação decorativa,
   então o conteúdo entra já visível e o componente só repassa a classe. */
export function Reveal({ children, className = "" }) {
  return <div className={className}>{children}</div>;
}


/* Botão-ícone sem fundo nem borda, isolado pelo espaço: visível na altura de controle (32 no desktop,
   36 no celular), com 44 px de área de toque no celular pela camada .toque. */
export const CLASSE_BOTAO_ICONE =
  "toque inline-flex h-controle w-controle shrink-0 cursor-pointer items-center justify-center rounded-full text-texto-sub transition-colors hover:bg-primaria-suave hover:text-primaria";

const ROMANO = { i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7, viii: 8, ix: 9, x: 10 };
export const OBJETIVO = /^Objetivos? \(([ivx]+)\)(?: e \(([ivx]+)\))?:?\s*/i;
/* Objetivo específico no título ("Objetivo (iii): ..." ou "Objetivos (vi) e (vii)") vira o selo "OE3" ou "OE6 e OE7". */
export function seloObjetivo(t) {
  const m = (t ?? "").match(OBJETIVO);
  return m ? [m[1], m[2]].filter(Boolean).map((r) => `OE${ROMANO[r.toLowerCase()]}`).join(" e ") : null;
}

/* Selo redondo do cabeçalho: o objetivo em roxo; bloco de dados e tempo de leitura em cinza. */
export function Selo({ children, forte = false, className = "" }) {
  return (
    <span
      className={`${className} inline-flex items-center rounded-full px-3 py-1 text-apoio whitespace-nowrap ${
        forte ? "bg-selo font-semibold text-sobre-destaque" : "bg-superficie font-medium text-texto-sub"
      }`}
    >
      {children}
    </span>
  );
}

/* Separa o cabeçalho da aba em selo e subtítulo: "Objetivo (iv): salão..." vira o selo "Objetivo (iv)"
   e o subtítulo "Salão..."; "B1: estatística..." vira o selo "B1". */
export function partesCabecalho(s) {
  const cab = s.subtituloLongo ?? s.subtitulo ?? "";
  const m = cab.match(/^((?:Objetivos?) \([ivx]+\)(?: e \([ivx]+\))?|B\d(?: e B\d)?):\s*(.*)$/);
  const selos = [];
  let sub = cab;
  if (m) {
    selos.push({ texto: seloObjetivo(m[1]) ?? m[1], forte: true, oe: !!seloObjetivo(m[1]) });
    sub = m[2].charAt(0).toUpperCase() + m[2].slice(1);
  } else if (s.grupo !== "Plano" && s.capitulo) {
    selos.push({ texto: s.capitulo.replace(/^Dados dos blocos /, "Blocos ").replace(/^Auditoria dos blocos /, "Auditoria · "), forte: true });
  }
  return { selos, sub };
}

/* Cabeçalho da aba: selos, título com o número em roxo e subtítulo. Vem de conteudo/abas/<aba>/_aba.yaml
   (ou de site.json). */
export function TituloSecao({ id }) {
  const s = ABAS.find((x) => x.id === id);
  if (!s) return null;
  const { selos, sub } = partesCabecalho(s);
  return (
    <header className="mb-12">
      {selos.some((x) => !x.oe) && (
        <div className="mb-2 flex flex-wrap items-center gap-2">
          {selos.filter((x) => !x.oe).map((x) => <Selo key={x.texto} forte={x.forte}>{x.texto}</Selo>)}
        </div>
      )}
      {/* O selo do objetivo específico (OE1) vem logo depois do título, na mesma linha. */}
      <h1 className="font-display text-titulo-pagina font-bold text-texto">
        {s.rotulo !== "--" && <span className="text-primaria">{s.rotulo}&nbsp;&nbsp;</span>}
        {s.titulo}
        {selos.filter((x) => x.oe).map((x) => <Selo key={x.texto} forte className="ml-3 align-middle">{x.texto}</Selo>)}
      </h1>
      {sub && <p className="mt-2 max-w-(--largura-leitura) text-corpo text-texto-sub sm:text-[1rem]">{sub}</p>}
    </header>
  );
}

/* Texturas de uma grade de cartões (index.css, "Texturas"), linha a linha: um cartão texturizado por linha, dois
   (não vizinhos) se a linha tiver quatro ou mais; o cartão roxo da linha é o primeiro e leva diagonal (A ou B,
   alternando); os demais levam pontilhado, alternando A, B e C. `semente` (um texto do bloco) faz a escolha variar
   de um bloco para outro sem mudar a cada visita. */
const hash = (s) => {
  let h = [...String(s)].reduce((x, c) => (Math.imul(x, 31) + c.charCodeAt(0)) >>> 0, 7);
  h = Math.imul(h ^ (h >>> 16), 0x45d9f3b) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
};
export function texturasDaGrade(n, cols, destaques = [], semente = "") {
  const h = hash(semente);
  const saida = Array(n).fill(undefined);
  let k = 0;
  for (let r = 0; r * cols < n; r++) {
    const linha = Array.from({ length: Math.min(cols, n - r * cols) }, (_, j) => r * cols + j);
    const quantos = linha.length >= 4 ? 2 : 1;
    let usados = 0;
    const roxo = linha.find((i) => destaques.includes(i));
    if (roxo != null) { saida[roxo] = (h + r) % 2 ? "diagonal-b" : "diagonal-a"; usados++; }
    const livres = linha.filter((i) => !destaques.includes(i) && (roxo == null || Math.abs(i - roxo) > 1 || linha.length < 4));
    if (!livres.length) continue;
    const ini = (h + r) % livres.length;
    for (let t = 0; usados < quantos && t < livres.length; t += 2, usados++)
      saida[livres[(ini + t) % livres.length]] = ["pontos-a", "pontos-b", "pontos-c"][(h + k++) % 3];
  }
  return saida;
}
export const diagonalDe = (semente) => (hash(semente) % 2 ? "diagonal-b" : "diagonal-a");

export function Cartao({ children, className = "", tom = "claro", href, rotulo, textura }) {
  /* Textura (index.css, "Texturas"): o cartão roxo leva a diagonal A salvo outra; pontilhado só em KPI e texto. */
  const tex = textura ?? (tom === "destaque" ? "diagonal-a" : undefined);
  const classeTextura = tex ? `textura-${tex}` : "";
  const tons = {
    destaque: "bg-destaque border-destaque text-sobre-destaque",
    claro: "bg-superficie border-borda-card",
    areia: "bg-suave border-borda-card",
    escuro: "bg-texto border-texto text-sobre-primaria",
    brasa: "bg-primaria border-primaria-forte text-sobre-primaria",
  };
  if (href)
    return (
      <a href={href} aria-label={rotulo} className={`rounded-card border ${tons[tom]} ${classeTextura} ${className} cursor-pointer transition-colors hover:border-primaria focus-visible:outline-2 focus-visible:outline-primaria`}>
        {children}
      </a>
    );
  return (
    <div className={`rounded-card border ${tons[tom]} ${classeTextura} ${className}`}>
      {children}
    </div>
  );
}

/* Nota de rodapé de um bloco ou de uma aba: fica atrás do selo "Nota" e abre como dica. */
export function Nota({ children, rotulo = "Nota" }) {
  const partes = (Array.isArray(children) ? children : [children]).filter((x) => typeof x === "string" && x.trim());
  if (!partes.length) return null;
  return (
    <div className="mt-4">
      <Explicacao texto={partes.join(" ").replace(/\s+/g, " ").trim()} titulo={rotulo} rotulo={rotulo} />
    </div>
  );
}

/* Bloco recolhível. `aberto` define apenas o estado inicial. `acao` (ex.: as pílulas de uma tabela) fica na
   linha do cabeçalho, à direita do título, fora do botão que abre e fecha. As tabelas de dentro levam o
   cabeçalho em roxo claro. */
export function Sanfona({ titulo, subtitulo, children, aberto = false, contagem, acao }) {
  const [ativo, setAtivo] = useState(aberto);
  return (
    <div className="overflow-hidden rounded-card border border-borda-card bg-superficie">
      {/* O botão cobre o cabeçalho inteiro (camada ::after); as pílulas ficam por cima e não abrem nem fecham. */}
      <div className="relative flex flex-wrap items-center gap-x-3 gap-y-3 bg-selo px-6 py-4 transition-colors has-[>button:hover]:bg-destaque">
        <button
          onClick={() => setAtivo((v) => !v)}
          aria-expanded={ativo}
          // Sem o "scale" do button:active global: o transform faria a camada ::after encolher para o tamanho do
          // botão no meio do clique, e o clique fora do título se perdia.
          style={{ transform: "none" }}
          className="min-w-0 flex-1 cursor-pointer text-left after:absolute after:inset-0 after:content-['']"
        >
          <span className="block font-display text-corpo font-semibold text-sobre-destaque">{titulo}</span>
          {subtitulo && <span className="mt-1 block text-apoio text-sobre-destaque-2">{subtitulo}</span>}
          {contagem != null && <span className="sr-only"> ({contagem})</span>}
        </button>
        {acao && <div className="relative z-10 order-last w-full sm:order-none sm:w-auto">{acao}</div>}
        <span aria-hidden="true" className="pointer-events-none flex shrink-0 items-center gap-3">
          {contagem != null && (
            <span className="rounded-full bg-superficie px-3 py-1 text-apoio font-semibold text-texto-sub tabular-nums">{contagem}</span>
          )}
          <Icone nome="ChevronDown" className={`h-5 w-5 text-sobre-destaque transition-transform duration-(--dur-micro) ease-move ${ativo ? "rotate-180" : ""}`} />
        </span>
      </div>
      <div className="grid transition-[grid-template-rows] duration-(--dur-camada) ease-move" style={{ gridTemplateRows: ativo ? "1fr" : "0fr" }}>
        <div className="overflow-hidden"><CabecalhoClaro.Provider value={true}>{children}</CabecalhoClaro.Provider></div>
      </div>
    </div>
  );
}
