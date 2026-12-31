---
titulo: Calculadora Simples Nacional 2027: IBS e CBS dentro ou fora do DAS
descricao: Calcule quanto a sua empresa do Simples Nacional paga em 2027 com IBS e CBS dentro do DAS e quanto pagaria por fora, com os créditos das compras.
tipo: ferramenta
slug: calculadora-simples-2027
ordem: 80
publicado: 2026-12-24
atualizado: 2026-12-31
scripts: js/calculadora.js
fontes:
- [Lei Complementar nº 214/2025, art. 41, art. 519 e Anexos XVIII a XXII](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm) (redação da LC 227/2026)
- [Resolução do Senado Federal nº 61/2026](https://www2.camara.leg.br/legin/fed/ressen/2026/resolucao-61-10-dezembro-2026-800467-publicacaooriginal-182479-pl.html): CBS de referência de 10,5% em 2027
- [AGU: cobrança a partir de 1º/03/2027](https://www.gov.br/agu/pt-br/comunicacao/noticias/ministro-toffoli-homologa-acordo-e-adia-inicio-da-reforma-tributaria-1)
- [Receita Federal: Simples Nacional, mudanças da Reforma Tributária ficam para março de 2027 (Res. CGSN nº 200/2026)](https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/simples-nacional-mudancas-na-tributacao-decorrentes-da-reforma-tributaria-ficam-para-marco-de-2027)
---
Compare, para o seu faturamento, o total a pagar com IBS e CBS dentro do DAS e por fora (regime regular), e quanto de crédito o seu cliente-empresa aproveita em cada caso. Nada do que você digitar é enviado ou gravado.

<form id="calc" class="calc" onsubmit="return false">
<div class="campos">
<label>Anexo da atividade<select id="c-anexo"><option value="III">Anexo III — serviços (ou V com Fator R de 28% ou mais)</option><option value="V">Anexo V — serviços com Fator R abaixo de 28%</option><option value="IV">Anexo IV — advocacia, construção, limpeza, vigilância</option><option value="I">Anexo I — comércio</option><option value="II">Anexo II — indústria</option></select></label>
<label>Receita dos últimos 12 meses (R$)<input id="c-rbt" inputmode="decimal" placeholder="ex.: 240000"></label>
<label>Faturamento do mês (R$)<input id="c-fat" inputmode="decimal" placeholder="ex.: 20000"></label>
<label>Redução da reforma (só por fora)<select id="c-red"><option value="0">Sem redução</option><option value="30">30% — profissões regulamentadas</option><option value="60">60% — saúde, como psicologia</option></select></label>
<label>Compras do mês com crédito (R$)<input id="c-compras" inputmode="decimal" placeholder="de fornecedores do regime regular"></label>
<label>Crédito médio das compras (%)<input id="c-cred" inputmode="decimal" placeholder="10,5"></label>
<label>Parte vendida a empresas (%)<input id="c-b2b" inputmode="decimal" placeholder="ex.: 50"></label>
</div>
<div id="c-res" aria-live="polite"></div>
</form>

Em janeiro e fevereiro de 2027, o DAS continua calculado com as tabelas de 2026: a calculadora mostra a conta a partir de março. A cobrança da CBS e do IBS começa em **1º de março de 2027**, pelo acordo homologado no STF, que ainda vai a referendo do Plenário. No 1º semestre de 2027, quem não optou até outubro de 2026 fica com tudo dentro do DAS. A opção para o 2º semestre é em março de 2027.

> A calculadora é uma estimativa. Não considera retenções, exportação, substituição tributária, ISS fixo, sublimite estadual nem regimes específicos. Para decidir, [fale com a gente](/contato/).

Veja também a [tabela do Simples 2027 por faixa](/ferramentas/tabela-simples-nacional-2027/).
