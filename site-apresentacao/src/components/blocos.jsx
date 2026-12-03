// Renderizador dos blocos de conteúdo das abas do plano (src/conteudo/abas/).
// Tipos: grafico, faixa-vpl, acompanhe, kpis, titulo, downloads, texto, lista, cartoes, passos, chamada, tabela, barras, abas, sanfona, grade.
// As tabelas e os quadros não são digitados: vêm de src/conteudo/tabelas.json, gerado do TMin por
// scripts/sincronizar_tabelas.py, e o bloco só aponta o número ("Tabela 9.4").
import { useEffect, useState } from "react";
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";
import tabelas from "../conteudo/tabelas.json";
import { Cartao, Reveal, Nota, Sanfona } from "./ui";
import { Kpi, Pilulas, Dica, gradeCartoes } from "./graficos";
import { GRAFICOS, FaixaVpl } from "./graficosV3";
import { QRCodeSVG } from "qrcode.react";
import downloadsEmbutidos from "../conteudo/downloads.json";
import { META, QRCODE } from "../conteudo";
import { numero, slug } from "../auxiliares";
import { Explicacao, DicaTermo } from "./Explicacao";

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
  let s = t.replace(/^(Apêndice [A-Z]|Quadro \d+):\s*/, "").replace(/\d+(?:\.\d+)+(?: a \d+(?:\.\d+)+)?\s+/g, "").replace(/^\d+\s+/, "").replace(/\s+/g, " ").trim();
  s = s.replace(/ e ([A-ZÁÉÍÓÚ])(?=[a-záéíóúãõç])/g, (m, c) => " e " + c.toLowerCase());
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function Titulo({ titulo: bruto, descricao }) {
  if (!bruto) return null;
  const titulo = semNumero(bruto);
  return (
    <div id={slug(titulo)} data-indice={titulo} className="mb-4 scroll-mt-24">
      <h2 className="font-display text-2xl font-bold text-azul-950 sm:text-[1.75rem]">
        {titulo}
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
    <div className="no-print relative mt-2 flex flex-wrap items-center gap-1.5" onMouseLeave={() => setAberta(null)}>
      <span className="mr-0.5 text-xs font-semibold tracking-wide text-azul-700 uppercase">Notas</span>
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
            className={`flex max-w-[11rem] cursor-pointer items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors ${
              aberta === i ? "border-roxo-600 bg-lavanda-100 text-roxo-700" : "border-papel-200 bg-white text-azul-700 hover:border-roxo-600"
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
              className="absolute bottom-full left-0 z-30 mb-2 block w-80 max-w-full rounded-lg border border-papel-200 bg-white p-3 text-xs leading-relaxed font-normal text-azul-900 normal-case"
            >
              <span className="mb-1 block text-xs font-bold tracking-[0.08em] text-roxo-600 uppercase">{n.tipo}</span>
              {n.texto}
            </span>
          )}
        </span>
      ))}
    </div>
  );
}

/* Tabela do TMin: primeira coluna fixa, colunas numéricas à direita, rolagem horizontal própria. */
function TabelaTMin({ id, titulo, destacar = [], mostrarTitulo = true, ate }) {
  const t = tabelas[id];
  if (!t) return <p className="text-sm text-erro">Tabela {id} não encontrada em tabelas.json.</p>;
  const linhas = ate ? t.linhas.slice(0, ate) : t.linhas;
  const numerica = t.colunas.map((_, j) => {
    const cel = linhas.map((l) => l[j]).filter((c) => c && c !== "-" && c !== "n.a.");
    return cel.length > 0 && cel.filter(ehNumero).length / cel.length >= 0.7;
  });
  // Colunas de texto longo ganham largura mínima, para não esmagar a frase no celular.
  const longa = t.colunas.map((_, j) => linhas.reduce((s, l) => s + (l[j] ?? "").length, 0) / linhas.length > 45);
  const marcada = (l, i) => destacar.includes(i) || destacar.includes(l[0]) || destacar.includes(l[1]);
  return (
    <Reveal>
      <figure>
        {mostrarTitulo && (
          <figcaption className="mb-2 text-sm font-semibold text-azul-900">
            <span className="text-roxo-600">{id}</span> · {titulo ?? t.titulo}
          </figcaption>
        )}
        <div className="overflow-x-auto rounded-xl border border-papel-200 bg-white">
          <table className="w-full text-left text-xs sm:text-sm">
            <thead className="bg-papel-100 text-azul-900">
              <tr>
                {t.colunas.map((c, j) => (
                  <th
                    key={j}
                    className={`px-3 py-2.5 font-semibold ${numerica[j] ? "text-right whitespace-nowrap" : ""} ${j === 0 ? "sticky left-0 z-10 bg-papel-100" : ""}`}
                  >
                    {c || " "}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {linhas.map((l, i) => {
                const m = marcada(l, i);
                const total = /^(Total|Receita bruta|EBITDA|LAJIDA|Subtotal|VPL)/i.test(l[0]);
                return (
                  <tr key={i} className={`border-t border-papel-200 align-top ${m ? "bg-destaque-50" : ""} ${total ? "font-semibold" : ""}`}>
                    {l.map((c, j) => (
                      <td
                        key={j}
                        className={`px-3 py-2 ${numerica[j] ? "text-right whitespace-nowrap tabular-nums" : longa[j] ? "min-w-[15rem] leading-snug" : "min-w-[8rem] leading-snug"} ${
                          j === 0 ? `sticky left-0 z-10 font-semibold ${m ? "bg-destaque-50 text-destaque-700" : "bg-white text-azul-950"}` : "text-azul-800"
                        }`}
                      >
                        {c}
                      </td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <Notas nota={t.nota} fonte={t.fonte} />
      </figure>
    </Reveal>
  );
}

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
          <h3 className="font-display text-lg font-bold text-azul-950">
            {b.titulo}
            {b.descricao && !b.secao && <Explicacao texto={b.descricao} titulo="Como ler" rotuloAcessivel="Como ler este gráfico" className="ml-1.5 -my-1" />}
          </h3>
        )}
        <div className="mt-3" style={{ height: altura }} role="img" aria-label={b.titulo}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados} layout="vertical" margin={{ top: 0, right: 64, bottom: 0, left: 0 }}>
              <XAxis type="number" hide domain={[0, "dataMax"]} />
              <YAxis
                type="category" dataKey="rotulo" width={b.larguraRotulo ?? 150} axisLine={false} tickLine={false}
                tick={{ fontSize: 12, fill: "var(--color-azul-800)" }}
              />
              <Tooltip
                cursor={{ fill: "var(--color-papel-100)" }}
                content={<Dica formatar={(p) => [p.rotulo, `${b.legenda ?? "Valor"}: ${formatar(p.valor)}${b.unidade ?? ""}`]} />}
              />
              <Bar dataKey="valor" radius={[0, 4, 4, 0]} barSize={20} isAnimationActive={false}>
                {dados.map((d) => (
                  <Cell key={d.rotulo} fill={dest.size === 0 || dest.has(d.rotulo) ? "var(--caneta)" : "var(--heat-1)"} />
                ))}
                <LabelList
                  dataKey="valor" position="right" fontSize={12} fill="var(--color-azul-950)"
                  formatter={(v) => `${formatar(v)}${b.unidade ?? ""}`}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        {b.fonte && <p className="mt-2 text-xs leading-snug text-azul-700/80">{b.fonte}</p>}
      </Cartao>
    </Reveal>
  );
}

/* QR code do site: só em telas grandes (na tela do celular, o próprio site já está aberto). */
function QrCode() {
  return (
    <Reveal className="hidden lg:block">
      <Cartao tom="areia" className="flex items-center gap-6 p-5">
        <div className="shrink-0 rounded-lg bg-white p-2.5">
          <QRCodeSVG value={META.url} size={112} bgColor="#ffffff" fgColor="#1e1b26" level="M" title="QR code do site da apresentação" />
        </div>
        <div className="min-w-0">
          <h3 className="font-display text-lg font-bold text-azul-950">{QRCODE.titulo}</h3>
          {QRCODE.texto && <p className="mt-1 text-sm leading-relaxed text-azul-700">{QRCODE.texto}</p>}
          <a href={META.url} className="mt-1.5 inline-block text-sm font-semibold break-all text-roxo-600 hover:underline">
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
      <Cartao tom="areia" className="p-6">
        {b.titulo && <p className="text-xs font-semibold tracking-[0.08em] text-roxo-600 uppercase">{b.titulo}</p>}
        <ul className="mt-3 space-y-2.5">
          {b.itens.map((t) => (
            <li key={t} className="flex items-start gap-3 text-sm leading-relaxed text-azul-900">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-roxo-600" />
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
  return (
    <div className={`grid gap-4 ${grade}`}>
      {b.itens.map((c, i) => (
        <Reveal key={c.titulo ?? c.rotulo ?? i} delay={i * 50}>
          {c.selo ? (
            /* Cartão com selo: quadrado roxo à esquerda (B1, (i)...), título, linha de fontes,
               texto e etiqueta opcional no canto. */
            <Cartao className="flex h-full items-stretch gap-4 p-6">
              <span className="flex min-h-16 w-16 shrink-0 items-center justify-center rounded-lg bg-roxo-600 px-1 text-center text-sm font-bold text-on-ink sm:w-24">{c.selo}</span>
              <div className="min-w-0 flex-1">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-display text-base leading-snug font-bold text-azul-950 sm:text-lg">{c.titulo}</h3>
                  {c.etiqueta && <span className="shrink-0 text-xs font-semibold text-roxo-700">{c.etiqueta}</span>}
                </div>
                {c.subtitulo && <p className="text-sm text-azul-700">{c.subtitulo}</p>}
                {c.texto && <p className="mt-2 text-sm leading-relaxed text-azul-900"><Rico>{c.texto}</Rico></p>}
              </div>
            </Cartao>
          ) : (
          <Cartao className={`h-full p-6 ${centro}`}>
            {c.rotulo && (
              <span className="inline-flex items-center">
                <span className="rounded bg-lavanda-100 px-2 py-0.5 text-xs font-bold tracking-wide text-roxo-700">{c.rotulo}</span>
                <DicaTermo rotulo={c.rotulo.replace(/^[×=+]\s*/, "")} explicacao={c.explicacao} />
              </span>
            )}
            {c.titulo && (
              <h3 className={`mt-2 font-display leading-snug font-bold text-azul-950 ${b.centralizar ? "text-3xl sm:text-4xl" : "text-base sm:text-lg"}`}>{c.titulo}</h3>
            )}
            {c.texto && <p className={`text-azul-800 ${c.titulo || c.rotulo ? `mt-1.5 leading-relaxed ${b.centralizar ? "text-sm" : "text-sm"}` : "text-base leading-relaxed sm:text-base"}`}><Rico>{c.texto}</Rico></p>}
            {c.nota && <Explicacao texto={c.nota} titulo="Nota" rotuloAcessivel="Nota do cartão" className="mt-1" />}
            {c.lista && (
              <ul className="mt-3 space-y-2">
                {c.lista.map((t) => {
                  // Item que começa por "(i)", "(ii)"... usa o próprio numeral como marcador.
                  const m = t.match(/^(\([ivxlc]+\))\s*(.*)$/);
                  return (
                    <li key={t} className="flex items-start gap-2.5 text-sm leading-relaxed text-azul-900">
                      {m ? <span className="shrink-0 font-bold text-roxo-600">{m[1]}</span> : <span className="mt-[7px] h-1.5 w-1.5 shrink-0 rounded-full bg-roxo-600" />}
                      <span>{m ? m[2] : t}</span>
                    </li>
                  );
                })}
              </ul>
            )}
            {c.destaque && <p className="mt-2 text-xs font-semibold text-roxo-600">{c.destaque}</p>}
          </Cartao>
          )}
        </Reveal>
      ))}
    </div>
  );
}

function Passos({ b }) {
  return (
    <ol className="space-y-2">
      {b.itens.map((p, i) => (
        <Reveal key={p.titulo} delay={i * 60}>
          <li className="flex gap-4 rounded-xl border border-papel-200 bg-white p-6">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-roxo-600 text-sm font-bold text-white">
              {i + 1}
            </span>
            <div className="min-w-0">
              <h3 className="font-display text-base font-bold text-azul-950">{p.titulo}</h3>
              <p className="mt-0.5 text-sm leading-relaxed text-azul-800">{p.texto}</p>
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
      <div key={ativa} className="space-y-5 animate-fade-up">
        {item.blocos.map((x, i) => <Bloco key={i} b={x} />)}
      </div>
    </div>
  );
}

/* Botões para baixar o texto, os slides e as planilhas. Os arquivos e o índice saem de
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
  const base = "flex h-full items-center gap-2.5 rounded-lg border px-3 py-2 text-left transition-colors";
  const conteudo = (
    <>
      <span className="min-w-0 flex-1">
        <span className="block text-sm leading-snug font-semibold">{d.rotulo}</span>
        <span className={`block text-xs leading-snug ${destaque ? "text-on-ink/80" : "text-azul-700"}`}>
          {d.arquivo ? `${d.detalhe} · ${d.formato} · ${tamanho(d.tamanho)}` : "Indisponível nesta versão do site"}
        </span>
      </span>
      {d.arquivo && <IconeBaixar />}
    </>
  );
  if (!d.arquivo)
    return <span aria-disabled="true" className={`${base} cursor-not-allowed border-papel-200 bg-papel-100 text-azul-700 opacity-60`}>{conteudo}</span>;
  return (
    <a
      href={`${import.meta.env.BASE_URL}${d.arquivo}`}
      download
      className={`${base} ${destaque ? "border-roxo-700 bg-roxo-600 text-on-ink hover:bg-roxo-700" : "border-papel-200 bg-white text-azul-950 hover:border-roxo-600 hover:text-roxo-600"}`}
    >
      {conteudo}
    </a>
  );
}

/* Arquivos do trabalho para baixar: o texto e os slides em destaque, depois as planilhas, numa grade só. */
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

/* QR code e arquivos para baixar num cartão só (seção Agenda). O QR aparece só em telas grandes;
   no celular o próprio site já está aberto. */
function ItemBaixar({ d }) {
  const base = "flex items-center gap-3 rounded-lg border px-3.5 py-2.5 text-left transition-colors";
  const conteudo = (
    <>
      <span className="min-w-0 flex-1">
        <span className="block text-sm leading-snug font-semibold text-azul-950">{d.rotulo}</span>
        <span className="block text-xs leading-snug text-azul-700">
          {d.arquivo ? `.${d.formato.toLowerCase()} · ${tamanho(d.tamanho)}` : "Indisponível nesta versão"}
        </span>
      </span>
      {d.arquivo && <span className="shrink-0 rounded bg-lavanda-100 px-2 py-0.5 text-xs font-semibold text-roxo-700">Baixar</span>}
    </>
  );
  if (!d.arquivo) return <span aria-disabled="true" className={`${base} cursor-not-allowed border-papel-200 bg-papel-100 opacity-60`}>{conteudo}</span>;
  return (
    <a href={`${import.meta.env.BASE_URL}${d.arquivo}`} download title={d.detalhe} className={`${base} border-papel-200 bg-white hover:border-roxo-600`}>
      {conteudo}
    </a>
  );
}

function Acompanhe() {
  const downloads = useDownloads();
  return (
    <Reveal>
      <Cartao className="flex items-center gap-8 p-6">
        <div className="hidden shrink-0 flex-col items-center gap-3 lg:flex">
          <div className="rounded-lg border-2 border-azul-950 bg-white p-2.5">
            <QRCodeSVG value={META.url} size={104} bgColor="#ffffff" fgColor="#1e1b26" level="M" title="QR code do site da apresentação" />
          </div>
          <a href={META.url} className="text-xs font-semibold text-roxo-600 hover:underline">{META.url.replace(/^https?:\/\//, "")}</a>
        </div>
        <div className="grid min-w-0 flex-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {[...downloads.trabalho, ...downloads.planilhas].map((d) => <ItemBaixar key={d.rotulo} d={d} />)}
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
        <div className={`grid auto-rows-fr gap-4 ${gradeCartoes(b.itens.length)}`}>
          {b.itens.map((k, i) => (
            <Reveal key={k.rotulo} delay={i * 40} className="h-full"><Kpi {...k} centralizar={b.centralizar} /></Reveal>
          ))}
        </div>
      );
    case "grafico": {
      const G = GRAFICOS[b.id];
      return G ? <G /> : <p className="text-sm text-erro">Gráfico {b.id} não encontrado.</p>;
    }
    case "faixa-vpl":
      return <FaixaVpl b={b} />;
    case "texto":
      return (
        <section>
          <Titulo titulo={b.titulo} descricao={b.descricao} />
          <div className="max-w-3xl space-y-3">
            {b.paragrafos.map((p) => (
              <p key={p} className="text-base leading-relaxed text-azul-900"><Rico>{p}</Rico></p>
            ))}
          </div>
          {b.nota && <Nota>{b.nota}</Nota>}
        </section>
      );
    case "titulo":
      return <Titulo titulo={b.titulo} descricao={b.descricao} />;
    case "chamada":
      if (b.tom === "destaque")
        return (
          <Reveal>
            <div className="rounded-xl border border-lavanda-400 bg-lavanda-100 p-5 sm:p-7">
              <p className="font-sans text-xl leading-snug font-bold text-roxo-700 sm:text-[2rem]">{b.texto}</p>
            </div>
          </Reveal>
        );
      return (
        <Reveal>
          <div className="rounded-xl border border-lavanda-400 bg-lavanda-100 p-6">
            {b.rotulo && <p className="mb-2 text-xs font-semibold tracking-[0.08em] text-roxo-600 uppercase">{b.rotulo}</p>}
            <p className="text-base leading-relaxed font-semibold text-roxo-700 sm:text-lg">{b.texto}</p>
          </div>
        </Reveal>
      );
    case "lista":
      return (<section><Titulo titulo={b.titulo2} /><Lista b={b} /></section>);
    case "cartoes":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Cartoes b={b} /></section>);
    case "passos":
      return (<section><Titulo titulo={b.titulo} descricao={b.descricao} /><Passos b={b} /></section>);
    case "tabela":
      return (
        <section>
          <Titulo titulo={b.secao} descricao={b.descricao} />
          <TabelaTMin id={b.id} titulo={b.titulo} destacar={b.destacar} ate={b.ate} mostrarTitulo={b.mostrarTitulo !== false && !b.secao} />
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
