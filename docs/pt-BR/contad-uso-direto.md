# CICA × CONTAD — como usar a conciliação bancária

*Atualizado em 07/12/2026. Substitui a versão de 23/11 e o treinamento.*

A CICA concilia sozinha o extrato do banco com o Razão do Domínio. Ela busca as duas coisas no próprio Domínio,
confere, aprende as regras de conta com o histórico do escritório e prepara os lançamentos que faltam. O escritório
só olha o que ficou em aberto e importa o arquivo no Domínio quando quiser. Nada fica esperando a aprovação de
ninguém.

## Antes de começar

- **Acesso:** cada pessoa recebe um convite por e-mail com um link de ativação e cria a própria senha por ele.
- **Agente:** o agente da CICA no servidor do escritório lê o Domínio **só para leitura** e precisa estar ligado
  no expediente. Ele nunca grava nada no Domínio.
- **Extrato no Domínio:** continue importando o extrato do banco no Domínio como já faz. É dali que a CICA o lê.
  Não é preciso mandar OFX.

## O que a CICA faz sozinha

A cada 2 horas, das 8h às 18h, de segunda a sábado:

1. **Busca no Domínio**, para cada conta bancária acompanhada, o extrato importado e o Razão do **mês anterior**.
   Até o dia 15, busca também o mês **retrasado**, porque o Domínio ainda recebe lançamentos dele. Só entram os
   movimentos novos; nenhum movimento entra duas vezes.
2. **Confere com o Razão:**
   - **par exato:** mesma conta, data, direção e valor, com um único registro no Razão;
   - **valores repetidos:** vários movimentos iguais no mesmo dia, com a mesma quantidade no extrato e no Razão;
   - **grupo do mesmo dia:** um movimento do banco contra vários lançamentos do Razão no mesmo dia, ou o contrário,
     com a mesma soma ao centavo. Exemplos:
     - cobranças creditadas uma a uma e lançadas como um recebimento por dia;
     - folha paga num débito e lançada por funcionário;
     - boleto pago lançado como principal e juros.
3. **Aprende as regras de conta (DE-PARA) com o Razão** e as deixa ativas. Para movimentos que nunca apareceram
   no Razão, a IA sugere uma conta entre as que a empresa já usa. A sugestão só vira regra se acertar 90% ou mais
   num teste às cegas contra o Razão.
4. **Lança o que falta no Razão** quando uma regra reconhece o movimento. O lançamento fica pronto para o arquivo
   do Domínio.
5. **Continua relendo o Razão** de um mês que ainda tem movimento em aberto, até o fim do segundo mês seguinte.
   Por exemplo, outubro é relido até 31/12. Se o escritório lançar depois, a CICA confere sozinha.

Além disso, **a partir do dia 16** de cada mês, a CICA consulta no Domínio as empresas que ainda não acompanha.
Quem tiver extrato importado no mês anterior passa a ser acompanhada sozinha, sem cadastro.

## O que o escritório faz

### 1. Ver o resultado

**Conciliação bancária → Conciliação por empresa →** escolha a empresa **→ Ver resultado.** Cada quadro mostra
quantos movimentos tiveram cada destino; clique nele para filtrar a lista. Cada movimento mostra o que aconteceu:

| Situação | O que significa |
|---|---|
| *Conferido com o Razão* | Está no Razão: em par, em valores repetidos ou em grupo do mesmo dia |
| *Lançado pela CICA* | Não estava no Razão; a CICA preparou o lançamento por uma regra |
| *Enviado ao Domínio* | O lançamento da CICA já foi para um arquivo do Domínio |
| *No Razão · valor repetido* | O Razão tem o mesmo valor e data em mais de um lançamento; a CICA não escolhe qual |
| *Parecido com o Razão · não lançado* | Há no Razão o mesmo valor e direção até 5 dias de diferença; nada é lançado para não duplicar |
| *Sem regra · não lançado* | Não está no Razão e nenhuma regra reconhece o movimento |

Ao abrir um movimento, você vê cada lançamento do Razão ligado a ele, com o valor e o motivo da conferência.

### 2. Tratar o que ficou em aberto

- **O lançamento ainda vai entrar no Razão:** não faça nada. A CICA relê o Razão e confere sozinha.
- **Está no Razão do mesmo dia de outro jeito**, por exemplo vários contra vários: abra o movimento, escolha o
  lançamento do Razão, informe a evidência (documento, número do título) e confirme. Dá para ligar mais de um
  lançamento até completar o valor.
- **Está no Razão com outra data** (por exemplo, Razão no sábado e banco na segunda): a CICA não liga movimento
  e lançamento de datas diferentes. Corrija a data no Domínio, se for o caso, ou use *Outras ações → Ignorar movimento*, informando o
  motivo (por exemplo, “no Razão em 03/10”).
- **Não deve ser conciliado:** use *Outras ações → Ignorar movimento*, com o motivo. *Restaurar para revisão*
  desfaz isso.
- **Uma conferência automática está errada:** use *Desfazer* no movimento. A CICA nunca refaz sozinha o que uma
  pessoa desfez.

### 3. Enviar ao Domínio (quando quiser)

**Conciliação bancária → Exportações → Validar e gerar arquivo.** O painel mostra quantos lançamentos estão
prontos e quais aguardam o Razão atualizado daquele mês.

- Cada lançamento da CICA só vai para o arquivo depois de um Razão lido depois dele. Isso evita duplicar o que o
  escritório lançou à mão. Use *Atualizar Razão* se quiser adiantar.
- Baixe o `.txt` e importe no Domínio: **Utilitários → Importação → Importador**, Tipo TXT, “Lançamentos Contábeis
  em Lote (Leiaute Domínio Sistemas)”.
- O histórico de cada lançamento traz o texto do extrato (por exemplo, o número do boleto) para facilitar a
  conferência no Domínio.

## O que a CICA nunca faz sozinha

- Não escreve no Domínio: só gera o arquivo, e quem importa é o escritório.
- Não lança o que já está no Razão, nem o que é parecido com um registro do Razão.
- Se um Razão novo mostrar que o escritório já lançou, retira sozinha o lançamento da CICA que ainda não foi
  enviado.
- Não exporta o mesmo lançamento duas vezes.
- Não inventa conta: usa só contas do plano do Domínio da empresa.
- Não aceita OFX de uma conta que já pertence a outra empresa do escritório.
- Não aceita OFX do banco de um mês que a conta já recebe pelo extrato do Domínio, para não contar o mesmo
  movimento duas vezes.

## Outros recursos

- **Empresa que não importa extrato no Domínio:** envie o extrato pela CICA, em *Conciliação bancária →
  Importar extrato*, escolhendo a empresa e a conta. O Razão continua vindo sozinho do Domínio:
  - **OFX do banco (recomendado, qualquer banco):** entra como o extrato do Domínio. A CICA confere, aplica as regras e
    lança o que falta;
  - **PDF do Sicredi:** também é conferido e lançado, porque a CICA confere a leitura pelo saldo de cada linha;
  - **PDF de outro banco:** a CICA compara com o Razão, mas **não lança**, porque não consegue garantir se cada
    linha é entrada ou saída. Na lista, aparece como “PDF sem leitura validada · não lançado”. Para lançar, envie o
    OFX;
  - **depois do envio:** a CICA volta a buscar o Razão desses meses a cada 2 horas, das 8h às 18h, de segunda a
    sábado (no máximo uma vez por dia por mês), enquanto o mês estiver recente ou tiver movimento em aberto. O que a
    contadora lançar depois é conferido sozinho;
  - o mesmo movimento enviado em dois arquivos (por exemplo, PDF e OFX) não entra duas vezes.
- **Outros arquivos do mês (passo 3 do resultado):** no resultado do mês de cada empresa, a linha do tempo tem
  quatro passos: *1. Extrato importado · 2. Conferência com o Razão · 3. Outros arquivos do mês · 4. Envio ao
  Domínio*. Clique no passo 3 (ou desça até *Outros arquivos do mês*) e selecione todos os arquivos de uma vez
  (francesinha, aplicação, empréstimo, cartão, caixa, .xls de títulos e escaneados). Empresa, competência, extrato e
  Razão já vêm da página. Clique em *Ler os arquivos do mês*: o resultado aparece ali mesmo e o passo 3 fica
  marcado. Fica guardado só o resumo do último envio; os arquivos não são guardados. Se a posição de títulos do
  Domínio ainda não chegou, use *Buscar posição de títulos do Domínio* ou envie os .xls.
  - **O que falta no Domínio:** depois da leitura, o passo 3 lista os lançamentos que os arquivos mostram e que ainda
    não estão no Razão: o movimento do banco sem lançamento e a baixa de cada NF que o Domínio ainda mostra em aberto.
    O que já está no Domínio fica de fora. Confira a lista e clique em *Pôr os lançamentos no arquivo do Domínio*;
    eles saem no arquivo do passo 4, que você importa no Domínio. A CICA confere o Razão de novo antes de lançar.
    Enquanto o arquivo não for gerado, *Desfazer* cancela os lançamentos.
  - **Fica para a contadora:** o que a CICA não consegue lançar sozinha, cada item com o motivo (conta não achada,
    movimento sinalizado, título emitido no mês). Sem a posição de títulos do Domínio do fim do mês, nenhuma baixa
    entra no arquivo, porque não dá para saber se ela já foi feita. Lançamentos do caixa, da CEF ou de outro banco
    também ficam aqui: a CICA só tem o Razão da conta deste extrato e não sabe se eles já estão no Domínio.
- **Fechamento do mês:** para o mês sem extrato na CICA, em *Conciliação bancária → Mais opções → Fechamento do mês*.
  Cruza o extrato com a posição de títulos e outros arquivos do mês (por exemplo, francesinha e caixa). Serve para
  conferir o mês: nada é lançado por ali.
  1. Escolha a empresa e a competência e clique em *Buscar do Domínio* para trazer o extrato e as posições.
     Marque *Usar o extrato e a posição de títulos trazidos do Domínio*.
  2. Em *Todos os arquivos do mês*, selecione os arquivos de uma vez (francesinha, aplicação, empréstimo, cartão,
     caixa, Razão e escaneados). A CICA reconhece cada um pelo conteúdo, não pelo nome, e preenche os campos.
  3. Confira a lista: cada arquivo mostra o que a CICA entendeu e para onde vai. Para trocar, escolha outro
     destino ou *Não usar*. Arquivo não reconhecido fica destacado e não é usado. Os campos de cada arquivo
     ficam em *Anexar um por um*, para quem quiser enviar um arquivo avulso.
  4. Se a empresa não tiver conta bancária vinculada, informe a *Conta contábil do banco do extrato*. O Razão pode
     ser o completo, com todas as contas, como sai do Domínio: a CICA usa só a conta do banco.
  5. Clique em *Conferir o mês*.

  Dos PDFs, só o texto das primeiras páginas vai para o reconhecimento. Os escaneados são lidos no seu
  computador e não são enviados. Os campos de cada arquivo continuam lá para quem preferir.

## Situação em 04/12/2026

| | |
|---|---|
| Empresas acompanhadas | 9 (12 contas bancárias) |
| Outubro | 1.559 movimentos; 1.467 conferidos sozinhos (94%); 92 em aberto |
| Em aberto | 58 são saídas de uma empresa que ainda não estão no Razão de outubro; os demais pedem uma olhada |
| Novembro | Entra sozinho quando o extrato de novembro for importado no Domínio |

## Dúvidas comuns

- **Por que um movimento ficou em aberto?** Ou ele ainda não está no Razão, ou está de um jeito que a CICA não
  liga com segurança (data diferente, vários contra vários). O quadro do resultado separa os dois casos.
- **Lancei à mão algo que a CICA também lançou.**
  - Antes do arquivo: o Razão novo faz a CICA retirar o lançamento dela.
  - Depois de importado no Domínio: o arquivo não é enviado de novo; estorne no Domínio.
- **Uma empresa nova começou a importar extrato no Domínio.** Ela entra sozinha a partir do dia 16 do mês
  seguinte.
