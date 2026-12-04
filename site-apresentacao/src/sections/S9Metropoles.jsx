import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import D from "../conteudo/b1-estatisticas.json";
import c from "../conteudo/s8-b1-resultados.json";
import { achadosMetropoles } from "../conteudo/b1-achados";
import { SobreEstesDados, Explicacao } from "../components/Explicacao";
import { TituloSecao, Reveal, Nota } from "../components/ui";
import { CartoesB1 } from "../components/CartoesB1";
import { Achados, CartaoGrafico, Dica, Tabela } from "../components/graficos";
import { CasasPorMetropole, Densidade } from "../components/graficosV3";
import { COR, eixo, extenso, hora, milhar, num, pct, reais } from "../formato";

const T = c.metropoles;
const M = D.metropoles; // já em ordem decrescente de casas
const ehSsa = (m) => m.grupo === "Salvador";
const med = (campo) => (m) => m[campo]?.mediana ?? null;

/* Frase de conclusão da tabela, calculada dos dados (Salvador entre as metrópoles). */
function conclusaoMetropoles() {
  const ssa = M.find(ehSsa);
  if (!ssa) return null;
  const iguais = M.filter((m) => m.casas === ssa.casas && !ehSsa(m)).length;
  const casas = ssa.casas === 1 ? "uma casa" : `${extenso(ssa.casas)} casas`;
  const como = iguais ? `, como outras ${extenso(iguais).replace(/^um$/, "uma").replace(/^dois$/, "duas")} metrópoles` : "";
  return `Salvador tem ${casas}${como}, e consumo mediano de ${reais(med("cesta_mediana")(ssa))}; ${M[0].grupo} concentra ${M[0].casas}.`;
}

function BarrasHorizontais({ dados, valor, rotulo, dica, cor = COR.clara, folga = 64 }) {
  return (
    <ResponsiveContainer width="100%" height={dados.length * 26 + 30}>
      <BarChart data={dados} layout="vertical" margin={{ top: 0, right: folga, left: 0, bottom: 0 }}>
        <CartesianGrid horizontal={false} stroke={COR.grade} />
        <XAxis type="number" tick={eixo} hide />
        <YAxis type="category" dataKey="grupo" tick={eixo} width={104} interval={0} />
        <Tooltip content={<Dica formatar={dica} />} />
        <Bar dataKey={valor} radius={[0, 4, 4, 0]} barSize={16}>
          {dados.map((m) => <Cell key={m.grupo} fill={ehSsa(m) ? COR.principal : cor} />)}
          <LabelList dataKey={rotulo} position="right" style={{ fontSize: eixo.fontSize, fill: COR.texto }} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export default function S9Metropoles() {
  const casas = M.map((m) => ({ ...m, rot: `${m.casas} (${pct(m.pct)})` }));
  const cesta = M.filter((m) => m.cesta_mediana.mediana != null)
    .map((m) => ({ ...m, v: m.cesta_mediana.mediana, rot: `${reais(m.cesta_mediana.mediana)} · n=${m.com_cardapio}` }))
    .sort((a, b) => b.v - a.v);
  const seg = M.filter((m) => m.seguidores.mediana != null)
    .map((m) => ({ ...m, v: m.seguidores.mediana, rot: milhar(m.seguidores.mediana) }))
    .sort((a, b) => b.v - a.v);

  return (
    <>
      <TituloSecao id="metropoles" />
      <Reveal>
        <SobreEstesDados texto={T.intro} />
      </Reveal>

      <Achados titulo={T.achados} itens={achadosMetropoles()} />

      {/* Daqui para baixo, só no modo completo. */}
      <div className="space-y-6"><CasasPorMetropole /><Densidade /></div>
      <span data-detalhe hidden />
      <div className="grid gap-4 md:grid-cols-2">
        <CartaoGrafico titulo={T.casas.titulo} descricao={T.casas.descricao} className="md:col-span-2">
          <BarrasHorizontais dados={casas} valor="casas" rotulo="rot"
            dica={(m) => [m.grupo, m.regiao, `${m.casas} casas (${pct(m.pct)})`]} />
        </CartaoGrafico>
        <CartaoGrafico titulo={T.cesta.titulo} descricao={T.cesta.descricao}>
          <BarrasHorizontais dados={cesta} valor="v" rotulo="rot" cor={COR.clara} folga={104}
            dica={(m) => [m.grupo, `mediana ${reais(m.cesta_mediana.mediana)}`, `de ${reais(m.cesta_mediana.min)} a ${reais(m.cesta_mediana.max)}`, `${m.com_cardapio} de ${m.casas} casas com cardápio`]} />
        </CartaoGrafico>
        <CartaoGrafico titulo={T.seguidores.titulo} descricao={T.seguidores.descricao}>
          <BarrasHorizontais dados={seg} valor="v" rotulo="rot" cor={COR.clara}
            dica={(m) => [m.grupo, `${milhar(m.seguidores.mediana)} seguidores (mediana)`, `${m.seguidores.n} perfis`]} />
        </CartaoGrafico>
      </div>

      <Reveal>
        <h2 className="mt-6 font-display text-titulo font-bold text-texto-2">
          {T.tabela.titulo}
          <Explicacao texto={T.tabela.descricao} titulo="Como ler" rotuloAcessivel="Como ler esta tabela" className="ml-2 -my-1 align-middle" />
        </h2>
      </Reveal>
      <Tabela
        linhas={M}
        destaque={ehSsa}
        celular={<CartoesB1 grupos={M} destaque={ehSsa} />}
        conclusao={conclusaoMetropoles()}
        colunas={[
          { rotulo: "metrópole", valor: (m) => m.grupo },
          { rotulo: "região", valor: (m) => m.regiao, tipo: "selo" },
          { rotulo: "casas", valor: (m) => m.casas, tipo: "barra" },
          { rotulo: "nota", valor: (m) => num(med("avaliacao_media")(m), 2), num: med("avaliacao_media") },
          { rotulo: "avaliações", valor: (m) => num(med("volume_avaliacoes")(m)), num: med("volume_avaliacoes") },
          { rotulo: "horas/semana (média)", valor: (m) => num(m.horas_semana.media, 1), num: (m) => m.horas_semana.media },
          { rotulo: "fecha", valor: (m) => hora(med("fecha_tarde_h")(m)), num: med("fecha_tarde_h") },
          { rotulo: "abre domingo", valor: (m) => pct(m.abre_domingo), num: (m) => m.abre_domingo, tipo: "barra" },
          { rotulo: "abre segunda", valor: (m) => pct(m.abre_segunda), num: (m) => m.abre_segunda, tipo: "barra" },
          { rotulo: "metrô ≤ 1 km", valor: (m) => pct(m.tem_metro_1000m), num: (m) => m.tem_metro_1000m, tipo: "barra" },
          { rotulo: "seguidores", valor: (m) => milhar(med("seguidores")(m)), num: med("seguidores") },
          { rotulo: "interações/post", valor: (m) => num(med("interacoes_por_post")(m)), num: med("interacoes_por_post") },
          { rotulo: "com cardápio", valor: (m) => m.com_cardapio },
          { rotulo: "consumo mediano", valor: (m) => reais(med("cesta_mediana")(m)), num: med("cesta_mediana") },
          { rotulo: "avaliações com texto", valor: (m) => num(m.avaliacoes_b2_com_texto), num: (m) => m.avaliacoes_b2_com_texto, tipo: "barra" },
        ]}
      />
      <Nota rotulo="Nota e fonte">{c.fonte}</Nota>
    </>
  );
}
