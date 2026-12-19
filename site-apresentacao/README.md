# Dados em jogo — apresentação do TCC

Site de apresentação do TCC *"Dados em jogo: plano de negócios baseado em evidências para uma luderia em
Salvador"* — Bacharelado em Administração, Escola de Administração, UFBA.

Dezesseis abas na barra lateral, em dois grupos: doze do **plano** (numeradas de 01 a 11, mais Referências) e quatro de **dados de apoio** (A1 a A4), para responder à banca.
As bases de dados e as auditorias ficam na página do Notion, com link no fim da barra lateral e na seção Validação da
Metodologia (endereço em `src/conteudo/site.json`, campo `notion`).

| # | Aba | Capítulo do trabalho | Tempo |
|---|---|---|---|
| 1 | Introdução | 1 | 1min |
| 2 | Referencial teórico | 2 | 1min |
| 3 | Metodologia | 3 | 1min30 |
| 4 | Síntese dos resultados | 9 e 11 | 30s |
| 5 | Análise de mercado | 5 e 6 | 1min30 |
| 6 | Plano de marketing | 6 | 1min30 |
| 7 | Plano operacional | 7 | 30s |
| 8 | Requisitos jurídicos | 8 | 30s |
| 9 | Plano financeiro | 9 | 1min30 |
| 10 | Análise de riscos | 10 | 1min |
| 11 | Considerações finais | 11 | 1min |
| -- | Referências | Referências | 1min |
| A1 a A4 | Panorama (B1), por metrópole, por região e análise de conteúdo (B2) | dados | apoio |

Cada aba mostra uma seção por vez: a navegação do topo escolhe a seção e passa para a anterior e a próxima, e os
botões do rodapé passam de aba. As setas **←** e **→** do teclado passam as seções e, na primeira ou na
última, a aba. O endereço guarda a aba e a seção (`#marketing/2`).

Um botão discreto no cabeçalho alterna o **modo simples** (padrão: o roteiro dos slides da defesa, em 20 minutos) e
o **modo completo** (o conteúdo detalhado, com as tabelas do TMin). Nas abas de dados, o modo simples mostra só o
resumo e os achados. O botão do canto superior direito alterna o tema claro e o escuro.

## De onde vêm os números

- **Texto das abas 1 a 9:** `src/conteudo/abas/`, uma pasta por aba e um `.yaml` por seção, em `simples/` e
  `completo/`, sem código; o guia dos campos está em `src/conteudo/abas/LEIA-ME.md`.
- **Tabelas e quadros:** não são digitados. `scripts/sincronizar_tabelas.py` extrai todas as tabelas e quadros do TMin
  (`textos/capitulos/`) para `src/conteudo/tabelas.json`, e o `.yaml` da seção só aponta o número ("Tabela 5").
  Depois de cada versão do texto: `pnpm run tabelas`.
- **Abas de dados (A1 a A4):** `src/conteudo/b1-estatisticas.json` e `b2-temas.json`, com os textos em `s8-*.json` e
  `s11-*.json`.
- **Downloads (aba 1):** `scripts/copiar_downloads.py` copia para `public/downloads/` (fora do git) a versão
  mais atual de cada arquivo do `tcc-luderia`: o `textos-tcc/TCC_luderia_v-entregue.pdf` (sem ele, o `TCC_luderia_v<n>.pdf` de maior n), o
  as `planilhas/B<n>_dados_agregados*.xlsx`,
  a `planilhas/quadros_do_texto.xlsx` e o modelo financeiro (`planilhas/P9_financeiro.xlsx`). Monta também dois ZIPs com os scripts de coleta
  versionados no `tcc-luderia`: `scripts_coleta_python.zip` (`1_collect/` e os módulos que eles importam) e
  `webscripts_coleta_javascript.zip` (os instaláveis do Tampermonkey e o script do ObservaSSA). O índice vai para
  `public/downloads/indice.json`, que o site lê ao abrir, e para `src/conteudo/downloads.json`, embutido como reserva.
  Arquivo ausente na máquina vira botão desativado. Roda antes do `dev` e do `build`.
- **Sincronização automática dos downloads:** o agente `com.pedro.interludio-downloads` (launchd) vigia as pastas do
  `tcc-luderia` e roda `scripts/sincronizar_downloads.sh`, que publica só a pasta `downloads/` do `gh-pages` quando
  algum arquivo muda, sem refazer o site. Instalar: `scripts/instalar_sincronizacao.sh` (remover: `--remover`);
  rodar à mão: `pnpm run sincronizar`; registro em `~/Library/Logs/interludio-downloads.log`.
- **Abas de dados de apoio e moldura do site:** `src/conteudo/site.json`; títulos e tempos das abas do plano, no
  `_aba.yaml` de cada pasta.

Os números escritos à mão nos `.yaml` (chamadas, KPIs e cartões) seguem a apresentação final
(`slides-vfinal.pptx`, TCC_luderia_v53) e o modelo financeiro de 15/12/2026 e precisam ser conferidos quando o texto mudar.

## Identidade visual

Segue o padrão único de `~/Codigos/_shared/` (`design-standards.md`, `desktop-design.md`, `mobile-design.md`,
`minimalismo.md` e `tabelas-e-graficos.md`). Todo tamanho e toda cor saem das variáveis de `src/index.css`, com nome
pelo papel (`--texto`, `--primaria`, `--borda-card`, `--serie-1`…), e o `@theme` dali tira a paleta e os tamanhos
padrão do Tailwind, para não sobrar valor solto:

- **Fonte:** Montserrat (`public/fonts/Montserrat-Variable.woff2`), com três tamanhos de interface (`text-apoio` 14 px,
  `text-corpo` 16 px, `text-titulo` 24 px) e os de destaque com nome (`text-titulo-pagina`, `text-numero-chave`,
  `text-numero-destaque`).
- **Cor:** escala purple (primária 700; 400 no escuro), neutros e as cores semânticas (`--ok`, `--alerta`, `--erro`,
  `--foco`) só para estado. Os gráficos usam `COR` (`src/formato.js`): o item que importa à decisão em `principal`,
  os demais em `clara`.
- **Forma:** raio de 12 px em controle, 16 px em cartão e 24 px em folha (`rounded-controle`, `rounded-card`,
  `rounded-folha`); cartão branco sobre o fundo cinza sem borda; sombra só em camada (dica, gaveta, busca).
- **Medidas:** conteúdo com até 1.120 px (720 px no texto corrido), margem lateral de 24 px (16 px no celular),
  32 px no topo e 72 px no fim da página; espaços na grade de 4 px.
- **Movimento:** 180 ms nas microinterações e 280 ms nas camadas, sem animação de entrada ao rolar.
- **Busca:** lupa na barra lateral e no cabeçalho do celular, atalhos `/` e `Ctrl/⌘ K` (`src/components/Busca.jsx`).

## Rodar localmente

```bash
pnpm install
pnpm dev
```

## Publicar no GitHub Pages

```bash
pnpm run deploy
```

Esse comando roda o build e envia o resultado para a branch `gh-pages` do repositório `interludio`, servida em
<https://eusouopeu.github.io/interludio/> (prefixo `base` em `vite.config.js`).

## Onde fica

O site mora aqui, em `~/Codigos/web/sites/Interlúdio/site-apresentacao/` (repositório público `interludio`), e não
no repositório do TCC. Os scripts de `scripts/` leem o `tcc-luderia` em `~/Codigos/analise-dados/tcc-luderia`
(outro lugar pela variável `TCC_LUDERIA_DIR`); os scripts do TCC que geram `b1-estatisticas.json` escrevem aqui (outro lugar pela variável `INTERLUDIO_DIR`).
