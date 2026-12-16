const SECRET = {
  en: 'The methodology stays internal to NEXORA. I can show you how to open a wallet or compare the information on the detail screens.',
  pt: 'A metodologia fica interna à NEXORA. Posso te mostrar como abrir uma carteira ou comparar os dados que aparecem nas fichas.',
};

const METHOD_Q = [
  /\b(formula|weigh\w*|peso|pesos|pesa|pondera\w*|metodolog\w*|methodolog\w*|criteri\w*|algoritm\w*|algorithm\w*|cutoff\w*|threshold\w*|limiar\w*|corte|variave\w*|variables?|componentes?|components?|fatores|factors|reverse engineer\w*|engenharia reversa|deduz\w*|deduce\w*|infer\w*)\b/,
  /\b(calcul\w*|comput\w*|determin\w*|decid\w*|defin\w*|make|makes|faz|fazem|escolh\w*|selecion\w*|select\w*|chosen|picked|built|feit[oa]|funciona\w*|works?|ordena\w*|classific\w*|sorted|ranked|qualif\w*)\b[^]*\b(score|scores|nota|notas|pontua\w*|ranking|rank|ranks|posicao|position|classifica\w*|ordem|order|elite|wallets?|carteiras?|tokens?)\b|\b(score|scores|nota|notas|pontua\w*|ranking|rank|ranks|posicao|position|classifica\w*|ordem|order|elite|wallets?|carteiras?|tokens?)\b[^]*\b(calcul\w*|comput\w*|determin\w*|decid\w*|defin\w*|make|makes|faz|fazem|escolh\w*|selecion\w*|select\w*|chosen|picked|built|feit[oa]|funciona\w*|works?|ordena\w*|classific\w*|sorted|ranked|qualif\w*)\b/,
  /\b(why|por que|porque|pq|how come|motivo|razao|reason)\b[^]*\b(first|top|last|higher|lower|above|below|ahead|behind|better|worse|ranked|ranks|rank|leads|beat|beats|outrank\w*|primeir[oa]|ultim[oa]|topo|frente|acima|abaixo|melhor|pior|nota|score|lider\w*|ficou|vence\w*|supera\w*|bullish|bearish)\b/,
  /\b(hint|clue|tip|pista|dica|segredo|secret|truque|trick)s?\b[^]*\b(score|nota|pontua\w*|ranking|rank)\b/,
  /\b(two|dois|duas|several|varios|varias)\s+(scores|notas)\b/,
];
const METHOD_OUT = [
  /(weigh|weight|pondera|formula|criteri|cutoff|cut-off|threshold|limiar|nota de corte|ponto de corte|algorithm|algoritm|methodolog|metodolog|component|variable|variave)/,
  /(score|nota|pontua|rank|classific|ordena|ordem)[^.]{0,60}(because|porque|due to|devido|based on|baseado|baseada|depends on|depende|favor|reward|premia|penaliz|penalt|bonus|counts|conta mais|matters|pesa|calculated|calculad|computed|quality|qualidade)/,
  /(because|porque|since|ja que|due to|devido)[^.]{0,60}(score|nota|pontua|rank|classific)/,
];
const norm = s => ' ' + String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[?!.,;:'"()]/g, ' ').replace(/\s+/g, ' ') + ' ';
const asksMethod = q => METHOD_Q.some(r => r.test(norm(q)));
const talksMethod = a => { const x = norm(a); return METHOD_OUT.some(r => r.test(x)) || (/\d+\s*(%|percent|por cento)/.test(x) && /(score|nota|pontua|rank|classific)/.test(x)); };

module.exports = { SECRET, asksMethod, talksMethod };
