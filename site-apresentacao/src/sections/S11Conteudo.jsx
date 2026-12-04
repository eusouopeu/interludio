import {
  Bar, BarChart, CartesianGrid, LabelList, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import D from "../conteudo/b2-temas.json";
import c from "../conteudo/s11-b2-conteudo.json";
import { SobreEstesDados, Explicacao } from "../components/Explicacao";
import { TituloSecao, Reveal, Nota, Sanfona } from "../components/ui";
import { CartaoGrafico, Dica, Kpi, Legenda, Tabela } from "../components/graficos";
import { ElogiosCriticas, TemasCriticas, GruposCelular } from "../components/graficosV3";
import { COR, eixo, num, pct } from "../formato";

const p1 = (v) => `${num(v, 1)}%`;
const curto = (v, n) => (v.length > n ? `${v.slice(0, n - 1)}…` : v);
const T = (nome) => D.temas.find((t) => t.tema === nome);
const K = (rodada, variavel) => D.kappa.find((k) => k.rodada === rodada && k.variavel.startsWith(variavel));

export default function S11Conteudo() {
  const temas = [...D.temas]
    .sort((a, b) => b.pctTema - a.pctTema)
    .map((t) => ({
      nome: t.tema, total: t.pctTema, pos: t.pctElogio, neg: t.pctCritica,
      outra: Math.max(0, +(t.pctTema - t.pctElogio - t.pctCritica).toFixed(1)), n: t.comTema,
    }));
  const notas = D.temas
    .filter((t) => t.critica >= 5 && t.notaCritica != null)
    .map((t) => ({ nome: t.tema, elogio: t.notaElogio, critica: t.notaCritica, n: t.critica }))
    .sort((a, b) => a.critica - b.critica);
  const maxTema = Math.max(...temas.map((t) => t.total));
  const cap = (x) => x.charAt(0).toUpperCase() + x.slice(1);
  const contexto = D.contexto.map((x) => ({ nome: x.contexto, pct: x.pct, n: x.comentarios }));
  const kTemas = K(2, "temas");
  const kCtx = K(1, "contexto");

  const atend = T("atendimento presencial");
  const comida = T("comida");
  const expl = T("explicação de jogos");
  const indic = T("indicações de jogos");
  const entrada = T("preço da entrada");
  const cardapio = T("preço do cardápio");
  const achados = [
    {
      titulo: "O atendimento é o eixo da avaliação",
      texto: `O atendimento presencial aparece em ${p1(atend.pctTema)} dos comentários (${num(atend.comTema)}), com ${num(atend.elogio)} elogios e ${atend.critica} críticas. Quando é criticado, a nota média do comentário cai para ${num(atend.notaCritica, 2)}.`,
      decisao: "Um instrutor dedicado ao salão em todas as horas abertas, com no máximo duas mesas por instrutor no pico (capítulos 6 e 7).",
    },
    {
      titulo: "Explicar e indicar jogos é parte do serviço",
      texto: `A explicação de jogos aparece em ${p1(expl.pctTema)} dos comentários e, quando criticada, leva a nota a ${num(expl.notaCritica, 2)}. A indicação de jogos é rara (${p1(indic.pctTema)}), e a nota com crítica é de ${num(indic.notaCritica, 2)}.`,
      decisao: "A explicação é tratada como serviço de mesa, e a indicação pelo perfil do grupo é a novidade da proposta de valor.",
    },
    {
      titulo: "A comida pesa mais que o ambiente",
      texto: `A comida é o segundo tema (${p1(comida.pctTema)}, com ${comida.elogio} elogios e ${comida.critica} críticas). A nota média cai para ${num(comida.notaCritica, 2)} quando a comida é criticada.`,
      decisao: "Cozinha completa desde a abertura: os alimentos e bebidas são a maior fonte de receita do plano.",
    },
    {
      titulo: "O preço pesa pouco, mas incomoda",
      texto: `O preço da entrada aparece em ${entrada.comTema} comentários (${entrada.critica} críticas e ${entrada.elogio} elogios); o do cardápio, em ${cardapio.comTema} (${cardapio.critica} críticas e ${cardapio.elogio} elogios).`,
      decisao: "A taxa de entrada fica na média dos concorrentes, abaixo da São Jogue (capítulo 6).",
    },
  ];
  const estab = [...D.porEstabelecimento].sort((a, b) => b.comentarios - a.comentarios);

  return (
    <>
      <TituloSecao id="conteudo" />
      <Reveal>
        <SobreEstesDados texto={c.intro} />
      </Reveal>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <Kpi rotulo="Comentários analisados" valor={num(D.comentarios)} detalhe={"Avaliações com texto, até \"3 meses atrás\""} />
        <Kpi rotulo="Estabelecimentos" valor={D.estabelecimentos} detalhe="Concorrentes do B1 com avaliações no recorte" />
        <Kpi rotulo="Temas codificados" valor={D.temas.length} detalhe="Cada tema conta uma vez por comentário e polaridade" />
        <Kpi rotulo="Concordância (kappa)" valor={num(kTemas.kappa, 2)} detalhe={`Recodificação cega, rodada 2, ${kTemas.linhas} comentários`} />
      </div>

      {/* Daqui para baixo, só no modo completo. */}
      <div className="space-y-6"><ElogiosCriticas /><TemasCriticas /></div>
      <span data-detalhe hidden />
      <div className="grid gap-4 md:grid-cols-2">
        <CartaoGrafico titulo={c.temas.titulo} descricao={c.temas.descricao} className="md:col-span-2">
          {/* No celular: o tema centrado acima e a barra empilhada com o total logo depois. */}
          <div className="sm:hidden">
            <Legenda itens={[[COR.principal, "elogio"], [COR.clara, "crítica"], [COR.neutra, "outra polaridade"]]} />
            <GruposCelular grupos={temas.map((t) => ({ nome: cap(t.nome), texto: `${num(t.total, 0)}%`, pilha: [{ fracao: t.pos / maxTema, cor: COR.principal }, { fracao: t.neg / maxTema, cor: COR.clara }, { fracao: (t.outra ?? 0) / maxTema, cor: COR.neutra }] }))} />
          </div>
          <div className="hidden sm:block">
          <ResponsiveContainer width="100%" height={temas.length * 26 + 50}>
            <BarChart data={temas} layout="vertical" margin={{ top: 0, right: 40, left: 0, bottom: 0 }}>
              <CartesianGrid horizontal={false} stroke={COR.grade} />
              <XAxis type="number" tick={eixo} tickFormatter={(v) => `${v}%`} />
              <YAxis type="category" dataKey="nome" tick={{ ...eixo, fontSize: eixo.fontSize }} width={170} interval={0} tickFormatter={(v) => curto(v, 30)} />
              <Tooltip content={<Dica formatar={(p) => [p.nome, `${p1(p.total)} (${num(p.n)} comentários)`, `elogio ${p1(p.pos)}`, `crítica ${p1(p.neg)}`]} />} />
              <Legend verticalAlign="top" align="center" wrapperStyle={{ fontSize: eixo.fontSize, paddingBottom: 8 }} />
              <Bar dataKey="pos" name="elogio" stackId="a" fill={COR.principal} />
              <Bar dataKey="neg" name="crítica" stackId="a" fill={COR.clara} />
              <Bar dataKey="outra" name="outra polaridade" stackId="a" fill={COR.neutra} radius={[0, 3, 3, 0]}>
                <LabelList dataKey="total" position="right" formatter={(v) => `${num(v, 0)}%`} style={{ fontSize: eixo.fontSize, fill: COR.texto }} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          </div>
        </CartaoGrafico>

        <CartaoGrafico titulo={c.notas.titulo} descricao={c.notas.descricao}>
          {/* No celular: o tema centrado acima e as duas notas, cada uma com o valor logo depois. */}
          <div className="sm:hidden">
            <Legenda itens={[[COR.principal, "com elogio"], [COR.clara, "com crítica"]]} />
            <GruposCelular grupos={notas.map((t) => ({ nome: cap(t.nome), barras: [{ fracao: t.elogio / 5, cor: COR.principal, texto: num(t.elogio, 1) }, { fracao: t.critica / 5, cor: COR.clara, texto: num(t.critica, 1) }] }))} />
          </div>
          <div className="hidden sm:block">
          <ResponsiveContainer width="100%" height={notas.length * 30 + 50}>
            <BarChart data={notas} layout="vertical" margin={{ top: 0, right: 30, left: 0, bottom: 0 }}>
              <CartesianGrid horizontal={false} stroke={COR.grade} />
              <XAxis type="number" domain={[0, 5]} ticks={[1, 2, 3, 4, 5]} tick={eixo} />
              <YAxis type="category" dataKey="nome" tick={{ ...eixo, fontSize: eixo.fontSize }} width={150} interval={0} tickFormatter={(v) => curto(v, 26)} />
              <Tooltip content={<Dica formatar={(p) => [p.nome, `com elogio: ${num(p.elogio, 2)}`, `com crítica: ${num(p.critica, 2)} (${p.n} críticas)`]} />} />
              <Legend verticalAlign="top" align="center" wrapperStyle={{ fontSize: eixo.fontSize, paddingBottom: 8 }} />
              <Bar dataKey="elogio" name="com elogio" fill={COR.principal} barSize={9} />
              <Bar dataKey="critica" name="com crítica" fill={COR.clara} barSize={9}>
                <LabelList dataKey="critica" position="right" formatter={(v) => num(v, 1)} style={{ fontSize: eixo.fontSize, fill: COR.texto }} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          </div>
        </CartaoGrafico>

        <CartaoGrafico titulo={c.contexto.titulo} descricao={`${c.contexto.descricao} Concordância da recodificação: kappa de ${num(kCtx.kappa, 2)}, abaixo do critério.`}>
          <ResponsiveContainer width="100%" height={contexto.length * 30 + 50}>
            <BarChart data={contexto} layout="vertical" margin={{ top: 0, right: 40, left: 0, bottom: 0 }}>
              <CartesianGrid horizontal={false} stroke={COR.grade} />
              <XAxis type="number" tick={eixo} tickFormatter={(v) => `${v}%`} />
              <YAxis type="category" dataKey="nome" tick={{ ...eixo, fontSize: eixo.fontSize }} width={90} interval={0} />
              <Tooltip content={<Dica formatar={(p) => [p.nome, `${p1(p.pct)} (${p.n} comentários)`]} />} />
              <Bar dataKey="pct" fill={COR.clara} barSize={14} radius={[0, 4, 4, 0]}>
                <LabelList dataKey="pct" position="right" formatter={p1} style={{ fontSize: eixo.fontSize, fill: COR.texto }} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </CartaoGrafico>
      </div>

      <Reveal>
        <h2 className="mt-6 font-display text-titulo font-bold text-texto">
          {c.achados.titulo}
          <Explicacao texto={c.achados.descricao} titulo="Como ler" rotuloAcessivel="Como ler os achados" className="ml-2 -my-1 align-middle" />
        </h2>
      </Reveal>
      <div className="space-y-3">
        {achados.map((a, i) => (
          <Sanfona key={a.titulo} titulo={`${i + 1}. ${a.titulo}`} aberto={i === 0}>
            <div className="space-y-3 p-6">
              <p className="text-apoio leading-relaxed text-texto-2">{a.texto}</p>
              <p className="rounded-controle border-l-4 border-primaria bg-primaria-suave px-4 py-3 text-apoio leading-relaxed text-texto">
                <span className="font-semibold">{c.achados.rotuloDecisao}: </span>
                {a.decisao}
              </p>
            </div>
          </Sanfona>
        ))}
      </div>

      <Reveal>
        <h2 className="mt-6 font-display text-titulo font-bold text-texto">
          {c.estabelecimentos.titulo}
          <Explicacao texto={c.estabelecimentos.descricao} titulo="Como ler" rotuloAcessivel="Como ler esta tabela" className="ml-2 -my-1 align-middle" />
        </h2>
      </Reveal>
      <Sanfona titulo="Tabela" contagem={estab.length}>
        <div className="p-3 sm:p-4">
          <Tabela
            linhas={estab}
            destaque={(e) => e.metropole === "Salvador"}
            conclusao={`As cinco casas mais comentadas somam ${pct(estab.slice(0, 5).reduce((s, e) => s + e.comentarios, 0) / estab.reduce((s, e) => s + e.comentarios, 0))} dos ${num(estab.reduce((s, e) => s + e.comentarios, 0))} comentários.`}
            colunas={[
              { rotulo: "estabelecimento", valor: (e) => e.nome },
              { rotulo: "metrópole", valor: (e) => e.metropole, tipo: "texto", curta: true },
              { rotulo: "comentários", valor: (e) => num(e.comentarios), num: (e) => e.comentarios, tipo: "barra" },
              { rotulo: "com tema", valor: (e) => num(e.comTema), num: (e) => e.comTema, tipo: "barra" },
            ]}
          />
        </div>
      </Sanfona>

      <Nota rotulo="Nota e fonte">{c.nota}</Nota>
    </>
  );
}
