# Mensagem à CONTAD — conciliação da SURIA com várias fontes

> **VERSÃO FINAL PARA ENVIO, AINDA NÃO ENVIADA** (01/12/2026). O envio é do responsável (AGENTS.md: nenhuma
> mensagem por inferência). Texto sem formatação, pronto para colar no e-mail.
> Base: reunião de 24/11; evidências da D-420/V-477; fontes do Domínio da D-431 a D-433 e V-492; escaneados na tela
> da D-434 a D-436 e V-497 (publicado na v152).
> **Já pedido à parte (30/11):** Razão e francesinha de outubro, em mensagem curta à Grazi; aqui só se complementa
> com o caixa em dinheiro e a Caixa Econômica, se o Razão não as trouxer.
> **Fora desta mensagem:** a estimativa de esforço e custo (R-25) é do responsável; nenhum valor ou prazo foi
> escrito aqui.
> **Anexo:** [`contad-agente-o-que-esta-instalado.md`](contad-agente-o-que-esta-instalado.md).
> **Perguntas internas:** 1 = Q-50, 2 = Q-53, 3 = Q-52, 4 = Q-58, 5 = Q-59, 6 = Q-67, 7 = Q-54, 8 = Q-55,
> 9 = Q-56, 10 = Q-57, 11 = Q-66, 12 = Q-51, 13 = Q-60, 14 = Q-61, 15 = Q-62, 16 = Q-63, 17 = Q-64, 18 = Q-65.
> As que bloqueiam o fechamento são 1, 2, 3, 4 e 5.

---

```text
Assunto: SURIA — conciliação com várias fontes: o que já vem do Domínio e o que precisamos confirmar

Oi, Grazi! Tudo bem?

Obrigado pela reunião de 24/11 e pelos documentos de outubro da SURIA. Segue um resumo de como ficou e as
perguntas que precisamos que vocês confirmem para fechar o mês no sistema.

COMO VAI FUNCIONAR

- Para lançar o mês, o sistema cruza o extrato com a francesinha, as contas a receber e a pagar, a planilha
  de caixa da cliente, o extrato da aplicação e os documentos escaneados.
- Como as baixas deixam de ser feitas no Domínio, o CICA mantém os títulos em aberto e mostra, no fim do mês,
  a posição por nota fiscal.
- O que o sistema não identificar com segurança não é lançado: fica numa lista de pendências, com o motivo,
  para vocês decidirem. Cada decisão pode virar regra daquela empresa.
- Outubro está sendo processado em modo de teste, sem gerar arquivo para o Domínio, para compararmos com o que
  vocês já lançaram. Em seguida rodamos novembro no sistema.

O QUE MUDOU DESDE A REUNIÃO

1) O agente instalado no servidor de vocês passou a trazer direto do Domínio, só lendo e sem alterar nada:
   - o extrato bancário que vocês já importam no Domínio;
   - as contas a receber e a pagar em qualquer data.
   Conferimos com outubro: o extrato do Domínio tem os mesmos 166 lançamentos do PDF do Sicredi, e as posições
   de 30/09 e 31/10 batem parcela a parcela com os relatórios que vocês nos mandaram. Por isso, o extrato do
   Sicredi e os relatórios de contas a receber e a pagar não precisam mais ser enviados.

2) Os documentos escaneados (boletos, recibos e guias) podem ser lidos na própria tela de Fechamento do mês do
   CICA. A leitura é feita no computador de vocês: o PDF não sai da máquina, só o texto lido. Com os scans de
   outubro, o sistema reconheceu 46 dos 47 pagamentos que tinham comprovante.

Continuam vindo de vocês, porque não estão no Domínio:
- a francesinha (relatório de cobrança do Sicredi). É a peça mais importante: sem ela o sistema não sabe quais
  notas foram pagas em cada crédito de cobrança. Em outubro, só com o que vem do Domínio, cerca de 16% dos
  movimentos foram resolvidos automaticamente; com a francesinha e os demais arquivos, cerca de 47%;
- a planilha de caixa da cliente;
- o extrato da aplicação;
- o cronograma ou extrato do empréstimo;
- a fatura do cartão;
- os documentos escaneados;
- o extrato da Caixa Econômica.

O QUE ENCONTRAMOS NOS ARQUIVOS — PODEM CONFIRMAR OU CORRIGIR?

Antes de perguntar, olhamos o que vocês enviaram: o Razão de setembro da conta Banco Sicredi, o plano de contas
da SURIA, as contas a receber e a pagar de setembro e outubro, a francesinha e o caixa de outubro. Na maior
parte das dúvidas o próprio material mostra como vocês fazem hoje, então só pedimos que confirmem ou corrijam.
Até a confirmação, o sistema mostra essas contas só como sugestão; nada é lançado.

1. Clientes e fornecedores. O plano tem uma conta para cada cliente (3.067) e para cada fornecedor (739). No
   Razão do banco, vocês usam contas de passagem: recebimentos (cobrança e PIX) contra 9 - COBRANÇA e
   pagamentos (boleto e PIX) contra 4 - PAGAMENTO DE FORNECEDORES. Entendemos que é a baixa de cada nota que
   leva o valor da conta de passagem para a conta do cliente ou do fornecedor. Como a baixa passa a ser feita
   pelo CICA, a proposta é gerar esse segundo lançamento: COBRANÇA x conta do cliente, e conta do fornecedor x
   PAGAMENTO DE FORNECEDORES, uma linha por nota. O código do cliente e do fornecedor nas contas a receber e a
   pagar é o próprio código da conta no plano (147 de 151 clientes e 17 de 19 fornecedores de setembro), e é
   por ele que o CICA encontra a conta. O lançamento do banco continua como hoje. É assim?

2. Juros recebidos. Em setembro, a cobrança foi lançada pelo total, com os juros juntos, contra COBRANÇA. A
   proposta é separar, na baixa, o valor da nota (conta do cliente) e os juros e a multa em 132 - JUROS
   ATIVOS. Desconto concedido iria para 230 - DESCONTOS CONCEDIDOS. Vocês usam outra conta para a multa?

3. "Seu Nº" da francesinha. O formato *1NNNNNNPP traz o número da nota (6 dígitos) e a parcela (2 dígitos):
   as 51 notas de outubro nesse formato estão no caixa da cliente. O formato XX0000nnnn parece uma numeração
   sequencial do boleto, sem relação com a nota. Esse número aparece em algum relatório que ligue o boleto à
   nota?

4. Diferença de centavos. Propomos tolerância zero: em outubro nenhuma pendência foi causada por centavos.
   Concordam?

5. "Total Geral" dos relatórios de contas a receber e a pagar. A diferença foi sempre uma nota sem saldo que o
   relatório não detalha: no a pagar de setembro, uma nota de 793,40, já paga, entra no total mas não aparece
   nas linhas; no a receber de outubro, uma nota aparece com valor zero na linha e 9.110,46 no total. O saldo
   fecha nos dois casos. É o comportamento normal do relatório? (Como as contas a receber e a pagar agora vêm
   do Domínio, isso só importa se precisarmos voltar a usar o relatório.)

6. Baixa do tipo "devolução". Para as contas a receber e a pagar vindas do Domínio baterem com os relatórios,
   tivemos de considerar um tipo de baixa que quita a nota sem ser pagamento, desconto ou abatimento. Ele
   aparece em centenas de notas antigas da SURIA (de 2006 a 2025). Pela ordem das colunas no relatório, parece
   ser a devolução. É isso? Em que situação vocês usam essa baixa?

7. Aplicação. Aplicações e resgates foram lançados contra 13 - APLICAÇÃO SICREDINVEST AUTOMATICO. Para o
   rendimento e o IRRF, propomos 134 - RECEITA DE APLICAÇÕES FINANCEIRAS e 232 - IRRF S/ APLICAÇÃO FINANCEIRA,
   por resgate, como aparece no extrato da aplicação. Vimos também contas de provisão (14, 15 e 16). Qual das
   duas formas vocês usam?

8. Empréstimo Sicredi. A parcela 02/35 foi dividida entre o contrato (117, principal 8.850,94) e 231 - JUROS
   PASSIVOS (122,39). O cronograma do banco só traz o total da parcela. De onde vem a divisão entre principal e
   juros a cada mês? Existe cronograma do empréstimo da Caixa Econômica?

9. Fatura do cartão. Em setembro, a fatura foi lançada pelo total contra PAGAMENTO DE FORNECEDORES. Seguimos
   assim, ou cada despesa da fatura deve ser lançada?

10. Caixa e Caixa Econômica. O saque foi lançado contra 1 - CAIXA e a transferência contra 3 - CAIXA ECONOMICA
    FEDERAL. Em outubro, o sistema já liga a saída de um lado com a entrada do outro (5.000,00 para a Caixa
    Econômica e 30.000,00 para o caixa). Usamos essas contas?

11. Folha, guias e sócios.
    - Folha: o débito foi lançado contra PAGAMENTO DE FORNECEDORES.
    - Guias: FGTS (75), Simples (100), ICMS diferencial (83), consignado (78) e tributos federais, estes
      divididos entre IRRF, INSS e contribuições.
    - Sócios: os PIX foram lançados como empréstimo aos sócios (385 e 386), meio a meio.
    O caixa de outubro descreve um PIX aos sócios como "distribuição de lucros". Continua como empréstimo?

12. Marketplace. Na reunião, os PIX para a instituição de pagamento do marketplace foram descritos como
    despesa de propaganda. Em setembro, porém, foram lançados como pagamento de fornecedor, com baixa em notas
    do marketplace. Qual vale? E como ratear a comissão por nota?

O QUE AINDA PRECISAMOS COMBINAR

13. Critério de aceite: qual percentual automático mínimo e qual taxa de erro vocês consideram aceitáveis?
    Novembro roda em paralelo com a operadora ou só no sistema? Quem valida?

14. Daqui em diante, qual é a posição oficial dos títulos: a do CICA ou a do Domínio? O fiscal seguirá
    emitindo as contas a pagar e a receber do mês anterior, ou o CICA substitui?

15. Quem importa no Domínio o arquivo de lançamentos que o CICA gera, e quando dá para fazermos uma
    importação de teste?

16. Dá para obter o extrato da Caixa Econômica em OFX ou PDF, em vez do texto copiado no Word?

17. O "Conciliador Contábil" que vocês citaram como referência: qual produto ou tela é, e quais funções
    vocês usavam?

18. Os arquivos que continuam vindo de vocês (francesinha, caixa, aplicação, empréstimo, cartão, escaneados e
    Caixa Econômica): como vão chegar todo mês? Pela tela do CICA, por quem e até que dia? E por quanto tempo
    devemos guardá-los?

PARA COMPARARMOS OUTUBRO

Sobre o Razão e a francesinha de outubro que pedimos ontem: se o Razão não trouxer também o caixa em dinheiro
e a Caixa Econômica, mandem essas duas contas, em PDF, no mesmo modelo do Razão de setembro.

Segue em anexo uma explicação curta do que está instalado no servidor de vocês e do que ele faz, caso alguém
pergunte.

Assim que outubro estiver pronto para olharmos juntos, avisamos.

Abraço,
```
