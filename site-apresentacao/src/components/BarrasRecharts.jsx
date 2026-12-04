// Gráfico de barras horizontais do bloco "barras" (de uma tabela do TMin ou de dados em linha). Fica num arquivo
// próprio para o Recharts entrar num pedaço separado do bundle, baixado só quando o bloco aparece.
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";
import tabelas from "../conteudo/tabelas.json";
import { Cartao, Reveal } from "./ui";
import { Dica } from "./graficos";
import { eixo } from "../formato";
import { numero } from "../auxiliares";
import { Explicacao } from "./Explicacao";

/* Barras horizontais, de uma tabela do TMin (id + colunas) ou de dados em linha. */
export default function Barras({ b }) {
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
          <h3 className="font-display text-corpo font-bold text-texto">
            {b.titulo}
            {b.descricao && !b.secao && <Explicacao texto={b.descricao} titulo="Como ler" rotuloAcessivel="Como ler este gráfico" className="ml-2 -my-1" />}
          </h3>
        )}
        <div className="mt-3" style={{ height: altura }} role="img" aria-label={b.titulo}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados} layout="vertical" margin={{ top: 0, right: 64, bottom: 0, left: 0 }}>
              <XAxis type="number" hide domain={[0, "dataMax"]} />
              <YAxis
                type="category" dataKey="rotulo" width={b.larguraRotulo ?? 150} axisLine={false} tickLine={false}
                tick={eixo}
              />
              <Tooltip
                cursor={{ fill: "var(--color-suave)" }}
                content={<Dica formatar={(p) => [p.rotulo, `${b.legenda ?? "Valor"}: ${formatar(p.valor)}${b.unidade ?? ""}`]} />}
              />
              <Bar dataKey="valor" radius={[0, 4, 4, 0]} barSize={20} isAnimationActive={false}>
                {dados.map((d) => (
                  <Cell key={d.rotulo} fill={dest.size === 0 ? "var(--serie-2)" : dest.has(d.rotulo) ? "var(--primaria)" : "var(--serie-1)"} />
                ))}
                <LabelList
                  dataKey="valor" position="right" fontSize={eixo.fontSize} fill="var(--color-texto)"
                  formatter={(v) => `${formatar(v)}${b.unidade ?? ""}`}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        {b.fonte && <p className="mt-2 text-apoio leading-snug text-texto-sub">{b.fonte}</p>}
      </Cartao>
    </Reveal>
  );
}
