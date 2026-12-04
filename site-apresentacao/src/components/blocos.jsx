// Renderizador dos blocos de conteúdo das abas do plano (src/conteudo/abas/).
// Tipos: grafico, faixa-vpl, acompanhe, kpis, titulo, downloads, texto, lista, cartoes, passos, chamada, tabela, barras, abas, sanfona, grade.
// As tabelas e os quadros não são digitados: vêm de src/conteudo/tabelas.json, gerado do TMin por
// scripts/sincronizar_tabelas.py, e o bloco só aponta o número ("Tabela 9.4").
import { useEffect, useState } from "react";
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";
import tabelas from "../conteudo/tabelas.json";
import CONCLUSOES from "../conteudo/conclusoes-tabelas.json";
import { TabelaVisual, CelulaBarra, SeloValor } from "./TabelaVisual";
import { Cartao, Reveal, Nota, Sanfona, Selo, seloObjetivo, OBJETIVO } from "./ui";
import { Kpi, Pilulas, Dica, gradeCartoes, ValorGrande } from "./graficos";
import { eixo } from "../formato";
import { Icone } from "../icones";
import { GRAFICOS, FaixaVpl } from "./graficosV3";
import { QRCodeSVG } from "qrcode.react";
import downloadsEmbutidos from "../conteudo/downloads.json";
import { META, QRCODE } from "../conteudo";
import { numero, slug } from "../auxiliares";
import { Explicacao, DicaTermo } from "./Explicacao";

const TAMANHO_QR = 112;

/* Bloco que não carregou: diz o que faltou e como resolver, no lugar do conteúdo. */
function Indisponivel({ oque }) {
  return (
    <div role="alert" className="flex items-start gap-3 rounded-card bg-erro-suave p-6">
      <Icone nome="ExclamationTriangle" className="h-6 w-6 shrink-0 text-erro" />
      <div className="min-w-0">
        <p className="text-corpo font-semibold text-texto">{oque} não carregou.</p>
        <p className="mt-1 text-apoio text-texto-2">Recarregue a página. Se continuar faltando, a versão publicada do site está incompleta e precisa ser gerada de novo.</p>
        <button type="button" onClick={() => window.location.reload()} className="mt-3 inline-flex min-h-11 cursor-pointer items-center rounded-controle bg-primaria px-4 text-apoio font-semibold text-sobre-primaria hover:bg-primaria-forte">
          Recarregar
        </button>
      </div>
    </div>
  );
}

/* "**trecho**" vira negrito dentro de parágrafos e cartões. */
function Rico({ children }) {
  if (typeof children !== "string") return children;
  return children.split(/(\*\*[^*]+\*\*)/).map((p, i) =>
    p.startsWith("**") ? <strong key={i} className="font-bold">{p.slice(2, -2)}</strong> : p,
  );
}

const ehNumero = (s) => /^[-−+]?\d[\d.]*(,\d+)?\s?(%|min|m²|R\$)?$/.test((s ?? "").trim());

/* Títulos de seção sem a numeração do trabalho ("5.4 Concorrência e 6.3 Preço" vira "Concorrência e preço");
   a numeração fica na linha de fonte. */
export function semNumero(t) {
  if (!t) return t;
  let s = t.replace(OBJETIVO, "").replace(/^(Apêndice [A-Z]|Quadro \d+):\s*/, "").replace(/\d+(?:\.\d+)+(?: a \d+(?:\.\d+)+)?\s+/g, "").replace(/^\d+\s+/, "").replace(/\s+/g, " ").trim();
  s = s.replace(/ e ([A-ZÁÉÍÓÚ])(?=[a-záéíóúãõç])/g, (m, c) => " e " + c.toLowerCase());
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function Titulo({ titulo: bruto, descricao }) {
  if (!bruto) return null;
  const titulo = semNumero(bruto);
  return (
    <div id={slug(titulo)} data-indice={titulo} className="mb-4 scroll-mt-24">
      <h2 className="font-display text-titulo font-bold text-texto ">
        {titulo}
        {seloObjetivo(bruto) && <Selo forte className="ml-2 align-middle">{seloObjetivo(bruto)}</Selo>}
        {descricao && <Explicacao texto={descricao} titulo="Sobre esta parte" rotuloAcessivel={`Sobre: ${titulo}`} className="ml-2 -my-1 align-middle" />}
      </h2>
    </div>
  );
}

/* Notas e fonte de uma tabela: em vez do bloco de texto corrido, cada frase da nota vira um botão com
   dica (passar o mouse, focar ou tocar), e a fonte vira mais um. Poupa a tela durante a apresentação. */
function dividirNota(nota) {
  return nota.split(/(?<=[.;])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕ])/).map((s) => s.trim()).filter(Boolean);
}
const rotuloCurto = (s) => {
  const palavras = s.replace(/[()]/g, "").split(/\s+/).slice(0, 3).join(" ");
  return palavras.length < s.length ? `${palavras.replace(/[,;:]$/, "")}…` : palavras;
};

function Notas({ nota, fonte }) {
  const [aberta, setAberta] = useState(null);
  const itens = [
    ...(nota ? dividirNota(nota).map((texto) => ({ rotulo: rotuloCurto(texto), texto, tipo: "Nota" })) : []),
    ...(fonte ? [{ rotulo: "Fonte", texto: fonte, tipo: "Fonte" }] : []),
  ];
  if (!itens.length) return null;
  return (
    <div className="no-print relative mt-2 flex flex-wrap items-center gap-2" onMouseLeave={() => setAberta(null)}>
      <span className="mr-1 text-apoio font-semibold tracking-wide text-texto-sub uppercase">Notas</span>
      {itens.map((n, i) => (
        <span key={i}>
          <button
            type="button"
            aria-expanded={aberta === i}
            aria-describedby={aberta === i ? `nota-${i}` : undefined}
            onMouseEnter={() => setAberta(i)}
            onFocus={() => setAberta(i)}
            onBlur={() => setAberta(null)}
            onClick={() => setAberta(aberta === i ? null : i)}
            className={`flex max-w-[11rem] cursor-pointer items-center gap-1 rounded-full border px-3 py-1 text-apoio font-semibold transition-colors ${
              aberta === i ? "border-primaria bg-primaria-suave text-primaria-forte" : "border-transparent bg-superficie text-texto-sub hover:border-primaria"
            }`}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className="h-3 w-3 shrink-0" aria-hidden="true">
              <path d="m11.25 11.25.041-.02a.75.75 0 0 1 1.063.852l-.708 2.836a.75.75 0 0 0 1.063.853l.041-.021M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9-3.75h.008v.008H12V8.25Z" />
            </svg>
            <span className="truncate">{n.rotulo}</span>
          </button>
          {aberta === i && (
            <span
              role="tooltip"
              id={`nota-${i}`}
              className="absolute bottom-full left-0 z-30 mb-2 block w-80 max-w-full rounded-controle bg-superficie p-3 shadow-camada text-apoio leading-relaxed font-normal text-texto-2 normal-case"
            >
              <span className="mb-1 block text-apoio font-bold tracking-rotulo text-primaria uppercase">{n.tipo}</span>
              {n.texto}
            </span>
          )}
        </span>
      ))}
    </div>
  );
}

/* Conteúdo de célula do TMin: itens "– a · – b" (ou "→ a; · → b") viram lista; o resto fica como texto. */
// lista: a coluna tem marcadores em alguma linha, então o texto de um item só também vira lista.
const temMarcadores = (texto) => /(^|·\s*)[–→]\s/.test((texto ?? "").trim());
function TextoCelula({ texto, lista = false }) {
  const s = (texto ?? "").trim();
  if (!temMarcadores(s) && !(lista && s && !vazio(s))) return s;
  const itens = s.split(/\s*·\s*/).map((x) => x.replace(/^[–→]\s*/, "").replace(/;$/, "")).filter(Boolean);
  if (itens.length < 2 && !lista) return itens[0] ?? s;
  return (
    <ul className="space-y-1">
      {itens.map((x) => (
        <li key={x} className="flex gap-2"><span aria-hidden="true" className="mt-2 h-1 w-1 shrink-0 rounded-full bg-primaria" />{x}</li>
      ))}
    </ul>
  );
}

/* Matriz cruzada (SWOT) no celular: um cartão por quadrante externo (Oportunidades, Ameaças) e um por
   quadrante interno (Forças, Fraquezas), com os pontos em lista e as ações cruzadas abaixo, cada uma com o rótulo. */
/* Unidade da premissa ("Ticket médio (R$)") levada a cada valor: R$ 80,67, 4,90 h, 6,40 pessoas/h. */
const UNIDADE_PREMISSA = { h: (v) => `${v} h`, "pessoas por hora": (v) => `${v} pessoas/h`, "por mês": (v) => `${v}/mês`, "R$ por m² ao mês": (v) => `R$ ${v}/m²` };
function comUnidade(v, u) {
  if (!u || /%$/.test(v) || !ehNumero(v)) return v;
  if (UNIDADE_PREMISSA[u]) return UNIDADE_PREMISSA[u](v);
  if (/^R\$/.test(u)) return `R$ ${v}`;
  if (/^%/.test(u)) return `${v}%`;
  return `${v} ${u}`;
}

/* Premissas da análise de sensibilidade (Quadro 19) no celular: o ID e a premissa em letra de forma na mesma
   linha, o código logo abaixo, os três cenários com a unidade no valor e a amplitude no VPL em barra. */
function PremissasCelular({ t }) {
  const col = (re) => t.colunas.findIndex((c) => re.test(c));
  const [iPrem, iCod, iAmp] = [col(/^premissa/i), col(/^código/i), col(/^amplitude/i)];
  const cenarios = ["Pessimista", "Provável", "Otimista"].map((r) => [r, col(new RegExp(`^${r}`, "i"))]);
  const max = Math.max(...t.linhas.map((l) => valorDe(l[iAmp]) ?? 0));
  return (
    <ul className="space-y-2">
      {t.linhas.map((l) => {
        const u = (l[iPrem] ?? "").match(/\(([^)]*)\)\s*$/)?.[1];
        const premissa = (l[iPrem] ?? "").replace(/\s*\([^)]*\)\s*$/, "");
        return (
          <li key={l[0]} className="rounded-card border border-borda-forte bg-superficie p-4">
            <div className="flex items-baseline gap-3">
              <span className="font-display text-subtitulo font-bold text-primaria-forte">{l[0]}</span>
              <span className="min-w-0 text-apoio font-bold tracking-rotulo text-texto-2 uppercase">{premissa}</span>
            </div>
            <dl className="mt-2 space-y-2 text-apoio">
              <div className="flex items-center justify-between gap-4">
                <dt className="font-bold tracking-rotulo text-texto-sub uppercase">{t.colunas[iCod]}</dt>
                <dd className="flex flex-wrap justify-end gap-1">{(l[iCod] ?? "").split(/\s*\+\s*/).filter(Boolean).map((c) => <SeloValor key={c} texto={c} />)}</dd>
              </div>
              {cenarios.map(([r, j]) => (
                <div key={r} className={`flex items-center justify-between gap-4 ${r === "Provável" ? "-mx-3 rounded-full bg-selo-suave px-3 py-1" : ""}`}>
                  <dt className="font-bold tracking-rotulo text-texto-sub uppercase">{t.colunas[j]}</dt>
                  <dd className="shrink-0 font-bold text-texto">{comUnidade(l[j], u)}</dd>
                </div>
              ))}
              <div>
                <dt className="font-bold tracking-rotulo text-texto-sub uppercase">{t.colunas[iAmp]}</dt>
                <dd className="mt-1 font-bold text-texto"><CelulaBarra conteudo={l[iAmp]} fracao={max > 0 ? (valorDe(l[iAmp]) ?? 0) / max : null} /></dd>
              </div>
            </dl>
          </li>
        );
      })}
    </ul>
  );
}

function MatrizCelular({ t }) {
  const cartoes = [];
  const ls = t.linhas;
  for (let i = 0; i < ls.length; i++) {
    const l = ls[i];
    if (!(l[0] ?? "").trim()) {
      l.slice(1).forEach((c, k) => cartoes.push({ titulo: t.colunas[k + 1], pontos: c, acoes: [] }));
    } else if (l.slice(1).every((c) => (c ?? "").length <= 20) && ls[i + 1]) {
      const prox = ls[++i];
      cartoes.push({ titulo: l[0], pontos: prox[0], acoes: l.slice(1).map((r, k) => ({ rotulo: r, texto: prox[k + 1] })) });
    }
  }
  return (
    <ul className="space-y-2">
      {cartoes.map((c) => (
        <li key={c.titulo} className="rounded-card border border-borda-forte bg-superficie p-4">
          <div className="font-display text-subtitulo font-bold text-primaria-forte uppercase">{c.titulo}</div>
          <div className="mt-2 text-apoio text-texto-2"><TextoCelula texto={c.pontos} /></div>
          {c.acoes.length > 0 && (
            <dl className="mt-3 space-y-2 text-apoio">
              {c.acoes.map((a) => (
                <div key={a.rotulo}>
                  <dt className="font-bold tracking-rotulo text-texto-sub uppercase">{a.rotulo}</dt>
                  <dd className="mt-1 text-texto-2">{a.texto}</dd>
                </div>
              ))}
            </dl>
          )}
        </li>
      ))}
    </ul>
  );
}

/* Matriz cruzada (SWOT) no desktop: grade 3 × 3 de cartões no lugar da tabela. Na linha de cima, os pontos
   externos (Oportunidades, Ameaças); na coluna da esquerda, os internos (Forças, Fraquezas); no cruzamento, as
   ações de cada par (FO, FA, DO, DA). Os cartões de pontos vêm em roxo claro; os de ações, em branco. */
function MatrizDesktop({ t }) {
  const ls = t.linhas;
  const topo = ls.find((l) => !(l[0] ?? "").trim());
  const internos = [];
  for (let i = 0; i < ls.length; i++) {
    const l = ls[i];
    if ((l[0] ?? "").trim() && l.slice(1).every((c) => (c ?? "").length <= 20) && ls[i + 1]) {
      const prox = ls[++i];
      internos.push({ titulo: l[0], pontos: prox[0], acoes: l.slice(1).map((r, k) => ({ rotulo: r, texto: prox[k + 1] })) });
    }
  }
  const externos = t.colunas.slice(1);
  const ponto = "rounded-card border border-primaria-linha bg-primaria-suave p-4";
  const titulo = "font-display text-apoio font-bold tracking-rotulo text-primaria-forte uppercase";
  return (
    <div className="grid gap-2 text-apoio" style={{ gridTemplateColumns: `minmax(14rem, 1fr) repeat(${externos.length}, minmax(0, 1.4fr))` }}>
      <div className="flex items-end p-4 text-apoio font-semibold text-texto-sub">{t.colunas[0].replace(/\s*\\\s*/, " × ")}</div>
      {externos.map((e, k) => (
        <div key={e} className={ponto}>
          <div className={titulo}>{e}</div>
          <div className="mt-2 text-texto-2"><TextoCelula texto={topo?.[k + 1]} lista /></div>
        </div>
      ))}
      {internos.map((r) => [
        <div key={r.titulo} className={ponto}>
          <div className={titulo}>{r.titulo}</div>
          <div className="mt-2 text-texto-2"><TextoCelula texto={r.pontos} lista /></div>
        </div>,
        ...r.acoes.map((a) => (
          <div key={r.titulo + a.rotulo} className="rounded-card border border-borda-card bg-superficie p-4">
            <div className="font-semibold tracking-rotulo text-texto-sub uppercase">{a.rotulo}</div>
            <p className="mt-2 leading-relaxed text-texto-2">{a.texto}</p>
          </div>
        )),
      ])}
    </div>
  );
}

const vazio = (c) => !c || /^(-|–|n\.a\.)$/.test(c.trim());
/* "5.742,28" → 5742.28; "(23.276,35)" e "−611,96" → negativos; texto → null. */
function valorDe(c) {
  if (vazio(c) || !ehNumero(c.replace(/^\((.*)\)$/, "$1"))) return null;
  const neg = /^\(.*\)$/.test(c.trim()) || /^[-−]/.test(c.trim());
  const v = numero(c.replace(/[()−-]/g, ""));
  return Number.isNaN(v) ? null : neg ? -v : v;
}
const TOTAL = /^(Total|Receita bruta|LAJIDA|EBITDA|Subtotal|Margem de contribuição|Resultado operacional|Lucro líquido|Fluxo de caixa$|Custos (fixos|variáveis)$|Carga sobre)/i;
// Rótulos de coluna encurtados na exibição (o dado do TMin fica como está).
const RENOMEAR = { "Custo mensal com encargos": "Custo mensal" };
// Ajustes por tabela nos cartões do celular: ordem dos campos, linhas de grupo fora e nota visível abaixo.
const ORDEM_CELULAR = { "Quadro 13": [0, 1, 3, 2] };
const SEM_GRUPOS_CELULAR = new Set(["Quadro 17"]);
const NOTA_VISIVEL = { "Quadro 13": "Os custos mensais já incluem os encargos." };
const CENARIO = /^(pessimista|provável|otimista|p10|mediana|p90)$/i;
const SEM_BARRA = /^(id|código|posição|gatilho|pessoas)$|seção|depende/i;
const CODIGO = /^[A-Z]\d{1,2}\.?( \+ [A-Z]\d{1,2})*$/;
const unidade = (t) => (t ?? "").match(/\(([^)]*)\)\s*$/)?.[1];

/* Tabela do TMin (tabelas.json), lida pelos dados: cada coluna vira texto, número, barra (proporção e contagem
   na mesma unidade), mapa de calor (cenários lado a lado), selo (códigos e níveis), marca (cronograma) ou
   série (anos, com minigráfico). A frase de conclusão vem de conclusoes-tabelas.json ou do bloco. */
// semGrupos: tira as linhas de grupo (os órgãos do Quadro 17); colunasIguais: mesma largura para todas as colunas;
// ultimaColuna: rótulo da coluna que vai para o fim, só na tabela do desktop.
function TabelaTMin({ id, titulo, destacar = [], mostrarTitulo = true, ate, conclusao, semGrupos = false, colunasIguais = false, larguras, ultimaColuna }) {
  const t = tabelas[id];
  if (!t) return <Indisponivel oque="Esta tabela" />;
  const n = t.colunas.length;
  const ehGrupo = (l) => n > 1 && (l[0] ?? "").trim() && l.slice(1).every(vazio) && !l.slice(1).some((c) => (c ?? "").trim());
  const todas = ate ? t.linhas.slice(0, ate) : t.linhas;
  const brutas = semGrupos ? todas.filter((l) => !ehGrupo(l)) : todas;
  const grupos = brutas.filter(ehGrupo).length >= 2;
  const tipoLinha = (l) => (grupos && ehGrupo(l) ? "grupo" : TOTAL.test((l[0] ?? "").trim()) ? "total" : "normal");
  const comuns = brutas.filter((l) => tipoLinha(l) === "normal");
  // Linhas em unidades diferentes ("(R$)", "(pessoas por hora)") não admitem barra por coluna.
  const misturada = new Set(comuns.map((l) => unidade(l[0]) ?? unidade(l[1])).filter(Boolean)).size > 1;

  const base = t.colunas.map((rotulo, j) => {
    const cel = comuns.map((l) => (l[j] ?? "").trim()).filter((c) => !vazio(c));
    const numerica = cel.length > 0 && cel.filter((c) => ehNumero(c.replace(/^\((.*)\)$/, "$1"))).length / cel.length >= 0.6;
    const marca = cel.length > 0 && cel.every((c) => c === "■");
    const longa = comuns.reduce((s, l) => s + (l[j] ?? "").length, 0) / Math.max(1, comuns.length) > 45;
    const curtos = cel.every((c) => c.length <= 12);
    const selo = !numerica && !marca && cel.length >= 2 && curtos && (cel.every((c) => CODIGO.test(c)) || (j > 0 && new Set(cel).size <= 5 && cel.some((c) => /^(alt|méd|baix|sim|não)/i.test(c))));
    return { rotulo, numerica, marca, longa, selo, cel };
  });
  const cenarios = base.filter((c) => c.numerica && CENARIO.test(c.rotulo.trim())).length >= 3;
  const anos = base.filter((c) => c.numerica && /^Ano \d+$/.test(c.rotulo.trim())).length >= 4;

  const tituloBase = titulo ?? t.titulo;
  const uni = (x) => (x ?? "").match(/\s*\((R\$|%)\)\s*$/)?.[1];
  const semUni = (x) => RENOMEAR[(x ?? "").replace(/\s*\((R\$|%)\)\s*$/, "")] ?? (x ?? "").replace(/\s*\((R\$|%)\)\s*$/, "");
  const colunas = base.map((c, j) => {
    let tipo = "texto";
    if (c.marca) tipo = "marca";
    else if (c.selo) tipo = "selo";
    else if (c.numerica && j > 0) {
      const valores = comuns.map((l) => valorDe(l[j])).filter((v) => v != null);
      if (cenarios && CENARIO.test(c.rotulo.trim())) tipo = "numero";
      else if (anos && /^Ano \d+$/.test(c.rotulo.trim())) tipo = "serie";
      else if (!SEM_BARRA.test(c.rotulo) && (!misturada || unidade(c.rotulo)) && valores.length >= 3 && valores.every((v) => v >= 0)) tipo = "barra";
      else tipo = "numero";
    }
    // Faixas "X a Y" e as colunas "Depende de" e "Seção" ficam centradas.
    const faixa = c.cel.length > 0 && c.cel.filter((x) => /^\S+ a \S+$/.test(x)).length / c.cel.length >= 0.6;
    const centro = (j > 0 && (faixa || /^(depende|seção)/i.test(c.rotulo.trim()))) || /^posição$/i.test(c.rotulo.trim());
    return { rotulo: semUni(c.rotulo), tipo, longa: c.longa, alinhar: centro ? "centro" : undefined, percentual: tipo === "barra" && uni(c.rotulo) === "%" };
  });

  // Unidades R$ e %: saem do título da tabela, do cabeçalho da coluna e do rótulo da linha e vão para cada valor.
  // A unidade da linha vale sobre a da coluna, que vale sobre a do título.
  const reais = (c, j, l) => {
    const v = (c ?? "").trim();
    const u = j === 0 ? null : uni(l[0]) ?? uni(t.colunas[j]) ?? uni(tituloBase);
    if (!u) return j === 0 ? semUni(v) : v;
    const neg = v.match(/^\((.*)\)$/); // negativo contábil: (6.075,13) vira (R$ 6.075,13)
    const n = neg ? neg[1] : v;
    if (!ehNumero(n) || /%$/.test(n)) return v;
    const f = u === "%" ? `${n}%` : `R$ ${n}`;
    return neg ? `(${f})` : f;
  };
  const comMarcadores = t.colunas.map((_, j) => brutas.some((l) => temMarcadores(l[j])));
  const montadas = brutas.map((l, i) => ({
    tipo: tipoLinha(l),
    marcada: destacar.includes(i) || destacar.includes(l[0]) || destacar.includes(l[1]),
    celulas: l.map((c, j) => ({
      texto: reais(c, j, l),
      valor: colunas[j].tipo === "texto" ? null : valorDe(c),
      conteudo: colunas[j].tipo === "texto" ? <TextoCelula texto={reais(c, j, l)} lista={j > 0 && comMarcadores[j]} /> : reais(c, j, l),
    })),
  }));
  const linhas = compor(montadas, colunas);
  const matriz = /\\/.test(t.colunas[0] ?? "");
  const ordenavel = !grupos && !linhas.some((l) => l.tipo === "total") && linhas.length >= 4 && colunas.some((c) => ["barra", "calor", "selo", "numero"].includes(c.tipo)) && !colunas.some((c) => c.tipo === "marca" || c.tipo === "serie");

  return (
    <Reveal>
      <figure>
        {mostrarTitulo && (
          <figcaption className="mb-2 text-apoio font-semibold text-texto-2">
            <span className="text-primaria">{id}</span> · {semUni(tituloBase)}
          </figcaption>
        )}
        {matriz ? (
          <>
            <div className="hidden sm:block"><MatrizDesktop t={t} /></div>
            <div className="sm:hidden"><MatrizCelular t={t} /></div>
          </>
        ) : (
        <TabelaVisual
          colunas={colunas} linhas={linhas} ordenavel={ordenavel} conclusao={conclusao ?? CONCLUSOES[id]}
          celular={/\\/.test(t.colunas[0] ?? "") ? <MatrizCelular t={t} /> : id === "Quadro 19" ? <PremissasCelular t={t} /> : undefined}
          ordemCelular={ORDEM_CELULAR[id]} semGruposNoCelular={SEM_GRUPOS_CELULAR.has(id)} nota={NOTA_VISIVEL[id]}
          colunasIguais={colunasIguais} larguras={larguras} ordemDesktop={ultimaColuna ? ordemComUltima(colunas, ultimaColuna) : undefined}
        />
        )}
        <Notas nota={t.nota} fonte={t.fonte} />
      </figure>
    </Reveal>
  );
}

/* Participação em % com linhas de total que abrem cada grupo (Receita bruta, depois os seus itens): os itens vão do
   maior para o menor percentual, cada um num tom da escala purple (o menor em 300, os outros subindo: 400, 500...),
   e a barra do total é a soma das barras dos itens, do tom mais escuro ao mais claro. Total sem itens (Margem de
   contribuição) leva barra única em purple-700. */
function compor(linhas, colunas) {
  const j = colunas.findIndex((c) => c.percentual);
  const primeira = linhas.find((l) => l.tipo !== "grupo");
  if (j < 0 || primeira?.tipo !== "total") return linhas;
  const saida = [];
  for (let i = 0; i < linhas.length; ) {
    const l = linhas[i++];
    if (l.tipo !== "total") { saida.push(l); continue; }
    const itens = [];
    while (i < linhas.length && linhas[i].tipo === "normal") itens.push(linhas[i++]);
    const v = (x) => x.celulas[j]?.valor ?? 0;
    itens.sort((a, b) => v(b) - v(a));
    const tom = (k) => Math.min(950, 300 + 100 * (itens.length - 1 - k));
    const comTom = itens.map((x, k) => ({ ...x, celulas: x.celulas.map((c, jj) => (jj === j ? { ...c, tom: tom(k) } : c)) }));
    const segmentos = itens.length
      ? itens.map((x, k) => ({ fracao: Math.max(0, v(x)) / 100, tom: tom(k) }))
      : [{ fracao: Math.max(0, v(l)) / 100, tom: 700 }];
    saida.push({ ...l, celulas: l.celulas.map((c, jj) => (jj === j ? { ...c, segmentos } : c)) }, ...comTom);
  }
  return saida;
}

const ordemComUltima = (colunas, rotulo) => {
  const k = colunas.findIndex((c) => c.rotulo.trim().toLowerCase() === rotulo.trim().toLowerCase());
  const idx = colunas.map((_, j) => j);
  return k < 0 ? idx : [...idx.filter((j) => j !== k), k];
};

/* Barras horizontais, de uma tabela do TMin (id + colunas) ou de dados em linha. */
function Barras({ b }) {
  let dados = b.dados;
  if (!dados) {
    const t = tabelas[b.id];
    dados = t.linhas
      .filter((l) => !(b.excluir ?? []).includes(l[b.rotulo]))
      .map((l, i) => ({ rotulo: b.rotulos?.[i] ?? l[b.rotulo], valor: numero(l[b.valor]), texto: l[b.valor] }));
    if (b.ate) dados = dados.slice(0, b.ate);
  }
  const dest = new Set(b.destacar ?? []);
  const formatar = (v) => v.toLocaleString("pt-BR", { maximumFractionDigits: b.decimais ?? 0 });
  const altura = dados.length * 34 + 16;
  return (
    <Reveal>
      <Cartao className="p-6">
        {b.titulo && (
          <h3 className="font-display text-corpo font-bold text-texto">
            {b.titulo}
            {b.descricao && !b.secao && <Explicacao texto={b.descricao} titulo="Como ler" rotuloAcessivel="Como ler este gráfico" className="ml-2 -my-1" />}
          </h3>
        )}
        <div className="mt-3" style={{ height: altura }} role="img" aria-label={b.titulo}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados} layout="vertical" margin={{ top: 0, right: 64, bottom: 0, left: 0 }}>
              <XAxis type="number" hide domain={[0, "dataMax"]} />
              <YAxis
                type="category" dataKey="rotulo" width={b.larguraRotulo ?? 150} axisLine={false} tickLine={false}
                tick={eixo}
              />
              <Tooltip
                cursor={{ fill: "var(--color-suave)" }}
                content={<Dica formatar={(p) => [p.rotulo, `${b.legenda ?? "Valor"}: ${formatar(p.valor)}${b.unidade ?? ""}`]} />}
              />
              <Bar dataKey="valor" radius={[0, 4, 4, 0]} barSize={20} isAnimationActive={false}>
                {dados.map((d) => (
                  <Cell key={d.rotulo} fill={dest.size === 0 || dest.has(d.rotulo) ? "var(--primaria)" : "var(--serie-1)"} />
                ))}
                <LabelList
                  dataKey="valor" position="right" fontSize={eixo.fontSize} fill="var(--color-texto)"
                  formatter={(v) => `${formatar(v)}${b.unidade ?? ""}`}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        {b.fonte && <p className="mt-2 text-apoio leading-snug text-texto-sub">{b.fonte}</p>}
      </Cartao>
    </Reveal>
  );
}

/* QR code do site: só em telas grandes (na tela do celular, o próprio site já está aberto). */
function QrCode() {
  return (
    <Reveal className="hidden lg:block">
      <Cartao tom="areia" className="flex items-center gap-6 p-6">
        <div className="shrink-0 rounded-controle bg-superficie p-3">
          <QRCodeSVG value={META.url} size={TAMANHO_QR} bgColor="var(--qr-fundo)" fgColor="var(--qr-tinta)" level="M" title="QR code do site da apresentação" />
        </div>
        <div className="min-w-0">
          <h3 className="font-display text-corpo font-bold text-texto">{QRCODE.titulo}</h3>
          {QRCODE.texto && <p className="mt-1 text-apoio leading-relaxed text-texto-sub">{QRCODE.texto}</p>}
          <a href={META.url} className="mt-2 inline-block text-apoio font-semibold break-all text-primaria hover:underline">
            {META.url}
          </a>
        </div>
      </Cartao>
    </Reveal>
  );
}

function Lista({ b }) {
  return (
    <Reveal>
      <Cartao className="p-6">
        {b.titulo && <p className="text-apoio font-semibold tracking-rotulo text-primaria uppercase">{b.titulo}</p>}
        <ul className="mt-3 space-y-3">
          {b.itens.map((t) => (
            <li key={t} className="flex items-start gap-3 text-apoio leading-relaxed text-texto-2">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-primaria" />
              <span>{t}</span>
            </li>
          ))}
        </ul>
      </Cartao>
    </Reveal>
  );
}

function Cartoes({ b }) {
  const cols = b.colunas ?? 3;
  const grade = { 1: "", 2: "sm:grid-cols-2", 3: "sm:grid-cols-2 lg:grid-cols-3", 4: "sm:grid-cols-2 lg:grid-cols-4", 5: "sm:grid-cols-2 lg:grid-cols-5" }[cols];
  const centro = b.centralizar ? "text-center" : "";
  if (b.itens.some((c) => c.selo))
    return (
      <div className={`grid gap-4 ${grade}`}>
        {b.itens.map((c, i) => (
          /* Cartão com selo: quadrado roxo à esquerda (B1, (i)...), título, linha de fontes,
             texto e etiqueta opcional no canto. */
          <Cartao key={c.titulo ?? i} className="flex h-full flex-col gap-2 p-4 md:flex-row md:items-stretch md:gap-4 md:p-6">
            <span className="hidden min-h-16 w-24 shrink-0 items-center justify-center rounded-controle bg-primaria px-1 text-center text-apoio font-bold text-sobre-primaria md:flex">{c.selo}</span>
            <div className="min-w-0 flex-1">
              {/* No celular o selo vira um código pequeno ao lado do título, e o texto ocupa a largura toda. */}
              <div className="flex items-center gap-2">
                {/* Selo que cobre vários blocos (B1 a B5) vem cheio, em roxo; os demais, em roxo claro com borda. */}
                <span className={`inline-flex shrink-0 items-center justify-center rounded-card border border-primaria p-3 text-apoio leading-none font-bold whitespace-nowrap md:hidden ${/ a /.test(c.selo) ? "bg-primaria text-sobre-primaria" : "bg-primaria-suave text-primaria"}`}>{c.selo}</span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-1 md:gap-3">
                    <h3 className="font-display text-corpo leading-snug font-bold text-texto">{c.titulo}</h3>
                    {c.etiqueta && <span className="shrink-0 text-apoio font-semibold text-primaria-forte">{c.etiqueta}</span>}
                  </div>
                  {c.subtitulo && <p className="text-apoio text-texto-sub">{c.subtitulo}</p>}
                </div>
              </div>
              {c.texto && <p className="mt-2 text-apoio leading-relaxed text-texto-2"><Rico>{c.texto}</Rico></p>}
            </div>
          </Cartao>
        ))}
      </div>
    );

  // Cada cartão ocupa as linhas da grade do grupo (subgrid): etiqueta, título, texto e extras ficam
  // alinhados entre os cartões vizinhos. Só entram as linhas que algum cartão do grupo usa.
  const usa = { rotulo: b.itens.some((c) => c.rotulo), titulo: b.itens.some((c) => c.titulo), texto: b.itens.some((c) => c.texto) };
  const extras = b.itens.some((c) => c.nota || c.lista || c.destaque);
  // Selo curto (B1, (iii), 2.1) fica ao lado do título, na mesma linha.
  const lado = usa.rotulo && usa.titulo && !b.centralizar && b.itens.every((c) => !c.rotulo || c.rotulo.length <= 10);
  const linhas = usa.rotulo + usa.titulo + usa.texto + extras - lado;
  const span = { 1: "row-span-1", 2: "row-span-2", 3: "row-span-3", 4: "row-span-4" }[linhas];
  return (
    <div className={`grid gap-4 ${grade}`}>
      {b.itens.map((c, i) => (
        <Cartao key={c.titulo ?? `${c.rotulo}-${i}`} href={c.aba ? `#${c.aba}` : undefined} rotulo={c.aba ? `Ir para ${c.titulo}` : undefined} className={`${span} grid grid-rows-subgrid gap-y-2 p-6 ${centro}`}>
          {lado && (
            <div className="flex items-center gap-3 self-center">
              {c.rotulo && <span className="shrink-0 rounded-full bg-selo px-2 py-1 text-apoio font-bold tracking-wide text-sobre-destaque">{c.rotulo}</span>}
              {c.rotulo && c.explicacao && <DicaTermo rotulo={c.rotulo} explicacao={c.explicacao} />}
              <h3 className="font-display text-corpo leading-snug font-bold text-texto">{c.titulo}</h3>
            </div>
          )}
          {usa.rotulo && !lado && (
            <span className={`self-center ${c.rotulo ? "inline-flex items-center" : ""} ${b.centralizar || b.estilo === "contorno" ? "justify-center" : ""}`}>
              {c.rotulo && (b.estilo === "contorno"
                ? <span className="mx-auto rounded-full border border-primaria bg-primaria-suave px-3 py-1 text-apoio font-semibold text-primaria">{c.rotulo}</span>
                : <span className="rounded-full bg-selo px-2 py-1 text-apoio font-bold tracking-wide text-sobre-destaque">{c.rotulo}</span>)}
              {c.rotulo && <DicaTermo rotulo={c.rotulo.replace(/^[×=+]\s*/, "")} explicacao={c.explicacao} />}
            </span>
          )}
          {usa.titulo && !lado && (
            <h3 className={`self-center font-display leading-snug font-bold text-texto ${b.centralizar ? "text-numero-chave" : "text-corpo"}`}>
              {c.titulo && (b.centralizar ? <ValorGrande valor={c.titulo} /> : c.titulo)}
            </h3>
          )}
          {usa.texto && <p className="self-start text-apoio leading-relaxed text-texto-2">{c.texto && <Rico>{c.texto}</Rico>}</p>}
          {extras && (
            <div className="self-start">
              {c.nota && <Explicacao texto={c.nota} titulo="Nota" rotuloAcessivel="Nota do cartão" />}
            {c.lista && (
              <ul className="mt-3 space-y-2">
                {c.lista.map((t) => {
                  // Item que começa por "(i)", "(ii)"... usa o próprio numeral como marcador.
                  const m = t.match(/^(\([ivxlc]+\)|OE\d+)\s*(.*)$/);
                  return (
                    <li key={t} className="flex items-start gap-3 text-apoio leading-relaxed text-texto-2">
                      {m ? <span className="shrink-0 font-bold text-primaria">{m[1]}</span> : <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-primaria" />}
                      <span>{m ? m[2] : t}</span>
                    </li>
                  );
                })}
              </ul>
            )}
              {c.destaque && <p className="mt-2 text-apoio font-semibold text-primaria">{c.destaque}</p>}
            </div>
          )}
        </Cartao>
      ))}
    </div>
  );
}

/* Chamada de destaque: roxo escuro com textura na faixa da direita; a primeira frase em tamanho de título e
   negrito, o resto menor e em roxo claro, para a conclusão saltar antes da explicação. */
function Chamada({ b }) {
  const m = b.texto.match(/^(.+?[.!?:])\s+(.+)$/s);
  const [frase, resto] = m ? [m[1], m[2]] : [b.texto, null];
  return (
    <div className="relative overflow-hidden rounded-card bg-destaque p-6 sm:p-8">
      <span aria-hidden="true" className="pointer-events-none absolute inset-y-0 right-0 w-2/5" style={{ backgroundImage: "var(--textura-destaque)" }} />
      <div className="relative max-w-(--largura-leitura)">
        {b.rotulo && <p className="mb-2 text-apoio font-semibold tracking-rotulo text-sobre-destaque-2 uppercase">{b.rotulo}</p>}
        <p className="font-display text-titulo font-bold text-sobre-destaque">{frase}</p>
        {resto && <p className="mt-2 text-corpo text-sobre-destaque-2">{resto}</p>}
      </div>
    </div>
  );
}

/* Conceitos do plano, por capítulo: um cartão por capítulo, com o rótulo em letra de forma roxa e, abaixo,
   cada conceito em título grande e os autores em texto de apoio. */
function Conceitos({ b }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {b.grupos.map((g) => (
        <Reveal key={g.rotulo}>
          <Cartao className="h-full p-6">
            <p className="text-apoio font-semibold tracking-rotulo text-primaria uppercase">{g.rotulo}</p>
            <ul className="mt-3 space-y-3">
              {g.itens.map((c) => (
                <li key={c.titulo}>
                  <h3 className="font-display text-titulo leading-tight font-bold text-texto">{c.titulo}</h3>
                  <p className="text-apoio text-texto-sub">{c.autores}</p>
                </li>
              ))}
            </ul>
          </Cartao>
        </Reveal>
      ))}
    </div>
  );
}

function Passos({ b }) {
  return (
    <ol className="space-y-2">
      {b.itens.map((p, i) => (
        <Reveal key={p.titulo}>
          <li className="flex gap-4 rounded-card border border-borda-card bg-superficie p-6">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primaria text-apoio font-bold text-sobre-primaria">
              {String(i).padStart(2, "0")}
            </span>
            <div className="min-w-0">
              <h3 className="font-display text-corpo font-bold text-texto">{p.titulo}</h3>
              <p className="mt-1 text-apoio leading-relaxed text-texto-2">{p.texto}</p>
            </div>
          </li>
        </Reveal>
      ))}
    </ol>
  );
}

function Abas({ b }) {
  const [ativa, setAtiva] = useState(b.itens[0].id);
  const item = b.itens.find((i) => i.id === ativa) ?? b.itens[0];
  return (
    <div>
      <div className="mb-4 overflow-x-auto pb-1">
        <Pilulas opcoes={b.itens.map((i) => ({ id: i.id, rotulo: i.rotulo }))} valor={ativa} aoMudar={setAtiva} rotulo={b.titulo ?? "Abas"} />
      </div>
      <div key={ativa} className="space-y-6 animate-entrar">
        {item.blocos.map((x, i) => <Bloco key={i} b={x} />)}
      </div>
    </div>
  );
}

/* Botões para baixar o texto, o white paper e as planilhas. Os arquivos e o índice saem de
   scripts/copiar_downloads.py, que roda antes do dev e do build; o que falta na máquina fica desativado. */
/* Índice dos arquivos: o embutido no build e, ao abrir a página, o publicado em downloads/indice.json,
   que a sincronização automática (scripts/sincronizar_downloads.sh) troca sem refazer o site. */
function useDownloads() {
  const [d, setD] = useState(downloadsEmbutidos);
  useEffect(() => {
    let vivo = true;
    fetch(`${import.meta.env.BASE_URL}downloads/indice.json?t=${Date.now()}`, { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (vivo && j?.trabalho && j?.planilhas) setD(j); })
      .catch(() => {});
    return () => { vivo = false; };
  }, []);
  return d;
}

const tamanho = (b) => (b >= 1048576 ? `${(b / 1048576).toFixed(1).replace(".", ",")} MB` : `${Math.round(b / 1024)} KB`);

function IconeBaixar() {
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 3v12m0 0-4.5-4.5M12 15l4.5-4.5M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" />
    </svg>
  );
}

function BotaoBaixar({ d, destaque }) {
  const base = "flex h-full items-center gap-3 rounded-controle border px-3 py-2 text-left transition-colors";
  const conteudo = (
    <>
      <span className="min-w-0 flex-1">
        <span className="block text-apoio leading-snug font-semibold">{d.rotulo}</span>
        <span className={`block text-apoio leading-snug ${destaque ? "text-sobre-primaria/80" : "text-texto-sub"}`}>
          {d.arquivo ? `${d.detalhe} · ${d.formato} · ${tamanho(d.tamanho)}` : "Indisponível nesta versão do site"}
        </span>
      </span>
      {d.arquivo && <IconeBaixar />}
    </>
  );
  if (!d.arquivo)
    return <span aria-disabled="true" className={`${base} cursor-not-allowed border-borda bg-suave text-texto-sub opacity-60`}>{conteudo}</span>;
  return (
    <a
      href={`${import.meta.env.BASE_URL}${d.arquivo}`}
      download
      className={`${base} ${destaque ? "border-primaria-forte bg-primaria text-sobre-primaria hover:bg-primaria-forte" : "border-borda-card bg-superficie text-texto hover:border-primaria hover:text-primaria"}`}
    >
      {conteudo}
    </a>
  );
}

/* Arquivos do trabalho para baixar: o texto e o white paper em destaque, depois as planilhas, numa grade só. */
function Downloads() {
  const downloads = useDownloads();
  return (
    <Reveal>
      <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
        {downloads.trabalho.map((d) => <BotaoBaixar key={d.rotulo} d={d} destaque />)}
        {downloads.planilhas.map((d) => <BotaoBaixar key={d.rotulo} d={d} />)}
      </div>
    </Reveal>
  );
}

/* QR code e arquivos para baixar num cartão só (seção Agenda). Em telas grandes o QR fica à esquerda;
   no celular, o título abre o cartão e o QR fica no pé. */
function ItemBaixar({ d }) {
  const base = "flex items-center gap-3 rounded-controle border py-2 pr-2 pl-4 text-left transition-colors";
  const conteudo = (
    <>
      <span className="min-w-0 flex-1">
        <span className="block text-apoio leading-snug font-semibold text-texto">{d.rotulo}</span>
        <span className="block text-apoio leading-snug text-texto-sub">
          {d.arquivo ? `.${d.formato.toLowerCase()} · ${tamanho(d.tamanho)}` : "Indisponível nesta versão"}
        </span>
      </span>
      {d.arquivo && (
        <span aria-hidden="true" className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-primaria transition-colors group-hover:bg-primaria-suave">
          <Icone nome="ArrowDownTray" className="h-5 w-5" />
        </span>
      )}
    </>
  );
  if (!d.arquivo) return <span aria-disabled="true" className={`${base} cursor-not-allowed border-borda bg-suave opacity-60`}>{conteudo}</span>;
  return (
    <a href={`${import.meta.env.BASE_URL}${d.arquivo}`} download title={d.detalhe} aria-label={`Baixar ${d.rotulo} (${d.formato}, ${tamanho(d.tamanho)})`} className={`group ${base} border-borda bg-superficie hover:border-primaria`}>
      {conteudo}
    </a>
  );
}

function Acompanhe() {
  const downloads = useDownloads();
  return (
    <Reveal>
      <Cartao className="flex flex-col gap-4 p-6 lg:flex-row lg:items-center lg:gap-8">
        <h2 className="font-display text-titulo font-bold text-texto lg:hidden">Arquivos do trabalho</h2>
        <div className="hidden shrink-0 flex-col items-center gap-3 lg:flex">
          <div className="rounded-controle bg-(--qr-fundo) p-3">
            <QRCodeSVG value={META.url} size={TAMANHO_QR} bgColor="var(--qr-fundo)" fgColor="var(--qr-tinta)" level="M" title="QR code do site da apresentação" />
          </div>
          <a href={META.url} className="text-apoio font-semibold text-primaria hover:underline">{META.url.replace(/^https?:\/\//, "")}</a>
        </div>
        <div className="grid min-w-0 flex-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {[...downloads.trabalho, ...downloads.planilhas].map((d) => <ItemBaixar key={d.rotulo} d={d} />)}
        </div>
        {/* No celular o QR fica no pé do cartão, para passar o endereço a quem está perto. */}
        <div className="flex flex-col items-center gap-6 pt-2 lg:hidden">
          <div className="rounded-card bg-(--qr-fundo) p-1.5">
            <QRCodeSVG value={META.url} size={92} bgColor="var(--qr-fundo)" fgColor="var(--qr-tinta)" level="M" title="QR code do site da apresentação" />
          </div>
          <a href={META.url} className="text-apoio font-semibold text-primaria hover:underline">{META.url.replace(/^https?:\/\//, "")}</a>
        </div>
      </Cartao>
    </Reveal>
  );
}

export function Bloco({ b }) {
  switch (b.tipo) {
    case "downloads":
      return <Downloads b={b} />;
    case "qrcode":
      return <QrCode />;
    case "acompanhe":
      return <Acompanhe />;
    case "kpis":
      return (
        <div className={`grid gap-6 ${gradeCartoes(b.itens.length)}`}>
          {b.itens.map((k, i) => (
            <Kpi key={k.rotulo} {...k} destaque={k.destaque ?? (!b.itens.some((x) => x.destaque != null) && b.itens.length >= 3 && i === (b.itens.length >= 4 ? 2 : 1))} />
          ))}
        </div>
      );
    case "grafico": {
      const G = GRAFICOS[b.id];
      return G ? <G /> : <Indisponivel oque="Este gráfico" />;
    }
    case "faixa-vpl":
      return <FaixaVpl b={b} />;
    case "texto":
      return (
        <section>
          <Titulo titulo={b.titulo} descricao={b.descricao} />
          <div className="max-w-(--largura-leitura) space-y-3">
            {b.paragrafos.map((p) => (
              <p key={p} className="text-corpo leading-relaxed text-texto-2"><Rico>{p}</Rico></p>
            ))}
          </div>
          {b.nota && <Nota>{b.nota}</Nota>}
        </section>
      );
    case "titulo":
      return <Titulo titulo={b.titulo} descricao={b.descricao} />;
    case "chamada":
      return <Chamada b={b} />;
    case "lista":
      return (<section><Titulo titulo={b.titulo2} /><Lista b={b} /></section>);
    case "cartoes":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Cartoes b={b} /></section>);
    case "conceitos":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Conceitos b={b} /></section>);
    case "passos":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Passos b={b} /></section>);
    case "tabela":
      return (
        <section>
          <Titulo titulo={b.secao} descricao={b.descricao} />
          <TabelaTMin id={b.id} titulo={b.titulo} destacar={b.destacar} ate={b.ate} conclusao={b.conclusao} mostrarTitulo={b.mostrarTitulo !== false && !b.secao} semGrupos={b.semGrupos} colunasIguais={b.colunasIguais} larguras={b.larguras} ultimaColuna={b.ultimaColuna} />
          {b.nota && <Nota>{b.nota}</Nota>}
        </section>
      );
    case "barras":
      return (<section><Titulo titulo={b.secao} descricao={b.descricao} /><Barras b={b} /></section>);
    case "abas":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Abas b={b} /></section>);
    case "sanfona":
      return (
        <section>
          <Titulo titulo={b.titulo} descricao={b.descricao} />
          <div className="space-y-2">
            {b.itens.map((s, i) => (
              <Sanfona key={s.titulo} titulo={s.titulo} subtitulo={s.subtitulo} aberto={i === 0 && b.abrirPrimeiro}>
                <div className="space-y-4 p-6">{s.blocos.map((x, k) => <Bloco key={k} b={x} />)}</div>
              </Sanfona>
            ))}
          </div>
        </section>
      );
    case "grade":
      return (
        <div className="grid items-start gap-4 lg:grid-cols-2">
          {b.blocos.map((x, i) => <Bloco key={i} b={x} />)}
        </div>
      );
    default:
      return null;
  }
}
