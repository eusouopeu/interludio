// Junta o conteúdo do site. As abas do plano vêm de conteudo/abas/: uma pasta por aba, com _aba.yaml e duas
// a subpasta completo/, com um .yaml por seção (o modo simples, de slides, saiu do site),
// na ordem do número no nome. As abas de dados de apoio e a moldura do site vêm de conteudo/site.json.
import yaml from "js-yaml";
import site from "./conteudo/site.json";

const arquivos = import.meta.glob("./conteudo/abas/**/*.yaml", { query: "?raw", import: "default", eager: true });

const pastas = {};
for (const [caminho, texto] of Object.entries(arquivos)) {
  const m = caminho.match(/abas\/([^/]+)\/(completo\/)?([^/]+)\.yaml$/);
  if (!m) continue;
  const [, pasta, completo, arquivo] = m;
  const p = (pastas[pasta] ??= { aba: null, secoes: [] });
  const dados = yaml.load(texto) ?? {};
  if (!completo && arquivo === "_aba") p.aba = dados;
  else if (completo) p.secoes.push({ arquivo, ...dados, blocos: dados.blocos ?? [] });
}

const ordenar = (lista) => lista.sort((a, b) => a.arquivo.localeCompare(b.arquivo));

const doPlano = Object.keys(pastas)
  .sort()
  .map((pasta) => {
    const { aba, secoes } = pastas[pasta];
    return {
      id: pasta.replace(/^\d+-/, ""),
      grupo: "Plano",
      ...aba,
      subtituloLongo: aba?.cabecalho ?? aba?.subtitulo,
      secoes: ordenar(secoes),
    };
  });

// rotulo: o que aparece no lugar do número na barra lateral. Abas do plano contam 01, 02...
// (a que tem "rotulo" no _aba.yaml, como Referências, usa o próprio); abas de dados viram A1, A2...
let nPlano = 0;
let nApoio = 0;
export const ABAS = [...doPlano, ...site.secoes].map((s, i) => {
  const rotulo = s.rotulo ?? (s.grupo === "Plano" ? String(++nPlano).padStart(2, "0") : `A${++nApoio}`);
  return { ...s, n: i + 1, rotulo };
});
export const META = site.meta;
export const QRCODE = site.qrcode;
export const NOTION = site.notion;
export const BARRA = site.barraLateral;
export const RODAPE = site.rodape;

/* Seções da aba do plano; abas de dados têm uma seção só (null). */
export function secoesDe(aba) {
  return Array.isArray(aba.secoes) ? aba.secoes : null;
}
