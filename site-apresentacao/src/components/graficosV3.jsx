// Gráficos das telas "site v3" do Figma: barras e pontos em HTML e CSS, com controle e dica ao passar o mouse.
// As séries vêm de src/conteudo/graficos-v3.json; cada gráfico traz a fonte na última linha.
import { useEffect, useRef, useState } from "react";
import G from "../conteudo/graficos-v3.json";
import { CartaoGrafico as CartaoBase, CaixaDica, Pilulas, ValorGrande } from "./graficos";
import { DicaTermo } from "./Explicacao";
import { Reveal } from "./ui";
import { Icone } from "../icones";

/* Título diz o que o gráfico mostra; a conclusão vem logo abaixo, como subtítulo. */
const CartaoGrafico = ({ titulo, conclusao, ...p }) => <CartaoBase titulo={titulo} subtitulo={conclusao} {...p} />;

const fmt = (v, d = 0) => Number(v).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

const C = {
  caneta: "var(--primaria)", forte: "var(--primaria-forte)", soft: "var(--primaria-suave)", linha: "var(--borda)", forteLinha: "var(--borda-forte)",
  h1: "var(--serie-1)", h2: "var(--serie-2)", h3: "var(--serie-3)", h4: "var(--serie-4)", alerta: "var(--alerta)", sub: "var(--texto-sub)", texto: "var(--texto)",
};
const COR_REGIAO = { Sudeste: C.h3, Sul: C.h2, "Centro-Oeste": C.h1, Nordeste: C.forte, Norte: C.forteLinha };

/* Dica que segue o elemento sob o mouse (ou o foco), dentro do cartão. */
function useDica() {
  const caixa = useRef(null);
  const [dica, setDica] = useState(null);
  const mostrar = (linhas) => ({
    onMouseEnter: (e) => abrir(e.currentTarget, linhas),
    onFocus: (e) => abrir(e.currentTarget, linhas),
    onMouseLeave: () => setDica(null),
    onBlur: () => setDica(null),
    tabIndex: 0,
  });
  const abrir = (el, linhas) => {
    const a = el.getBoundingClientRect();
    const b = caixa.current.getBoundingClientRect();
    // Perto do topo da área, o balão abre para baixo do item, para não ser cortado pelo cartão.
    const abaixo = a.top - b.top < 88;
    setDica({ x: Math.max(90, Math.min(a.left - b.left + a.width / 2, b.width - 90)), y: abaixo ? a.bottom - b.top + 6 : a.top - b.top - 6, abaixo, linhas });
  };
  const camada = dica && (
    <CaixaDica
      linhas={dica.linhas}
      className={`absolute w-max max-w-64 -translate-x-1/2 ${dica.abaixo ? "" : "-translate-y-full"}`}
      style={{ left: dica.x, top: dica.y }}
    />
  );
  return { caixa, mostrar, camada };
}

/* Área do gráfico com o balão. A rolagem lateral (className com overflow) fica num invólucro interno, e o
   balão fica fora dele: dentro de um contêiner com overflow, o balão seria cortado. */
const Area = ({ dica, children, className = "" }) => (
  <div ref={dica.caixa} className="relative">
    <div className={className}>{children}</div>
    {dica.camada}
  </div>
);

/* ── A1 ─────────────────────────────────────────────── */

const DIAS = [["seg", "Seg", "segunda"], ["ter", "Ter", "terca"], ["qua", "Qua", "quarta"], ["qui", "Qui", "quinta"], ["sex", "Sex", "sexta"], ["sab", "Sáb", "sabado"], ["dom", "Dom", "domingo"]];
const NOME_DIA = { seg: "Segunda", ter: "Terça", qua: "Quarta", qui: "Quinta", sex: "Sexta", sab: "Sábado", dom: "Domingo" };

export function MapaCalor() {
  const [modo, setModo] = useState("casas");
  const d = useDica();
  const horas = G.horasCalor;
  const corCasas = (n) => (n === 0 ? C.linha : n <= 15 ? C.h1 : n <= 30 ? C.h2 : n <= 45 ? C.h3 : C.h4);
  const corMov = (v) => (v == null ? C.linha : v < 25 ? C.h1 : v < 50 ? C.h2 : v < 75 ? C.h3 : C.h4);
  const legenda = modo === "casas"
    ? [[C.linha, "nenhuma"], [C.h1, "1 a 15 casas"], [C.h2, "16 a 30"], [C.h3, "31 a 45"], [C.h4, "46 a 63"]]
    : [[C.linha, "sem dado"], [C.h1, "índice abaixo de 25"], [C.h2, "25 a 49"], [C.h3, "50 a 74"], [C.h4, "75 a 100"]];
  const celula = (k, longo, h, i) => {
    const casas = G.calor[k][i];
    const mov = G.curva[longo]?.[h];
    const hh = `${h % 24}h`;
    const linhas = modo === "casas" ? [`${NOME_DIA[k]}, ${hh}`, `${casas} de 63 casas abertas`] : [`${NOME_DIA[k]}, ${hh}`, mov == null ? "sem dado de movimento" : `índice ${fmt(mov)}`];
    return (
      <span key={k + h} {...d.mostrar(linhas)} className="flex h-7 items-center justify-center rounded-marca text-apoio font-medium tabular-nums outline-offset-1 hover:outline-2 hover:outline-texto" style={{ background: modo === "casas" ? corCasas(casas) : corMov(mov), color: (modo === "casas" ? casas > 30 : mov >= 50) ? "var(--sobre-primaria)" : "var(--texto)" }} aria-label={linhas.join(": ")}>
        {modo === "casas" ? (casas > 0 ? casas : "") : mov == null ? "" : fmt(mov)}
      </span>
    );
  };
  return (
    <CartaoGrafico
      conclusao="Às 18h de quinta e sexta, 61 das 63 casas estão abertas"
      titulo={modo === "casas" ? "Casas abertas por dia e hora, das 10h à meia-noite (63 casas)" : "Movimento no Google por dia e hora (índice de 0 a 100)"}
      controle={<Pilulas opcoes={[{ id: "casas", rotulo: "Casas abertas" }, { id: "mov", rotulo: "Movimento no Google" }]} valor={modo} aoMudar={setModo} rotulo="Medida do mapa de calor" />}
      legenda={legenda}
      fonte={modo === "casas" ? "Fonte: Bloco B1 (horários de funcionamento no Google Maps, 63 casas); B1_abertos_por_hora.csv." : "Mediana dos concorrentes. Fonte: Bloco B1 (horários de pico do Google Maps); B1_curva_pico_concorrentes.csv."}
    >
      <Area dica={d} className="overflow-x-auto">
        {/* Desktop: dias nas linhas e horas nas colunas. */}
        <div className="hidden min-w-[36rem] gap-1 sm:grid" style={{ gridTemplateColumns: `2.5rem repeat(${horas.length}, minmax(0, 1fr))` }}>
          {DIAS.map(([k, rot, longo]) => (
            <div key={k} className="contents">
              <span className="self-center text-apoio text-texto-sub">{rot}</span>
              {horas.map((h, i) => celula(k, longo, h, i))}
            </div>
          ))}
          <span />
          {horas.map((h) => <span key={h} className="text-center text-apoio text-texto-sub">{h % 24}h</span>)}
        </div>
        {/* Celular: transposto, com os sete dias na largura e as horas descendo. */}
        <div className="grid gap-1 sm:hidden" style={{ gridTemplateColumns: `auto repeat(${DIAS.length}, minmax(0, 1fr))` }}>
          <span />
          {DIAS.map(([k, rot]) => <span key={k} className="text-center text-apoio tracking-tight text-texto-sub">{rot}</span>)}
          {horas.map((h, i) => (
            <div key={h} className="contents">
              <span className="self-center text-apoio text-texto-sub tabular-nums">{h % 24}h</span>
              {DIAS.map(([k, , longo]) => celula(k, longo, h, i))}
            </div>
          ))}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

function Colunas({ dados, altura = 180, cor, rotulo, valor, abaixo, sobValor, dica, marcar, linhas }) {
  const max = Math.max(...dados.map(valor));
  return (
    <Area dica={dica}>
      <div className="flex items-end gap-2" style={{ height: altura + 24 }}>
        {dados.map((x) => (
          <div key={rotulo(x)} className="flex min-w-0 flex-1 flex-col items-center justify-end gap-1">
            <span className="flex flex-col items-center">
              <span className={`text-apoio tabular-nums ${marcar?.(x) || sobValor ? "font-semibold text-texto" : "text-texto-sub"}`}>{fmt(valor(x))}</span>
              {sobValor && <span className="text-apoio text-texto-sub tabular-nums">{sobValor(x)}</span>}
            </span>
            <span {...dica.mostrar(linhas(x))} className="w-full rounded-t-marca" style={{ height: Math.max(2, (valor(x) / max) * altura), background: cor(x) }} aria-label={linhas(x).join(": ")} />
          </div>
        ))}
      </div>
      <div className="mt-2 flex gap-2">
        {dados.map((x) => (
          <div key={rotulo(x)} className="min-w-0 flex-1 text-center">
            <p className="text-apoio leading-tight text-texto-sub">{rotulo(x)}</p>
            {abaixo && <p className="text-apoio text-texto-sub/80">{abaixo(x)}</p>}
          </div>
        ))}
      </div>
    </Area>
  );
}

export function DiasFuncionamento() {
  const d = useDica();
  const d2 = useDica(); // dica da versão do celular
  const linhas = (x) => [x.dia, `${x.casas} de 63 casas abertas (${fmt((x.casas / 63) * 100, 1)}%)`];
  const plano = new Set(["Ter", "Qua", "Qui", "Sex", "Sáb"]);
  return (
    <CartaoGrafico
      conclusao="Sexta é o único dia em que todas as 63 abrem; segunda, só 17"
      titulo="Casas abertas por dia da semana (63 casas)"
      legenda={[[C.caneta, "Dias do plano (terça a sábado)"], [C.h1, "Fora do plano"]]}
      fonte="Fonte: Bloco B1 (horários do Google Maps); B1_dias_abertos.csv."
    >
      <div className="hidden sm:block">
        <Colunas linhas={linhas} dados={G.dias} dica={d} rotulo={(x) => x.dia} valor={(x) => x.casas} cor={(x) => (plano.has(x.dia) ? C.caneta : C.h1)} sobValor={(x) => `${fmt((x.casas / 63) * 100, 1)}%`} />
      </div>
      {/* No celular, barras deitadas: o dia à esquerda e as casas com a porcentagem à direita. */}
      <div className="sm:hidden">
        <Linhas dica={d2} max={63} itens={G.dias.map((x) => ({ rotulo: x.dia, valor: x.casas, cor: plano.has(x.dia) ? C.caneta : C.h1, dica: linhas(x) }))} direita={(x) => `${x.valor} · ${fmt((x.valor / 63) * 100, 1)}%`} />
      </div>
    </CartaoGrafico>
  );
}

export function Seguidores() {
  const d = useDica();
  const d2 = useDica(); // dica da versão do celular
  const linhas = (x) => [`${x.faixa} mil seguidores`, `${x.casas} casas`];
  const max = Math.max(...G.seguidores.map((x) => x.casas));
  return (
    <CartaoGrafico
      conclusao="Metade das casas tem até 15.000 seguidores"
      titulo="Casas por faixa de seguidores no Instagram (mil seguidores)"
      fonte="Fonte: B1 (Instagram), 61 perfis com seguidores coletados; B1_seguidores_histograma.csv."
    >
      <div className="hidden sm:block">
        <Colunas linhas={linhas} dados={G.seguidores} dica={d} altura={140} rotulo={(x) => x.faixa} valor={(x) => x.casas} cor={(x) => (x.casas === max ? C.caneta : C.h2)} />
      </div>
      <div className="sm:hidden">
        <Linhas dica={d2} max={max} itens={G.seguidores.map((x) => ({ rotulo: x.faixa, valor: x.casas, cor: x.casas === max ? C.caneta : C.h2, dica: linhas(x) }))} direita={(x) => `${x.valor} casas`} />
      </div>
    </CartaoGrafico>
  );
}

/* No celular: grupos de barras com o nome centrado acima e, em cada barra, o valor logo depois dela.
   grupos: [{ nome, destaque, barras: [{ fracao, cor, texto }] }] ou, com pilha, uma barra só empilhada. */
export function GruposCelular({ grupos }) {
  return (
    <ul className="space-y-3 sm:hidden">
      {grupos.map((g) => (
        <li key={g.nome}>
          <p className={`mb-1 text-center text-apoio ${g.destaque ? "font-bold text-primaria" : "font-semibold text-texto-2"}`}>{g.nome}</p>
          {g.pilha ? (
            <div className="flex items-center gap-2">
              <span className="flex h-3 overflow-hidden rounded-marca" style={{ width: `${Math.max(1, g.pilha.reduce((t, x) => t + x.fracao, 0) * 80)}%` }}>
                {g.pilha.map((x, i) => <span key={i} style={{ flexGrow: x.fracao, background: x.cor }} />)}
              </span>
              <span className="text-apoio text-texto-sub tabular-nums">{g.texto}</span>
            </div>
          ) : (
            g.barras.map((x, i) => (
              <div key={i} className="mb-1 flex items-center gap-2">
                <span className="h-3 rounded-marca" style={{ width: `${Math.max(1, x.fracao * 80)}%`, background: x.cor }} />
                <span className="text-apoio text-texto-sub tabular-nums">{x.texto}</span>
              </div>
            ))
          )}
        </li>
      ))}
    </ul>
  );
}

/* ── Barras horizontais genéricas ─────────────────── */

function Linhas({ itens, dica, max, largura = "9rem", direita }) {
  return (
    <Area dica={dica}>
      <div className="space-y-2">
        {itens.map((x) => (
          <div key={x.rotulo} className={`flex items-center gap-3 rounded-controle ${x.destaque ? "bg-primaria-suave" : ""}`}>
            <span className={`w-28 shrink-0 truncate px-1 text-apoio sm:w-(--l) ${x.destaque ? "font-semibold text-primaria-forte" : "text-texto-2"}`} style={{ "--l": largura }}>{x.rotulo}</span>
            <span className="relative h-4 flex-1">
              <span {...dica.mostrar(x.dica)} className="absolute inset-y-0 left-0 rounded-marca" style={{ width: `${Math.max(0.5, (x.valor / max) * 100)}%`, background: x.cor }} aria-label={x.dica.join(": ")} />
            </span>
            <span className="shrink-0 text-right text-apoio whitespace-nowrap text-texto-sub tabular-nums sm:w-24">{direita(x)}</span>
          </div>
        ))}
      </div>
    </Area>
  );
}

/* ── A2 ─────────────────────────────────────────────── */

export function CasasPorMetropole() {
  const [modo, setModo] = useState("casas");
  const d = useDica();
  const itens = G.metropoles.map((m) => ({
    rotulo: m.metropole, valor: m.casas, cor: COR_REGIAO[m.regiao], destaque: m.metropole === "Salvador",
    dica: [m.metropole, `${m.casas} ${m.casas === 1 ? "casa" : "casas"} · ${fmt((m.casas / 63) * 100, 1)}% · ${m.regiao}`],
  }));
  return (
    <CartaoGrafico
      conclusao="São Paulo tem 23 das 63 casas; Salvador, uma"
      titulo="Luderias por metrópole"
      controle={<Pilulas opcoes={[{ id: "casas", rotulo: "Casas" }, { id: "pct", rotulo: "% do total" }]} valor={modo} aoMudar={setModo} rotulo="Unidade" />}
      legenda={Object.entries(COR_REGIAO).map(([r, c]) => [c, r])}
      fonte="Fonte: Bloco B1 (endereço no Google Maps); B1_casas_metro.csv."
    >
      <Linhas itens={itens} dica={d} max={23} direita={(x) => (modo === "casas" ? fmt(x.valor) : `${fmt((x.valor / 63) * 100, 1)}%`)} />
    </CartaoGrafico>
  );
}

export function Densidade() {
  const d = useDica();
  const itens = [...G.densidade].reverse().map((m) => ({
    rotulo: m.metropole, valor: m.densidade, cor: m.metropole === "Salvador" ? C.caneta : C.h1, destaque: m.metropole === "Salvador",
    dica: [m.metropole, `${fmt(m.densidade, 3)} casa por 100 mil habitantes`],
  }));
  return (
    <CartaoGrafico
      conclusao="Salvador tem a terceira menor densidade: 0,028 casa por 100 mil habitantes"
      titulo="Luderias por 100 mil habitantes, por região metropolitana"
      fonte="Fonte: Bloco B1; população: IBGE, estimativa de 2026 por região metropolitana (B1_densidade_rm.csv)."
    >
      <Linhas itens={itens} dica={d} max={0.2} direita={(x) => fmt(x.valor, 3)} />
    </CartaoGrafico>
  );
}

/* ── A3 ─────────────────────────────────────────────── */

export function ParticipacaoRegioes() {
  const d = useDica();
  const d2 = useDica(); // dica da versão do celular
  const total = G.regioes.reduce((s, r) => s + r.casas, 0);
  return (
    <CartaoGrafico
      conclusao="O Sudeste reúne 63,5% das casas; o Nordeste, 6,3%"
      titulo="Participação de cada região no total de luderias"
      legenda={G.regioes.map((r) => [COR_REGIAO[r.regiao], r.regiao])}
      fonte="Fonte: Bloco B1 (região da capital da metrópole, IBGE); B1_casas_metro.csv."
    >
      {/* No celular, uma barra por região com casas e porcentagem à direita. */}
      <div className="sm:hidden">
        <Linhas dica={d2} max={Math.max(...G.regioes.map((r) => r.casas))} itens={G.regioes.map((r) => ({ rotulo: r.regiao, valor: r.casas, cor: COR_REGIAO[r.regiao], destaque: r.regiao === "Nordeste", dica: [r.regiao, `${r.casas} ${r.casas === 1 ? "casa" : "casas"} · ${fmt((r.casas / total) * 100, 1)}%`] }))} direita={(x) => `${x.valor} (${fmt((x.valor / total) * 100, 1)}%)`} />
      </div>
      <Area dica={d} className="hidden sm:block">
        <RotulosAcima partes={G.regioes.map((r) => ({ chave: r.regiao, p: (r.casas / total) * 100, texto: `${r.casas} (${fmt((r.casas / total) * 100, 1)}%)` }))} />
        <div className="flex h-12 overflow-hidden rounded-controle">
          {G.regioes.map((r) => {
            const p = (r.casas / total) * 100;
            const linhas = [r.regiao, `${r.casas} ${r.casas === 1 ? "casa" : "casas"} · ${fmt(p, 1)}%${r.regiao === "Nordeste" ? " · entre elas a São Jogue" : ""}`];
            return (
              <span key={r.regiao} {...d.mostrar(linhas)} className="border-r-2 border-superficie last:border-r-0" style={{ width: `${p}%`, background: COR_REGIAO[r.regiao] }} aria-label={linhas.join(": ")} />
            );
          })}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

/* Valores de uma barra empilhada, centralizados acima de cada parte. Mede a largura da barra e, quando um
   rótulo encostaria no anterior, sobe-o para a linha de cima; nas pontas, o rótulo não passa da barra. */
function RotulosAcima({ partes }) {
  const ref = useRef(null);
  const [largura, setLargura] = useState(0);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setLargura(e.contentRect.width));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  const ALTURA = 18;
  const fins = [];
  const pos = [];
  partes.forEach((x, i) => {
    const inicio = partes.slice(0, i).reduce((a, y) => a + y.p, 0);
    const w = x.texto.length * 6.6;
    const centro = ((inicio + x.p / 2) / 100) * largura;
    const esq = Math.min(Math.max(centro - w / 2, 0), Math.max(largura - w, 0));
    let nivel = 0;
    while (fins[nivel] != null && fins[nivel] + 6 > esq) nivel++;
    fins[nivel] = esq + w;
    pos.push({ ...x, esq, nivel });
  });
  const niveis = Math.max(1, ...pos.map((x) => x.nivel + 1));
  return (
    <div ref={ref} className="relative mb-1 text-apoio font-semibold whitespace-nowrap text-texto tabular-nums" style={{ height: niveis * ALTURA + 4 }}>
      {largura > 0 && pos.map((x) => (
        <span key={x.chave} className="absolute" style={{ left: x.esq, bottom: x.nivel * ALTURA }}>{x.texto}</span>
      ))}
    </div>
  );
}

export function NotaPorRegiao() {
  const d = useDica();
  const x = (v) => `${((v - 4) / 1) * 100}%`;
  return (
    <CartaoGrafico
      conclusao="A nota mediana fica entre 4,7 e 4,8 em todas as regiões"
      titulo="Nota no Google por região"
      descricao="Cada ponto é uma casa; o traço escuro marca a mediana da região."
      fonte="Fonte: Bloco B1 (nota média no Google Maps, 63 casas); B1_nota_regiao.csv."
    >
      <Area dica={d}>
        <div className="space-y-3">
          {Object.entries(G.notas).sort((a, b) => b[1].n - a[1].n).map(([reg, v]) => (
            <div key={reg} className="flex items-center gap-3">
              <span className="w-24 shrink-0 text-apoio text-texto-2">{reg}</span>
              <span className="relative h-6 flex-1 rounded-marca bg-barra">
                {v.notas.map((n, i) => {
                  const iguais = v.notas.slice(0, i).filter((m) => m === n).length;
                  return <span key={i} className="absolute h-2.5 w-2.5 -translate-x-1/2 rounded-full opacity-80" style={{ left: x(n), top: 2 + (iguais % 3) * 6, background: COR_REGIAO[reg] }} />;
                })}
                <span {...d.mostrar([reg, `mediana ${fmt(v.mediana, 1)} · ${v.n} ${v.n === 1 ? "casa" : "casas"}`])} className="absolute -top-1 h-8 w-1 -translate-x-1/2 rounded-marca bg-texto" style={{ left: x(v.mediana) }} aria-label={`${reg}: mediana ${fmt(v.mediana, 1)}`} />
              </span>
              <span className="w-16 shrink-0 text-right text-apoio text-texto-sub tabular-nums">{v.n} {v.n === 1 ? "casa" : "casas"}</span>
            </div>
          ))}
          <div className="flex gap-3">
            <span className="w-24 shrink-0" />
            <span className="flex flex-1 justify-between text-apoio text-texto-sub">{[4, 4.2, 4.4, 4.6, 4.8, 5].map((t) => <span key={t}>{fmt(t, 1)}</span>)}</span>
            <span className="w-16 shrink-0" />
          </div>
        </div>
      </Area>
    </CartaoGrafico>
  );
}

/* ── A4 ─────────────────────────────────────────────── */

export function ElogiosCriticas() {
  const [modo, setModo] = useState("todos");
  const d = useDica();
  const ordem = { todos: (t) => t.elogios + t.criticas, elogios: (t) => t.elogios, criticas: (t) => t.criticas }[modo];
  const temas = [...G.temas].sort((a, b) => ordem(b) - ordem(a)).slice(0, 12);
  const max = Math.max(...G.temas.map((t) => Math.max(t.elogios, t.criticas)));
  const linhas = (t) => [cap(t.tema), `${fmt(t.elogios)} elogios · ${fmt(t.criticas)} críticas`, `${fmt(((t.elogios + t.criticas) / 1628) * 100, 1)}% dos comentários`];
  return (
    <CartaoGrafico
      conclusao="Atendimento aparece em 55,6% dos comentários, quase sempre como elogio"
      titulo="Críticas e elogios por tema (1.628 comentários)"
      controle={<div className="hidden sm:block"><Pilulas opcoes={[{ id: "todos", rotulo: "Todos" }, { id: "elogios", rotulo: "Elogios" }, { id: "criticas", rotulo: "Críticas" }]} valor={modo} aoMudar={setModo} rotulo="Ordem dos temas" /></div>}
      legenda={[[C.h2, "Críticas"], [C.caneta, "Elogios"]]}
      legendaAcima
      fonte="Fonte: Bloco B2 (1.628 avaliações com texto, análise de conteúdo de Bardin); B2_temas_frequencia.csv. Doze temas mais citados de 22."
    >
      <Area dica={d} className="overflow-x-auto">
        {/* No celular o nome do tema fica acima das barras, sem rolagem lateral. */}
        <div className="space-y-3 sm:min-w-[34rem] sm:space-y-2">
          {temas.map((t) => (
            <div key={t.tema} {...d.mostrar(linhas(t))} className="grid grid-cols-2 items-center gap-x-2 gap-y-1 rounded-controle hover:bg-barra sm:grid-cols-[11rem_1fr_1fr] sm:gap-y-2">
              <span className="col-span-2 truncate text-center text-apoio font-semibold text-texto-2 sm:col-span-1 sm:text-left">{cap(t.tema)}</span>
              <span className="flex items-center justify-end gap-2">
                <span className="text-apoio text-texto-sub tabular-nums">{fmt(t.criticas)}</span>
                <span className="h-4 rounded-l-marca" style={{ width: `${(t.criticas / max) * 100}%`, background: C.h2, opacity: modo === "elogios" ? 0.35 : 1 }} />
              </span>
              <span className="flex items-center gap-2 border-l border-texto/40">
                <span className="h-4 rounded-r-marca" style={{ width: `${(t.elogios / max) * 100}%`, background: C.caneta, opacity: modo === "criticas" ? 0.35 : 1 }} />
                <span className="text-apoio text-texto-sub tabular-nums">{fmt(t.elogios)}</span>
              </span>
            </div>
          ))}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

export function TemasCriticas() {
  const d = useDica();
  const temas = G.temas.filter((t) => t.criticas > t.elogios).sort((a, b) => b.criticas - a.criticas);
  const max = Math.max(...temas.map((t) => t.criticas));
  return (
    <CartaoGrafico
      conclusao="Regras da casa e preço do cardápio recebem mais críticas que elogios"
      titulo="Temas com mais críticas que elogios"
      legenda={[[C.h2, "Críticas"], [C.caneta, "Elogios"]]}
      fonte="Fonte: Bloco B2; B2_temas_frequencia.csv."
    >
      <Area dica={d}>
        <div className="space-y-3">
          {temas.map((t) => (
            <div key={t.tema} {...d.mostrar([cap(t.tema), `${t.criticas} críticas · ${t.elogios} elogios`])}>
              <p className="mb-1 text-center text-apoio font-semibold text-texto-2 sm:text-left">{cap(t.tema)}</p>
              {[["criticas", C.h2], ["elogios", C.caneta]].map(([k, cor]) => (
                <div key={k} className="mb-1 flex items-center gap-2">
                  <span className="h-3 rounded-marca" style={{ width: `${(t[k] / max) * 80}%`, background: cor }} />
                  <span className="text-apoio text-texto-sub tabular-nums">{t[k]}</span>
                </div>
              ))}
            </div>
          ))}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

/* ── A5 ─────────────────────────────────────────────── */

const EXTENSO = ["zero", "uma", "duas", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez"];
const porExtenso = (n, cap = false) => { const t = EXTENSO[n] ?? fmt(n); return cap ? t.charAt(0).toUpperCase() + t.slice(1) : t; };

/* Amostras de auditoria (aba A5). `amostras`: [{ conjunto, conferidos, total, limite }], de auditorias.json. */
export function AmostrasAuditoria({ amostras, minimo }) {
  const [modo, setModo] = useState("limite");
  const d = useDica();
  const cumpre = amostras.filter((a) => a.limite <= 5).length;
  const maxN = Math.max(...amostras.map((a) => a.conferidos));
  return (
    <CartaoGrafico
      conclusao={`${porExtenso(cumpre, true)} amostras cumprem o limite de 5%; nas outras ${porExtenso(amostras.length - cumpre)}, a população é menor que as ${minimo} conferências do critério`}
      titulo="Itens conferidos e limite de erro por amostra de auditoria"
      controle={<Pilulas opcoes={[{ id: "itens", rotulo: "Itens conferidos" }, { id: "limite", rotulo: "Limite de erro" }]} valor={modo} aoMudar={setModo} rotulo="Medida" />}
      legenda={[[C.caneta, "limite até 5%: cumpre o critério"], [C.alerta, `acima de 5%: população menor que ${minimo} itens`]]}
      descricao="Limite superior de Wilson (95%) com zero erros encontrados."
      fonte="Fonte: registros de auditoria dos scripts (auditoria_registro.csv de cada bloco, versões de 15 a 18/11/2026), resumidos em auditorias.json."
    >
      <Area dica={d}>
        <div className="space-y-2">
          {amostras.map((a) => {
            const ok = a.limite <= 5;
            const linhas = [a.conjunto, `${fmt(a.conferidos)} de ${fmt(a.total)} conferidos`, `com zero erros, o erro pode chegar a ${fmt(a.limite, 1)}%`];
            const w = modo === "limite" ? (a.limite / 25) * 100 : (a.conferidos / maxN) * 100;
            return (
              <div key={a.conjunto} className="flex items-center gap-3">
                <span className="w-24 shrink-0 sm:w-44 truncate text-apoio text-texto-2">{a.conjunto}</span>
                <span className="relative h-4 flex-1">
                  {modo === "limite" && <span className="absolute -inset-y-1 w-px bg-texto/60" style={{ left: "20%" }} />}
                  <span {...d.mostrar(linhas)} className="absolute inset-y-0 left-0 rounded-marca" style={{ width: `${w}%`, background: ok ? C.caneta : C.alerta }} aria-label={linhas.join(": ")} />
                </span>
                <span className="w-20 shrink-0 text-right text-apoio text-texto-sub tabular-nums sm:w-28">{modo === "limite" ? `≤ ${fmt(a.limite, 1)}%` : `${fmt(a.conferidos)} de ${fmt(a.total)}`}</span>
              </div>
            );
          })}
          {modo === "limite" && (
            <div className="flex gap-3"><span className="w-24 shrink-0 sm:w-44" /><span className="relative h-4 flex-1 text-apoio text-texto-sub"><span className="absolute -translate-x-1/2" style={{ left: "20%" }}>5%</span></span><span className="w-20 shrink-0 sm:w-28" /></div>
          )}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

/* ── 05 ─────────────────────────────────────────────── */

function VerTodos({ aberto, alternar, rotulo }) {
  return (
    <button onClick={alternar} aria-expanded={aberto} className="mt-3 inline-flex cursor-pointer items-center gap-2 rounded-controle bg-primaria-suave px-3 py-2 text-apoio font-semibold text-primaria-forte hover:bg-serie-1">
      {aberto ? "Mostrar só os 10 primeiros" : rotulo}
      <Icone nome="ChevronDown" className={`h-3.5 w-3.5 transition-transform ${aberto ? "rotate-180" : ""}`} />
    </button>
  );
}

function Eixo({ ticks, fmtTick, direita = "sm:w-28" }) {
  const max = ticks[ticks.length - 1];
  return (
    <div className="mt-2 flex gap-3">
      <span className="w-24 shrink-0 sm:w-40" />
      <span className="relative h-4 flex-1 text-apoio text-texto-sub">
        {ticks.map((t) => <span key={t} className="absolute -translate-x-1/2 whitespace-nowrap" style={{ left: `${(t / max) * 100}%` }}>{fmtTick(t)}</span>)}
      </span>
      <span className={`hidden shrink-0 sm:block ${direita}`} />
    </div>
  );
}

export function TaxaEntrada() {
  const [modo, setModo] = useState("ambos");
  const [todos, setTodos] = useState(false);
  const d = useDica();
  const lista = todos ? G.entrada : G.entrada.slice(0, 10);
  const pos = (v) => `${(v / 50) * 100}%`;
  const reais = (r) => (r[0] === r[1] ? `R$ ${fmt(r[0], 2)}` : `R$ ${fmt(r[0], 2)} a R$ ${fmt(r[1], 2)}`);
  const Faixa = ({ r, cor, y }) => (
    <>
      {r[0] !== r[1] && <span className="absolute h-1 -translate-y-1/2 rounded-marca" style={{ left: pos(r[0]), width: `${((r[1] - r[0]) / 50) * 100}%`, top: y, background: cor }} />}
      {[...new Set(r)].map((v) => <span key={v} className="absolute h-2.5 w-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full" style={{ left: pos(v), top: y, background: cor }} />)}
    </>
  );
  return (
    <CartaoGrafico
      conclusao="A São Jogue cobra R$ 22,00 no dia útil e R$ 28,00 no fim de semana"
      titulo="Taxa de entrada por pessoa, em dia útil e no fim de semana (R$)"
      controle={<Pilulas opcoes={[{ id: "ambos", rotulo: "Os dois" }, { id: "util", rotulo: "Dia útil" }, { id: "fds", rotulo: "Fim de semana" }]} valor={modo} aoMudar={setModo} rotulo="Dias" />}
      legenda={[[C.h2, "Dia útil"], [C.forte, "Fim de semana"]]}
      descricao="Faixa quando o valor varia."
      fonte="Fonte: Bloco B1 (cardápio, rede social, site ou imprensa); B1_taxa_entrada_concorrentes.csv. 34 registros; duas casas não cobram."
    >
      <Area dica={d}>
        <div className="space-y-1">
          {lista.map((x) => {
            const sj = x.casa.startsWith("São Jogue");
            const linhas = [x.casa, `${reais(x.util)} no dia útil · ${reais(x.fds)} no fim de semana`];
            return (
              <div key={x.casa} {...d.mostrar(linhas)} className={`flex items-center gap-3 rounded-controle ${sj ? "bg-primaria-suave" : "hover:bg-barra"}`}>
                <span className={`w-24 shrink-0 truncate px-1 sm:w-40 text-apoio ${sj ? "font-semibold text-primaria-forte" : "text-texto-2"}`}>{x.casa}</span>
                <span className="relative h-5 flex-1 border-b border-dotted border-borda">
                  {modo !== "fds" && <Faixa r={x.util} cor={C.h2} y="50%" />}
                  {modo !== "util" && <Faixa r={x.fds} cor={C.forte} y="50%" />}
                </span>
                <span className="hidden w-28 shrink-0 truncate text-apoio text-texto-sub sm:block">{x.metropole}</span>
              </div>
            );
          })}
        </div>
      </Area>
      <VerTodos aberto={todos} alternar={() => setTodos((v) => !v)} rotulo={`Ver os ${G.entrada.length} concorrentes`} />
      <Eixo ticks={[0, 10, 20, 30, 40, 50]} fmtTick={(t) => `R$ ${t}`} />
    </CartaoGrafico>
  );
}

export function AluguelBairro() {
  const [todos, setTodos] = useState(false);
  const d = useDica();
  const lista = todos ? G.aluguel : G.aluguel.slice(0, 10);
  const pos = (v) => (v / 110) * 100;
  return (
    <CartaoGrafico
      conclusao="Itaigara e Caminho das Árvores têm o m² mais caro, acima de R$ 73"
      titulo="Aluguel pedido de lojas e pontos por bairro de Salvador (R$ por m² ao mês)"
      descricao="Ponto: mediana; faixa: do 1º ao 3º quartil."
      fonte="Fonte: Bloco B5 (anúncios na OLX, no ZAP e no Viva Real, novembro de 2026), bairros com amostra suficiente."
    >
      <Area dica={d}>
        <div className="space-y-1">
          {lista.map((x) => {
            const linhas = [`${x.bairro} · ${x.anuncios} anúncios`, `mediana de R$ ${fmt(x.mediana, 2)}/m²`, `metade entre R$ ${fmt(x.p25, 2)} e R$ ${fmt(x.p75, 2)}`];
            return (
              <div key={x.bairro} {...d.mostrar(linhas)} className="flex items-center gap-3 rounded-controle hover:bg-barra">
                <span className="w-24 shrink-0 truncate px-1 sm:w-40 text-apoio text-texto-2">{x.bairro}</span>
                <span className="relative h-5 flex-1">
                  <span className="absolute top-1/2 h-2 -translate-y-1/2 rounded-marca bg-serie-1" style={{ left: `${pos(x.p25)}%`, width: `${pos(x.p75) - pos(x.p25)}%` }} />
                  <span className="absolute top-1/2 h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-primaria" style={{ left: `${pos(x.mediana)}%` }} />
                </span>
                <span className="hidden w-36 shrink-0 text-apoio text-texto-sub tabular-nums sm:block">R$ {fmt(x.mediana, 2)} · {x.anuncios} anúncios</span>
              </div>
            );
          })}
        </div>
      </Area>
      <VerTodos aberto={todos} alternar={() => setTodos((v) => !v)} rotulo={`Ver os ${G.aluguel.length} bairros`} />
      <Eixo ticks={[0, 20, 40, 60, 80, 100]} fmtTick={(t) => `R$ ${t}`} direita="sm:w-36" />
    </CartaoGrafico>
  );
}

/* ── 07 ─────────────────────────────────────────────── */

export function MovimentoHora() {
  const [dia, setDia] = useState("sabado");
  const d = useDica();
  const nomes = { terca: "Ter", quarta: "Qua", quinta: "Qui", sexta: "Sex", sabado: "Sáb", domingo: "Dom" };
  const longos = { terca: "Terça", quarta: "Quarta", quinta: "Quinta", sexta: "Sexta", sabado: "Sábado", domingo: "Domingo" };
  const dados = Array.from({ length: 14 }, (_, i) => i + 10).map((h) => ({ h, v: G.curva[dia][h] ?? 0 }));
  const pico = dados.reduce((a, b) => (b.v > a.v ? b : a));
  const linhas = (x) => [`${longos[dia]}, ${x.h}h`, `índice ${fmt(x.v)}${x === pico ? ", o pico do dia" : ""}`];
  return (
    <CartaoGrafico
      conclusao={`${dia === "sabado" ? "No sábado" : `Na ${longos[dia].toLowerCase()}`.replace("Na sábado", "No sábado").replace("Na domingo", "No domingo")}, o pico dos concorrentes é às ${pico.h}h${pico.h >= 14 && pico.h <= 22 ? ", dentro do horário do plano" : ""}`}
      titulo="Movimento por hora nos concorrentes (índice do Google, 0 a 100)"
      controle={<Pilulas opcoes={Object.entries(nomes).map(([id, rotulo]) => ({ id, rotulo }))} valor={dia} aoMudar={setDia} rotulo="Dia da semana" />}
      legenda={[[C.caneta, "Horas do plano"], [C.h1, "Fora do horário do plano"]]}
      descricao="Mediana dos concorrentes."
      fonte="Fonte: Bloco B1 (horários de pico do Google Maps); B1_curva_pico_concorrentes.csv."
    >
      <Colunas linhas={linhas} dados={dados} dica={d} altura={160} rotulo={(x) => `${x.h}h`} valor={(x) => x.v} cor={(x) => (x.h >= 14 && x.h <= 22 ? C.caneta : C.h1)} marcar={(x) => x === pico} />
    </CartaoGrafico>
  );
}

export function ContagemSaoJogue() {
  const [modo, setModo] = useState("ocupacao");
  const d = useDica();
  const min = Math.min(...G.b3.map((v) => v.ocupacao));
  const max = Math.max(...G.b3.map((v) => v.ocupacao));
  return (
    <CartaoGrafico
      conclusao={`A ocupação média variou de ${fmt(min, 1)}% a ${fmt(max, 1)}% das mesas`}
      titulo="Ocupação, fluxo e permanência nas quatro visitas à São Jogue"
      controle={<Pilulas opcoes={[{ id: "ocupacao", rotulo: "Ocupação" }, { id: "fluxo", rotulo: "Pessoas por hora" }]} valor={modo} aoMudar={setModo} rotulo="Medida" />}
      legenda={modo === "ocupacao" ? [[C.caneta, "Ocupação média das mesas"], [C.texto, "Pico"]] : [[C.caneta, "Pessoas por hora"]]}
      descricao="Duas unidades; permanência mediana."
      fonte="Fonte: Bloco B3 (contagem direta, outubro de 2026); contagem_resumo_visitas.csv."
    >
      <Area dica={d}>
        <div className="space-y-4">
          {G.b3.map((v) => {
            const w = modo === "ocupacao" ? v.ocupacao : (v.pessoasHora / 12) * 100;
            const linhas = modo === "ocupacao" ? [`${v.visita} · ${v.unidade}`, `média de ${fmt(v.ocupacao, 1)}% · pico de ${fmt(v.pico, 1)}% das mesas ocupadas`] : [`${v.visita} · ${v.unidade}`, `${fmt(v.pessoasHora, 2)} pessoas por hora`];
            return (
              <div key={v.visita} className="grid items-center gap-x-4 gap-y-1 sm:grid-cols-[8rem_1fr_9rem]">
                <div>
                  <p className="text-apoio font-semibold text-texto">{v.visita}</p>
                  <p className="text-apoio text-texto-sub">{v.unidade}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span {...d.mostrar(linhas)} className="relative h-2 flex-1 rounded-full bg-borda">
                    <span className="absolute inset-y-0 left-0 rounded-full bg-primaria" style={{ width: `${w}%` }} />
                    {modo === "ocupacao" && <span className="absolute -top-1.5 h-5 w-[3px] -translate-x-1/2 rounded-marca bg-texto" style={{ left: `${v.pico}%` }} />}
                  </span>
                  <span className="w-32 shrink-0 text-apoio text-texto-sub tabular-nums">{modo === "ocupacao" ? `${fmt(v.ocupacao, 1)}% · pico ${fmt(v.pico, 1)}%` : `${fmt(v.pessoasHora, 2)} pessoas/h`}</span>
                </div>
                <div className="sm:text-right">
                  <p className="text-apoio font-semibold text-texto tabular-nums">{fmt(v.pessoasHora, 2)} pessoas/h</p>
                  <p className="text-apoio text-texto-sub">{fmt(v.permanencia)} min na mesa</p>
                </div>
              </div>
            );
          })}
        </div>
      </Area>
    </CartaoGrafico>
  );
}

/* ── 04 e 09 ────────────────────────────────────────── */

const ESCADA = [
  ["Equilíbrio operacional (LAJIDA = 0)", 25.03],
  ["Equilíbrio econômico (VPL = 0)", 30.66],
  ["Cenário provável", 38.5],
  ["Capacidade do salão", 142.68],
];
export function EscadaDemanda() {
  const d = useDica();
  const itens = ESCADA.map(([r, v], i) => ({ rotulo: r, valor: v, cor: i === 2 ? C.caneta : i === 3 ? C.h1 : C.h2, dica: [r, `${fmt(v, 2)} pessoas por dia · ${fmt((v / 142.68) * 100, 1)}% do salão`] }));
  return (
    <CartaoGrafico
      conclusao="O equilíbrio pede 25,03 pessoas por dia; o provável, 38,50, ocupa 27% do salão"
      titulo="Escada da demanda até a capacidade do salão (pessoas por dia aberto)"
      fonte="Fonte: TCC_luderia_v50, capítulos 9 e 10 (modelo financeiro, TMA de 13,25% real)."
    >
      <Linhas itens={itens} dica={d} max={142.68} largura="15rem" direita={(x) => fmt(x.valor, 2)} />
    </CartaoGrafico>
  );
}

const INVESTIMENTO = [
  ["Reforma e instalações", 109.15, 27.94], ["Gastos pré-operacionais", 61.79, 15.82], ["Capital de giro", 58.94, 15.09],
  ["Acervo inicial de jogos", 49.98, 12.8], ["Cozinha e bar", 39.58, 10.13], ["Caução do aluguel", 27.41, 7.02],
  ["Mobiliário", 18.99, 4.86], ["Itens sem cotação", 17.0, 4.35], ["Caixa e informática", 7.76, 1.99],
];
export function InvestimentoItem() {
  const d = useDica();
  const itens = INVESTIMENTO.map(([r, v, p], i) => ({ rotulo: r, valor: v, cor: i === 0 ? C.caneta : C.h2, dica: [r, `R$ ${fmt(v, 2)} mil · ${fmt(p, 2)}% do investimento`] }));
  return (
    <CartaoGrafico
      conclusao="Reforma e instalações levam 27,94% do investimento"
      titulo="Investimento inicial por item, cenário provável (R$ mil)"
      fonte="Fonte: TCC_luderia_v50, capítulo 9 (Tabela 5). Total de R$ 390.600."
    >
      <Linhas itens={itens} dica={d} max={109.15} largura="12rem" direita={(x) => `${fmt(x.valor, 2)} (${fmt(INVESTIMENTO.find((y) => y[0] === x.rotulo)[2], 2)}%)`} />
    </CartaoGrafico>
  );
}

/* Faixa do VPL: o número principal grande e a parcela de simulações com VPL positivo ao lado. */
export function FaixaVpl({ b }) {
  return (
    <Reveal>
      {/* Faixa de destaque: roxo escuro, número grande em branco à esquerda e, à direita, o painel com textura. */}
      <div className="grid overflow-hidden rounded-card bg-destaque text-sobre-destaque md:grid-cols-[1fr_20rem]">
        <div className="p-6 sm:p-8">
          <p className="text-apoio font-semibold tracking-rotulo text-sobre-destaque-2 uppercase">{b.rotulo}<DicaTermo rotulo={b.rotulo} explicacao={b.explicacao} claro="destaque" /></p>
          <p className="mt-2 font-display text-numero-destaque font-bold"><ValorGrande valor={b.valor} /></p>
          {b.detalhe && <p className="mt-2 text-apoio text-sobre-destaque-2">{b.detalhe}</p>}
        </div>
        <div className="flex flex-col justify-center border-t border-sobre-destaque/20 p-6 sm:p-8 md:border-t-0 md:border-l" style={{ backgroundImage: "var(--textura-destaque)" }}>
          <p className="text-apoio font-semibold tracking-rotulo text-sobre-destaque-2 uppercase">{b.rotulo2}<DicaTermo rotulo={b.rotulo2} explicacao={b.explicacao2} claro="destaque" /></p>
          <p className="mt-2 font-display text-numero-chave font-bold"><ValorGrande valor={b.valor2} /></p>
          <span className="mt-2 block h-2 rounded-full bg-sobre-destaque/20"><span className="block h-full rounded-full bg-sobre-destaque" style={{ width: b.valor2 }} /></span>
          {b.detalhe2 && <p className="mt-2 text-apoio text-sobre-destaque-2">{b.detalhe2}</p>}
        </div>
      </div>
    </Reveal>
  );
}

/* Gráficos que os blocos das abas do plano chamam pelo id (tipo: grafico). */
export const GRAFICOS = {
  entrada: TaxaEntrada, aluguel: AluguelBairro, movimento: MovimentoHora, contagem: ContagemSaoJogue,
  escada: EscadaDemanda, investimento: InvestimentoItem,
  // Gráficos das abas de apoio, levados às abas do plano no modo completo.
  "casas-metropole": CasasPorMetropole, densidade: Densidade, "participacao-regioes": ParticipacaoRegioes,
  "nota-regiao": NotaPorRegiao, "elogios-criticas": ElogiosCriticas, "temas-criticas": TemasCriticas,
  seguidores: Seguidores, "mapa-calor": MapaCalor, "dias-funcionamento": DiasFuncionamento,
};
