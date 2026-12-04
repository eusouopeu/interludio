// Cartões do celular das tabelas de metrópoles e regiões (abas A2 e A3), com as variáveis em blocos:
// contagens e proporções, depois as medianas e as médias, cada bloco aberto por um rótulo em letra de forma.
import { CelulaBarra, SeloValor } from "./TabelaVisual";
import { hora, milhar, num, pct, reais } from "../formato";

const med = (g, campo) => g[campo]?.mediana ?? null;
const media = (g, campo) => g[campo]?.media ?? null;

/* Rótulo à esquerda e valor à direita; `par` os põe dois por linha. */
function Campo({ rotulo, children }) {
  return (
    <div className="flex min-w-0 items-center justify-between gap-2">
      <dt className="min-w-0 font-semibold text-texto-sub">{rotulo}</dt>
      <dd className="shrink-0 font-bold text-texto">{children}</dd>
    </div>
  );
}

const Par = ({ children }) => <div className="grid grid-cols-2 gap-x-6">{children}</div>;

function Barra({ rotulo, texto, fracao }) {
  return (
    <div>
      <dt className="font-semibold text-texto-sub">{rotulo}</dt>
      <dd className="mt-1 font-bold text-texto"><CelulaBarra conteudo={texto} fracao={fracao} /></dd>
    </div>
  );
}

function Divisoria({ rotulo }) {
  return (
    <div className="border-t border-borda pt-3">
      {rotulo && <p className="text-apoio font-bold tracking-rotulo text-primaria-forte uppercase">{rotulo}</p>}
    </div>
  );
}

/* grupos: itens de b1-estatisticas.json (metropoles ou regioes); regiao: cartões das regiões (casas e avaliações
   com texto em barra, com a porcentagem do total); destaque: linha do cartão em roxo claro. */
export function CartoesB1({ grupos, regiao = false, destaque }) {
  const maxCasas = Math.max(...grupos.map((g) => g.casas));
  const maxTexto = Math.max(...grupos.map((g) => g.avaliacoes_b2_com_texto ?? 0));
  const totalTexto = grupos.reduce((s, g) => s + (g.avaliacoes_b2_com_texto ?? 0), 0);
  const prop = (v) => <Barra key={v[0]} rotulo={v[0]} texto={pct(v[1])} fracao={v[1]} />;
  const textos = (g) => g.avaliacoes_b2_com_texto ?? 0;

  return (
    <ul className="space-y-2">
      {grupos.map((g) => {
        const marcado = destaque?.(g);
        return (
          <li key={g.grupo} className={`rounded-card border p-4 ${marcado ? "border-primaria bg-primaria-suave" : "border-borda-forte bg-superficie"}`}>
            <div className="font-display text-subtitulo font-bold text-primaria-forte uppercase">{g.grupo}</div>
            <dl className="mt-2 space-y-2 text-apoio">
              {regiao ? (
                <>
                  <Barra rotulo="Casas" texto={`${g.casas} (${pct(g.pct)})`} fracao={g.casas / maxCasas} />
                  <Campo rotulo="Com cardápio">{g.com_cardapio}</Campo>
                  <Barra rotulo="Avaliações com texto" texto={`${num(textos(g))} (${pct(totalTexto ? textos(g) / totalTexto : null)})`} fracao={maxTexto ? textos(g) / maxTexto : null} />
                </>
              ) : (
                <>
                  <Campo rotulo="Região"><SeloValor texto={g.regiao} /></Campo>
                  <Par>
                    <Campo rotulo="Casas">{g.casas}</Campo>
                    <Campo rotulo="Com cardápio">{g.com_cardapio}</Campo>
                  </Par>
                  <Barra rotulo="Avaliações com texto" texto={num(textos(g))} fracao={maxTexto ? textos(g) / maxTexto : null} />
                </>
              )}
              <Par>
                <Campo rotulo="Nota média">{num(media(g, "avaliacao_media"), 2)}</Campo>
                <Campo rotulo="Avaliações">{num(media(g, "volume_avaliacoes"))}</Campo>
              </Par>
              <Divisoria rotulo="Mediana" />
              <Par>
                <Campo rotulo="Abertura">{hora(med(g, "abre_cedo_h"))}</Campo>
                <Campo rotulo="Fechamento">{hora(med(g, "fecha_tarde_h"))}</Campo>
              </Par>
              <Campo rotulo="Horas/semana">{num(med(g, "horas_semana"), 1)}</Campo>
              <Campo rotulo="Gasto por pessoa">{reais(med(g, "cesta_mediana"))}</Campo>

              <Divisoria rotulo="Média" />
              <Par>
                <Campo rotulo="Seguidores">{milhar(media(g, "seguidores"))}</Campo>
                <Campo rotulo="Posts">{num(media(g, "n_posts_periodo"))}</Campo>
              </Par>

              <Divisoria />
              {[
                ["Estações sobre trilhos", g.tem_trilhos_1000m],
                ["Shoppings de grande porte", g.tem_shopping_1000m],
                ["Abre às segundas", g.abre_segunda],
                ["Abre aos domingos", g.abre_domingo],
              ].map(prop)}
            </dl>
          </li>
        );
      })}
    </ul>
  );
}
