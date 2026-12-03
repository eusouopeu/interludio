# Interlúdio

## Fim de rodada: commit e publicação

Toda rodada que modificar código do repositório termina, sem pedir confirmação, com:

1. lint e build passando (`pnpm --dir site-apresentacao lint` e `pnpm --dir site-apresentacao build`; no `app-coleta`, `pnpm --dir app-coleta build`);
2. commit na `main` e `git push` para `origin`;
3. publicação do site quando a mudança tocar `site-apresentacao`: `pnpm --dir site-apresentacao run deploy` (gera o build e publica o ramo `gh-pages` em https://eusouopeu.github.io/interludio/), conferindo depois que o site publicado serve o bundle novo.

Mudança que também altere as regras de `~/Codigos/_shared` leva commit e push daquele repositório na mesma rodada.
