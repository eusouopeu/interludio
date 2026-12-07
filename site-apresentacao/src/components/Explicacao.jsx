// Dica de explicação: os textos que explicam (introdução das abas de dados, descrição dos gráficos, notas,
// fontes das seções e o glossário dos termos dos indicadores) saem da tela e ficam atrás de um ícone "i".
// Abre ao passar o mouse, ao focar com o teclado ou ao tocar; fecha com Esc, ao clicar fora ou ao sair.
// Na impressão, o texto volta a aparecer por extenso, porque o papel não tem dica.
import { useCallback, useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import glossario from "../conteudo/glossario.json";

const ICONE_INFO =
  "m11.25 11.25.041-.02a.75.75 0 0 1 1.063.852l-.708 2.836a.75.75 0 0 0 1.063.853l.041-.021M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9-3.75h.008v.008H12V8.25Z";

const MARGEM = 12;
const LARGURA = 320;

/* Posição da caixa: abaixo do botão se couber, senão acima; presa às bordas da janela (12 px). */
function calcularPosicao(botao, caixa) {
  const r = botao.getBoundingClientRect();
  const largura = Math.min(LARGURA, window.innerWidth - MARGEM * 2);
  const altura = caixa?.offsetHeight ?? 0;
  let left = r.left + r.width / 2 - largura / 2;
  left = Math.max(MARGEM, Math.min(left, window.innerWidth - largura - MARGEM));
  const cabeEmbaixo = r.bottom + 8 + altura <= window.innerHeight - MARGEM;
  const top = cabeEmbaixo || r.top - 8 - altura < MARGEM ? r.bottom + 8 : r.top - 8 - altura;
  return { left, top, width: largura };
}

/**
 * texto: o que a dica explica (string ou lista de strings, um parágrafo por item).
 * titulo: linha pequena em roxo no topo da caixa ("Sobre estes dados", "Nota", "Fonte", o termo...).
 * rotulo: com ele, o gatilho vira um selo com texto ("Sobre estes dados"); sem ele, só o ícone.
 * rotuloAcessivel: o que o leitor de tela anuncia no botão de ícone.
 */
export function Explicacao({ texto, titulo, rotulo, rotuloAcessivel, className = "", claro = false }) {
  const [aberta, setAberta] = useState(false);
  const [fixa, setFixa] = useState(false);
  const [pos, setPos] = useState(null);
  const botao = useRef(null);
  const caixa = useRef(null);
  const espera = useRef(null);
  const id = useId();
  const paragrafos = (Array.isArray(texto) ? texto : [texto]).filter(Boolean);

  const fechar = useCallback(() => {
    clearTimeout(espera.current);
    setAberta(false);
    setFixa(false);
  }, []);

  useLayoutEffect(() => {
    if (aberta && botao.current) setPos(calcularPosicao(botao.current, caixa.current));
  }, [aberta]);

  useEffect(() => {
    if (!aberta) return;
    const reposicionar = () => botao.current && setPos(calcularPosicao(botao.current, caixa.current));
    const tecla = (e) => e.key === "Escape" && (fechar(), botao.current?.focus());
    const fora = (e) => !botao.current?.contains(e.target) && !caixa.current?.contains(e.target) && fechar();
    window.addEventListener("scroll", reposicionar, true);
    window.addEventListener("resize", reposicionar);
    document.addEventListener("keydown", tecla);
    document.addEventListener("pointerdown", fora);
    return () => {
      window.removeEventListener("scroll", reposicionar, true);
      window.removeEventListener("resize", reposicionar);
      document.removeEventListener("keydown", tecla);
      document.removeEventListener("pointerdown", fora);
    };
  }, [aberta, fechar]);

  if (!paragrafos.length) return null;

  // Mouse: abre depois de 120 ms e fecha ao sair, a menos que a dica tenha sido fixada com um clique.
  const entrar = (e) => {
    if (e.pointerType !== "mouse") return;
    clearTimeout(espera.current);
    espera.current = setTimeout(() => setAberta(true), 120);
  };
  const sair = (e) => {
    if (e.pointerType !== "mouse" || fixa) return;
    clearTimeout(espera.current);
    espera.current = setTimeout(() => setAberta(false), 150);
  };

  const gatilho = rotulo
    ? "toque inline-flex min-h-controle-pequeno items-center gap-1 rounded-full border px-controle-x text-apoio font-semibold"
    : "toque inline-flex h-4 w-4 items-center justify-center rounded-full align-middle";
  const cores = aberta
    ? rotulo ? "border-primaria bg-primaria-suave text-primaria-forte" : "bg-primaria-suave text-primaria-forte"
    : rotulo ? "border-transparent bg-superficie text-texto-sub hover:border-primaria hover:text-primaria-forte" : claro === "destaque" ? "text-sobre-destaque-2 hover:text-sobre-destaque" : claro ? "text-sobre-primaria/80 hover:text-sobre-primaria" : "text-texto-sub/80 hover:bg-primaria-suave hover:text-primaria-forte";

  return (
    <>
      <span className={`no-print relative inline-flex ${className}`} onPointerEnter={entrar} onPointerLeave={sair}>
        <button
          ref={botao}
          type="button"
          aria-expanded={aberta}
          aria-describedby={aberta ? id : undefined}
          aria-label={rotulo ? undefined : rotuloAcessivel ?? `Explicação${titulo ? `: ${titulo}` : ""}`}
          onFocus={(e) => e.target.matches(":focus-visible") && setAberta(true)}
          onBlur={(e) => !caixa.current?.contains(e.relatedTarget) && !fixa && setAberta(false)}
          onClick={() => {
            if (aberta && fixa) return fechar();
            setAberta(true);
            setFixa(true);
          }}
          className={`cursor-pointer transition-colors ${gatilho} ${cores}`}
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className={rotulo ? "h-3.5 w-3.5 shrink-0" : "h-4 w-4"} aria-hidden="true">
            <path d={ICONE_INFO} />
          </svg>
          {rotulo && <span>{rotulo}</span>}
        </button>
        {aberta && (
          <span
            ref={caixa}
            role="tooltip"
            id={id}
            onPointerEnter={() => clearTimeout(espera.current)}
            onPointerLeave={sair}
            style={pos ? { position: "fixed", left: pos.left, top: pos.top, width: pos.width } : { position: "fixed", left: 0, top: 0, width: Math.min(LARGURA, window.innerWidth - MARGEM * 2), visibility: "hidden" }}
            className="z-50 block rounded-controle bg-superficie p-3 shadow-camada text-left text-micro leading-relaxed font-normal tracking-normal text-texto-2 normal-case animate-entrar"
          >
            {titulo && <span className="mb-1 block text-apoio font-bold tracking-rotulo text-rotulo-cartao uppercase">{titulo}</span>}
            {paragrafos.map((p, i) => (
              <span key={i} className={`block ${i ? "mt-2" : ""}`}>{p}</span>
            ))}
          </span>
        )}
      </span>
      {/* No papel, a explicação por extenso. */}
      <span className="hidden text-apoio leading-relaxed text-texto-sub print:block">{paragrafos.join(" ")}</span>
    </>
  );
}

/* Linha com o selo "Sobre estes dados" (introdução das abas de dados de apoio). */
export function SobreEstesDados({ texto, className = "mb-6" }) {
  if (!texto) return null;
  return (
    <div className={className}>
      <Explicacao texto={texto} titulo="Sobre estes dados" rotulo="Sobre estes dados" />
    </div>
  );
}

/* Glossário dos indicadores: acha o termo pelo rótulo do cartão ("TIR real" → TIR). */
const TERMOS = glossario.termos.map((t) => ({ ...t, re: new RegExp(t.padrao, "i") }));
export function termoDo(rotulo) {
  if (!rotulo) return null;
  return TERMOS.find((t) => t.re.test(rotulo)) ?? null;
}

/* Ícone de glossário ao lado do rótulo de um indicador; nada, se o termo não estiver no glossário. */
export function DicaTermo({ rotulo, explicacao, claro }) {
  const t = explicacao ? { termo: rotulo, texto: explicacao } : termoDo(rotulo);
  if (!t) return null;
  return <Explicacao texto={t.texto} titulo={t.termo} rotuloAcessivel={`O que é ${t.termo}?`} claro={claro} className="ml-1 -my-1" />;
}
