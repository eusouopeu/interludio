// Busca do site (design-standards.md, "Busca"): lupa sempre visível, atalhos "/" e Ctrl/⌘+K, buscas recentes
// antes de digitar, resultados na hora com o termo destacado, agrupados por tipo, e tolerância a acento e
// maiúscula. Procura nos títulos das abas, nos títulos das seções e no texto dos blocos dos dois modos.
import { useEffect, useMemo, useRef, useState } from "react";
import { ABAS } from "../conteudo";
import tabelas from "../conteudo/tabelas.json";
import { semNumero } from "./blocos";
import { Icone, ICONE_ABA } from "../icones";

const CHAVE_RECENTES = "buscas-recentes";
const MAX_RECENTES = 5;
const MAX_TRECHOS = 12;
const IGNORAR = new Set(["tipo", "id", "arquivo", "cor", "tom", "icone", "colunas", "destacar", "excluir", "rotulos", "unidade", "legenda"]);

/* Texto sem acento e em minúsculas, com o mapa de cada letra para a posição no original (para destacar). */
export function normalizar(texto) {
  let s = "";
  const mapa = [];
  for (let i = 0; i < texto.length; i++) {
    const n = texto[i].normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    for (const c of n) {
      s += c;
      mapa.push(i);
    }
  }
  return { s, mapa };
}
const chave = (t) => normalizar(t).s.replace(/\s+/g, " ").trim();
const limpar = (t) => t.replace(/\*\*/g, "").replace(/\s+/g, " ").trim();

/* Todos os textos de um bloco, inclusive dos blocos dentro de abas, sanfonas e grades. */
function textosDe(valor, saida = [], nomeChave = "") {
  if (typeof valor === "string") {
    if (!IGNORAR.has(nomeChave) && valor.length >= 3) saida.push(limpar(valor));
  } else if (Array.isArray(valor)) {
    valor.forEach((v) => textosDe(v, saida, nomeChave));
  } else if (valor && typeof valor === "object") {
    if (valor.tipo === "tabela" && tabelas[valor.id]) saida.push(limpar(`${valor.id} ${tabelas[valor.id].titulo}`));
    for (const [k, v] of Object.entries(valor)) textosDe(v, saida, k);
  }
  return saida;
}

/* Índice montado uma vez: abas, seções (por modo) e trechos de texto. */
function montarIndice() {
  const itens = [];
  for (const aba of ABAS) {
    const base = { abaId: aba.id, rotulo: aba.rotulo, abaTitulo: aba.titulo };
    itens.push({ ...base, tipo: "aba", sec: 0, modo: null, titulo: aba.titulo, texto: [aba.subtituloLongo ?? aba.subtitulo, aba.capitulo].filter(Boolean).join(" · ") });
    for (const modo of ["simples", "completo"]) {
      (aba.secoes?.[modo] ?? []).forEach((s, sec) => {
        const titulo = semNumero(s.rotulo ?? s.titulo ?? "");
        if (titulo) itens.push({ ...base, tipo: "secao", sec, modo, titulo, texto: "" });
        for (const t of textosDe(s.blocos)) itens.push({ ...base, tipo: "trecho", sec, modo, titulo: titulo || aba.titulo, texto: t });
      });
    }
  }
  return itens.map((x) => ({ ...x, chaveTitulo: chave(x.titulo), chaveTexto: chave(x.texto) }));
}

/* Trecho de até ~130 caracteres em volta do termo, com o termo destacado. */
function Destaque({ texto, termo, recorte = false }) {
  const { s, mapa } = normalizar(texto);
  const pos = s.indexOf(termo);
  if (pos < 0 || !termo) return texto;
  let ini = mapa[pos];
  let fim = mapa[pos + termo.length - 1] + 1;
  let antes = texto.slice(0, ini);
  let depois = texto.slice(fim);
  if (recorte) {
    if (antes.length > 50) antes = `…${antes.slice(antes.length - 50).replace(/^\S*\s/, "")}`;
    if (depois.length > 80) depois = `${depois.slice(0, 80).replace(/\s\S*$/, "")}…`;
  }
  return (
    <>
      {antes}
      <mark className="rounded-marca bg-primaria-suave font-semibold text-primaria-forte">{texto.slice(ini, fim)}</mark>
      {depois}
    </>
  );
}

function lerRecentes() {
  try { return JSON.parse(localStorage.getItem(CHAVE_RECENTES) ?? "[]"); } catch { return []; }
}
function guardarRecente(q) {
  const lista = [q, ...lerRecentes().filter((x) => chave(x) !== chave(q))].slice(0, MAX_RECENTES);
  try { localStorage.setItem(CHAVE_RECENTES, JSON.stringify(lista)); } catch { /* sem armazenamento */ }
}

export const ehMac = () => typeof navigator !== "undefined" && /Mac|iPhone|iPad/.test(navigator.platform ?? navigator.userAgent);

/* Painel da busca, montado só enquanto está aberto (cada abertura começa vazia). `aoIr({ abaId, sec, modo, termo })` leva ao resultado escolhido. */
export function Busca({ fechar, modo, aoIr }) {
  const indice = useMemo(() => montarIndice(), []);
  const [q, setQ] = useState("");
  const [ativo, setAtivo] = useState(0);
  const campo = useRef(null);
  const lista = useRef(null);
  const termo = chave(q);

  // Abre com o campo em foco e a página parada; ao fechar, o foco volta para onde estava.
  useEffect(() => {
    const voltar = document.activeElement;
    const rolagem = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    campo.current?.focus();
    return () => {
      document.body.style.overflow = rolagem;
      voltar?.focus?.();
    };
  }, []);

  const grupos = useMemo(() => {
    if (!termo) return [];
    const abas = indice.filter((x) => x.tipo === "aba" && (x.chaveTitulo.includes(termo) || x.chaveTexto.includes(termo)));
    // Seções e trechos: o modo em uso primeiro; o mesmo título ou texto do outro modo não se repete.
    const doModo = (x) => (x.modo === modo ? 0 : 1);
    const unicos = (lista, k) => {
      const vistos = new Set();
      return lista.sort((a, b) => doModo(a) - doModo(b)).filter((x) => {
        const id = `${x.abaId}|${k(x)}`;
        if (vistos.has(id)) return false;
        vistos.add(id);
        return true;
      });
    };
    const secoes = unicos(indice.filter((x) => x.tipo === "secao" && x.chaveTitulo.includes(termo)), (x) => x.chaveTitulo);
    const trechos = unicos(indice.filter((x) => x.tipo === "trecho" && x.chaveTexto.includes(termo)), (x) => x.chaveTexto).slice(0, MAX_TRECHOS);
    return [
      { nome: "Abas", itens: abas },
      { nome: "Seções", itens: secoes },
      { nome: "No texto", itens: trechos },
    ].filter((g) => g.itens.length);
  }, [termo, indice, modo]);
  const planos = grupos.flatMap((g) => g.itens);
  const recentes = termo ? [] : lerRecentes();

  useEffect(() => {
    lista.current?.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: "nearest" });
  }, [ativo]);

  const escolher = (x) => {
    guardarRecente(q.trim());
    fechar();
    aoIr({ abaId: x.abaId, sec: x.sec, modo: x.modo, termo: x.tipo === "trecho" ? termo : null });
  };
  const aoTeclar = (e) => {
    if (e.key === "Escape") { e.preventDefault(); fechar(); }
    else if (e.key === "ArrowDown" && planos.length) { e.preventDefault(); setAtivo((i) => (i + 1) % planos.length); }
    else if (e.key === "ArrowUp" && planos.length) { e.preventDefault(); setAtivo((i) => (i - 1 + planos.length) % planos.length); }
    else if (e.key === "Enter" && planos[ativo]) { e.preventDefault(); escolher(planos[ativo]); }
  };

  let n = -1;
  return (
    <div className="no-print fixed inset-0 z-50" role="dialog" aria-modal="true" aria-label="Buscar no site">
      <button type="button" className="absolute inset-0 cursor-default bg-texto/40" aria-label="Fechar a busca" tabIndex={-1} onClick={fechar} />
      <div className="relative mx-auto flex h-full w-full max-w-160 flex-col overflow-hidden bg-superficie shadow-camada animate-entrar sm:mt-24 sm:h-auto sm:max-h-140 sm:w-[calc(100%-2*var(--margem-tela))] sm:rounded-folha">
        <div className="flex items-center gap-2 border-b-2 border-borda px-2 transition-colors focus-within:border-foco sm:px-4">
          <Icone nome="MagnifyingGlass" className="ml-2 h-6 w-6 shrink-0 text-texto-sub sm:ml-0" />
          <input
            ref={campo}
            type="text"
            enterKeyHint="search"
            value={q}
            onChange={(e) => { setQ(e.target.value); setAtivo(0); }}
            onKeyDown={aoTeclar}
            placeholder="Buscar seções, termos e números"
            aria-label="Buscar no site"
            aria-controls="resultados-busca"
            aria-activedescendant={planos.length ? `resultado-${ativo}` : undefined}
            autoComplete="off"
            spellCheck={false}
            className="min-h-14 min-w-0 flex-1 bg-transparent text-corpo text-texto outline-none placeholder:text-texto-sub focus-visible:outline-none"
          />
          <button type="button" onClick={fechar} aria-label="Fechar a busca" title="Fechar (Esc)" className="inline-flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center rounded-full text-texto-sub transition-colors hover:bg-primaria-suave hover:text-primaria">
            <Icone nome="XMark" className="h-6 w-6" />
          </button>
        </div>

        <div ref={lista} id="resultados-busca" role="listbox" aria-label="Resultados" className="min-h-0 flex-1 overflow-y-auto p-2 sm:p-3">
          {!termo && (
            <div className="space-y-6 p-2">
              {recentes.length > 0 && (
                <section>
                  <p className="px-2 pb-2 text-apoio font-semibold tracking-rotulo text-texto-sub uppercase">Buscas recentes</p>
                  <ul>
                    {recentes.map((r) => (
                      <li key={r}>
                        <button type="button" onClick={() => { setQ(r); setAtivo(0); }} className="flex min-h-11 w-full cursor-pointer items-center gap-3 rounded-controle px-2 text-left text-corpo text-texto transition-colors hover:bg-suave">
                          <Icone nome="Clock" className="h-5 w-5 shrink-0 text-texto-sub" />
                          {r}
                        </button>
                      </li>
                    ))}
                  </ul>
                </section>
              )}
              <section>
                <p className="px-2 pb-2 text-apoio font-semibold tracking-rotulo text-texto-sub uppercase">Ir para a aba</p>
                <ul className="flex flex-wrap gap-2 px-2">
                  {ABAS.map((a) => (
                    <li key={a.id}>
                      <button type="button" onClick={() => { fechar(); aoIr({ abaId: a.id, sec: 0, modo: null, termo: null }); }} className="inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-full bg-fundo px-4 text-apoio text-texto transition-colors hover:bg-primaria-suave hover:text-primaria-forte">
                        {a.rotulo !== "--" && <span className="font-semibold text-primaria">{a.rotulo}</span>}
                        {a.titulo}
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            </div>
          )}

          {termo && planos.length === 0 && (
            <div className="flex flex-col items-center gap-3 px-6 py-12 text-center">
              <Icone nome="MagnifyingGlass" className="h-8 w-8 text-texto-sub" />
              <p className="text-corpo font-semibold text-texto">Nada encontrado para “{q.trim()}”</p>
              <p className="text-apoio text-texto-sub">Confira a grafia ou tente uma palavra só, como “demanda” ou “VPL”.</p>
              <button type="button" onClick={() => { setQ(""); campo.current?.focus(); }} className="mt-1 inline-flex min-h-11 cursor-pointer items-center rounded-controle bg-primaria-suave px-4 text-apoio font-semibold text-primaria-forte hover:bg-serie-1">
                Limpar a busca
              </button>
            </div>
          )}

          {grupos.map((g) => (
            <section key={g.nome} className="mb-2">
              <p className="px-3 pt-3 pb-2 text-apoio font-semibold tracking-rotulo text-texto-sub uppercase">{g.nome}</p>
              <ul>
                {g.itens.map((x) => {
                  n += 1;
                  const i = n;
                  const outroModo = x.modo && x.modo !== modo;
                  return (
                    <li key={`${x.tipo}-${x.abaId}-${x.modo}-${x.sec}-${i}`}>
                      <button
                        type="button"
                        id={`resultado-${i}`}
                        role="option"
                        aria-selected={i === ativo}
                        onMouseMove={() => setAtivo(i)}
                        onClick={() => escolher(x)}
                        className={`flex min-h-11 w-full cursor-pointer items-start gap-3 rounded-controle px-3 py-2 text-left transition-colors ${i === ativo ? "bg-suave" : ""}`}
                      >
                        <span className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-controle bg-primaria-suave text-primaria">
                          <Icone nome={ICONE_ABA[x.rotulo] ?? "BookOpen"} className="h-5 w-5" />
                        </span>
                        <span className="min-w-0 flex-1">
                          <span className="block text-corpo font-semibold text-texto">
                            {x.tipo === "trecho" ? x.titulo : <Destaque texto={x.titulo} termo={termo} />}
                          </span>
                          {x.tipo === "trecho" && (
                            <span className="mt-1 block text-apoio text-texto-2"><Destaque texto={x.texto} termo={termo} recorte /></span>
                          )}
                          <span className="mt-1 flex flex-wrap items-center gap-2 text-apoio text-texto-sub">
                            {x.tipo === "aba" && x.texto ? <Destaque texto={x.texto} termo={termo} recorte /> : <span>{x.rotulo !== "--" ? `${x.rotulo} · ` : ""}{x.abaTitulo}</span>}
                            {outroModo && <span className="rounded-full bg-fundo px-2 text-apoio text-texto-sub">modo {x.modo}</span>}
                          </span>
                        </span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>

        <p className="hidden border-t border-borda px-4 py-2 text-apoio text-texto-sub sm:block">
          <kbd className="font-semibold">↑</kbd> <kbd className="font-semibold">↓</kbd> para escolher · <kbd className="font-semibold">Enter</kbd> para abrir · <kbd className="font-semibold">Esc</kbd> para fechar
        </p>
      </div>
    </div>
  );
}

/* Rola até o primeiro trecho da página que contém o termo, depois que a seção abre. */
export function rolarAteTermo(termo) {
  const main = document.getElementById("conteudo-principal");
  if (!main || !termo) return;
  const andar = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  for (let no = andar.nextNode(); no; no = andar.nextNode()) {
    if (!no.parentElement?.offsetParent) continue;
    if (normalizar(no.textContent).s.includes(termo)) {
      no.parentElement.closest("p, li, td, th, h2, h3, figcaption, div")?.scrollIntoView({ behavior: "smooth", block: "center" });
      return;
    }
  }
}
