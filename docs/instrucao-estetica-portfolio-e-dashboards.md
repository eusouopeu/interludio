# Instrução: atualizar o portfólio e os dashboards para a estética do Interlúdio

Cole este texto numa sessão aberta na pasta de cada site (portfólio e dashboards de `~/Codigos/web` e
`~/Codigos/analise-dados`). Ele descreve a estética atual do site do Interlúdio
(https://eusouopeu.github.io/interludio/, código em `~/Codigos/web/sites/Interlúdio/site-apresentacao`), que serve
de referência viva: em caso de dúvida, abra o site e o código (`src/index.css`, `src/components/TabelaVisual.jsx`,
`src/components/blocos.jsx`, `src/components/graficos.jsx`, `src/components/ui.jsx`).

---

Atualize a interface deste site para a estética do site do Interlúdio, sem mudar conteúdo nem dados. Siga
`~/Codigos/_shared/design-standards.md`, `minimalismo.md`, `tabelas-e-graficos.md` e os de plataforma; onde eles e
este texto divergirem, este texto é a versão mais recente e as regras de `_shared` devem ser atualizadas na mesma
rodada. Antes de editar, liste as telas e componentes do site e marque o que muda em cada um; esse inventário é o
checklist da tarefa.

## 1 Tokens

- Todas as cores, raios e tamanhos saem de variáveis CSS com nome pelo papel (`--fundo`, `--superficie`,
  `--texto-sub`, `--borda-card`, `--selo`...), expostas ao Tailwind por `@theme` com `--color-*: initial` (sem a
  paleta padrão). Nada de cor solta em componente.
- Escala purple do Tailwind; a primária é purple-700. Tema claro por padrão, escuro por `prefers-color-scheme` e por
  `data-tema`.
- Fonte única: Montserrat variável, local. Algarismos tabulares em todo número. Três tamanhos de interface (apoio
  14 px, corpo 16 px, título 24 px) mais os de destaque (número-chave, título de página).
- Raios: 4 px para marca de gráfico e barra de célula, 12 px para controle, 16 px para cartão; pílula e selo em
  `rounded-full`.

## 2 Superfícies

- Área de conteúdo em gray-100 (`--fundo`); barra lateral e cabeçalho em gray-50; cartões brancos com borda cinza
  (gray-300) de 1 px e raio de 16 px, sem sombra. Sombra só em camada real (busca, gaveta, popover).
- Cartão padrão: rótulo (selo roxo ou texto em letra de forma roxa), título e texto de apoio. Quando o selo é curto
  (até uns 10 caracteres, como "OE1", "B1", "OE6 e OE7"), ele fica na mesma linha do título.
- Indicador (KPI): rótulo, número grande com a unidade em metade do tamanho e detalhe abaixo; em grupo de três ou
  mais, o do meio pode vir em destaque roxo.
- Sanfona: cabeçalho em purple-700 com texto branco, contagem num selo branco e chevron; o cabeçalho inteiro abre e
  fecha (a área de clique é uma camada `::after` do botão; desligue o `scale` de `button:active` nesse botão, senão
  o clique fora do título se perde). Controles do conteúdo (pílulas) ficam na linha do cabeçalho.

## 3 Selos e pílulas

- Selo forte: purple-700 com texto branco. Selo médio: purple-100 com texto purple-800. Selo neutro (nível baixo,
  códigos como R01 e N1): gray-500 com texto branco.
- Pílulas de alternância: trilho gray-100 totalmente arredondado, opções finas (`px-3 py-1`), a ativa em branco com
  borda gray-300 e semibold.

## 4 Tabelas (desktop)

- Cabeçalho em purple-700 com texto branco e semibold; dentro de sanfona, cabeçalho em purple-300 com texto escuro.
- Zebra: linha sim, linha não em gray-100, sem borda entre as linhas; a contagem recomeça depois de cada linha de
  grupo. Só a linha de total leva borda superior de 2 px.
- Primeira coluna: semibold nas linhas comuns, negrito nas de total e soma; demais células em peso normal.
- Alinhamento: texto à esquerda, número à direita, e centradas as colunas de faixa ("4,03 a 11,43"), código,
  posição, "Depende de" e "Seção".
- Barra dentro da célula: trilho gray-200, barra purple-400, número semibold centrado por cima. Coluna em % usa a
  escala de 0 a 100 (74% ocupa 74% da largura), nunca o maior valor da coluna.
- Grupos com total no topo (Receita bruta e os seus itens): itens do maior para o menor; o menor em purple-300 e os
  demais subindo (400, 500...); a barra do total é a soma das barras dos itens, do tom mais escuro ao mais claro;
  número em branco quando cai sobre purple-500 ou mais escuro.
- Unidades no valor (R$ 1.234,56; 12,5%), não no cabeçalho. Negativos contábeis entre parênteses.
- Opções por tabela, sem código novo: colunas de mesma largura, pesos de largura (2/5 e 3/5), ordem de colunas só no
  desktop, linhas de grupo fora.
- Matriz cruzada (SWOT e parecidas) não vira tabela: grade 3 × 3 de cartões, pontos externos na linha de cima,
  internos na coluna da esquerda (roxo claro com borda roxa) e as ações no cruzamento (cartões brancos).
- Celular: tabela de três colunas ou mais vira um cartão por linha, com título em letra de forma, negrito e roxo
  escuro, e os pares rótulo-valor abaixo.

## 5 Gráficos

- Dentro de cartão: título em semibold, a conclusão como subtítulo e a explicação atrás de um ícone "i".
- Legenda sempre acima do gráfico e centralizada na linha (também no Recharts: `verticalAlign="top"`).
- Séries em degraus da primária (purple-200, 400, 600, 800), sem outras cores além das semânticas de estado.
- Rótulos de valor direto nas barras; eixo e grade discretos em gray-200.

## 6 Texto e navegação

- Título de página com o número da aba em roxo; selo do objetivo logo depois do título, na mesma linha.
- Textos que explicam (descrições, notas, "como ler") ficam atrás de dicas "i"; a fonte fica visível.
- Um modo de leitura só (sem alternância simples/completo).

## 7 Fechamento

- Lint e build passando; conferência no navegador em 1440 px e 390 px, nos temas claro e escuro, com um screenshot
  por tela tocada.
- Commit e push; publicação quando o projeto publica.
- Fechar com a lista do inventário: o que mudou em cada tela e o que ficou divergente.
