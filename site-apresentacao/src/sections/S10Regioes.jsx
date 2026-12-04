import {
  Bar, BarChart, CartesianGrid, Cell, ComposedChart, LabelList, Legend, ResponsiveContainer, Scatter, Tooltip,
  XAxis, YAxis,
} from "recharts";
import D from "../conteudo/b1-estatisticas.json";
import c from "../conteudo/s8-b1-resultados.json";
import { achadosRegioes } from "../conteudo/b1-achados";
import { SobreEstesDados, Explicacao } from "../components/Explicacao";
import { TituloSecao, Reveal, Nota } from "../components/ui";
import { CartoesB1 } from "../components/CartoesB1";
import { Achados, CartaoGrafico, Dica, Legenda, Tabela } from "../components/graficos";
import { ParticipacaoRegioes, NotaPorRegiao, GruposCelular } from "../components/graficosV3";
import { COR, eixo, extenso, hora, milhar, num, pct, reais } from "../formato";

const T = c.regioes;
const R = D.regioes;
const ehNe = (r) => r.grupo === "Nordeste";
const curto = (g) => (g === "Centro-Oeste" ? "C.-Oeste" : g);
// Séries do gráfico de operação: chave, nome e cor (as três com tons distintos).
const OPERACAO = [["domingo", "abre domingo", COR.principal], ["segunda", "abre segunda", COR.clara], ["metro", "metrô ≤ 1 km", "var(--serie-1)"]];
const med = (campo) => (r) => r[campo]?.mediana ?? null;

/* Frase de conclusão da tabela, calculada dos dados (a região com mais casas e o Nordeste). */
function conclusaoRegioes() {
  const top = [...R].sort((a, b) => b.casas - a.casas)[0];
  const ne = R.find(ehNe);
  return `O ${top.grupo} concentra ${pct(top.pct)} das casas; o Nordeste tem ${extenso(ne.casas)} (${pct(ne.pct)}).`;
}

export default function S10Regioes() {
  const cesta = R.filter((r) => r.cesta_mediana.mediana != null).map((r) => ({
    ...r, faixa: [r.cesta_mediana.min, r.cesta_mediana.max], ponto: r.cesta_mediana.mediana,
  }));
  const operacao = R.map((r) => ({
    grupo: r.grupo, domingo: r.abre_domingo, segunda: r.abre_segunda, metro: r.tem_metro_1000m,
  }));

  return (
    <>
      <TituloSecao id="regioes" />
      <Reveal>
        <SobreEstesDados texto={T.intro} />
      </Reveal>

      <Achados titulo={T.achados} itens={achadosRegioes()} />

      {/* Daqui para baixo, só no modo completo. */}
      <div className="space-y-6"><ParticipacaoRegioes /><NotaPorRegiao /></div>
      <span data-detalhe hidden />
      <div className="grid gap-4 md:grid-cols-2">
        <CartaoGrafico titulo={T.casas.titulo} descricao={T.casas.descricao}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={R} margin={{ top: 20, right: 8, left: -24, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke={COR.grade} />
              <XAxis dataKey="grupo" tick={{ ...eixo, fontSize: eixo.fontSize }} interval={0} tickFormatter={curto} />
              <YAxis tick={eixo} allowDecimals={false} />
              <Tooltip content={<Dica formatar={(r) => [r.grupo, `${r.casas} casas (${pct(r.pct)})`]} />} />
              <Bar dataKey="casas" radius={[4, 4, 0, 0]}>
                {R.map((r) => <Cell key={r.grupo} fill={ehNe(r) ? COR.principal : COR.clara} />)}
                <LabelList dataKey="pct" position="top" formatter={(v) => pct(v)} style={{ fontSize: eixo.fontSize, fill: COR.texto }} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </CartaoGrafico>

        <CartaoGrafico titulo={T.cesta.titulo} descricao={T.cesta.descricao}>
          <ResponsiveContainer width="100%" height={240}>
            <ComposedChart data={cesta} margin={{ top: 28, right: 8, left: -10, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke={COR.grade} />
              <XAxis dataKey="grupo" tick={{ ...eixo, fontSize: eixo.fontSize }} interval={0} tickFormatter={curto} />
              <YAxis tick={eixo} tickFormatter={(v) => `R$ ${v}`} />
              <Tooltip content={<Dica formatar={(r) => [r.grupo, `mediana ${reais(r.ponto)}`, `de ${reais(r.faixa[0])} a ${reais(r.faixa[1])}`, `${r.com_cardapio} casas com cardápio`]} />} />
              {/* A mediana vai escrita acima da barra (o topo da faixa), não ao lado do ponto. */}
              <Bar dataKey="faixa" fill={COR.clara} radius={4} barSize={28}>
                <LabelList
                  dataKey="ponto"
                  content={({ x, y, width, value }) => (value == null ? null : (
                    <text x={x + width / 2} y={y - 8} textAnchor="middle" fontSize={eixo.fontSize} fontFamily={eixo.fontFamily} fill={COR.texto}>{reais(value)}</text>
                  ))}
                />
              </Bar>
              {/* Região com uma casa só (faixa sem altura): o valor vai acima do ponto. */}
              <Scatter dataKey="ponto" fill={COR.texto}>
                <LabelList
                  dataKey="ponto"
                  content={({ x, y, width, value, index }) => (value == null || cesta[index]?.faixa[0] !== cesta[index]?.faixa[1] ? null : (
                    <text x={x + (width ?? 0) / 2} y={y - 8} textAnchor="middle" fontSize={eixo.fontSize} fontFamily={eixo.fontFamily} fill={COR.texto}>{reais(value)}</text>
                  ))}
                />
              </Scatter>
            </ComposedChart>
          </ResponsiveContainer>
        </CartaoGrafico>

        <CartaoGrafico titulo={T.operacao.titulo} descricao={T.operacao.descricao} className="md:col-span-2">
          {/* No celular: a região centrada acima e as três barras, cada uma com a porcentagem logo depois. */}
          <div className="sm:hidden">
            <Legenda itens={OPERACAO.map(([, nome, cor]) => [cor, nome])} />
            <GruposCelular grupos={operacao.map((r) => ({ nome: r.grupo, destaque: r.grupo === "Nordeste", barras: OPERACAO.map(([k, , cor]) => ({ fracao: r[k] ?? 0, cor, texto: pct(r[k] ?? 0) })) }))} />
          </div>
          <div className="hidden sm:block">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={operacao} margin={{ top: 20, right: 8, left: -18, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke={COR.grade} />
              <XAxis dataKey="grupo" tick={eixo} interval={0} />
              <YAxis tick={eixo} domain={[0, 1]} tickFormatter={(v) => pct(v)} />
              <Tooltip formatter={(v) => pct(v)} />
              <Legend verticalAlign="top" align="center" wrapperStyle={{ fontSize: eixo.fontSize, paddingBottom: 8 }} />
              <Bar dataKey="domingo" name="abre domingo" fill={COR.principal} radius={[3, 3, 0, 0]} />
              <Bar dataKey="segunda" name="abre segunda" fill={COR.clara} radius={[3, 3, 0, 0]} />
              <Bar dataKey="metro" name="metrô ≤ 1 km" fill="var(--serie-1)" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
          </div>
        </CartaoGrafico>
      </div>

      <Reveal>
        <h2 className="mt-6 font-display text-titulo font-bold text-texto-2">
          {T.tabela.titulo}
          <Explicacao texto={T.tabela.descricao} titulo="Como ler" rotuloAcessivel="Como ler esta tabela" className="ml-2 -my-1 align-middle" />
        </h2>
      </Reveal>
      <Tabela
        linhas={R}
        destaque={ehNe}
        celular={<CartoesB1 grupos={R} destaque={ehNe} regiao />}
        conclusao={conclusaoRegioes()}
        colunas={[
          { rotulo: "região", valor: (r) => r.grupo },
          { rotulo: "casas", valor: (r) => `${r.casas} (${pct(r.pct)})`, num: (r) => r.casas, tipo: "barra" },
          { rotulo: "nota", valor: (r) => num(med("avaliacao_media")(r), 2), num: med("avaliacao_media") },
          { rotulo: "avaliações", valor: (r) => num(med("volume_avaliacoes")(r)), num: med("volume_avaliacoes") },
          { rotulo: "horas/semana (média)", valor: (r) => num(r.horas_semana.media, 1), num: (r) => r.horas_semana.media },
          { rotulo: "fecha", valor: (r) => hora(med("fecha_tarde_h")(r)), num: med("fecha_tarde_h") },
          { rotulo: "abre domingo", valor: (r) => pct(r.abre_domingo), num: (r) => r.abre_domingo, tipo: "barra" },
          { rotulo: "metrô ≤ 1 km", valor: (r) => pct(r.tem_metro_1000m), num: (r) => r.tem_metro_1000m, tipo: "barra" },
          { rotulo: "seguidores", valor: (r) => milhar(med("seguidores")(r)), num: med("seguidores") },
          { rotulo: "interações/post", valor: (r) => num(med("interacoes_por_post")(r)), num: med("interacoes_por_post") },
          { rotulo: "com cardápio", valor: (r) => r.com_cardapio },
          { rotulo: "bebida", valor: (r) => reais(med("bebida_mediana")(r)), num: med("bebida_mediana") },
          { rotulo: "entrada ou prato", valor: (r) => reais(med("entrada_ou_prato_mediana")(r)), num: med("entrada_ou_prato_mediana") },
          { rotulo: "consumo mediano", valor: (r) => reais(med("cesta_mediana")(r)), num: med("cesta_mediana") },
          { rotulo: "avaliações com texto", valor: (r) => num(r.avaliacoes_b2_com_texto), num: (r) => r.avaliacoes_b2_com_texto },
        ]}
      />
      <Nota rotulo="Nota e fonte">{c.fonte}</Nota>
    </>
  );
}
