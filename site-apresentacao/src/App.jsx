import { lazy, Suspense, useEffect, useState, useCallback } from "react";
import { ABAS as SECOES, META, BARRA, NOTION, RODAPE, secoesDe } from "./conteudo";
import { partesCabecalho, CLASSE_BOTAO_ICONE } from "./components/ui";
import { semNumero } from "./components/blocos";
import { Busca, rolarAteTermo, ehMac } from "./components/Busca";
import { Icone as Heroicone, ICONE_ABA } from "./icones";
import Secao from "./sections/Secao";

// Abas de dados têm componente próprio; as do plano usam a aba genérica (conteudo/abas/). As de dados usam o
// Recharts e entram em pedaços separados do bundle, baixados só quando a aba abre.
const ESPECIAIS = {
  panorama: lazy(() => import("./sections/S8Panorama")),
  metropoles: lazy(() => import("./sections/S9Metropoles")),
  regioes: lazy(() => import("./sections/S10Regioes")),
  conteudo: lazy(() => import("./sections/S11Conteudo")),
};

const GRUPOS = [...new Set(SECOES.map((s) => s.grupo))];

/* Endereços antigos de seções fundidas ou removidas: "Demanda no mês maduro" (7) e "Escada da demanda" (8)
   entraram na seção Demanda (6) do Plano de marketing. A aba de auditoria saiu (19/12/2026): os resultados ficam na
   página do Notion, com link na seção Validação da Metodologia. */
const REDIRECIONAR = { "marketing/7": "marketing/6", "marketing/8": "marketing/6", auditorias: "metodologia/4" };

/* Endereço: #<aba> ou #<aba>/<seção>, com a seção contada a partir de 1. */
function lerHash() {
  const antigo = window.location.hash.replace("#", "");
  if (REDIRECIONAR[antigo]) window.history.replaceState(null, "", `#${REDIRECIONAR[antigo]}`);
  const [id, n] = (REDIRECIONAR[antigo] ?? antigo).split("/");
  const aba = SECOES.find((s) => s.id === id) ?? SECOES[0];
  const total = secoesDe(aba)?.length ?? 1;
  const sec = Math.min(Math.max((parseInt(n, 10) || 1) - 1, 0), total - 1);
  return { id: aba.id, sec };
}

/* Ícones Heroicons (outline, 24): sol, lua e monitor. */
const ICONES = {
  claro: "M12 3v2.25m6.364.386-1.591 1.591M21 12h-2.25m-.386 6.364-1.591-1.591M12 18.75V21m-4.773-4.227-1.591 1.591M5.25 12H3m4.227-4.773L5.636 5.636M15.75 12a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0Z",
  escuro: "M21.752 15.002A9.72 9.72 0 0 1 18 15.75c-5.385 0-9.75-4.365-9.75-9.75 0-1.33.266-2.597.748-3.752A9.753 9.753 0 0 0 3 11.25C3 16.635 7.365 21 12.75 21a9.753 9.753 0 0 0 9.002-5.998Z",
};
const Icone = ({ nome, className = "h-6 w-6" }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
    <path d={ICONES[nome]} />
  </svg>
);

/* Tema: claro sempre por padrão (não segue o sistema); a escolha feita no botão fica salva neste navegador. */
function useTema() {
  const [tema, setTema] = useState(() => {
    try { return localStorage.getItem("tema") === "escuro" ? "escuro" : "claro"; } catch { return "claro"; }
  });
  useEffect(() => {
    document.documentElement.setAttribute("data-tema", tema);
    try { localStorage.setItem("tema", tema); } catch { /* sem armazenamento */ }
  }, [tema]);
  const escuro = tema === "escuro";
  return [escuro, () => setTema(escuro ? "claro" : "escuro")];
}

/* Botão-ícone que alterna entre o tema claro e o escuro: mostra o tema para o qual vai mudar. */
function BotaoTema({ escuro, alternar, className = "" }) {
  const dica = escuro ? "Usar o tema claro" : "Usar o tema escuro";
  return (
    <button
      onClick={alternar}
      title={dica}
      aria-label={dica}
      className={`${CLASSE_BOTAO_ICONE} ${className}`}
    >
      <Icone nome={escuro ? "claro" : "escuro"} />
    </button>
  );
}


export default function App() {
  const [pos, setPos] = useState(() => lerHash());
  const { id: ativa, sec } = pos;
  const [escuro, alternarTema] = useTema();
  const [busca, setBusca] = useState(false);

  const indice = SECOES.findIndex((s) => s.id === ativa);
  const Especial = ESPECIAIS[ativa];

  const aba = SECOES[indice];
  const secoes = secoesDe(aba);
  const totalSec = secoes?.length ?? 1;

  // ultima: abre a aba na última seção (ao voltar de uma aba para a anterior pelo teclado).
  const ir = useCallback((id, s = 0, ultima = false) => {
    const alvo = SECOES.find((x) => x.id === id);
    const n = ultima ? (secoesDe(alvo)?.length ?? 1) - 1 : s;
    setPos({ id, sec: n });
    window.location.hash = n > 0 ? `${id}/${n + 1}` : id;
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);
  const irSecao = useCallback((s) => ir(ativa, s), [ativa, ir]);

  useEffect(() => {
    const aoMudarHash = () => setPos(lerHash());
    window.addEventListener("hashchange", aoMudarHash);
    return () => window.removeEventListener("hashchange", aoMudarHash);
  }, []);


  // Setas do teclado passam as seções; na primeira ou na última, passam para a aba vizinha.
  useEffect(() => {
    const aoTeclar = (e) => {
      if (busca || e.target?.matches?.("input, textarea") || e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === "ArrowRight") {
        if (sec < totalSec - 1) ir(ativa, sec + 1);
        else if (indice < SECOES.length - 1) ir(SECOES[indice + 1].id);
      }
      if (e.key === "ArrowLeft") {
        if (sec > 0) ir(ativa, sec - 1);
        else if (indice > 0) ir(SECOES[indice - 1].id, 0, true);
      }
    };
    window.addEventListener("keydown", aoTeclar);
    return () => window.removeEventListener("keydown", aoTeclar);
  }, [indice, ir, ativa, sec, totalSec, busca]);

  const [gaveta, setGaveta] = useState(false);

  // Busca: "/" (fora de um campo) e Ctrl/⌘+K abrem; o mesmo atalho fecha.
  useEffect(() => {
    const aoTeclar = (e) => {
      const emCampo = e.target?.matches?.("input, textarea, [contenteditable]");
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setBusca((v) => !v); }
      else if (e.key === "/" && !emCampo && !busca) { e.preventDefault(); setBusca(true); }
    };
    window.addEventListener("keydown", aoTeclar);
    return () => window.removeEventListener("keydown", aoTeclar);
  }, [busca]);

  // Resultado da busca: abre a aba e a seção e rola até o termo.
  const irBusca = useCallback(({ abaId, sec, termo }) => {
    setPos({ id: abaId, sec });
    window.location.hash = sec > 0 ? `${abaId}/${sec + 1}` : abaId;
    window.scrollTo({ top: 0, behavior: "instant" });
    if (termo) setTimeout(() => rolarAteTermo(termo), 150);
  }, []);
  const atalho = ehMac() ? "⌘K" : "Ctrl K";
  // Anterior e próximo passam primeiro pelas seções da aba; na primeira ou na última, vão para a aba vizinha.
  const navAba = (alvo, ultima) => alvo && { titulo: alvo.titulo, sub: partesCabecalho(alvo).sub, icone: ICONE_ABA[alvo.rotulo], ir: () => ir(alvo.id, 0, ultima) };
  const navSecao = (s) => ({ titulo: semNumero(secoes[s].titulo ?? secoes[s].rotulo), sub: aba.titulo, icone: ICONE_ABA[aba.rotulo], ir: () => ir(ativa, s) });
  const anterior = sec > 0 ? navSecao(sec - 1) : navAba(SECOES[indice - 1], true);
  const proxima = sec < totalSec - 1 ? navSecao(sec + 1) : navAba(SECOES[indice + 1], false);

  const itemAba = (s, aoClicar) => {
    const ativo = s.id === ativa;
    return (
      <li key={s.id}>
        <button
          onClick={() => { ir(s.id); aoClicar?.(); }}
          aria-current={ativo ? "page" : undefined}
          className={`relative flex min-h-controle w-full cursor-pointer items-center gap-3 rounded-controle px-controle-x py-1 text-left transition-colors ${ativo ? "bg-aba-ativa" : "hover:bg-borda/60"}`}
        >
          {ativo && <span className="absolute inset-y-1.5 left-0 w-[3px] rounded-full bg-primaria" />}
          <Heroicone nome={ICONE_ABA[s.rotulo] ?? "BookOpen"} className={`h-5 w-5 shrink-0 ${ativo ? "text-primaria" : "text-texto-sub"}`} />
          <span className={`min-w-0 flex-1 truncate text-apoio ${ativo ? "font-semibold text-primaria-forte" : "font-medium text-texto-2"}`}>{s.titulo}</span>
        </button>
        {ativo && <SecoesDaAba secoes={secoes} atual={sec} ir={(i) => { ir(s.id, i); aoClicar?.(); }} />}
      </li>
    );
  };

  const navegacao = (aoClicar) => GRUPOS.map((g, gi) => (
    <div key={g} className={gi > 0 ? "mt-6" : ""}>
      <p className="px-3 pt-2 pb-1 text-apoio font-semibold tracking-rotulo text-rotulo-barra uppercase">{g}</p>
      <ul className="space-y-1">{SECOES.filter((s) => s.grupo === g).map((s) => itemAba(s, aoClicar))}</ul>
    </div>
  ));

  // Bases e auditorias ficam no Notion: o link fecha a barra lateral, depois das abas.
  const linkNotion = (
    <a
      href={NOTION.url}
      target="_blank"
      rel="noreferrer"
      title={NOTION.dica}
      className="mt-6 flex min-h-controle w-full items-center gap-3 rounded-controle border border-borda px-controle-x py-1 text-apoio font-medium text-texto-2 transition-colors hover:border-primaria hover:text-primaria-forte"
    >
      <Heroicone nome="CircleStack" className="h-5 w-5 shrink-0 text-texto-sub" />
      <span className="min-w-0 flex-1">{NOTION.titulo}</span>
      <Heroicone nome="ArrowUpRight" className="h-4 w-4 shrink-0 text-texto-sub" />
    </a>
  );

  const autor = (
    <div className="flex items-center justify-between gap-2 border-t border-borda px-6 py-4">
      <p className="min-w-0 truncate text-apoio font-semibold">{META.autor}</p>
      <div className="flex shrink-0 gap-2">
        <BotaoTema escuro={escuro} alternar={alternarTema} />
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-barra font-sans text-texto">
      <a href="#conteudo-principal" className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-controle focus:bg-primaria focus:px-3 focus:py-2 focus:text-sobre-primaria">
        Pular para o conteúdo
      </a>

      {/* ─────────── Barra lateral (telas grandes) ─────────── */}
      <aside className="no-print fixed inset-y-0 left-0 z-40 hidden w-64 shrink-0 flex-col border-r border-borda bg-barra lg:flex">
        <div className="px-6 pt-6 pb-4">
          <p className="font-display text-chamada font-bold">{META.titulo}</p>
          <p className="mt-1 text-apoio text-texto-sub">{META.subtitulo.split(",")[0]}</p>
          <button
            type="button"
            onClick={() => setBusca(true)}
            title={`Buscar (/ ou ${atalho})`}
            className="toque mt-4 flex h-controle w-full cursor-pointer items-center gap-2 rounded-full bg-fundo px-controle-x text-left text-apoio text-texto-sub transition-colors hover:bg-primaria-suave hover:text-primaria-forte"
          >
            <Heroicone nome="MagnifyingGlass" className="h-5 w-5 shrink-0" />
            <span className="flex-1">Buscar</span>
            <kbd className="font-sans font-semibold">{atalho}</kbd>
          </button>
        </div>
        <nav className="flex-1 overflow-y-auto px-3 pb-4" aria-label={BARRA.rotuloNavegacao}>{navegacao()}{linkNotion}</nav>
        {autor}
      </aside>

      {/* ─────────── Gaveta (telas pequenas e médias) ─────────── */}
      {gaveta && (
        <div className="no-print fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true" aria-label={BARRA.rotuloNavegacao}>
          <button className="absolute inset-0 cursor-default bg-texto/40" aria-label="Fechar o menu" onClick={() => setGaveta(false)} />
          <aside className="absolute inset-y-0 left-0 flex w-72 max-w-[85vw] flex-col bg-barra shadow-camada">
            <div className="flex items-center justify-between px-6 pt-6 pb-3">
              <p className="font-display text-titulo font-bold sm:text-chamada">{META.titulo}</p>
              <button onClick={() => setGaveta(false)} aria-label="Fechar o menu" title="Fechar" className={CLASSE_BOTAO_ICONE}>
                <Heroicone nome="XMark" className="h-6 w-6" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto px-3 pb-4">{navegacao(() => setGaveta(false))}{linkNotion}</nav>
            {autor}
          </aside>
        </div>
      )}

      {/* ─────────── Conteúdo ─────────── */}
      <div className="papel-milimetrado flex min-w-0 flex-1 flex-col lg:pl-64">
        <header className="no-print sticky top-0 z-20 flex items-center gap-2 border-b border-borda bg-barra px-2 py-1 lg:hidden">
          <button onClick={() => setGaveta(true)} aria-label="Abrir o menu" title="Menu" className={CLASSE_BOTAO_ICONE}>
            <Heroicone nome="Bars3" className="h-6 w-6" />
          </button>
          <span className="shrink-0 text-apoio font-bold text-primaria tabular-nums">{SECOES[indice].rotulo !== "--" ? SECOES[indice].rotulo : ""}</span>
          <span className="min-w-0 flex-1 truncate font-display text-corpo font-bold">{SECOES[indice].titulo}</span>
          <button onClick={() => setBusca(true)} aria-label="Buscar" title="Buscar" className={CLASSE_BOTAO_ICONE}>
            <Heroicone nome="MagnifyingGlass" className="h-6 w-6" />
          </button>
        </header>

        <div className="no-print sticky top-0 z-10 hidden h-[3px] w-full bg-borda lg:block" role="progressbar" aria-valuemin={1} aria-valuemax={SECOES.length} aria-valuenow={indice + 1} aria-label="Progresso da apresentação">
          <div className="h-full bg-primaria transition-[width] duration-(--dur-camada) ease-move" style={{ width: `${((indice + 1) / SECOES.length) * 100}%` }} />
        </div>

        <div className="flex w-full flex-1 px-(--margem-tela)">
          <main id="conteudo-principal" className="mx-auto w-full max-w-(--largura-conteudo) min-w-0 flex-1 pt-(--topo-pagina) pb-(--fim-pagina)">
            {Especial ? (
              <div className="flex flex-col gap-6">
                <Suspense fallback={<p className="text-apoio text-texto-sub">Carregando os dados…</p>}><Especial key={ativa} /></Suspense>
              </div>
            ) : (
              <Secao key={ativa} aba={aba} secoes={secoes} atual={sec} irPara={irSecao} />
            )}
          </main>
        </div>

        <footer className="no-print border-t border-borda">
          <div className="mx-auto grid w-full max-w-[calc(var(--largura-conteudo)+2*var(--margem-tela))] auto-rows-fr grid-cols-1 gap-4 px-(--margem-tela) py-6 sm:grid-cols-2">
            <CartaoNav alvo={anterior} lado="anterior" />
            <CartaoNav alvo={proxima} lado="proxima" />
          </div>
          {!proxima && <p className="pb-6 text-center text-apoio text-texto-sub">{RODAPE.fim}</p>}
        </footer>
      </div>
      {busca && <Busca fechar={() => setBusca(false)} aoIr={irBusca} />}
    </div>
  );
}

/* Cartões de anterior e próximo: sempre com a mesma largura e a mesma altura (grade de duas colunas de
   linhas iguais); a linha de apoio aparece nos dois ou em nenhum, e o lado sem destino fica vazio. */
function CartaoNav({ alvo, lado }) {
  if (!alvo) return <span className="hidden sm:block" aria-hidden="true" />;
  const { sub } = alvo;
  return (
    <button
      onClick={alvo.ir}
      className={`flex h-full min-h-22 w-full min-w-0 cursor-pointer items-center gap-4 rounded-card border border-borda-card bg-superficie p-4 transition-colors hover:border-primaria ${lado === "proxima" ? "flex-row-reverse text-right" : "text-left"}`}
    >
      <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-controle bg-petroleo-suave text-petroleo">
        <Heroicone nome={alvo.icone ?? "BookOpen"} />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block text-apoio text-texto-sub">{lado === "proxima" ? "Próximo" : "Anterior"}</span>
        <span className="block truncate text-corpo font-semibold text-texto">{alvo.titulo}</span>
        <span className="hidden truncate text-apoio text-texto-sub sm:block">{sub || "\u00a0"}</span>
      </span>
      <Heroicone nome={lado === "proxima" ? "ArrowRight" : "ArrowLeft"} className="h-5 w-5 shrink-0 text-texto-sub" />
    </button>
  );
}


/* Seções da aba ativa, recuadas sob o nome dela na barra lateral; a atual em roxo. */
function SecoesDaAba({ secoes, atual, ir }) {
  if (!secoes || secoes.length < 2) return null;
  return (
    <ul aria-label="Seções da aba" className="mt-1 mb-2 ml-6 space-y-1 border-l border-borda">
      {secoes.map((x, i) => (
        <li key={x.arquivo}>
          <button
            type="button"
            onClick={() => ir(i)}
            aria-current={i === atual ? "step" : undefined}
            className={`toque -ml-px block min-h-controle-pequeno w-full cursor-pointer border-l-2 py-1 pr-2 pl-3 text-left text-apoio leading-snug ${i === atual ? "border-primaria font-semibold text-primaria-forte" : "border-transparent text-texto-sub hover:text-texto"}`}
          >
            {semNumero(x.rotulo ?? x.titulo)}
          </button>
        </li>
      ))}
    </ul>
  );
}
