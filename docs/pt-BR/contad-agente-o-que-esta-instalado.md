# O que está instalado no servidor da CONTAD

> **RASCUNHO PARA A CLIENTE, NÃO ENVIADO.** Atende ao pedido da reunião de 24/11/2026 [41:32–43:09]
> ("se me questionarem, preciso saber responder"). Revisto em 30/11/2026 para a versão 1.0.14 (D-432, V-492).
> Revisar antes de enviar. Fonte técnica:
> [`docs/contad-agente-oficial-windows-server.md`](../contad-agente-oficial-windows-server.md).
> Nome do pacote e do serviço conferidos em `agent-windows/installer/Package.wxs`.

## Em uma frase

É um programa da CICA que **só lê** algumas informações do banco de dados do Domínio e as envia, por
conexão segura, para a CICA usar na conciliação. Ele **não grava, não altera e não apaga nada** no Domínio.

## O que é

- Nome: **CICA Agent** (serviço do Windows `CicaAgent`), versão 1.0.14, instalado no servidor SVAPL02 em
  17/11/2026 e atualizado em 30/11/2026.
- Roda como serviço do Windows, inicia sozinho com o servidor e fica em segundo plano.
- Foi instalado por um pacote de instalação padrão do Windows (MSI).

## Como acessa o Domínio

- Usa o **usuário externo do Domínio** que a CONTAD forneceu, com permissão **somente de leitura**.
  Esse usuário nem consegue entrar no Domínio para operar.
- Faz apenas **consultas fixas**, definidas pela CICA e conferidas por código; não aceita consultas livres.

## O que ele lê

- Cadastro das empresas da carteira e seus planos de contas.
- Lançamentos do Razão da conta bancária vinculada, do mês pedido na tela da CICA.
- Títulos a pagar e a receber (parcelas e baixas) da empresa e do mês pedidos.
- O extrato bancário que vocês importam no Domínio, do mês pedido.
- A posição de contas a receber e a pagar numa data (parcelas em aberto, com o código, o nome e o CPF/CNPJ
  do cliente ou fornecedor, os mesmos dados do relatório que vocês emitem).

Ele só busca o que for pedido pela tela da CICA, por empresa e mês. Os dados de clientes e fornecedores
ficam guardados na CICA com o mesmo acesso restrito dos arquivos que vocês já enviam.

## Para onde envia

- Somente para o sistema da CICA, pela internet, com **conexão criptografada (HTTPS)**.
- **Nenhuma porta de entrada** foi aberta no servidor: é sempre o agente que chama a CICA, nunca o contrário.
- A senha do usuário do Domínio e a identidade do agente ficam **protegidas pelo próprio Windows** no servidor
  e não são enviadas à CICA.

## O que ele não faz

- Não grava, não altera e não apaga dados do Domínio.
- Não reinicia o servidor nem o Domínio.
- Não instala outros programas.

## Como parar ou remover

- **Parar:** em *Serviços* do Windows, parar o serviço **CICA Agent** (`CicaAgent`). A CICA deixa de receber
  dados; nada no Domínio é afetado.
- **Remover:** pelo Painel de Controle do Windows (*Programas e Recursos*), como qualquer programa instalado:
  o item aparece como **CICA Agent**, do fabricante Mewstack.

## Atualizações

A versão instalada busca qualquer mês a partir de setembro de 2026; os meses seguintes não exigem atualização.
A atualização de 30/11 acrescentou a leitura do extrato importado e da posição de contas a receber e a pagar;
ela preservou a configuração e não exigiu refazer a conexão. Quando outra atualização for necessária,
combinaremos o melhor momento com vocês antes de aplicá-la.
