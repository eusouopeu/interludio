# Conteúdo das abas do plano

Cada pasta é uma aba, na ordem do número (`01-introducao`, `02-referencial`…). Para criar uma aba, crie uma pasta
nova com o número da posição; para mudar a ordem, troque os números.

```
01-introducao/
  _aba.yaml        título, subtítulo, cabeçalho, capítulo, tempo e, se quiser, o rótulo da barra (ex.: "--")
  completo/        as seções da aba
    02-agenda.yaml
```

O site tem um modo só (o completo); o modo simples, de slides, saiu.

## Seção

Um arquivo `.yaml` por seção, na ordem do número no nome. O nome do arquivo não aparece no site.

```yaml
titulo: 6.6 Estimativa de demanda      # botão da seção e título no topo
rotulo: Demanda                      # opcional: texto do botão da seção, quando diferente do título
descricao: Resultado do objetivo (iii)  # opcional, abaixo do título
fonte: Bloco B3; Tabela 3              # opcional, no pé da seção ("Fonte: ...")
blocos:
- tipo: chamada
  texto: Uma frase em destaque, no cartão escuro.
```

Para editar, mude só o texto depois dos dois-pontos e mantenha os recuos. Texto que começa com aspas, `-`, `#`, `{`
ou `[`, ou que tem `: ` no meio, vai entre aspas simples (`'Objetivo (ii): praça'`). Números como `'834'` ficam
entre aspas para não perder o formato.

## Tipos de bloco

| tipo | campos |
|---|---|
| `chamada` | `texto`; `rotulo` opcional (texto pequeno acima); quadro lilás; `tom: destaque` aumenta a letra (pergunta de pesquisa) |
| `titulo` | `titulo` e `descricao`: subtítulo dentro da seção |
| `kpis` | `itens`: `rotulo`, `valor`, `detalhe`, `explicacao` (opcional: dica "i" ao lado do rótulo; sem ela, vale o glossário); `centralizar: true` centraliza |
| `cartoes` | `colunas` (2 a 5); `itens`: `rotulo`, `titulo`, `texto`, `nota` (letra miúda abaixo do texto), `lista` (itens com `-`; item que começa por "(i)" usa o numeral como marcador), `destaque`; `colunas: 1` ocupa a largura toda; `centralizar: true` centraliza e aumenta o título |
| `texto` | `paragrafos`: um item por parágrafo (`**trecho**` em negrito); `nota` opcional |
| `lista` | `itens` |
| `passos` | `itens`: `titulo`, `texto` |
| `tabela` | `id`: o número da tabela ou quadro do TMin (`Tabela 5`, `Quadro 7`); o conteúdo vem de `tabelas.json` (`pnpm run tabelas`); opcionais: `semGrupos: true` (sem as linhas de grupo), `colunasIguais: true`, `larguras: [2, 3]` (peso de cada coluna), `ultimaColuna: Escala` (só no desktop) |
| `abas` | `itens`: `id`, `rotulo` e `blocos` (outros blocos dentro de cada aba) |
| `barras` | gráfico de barras: `titulo`, `dados` (`rotulo`, `valor`), `unidade`, `decimais`, `fonte` |
| `qrcode` | sem campos: QR code do site |
| `downloads` | sem campos: arquivos para baixar (lista em `downloads.json`, gerada no build) |
| `notion` | `texto`: cartão com o botão para a página de bases e auditorias no Notion (endereço em `site.json`) |
| `acompanhe` | sem campos: QR code do site e arquivos para baixar num cartão só |

## Dicas de explicação

Os textos que explicam, e não os que afirmam, ficam atrás de um ícone "i" que abre ao passar o mouse, focar ou
tocar (`src/components/Explicacao.jsx`): a `descricao` das seções, dos subtítulos e dos gráficos, a `nota` dos
cartões, dos textos e das tabelas, e a introdução das abas de dados de apoio ("Sobre estes dados"). A fonte da seção
continua visível. Na impressão, as explicações voltam por extenso.

Os rótulos dos indicadores (VPL, TIR, payback, equilíbrio, ruptura, ocupação...) ganham a definição do
`src/conteudo/glossario.json`, procurada pelo rótulo do cartão; para trocar a definição de um cartão só, use o campo
`explicacao` no `.yaml`.
