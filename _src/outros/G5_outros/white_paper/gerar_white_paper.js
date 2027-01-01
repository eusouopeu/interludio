// Gera o white paper em PDF: troca os marcadores {{i:Icone}} pelos ícones Heroicons
// (outline 24) e imprime o HTML com o Chromium headless do Playwright.
// Uso: node _src/outros/G5_outros/white_paper/gerar_white_paper.js
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process');
const DIR = __dirname, RAIZ = path.resolve(DIR, '../../../..');
const SAIDA = path.join(RAIZ, 'textos-tcc/white-paper/white_paper_luderia.pdf');
const icones = JSON.parse(fs.readFileSync(path.join(DIR, 'icones.json'), 'utf8'));
const svg = (nome, opac) => {
  if (!icones[nome]) throw new Error('Ícone ausente: ' + nome);
  const op = opac ? ` stroke-opacity="${opac}"` : '';
  return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"${op} stroke-linecap="round" stroke-linejoin="round">` +
    icones[nome].map(d => `<path d="${d}"/>`).join('') + '</svg>';
};
const html = fs.readFileSync(path.join(DIR, 'white_paper.html'), 'utf8')
  .replace(/\{\{i:(\w+)(?::([\d.]+))?\}\}/g, (_, n, o) => svg(n, o));
fs.copyFileSync(path.join(RAIZ, 'textos-tcc/figuras/planta-baixa-luderia-48-lugares.png'), path.join(DIR, 'planta.png'));
const montado = path.join(DIR, '_montado.html');
fs.writeFileSync(montado, html);
const cache = path.join(os.homedir(), 'Library/Caches/ms-playwright');
const shell = fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell')).sort().pop();
const bin = path.join(cache, shell, fs.readdirSync(path.join(cache, shell)).find(d => d.startsWith('chrome-headless-shell')), 'chrome-headless-shell');
fs.mkdirSync(path.dirname(SAIDA), { recursive: true });
execFileSync(bin, ['--headless', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=5000',
  '--allow-file-access-from-files', `--print-to-pdf=${SAIDA}`, 'file://' + montado], { stdio: 'ignore' });
fs.unlinkSync(montado); fs.unlinkSync(path.join(DIR, 'planta.png'));
console.log('PDF:', path.relative(RAIZ, SAIDA));
