# Painel Aquarela

Painel de trabalho das sócias da Aquarela para acompanhar os clientes: obrigações acessórias do mês (pendentes, atrasadas, entregues e por quem), pastas e backups no OneDrive, demandas que chegam por e-mail, comparação de regimes tributários com o reflexo em 2027 e informativos para os clientes em PDF ou imagem para WhatsApp.

Tudo fica registrado: quem cadastrou, quem entregou, quem conferiu, quem leu cada informativo e quem enviou para cada cliente.

## Hospedagem recomendada

É a mesma estrutura da Rotina BIN, que vocês já usam:

| Parte | Onde fica | Custo |
| --- | --- | --- |
| Tela do painel (`index.html`) | GitHub Pages: `https://amendoncagabriela-png.github.io/primeiro-pr/aquarela/` | gratuito |
| Login de cada sócia e banco de dados | **Projeto Firebase próprio da Aquarela** (não use o `rotina-lojas`) | plano gratuito (Spark) atende um escritório |
| Arquivos (recibos, backups, documentos) | OneDrive que vocês já usam: o painel guarda **só o link** | já existente |

Por que assim:
- Cada sócia entra com o próprio e-mail. As regras do banco (`firestore.rules`) gravam o e-mail de quem fez cada coisa, e ninguém consegue gravar em nome de outra pessoa.
- O histórico (`log`) só aceita inclusão: não pode ser editado nem apagado.
- Os documentos dos clientes continuam no OneDrive. Assim não há cópia de dados fiscais em outro lugar, e o backup segue como hoje.
- O código fica público no GitHub, mas os dados não ficam: sem login liberado, ninguém lê nada. Se preferirem o código privado, dá para mover a pasta para um repositório privado com Firebase Hosting (também gratuito).

## Modo demonstração

Enquanto `firebase-config.js` estiver com `apiKey` vazio, o painel abre em **modo demonstração**: clientes fictícios, duas sócias de teste (Ana e Bia) e dados guardados só no navegador. Troque a sócia no canto superior para testar a conferência em dupla.

## Configuração (uma vez)

1. Em <https://console.firebase.google.com>, **crie um projeto novo** (ex.: `aquarela-painel`).
2. **Authentication → Método de login:** ative **E-mail/senha** com **Link do e-mail (login sem senha)**, e ative **Google**.
3. **Authentication → Configurações → Domínios autorizados:** adicione `amendoncagabriela-png.github.io`.
4. **Firestore Database → Criar banco de dados:** local `southamerica-east1`, modo de produção.
5. **Firestore Database → Regras:** cole o conteúdo de `aquarela/firestore.rules` e clique em **Publicar**.
6. **Cadastre a primeira sócia:** Firestore → Dados → Iniciar coleção `socias` → ID do documento = e-mail em minúsculas → campos `nome` (texto) e `ativo` (booleano, `true`). As outras sócias essa primeira cadastra pela tela **Equipe e histórico**.
7. **Configurações do projeto → Seus apps → app Web:** copie os valores para `aquarela/firebase-config.js`.
8. Publique no GitHub (branch `main`). Em seguida, abra o painel e, em **Obrigações → Catálogo**, clique em **Carregar catálogo inicial**.

## Como funciona a confiabilidade das informações

- **Catálogo de obrigações:** cada prazo só fica *conferido* com duas fontes (norma oficial + agenda tributária da Receita, portal do SPED, Sefaz ou prefeitura) e com a conferência de uma sócia diferente de quem cadastrou a regra. Se alguém mudar a regra, a conferência cai. O catálogo inicial entra todo como “a conferir”. Os itens estaduais e municipais (EFD ICMS/IPI, ISS) e alguns prazos ficam em branco para vocês preencherem.
- **Informativos:** o mesmo princípio. Sem duas fontes e sem a conferência de outra sócia, a imagem e o PDF saem com a marca “RASCUNHO — NÃO CONFERIDO”, e o envio aos clientes fica bloqueado.
- **Simulador tributário:** usa as tabelas e as alíquotas da lei, com a base legal mostrada na tela. Pontos com discussão ou regulamentação pendente aparecem marcados como *conferir*:
  - o acréscimo de 10% da LC 224/2025 no Presumido tem decisões suspendendo e discussão sobre vigência; dá para ligar e desligar na tela;
  - a alíquota da CBS de 2027 não vem preenchida, porque a equipe deve informar a oficial; sem ela, o painel não calcula o reflexo de 2027 no Presumido e no Real.
  - cliente sem balancete salvo: em **Despesas estimadas para o Lucro Real** dá para lançar as despesas item a item (valor por mês ou no ano, e se gera crédito). Com itens lançados, o Lucro Real calcula o lucro com essa soma e o crédito de PIS/Cofins (e de CBS em 2027) só sobre os itens marcados; os itens vão junto quando a simulação é salva no cliente.
  - clientes do Simples: quadro em destaque **“Decidir com o cliente: IBS e CBS no 2º semestre de 2027”** (no 1º semestre não houve opção pela guia separada; nova opção em março/2027) com os impactos de ficar no DAS ou optar, e o campo para registrar a decisão combinada. O topo da Tributação mostra quantos clientes do Simples ainda estão sem decisão; o PDF do comparativo leva o mesmo resumo.
  - a redução da reforma (LC 214) é automática pela atividade do cliente: psicologia (CNAE 8650-0/03 ou "psicolog" nas atividades) recebe 60%; dá para escolher 0%, 30% ou 60% em Detalhes. Com redução, CBS e IBS de 2027 caem na mesma proporção (CBS 10,4% → 4,16% e IBS 0,1% → 0,04% com 60%). No Simples a redução não entra no DAS: o painel só avisa quanto seria com a opção de IBS/CBS por fora.
- **Vencimentos:** consideram fins de semana, feriados nacionais, Carnaval, Sexta-feira Santa e Corpus Christi. Feriados estaduais e municipais não entram.

## Importar clientes e histórico

Em **Equipe e histórico → Importar dados** carregue um arquivo `.json` no formato `aquarela-import-v1`
(clientes, recibos encontrados nas pastas e o controle da planilha de obrigações). O painel mostra o
resumo antes de gravar e:

- identifica o cliente pelo CNPJ (se já existir, só completa campos vazios);
- nunca sobrescreve uma entrega já registrada no painel;
- grava cada registro como `importado`, com as iniciais de quem fez (`feitoPor`) conforme a planilha —
  defina as iniciais de cada sócia em Equipe para o nome aparecer;
- registra a importação no histórico em nome de quem importou.
- atualiza o bloco `fiscal` de clientes já cadastrados (receita lida nos recibos do PGDAS-D ou nas
  apurações, imposto pago, anexo conferido com as tabelas da LC 123/2006, o que falta nas pastas;
  folha de 12 meses `folha12`, `municipio` e `issNota` quando lidos na declaração completa do PGDAS-D);
  um arquivo só com `cnpj` + `fiscal` não cria clientes novos.

Em **Tributação**, ao escolher o cliente, o cartão “Dados para o comparativo” mostra esses dados com o
link de cada documento, compara o imposto pago com o calculado e marca o que falta (receita, folha,
pró-labore, ISS do município, margem do Lucro Real). Sem simulação salva, o comparativo já abre com a
receita e a folha das pastas.

Com **Outras despesas 12 meses** preenchido (inclusive 0), o Lucro Real calcula o lucro (receita − folha e
encargos − ISS/ICMS − PIS/Cofins − despesas). Sobre esse lucro: IRPJ de 15% e adicional de 10% só sobre o que
passar de R$ 240 mil no ano (R$ 20 mil/mês), mais CSLL de 9%. **Não há margem padrão**: se as despesas não
estiverem nas pastas nem nas demonstrações contábeis, o Lucro Real fica “a revisar” (sem cálculo) e o campo de
despesas aparece em destaque; dá para lançar as despesas estimadas, o total aproximado ou, em Detalhes, uma
margem aproximada (e o % de compras com crédito). Para clientes do Simples
sujeitos ao Fator R e abaixo de 28%, o quadro **“Fator R: e se houver folha ou pró-labore?”** compara o
Anexo V atual com pró-labore (1 ou 2 sócios: INSS 11% até o teto e IRPF de 2026) e com empregado CLT.

**Arquivos de importação têm dados de clientes: não coloque no repositório** (ele é público).

O botão **Completar cadastros pelo CNPJ** consulta os dados públicos da Receita via BrasilAPI e
preenche só razão social, UF, município e CNAEs que estiverem vazios.

## Próximas etapas sugeridas

1. **Leitura automática do e-mail da empresa.** Se o e-mail for Microsoft 365/Outlook: registrar um app no Azure (Microsoft Entra) e ler a caixa pelo Microsoft Graph, criando as demandas automaticamente. Se for Gmail/Google Workspace: o mesmo pela API do Gmail. Hoje o painel tem o botão para o webmail e o registro manual das demandas.
2. **Upload direto para o OneDrive** pelo Microsoft Graph, para não precisar copiar e colar o link.
3. **Resumo diário por e-mail** para as sócias, igual ao da Rotina BIN (GitHub Actions), com o que vence na semana e o que está atrasado.

## Sugestões semanais de informativos

Toda segunda, uma tarefa agendada pesquisa normas e notícias da semana (Diário Oficial, Planalto,
Receita, CGSN/CGIBS, eSocial, MTE, entidades contábeis e jurídicas) e grava as sugestões em
`aquarela/sugestoes.json` no ramo **`informativos-sugestoes`** (só normas públicas, nunca dados de
cliente). O painel lê esse arquivo em **Informativos → Sugestões da semana**: “Criar rascunho” abre o
formulário já preenchido (quem cria vira autora e outra sócia confere) e “Descartar” registra quem
avaliou. Formato: `aquarela-sugestoes-v1` com `sugestoes[]` (`id`, `semana`, `prioridade`, `area`,
`titulo`, `vigencia`, `regimes`, `resumo`, `porque`, `afeta`, `texto`, `fonte1`, `fonte2`, `conferir`).
Campos opcionais: `quando` (`"2026"` = já vale, `"2027"` = muda no ano que vem) e `alvo`
(`regimes`, `folha`, `receitaMin`, `palavras`). Com `alvo`, o próprio painel lista quais clientes
cadastrados são ligados ao tema; o arquivo público continua sem nenhum dado de cliente.

## Texto em quadros e artes para Instagram

O texto do informativo aceita uma marcação simples, usada no painel, no PDF, no WhatsApp e nas artes:

```
Primeiro parágrafo = abertura em destaque.

## Título do quadro
- item da lista
- outro item

! Aviso ou prazo importante (caixa vermelha)
```

Linha em branco separa os blocos. Texto sem marcação continua funcionando (vira parágrafos).

**Capa do Instagram.** Campos opcionais do informativo: *chamada da capa* (frase curta que faz parar de
rolar a tela; `*palavra*` fica em destaque), *número de destaque* (ex.: `10,4%`), *selo* (ex.: `PRAZO`) e
*modelo da capa*. No automático os modelos se alternam a cada informativo: **A** fundo degradê com número
gigante, **B** fundo claro com pergunta e marca-texto, **C** fundo escuro com alerta. As páginas internas
trazem um quadro por página com tópicos numerados e um pedido de ação (salvar, compartilhar), e o
fechamento traz "Comente QUERO", o WhatsApp e o @ do escritório (Configurações → Instagram). A fonte
Inter vai junto no painel (`aquarela/fontes`, licença OFL) para as artes saírem iguais em qualquer aparelho.
No informativo aberto, além da imagem para WhatsApp (que cresce até 1080×1920 se o texto for longo),
há **Instagram: feed** (carrossel 1080×1350) e **Instagram: stories** (1080×1920, respeitando as
áreas de topo e base do app). Capa com título e abertura, uma página por grupo de quadros e um
fechamento com WhatsApp e fontes; a legenda sai pronta para copiar. Enquanto não houver conferência
de outra sócia, todas as imagens saem com a marca RASCUNHO.

## Simples Nacional 2027: IBS e CBS dentro ou fora do DAS

- **Tabela** (Informativos → 📊 Simples 2027: IBS/CBS no DAS): para cada anexo (I a V) e faixa, mostra:
  - a alíquota efetiva de hoje e a de 2027 no DAS;
  - quanto dela é CBS e IBS;
  - o DAS sem CBS e IBS;
  - a CBS e o IBS por fora (10,4% + 0,1%, com a redução de 30% ou 60% quando houver);
  - o total por fora sem créditos.

  Há um exemplo em reais para o faturamento do mês e um botão de **PDF para enviar ao cliente**.
- **Calculadora** (Tributação → Simples 2027: dentro ou fora do DAS): a partir do anexo, da RBT12, do faturamento do mês, das compras com crédito, do crédito médio e da parte vendida a empresas, compara o total a pagar dentro e fora do DAS e o crédito que o cliente-empresa aproveita. Vem preenchida com os dados do cliente escolhido e não grava nada.
- **Fontes:**
  - LC 214/2025, art. 519 e Anexos XVIII a XXII (redação da LC 227/2026), lidos no Planalto;
  - Resolução do Senado 61/2026 (CBS de referência de 10,5%; 10,4% + IBS de 0,1% em 2027–2028);
  - LC 214, art. 41 (opção pelo regime regular);
  - acordo homologado no STF em 21/12/2026 (cobrança a partir de 01/03/2027, sujeita a referendo).
- **Limitações:** a calculadora não considera retenções, exportação, ST/monofásicos, ISS fixo, sublimite estadual nem regimes específicos.

## Informativos: rascunho, sugestões e descartadas

- **Rascunho fora da revisão:** o botão **Tirar da revisão** não apaga o informativo. Ele volta para as **sugestões da semana** com as edições feitas, marcado como "voltou da revisão", e o botão vira **Retomar rascunho**. Um rascunho criado do zero no painel também volta, marcado como "criado no painel".
- **Só se descarta nas sugestões:** o descarte acontece apenas nas sugestões da semana. As descartadas ficam na lista recolhida **🗂 Descartadas**, com os botões **Restaurar** e **🔎 Buscar atualização**. O painel guarda uma cópia de cada uma, então elas continuam ali mesmo depois que a pesquisa semanal tira a semana do arquivo.
- **Atualização automática:** todo dia útil, às 6h41, uma rotina confere as sugestões do arquivo em normas, no Diário Oficial e em notícias, e grava o resultado no campo `atualizacao` de cada sugestão. No painel, o botão **🔎 Atualização** mostra "sem novidades" ou, quando houver fato novo, **🔔 Atualização encontrada**, com o que mudou, o texto novo e as fontes. As sócias só **aprovam** ou **recusam**. A aprovação aplica o texto novo na sugestão (ou no rascunho ligado a ela, que volta a pedir conferência) e restaura a sugestão, se estava descartada.
- **Rascunhos apagados em versões anteriores do painel:** voltam sozinhos para as sugestões, marcados como "voltou da revisão".
- **Informativo conferido:** não sai da revisão. Desfaça a conferência antes.

## Diretrizes de marca e comunicação (informativos e comemorativos)

Valem para qualquer arte, legenda ou mensagem nova do painel.

- **Identidade:**
  - **Cores:** azul #3c427b, roxo #643962 e vinho #b93f4f, com dourado de apoio.
  - **Fontes:** Inter e Inter Display para informação; Great Vibes e Playfair Display só nos cartões comemorativos.
  - **Logo:** sempre visível.
  - **Nada de emoji como ilustração principal.**
- **Tom:** próximo, elegante e humano. Frases curtas, com agradecimento e confiança.
  - Nunca prometer desempenho.
  - Nunca citar entregas, prazos, atrasos ou números do escritório.
  - Nunca expor dados do cliente: valores só em porcentagem e só na versão individual.
  - A assinatura é só "Com carinho".
- **Legendas complementam a arte e não repetem o texto da imagem:**
  - **Instagram:** gancho, contexto humano, uma chamada para interação (comentar, marcar, salvar ou compartilhar) e de 3 a 5 hashtags.
  - **WhatsApp:** mensagem curta e pessoal, com o aviso de funcionamento quando houver.
- **Informativos:** a regra das duas fontes e da conferência por outra sócia continua. A legenda do carrossel traz o gancho, a frase de abertura, o que tem em cada tela, o destaque de prazo e a chamada.
- **Telas sem vazio:** nenhuma tela com um item só. Com menos de 3 itens, o painel junta telas.
- **Revisão:** de tempos em tempos, comparar com o que o mercado usa (formatos, tipografia, tom) e atualizar os modelos, sempre com prévia aprovada pelas sócias antes de publicar.

## Comemorativos (artes de boas festas, feriados e datas dos clientes)

Em **Informativos → 🎉 Comemorativos**, o painel gera artes prontas para WhatsApp e Instagram, nos formatos feed/WhatsApp (1080×1350) e Stories (1080×1920). As artes usam manchas de aquarela, decorações próprias de cada tema e o logo do escritório.

- **Próximas datas:**
  - Natal, Ano Novo e "Boas festas";
  - feriados nacionais e de São Paulo, incluindo pontos facultativos;
  - dias das profissões dos clientes;
  - Dia do Cliente e Dia da Micro e Pequena Empresa.
  - "Ver o ano todo" mostra o ano inteiro. Cada linha mostra quem já fez a arte e quando.
- **Boas festas:** a peça central junta Natal e Ano Novo (árvore + ano com fogos).
- **Estilos:**
  - **Clássico** (padrão): cartão ilustrado com galhos de pinheiro, bolas de Natal, luzes, presentes, letra cursiva (Great Vibes) e serifada (Playfair Display). Ano Novo em azul-noite com dourado; as outras datas ganham moldura dourada.
  - **Marca:** degradê cheio, data ou ano vazados em dourado e título grande.
  - **Editorial:** fundo claro com arco de cor. Aceita foto opcional, que fica só no navegador e não é gravada.
  - **Aquarela:** manchas suaves.
  - O último estilo usado fica escolhido no aparelho.
- **Retrospectiva do ano** (botão em Comemorativos), com a mensagem de WhatsApp pronta.
  - **Para:** um cliente ou "Todos os clientes". A versão genérica serve para todos e para os Stories do escritório.
  - **"Os assuntos que marcaram o ano":** até 3, tirados dos informativos conferidos do ano. Com menos de 3, essa tela se junta à de "O que vem por aí".
  - **Formato:**
    - **Stories:** de 3 a 5 telas, 1080×1920, com barras de progresso.
    - **Feed:** carrossel de 1080×1350, com "1/4" no topo, "arraste para o lado →" e o conteúdo centralizado.
    - **Imagem única:** 1080×1350, com Natal e Ano Novo, para enviar pelo WhatsApp. Pode ser no estilo Clássico (padrão) ou Marca.
  - Mostra só o que é do cliente:
    - crescimento do faturamento, quando os recibos do PGDAS lidos permitem comparar e o crescimento é positivo;
    - marcos do ano: sugeridos pela mudança de regime e pelos pedidos atendidos, e editáveis;
    - novidades para o ano seguinte (editáveis);
    - agradecimento.
  - Nunca mostra entregas, prazos ou números do escritório.
- **Criar arte:** modelo, linha de cima, título, ícone, mensagem e "Para" (ex.: "Com carinho, para Fulano"), tudo editável. "Outra variação" muda as cores e a posição dos desenhos. A legenda do Instagram e a mensagem do WhatsApp são montadas junto: complementam a arte, não a repetem, e têm variações ("Outra legenda").
- **Aviso de funcionamento:** recesso/sem expediente (de–até, com a data de volta calculada no próximo dia útil), horário reduzido (período e horário) ou texto livre. O último aviso usado fica guardado para as próximas artes.
- **Datas da área de cada cliente:** sugeridas pelo CNAE e pelo nome (psicologia, advocacia, arquitetura, publicidade, corretagem de imóveis e de seguros, dublagem, alfaiataria, games, design, contabilidade). "Ajustar" define as datas certas de cada cliente, e cada data mostra a fonte.

## Informativos: quem confere e confirma a leitura

Em **Equipe e histórico**, a coluna **Informativos** define se cada sócia participa da conferência e da confirmação de leitura. Quem "não participa" não aparece na lista de leitura, não recebe o aviso de conferência pendente e não vê o botão de conferir. Na divisão programada, a sócia que sai deixa de participar automaticamente.

## Divisão programada (nova divisão das tarefas com data)

Em **Equipe e histórico → Divisão das tarefas → Programar nova divisão com data**:

- Escolha a **data** em que a nova divisão começa e quem fica com cada obrigação a partir dela. A coluna "Hoje" mostra a divisão atual.
- Se uma sócia **sai**, escolha as iniciais dela. O botão **Passar** troca de uma vez todas as obrigações dela para outra sócia (dá para ajustar uma a uma depois).
- Escolha para quem passam os **clientes** e as **demandas abertas** de quem sai, e se o **acesso** dela ao painel deve ser bloqueado na data.

Até a data, nada muda: o card em Equipe e o aviso no Painel mostram o que vai mudar. Na data, a primeira sócia que abrir o painel aplica a divisão automaticamente; a sócia que sai não dispara a mudança. Também é possível **Aplicar agora**, **Editar** ou **Cancelar**.

Ao aplicar, o painel:
1. grava a nova divisão geral;
2. devolve para a divisão geral as obrigações que estavam com quem sai só em clientes específicos;
3. passa os clientes e as demandas abertas de quem sai para a sócia escolhida;
4. bloqueia o acesso de quem sai, se marcado.

Tudo fica no histórico, com a indicação de que veio da divisão programada.

## Conferência do Google Drive

Em **Obrigações**, o botão **Conferir pastas no Drive** lê as pastas dos clientes (o link da pasta do Google Drive
no cadastro, com todas as subpastas) e procura recibos e guias novos em PDF:

| Documento | Como é reconhecido | Obrigação |
|---|---|---|
| `PGDASD-RECIBO/DECLARACAO/DAS-{CNPJ8}{AAAAMM}…` | nome | PGDAS-D e DAS |
| DAS do Simples (ex.: `ExibirDAS…`) | texto “Documento de Arrecadação do Simples Nacional” | PGDAS-D e DAS (guia) |
| DAS-MEI (PGMEI) | texto/nome | DAS-MEI |
| `Recibo_{CNPJ}_{MMAAAA}_40_…` e `RelatorioExtratoProcessamento…` | nome ou texto do recibo | DCTFWeb (com MIT no Presumido/Real, folha no Simples/MEI) |
| Recibo da EFD-Contribuições | texto (período de apuração) | EFD-Contribuições |
| Recibo da EFD-Reinf, ECD e ECF | texto | EFD-Reinf, ECD, ECF |
| `ReciboDEFIS-…`, `DASNSIMEI-Recibo-…` | nome | DEFIS, DASN-SIMEI |
| DARF | códigos e período (8109/2172/6912/5856; 2089/2372/0220/6012; 5952/1708; previdência) | PIS/Cofins, IRPJ/CSLL, PCC/IRRF, DARF previdenciário |
| Guia do ISS (DAM/DAMSP) | texto (incidência) | ISS municipal |
| Termo de deferimento da opção pelo Simples | texto | mudança de regime confirmada |

O que for reconhecido vira **sugestão de baixa** (cliente, obrigação, competência e link do arquivo). Uma sócia
confere e clica em **Dar baixa nas marcadas**: a entrega fica em nome dela, com o link do comprovante e a origem
“conferência do Drive”. Se a obrigação já estava entregue sem link, a sugestão é só **anexar o comprovante**.
Itens com alerta vêm desmarcados: documento de outro cliente na pasta errada, CNPJ diferente, ou obrigação
que não está marcada para o cliente. **Ignorar** guarda o motivo e o item não volta. O DCTFWeb anual (13º)
e arquivos que não são comprovantes (balancete, contracheque, nota fiscal, contrato…) ficam de fora; PDFs com
cara de comprovante que não foram reconhecidos aparecem numa lista à parte para conferência manual.

Cada arquivo é lido uma vez (fica marcado em `parametros/drive`); **Conferir de novo todos os arquivos** relê
tudo sem reabrir o que já foi confirmado ou ignorado. O Painel avisa quando há comprovantes esperando
confirmação ou quando a última conferência tem 3 dias ou mais.

**Como o acesso funciona.** O painel pede ao Google, na hora do clique, permissão **só de leitura** do Drive
da sócia que está conferindo (janela do Google). O acesso fica só na memória da aba, por até 50 minutos;
nenhuma senha ou chave é guardada, e nada sai do navegador além das consultas ao próprio Google. A leitura do
texto dos PDFs é feita no navegador pelo pdf.js (em `vendor/pdfjs`, Apache 2.0). Por isso a conferência
precisa de um clique: o navegador só abre a janela do Google a partir de um clique.

**Configuração (uma vez)**: no Google Cloud, projeto `aquarela-painel`, ative a **Google Drive API**
(APIs e serviços → Biblioteca). Na primeira conferência o Google pode mostrar “O Google não verificou este
app”: clique em **Avançado → Acessar**. Se aparecer “Acesso bloqueado”, inclua o e-mail de cada sócia em
**Google Auth Platform → Público-alvo → Usuários de teste**. Cada sócia precisa ter acesso à pasta dos clientes.

## Mudança de regime programada

No cadastro do cliente, **Mudança de regime programada** guarda o novo regime, a partir de quando, se a opção
está *confirmada* (com o link do termo de deferimento) ou *a confirmar*. O cliente ganha um selo na lista,
um quadro em destaque na ficha e na Tributação, e entra no aviso "Mudanças de regime" do Painel. Quando a
opção está confirmada, as obrigações passam a seguir o novo regime a partir da competência indicada (as do
regime atual continuam até lá). Informativos dirigidos ao regime novo também passam a incluir esse cliente.

## Brindes de fim de ano

Aba **Brindes**: cada ação (ex.: Natal 2026) tem data de entrega, orçamento por categoria (brinde,
cartão e gráfica, embalagem, envio) e um cronograma com dona e prazo para cada etapa: orçamento,
lista, confirmação de endereços, decisão do brinde, compra, cartão, kits, envio e conferência. O
cronograma é contado para trás a partir da data de entrega (se já estiver em cima da hora, ele é
comprimido até hoje) e as etapas são divididas igualmente entre as sócias, inclusive quem ainda só
está cadastrada pelas iniciais. Etapa atrasada aparece no Painel de cada sócia, e “Copiar resumo
para o grupo” gera a cobrança pronta para o WhatsApp.

Destinatários (sócios das empresas clientes e parceiros) ficam guardados de um ano para o outro:
a cada ação só se pede a confirmação do endereço (botão abre o WhatsApp com a mensagem pronta).
Cotações, escolha do brinde, envio (Correios, motoboy, em mãos), rastreio e gastos ficam
registrados com quem fez; gasto pago do bolso de uma sócia aparece como reembolso pendente.
Os endereços ficam só no banco do painel (Firestore), nunca no repositório.

**Empresas e sócios: quem ganha brinde**: lista todos os clientes ativos; em cada um se marca se ganha
(a decidir / ganha / não ganha) e quais sócios recebem. “Sócios na Receita” traz os nomes do quadro societário
público do CNPJ (BrasilAPI, sem CPF). Empresa “não ganha” tira os sócios dela do envio. Com o valor estimado por
brinde e o envio estimado por pessoa (em “Editar ação”, até escolher a cotação), o painel mostra a quantidade de
brindes e a previsão de custo por empresa e no total, comparada ao orçamento.

**Tudo pode ser alterado depois**, sempre com registro no histórico de quem mudou e o valor anterior:
decisão de cada empresa, escolha do brinde (trocar ou desfazer), cotações, gastos (editar ou excluir),
confirmação de endereço, envio e entrega (desfazer), e as pendências (editar, alterar a resposta ou reabrir).

**Pendências e decisões**: no topo da ação ficam as perguntas em aberto (decisão ou informação que falta),
cada uma com quem responde, prazo e a resposta registrada. Destinatários com cadastro incompleto (nome “a confirmar”,
sem rua, número, cidade, UF ou CEP) aparecem sozinhos em “Cadastros incompletos”. Tudo isso vai no resumo para o
grupo e no Painel de cada sócia. Em “Colar lista” dá para deixar campos em branco e usar a 11ª coluna como observação.

**Ao atualizar o painel com esta aba**, publique de novo as regras: Firebase → Firestore Database →
Regras → colar `aquarela/firestore.rules` → Publicar (a coleção nova `brindes` precisa da regra).
