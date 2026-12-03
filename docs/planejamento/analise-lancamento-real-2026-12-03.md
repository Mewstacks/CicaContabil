# Lançamento real do fechamento do mês — análise para decisão (03/12/2026)

> Preparado pelo executor (Claude Code) a pedido do responsável (“prepara as opções do lançamento real”,
> 03/12/2026). **Não é decisão:** é o passo 6 da §27 do plano multifontes, que é do responsável. Contexto: D-393
> (uso direto), D-421 (desenho das baixas), D-437 (o histórico decide as contas), D-442/V-507 (contas sugeridas
> conferidas com o Razão de outubro). Nenhum valor comercial, prazo da cliente ou autorização é presumido.

## O problema em uma frase

Hoje o CICA só **simula** o fechamento. Para chegar ao que a CONTAD pediu na reunião — cerca de 70% lançado sozinho
(R-19) e as baixas saindo do Domínio para o CICA (R-07) —, alguém tem que lançar primeiro. Se a CONTAD continuar
lançando à mão, o CICA só pode conferir. Se o CICA lançar primeiro, a CONTAD deixa de lançar o que ele gerou.

## O que existe e onde está o conflito

| Peça | O que faz hoje | Trava |
|---|---|---|
| **Uso direto (D-393)** | Lança e aprova sozinho o movimento do banco classificado por regra DE-PARA ativa; exporta `.txt` (lote 19). | Só depois que o **Razão do mês chega**, e nunca o que já está no Razão. Feito para não duplicar o que a CONTAD já lançou. |
| **Fechamento multifontes (D-409 a D-442)** | Casa extrato, francesinha, caixa, posições, aplicação, empréstimo, cartão e escaneados; sugere contas; lista as baixas em `lancamentos-previstos.csv`. | Não grava nada (D-413). A D-421 só deixa lançar com contas confirmadas, Razão recebido, título ainda aberto no Domínio e **fontes do mês guardadas**. |

O conflito tem três pontos concretos:

1. **Quem lança primeiro.** A trava da D-393 (“só depois do Razão”) pressupõe a CONTAD lançando antes. Com ela
   lançando antes, sobram ao CICA as lacunas; a meta de 70% nunca aparece no lançamento.
2. **Duas fontes para o lado do banco.** O uso direto decide a contrapartida pela regra DE-PARA. O multifontes decide
   pela fonte do mês (francesinha, caixa, aplicação…). Sem uma ordem de precedência, o mesmo movimento pode sair duas
   vezes ou com contas diferentes.
3. **A carteira de títulos.** Pela R-07, a CONTAD para de baixar títulos no Domínio. A posição do Domínio, que hoje é a
   abertura da simulação (D-432/D-433), passa a mostrar tudo aberto depois do corte. O CICA precisa **guardar a
   própria posição de fechamento** e usá-la como abertura do mês seguinte, lendo do Domínio só os títulos novos.

O item 3 da D-421 já não vale como estava: “contas confirmadas pela contadora” foi substituído pela D-437 (o histórico
decide; o que ele não decide fica para a contadora na tela).

## Outubro como se tivesse sido o mês do corte (V-507, extrato Sicredi da SURIA)

| | Movimentos | Valor |
|---|---:|---:|
| Lançamento do banco com **uma** conta sugerida (automáticos 114 + identificados pelo caixa 39) | **153 de 166 (92%)** | 580.059,22 |
| Para a contadora: sinalizados 7 + conta do banco a escolher 6 (sócios, Pronampe) | 13 | 61.116,30 |

| Baixas de título | Quantidade |
|---|---:|
| Prontas (36) + as que a CONTAD fez à mão e o CICA teria gerado (118) | **154 de 166 (93%)** |
| Para a contadora: “escolher” entre contas de mesmo nome | 6 |
| Para a contadora: sem conta | 6 |

Contra o Razão da CONTAD: contrapartida do banco igual em 158 de 166; baixa na mesma conta em 140 das 152 com
partida de mesmo valor, e em mais 11 a conta certa está entre as candidatas. As abas CAIXA e CEF (sem extrato) somam
mais 18 movimentos, dos quais 14 automáticos.

## Opções

### A. Só prévia (como hoje)

A CONTAD continua lançando banco e baixas no Domínio. O CICA entrega a prévia e a posição para ela conferir.

- **A favor:** nenhum risco de lançamento em dobro; nada a construir.
- **Contra:** não cumpre a R-07 nem a R-19; o trabalho manual continua igual; não há como medir o aceite (Q-60)
  no lançamento.

### B. Paralelo com arquivo real em empresa de teste (validação)

O CICA gera o `.txt` completo do mês (banco pelo uso direto + baixas pelo multifontes) e a CONTAD o importa numa
**empresa de teste** do Domínio. A empresa real continua com o lançamento manual. A comparação linha a linha com o
Razão manual usa os mesmos scripts de outubro.

- **A favor:** prova a importação de verdade (V-428, Q-62) e dá o número do aceite (Q-60) sem risco na empresa real.
  É o que a R-20 descreve para novembro (“em paralelo com a operadora”).
- **Contra:** a CONTAD ainda faz o trabalho duas vezes (o manual e a importação de teste). Não muda o dia a dia.
- **A construir:** gerar o `.txt` das baixas (lote 19 tipo X, um par por partida, D-421 item 4) e a precedência do
  lado do banco (abaixo); a geração pode ficar fora da trava “Razão recebido”, porque o destino é a empresa de teste.

### C. Sistema primeiro, com data de corte por conta bancária (operação)

A partir de uma competência combinada, para a conta Sicredi da SURIA, a CONTAD **para** de lançar o banco e de
baixar títulos no Domínio. No fim do mês, o CICA gera o lançamento do que é automático; o que fica sinalizado aparece
para ela na tela, e a decisão dela vira regra (D-437). Ela importa o `.txt` na empresa real.

- **A favor:** é o produto que a reunião descreveu (R-07, R-19). O trabalho da contadora cai para as exceções
  (em outubro, 13 movimentos e 12 baixas).
- **Contra:** erro de conta vai para a escrita real (o Domínio permite estornar, mas é trabalho). Exige as peças
  abaixo antes do primeiro mês.
- **A construir ou decidir:**
  1. **Precedência do lado do banco:** regra DE-PARA ativa do uso direto primeiro; sem regra, a conta do
     multifontes quando for uma só; senão, vai para a contadora. Um movimento gera um lançamento de banco, nunca dois.
  2. **Trava da D-393 ajustada, não revogada:** em vez de esperar o Razão “chegar”, o CICA lê o Razão do mês **na
     hora de gerar** e continua sem lançar o que já estiver lá. Depois do corte o Razão da conta vem vazio, então
     nada é bloqueado; se a CONTAD lançar algo à mão por engano, a trava pega.
  3. **Carteira própria (R-07):** gravar a posição de fechamento do CICA por empresa e competência e usá-la como
     abertura do mês seguinte; do Domínio, ler só os títulos novos. Depois do corte, título baixado no Domínio vira
     sinalização (“baixado à mão também?”), não abertura.
  4. **Guarda das fontes do mês:** para lançar e poder refazer, francesinha, caixa e demais arquivos precisam ficar
     guardados por um prazo. Envolve dados pessoais (LGPD) e a Q-65 (como chegam e por quanto tempo). **Decisão
     própria do responsável.**
  5. **Importação de teste antes do corte:** a opção B, pelo menos uma vez.

### Variação de C: corte só das cobranças primeiro

Começar o corte só pelos recebimentos da francesinha (em outubro, 82 baixas de títulos da posição e 17 do mês, a
parte mais mecânica), mantendo os pagamentos manuais por um mês. Reduz o risco do primeiro mês, mas obriga a dividir
o lançamento do banco por tipo de movimento e deixa duas rotinas convivendo. Só vale se a CONTAD pedir.

## Recomendação

**B para novembro e C a partir de uma competência combinada com a CONTAD** (a primeira possível é dezembro/2026,
fechada em janeiro, se a importação de teste passar).

- Até o corte, a CONTAD lança novembro à mão como sempre; rodá-lo como B dá o número do aceite (Q-60) e a prova da
  importação (Q-62) sem tocar na empresa real.
- O corte (C) depende de duas coisas que não são técnicas: a data de corte, combinada com a CONTAD, e a decisão sobre
  guardar as fontes do mês (item C.4).
- A precedência do banco (C.1) e a trava ajustada (C.2) servem às duas opções e podem ser feitas já. A carteira
  própria (C.3) só é necessária para C.

## O que precisa do responsável

1. Escolher A, B, C ou B → C.
2. Se C: a data de corte a propor à CONTAD e a decisão sobre a guarda das fontes do mês (prazo e onde ficam).
3. Incluir na mensagem à CONTAD, se for B ou C, o pedido da empresa de teste no Domínio para a importação (Q-62).

## O que precisa da CONTAD

- Empresa de teste no Domínio e quem faz a importação (Q-62).
- Critério de aceite (Q-60).
- Para C: a data de corte e o compromisso de não lançar nem baixar à mão a conta cortada.
- Os arquivos de novembro que não vêm do Domínio (francesinha, caixa, aplicação, empréstimo, cartão, escaneados).

Sem custo, IA, deploy ou mensagem externa nesta análise. Os números de outubro vêm dos relatórios locais da V-507.
