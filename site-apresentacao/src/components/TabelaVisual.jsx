// Tabela de dados no padrão de ~/Codigos/_shared/tabelas-e-graficos.md: cabeçalho tingido, coluna principal em
// negrito, linha de total com borda, barra dentro da célula, mapa de calor, selos, minigráfico na linha,
// ordenação pelo cabeçalho, zebra e cabeçalho fixo acima de 20 linhas e, no celular, um cartão por linha.
//
// colunas: [{ rotulo, tipo }] com tipo "texto" | "numero" | "barra" | "calor" | "selo" | "marca" | "serie".
//   barra: fundo proporcional ao maior valor da coluna; calor: tom da primária pelo valor dentro da linha;
//   marca: célula preenchida (cronograma); serie: valores que alimentam a coluna de minigráfico.
// linhas: [{ celulas: [{ conteudo, valor, texto }], tipo: "normal" | "total" | "grupo", marcada }].
//   valor é o número da célula (ordenação, barra, calor, minigráfico); texto, a versão em texto (selo, ordenação).
import { createContext, useContext, useMemo, useState } from "react";
import { Icone } from "../icones";

const NIVEL = { alta: 3, alto: 3, forte: 3, sim: 3, "média": 2, "médio": 2, moderada: 2, moderado: 2, baixa: 1, baixo: 1, fraca: 1, fraco: 1, "não": 1 };
const nivel = (t) => NIVEL[String(t ?? "").trim().toLowerCase().split(/[\s,(]/)[0]];

/* Tabela dentro de sanfona: cabeçalho em roxo claro (purple-300) com texto escuro, em vez do roxo escuro. */
export const CabecalhoClaro = createContext(false);

/* Selo de valor codificado: nível alto em roxo escuro, médio em roxo claro, baixo e códigos em cinza escuro. */
export function SeloValor({ texto }) {
  if (texto == null || texto === "") return null;
  const n = nivel(texto);
  const tom = n === 3 ? "bg-selo text-sobre-destaque" : n === 2 ? "bg-primaria-suave text-primaria-forte" : "bg-selo-neutro text-sobre-destaque";
  return <span className={`inline-flex items-center rounded-full px-2 py-1 text-apoio leading-none font-semibold whitespace-nowrap ${tom}`}>{texto}</span>;
}

/* Tom do mapa de calor: de 8% a 80% da primária sobre a superfície; texto claro nos tons fortes. */
function estiloCalor(t) {
  if (t == null || Number.isNaN(t)) return undefined;
  const p = Math.round(8 + t * 72);
  return { backgroundColor: `color-mix(in srgb, var(--primaria) ${p}%, var(--superficie))`, color: p > 50 ? "var(--sobre-primaria)" : undefined };
}

/* Minigráfico de linha dos valores da série, com a linha do zero quando a série cruza o zero. */
function Minigrafico({ valores }) {
  const v = valores.filter((x) => x != null && !Number.isNaN(x));
  if (v.length < 2) return null;
  const L = 88, A = 28, M = 3;
  const min = Math.min(...v, 0), max = Math.max(...v, 0);
  const y = (x) => (max === min ? A / 2 : M + (A - 2 * M) * (1 - (x - min) / (max - min)));
  const pts = v.map((x, i) => [M + (i * (L - 2 * M)) / (v.length - 1), y(x)]);
  const ultimo = pts[pts.length - 1];
  return (
    <svg viewBox={`0 0 ${L} ${A}`} width={L} height={A} className="inline-block align-middle" role="img" aria-label="Evolução ao longo da série">
      {min < 0 && max > 0 && <line x1={0} x2={L} y1={y(0)} y2={y(0)} stroke="var(--borda-forte)" strokeDasharray="2 2" />}
      <polyline points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke="var(--primaria)" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
      <circle cx={ultimo[0]} cy={ultimo[1]} r="3" fill="var(--primaria)" />
    </svg>
  );
}

/* Barra dentro da célula: fundo proporcional ao valor, com o número por cima, centrado. `segmentos` troca a barra
   única por trechos em tons da escala purple ([{ fracao, tom }], tom 300 a 950), um depois do outro: a linha de
   total vira a soma das barras dos seus itens. Sob tom 500 ou mais escuro, o número fica em branco. */
export function CelulaBarra({ conteudo, fracao, segmentos }) {
  const trechos = segmentos ?? (fracao != null ? [{ fracao: Math.max(0.02, fracao) }] : []);
  let x = 0, tomMeio;
  for (const t of trechos) { if (x <= 0.5 && x + t.fracao > 0.5) tomMeio = t.tom; x += t.fracao; }
  x = 0;
  return (
    <span className="relative block min-w-24 overflow-hidden rounded-marca bg-borda">
      {trechos.map((t, i) => {
        const esq = x; x += t.fracao;
        const ultimo = i === trechos.length - 1;
        return (
          <span
            key={i} aria-hidden="true"
            className={`absolute inset-y-0 ${t.tom ? "" : "bg-barra-celula"} ${i === 0 ? "rounded-l-marca" : ""} ${ultimo ? "rounded-r-marca" : ""}`}
            style={{ left: `${esq * 100}%`, width: `${Math.min(t.fracao, 1 - esq) * 100}%`, background: t.tom ? `var(--purple-${t.tom})` : undefined }}
          />
        );
      })}
      <span className={`relative block px-2 py-1 text-center font-semibold ${tomMeio >= 500 ? "text-sobre-destaque" : ""}`}>{conteudo}</span>
    </span>
  );
}

function Marca({ cheia }) {
  return cheia ? <span role="img" aria-label="sim" className="mx-auto block h-4 w-full min-w-6 rounded-marca bg-primaria" /> : null;
}

function comparar(a, b, tipo) {
  const va = a.valor ?? (tipo === "selo" ? nivel(a.texto) : null);
  const vb = b.valor ?? (tipo === "selo" ? nivel(b.texto) : null);
  if (va != null && vb != null) return va - vb;
  if (va != null) return -1;
  if (vb != null) return 1;
  return String(a.texto ?? "").localeCompare(String(b.texto ?? ""), "pt-BR", { numeric: true });
}

// nota: frase curta logo abaixo da tabela. ordemCelular: ordem das colunas nos cartões do celular (índices); semGruposNoCelular: os cartões saem sem as
// linhas de grupo. Coluna com `curta: true` fica na mesma linha do rótulo no cartão, mesmo com texto longo por perto.
// colunasIguais: colunas da mesma largura no desktop; larguras: peso de cada coluna ([2, 3] = 2/5 e 3/5); ordemDesktop: ordem das colunas (índices) só na tabela do desktop.
export function TabelaVisual({ colunas, linhas, ordenavel = false, conclusao, cartoesNoCelular = colunas.length >= 3, celular, ordemCelular, semGruposNoCelular = false, nota, colunasIguais = false, larguras, ordemDesktop }) {
  const pesos = larguras ?? (colunasIguais ? colunas.map(() => 1) : null);
  const somaPesos = pesos?.reduce((a, b) => a + b, 0);
  const [ordem, setOrdem] = useState(null); // { j, dir: 1 | -1 }
  const claro = useContext(CabecalhoClaro);
  const ordemCols = ordemDesktop ?? colunas.map((_, j) => j);

  const normais = linhas.filter((l) => l.tipo !== "grupo" && l.tipo !== "total");
  const iSerie = colunas.map((c, j) => (c.tipo === "serie" ? j : -1)).filter((j) => j >= 0);
  const temSerie = iSerie.length >= 2;

  // Escala de cada coluna de barra (pelo maior valor das linhas comuns) e de cada linha no mapa de calor.
  const maximo = useMemo(
    () => colunas.map((c, j) => (c.tipo === "barra" ? Math.max(...normais.map((l) => l.celulas[j]?.valor ?? 0), 0) : null)),
    [colunas, normais],
  );
  const faixaLinha = (l) => {
    const v = l.celulas.filter((_, j) => colunas[j].tipo === "calor").map((c) => c.valor).filter((x) => x != null);
    return v.length ? [Math.min(...v), Math.max(...v)] : null;
  };

  const ordenadas = useMemo(() => {
    if (!ordem) return linhas;
    return [...linhas].sort((a, b) => ordem.dir * comparar(a.celulas[ordem.j], b.celulas[ordem.j], colunas[ordem.j].tipo));
  }, [linhas, ordem, colunas]);

  const longa = linhas.length > 20;
  // Tabela com linhas de total: o nome do total em negrito e o dos itens que o compõem em medium.
  const alinhar = (tipo, j) => (colunas[j]?.alinhar === "centro" ? "text-center" : j === 0 ? "text-left" : tipo === "numero" || tipo === "calor" ? "text-right" : tipo === "texto" ? "text-left" : "text-center");

  const celula = (l, c, j) => {
    const cel = l.celulas[j] ?? {};
    if (c.tipo === "selo") return <SeloValor texto={cel.texto} />;
    if (c.tipo === "marca") return <Marca cheia={!!cel.texto} />;
    if (c.tipo === "barra" && (l.tipo === "normal" || cel.segmentos)) {
      // Coluna em % (participação): a barra mostra o próprio percentual, sobre 100.
      const m = c.percentual ? 100 : maximo[j];
      if (cel.segmentos) return <CelulaBarra conteudo={cel.conteudo} segmentos={cel.segmentos} />;
      const fracao = cel.valor != null && m > 0 ? Math.max(0, cel.valor) / m : null;
      return <CelulaBarra conteudo={cel.conteudo} fracao={fracao} segmentos={cel.tom && fracao != null ? [{ fracao, tom: cel.tom }] : undefined} />;
    }
    return cel.conteudo;
  };

  const estiloCelula = (l, c, j) => {
    if (c.tipo !== "calor" || l.tipo === "grupo") return undefined;
    const f = faixaLinha(l);
    const v = l.celulas[j]?.valor;
    if (!f || v == null) return undefined;
    return estiloCalor(f[1] === f[0] ? 0.5 : (v - f[0]) / (f[1] - f[0]));
  };

  const alternar = (j) => setOrdem((o) => (o?.j !== j ? { j, dir: colunas[j].tipo === "texto" ? 1 : -1 } : o.dir === -1 && colunas[j].tipo !== "texto" ? { j, dir: 1 } : o.dir === 1 && colunas[j].tipo === "texto" ? { j, dir: -1 } : null));

  // Zebra em todas as tabelas do desktop: linha sim, linha não em cinza (gray-100), sem borda entre as linhas.
  // A contagem recomeça depois de cada linha de grupo.
  const zebra = [];
  ordenadas.reduce((k, l) => { zebra.push(k); return l.tipo === "grupo" ? 0 : k + 1; }, 0);
  const fundoLinha = (l, i) => (l.marcada ? "bg-primaria-suave" : zebra[i] % 2 ? "bg-zebra" : "bg-superficie");

  const tabela = (
    <div className={`overflow-x-auto rounded-card border border-borda-card bg-superficie ${longa ? "max-h-[70vh] overflow-y-auto" : ""}`}>
      <table className={`tabela-corpo w-full text-left text-apoio ${pesos ? "table-fixed" : ""}`}>
        {pesos && <colgroup>{ordemCols.map((j) => <col key={j} style={{ width: `${(100 * (pesos[j] ?? 1)) / somaPesos}%` }} />)}</colgroup>}
        <thead className={claro ? "text-sobre-cabecalho-claro" : "text-sobre-cabecalho-tabela"}>
          <tr>
            {ordemCols.map((j) => {
              const c = colunas[j];
              const ativo = ordem?.j === j;
              return (
                <th
                  key={j}
                  scope="col"
                  aria-sort={ativo ? (ordem.dir === 1 ? "ascending" : "descending") : undefined}
                  className={`${claro ? "bg-cabecalho-claro" : "bg-cabecalho-tabela"} px-3 py-3 align-middle font-bold ${alinhar(c.tipo, j)} ${c.tipo === "marca" ? "px-1" : ""} ${
                    j === 0 ? "sticky left-0 z-20" : ""
                  } ${longa ? "sticky top-0 z-10" : ""} ${longa && j === 0 ? "z-30" : ""}`}
                >
                  {ordenavel && c.tipo !== "marca" && c.rotulo ? (
                    <button type="button" onClick={() => alternar(j)} className="inline-flex cursor-pointer items-center gap-1 rounded-marca hover:opacity-80" title="Ordenar por esta coluna">
                      {c.rotulo}
                      <Icone nome="ChevronDown" className={`h-4 w-4 shrink-0 transition-transform duration-(--dur-micro) ${ativo ? "" : "opacity-60"} ${ativo && ordem.dir === 1 ? "rotate-180" : ""}`} />
                    </button>
                  ) : (
                    c.rotulo || " "
                  )}
                </th>
              );
            })}
            {temSerie && <th scope="col" className={`${claro ? "bg-cabecalho-claro" : "bg-cabecalho-tabela"} px-3 py-3 text-center align-middle font-bold ${longa ? "sticky top-0 z-10" : ""}`}>Evolução</th>}
          </tr>
        </thead>
        <tbody>
          {ordenadas.map((l, i) => {
            if (l.tipo === "grupo")
              return (
                <tr key={i} className="linha-grupo bg-suave">
                  <td colSpan={colunas.length + (temSerie ? 1 : 0)} className="px-3 py-2 text-micro font-semibold text-primaria-forte uppercase">
                    <span className="sticky left-3">{l.celulas[0]?.conteudo}</span>
                  </td>
                </tr>
              );
            const total = l.tipo === "total";
            const fundo = fundoLinha(l, i);
            return (
              <tr key={i} className={`align-middle ${total ? "border-t-2 border-borda-forte font-bold" : ""} ${fundo}`}>
                {ordemCols.map((j) => colunas[j]).map((c, k) => { const j = ordemCols[k]; return (
                  <td
                    key={j}
                    style={estiloCelula(l, c, j)}
                    className={`px-3 py-2 sm:py-2.5 ${alinhar(c.tipo, j)} ${c.tipo === "marca" ? "px-1 align-middle" : ""} ${
                      c.tipo === "numero" || c.tipo === "calor" || c.tipo === "serie" ? "whitespace-nowrap tabular-nums" : ""
                    } ${c.tipo === "texto" && j > 0 ? (c.longa ? "min-w-60 leading-snug" : "min-w-32 leading-snug") : ""} ${
                      j === 0 ? `sticky left-0 z-10 ${c.tipo === "texto" ? "min-w-32 max-w-64" : ""} ${total ? "font-bold" : "font-medium"} leading-snug ${l.marcada ? "text-primaria-forte" : "text-texto"} ${fundo}` : "text-texto-2"
                    }`}
                  >
                    {celula(l, c, j)}
                  </td>
                ); })}
                {temSerie && (
                  <td className="px-3 py-1 text-center align-middle">
                    <Minigrafico valores={iSerie.map((j) => l.celulas[j]?.valor)} />
                  </td>
                )}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );

  // No celular, tabela de três colunas ou mais vira um cartão por linha, com os valores em pares rótulo-valor.
  const iMarca = colunas.map((c, j) => (c.tipo === "marca" ? j : -1)).filter((j) => j >= 0);
  // Tabela com texto longo (Quadros): todo texto, até o curto ("Seção 6.1"), vai abaixo do rótulo.
  const deTexto = colunas.some((c, j) => j > 0 && c.tipo === "texto" && !c.curta && linhas.some((l) => String(l.celulas[j]?.texto ?? "").length > 12));
  // Primeira coluna só de números curtos (posição) seguida de texto: o número e o texto da segunda
  // coluna (sem o rótulo) dividem a linha do título do cartão.
  const numerada = colunas.length > 2 && colunas[1].tipo === "texto" && normais.length > 0 && normais.every((l) => /^\d{1,3}$/.test(String(l.celulas[0]?.texto ?? "").trim()));
  const ordemCampos = ordemCelular ?? colunas.map((_, j) => j);
  const cartoes = cartoesNoCelular && (
    <ul className="space-y-2 sm:hidden">
      {ordenadas.map((l, i) => {
        if (l.tipo === "grupo" && semGruposNoCelular) return null;
        if (l.tipo === "grupo")
          return <li key={i} className="px-1 pt-3 text-apoio font-bold tracking-rotulo text-primaria-forte uppercase">{l.celulas[0]?.conteudo}</li>;
        const total = l.tipo === "total";
        return (
          // Todo cartão leva borda; o de total (e a linha marcada) vem em roxo claro com borda roxa escura.
          <li key={i} className={`rounded-card border p-4 ${total || l.marcada ? "border-primaria bg-primaria-suave" : "border-borda-forte bg-superficie"}`}>
            {/* Título do cartão em letra de forma, negrito, roxo escuro. */}
            {numerada ? (
              <div className="flex items-baseline gap-3">
                <span className="font-display text-subtitulo font-bold text-primaria-forte">{l.celulas[0]?.conteudo}</span>
                <span className="min-w-0 text-apoio text-texto-2">{celula(l, colunas[1], 1)}</span>
              </div>
            ) : (
              <div className="font-display text-subtitulo font-bold text-primaria-forte uppercase">{l.celulas[0]?.conteudo}</div>
            )}
            {/* Cronograma: os campos curtos ficam dois por linha, e os meses numa linha própria. */}
            <dl className={`mt-2 text-apoio ${iMarca.length > 0 ? "grid grid-cols-2 gap-x-6 gap-y-2" : "space-y-2"}`}>
              {ordemCampos.map((j) => {
                const c = colunas[j];
                if (j === 0 || c.tipo === "marca" || (numerada && j === 1)) return null;
                const cel = l.celulas[j] ?? {};
                if (cel.texto == null || cel.texto === "") return null;
                const calor = estiloCelula(l, c, j);
                // Texto longo vai abaixo do rótulo, que fica em letra de forma; número, selo, barra e texto curto
                // ("n.a.") ficam na mesma linha, à direita, em negrito. A linha "Provável" ganha um selo roxo claro.
                const curto = c.tipo === "texto" && (c.curta || (!deTexto && String(cel.texto).length <= 12));
                if (c.tipo === "texto" && !curto)
                  return (
                    <div key={j}>
                      <dt className="text-apoio font-bold tracking-rotulo text-texto-sub uppercase">{c.rotulo}</dt>
                      <dd className="mt-1 text-texto-2">{celula(l, c, j)}</dd>
                    </div>
                  );
                // Barra: rótulo acima e barra na largura toda do cartão.
                if (c.tipo === "barra")
                  return (
                    <div key={j}>
                      <dt className="font-semibold text-texto-sub">{c.rotulo}</dt>
                      <dd className="mt-1 font-bold text-texto">{celula(l, c, j)}</dd>
                    </div>
                  );
                const provavel = /^provável$/i.test(String(c.rotulo).trim());
                return (
                  <div key={j} className={`flex items-center justify-between gap-4 ${provavel ? "-mx-3 rounded-full bg-selo-suave px-3 py-1" : ""}`}>
                    <dt className={`min-w-0 text-texto-sub ${deTexto ? "font-bold tracking-rotulo uppercase" : "font-semibold"}`}>{c.rotulo}</dt>
                    <dd className={`shrink-0 font-bold text-texto ${calor ? "rounded-marca px-2" : ""}`} style={calor}>{curto ? cel.texto : celula(l, c, j)}</dd>
                  </div>
                );
              })}
              {iMarca.length > 0 && (
                <div className="col-span-2 flex items-center justify-between gap-4">
                  <dt className="font-bold text-texto-sub">Meses</dt>
                  <dd className="flex w-[70%] gap-1">
                    {iMarca.map((j) => (
                      <span key={j} title={`Mês ${colunas[j].rotulo}`} className={`flex h-6 flex-1 items-center justify-center rounded-marca text-apoio ${l.celulas[j]?.texto ? "bg-primaria text-sobre-primaria" : "bg-fundo text-texto-sub"}`}>{colunas[j].rotulo}</span>
                    ))}
                  </dd>
                </div>
              )}
              {temSerie && (
                <div className="flex items-center justify-between gap-4">
                  <dt className="text-texto-sub">Evolução</dt>
                  <dd><Minigrafico valores={iSerie.map((j) => l.celulas[j]?.valor)} /></dd>
                </div>
              )}
            </dl>
          </li>
        );
      })}
    </ul>
  );

  return (
    <>
      {celular ? <><div className="hidden sm:block">{tabela}</div><div className="sm:hidden">{celular}</div></> : cartoes ? <><div className="hidden sm:block">{tabela}</div>{cartoes}</> : tabela}
      {nota && <p className="mt-2 text-apoio text-texto-sub">{nota}</p>}
      {conclusao && <p className="mt-3 max-w-(--largura-leitura) text-corpo font-semibold text-texto">{conclusao}</p>}
    </>
  );
}
