// Formatação pt-BR e cores dos gráficos das abas de resultados do B1.
/* Formatação pt-BR usada nas abas de resultados do B1. */
export const num = (v, dec = 0) =>
  v == null
    ? "–"
    : Number(v).toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
export const reais = (v) => (v == null ? "–" : `R$ ${num(v, 2)}`);
export const pct = (v, dec = 0) => (v == null ? "–" : `${num(v * 100, dec)}%`);
export const hora = (v) => {
  if (v == null) return "–";
  const h = Math.floor(v) % 24;
  const m = Math.round((v % 1) * 60);
  return m ? `${h}h${String(m).padStart(2, "0")}` : `${h}h`;
};
/* Milhares por extenso em algarismos (15.000, não "15 mil"); milhões ficam com "mi". */
/* Números de zero a dez por extenso (padrão UFBA); acima disso, em algarismos. `maiuscula` para início de frase. */
const EXTENSO = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez"];
export const extenso = (n, maiuscula = false) => {
  const s = Number.isInteger(n) && n >= 0 && n <= 10 ? EXTENSO[n] : num(n);
  return maiuscula ? s.charAt(0).toUpperCase() + s.slice(1) : s;
};
export const milhar = (v) => (v == null ? "–" : v >= 1e6 ? `${num(v / 1e6, 2)} mi` : num(v));

/* Formata um valor conforme a unidade da variável no JSON gerado pelo script. */
export function porUnidade(v, unidade) {
  if (v == null) return "–";
  if (unidade === "R$") return reais(v);
  if (unidade === "%") return pct(v, 2);
  if (unidade === "hora do dia") return hora(v);
  if (unidade === "1 a 5") return num(v, 2);
  return Math.abs(v) >= 100 ? num(v) : num(v, Number.isInteger(v) ? 0 : 1);
}

/* Cores dos gráficos (SVG não lê as classes do Tailwind), pelas variáveis de index.css. Séries em degraus da
   primária: o item que importa à decisão (Salvador, o Nordeste) em `principal` e os demais em `clara`.
   `alerta` só para estado (amostra fora do critério); cor semântica não decora série. */
export const COR = {
  principal: "var(--primaria)",
  clara: "var(--serie-2)",
  neutra: "var(--borda-forte)",
  referencia: "var(--texto-sub)",
  alerta: "var(--alerta)",
  grade: "var(--borda)",
  texto: "var(--texto-2)",
};

/* Texto dos gráficos no tamanho de apoio (--text-apoio, 14 px), em IBM Plex Mono. */
export const TAMANHO_APOIO = 14;
export const eixo = { fontSize: TAMANHO_APOIO, fill: COR.texto, fontFamily: "IBM Plex Mono, ui-monospace, monospace" };
