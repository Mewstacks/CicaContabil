<!-- D490-2026-12-10 -->
## 10/12/2026 — D-490: o que já está no Razão sai de “Para você decidir” (PC-33)

- [x] D-490 registrada (responsável: “se o lançamento já está no Razão, não precisa ser validado pela cliente de novo”).
- [x] Grupo “Já no Razão” no passo 3, contado entre os explicados; testes das telas afetadas (V-561).
- [x] Enviado à `main` e publicado na v208 a pedido do responsável; saúde 200 (V-561).
- [ ] Contagem da SURIA de outubro conferida em produção.

<!-- D489-2026-12-10 -->
## 10/12/2026 — D-489: decidir “Para você decidir” na linha e uma aprovação só no DE-PARA (PC-33)

- [x] D-489 registrada (pedido do responsável: “a tela não tem nada” e “não está claro como aprova”; “Sim, faça aqui”).
- [x] Passo 3: coluna “O que fazer” com “Aprovar regra” (regra em rascunho que resolve a linha), “Já lançado no Razão”
  e “Abrir movimento” (ficha com volta ao resultado) (V-560).
- [x] DE-PARA da conta: “Aprovar tudo o que está a aprovar (N)” com N igual ao resumo, inclusive a regra geral de PIX;
  “A aprovar”/“Aprovar”/“Reativar” em todas as seções; explicação em “Sem linha ainda” (V-560).
- [x] Testes, regressão e conferência das telas num servidor de teste local (V-560); enviado à `main` a pedido do
  responsável (“pode mandar para a main e produção já”).
- [x] Publicado na v207; saúde 200 (V-560). Telas não conferidas em produção, a pedido do responsável.
- [ ] Uso pela contadora no mês de outubro da SURIA.

<!-- D488-2026-12-10 -->
## 10/12/2026 — D-488: margens alinhadas e menos legendas nas telas em produção (PC-33)

- [x] D-488 registrada; 20 telas percorridas em produção (1366 e 390 px); margens, filtros, cabeçalhos e espaçamentos
  corrigidos; empresa sem extrato numa linha; legendas que repetiam títulos e botões retiradas (V-559).
- [x] Testes das telas afetadas e regressão completa aprovados (V-559); enviado à `main`.
- [x] Publicado na v206; saúde 200; telas conferidas em produção (V-559).
- [ ] Retorno da cliente sobre as telas.

<!-- D487-2026-12-10 -->
## 10/12/2026 — D-487: a IA monta o DE-PARA completo e a contadora aprova (PC-33)

- [x] D-487 registrada com as respostas do responsável (plano inteiro, aprovação da contadora, teto mantido, dados).
- [x] Tabela completa, IA no plano inteiro, aprovação em bloco ou por linha, tela “DE-PARA da conta”; testes (V-558).
- [x] Publicação (v203–v205), montagem na SURIA (2 linhas novas, 4 sem linha por divergência no Razão) e tela em
  1366/375 px (V-558).
- [ ] Aprovação das linhas pela contadora.
- [ ] Chave nova da IA antes de 13/12/2026 (responsável).

<!-- D486-2026-12-10 -->
## 10/12/2026 — D-486: regra geral em rascunho não derruba as regras por favorecido (PC-33)

- [x] D-486 registrada; regra geral só substitui quando ativa; regra retirada pela rotina volta; testes (V-557).
- [x] Publicação na v202 (`6f941e51`), saúde 200 (V-557).
- [x] Conta da SURIA reprocessada; regras por favorecido ativas; outubro com 13 sinalizados (antes 30) (V-557).

<!-- D485-2026-12-10 -->
## 10/12/2026 — D-485: painel de regras DE-PARA com a origem e sem as trocadas (PC-33)

- [x] D-485 registrada; origem em cada regra, sugestões dos arquivos no painel, desativadas trocadas escondidas;
  testes (V-556).
- [x] Publicação na v200 (`42191dca`), saúde 200 (V-556).
- [x] Conferência na tela da SURIA; correção das repetidas na v201 (`e6c13654`), 22 regras sem repetição (V-556).
- [x] Regras de PIX por favorecido desativadas enquanto a regra geral está em rascunho: D-486 (V-557).

<!-- D484-2026-12-10 -->
## 10/12/2026 — D-484: SURIA de volta ao ciclo do extrato do Domínio, desde novembro (PC-33)

- [x] D-484 registrada antes da ligação; conta ligada desde 2026-11; novembro importado e conferido (V-555).
- [ ] Setembro só entra se o extrato for importado como arquivo (D-484 item 3).

<!-- D483-2026-12-10 -->
## 10/12/2026 — D-483: o DE-PARA aprende também com os outros arquivos do mês (R-01, R-12, R-13, R-19, PC-33)

- [x] Medição local com setembro e outubro da SURIA: arquivos e Razão iguais em 154 de 154; setembro de 127 para 135
  certos, sem erro; 0 avisos falsos (V-554).
- [x] D-483 registrada; regra pelo favorecido com 1 exemplo quando os arquivos confirmam; aviso no passo 3 quando a
  regra ativa lança em outra conta; testes (V-554).
- [x] Publicação na v199 (`0f9e97f1`, com as D-481 e D-482), saúde 200 (V-554).
- [ ] Medir novembro quando for lido com os arquivos (risco da TED e da parcela de empréstimo, V-554).

<!-- D482-2026-12-10 -->
## 10/12/2026 — D-482: passo 3 sem o “Relatório do processamento” (PC-33)

- [x] D-482 registrada (revoga a D-479); link, página, CSV, rota, modelo e estilo retirados; testes (V-553).
- [x] Publicada; as três máquinas na v198 (com D-481 e D-483), rota do relatório 404 (V-553).

<!-- D481-2026-12-10 -->
## 10/12/2026 — D-481: regras do Razão com palavra cortada e regra geral com exceções (R-19, PC-33)

- [x] Medição fora da amostra com 09, 10 e 11/2026 do Domínio (V-552).
- [x] D-481 registrada; última palavra pelo começo; regra geral com exceções em rascunho; testes (V-552).
- [x] Publicação na v198, junto da D-482 e da D-483, conferida nas três máquinas (V-552).
- [x] Novembro da SURIA trazido pelo ciclo do Domínio (D-484, V-555).

<!-- D480-2026-12-09 -->
## 09/12/2026 — D-480: o passo 3 conta as regras DE-PARA ativas (R-19, PC-33)

- [x] Medição: outubro 90 de 104 sinalizados com regra certa; fora da amostra, novembro 77,9% e setembro 74,8% pela
  regra, sem erro (V-551).
- [x] D-480 registrada; passo 3, linha do tempo, relatório e CSV com “Pela regra DE-PARA”; testes (V-551).
- [x] Publicação (v194) e conferência com a SURIA de outubro: 152 de 166 explicados (V-551).

<!-- D479-2026-12-09 -->
## 09/12/2026 — D-479: relatório do processamento do passo 3 (R-16, PC-33)

- [x] D-479 registrada; página de impressão, CSV, link no passo 3 e testes (V-550).
- [x] Publicação (v192, correção de layout v193) e conferência com a SURIA de outubro (computador e celular), V-550.

<!-- D478-2026-12-09 -->
## 09/12/2026 — D-478: botão das fontes do Domínio fora de “Enviar os arquivos de novo” (PC-33)

- [x] D-478 registrada; template, CSS e teste (V-549).
- [x] Publicado na v191; tela da SURIA conferida em 1280 px e 375 px (V-549).

<!-- D477-2026-12-09 -->
## 09/12/2026 — D-477: a lista do passo 3 se atualiza quando as baixas do mês chegam (PC-33)

- [x] D-477 registrada antes do código (a SURIA seguia com 14 itens para a contadora).
- [x] Lista guardada conferida de novo ao abrir o passo 3; botão também quando faltam só as baixas (V-548).
- [x] Publicado na v190; ensaio com a lista guardada e as baixas reais: 14 → 2 (V-548).
- [x] Prova pela fila em produção: SURIA outubro 14 → 2 depois do pedido pela tela (V-548).

<!-- D476-2026-12-09 -->
## 09/12/2026 — D-476: baixas do mês lidas do Domínio tiram da lista a NF emitida no mês já baixada (PC-33)

- [x] D-476 registrada antes do código, por escolha do responsável (“Nova consulta no agente”).
- [x] Contrato próprio `contracts/settlements/` (baixas de receber e pagar do mês com número e parte da nota); o
  contrato das fontes da D-432 não mudou.
- [x] Servidor: fila `api/agent/v2/sources/*` atende 1.0.14 (sem as baixas) e 1.0.15 (com as baixas); pedido da posição
  pede também as baixas; regra no passo 3 (V-547).
- [x] Agente 1.0.15: lê o novo contrato; versão, instalador e CI trocados como na 1.0.14 (V-547).
- [x] CI 48351462880 aprovado; `main` 45c63f28; deploy v188 e release `agent-v1.0.15` verificados (V-547).
- [x] Agente 1.0.15 instalado no SVAPL02 pelo SSH, a pedido do responsável (V-547).
- [x] Aviso de versão 1.0.15 (v189, pelo responsável) e consulta provada no Domínio real: as 12 NFs têm baixa (V-547).
- [ ] Percurso pela fila com dados reais: alguém da CONTAD clica em “Buscar posição de títulos do Domínio”.

<!-- D475-2026-12-09 -->
## 09/12/2026 — D-475: passo 3 sem a frase do último envio (PC-33)

- [x] D-475 registrada antes do código; muda só a tela da D-462.
- [x] Frase “Último envio em … por …” removida do passo 3; teste ajustado; 18 aprovados (V-546).
- [ ] Publicação.

<!-- D474-2026-12-09 -->
## 09/12/2026 — D-474: buscar o Razão e acompanhar no passo 2 do resultado (PC-33)

- [x] D-474 registrada antes do código; muda só a tela da D-386/D-406 no uso direto.
- [x] Importar o OFX abre o resultado do extrato no passo 2; “Buscar/Atualizar Razão” pede ali e volta ali; a barra de
  andamento fica no passo 2 e a página se recarrega quando o Razão chega; enquanto o extrato é lido, a mesma página
  mostra “Lendo o extrato” (V-545).
- [x] Testes novos (`tests/test_ledger_inline_result.py`) e tela conferida num servidor local com dados sintéticos (V-545).
- [x] Publicado na v187 (`40b93c6d`), saúde 200 e JS novo conferido (V-545).

<!-- D473-2026-12-09 -->
## 09/12/2026 — D-473: extrato em qualquer formato, com a conta cadastrada na linha do tempo (PC-33)

- [x] D-473 registrada antes do código; amplia a D-385 e a D-393 sem mudar a D-303 nem a D-456.
- [x] Importar extrato em três passos; ficha da conta nova dentro do passo 2; PDF do Sicredi, CSV e XLSX cadastram a
  conta; meses do arquivo liberados no vínculo (V-544).
- [x] Testes novos (`tests/test_upload_any_format.py`), textos dos testes antigos ajustados, tela conferida num
  servidor local com dados sintéticos (V-544).
- [x] Publicado na v186 (`b3919c40`), saúde 200 e arquivos novos conferidos (V-544).
- [ ] Primeiro uso pela cliente com o PDF de outubro.

<!-- D472-2026-12-09 -->
## 09/12/2026 — D-472: SURIA apagada em produção para testar do zero (PC-33)

- [x] D-472 registrada; inventário e ensaio revertido (1.701 registros) mostrados antes da confirmação (V-543).
- [x] Exclusão aplicada, cópia privada baixada e conferida, recontagem zerada (V-543).
- [x] Arquivos enviados pela cliente reunidos em Downloads, por mês, com LEIA-ME (V-543).
- [ ] Teste do zero pelo responsável, com os arquivos de outubro.

<!-- D471b-2026-12-09 -->
## 09/12/2026 — D-471: teste em produção com arquivos reais e três correções (PC-33)

- [x] Outubro/2026 da SURIA (extrato, Razão, francesinha, posições, caixa, aplicação, empréstimo e cartão) rodado em
  produção numa máquina temporária, dentro de uma transação desfeita; contagens do banco iguais antes e depois (V-542).
- [x] Correções: outra conta do mês fica para a contadora; movimentos iguais no mesmo dia um a um; contagem do “já no
  Domínio” e nome das contas pelo plano do Domínio (D-471 item 8). Testes novos e regressão (V-542).
- [x] Publicado na v185; teste de outubro repetido contra a v185 com o mesmo resultado (V-542).
- [ ] Primeira leitura feita pela cliente na tela, com um mês real.

<!-- D471-2026-12-08 -->
## 08/12/2026 — D-471: “O que falta no Domínio” no passo 3, com lançamento no arquivo (PC-33)

- [x] D-471 registrada antes do código; substitui a D-452 e o “só mostrar” da D-462 neste ponto, sem data de corte.
- [x] `month_missing.py`: lista com o motor da fase C e as travas; lançar (tudo ou nada, travas refeitas) e desfazer.
- [x] Passo 3: tabela, “Fica para a contadora”, botão e Desfazer; Situação do mês e passo 4 contam os lançamentos.
- [x] Manual `docs/pt-BR/contad-uso-direto.md` atualizado; testes novos e regressão (V-541).
- [x] Publicado na v184 (09/12/2026); release completa e saúde 200 (V-541).
- [ ] Conferir com arquivos reais da cliente: a lista só aparece quando ela ler os arquivos de um mês no passo 3.

<!-- D470-2026-12-08 -->
## 08/12/2026 — D-470: extrato de antes de setembro de 2026 sem “Buscar Razão” e sem o passo 3 (PC-33)

- [x] D-470 registrada; atalho do Razão oculto, passo 3 “Não se aplica” na linha do tempo e na lista de extratos (V-540).
- [x] Teste da D-469 ampliado; regressão de uso direto, passo 3, conciliação, ciclos, textos e isolamento aprovada (V-540).
- [x] Publicado na v183; página e lista conferidas em produção (V-540).

<!-- D469-2026-12-08 -->
## 08/12/2026 — D-469: extrato de antes de setembro de 2026 não fica “aguardando o Razão” (PC-33)

- [x] D-469 registrada; estado “Antes de setembro de 2026 · sem Razão” no movimento e “Extrato de antes de setembro
  de 2026” na situação do mês, com Importar extrato (V-539).
- [x] Teste novo com OFX de novembro/2025; regressão de conciliação, uso direto, Domínio, fontes múltiplas, DE-PARA,
  textos e isolamento aprovada (V-539).
- [x] Publicado na v182; página real da Caixa da SURIA conferida em produção (V-539).
- [ ] O OFX de novembro/2025 da Caixa Econômica da SURIA continua importado; trocar pelo período certo é da cliente.

<!-- D468-2026-12-08 -->
## 08/12/2026 — D-468: botão da fase C diz que gera o arquivo do Domínio (PC-33)

- [x] D-468 registrada; textos da fase C no Fechamento do mês trocados de “lançar na empresa real” para “arquivo do
  mês para o Domínio”; nenhuma regra muda (V-538).
- [x] Testes do fechamento, fontes múltiplas, passo 3, fontes do Domínio, telas do uso direto, regra de textos e
  matriz de isolamento aprovados (V-538).
- [x] Publicado na v181; saúde 200 (V-538).
- [ ] Tela da fase C só aparece com data de corte; não conferida em produção (nenhuma empresa tem data de corte).

<!-- D467-2026-12-08 -->
## 08/12/2026 — D-467: caixa do cliente em qualquer formato e abas descobertas sozinhas (PC-33)

- [x] D-467 registrada; caixa `.xlsx`/`.xls` com formato reconhecido pela IA (só o mapa das colunas), aba do banco
  descoberta pelo extrato, campos de abas retirados do passo 3 e do fechamento (V-537).
- [x] Publicado na v180; saúde 200; leitura com a IA real conferida em produção com planilha fictícia (V-537).
- [ ] Tela publicada e planilha real de cliente não conferidas.

<!-- D466-2026-12-08 -->
## 08/12/2026 — D-466: margens e espaçamentos das telas em produção (PC-33)

- [x] D-466 registrada; telas percorridas em produção; passo 2 com recuo, “Situação do mês” na largura do cartão,
  espaço entre DE-PARA e movimentos, filtros e campos alinhados (V-536).
- [x] Publicado na v179; saúde 200 e CSS publicado conferido (V-536).

<!-- D465-2026-12-08 -->
## 08/12/2026 — D-465: página da empresa como linha do tempo do mês (PC-33)

- [x] D-465 registrada; faixa dos quatro passos retirada; página do resultado em linha do tempo vertical, cada passo
  com o seu conteúdo (V-535).
- [x] Publicado na v178 (V-535).

<!-- D463-2026-12-08 -->
## 08/12/2026 — D-463: tela da conciliação mais simples e passo 3 como parte do processo (PC-33)

- [x] D-463 registrada; “Como funciona” retirado da visão geral; coluna “Outros arquivos do mês” nos extratos;
  mês só aparece concluído depois dos outros arquivos (envio nunca travado); passo 3 sem “opcional”; um só campo,
  sem “Anexar um por um” nem campo separado de escaneados (V-533).
- [x] Publicado na v176 (V-533).
- [x] Sugestões DE-PARA a partir dos outros arquivos, com Ativar/Descartar no passo 3 (D-464, V-534).
- [x] IA nas páginas escaneadas que o OCR não ler, no teto da D-395 (D-464, V-534).
- [x] Publicado na v177 (V-534).
- [ ] Primeira leitura real pela IA com escaneado da cliente; renovar a chave antes de 13/12.

<!-- D462-2026-12-07 -->
## 07/12/2026 — D-462: outros arquivos do mês como passo 3 do resultado da empresa (PC-33)

- [x] D-462 registrada; linha do tempo com quatro passos; envio de todos os arquivos na própria página do resultado,
  com o extrato e a competência da página; resumo do último envio guardado (tabela nova); só mostrar (D-452).
- [x] Publicado na v175 (V-532).
- [ ] Primeiro uso real com a SURIA (dados apagados pela D-457; volta a partir de 16/12).

<!-- D461-2026-12-07 -->
## 07/12/2026 — D-461: Fechamento do mês sem “simulação” no nome (PC-33)

- [x] D-461 registrada; título, menu e botões renomeados (“Conferir o mês”); comportamento igual, nada lançado sem
  data de corte (D-452). Publicado na v174 (V-531).

<!-- D460-2026-12-07 -->
## 07/12/2026 — D-459 e D-460: campos recolhidos e Razão completo no fechamento do mês (PC-33)

- [x] D-459: campos de cada arquivo em “Anexar um por um”; publicado na v172 (V-529).
- [x] D-460: Razão completo aceito, lida só a conta do banco; 166 de 166 movimentos achados no Razão real de outubro;
  publicado na v173 (V-530).
- [ ] Primeiro uso real do fechamento pela cliente.

<!-- D458-2026-12-07 -->
## 07/12/2026 — D-458: todos os arquivos do fechamento do mês de uma vez (PC-33)

- [x] D-458 registrada; reconhecimento pelo conteúdo, lista para conferir e trocar; escaneados seguem só no navegador.
- [x] 16 testes novos, suíte com 6.422 aprovados, CI aprovada; publicado na v171 (V-528).
- [x] Os 13 arquivos de outubro da SURIA reconhecidos certo no navegador, em servidor local (V-528).
- [x] Guia da cliente com o passo a passo do Fechamento do mês.
- [ ] Primeiro uso real pela cliente.

<!-- D457-2026-12-07 -->
## 07/12/2026 — D-457: SURIA apagada de novo em produção (PC-33)

- [x] D-457 registrada; escopo confirmado pelo responsável (“Tudo da conciliação”, “Pode voltar sozinha”).
- [x] Ensaio revertido, 3.541 registros apagados, recontagem 0 contas e 0 movimentos; cópia privada em Downloads (V-527).
- [ ] Arquivos brutos no armazenamento de objetos: não conferidos.
- [ ] Novo vínculo pela descoberta (D-453) a partir de 16/12: a conferir.

<!-- D456-2026-12-06 -->
## 06/12/2026 — D-456: extrato enviado à mão com o Razão relido sozinho (PC-33)

- [x] D-456 registrada; ciclo do Razão para contas com OFX ou PDF enviado pela tela; PDF sem leitura validada não lança; aviso no envio (V-526).
- [x] 7 testes novos, regressão de 1.425 aprovados, CI da `main` aprovada; publicado na v170 (V-526).
- [x] Guia da cliente (`docs/pt-BR/contad-uso-direto.md`) com o envio manual por OFX ou PDF.
- [ ] Primeira passagem real: depende de a cliente enviar extrato de uma empresa fora do ciclo do Domínio.

<!-- D455-2026-12-04 -->
## 04/12/2026 — D-455: textos da conciliação para a cliente (PC-33)

- [x] D-455 registrada; textos, nomes do extrato, notas sem código e autoria “CICA (automático)”; publicado na v169 (V-525).
- [x] Conferido no navegador do app: início, resultado, movimento e histórico (V-525).
- [x] Cabeçalho medido em 320 e 375 px sem sobreposição; sem mudança de CSS (V-525).

<!-- D454-2026-12-04 -->
## 04/12/2026 — Telas conferidas; D-454: lançamentos em dobro retirados (PC-33)

- [x] Telas da conciliação lidas na sessão do responsável, sem gravar nada (V-524).
- [x] D-454 registrada; cobertura por soma do mesmo dia; publicado na v168; 2 lançamentos em dobro retirados (V-524).
- [x] Textos das telas corrigidos pela D-455 (V-525).

<!-- GUIA-2026-12-04 -->
## 04/12/2026 — Guia de uso da CONTAD atualizado (PC-33)

- [x] Leitura em produção: o escritório da CONTAD tem um único usuário (o responsável); nenhum acesso da CONTAD nos últimos 30 dias; contrato e módulo de conciliação ativos.
- [x] `docs/pt-BR/contad-uso-direto.md` reescrito para o funcionamento de 04/12: extrato e Razão buscados no Domínio (D-447/D-448), conferência por grupo (D-451), releitura do Razão, empresas novas (D-453), recusa de OFX de mês coberto pelo Domínio (D-450). Rótulos de tela conferidos no código; ligação manual só na mesma data (`compatible_record`).
- [ ] Responsável: convidar as pessoas da CONTAD pela tela Equipe e enviar o guia (D-452 não proíbe dar acesso; envio é do responsável).
- [ ] Conferir as telas com os dados reais na sessão do responsável.

<!-- D453-2026-12-04 -->
## 04/12/2026 — D-453: empresas novas entram sozinhas no ciclo (PC-33)

- [x] D-453 registrada; descoberta mensal (a partir do dia 16, 20 por passagem) publicada na v167 (V-523).
- [x] Passagem manual de outubro com 3 empresas: 3 coletas recebidas, sem extrato, nada vinculado (V-523).
- [ ] Primeira passagem agendada em 16/12/2026 (novembro): conferir pedidos e vínculos.

<!-- V522-2026-12-04 -->
## 04/12/2026 — Tipo 5 no uso direto: sem efeito (PC-33)

- [x] Medido em produção: nenhuma fotografia de títulos nem alocação no uso direto; tipo 5 não muda nenhum número (V-522).
- [x] Passo 2 da §29 suspenso; nenhum código alterado.
- [ ] Responsável: nova chave da API do Claude antes de 13/12/2026 (DE-PARA com IA).

<!-- D452-2026-12-04 -->
## 04/12/2026 — D-452: concluir sem a CONTAD (PC-33)

- [x] D-452 registrada: sem pedidos à CONTAD, fases B e C desligadas sem prazo, aceite pela comparação com o Razão.
- [x] Plano da reunião com a §29 (caminho sem a CONTAD e próximos passos).
- [ ] Novembro medido por conta quando o extrato estiver no Domínio.

<!-- D451-2026-12-04 -->
## 04/12/2026 — D-451: conferência por grupo do mesmo dia (PC-33)

- [x] Investigação dos 170 em aberto de outubro: nenhum vínculo errado; 293/3 sem as saídas de outubro no Razão; 431 e outras com desdobramento diferente (V-521).
- [x] D-451 registrada; conferência por grupo e releitura do Razão enquanto houver aberto; publicado na v166 (V-521).
- [x] Outubro reconferido em máquina temporária: 78 por grupo; em aberto de 170 para 92 (V-521).
- [ ] 293/3: conferir quando a contadora lançar as saídas de outubro (o ciclo relê até 31/12).
- [ ] Revisão humana dos 34 restantes (sobretudo 431/6 e 410/3).

<!-- D450-2026-12-04 -->
## 04/12/2026 — D-450: SURIA no ciclo do extrato do Domínio (PC-33)

- [x] D-450 registrada; conta por OFX ligada ao extrato do Domínio desde uma competência, com trava contra OFX do banco depois dela; publicado na v165 (V-520).
- [x] SURIA ligada desde 2026-10; outubro importado no uso direto: 166 itens, 166 conferidos com o Razão, nenhum lançamento (V-520).
- [ ] Novembro da SURIA: depende de a CONTAD importar o extrato no Domínio; o ciclo importa sozinho.
- [ ] Conferir a tela do uso direto da SURIA na sessão do responsável.

<!-- D449-2026-12-04 -->
## 04/12/2026 — D-449: worker com 1 GB e SURIA fora do ciclo (PC-33)

- [x] Leitura da produção: SURIA vinculada pelo OFX, fora do ciclo; uso direto dela só com setembro (V-519).
- [x] D-449 registrada; worker de 512 MB para 1 GB no `fly.toml` e na produção; 56 MB → cerca de 585 MB disponíveis (V-519).
- [x] SURIA no ciclo pela D-450, desde outubro (V-520).
- [x] Pico medido numa importação real (outubro da SURIA, 166 itens): 507 MB ainda disponíveis (V-520).

<!-- D448-2026-12-03 -->
## 03/12/2026 — D-448: ciclo mensal automático do extrato do Domínio (PC-33)

- [x] D-448 registrada; ciclo a cada 2 h no expediente; só itens novos; publicado na v164 (V-518).
- [x] Primeira passagem: novembro vinculado nas 11 contas, extrato e Razão pedidos, outubro sem novidade (V-518).
- [ ] Novembro com itens: depende de a CONTAD importar o extrato no Domínio; o ciclo importa sozinho quando houver.
- [ ] Conferir a memória do worker na primeira passagem com importação real (worker já com 1 GB pela D-449).

<!-- D447-2026-12-03 -->
## 03/12/2026 — D-447: extrato do Domínio no uso direto (PC-33)

- [x] D-447 registrada e publicada na v163; CI de v161 a v163 aprovadas.
- [x] 11 contas de 8 empresas importadas: 1.393 linhas, 1.223 conferidas com o Razão, 82 regras ativadas, 4 lançamentos aprovados (V-517).
- [x] Incidente: a primeira rodada esgotou a memória do worker de 512 MB por cerca de 1h50; worker reiniciado e importação refeita em máquina temporária de 2 GB, já destruída (V-517).
- [ ] Revisão humana dos itens em aberto: 92 depois da D-451 (V-521).
- [x] Importar sozinho a cada coleta nova de extrato (D-448, v164).

<!-- D446-2026-12-03 -->
## 03/12/2026 — D-446: carteira ampliada só com o Domínio (PC-33)

- [x] D-446: nada mais é pedido à CONTAD; fontes só do Domínio (agente e SSH).
- [x] Inventário: 13 empresas com extrato importado em 2026; 9 com outubro (V-515).
- [x] 12 contas vinculadas em 9 empresas, coletas e Razão de outubro recebidos, padrões de 13 meses lidos (V-516).
- [x] Outubro simulado: automático perto de zero sem caixa e francesinha; banco × Razão quase todo igual (V-516).
- [x] Ligar o extrato do Domínio ao uso direto (D-447, v163).

<!-- D445-2026-12-03 -->
## 03/12/2026 — D-445: decisões delegadas e fase C pronta, desligada (PC-33)

- [x] D-445 registrada: mensagem final (envio do responsável), estimativa em horas, data de corte proposta (dezembro/2026, depois de novembro aprovado), guarda das fontes por 5 anos, retenção por alíquota, Pronampe pelo histórico, troca do token do túnel (login do responsável).
- [x] Retenção 4,65% na baixa e IRRF na entrada; parcela do empréstimo inteira na conta do contrato (V-512).
- [x] Estimativa em horas (`estimativa-contad-2026-12-03.md`) e mensagem final à CONTAD com data de corte e guarda.
- [x] Tela: arquivo para a empresa de teste e “Buscar de novo” (V-513).
- [x] Fase C: guarda das fontes, carteira própria, lançamento real com as travas, desfazer e limpeza; desligada até a data de corte (V-514).
- [ ] Enviar a mensagem à CONTAD (responsável).
- [ ] Trocar o token do túnel no painel Cloudflare (responsável) e reinstalar no SVAPL02 (executor, pelo SSH).
- [ ] Novembro em paralelo na empresa de teste; aceite (Q-60).
- [ ] Data de corte combinada com a CONTAD → secret `CICA_MONTH_CLOSE_CUTOVER`.

<!-- V509-2026-12-03 -->
## 03/12/2026 — V-509: coletas do agente lidas em produção e usadas no comando (PC-33)

- [x] Coletas da SURIA listadas e exportadas (só outubro existe), com hash e contrato conferidos (V-509).
- [x] `simular_multifontes --fontes-dominio`: outubro igual ao caminho PDF/xls; nome abreviado aceita forma societária diferente.
- [x] Retenção da D-440 vista com dado real: 49,75 retidos na nota; a contadora creditou 37,62 (4,65%) na baixa.
- [x] Fontes de novembro pedidas ao agente (V-510): posição de 01/12 recebida; extrato de 11/2026 vazio, porque a CONTAD ainda não o importou no Domínio.
- [x] D-444: extrato vazio não é reaproveitado; `refresh` busca de novo o que já chegou (V-511). Falta publicar.
- [x] Botão “Buscar de novo” e arquivo da empresa de teste na tela do Fechamento do mês (V-513).
- [ ] Pedir de novo o extrato de novembro depois que a CONTAD importar.
- [ ] Decidir se a retenção da prévia se divide por alíquota (decisão própria).

<!-- LANCAMENTO-REAL-ANALISE-2026-12-03 -->
## 03/12/2026 — Lançamento real: opções para decisão (PC-33, passo 6)

- [x] Análise com opções A (só prévia), B (paralelo com `.txt` em empresa de teste) e C (sistema primeiro, com data de corte), medidas com outubro: 153 de 166 lançamentos do banco e 154 de 166 baixas sairiam sozinhos (`analise-lancamento-real-2026-12-03.md`).
- [x] Escolha do responsável: B agora, C depois (D-443).
- [x] Fase B: `simular_multifontes --empresa-teste --conta-banco` gera o lote 19 do mês para uma empresa de teste; outubro: banco 158 de 165 pares iguais ao Razão, baixas 129 de 138 na mesma conta (V-508).
- [x] Mensagem à CONTAD revista: novembro em paralelo e pedido da empresa de teste (Q-62).
- [x] Publicado: `eba2b7ef` na `main`, v158, CI aprovada (V-508).
- [ ] Enviar a mensagem (responsável); CONTAD cria a empresa de teste e importa; comparar os dois Razões.
- [ ] Fase C (sistema primeiro, com data de corte): decisão própria quando for a hora.

<!-- V506-2026-12-03 -->
## 03/12/2026 — V-506: outubro da SURIA com o plano de contas completo (PC-33)

- [x] Simulação de outubro com todas as fontes e o plano completo da empresa 212 (4.134 contas da D-373): 184 movimentos, 69,6% automático, 96,2% identificados — igual à V-501; 234 de 260 partes com conta sugerida (V-506).
- [x] Conferência com o Razão de outubro: 129 de 135 baixas com partida de mesmo valor na mesma conta da contadora; lado do banco 155 de 166 iguais (V-506, contagem corrigida na V-507).
- [x] D-442: contas usadas nos 13 meses desempatam nomes iguais, nome abreviado, saque → CAIXA, Receita Federal → guia da folha, recebimento sem cliente → adiantamento (V-507).
- [x] Outubro de novo: 140 baixas na mesma conta da contadora (eram 129), 6 sem conta (eram 23), banco 158 de 166 (eram 155), nenhuma conta errada nova (V-507).
- [ ] Os 6 sem conta: só o código ou o CNPJ do fornecedor resolveria.
- [x] D-442 publicada: `77e39ff7` na `main`, v157, CI aprovada (V-507).

<!-- D441-V504-2026-12-02 -->
## 02/12/2026 — D-441/V-504: acesso SSH do CICA ao SVAPL02 (PC-33)

- [x] Escolhas do responsável registradas antes de executar (D-441): Cloudflare Tunnel em modo rede privada com WARP (DNS na HostGator), usuário administrador, credencial do Domínio salva uma vez por ele, autorização da CONTAD informada pelo responsável.
- [x] Chave Ed25519 dedicada no Mac (`~/.ssh/cica_svapl02`, `SHA256:hJWGhvhnIfz2mD2baHvCek/yDNjB63aq/Y8KYZRVCO8`).
- [x] Scripts `agent-windows/acesso-remoto/` (instalação, credencial DPAPI de máquina, módulo de conexão) e guia `docs/pt-BR/contad-acesso-ssh.md`; pacote em `~/Downloads/CICA-CONTAD-SSH-2026-12-02/` com `SHA256SUMS.txt`.
- [x] CI passa a conferir a sintaxe dos scripts de `acesso-remoto` (parse, sem executar).
- [x] Partes A (Cloudflare), B (SVAPL02) e C (WARP no Mac). O painel foi feito pelo Chrome, a pedido do responsável.
- [x] `~/.ssh/config` e `known_hosts_cica` configurados. `ssh svapl02` funciona, e a conexão ao Domínio abre pela sessão SSH (V-504).
- [x] `AllowUsers` corrigido com o nome de domínio (`contad\cica-ssh`), porque o SVAPL02 é controlador de domínio. O responsável decidiu manter o usuário como administrador (D-441, item 8).
- [ ] Troca do token do túnel pelo responsável, porque o token apareceu no chat.
- [x] Script de padrões (D-438) sem prompt: código por parâmetro e credencial guardada (V-505).
- [ ] Demais scripts `inspect-contad-*` sem prompt, quando forem usados.

<!-- V500-2026-12-01 -->
## 01/12/2026 — V-500: outubro da SURIA comparado com o Razão da CONTAD (PC-33)

- [x] Razão de outubro (80 páginas, todas as contas) e francesinha recebidos da cliente; Razão lido com totais de todas as contas conferidos.
- [x] Outubro completo simulado (184 movimentos; 47,3%; 96,2%) e comparado: 166/166 movimentos do banco no Razão; 112 de 114 baixas iguais à contadora (V-500).
- [x] D-439: títulos emitidos no próprio mês baixados pela nota citada; outubro 47,3% → 69,6% automático; 17/17 recebimentos e 23/29 pagamentos do mês com partida igual no Razão (V-501).
- [x] Commit `eb25b26a` na `main` e publicação na v153 (V-502).
- [x] D-440: retenção na nota paga separada na prévia quando o agente traz o bruto (V-503).
- [x] D-440 publicada: `59de7655` na `main`, v154 (V-503).
- [x] Contas sugeridas com o plano real (V-506): plano completo da empresa 212; 129 de 135 baixas com partida de mesmo valor na mesma conta da contadora.
- [ ] Retenção conferida com a captura real do agente (leitura em produção depende de permissão do responsável).

<!-- D437-D438-V499-2026-12-01 -->
## 01/12/2026 — D-437/D-438/V-499: menos perguntas e padrões do Domínio (PC-33)

- [x] D-437: o sistema decide pelo histórico; mensagem à CONTAD reduzida a 3 perguntas.
- [x] D-438: script de padrões de 13 meses e teste sintético preparados (V-499).
- [x] CI Windows aprovado (46656217562); pacote em `~/Downloads/CICA-CONTAD-Padroes-2026-12-01/`.
- [x] Execução no SVAPL02, pelo SSH, autorizada pelo responsável, e análise do `padroes.json`: regras de folha, pró-labore, cartão, guia da folha e ICMS ajustadas com teste (V-505).
- [x] Publicado na v156 (`1523dcf8`), mantendo a v155 do Germano, que já estava na `main` (V-505).
- [ ] Nome da baixa tipo 5 (Q-67): não achado nas tabelas do Domínio.

<!-- PC33-MSG-2026-12-01 -->
## 01/12/2026 — Mensagem à CONTAD: versão final para envio (PC-33)

- [x] Mensagem reescrita para colar no e-mail: sem IDs internos (mapa no cabeçalho), com os escaneados lidos na tela (V-497) e o pedido do Razão ajustado ao que já foi pedido em 30/11.
- [ ] Envio pelo responsável, com a explicação do agente em anexo e a estimativa (R-25).

<!-- V498-2026-12-01 -->
## 01/12/2026 — V-498: teste da demonstração dependente da data

- [x] `test_new_month_adds_only_missing_competences` passou a usar datas relativas ao mês da semeadura; passa nos 12 meses (V-498).

<!-- D435-V496-2026-12-01 -->
## 01/12/2026 — D-435/V-496: PDFium no navegador para os escaneados (PC-33)

- [x] Decisão D-435 (teste local) registrada antes do teste.
- [x] `@embedpdf/pdfium` 2.15.1 baixado com integridade conferida; roda num worker sem mudar a CSP.
- [x] Outubro inteiro: 46 de 47 documentos ligados e os mesmos 184 movimentos do comando (V-496).
- [x] D-436: troca autorizada e feita; prova da tela com outubro: 46 de 47, 184 movimentos, 74 s (V-497).
- [x] Publicado: `a63cc7cf`, v152; estáticos e workers conferidos em produção (V-497).

<!-- D434-V495-2026-11-30 -->
## 30/11/2026 — D-434/V-495: escaneados lidos no navegador (PC-33)

- [x] Escolha do responsável (opção D) e decisão D-434 registradas antes do código.
- [x] Bibliotecas servidas pelo CICA (`tesseract.js` 7.0.0, núcleo 7.0.0, `pdfjs-dist` 4.10.38, modelo `por`), integridade conferida.
- [x] Servidor reaproveita a interpretação do comando; campo oculto com o TSV; endereço de releitura só com números de página.
- [x] Testes (7 novos; 132 no multifontes) e prova no navegador com PDF sintético = OCR nativo; leitura parada em aba oculta corrigida (V-495).
- [x] Scans reais baixados (autorizado) e prova feita: movimentos idênticos ao comando; 43 de 47 documentos ligados (meta 46–47 não atingida; causa: conversão do pdf.js).
- [ ] Decisão sobre a conversão (PDFium no navegador ou meta revista) e publicação autorizada.

<!-- PC33-V493-2026-11-30 -->
## 30/11/2026 — V-493: mensagem à CONTAD com as fontes do Domínio (PC-33)

- [x] Mensagem revista: extrato Sicredi e `.xls` deixam de ser pedidos; francesinha, caixa, aplicação, empréstimo, cartão, escaneados e extrato CEF continuam como arquivo (D-431 item 5, V-493).
- [x] Q-67 (tipo 5 de baixa) registrada e incluída na mensagem.
- [x] Explicação do agente atualizada para a 1.0.14, com nome do pacote conferido no instalador.
- [x] Pedido do Razão 10/2026 pela tela achou defeito: “Buscar Razão” e “Enviar extrato” davam 400 desde a v147 (campo `action` duplicado); corrigido no `hub.js` e provado localmente (V-494).
- [x] Correção publicada: `2df8ae72`, deploy v151; “Buscar Razão” passa da checagem e para no vínculo de 10/2026 não confirmado (V-494).
- [x] Razão e francesinha de outubro já pedidos à CONTAD pelo responsável (mensagem curta, 30/11); vínculo de 10/2026 não confirmado; rascunho ajustado.
- [x] Razão e francesinha de outubro recebidos (01/12) e comparação feita (V-500).
- [ ] Revisão e envio pelo responsável, com a estimativa (R-25).

<!-- D432-V492-2026-11-30 -->
## 30/11/2026 — D-432/V-492: extrato e posição de títulos pelo agente (PC-33)

- [x] Decisão D-432 registrada antes do código.
- [x] Contrato `contracts/sources/`, agente 1.0.14 (plano, leitor, ciclo), fila e validação no servidor.
- [x] Fechamento do mês com “Buscar do Domínio”; correção do botão escolhido no `hub.js` (V-492).
- [x] Testes Python e .NET locais, matriz de isolamento e navegador com dados fictícios.
- [x] CI Linux/PostgreSQL e Windows; `main` 981939f5; release agent-v1.0.14; deploy v147 verificado (V-492).
- [x] Flags da CONTAD restaurados em produção como secrets (uso direto, DE-PARA IA, versão 1.0.14), v150 (V-492).
- [x] 1.0.14 instalado no SVAPL02 às 13:32 BRT pelo responsável; agente já consulta `sources/next` (V-492).
- [x] Prova com outubro real: extrato = PDF Sicredi (166/166); posições = `.xls` 09 e 10 parcela a parcela após D-433 (V-492).
- [x] Correções achadas na prova: caracteres de controle (v148), baixa tipo 5 (D-433, v149) e CI do agente 1.0.14 (`784451bd`).

<!-- D431-V491-2026-11-30 -->
## 30/11/2026 — D-431/V-491: quais fontes da SURIA já estão no Domínio (PC-33)

- [x] Confirmado que o agente da CONTAD (modo carteira) não lê a tabela de extratos e que não há canal para consulta livre.
- [x] Decisão D-431 registrada antes do script; script só de contagem e teste de CI sintético preparados (V-491).
- [x] CI Windows aprovado (execução 46428049131); pacote privado igual ao arquivo testado.
- [x] Execução no SVAPL02 pelo responsável (30/11): extrato, títulos, guias e folha da SURIA existem no Domínio; cobrança, aplicação, empréstimo bancário, cartão e documentos digitalizados não (V-491).
- [x] `fontes.json` analisado: extrato importado 163/166/0 itens (09/10/11), baixas até outubro, posição e guias de novembro já no Domínio.
- [ ] Decidir a leitura do extrato e da posição de títulos pelo agente (decisão e versão novas do agente).

<!-- D423-V480-2026-11-25 -->
## 25/11/2026 — D-423/V-480: OCR no navegador validado localmente (PC-33)

- [x] `tesseract.js` com o mesmo modelo `por`, nas 57 páginas de outubro: 46 pagamentos encontrados (nativo 47).
- [x] Navegador do app: ~0,9 s por página fictícia, tudo servido localmente (5,8 MB, sem CDN).
- [ ] Tempo num computador comum de escritório e leitura do PDF no navegador — não verificados.
- [ ] Escolha da opção para os scans na tela — do responsável.

<!-- D422-V479-2026-11-25 -->
## 25/11/2026 — D-422/V-479: OCR medido na máquina web de produção (PC-33)

- [x] Página sintética no formato dos scans, calibrada localmente (1,6 s na M5, como os scans reais).
- [x] Produção: ~6 s por passada, ~12 s com as duas; 75 MB de pico; arquivos de teste apagados.
- [x] Análise atualizada: por página cabe nos 30 s, mas o mês inteiro esgota a cota de CPU da máquina web.
- [ ] Escolha da opção para os scans na tela — do responsável.

<!-- D421-V478-2026-11-25 -->
## 25/11/2026 — D-421/V-478: desenho do lançamento real e do lote 19 (PC-33, grupo 1)

- [x] Lançamento real: banco pelo uso direto (D-393), baixas pelo multifontes; condições para lançar registradas.
- [x] Prévia das baixas na simulação; conta do cliente/fornecedor pelo código da posição.
- [x] Lote 19: um lado único contra várias partidas vira pares X.
- [x] Análise para decidir os documentos escaneados na tela (opções e números).
- [ ] Lançamento real: depende da confirmação das contas (D-420) e da guarda das fontes do mês.

<!-- D420-V477-2026-11-25 -->
## 25/11/2026 — D-420/V-477: respostas propostas com evidência (PC-33, Q-50 a Q-66)

- [x] Razão de setembro, plano 212, posições, francesinha e caixa analisados; propostas registradas nas Q.
- [x] Simulação mostra contas sugeridas (a confirmar), usa o Seu Nº `*` e explica o Total Geral.
- [x] Mensagem à CONTAD reescrita como pedido de confirmação (não enviada).
- [ ] Confirmação da CONTAD e envio — dependem do responsável.

<!-- D418-D419-V475-V476-2026-11-25 -->
## 25/11/2026 — D-418/V-475 e D-419/V-476: empréstimo, cartão e resultado do extrato

- [x] Empréstimo e fatura do cartão pelo comando e pela tela de fechamento; outubro: parcela 003 e fatura identificadas.
- [x] Resultado do extrato: “Não comparável” cabe no cartão em 375 px; “N não conferidos · M ignorados” no uso direto.
- [x] Testes, suíte completa e navegador.
- [ ] Publicação — depende de autorização.

<!-- D417-V474-2026-11-25 -->
## 25/11/2026 — D-417/V-474: posição por NF em planilha e movimentos na tela (PC-33)

- [x] `posicao-titulos.xlsx` no `.zip` da tela e na pasta do comando: uma linha por NF e parcela, com baixas e comparação com o Domínio.
- [x] Tela de fechamento: “Movimentos do mês” com a explicação de cada movimento e filtro por situação.
- [x] Outubro real conferido; testes, suíte completa e navegador (1366/375, claro e escuro).
- [ ] Publicação — depende de autorização.

<!-- D416-V473-2026-11-25 -->
## 25/11/2026 — D-416/V-473: extrato repetido em dois arquivos (PC-33, C-05)

- [x] Correções C do plano mapeadas: C-02, C-04, C-06, C-07 e C-08 já no `main`; C-03 em parte (D-396).
- [x] PDF e OFX (ou dois arquivos) da mesma conta: a cópia repetida fica ignorada, com o arquivo de origem.
- [x] Testes, suíte completa e navegador (resultado e movimento, 1366/375, claro e escuro).
- [ ] Publicação — depende de autorização.

<!-- D414-D415-V471-V472-2026-11-25 -->
## 25/11/2026 — D-414/V-471 e D-415/V-472: leitura de documentos e transferências (PC-33)

- [x] Guias e contas de consumo (48 dígitos), linha do boleto com separadores lidos errado, valor por extenso e soma conferida.
- [x] Outubro: documentos de pagamento com valor de 40 para 47, todos com pagamento encontrado; leituras incertas de 11 para 5.
- [x] Transferências Sicredi → CEF e Sicredi → caixa pareadas; automático de 45,1% para 47,3%.
- [ ] Publicação — depende de autorização; contas das transferências dependem da Q-57.

<!-- D413-V470-2026-11-25 -->
## 25/11/2026 — D-413/V-470: tela de fechamento do mês (PC-33)

- [x] Página de simulação a partir da Conciliação bancária; serviço compartilhado com o comando.
- [x] Testes de permissão, “nada gravado”, `.zip` e erros; navegador em 1366/375, claro e escuro.
- [ ] Publicação — depende de autorização; documentos escaneados na tela exigem fila.

<!-- D412-V469-2026-11-24 -->
## 24/11/2026 — D-412/V-469: documentos escaneados (PC-33, R-10/R-11)

- [x] OCR local dos scans, linha digitável validada, recibos, faturas, CT-e e DANFE.
- [x] Outubro: 40 de 40 documentos de pagamento encontrados (38 no extrato, 2 no caixa em dinheiro).
- [x] Sem o caixa do cliente, os documentos identificam 12 pagamentos (R-10).

<!-- D411-V468-2026-11-24 -->
## 24/11/2026 — D-411/V-468: aplicação financeira e natureza divergente (PC-33, Fase 2)

- [x] Leitor do extrato de aplicação Sicredi e casamento de aplicações/resgates com o banco; rendimento e IRRF listados.
- [x] R-12: natureza diferente da habitual para o mesmo CPF/CNPJ vira sinalização.
- [x] Outubro: 45,1% automático, 96,2% identificado, 7 sinalizações (V-468).

<!-- D410-V467-2026-11-24 -->
## 24/11/2026 — D-410/V-467: comparação com o Razão; agente sem mudança

- [x] Conferido no código que o agente e o servidor já aceitam outubro (C-01 do plano não procede).
- [x] Comparação simulação × Razão (PDF do Domínio ou ledger-csv-v1) no `simular_multifontes`, com testes.
- [ ] Obter o Razão de outubro da SURIA e rodar a comparação.

<!-- D409-V466-2026-11-24 -->
## 24/11/2026 — D-409/V-466: simulação multifontes de outubro (PC-33, Fase 1)

- [x] Decisão D-409 registrada antes do código (modo simulação, sem presumir Q-50 a Q-66).
- [x] Leitores CP/CR `.xls`, francesinha e caixa do cliente; motor de casamento; comando `simular_multifontes`.
- [x] Outubro da SURIA simulado com os arquivos reais: 26,1% com baixa automática, 96,2% identificados, 7 sinalizações (V-466).
- [ ] Commit, PR e publicação — dependem de autorização. Comparação com o Razão manual depende do agente (C-01).

<!-- PC33-V465-2026-11-24 -->
## 24/11/2026 — PC-33/V-465: plano da conciliação multifontes CONTAD (Fase 0)

- [x] Análise da reunião de 24/11 e dos arquivos de outubro da SURIA, sem copiar dados da cliente para o repositório (V-465).
- [x] Plano `docs/planejamento/contad-multifontes-2026-11-24.md`, PC-33, Q-50 a Q-66 e checklist da etapa 09.
- [x] Rascunhos (não enviados): mensagem à CONTAD e explicação do agente instalado (pedido R-23).
- [ ] Estimativa, autorização de envio e decisão de escopo D-409 — responsável. Sem código, deploy ou mensagem externa.

<!-- D401-V459-2026-11-24 -->
## 24/11/2026 — D-401/V-459: resultado do extrato mais explicativo

- [x] Decisão D-401, caminho, situação do mês com uma ação e os 3 passos na tela de resultado (V-459).
- [x] PR #75 (CI aprovada), merge `dc2e1ff`, v127 no ar e tela conferida em produção (V-460; Fly marca a release como `failed` por token expirado na verificação final).

<!-- D399-V455-2026-11-23 -->
## 23/11/2026 — D-399/V-455: análise e testes curtos antes da reunião com a CONTAD

- [x] Leitura do estado (v124), testes curtos em produção somente leitura (telas e console READ ONLY).
- [x] Decisão D-399 e correção de cinco textos contraditórios no uso direto, com testes e laboratório (V-455).
- [x] PR #71 (CI aprovada), merge `8512024` e publicação na release v125, conferida em produção (V-456).
- [x] Conferir sozinho os grupos de “valor repetido” — decidido pelo responsável (D-400), implementado e testado (V-457); v126 publicada e 4 da SURIA conferidos, 163/163 (V-458).

<!-- D398-V451-2026-11-23 -->
## 23/11/2026 — D-398/V-451: telas mais simples no uso direto

- [x] Revisão das telas em produção (somente navegação, sessão aberta pelo responsável).
- [x] Decisão D-398 e simplificação da jornada (importar → resultado → enviar), com testes e navegador (V-451).
- [x] PR #67 (CI aprovada), merge `6c91912` e publicação na release v123 (V-452).

<!-- D397-V448-2026-11-23 -->
## 23/11/2026 — D-397/V-448: lançamento em dobro e demais correções da revisão

- [x] Revisão completa da CONTAD (relatório `docs/planejamento/revisao-contad-2026-11-23.md`, 24 prints).
- [x] Decisão D-397 registrada antes do código (proteção contra lançamento em dobro e itens médios/baixos).
- [x] Implementação, testes SQLite completos (3.512) e PostgreSQL 17 local (458), navegador em 1366/375 px (V-448).
- [x] Janela de 5 dias do “parecido com o Razão” confirmada pelo responsável (“Sim, 5 dias”).
- [x] PR #63 (CI aprovada), merge `cbe1724` e publicação na release v122 (V-449).
- [x] Conferência somente leitura das contas reais em produção (V-450): só a SURIA tem conta; nada muda nos dados existentes.

<!-- D396-V447-2026-11-23 -->
## 23/11/2026 — D-396/V-446/V-447: correções da revisão

- [x] Decisão D-396 e correções dos itens 4.1, 4.3, 4.4 e rótulos de títulos, com testes que reproduzem cada defeito (V-446).
- [x] Publicação v121 e merge do PR #61 (V-447).
- [ ] Item 4.2 (lançamento em dobro) e itens médios/baixos — sessão da revisão, com decisão do responsável.

<!-- D395-V445-2026-11-23 -->
## 23/11/2026 — D-395/V-444/V-445: DE-PARA com IA

- [x] Decisão D-395 com autorização de envio, teto e regra de ativação informados pelo responsável.
- [x] Implementação, testes (SQLite completo, PostgreSQL) e uma chamada real sintética (V-444).
- [x] Publicação v120, merge e `uso_direto --apply` (zero alvos, zero custo) (V-445).
- [ ] Primeira medição às cegas e sugestões com dados reais — quando entrarem extratos novos.

<!-- D394-V442-2026-11-23 -->
## 23/11/2026 — D-394/V-442: interpretação automática de títulos (fonte isolada)

- [x] Decisão D-394 registrada antes da implementação.
- [x] Interpretação C01/C02 pelos tipos oficiais, autor técnico, gatilhos e comando `titulos_auto`.
- [x] Testes SQLite completos, PostgreSQL dos títulos e verificação em navegador (V-442).
- [x] Publicação v119, merge `758e0d6` e `titulos_auto --apply` (4 capturas sem conta; prova real em memória, V-443).

<!-- D393-V440-2026-11-23 -->
## 23/11/2026 — D-393/V-440: CONTAD em uso direto (fonte isolada)

Responsável delegou as decisões das pendências: a cliente quer ver e usar os dados sem revisar.

- [x] Decisão D-393 registrada antes da implementação (nove itens).
- [x] Regras DE-PARA pelo Razão ativas sem revisão; lançamento automático só do que falta no Razão.
- [x] Exportação Domínio liberada por escritório, sem homologação falsa; recibos inalterados.
- [x] Extrato sem conta contábil para empresas sem banco no plano/sem plano.
- [x] Revisão das confirmações automáticas opcional; aviso de títulos sem pendência.
- [x] Guia [contad-uso-direto.md](../pt-BR/contad-uso-direto.md) no lugar do treinamento.
- [x] Testes, lint e verificação em navegador (V-440).
- [x] Merge (`c70d562`), deploy v118, `CICA_DIRECT_USE_ORGANIZATION_IDS` com o UUID da CONTAD e `uso_direto --apply` em produção (V-441).
- [ ] Interpretação automática de títulos (C01/C02) — trabalho seguinte.

<!-- D375-V415-EXECUTING-2026-11-18 -->
## 18/11/2026 — D-375/V-415: entrega CONTAD em execução

A solicitação atual retoma **Q-47 e C01/C02**, superando somente seus adiamentos
históricos. Escopo: CONTAD inteira,146 empresas desde setembro2026; infraestrutura
preservada e importação na base real condicionada à aprovação do lote concreto.
Os blocos anteriores são históricos; pendência não equivale a conclusão.

- [x] Produção/release100, heartbeat/capacidades e ausência de migrações pendentes conferidos.
- [x] Coleta real sem conta: empresa30/setembro e empresa25/setembro+outubro; fontes e hashes conferidos, sem revisão financeira presumida.
- [x] Correção local da perda de guarda mensal e contingência com0088 testadas; publicação ainda pendente.
- [x] ZIP real transferido/validado; ensaio512MiB com navegação concorrente aprovado na rodada3 nativa (rodadas1/2 reprovadas e preservadas) e complemento da imagem final91a67f0 com0089 aprovado em laboratório.
- [x] UI e CI dos recibosQ-47 concluídos (CI44306412317 verde na candidata91a67f0).
- [x] Publicada91a67f0 (imagem OCI ee47ad87) nas máquinas existentes com0088/0089; catálogo de217.891 contas/146 empresas importado com manifesto exato e revalidado somente leitura (replay com locks bloqueado por gravações do agente; ver V-415).
- [x] Telas da descoberta conferidas em produção (somente leitura, sessão do responsável; ver V-415).
- [x] Simplificação das telas (PR #35: confirmação em lote de coincidências exatas, quatro atalhos na carteira, datas dd/mm/aaaa, dica de vínculo) publicada em v104 (imagem f04970bd) e conferida em produção sem acionar o lote (ver V-415).
- [ ] Identificar importador/versão reais do Domínio noSVAPL02 (sessão atual sem controle de desktop; prints solicitados) e obter aprovação do lote novo antes da importação.
- [ ] Conferência humana C01/C02, vínculos das empresas, DE-PARA, amostra/recuperação D-73 e aceite da cliente.

Encerramento 18/11: release91a67f0 publicada e catálogo importado; entrega à
cliente como **uso assistido** ([comunicado](../pt-BR/contad-entrega-2026-11-18.md)),
não como conclusão D-73. Pendências com responsável: formato real do importador
Domínio e lote aprovado (responsável+CONTAD, Q-47); C01/C02 (Grazi); vínculos
bancários (CONTAD); amostra200/aceite (CONTAD+CICA); janela de restauração do
Neon (responsável, console exige login). Evidências em [V-415](../../VALIDACOES.md)
e decisões em [D-375](../../DECISOES.md).

<!-- D374-V414-PREPARED-2026-11-17 -->
## 17/11/2026 — D-374/V-414: pacote da cliente e retomada técnica preparados

- Registrado D-374 antes da execução; preservadas restrições de D-373 e decisões Q existentes.
- Corrigido o guia público da release 100: retiradas instruções obsoletas de instalação/coleta;
  sessão inicial no piloto existente e módulos complementares com limites explícitos.
- Baixado CSV pelo botão real da sessão CONTAD às 17:02 BRT; conferência independente
  offline aprovada, sem confirmar/desfazer movimentos ou solicitar nova coleta.
- Preparados PDF de quatro páginas, versão texto e registro editável de nove cenários.
  Todas as páginas renderizadas/inspecionadas, dois links PDF conferidos, resultados humanos
  inicialmente não executados. Pacote privado em Downloads, sem envio externo.
- Concluídos pins da configuração e verificadores/roteiro de retomada da descoberta;
  21 testes locais aprovados, 775 hashes, três fontes retidas e 146 códigos conferidos.
  Revisão independente sem bloqueadores; nenhuma execução Docker/banco/ERP nessa preparação.
- Atualizados guia, plano, pendências, checklists, dúvidas e V-414; regressões V-413
  reutilizadas, pois não houve alteração na aplicação.

Resultado: roteiro pronto para iniciar hoje o piloto e a revisão das fichas disponíveis.
A cliente ainda precisa executar e registrar os testes. Fonte real/capacidade/publicação
da descoberta e aceite continuam pendentes. [Guia](../pt-BR/contad-conciliacao.md),
[entrega vigente](pendencias-conclusao-2026-11-02.md) e [V-414](../../VALIDACOES.md).

<!-- D370-V413-READINESS-2026-11-17 -->
## 17/11/2026 — D-370/V-413: reanálise CONTAD concluída

- Lidos registros canônicos/etapas/Q; escopo limitado à CONTAD D-301/D-302.
- Fonte exata release100 isolada; 3.123 testes SQLite/54 skips/181 subtestes,
  215 testes focados e checks Django/migrações aprovados, sem mudar aplicação.
- Reconferidos runtime web/worker801 hashes,14 assets, HTTPS/banco/cache,
  15 grupos preservados, agente recente,146 empresas/uma conta/43 fichas+complementos.
- Relatório e conferência reais abertos em leitura na sessão CONTAD;162 movimentos
  pendentes, saldos/cobertura honestamente não confirmados, nenhum POST realizado.
- CI da candidata02c13b0 aprovado, PR32 rascunho; ZIP real ausente nos locais
  verificados, migração/importação/publicação pendentes. Não repetir pedidoSVAPL02.
- Atualizados parecer/roteiro vigentes, checklists, dúvidas, plano e V-413.

Resultado: testes delimitados do piloto podem começar hoje; carteira146 e aceite
integral não concluídos. Sem deploy, novas coletas, IA, mensagens ou decisão pela
cliente. Evidências e limites em [V-413](../../VALIDACOES.md) e no
[parecer vigente](pendencias-conclusao-2026-11-02.md).
Os blocos seguintes conservam o histórico de seus respectivos horários.

<!-- D371-V410-PUBLISHED-2026-11-17 -->
**17/11/2026 — D-371/V-410: correções publicadas para testes, release99.**
[PR28](https://github.com/Mewstacks/CicaContabil/pull/28), main`b237e924` e [CI44086070065](https://github.com/Mewstacks/CicaContabil/actions/runs/44086070065) aprovados; head`1c9935745b45855c8c13e63e38d038a52a3beafa`, árvore exata`36f15b49e60a4c9a3b6208405d484019a1c5be19`. Backend797 arquivos/SHA`55585d53bb9812094edebc098201ae093928d5af0e674798b9cdfaaaf59645d0`, saúde/worker/assets e15 grupos de dados preservados conferidos. Agente1.0.13 [publicado](https://github.com/Mewstacks/CicaContabil/releases/tag/agent-v1.0.13), com instalação limpa e upgrades 1.0.10/11/12 aprovados no Windows sintético.

CI integral: 3072 SQLite/54 skips, 3124 PostgreSQL/2 skips; 181/181 subtestes, respectivamente; 179 testes Windows aprovados.

**SVAPL02 atualizado em17/11/2026:** recibo do atualizador fornecido pelo responsável confirma1.0.10→1.0.13 às10:17BRT, MSIexit0, configuração protegida preservada, serviço Running/Auto/LocalSystem e ciclo recente, sem reinício pendente. Conferência independente no backend autenticado às10:17/10:19BRT confirma o mesmo agente oficial, Razão/títulos online, automatic_counts=true em ambos, portfolio_scope=true no Razão e company_scope=true nos títulos. Instalação/conexão/capacidades estão comprovadas; a primeira nova coleta financeira pela tela continua sem prova. source_review_required corresponde ao título legado já capturado aguardando revisão; fonte e decisões anteriores permanecem preservadas.

Publicação técnica para testes; não é homologação contábil, aceite contratual ou conclusão da suíte. Fontes/vínculos/semântica/plano/regras e Q-28/Q-46/D-73 mantêm provas próprias. Q-47/C01/C02 continuam adiados; backup fora da prioridade do início dos testes. Não reabrir pareamento, carga inicial, fontes recebidas ou primeiro treinamento. Nenhuma nova consulta financeira ERP, revisão contábil em nome da cliente, chamada IA, mensagem ou alteração comercial foi executada nesta publicação.

Validação local:SQLite3072 aprovados/53 skips/181 subtestes e PostgreSQL3124/um skip/181 subtestes. A coleta integral começou antes do último POST:26 casos novos incluídos; 27 regressões novas focadas, incluindo o POST adicional, passaram. Não somar rodadas sobrepostas; as contagens CI acima correspondem à fonte final exata. .NET local176/três Windows reservados. QA Playwright17 verificações mais POST pelo formulário real, todos sintéticos, com43 pedidos/23 extratos,375/1440px claro/escuro, paisagem, teclado, erro/recuperação e contexto; erros400/503 induzidos. PostgreSQL temporário, servidor e browser próprios encerrados.

## 17/11/2026 — D-371/V-410 EM ANDAMENTO, correções para testes

Candidata isolada contad-test-fixes/main7d075261: histórico do Razão filtrado
antes da paginação, extratos em páginas próprias, contexto/fonte preservados
e polling com falha/timeout/pausa explícitos. Agente1.0.13 candidato com fila
ativa sequencial, autenticação antes de cada par, orçamento quatro pares/30s
observado entre pares, recuperação HTTP e diagnóstico do último ciclo.
Revisão independente confirmou as correções de justiça entre famílias,
timeout versus parada e seleção do extrato no vínculo, com regressões próprias.

SQLite3072/53 skips/181 subtestes/167,27s passou;26 casos novos incluídos.
Último POST acrescentado após coleta da suíte passou na rodada focada de27
regressões novas. .NET176/três Windows reservados e checks globais aprovados.
QA17 verificações mais POST pelo formulário real, todos sintéticos, aprovados;
browser/servidor encerrados. PostgreSQL integral em andamento. CI exato,
MSI/upgrades Windows, publicação e provas finais permanecem pendentes.

Continuidade V-409 trazida da raiz à candidata sem substituir D-370/D-371.
Orçamento esclarecido nos dois DECISOES como verificado entre pares; controle
autenticado antes de cada par. Nenhuma nova coleta ERP, instalação SVAPL02,
decisão contábil ou aceite foi demonstrado. Alcance/recibos/limites em V-410.

## 16/11/2026 — D-366/V-405 concluída em produção, release95

PR24/CI43912687677 aprovados e publicação nas duas máquinas existentes.
Migração0084 ensaiada/aplicada, runtime idêntico, saúde/worker aprovados;
15grupos protegidos preservados. Percurso de empresa nova e correções de
contas/vínculos validados sinteticamente. Não houve nova confirmação humana,
coleta financeira ou expansão fictícia de cobertura. Ver V-405 para números,
provas e pendências de dados/backup/aceite que continuam abertas.

## 16/11/2026 — D-366/V-405, fechamento dos bloqueios de uso

Implementados no checkout isolado correção auditada de contas/vínculos,
prontidão baseada em cadastro completo, entrada explícita do Razão com modelo
/validação prévia e recuperação de trabalho interrompido. Revisão independente
fechou escopo de conta/plano, concorrência e soft timeout; migração0084 mantém
default no banco para compatibilidade com o runtime anterior. Ensaios locais
usam somente fontes sintéticas. CI/publicação e prova final seguem pendentes
nesta anotação;43 revisões e fontes das demais empresas não foram inventadas.

## 16/11/2026 — D-364/V-403, carteira e relatório publicados na release 93

No checkout isolado contad-client-operations, implementadas carteira por
empresa/conta/mês, indicação de dados ausentes, importação preenchida e saída
legível/imprimível em reais. CSV técnico preservado. Empresa E módulo delimitam
o acesso, inclusive suporte/revogação; período acompanha conferência, detalhe,
retorno e relatório, sem ampliar consultas com filtros inválidos.

37 testes HTTP independentes aprovados, com papéis, escopo, 25+2 empresas,
erros, período e GET sem jobs/auditoria/contas/decisões. Rodada agregada local:
233 testes aprovados, cinco skips explícitos de concorrência PostgreSQL e
24 subtestes. Rodadas auxiliares sobrepostas não somadas ao total. Ruff e
diff-check do novo arquivo HTTP passaram. QA privado preparado com 27
empresas fictícias, quatro contas, dois meses e um Razão pendente; três sessões
de papel. QA visual e follow-up concluídos sem erros de console/requisições;
foco/modal/Escape e tabela móvel corrigidos e retestados, com cinco campos
e ação visíveis. PostgreSQL focado:160 testes aprovados, incluindo os cinco
casos de concorrência. Ruff/check/diff-check locais aprovados.

Guia e registros atualizados por deltas, preservando alterações existentes.
CI43883885104 integral aprovado:2461 testes SQLite +38 skips e2497
PostgreSQL +2 skips,175 subtestes em cada suíte e110 contratos Windows.
PR22/main7a8af3b conservam a árvore testada. Release93 publicada nas duas
máquinas ativas, mesma configuração/capacidade e legado parado preservado.
Carteira e relatório autenticados conferidos:146 empresas,145 sem conta no
CICA; piloto163+163, com162 a conferir em cada lado.14 grupos de dados
inalterados; live/ready, banco/cache, cinco assets e worker aprovados.
Consulta não cria treinamento/aceite, coletaERP, conta, aprovação humana ou IA. Q-28/Q-46/D-73, recuperação,
treinamento/aceite e Q-47/C01/C02 adiados continuam próprios. Detalhes emV-403.

## 16/11/2026 — D-363/V-402, mecanismos de expansão publicados na release92

Checkout isolado contad-portfolio-expansion, fonte1a16f3c/PR21. Implementadas
prévia sem escrita e gravação atômica de lotes mensais revisados; comando
unitário compartilha o serviço. Fila deixa trabalhos válidos prosseguirem
quando outra conta/escopo é inválido e ordena retries transitórios sem
reativar jobs em revisão/falha.189 testes PostgreSQL, incluindo concorrência,
Ruff/check e migrações sem alterações aprovados. CI43873060568 integral
aprovado, PR21 integrado emmainc053cc0 com árvore idêntica à fonte1a16f3c;
release92 publicada, sem novo MSI.

Matriz offline privada0600 gerada dos dois perfis originais de13/11:146
empresas,43 candidatas em11,135 ausências,32 sem linhas,14 sem parâmetros,
seis com múltiplas filiais. Zero revisão/aptidão de captura atribuídas; piloto
preservado separadamente. Contagens agregadas não viram escopos por conta.
Detalhes/hash emV-402. Sem nova coletaERP, contas/regras, IA ou mensagens.
Q-28/Q-46/D-73 e Q-47/C01/C02 adiados preservados; alterações locais anteriores
mantidas. Esta entrega parcial não encerra carteira ou aceite do contrato.

Complemento D-363/V-402: consulta READ ONLY ao cadastro CICA em16/11
conferiu146/146 códigos da matriz e forneceu os nomes para roteiro privado
com43 referências à ficha já existente. TXT70246bytes/SHAffaeb832…65b8ba,
modo0600, sem capturaERP ou revisão humana. Candidata732 hashes/cinco
overlays Python conferida; dependências/configuração/estáticos/esquema
preservados e619 arquivos CRLF herdados da91 mantidos. CI integral aprovado:
2357SQLite/38 skips/169 subtestes,2393PostgreSQL/2 skips/169 subtestes,
110Windows/zero skips,107Linux/3 skips e três buildsDocker.

Fechamento D-363/V-402: somente web/worker atualizados,732 hashes iguais à
candidata; mesmos três IDs/capacidade/configuraçãoFly e legado integralmente
igual/parado. Release command omitido após verificar ausência de migrações
pendentes nos dois bancos.14 grupos protegidos e campos estáveis iguais
antes/depois, incluindo autoria/evidência e histórico com uma confirmação.
Liveness/readiness200/banco/cache ok e workerpong. Prévia real READ ONLY
reutilizou o escopo legado do piloto sem novos jobs ou mudança de autor.
Primeiro ensaio assumiu autor preenchido no job legado e falhou antes do
serviço; corrigido somente o ensaio. FalhaCA local do urllib não reproduzida
no curl com TLS verificado. Detalhes e limites emV-402. Publicação técnica
concluída; carteira/Q-28, recorrência/filiais, Q-46/D-73, recuperação/treinamento
e aceite permanecem abertos; Q-47/C01/C02 adiados. Sem nova conta, coletaERP ou IA.

## 27/10/2026 — contrato e levantamento de contas a pagar/receber (V-301)

- D-301 registrou o recorte do contrato fornecido, a intenção sobre títulos e
  a alternativa fiscal. Quatro páginas lidas e inspecionadas visualmente;
  original, assinaturas e identificadores não adicionados ao controle de versão.
- A cliente do contrato não é o ambiente Fedrizzi de D-74. Q-28 foi detalhada
  para esse ambiente e material; Q-46 registra regras/DE-PARA; Q-47 registra
  resultado e operação de destino contábil/fiscal.
- [Roteiro de dez perguntas e material mínimo](levantamento-contrato-conciliador-2026-10-27.md)
  diferencia título, banco e ERP. Triagem e demais módulos da suíte não viram
  exigência para a entrega específica. DE-PARA com apoio de IA, testes,
  implantação e treinamento inicial permanecem no recorte contratual.
- Inspeção estática mostrou que o importador de obrigações trata guias fiscais;
  rótulo de títulos não prova parcelas/baixas comerciais. Nenhum teste de V-300
  foi repetido, nenhuma lacuna corrigida ou integração externa executada.
- Checklist/plano/validações atualizados, etapa 09 aberta. Próximo passo é obter
  fontes, exemplos de faltas, regras e demonstração da operação desejada no ERP,
  sem presumir escrita direta ou equivalência contábil/fiscal.

## 26/10/2026 — projeto atualizado e diagnóstico do conciliador (V-300)

- Escopo D-300: pull e verificação local/documental de PC-19; nenhuma implementação
  ou homologação externa iniciada. Checkout inicialmente limpo, `main` atualizada
  por fast-forward de `d501fbe` para `aad2f5a` (59 commits); comparação remota 0/0.
- 94 testes e 24 subtestes aprovados, um skip de OCR português. Quatro sondas
  fictícias reproduziram reutilização de candidato, ausência de validação de
  natureza, duplicação entre arquivos e divergência de conta entre os fluxos.
  As sondas não corrigem nem aprovam esses comportamentos; detalhes e falhas
  iniciais da fixture em V-300. Django e dry-run de migrações sem pendências.
- A consulta do agente fornece itens do extrato Domínio, sem comprovar partidas
  independentes do Razão. Falta ligar o espelho à conciliação avançada e fechar
  os controles de integridade antes do piloto. Nenhuma mudança na aplicação/UI.
- [Diagnóstico e entrevista da cliente](diagnostico-conciliador-2026-10-26.md)
  detalham Q-28, material mínimo e critérios D-73. D-74 já confirma Domínio
  local/ODBC da Fedrizzi; D-295 aceita NFS-e, sem homologar o arquivo contábil.
- Checklist e plano atualizados. Etapa 09 aberta. Próxima execução de PC-19:
  corrigir as lacunas de integridade e confirmar a fonte independente permitida;
  piloto só com empresas, recorte e amostras autorizados, sem custo inferido.

## V-140 - Visao administrativa de distribuicao de atividades

Proprietario e administrador passaram a ver atribuicoes abertas por membro ativo, com atrasos
e impedimentos separados, e podem abrir a fila exata de cada pessoa ou as atividades sem
responsavel. A interface deixa claro que isso nao e metrica de produtividade. Validacao: 81
testes focados em 52,78 s, Ruff, MyPy, Django, migracoes e regressao integral com 863
aprovados, 2 ignorados e 11 subtestes em 79,33 s. Inspiracao: dashboards de recursos do
Karbon e navegacao de atribuicoes do Asana; Watermelon sem resultado pertinente. Web Interface
Guidelines sem violacao material. Playwright MCP indisponivel por `Transport closed`, sem
inspecao visual alegada.

## 28/09/2026 — proteção do adaptador Siescon (V-292)

- D-294 registrou a branch `codex/siescon-adapter` sobre `codex/lucrums`.
  O agente confere colunas do SQL antes de transmitir linhas e o backend exige
  o conector da origem. Usuários Siescon ficam fora de despacho até confirmar
  o campo de atividade, evitando marcar todos como ativos por suposição.
- Testes .NET, Python focados e regressão integral passaram; MyPy, Ruff,
  Django, migrações e builds Windows .NET 8 também. Ver números e ambiente em
  V-292. Nenhum script DDF, ODBC, ERP ou dado real foi acessado.
- Faltam layout de importação contábil, schema de contas/lançamentos e prova
  no Siescon autorizado. Exportação permanece bloqueada; etapa 04 aberta.

## 28/09/2026 — vínculo Domínio e margem sem honorário corrigidos (V-291)

- O código Domínio da carteira agora prevalece sobre documento coincidente de
  outro ERP, como D-282 já determinava. Ficha, carteira e gráfico não apresentam
  resultado ou margem como zero confirmado quando falta honorário.
- 973 testes Python passaram; Ruff, MyPy, Django, migrações e sintaxe do
  gráfico passaram. Cobertura global de 80,09% segue abaixo dos 85% exigidos.
- A cardinalidade escrita em D-282 diverge do modelo de dois perfis ERP;
  esclarecimento solicitado. Q-41 a Q-43 e homologação real seguem abertas.

## 28/09/2026 — MSI único construído no CI Windows (V-290)

- O PR em rascunho #1 executou o novo job Windows. A primeira tentativa expôs
  ICE38/ICE43/ICE57 no atalho; a chave HKCU corrigiu o componente. A execução
  36450694685 gerou `CicaAgent.msi` e validou versão e SHA-256 do manifesto.
- Construção não substitui instalação ou homologação com ERP real. O job geral
  ainda concluía builds Docker quando esta evidência foi registrada.

## 28/09/2026 — branch dedicada e correção da identidade do Lucrums (V-289)

- D-293 moveu o trabalho da etapa 14 para `codex/lucrums`, preservando a
  `main` como linha principal. A revisão do ProjetoARD encontrou o risco de
  matriz e filial com documento repetido; a CICA agora conserva os códigos e
  exige correspondência inequívoca para gêmeas de ERP e honorários.
- 971 testes Python, 36 testes de ingestão e 20 testes .NET passaram. Ruff,
  MyPy, Django e migrações passaram. Cobertura global de 80,09% ficou abaixo
  dos 85% exigidos.
- Faltam prova do MSI no CI Windows, decisões Q-41 a Q-43 e homologação real.

## V-139 - Prioridade operacional por prazo, bloqueio e fonte

A area de trabalho agora conta todas as atividades abertas no escopo permitido e mostra atraso,
hoje, proximos sete dias, impedidas e fonte indisponivel como dimensoes independentes. Cada
indicador abre a fila filtrada; a fila ganhou filtro de atualizacao da fonte e a tabela mostra
as quatro situacoes operacionais. Validacao: 80 testes focados em 53,80 s, Ruff, MyPy, Django,
migracoes e regressao integral com 862 aprovados, 2 ignorados e 11 subtestes em 81,47 s.
Inspiracao: filtros contextuais de prazo do Karbon e resumo agregado de folha do Xero;
Watermelon sem resultado pertinente. Web Interface Guidelines sem violacao material.
Playwright MCP indisponivel por `Transport closed`, sem inspecao visual alegada.

## V-138 - Tratamento de divergencia no mesmo contexto operacional

A comparacao de folha agora abre a fila filtrada pela empresa, competencia e area de folha;
o link nao encerra, reatribui ou presume causa da atividade. A fila ganhou filtro mensal
com URL preservada na paginacao e erro para competencia invalida. Validacao: 79 testes
focados em 57,78 s, Ruff, MyPy, Django, migracoes e regressao integral com 861 aprovados,
2 ignorados e 11 subtestes em 92,53 s. Inspiracao: filtros de prazo/trabalho do Karbon e
relatorios de folha filtraveis do Xero, adaptados ao CICA; Watermelon sem resultado
pertinente. Web Interface Guidelines sem violacao material. Playwright MCP indisponivel por
`Transport closed`, sem inspecao visual alegada.

## V-137 - Comparacao de fontes agregadas da folha

A ficha de empresa agora permite comparar duas fotografias de folha da mesma competencia,
com fonte, totais, metricas ausentes e diferencas acima da tolerancia. A implementacao
mantem dados agregados, nao calcula folha nem chama fonte externa; o botao sinaliza
`Comparando...` enquanto a pagina e recarregada e a tabela usa a composicao responsiva ja
existente na ficha. Validacao: 72 testes focados em 53,27 s, Ruff, MyPy, Django,
migracoes e regressao integral com 861 aprovados, 2 ignorados e 11 subtestes em 80,06 s.
Web Interface Guidelines: sem violacao material. Inspiracao: Xero Payroll Activity Summary
para totais agregados e reconciliacao, adaptada ao CICA; Watermelon sem resultado
pertinente. Playwright MCP indisponivel por `Transport closed`, sem inspecao visual alegada.

## V-136 - Exportacao do Copiloto pelo renderizador JavaScript

Removida a geracao de PDF/XLSX do Copiloto por ReportLab/OpenPyXL. A exportacao usa somente
o contrato Node/TypeScript, preserva fotografia, permissao, hash e auditoria. Ausencia de URL
interna ou segredo devolve indisponibilidade explicita, sem arquivo alternativo. Validacao: 21
testes Django em 51,84 s, 8 testes Node, Ruff, MyPy, Django, migracoes e regressao integral
com 860 aprovados, 2 ignorados e 11 subtestes em 82,24 s. Nenhum servico interno ou externo
foi configurado ou chamado; a homologacao publicada continua na etapa 12.

## V-135 - Editor visual versionado do mapa DRE

O mapa DRE agora e editavel por proprietario ou administrador: cada linha informa conta,
grupo e sinal, e salvar valida o conjunto inteiro antes de criar uma versao nova e imutavel.
A versao anterior continua consultavel, somente a nova fica ativa e a alteracao gera auditoria.
O formulario oferece erro em linha, foco no primeiro erro retornado e aviso de edicao nao
salva. Validacao: 70 testes focados em 55,95 s, Ruff, MyPy, Django, migracoes e regressao
integral com 860 aprovados, 2 ignorados e 11 subtestes em 82,86 s. Revisao Web Interface
Guidelines sem achado material. Playwright MCP indisponivel por `Transport closed`; nao houve
inspecao visual desktop/mobile nesta entrega.

## V-134 - Fila duravel de relatorios financeiros

Data: 23/09/2026. DRE e caixa agora enfileiram uma solicitacao persistida antes de
chamar o renderizador Node. A fotografia criptografada e seu hash ficam fixados no
pedido; Celery usa lease, retoma trabalho abandonado e revalida a associacao ativa do
solicitante e o acesso atual a empresa. O PDF/XLSX e salvo em armazenamento privado, e
o download revalida a permissao; arquivo ausente muda o pedido para falha em vez de
expor erro interno.

Validacao: 5 testes focados cobriram enfileiramento, renderizacao, revogacao de acesso,
download privado e indisponibilidade; Ruff, MyPy, `manage.py check` e migracoes limpas
passaram. A regressao integral aprovou 858 testes, ignorou 2 e executou 11 subtestes em
86,79 s. UI/UX Pro Max orientou retorno explicito apos envio e estados contextuais; a
busca Watermelon nao encontrou referencia verificavel. A estrutura de estados e
fotografia foi inspirada na administracao de relatorios do Google Analytics
(https://support.google.com/analytics/answer/13722168?hl=pt-BR), adaptada ao CICA.
A auditoria Web Interface Guidelines nao encontrou violacao material no template:
formularios mantem CSRF e botoes semanticos, o download e link e a tabela tem cabecalhos.
O Playwright MCP retornou `Transport closed`; desktop, mobile, teclado e console nao
foram inspecionados nesta entrega. Nenhuma URL interna, segredo, navegador ou chamada
real foi configurado ou acionado.

## V-133 - Rota??o do segredo de relat?rios

O renderizador Node aceita o segredo ativo e o anterior durante uma janela controlada; Django envia apenas o ativo. README documenta a sequ?ncia de rota??o e remo??o. Valida??o: TypeScript, 8 testes Node, 6 testes Django, Ruff e MyPy aprovados; regress?o integral com 855 aprovados e 2 ignorados em 82,28 s. Celery continua pendente; nenhum segredo ou chamada real foi usado.

## V-132 - Produto NFS-e exclusivo

A assinatura explicitamente limitada a NFS-e abre a central do m?dulo, remove a fila/modelos da navega??o e nega suas URLs diretas. Empresas, certificados, equipe e configura??o inicial permanecem porque s?o necess?rios ao pr?prio NFS-e. Valida??o: Ruff, MyPy e 80 testes de workspace/navega??o aprovados; regress?o integral com 854 aprovados e 2 ignorados em 79,79 s. Watermelon n?o encontrou refer?ncia equivalente; a dire??o usou navega??o por fun??o e superf?cies m?nimas. Playwright MCP indispon?vel, portanto a inspe??o visual desktop/mobile continua pendente.

## V-131 - Regra manual NFS-e sem efeito curinga

O cadastro manual de acumulador agora preserva cat?logo e hist?rico sem classificar NFS-e por aus?ncia de crit?rio. A classifica??o autom?tica s? ocorre com correspond?ncia expl?cita; a nota sem regra continua em revis?o humana. A prova cria o cadastro pela tela e confirma esse comportamento. Valida??o: Ruff, MyPy e 94 testes focados aprovados; regress?o integral com 852 aprovados e 2 ignorados em 76,03 s. Inspe??o visual pendente por indisponibilidade do Playwright MCP.

## V-130 - Historico completo de pacotes NFS-e

A carteira de pacotes NFS-e agora pagina acima de 100 registros, preservando a aba e exibindo navegacao por URL. A prova criou 101 pacotes e confirmou as duas paginas. Validacao focal: 69 testes, Ruff e MyPy.

## V-129 - Contrato tecnico NFS-e/Dominio para Q-39

Foi adicionado `docs/planejamento/nfse-dominio-import-contract.md`, com o material tecnico necessario, contrato do extrator allowlisted, requisitos do futuro exportador e roteiro de homologacao. O documento nao define layout nem consulta fontes; prepara o trabalho do desenvolvedor sem transferir backup, credencial ou dado de cliente.

## V-128 - Pacote NFS-e classificado como conferencia

A pesquisa oficial nao forneceu layout do backup nem contrato de XML/acumulador para a rotina DomÃ­nio. Por D-112/Q-39, o ZIP NFS-e agora e pacote de conferencia privado; a confirmacao de importacao esta bloqueada e nao ha alegacao de importacao. Validacao focal: 68 testes, Ruff e MyPy. Resta obter layout autorizado, amostra descartavel e retorno verificavel pela etapa 12.

## V-127 - Historico unico de acumuladores NFS-e

Implementado historico imutavel que unifica fotografia DomÃ­nio Web, cadastro manual e decisao humana, exibido por empresa com origem e instante e paginado. Validacao focal: 70 testes, Ruff, MyPy e migracoes limpas. Falta repetir a inspecao visual desktop/mobile quando o Playwright MCP estiver disponivel; nenhuma fonte real foi acessada.

## V-126 - NFS-e Dom?nio Web: catalogo, historico e pacote auditavel

Implementado localmente o catalogo de acumuladores extraido pelo agente controlado, inclusao de acumuladores pela tela, historico de uso por decisao humana e pacote ZIP privado de NFS-e com manifesto/hash. O pacote separa geracao, download e confirmacao humana de importacao; ausencia de arquivo privado e recuperavel sem avancar estado. Validacao focal: 68 testes focados e regressao integral com 851 aprovados e 2 ignorados; Ruff, MyPy e migracoes limpas. Resta repetir a validacao visual mobile e do download apos a interrupcao do transporte Playwright, alem da homologacao do layout e da rotina Dom?nio.

## 23/09/2026 - V-125 - Catalogo NFS-e do backup Dominio Web

- Criada evidencia imutavel de acumulador por empresa, fonte, lote e fotografia. O agente so pode enviar a capacidade allowlisted `accumulator_catalog`; a revisao NFS-e aceita esse catalogo apenas para a propria empresa.
- Uma fotografia concluida impede novo backup para a fonte. Arquivo e chave continuam removidos ao termino, preservando metadados e catalogo normalizado.
- A aba Acumuladores exibe esse historico por carteira, com paginaÃ§Ã£o e estado vazio explicito.
- Validacao: 65 testes focados, regressao integral anterior com 845 aprovados e 2 ignorados, Ruff, MyPy, checks Django e migracoes aprovados. Playwright validou desktop e 375 px sem overflow ou erros e encerrou o ambiente de QA.
- Limite: extrator real, layout da rotina automatica e retorno de importacao aguardam arquivo autorizado e homologacao DomÃ­nio.

## 23/09/2026 - V-124 - Versionamento do mapa DRE

- Adicionado tipo de importacao de mapa DRE: valida contas, grupos e sinais, bloqueia a organizacao e o conjunto anterior na transacao, cria uma versao e a torna ativa sem apagar linhas antigas.
- Validacao: quatro testes financeiros, Ruff e MyPy aprovados.
- O assistente passou a explicar o layout do mapa DRE junto aos layouts de saldos e caixa. A validacao visual em desktop e 375 px confirmou abertura por teclado, foco visivel, ausencia de overflow e console sem erros; a revisao pelas Web Interface Guidelines nao encontrou violacao material no trecho alterado.
- Regressao final: 845 testes Python aprovados e 2 ignorados; TypeScript, seis testes Node e auditoria de dependencias do servico de relatorios aprovados.
- Limite: configuracao atual por arquivo; editor visual de mapeamento permanece pendente.

## 23/09/2026 - V-123 - Importacao de saldos e caixa

- Acrescentados dois tipos de importacao CSV/XLSX no assistente: saldos para DRE e cenarios de caixa. A pagina explica o layout antes do envio.
- O importador valida o arquivo inteiro antes de gravar dados financeiros, agrupa saldos por fotografia e impede duplicacao por referencia; caixa exige saldo inicial e referencia de movimento, e bloqueia dupla deducao ou divergencia de saldo inicial.
- Validacao: 67 testes focados, Ruff, MyPy, checks Django e migracoes aprovados. Playwright desktop/celular validou o detalhamento de layout, sem overflow nem erros de console; navegador e QA encerrados.
- Limite: os layouts sao manuais documentados, sem alegar compatibilidade de Dom?nio/Siescon antes de contrato e homologacao.

## 23/09/2026 - V-122 - DRE e caixa na ficha da empresa

- A ficha unica ganhou bloco financeiro com fotografias DRE e cenarios de caixa, sem alegar consulta bancaria e sem criar DRE quando faltam dados ou mapa ativo.
- Adicionada rota POST de exportacao que reaplica escopo por empresa, exige renderizador Node, devolve PDF/XLSX com `no-store` e audita hashes sem valores.
- Validacao: 62 testes de telas Hub; regressao completa `uv run pytest` com 841 aprovados e 2 ignorados em 73,95 s; Playwright desktop e celular em servidor isolado. Controles com altura minima de 44 px, sem overflow em 375 px e sem erros de console ao abrir a ficha. Browser e servidor de QA encerrados.
- Pesquisa e direcao: ui-ux-pro-max, Watermelon (nenhum catalogo relevante verificado), Checkout.com e June no SaaSFrame; adotados tabelas de relatorio compactas, acoes contextuais e estados vazios sem copiar interfaces. Auditoria Web Interface Guidelines concluida sem achados materiais.
- Limite: renderer Node ainda precisa de configuracao interna para gerar arquivo real; sem ele a rota retorna 503 explicitamente e nao cai para bibliotecas Python.

## 23/09/2026 - V-121 - Contratos Node para DRE e caixa

- Implementado adaptador que traduz DRE e caixa persistidos para a fotografia restrita consumida pelo servico Node/TypeScript.
- A fotografia DRE preserva fonte, versao de mapeamento, valores decimais exatos e contas sem mapa; a de caixa deixa clara a visao selecionada e a ausencia de consulta bancaria automatica.
- Validacao: 17 testes focados, regressao completa com 839 aprovados e 2 ignorados em 73,11 s, `ruff`, `mypy`, verificacoes Django e os seis testes Node aprovados; o contrato TypeScript tambem foi validado diretamente com uma fotografia DRE representativa.
- Proximo: definir e implementar os pontos autorizados de consulta/exportacao, com isolamento por empresa e validacao integral de UX.

## 23/09/2026 - V-120 - Persistencia financeira para DRE e caixa

- Criados modelos e migracao aditiva para fotografias de saldos, linhas, versoes de mapeamento da DRE e cenarios/movimentos de caixa, isolados por escritorio e empresa.
- Criado servico financeiro idempotente para registrar saldos com proveniencia, auditar sem registrar valores, calcular DRE pelo mapeamento do escritorio e projetar caixa com as regras deterministicas ja validadas.
- Validacao: 16 testes focados aprovados; regressao completa `uv run pytest`: 838 aprovados, 2 ignorados em 72,46 s. `ruff`, `mypy`, `check` e conferencia de migracoes aprovados.
- Proximo: transformar estas fotografias em contratos do servico Node de relatorios e, depois, construir importacao e interface seguindo o fluxo obrigatorio de UX.

## 23/09/2026 â€” dependÃªncias XLSX sem vulnerabilidades conhecidas (V-119)

- O lockfile do renderizador fixa uuid 11.1.1 por `overrides`, mantendo a entrada
  CommonJS requerida pelo ExcelJS 4.4.0.
- `npm ls`, `npm audit --omit=dev`, TypeScript e seis testes Node passaram; a auditoria
  retornou zero vulnerabilidades. Celery e rotaÃ§Ã£o/revogaÃ§Ã£o do segredo continuam
  pendentes para produÃ§Ã£o.

## 23/09/2026 â€” exportaÃ§Ã£o confirmada por POST (V-118)

- PDF e XLSX deixaram de usar `GET`; os botÃµes agora enviam `POST` com CSRF e um
  `GET` devolve 405 sem criar fotografia, arquivo ou auditoria.
- Os 17 testes dirigidos de exportaÃ§Ã£o e canal interno passaram. A revisÃ£o aplicou
  UI/UX Pro Max, Watermelon, referÃªncia Asana e Web Interface Guidelines.
- Playwright usou conta nÃ£o-demo e resposta sintÃ©tica: desktop e 375 px sem overflow,
  foco visÃ­vel, botÃµes com pelo menos 44Ã—44 px e download PDF com fotografia/hash
  persistidos. Navegador e servidor isolado foram encerrados.

## 23/09/2026 â€” fotografia persistida de exportaÃ§Ã£o (V-117)

- PDF e XLSX do Copiloto agora preservam uma fotografia criptografada e imutÃ¡vel do
  contrato enviado ao renderizador, junto de hashes do insumo e do arquivo.
- O registro carrega autor, empresa, resposta, formato e versÃ£o; evento de auditoria
  armazena somente hashes e contagem de evidÃªncias.
- As 17 provas dirigidas de exportaÃ§Ã£o e cliente interno passaram, assim como Ruff,
  MyPy, Django e verificaÃ§Ã£o de migraÃ§Ãµes. Ainda faltam Celery, rotaÃ§Ã£o do segredo e
  atualizaÃ§Ã£o compatÃ­vel da cadeia ExcelJS para produÃ§Ã£o. A regressÃ£o integral fechou
  com **836 aprovados e 2 ignorados** em 70,38 s.

# Registro de execuÃ§Ã£o da meta operacional

## 23/09/2026 â€” base agregada de folha (V-116)

- Fotografias de folha agora registram totais por empresa, competÃªncia e fonte,
  preservando o carÃ¡ter informado, documental, ERP ou oficial sem guardar PII de
  trabalhador.
- O comparador recusa empresa/competÃªncia incompatÃ­vel e torna lacunas explÃ­citas;
  testes, migraÃ§Ã£o e verificaÃ§Ãµes estÃ¡ticas passaram.
- A ficha de empresa passou a exibir as fotografias. A prova em desktop e celular
  usou dados sintÃ©ticos, sem overflow ou erros de console; navegador e servidor foram
  encerrados.
- A regressÃ£o completa fechou com **834 aprovados e 2 ignorados** em 71,10 s.
- A entrada local de fotografia passou a ser idempotente e auditÃ¡vel sem incluir
  valores de folha na trilha de eventos.
- ImportaÃ§Ã£o, interface, vÃ­nculo com atividades e fontes homologadas continuam
  pendentes.

## 23/09/2026 â€” autenticaÃ§Ã£o local Django â†’ renderizador (V-115)

- Django e Node exigem segredo compartilhado configurado; URL sem segredo, hash ou
  MIME invÃ¡lido e resposta indisponÃ­vel sÃ£o recusados sem fallback silencioso.
- O caminho completo local gerou XLSX com segredo fictÃ­cio em loopback. ServiÃ§o e
  listener foram encerrados ao fim da validaÃ§Ã£o.
- Ainda faltam evidÃªncia persistida, execuÃ§Ã£o Celery, rotaÃ§Ã£o de segredo e a correÃ§Ã£o
  compatÃ­vel da cadeia do ExcelJS antes de produÃ§Ã£o.

## 23/09/2026 â€” renderizaÃ§Ã£o local PDF/XLSX em JavaScript (V-114)

- O componente Node/TypeScript passou a separar a API loopback do motor que valida
  fotografias e gera SVG, PDF e XLSX. Filtros, versÃ£o, atualizaÃ§Ã£o, pendÃªncias e hash
  acompanham o resultado; o navegador do PDF nÃ£o tem acesso a rede e o XLSX trata
  texto iniciado por fÃ³rmula como texto.
- TypeScript, cinco testes do serviÃ§o, quatro testes do cliente interno e 11 testes de
  exportaÃ§Ã£o do Copiloto passaram.
  O Django sÃ³ usa o novo motor quando a URL interna for configurada; se essa operaÃ§Ã£o
  falhar, responde 503 em vez de alternar silenciosamente entre geradores. PDF e XLSX fictÃ­cios foram gerados e
  inspecionados localmente usando navegador jÃ¡ instalado, sem download de binÃ¡rios ou
  qualquer chamada externa.
- AutenticaÃ§Ã£o entre serviÃ§os, auditoria persistida e fila Celery ainda sÃ£o
  obrigatÃ³rias antes de ativar a URL interna em produÃ§Ã£o. A dependÃªncia transitiva vulnerÃ¡vel de ExcelJS
  impede liberar PDF/XLSX para produÃ§Ã£o nesta etapa.
- A regressÃ£o local completa fechou com **830 aprovados e 2 ignorados** em 70,51 s.

## 23/09/2026 â€” ficha da empresa com central operacional e Triagem (V-113)

- A ficha Ãºnica passou a reunir atividades e anexos de Triagem por empresa, sem
  contornar a autorizaÃ§Ã£o do mÃ³dulo nem modificar o resultado de nenhum fluxo.
- Em celular, as novas tabelas passam a cartÃµes com rÃ³tulos e aÃ§Ã£o contextual;
  desktop preserva a tabela compacta para leitura comparativa.
- 59 testes dirigidos passaram; a inspeÃ§Ã£o Playwright local em desktop/celular nÃ£o
  encontrou overflow horizontal, perda de foco ou erro de console.

## 23/09/2026 â€” fundamentos de fechamento, comercial, caixa e DRE (V-112)

- A conclusÃ£o pode exigir processamento fechado; a agregaÃ§Ã£o do fechamento mantÃ©m
  bloqueio, reabertura e indisponibilidade como situaÃ§Ãµes distintas.
- Raiz de CNPJ vÃ¡lida passou a identificar capacidade comercial; membros ativos e
  raÃ­zes ativas alimentam somente os limites jÃ¡ configurados.
- Caixa e DRE ganharam motores determinÃ­sticos, com dupla retenÃ§Ã£o bloqueada e contas
  nÃ£o mapeadas explÃ­citas. O serviÃ§o de relatÃ³rio JS compilou e gerou SVG local.
- O assistente de configuraÃ§Ã£o ganhou diagnÃ³stico que deixa explÃ­cito o que opera sem
  ERP e o que ainda depende de fonte, equipe ou limites. A inspeÃ§Ã£o visual ocorreu
  em desktop e celular, com foco visÃ­vel, sem overflow e console limpo.
- A regressÃ£o integral fechou com **823 aprovados e 2 ignorados** em 69,25 s; a prova
  dirigida das views do espaÃ§o de trabalho fechou com **58 aprovados** em 43,58 s.
- Nenhuma integraÃ§Ã£o externa, cobranÃ§a ou geraÃ§Ã£o PDF/XLSX produtiva foi ativada.

## 23/09/2026 â€” observaÃ§Ãµes e reabertura por fonte (V-111)

- Leitura de fonte passou a manter sucesso, falha, referÃªncia, versÃ£o, momento e
  estados retornados sem registrar conteÃºdo bruto desnecessÃ¡rio.
- RetificaÃ§Ã£o ou reabertura devolve uma atividade concluÃ­da para pendente, preservando
  a conclusÃ£o na trilha. Indisponibilidade mantÃ©m o Ãºltimo processamento conhecido.
- A tela de detalhe mostra a origem e atualizaÃ§Ã£o. A prova foi local, com dados
  fictÃ­cios; nenhuma integraÃ§Ã£o real foi acionada.

## 23/09/2026 â€” modelos e geraÃ§Ã£o mensal da central (V-110)

- Modelos de atividade passaram a ter periodicidade, prazo legal e interno explÃ­citos,
  tipo de comprovaÃ§Ã£o e versÃ£o. A atribuiÃ§Ã£o Ã© por empresa e responsÃ¡vel padrÃ£o, sem
  inferir que todas as filiais usam a mesma regra.
- A geraÃ§Ã£o mensal Ã© idempotente e armazena a versÃ£o aplicada na ocorrÃªncia. Uma
  revisÃ£o nÃ£o muda competÃªncias anteriores nem ativa uma nova empresa por efeito
  colateral. A administraÃ§Ã£o pode pausar e retomar atribuiÃ§Ãµes, com auditoria.
- ValidaÃ§Ã£o local: fluxo administrativo completo em desktop e celular, foco e tema
  escuro; 814 testes aprovados, 2 ignorados. Nenhum ERP, Serpro, e-mail, IA, cobranÃ§a
  ou transmissÃ£o real foi acionado. Limites e prova detalhada estÃ£o em V-110.

## 23/09/2026 â€” base da central operacional (V-109)

- Foram adicionados, sem reaproveitar Jornadas, modelos de atividade, evidÃªncia e evento imutÃ¡vel; a conclusÃ£o valida evidÃªncia e aceitaÃ§Ã£o de obrigaÃ§Ã£o quando aplicÃ¡vel.
- A central lista a carteira autorizada, tem filtros por empresa/Ã¡rea/situaÃ§Ã£o e um detalhe que permite comprovar, impedir ou concluir com trilha auditÃ¡vel. O acesso Ã© novamente conferido na API de cada operaÃ§Ã£o.
- A prova local cobriu o fluxo completo em 1440 px e 375 px, teclado inicial, tema escuro e console sem erros. NÃ£o houve fonte externa, custo, transmissÃ£o, documento real ou homologaÃ§Ã£o; os limites completos estÃ£o em V-109.

## 21/09/2026 â€” demonstraÃ§Ã£o isolada da ConciliaÃ§Ã£o revisada no navegador (V-099)

- Uma base SQLite temporÃ¡ria, migrada e semeada exclusivamente com dados
  fictÃ­cios permitiu abrir `/demo/`, a VisÃ£o geral e a ConciliaÃ§Ã£o sem tocar o
  banco local de desenvolvimento. A sessÃ£o declarou ausÃªncia de consulta
  externa e cobranÃ§a.
- Em 1440 Ã— 1000 e 390 Ã— 844, a ConciliaÃ§Ã£o nÃ£o apresentou overflow horizontal
  ou erros/avisos de console. O modal de importaÃ§Ã£o expÃ´s empresa, conta,
  origem, perÃ­odo, lote e limites, sem enviar arquivo.
- Servidor e aba temporÃ¡rios foram encerrados; a base e os artefatos fictÃ­cios
  foram movidos para a Lixeira de forma recuperÃ¡vel. A evidÃªncia nÃ£o cobre todos
  os perfis, teclado/foco completo, upload real, integraÃ§Ãµes ou homologaÃ§Ã£o.

## 21/09/2026 â€” PDF corrompido recusado antes da conciliaÃ§Ã£o (V-098)

- A validaÃ§Ã£o passou a abrir PDF e a verificar o limite de 500 pÃ¡ginas antes de
  persistir a fonte. Arquivo malformado retorna mensagem clara sem criar lote ou
  processamento invÃ¡lido; o caminho de OCR local continua disponÃ­vel quando o
  parser opcional nÃ£o estÃ¡ instalado.
- Foram aprovados 42 testes focados (um skip de OCR), Ruff e MyPy do serviÃ§o; a
  suÃ­te integral fechou com 784 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  OCR, arquivo real, ERP, integraÃ§Ã£o ou serviÃ§o externo.

## 21/09/2026 â€” XLSX corrompido recusado antes da conciliaÃ§Ã£o (V-097)

- A validaÃ§Ã£o de entrada passou a abrir XLSX antes de criar a fonte. Arquivo com
  extensÃ£o e assinatura compatÃ­veis, mas corrompido, Ã© rejeitado com mensagem
  clara, sem fonte, lote ou processamento persistido.
- A prÃ©via CSV passou a ler apenas as 51 linhas que exibe, sem materializar todo
  o conteÃºdo somente para cortar a amostra visual.
- Foram aprovados 41 testes focados (um skip de OCR), Ruff e MyPy do serviÃ§o; a
  suÃ­te integral fechou com 783 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  arquivo real, OCR, ERP, integraÃ§Ã£o ou serviÃ§o externo.

## 21/09/2026 â€” cÃ³digo operacional de Jornadas removido (V-096)

- Em complemento Ã  V-095 e conforme D-43, formulÃ¡rios, views e template
  operacionais Ã³rfÃ£os de Jornadas foram removidos. Enum, modelos, tabelas e
  migraÃ§Ãµes histÃ³ricos permaneceram intactos; nÃ£o houve migraÃ§Ã£o destrutiva.
- A busca de referÃªncias confirmou que nÃ£o hÃ¡ rota, vÃ­nculo de navegaÃ§Ã£o,
  formulÃ¡rio, view ou template ativo. O teste mantÃ©m as cinco rotas legadas
  como 404 em GET e POST e confirma a ausÃªncia do mÃ³dulo no catÃ¡logo.
- Foram aprovados 73 testes focados, Ruff, MyPy global, Django e migraÃ§Ãµes; a
  suÃ­te integral fechou com 781 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  cobranÃ§a, integraÃ§Ã£o ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 102 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” Jornadas removida do catÃ¡logo do produto (V-095)

- A definiÃ§Ã£o de Jornadas foi removida do catÃ¡logo efetivo da CICA em
  conformidade com D-43. Enum, tabelas e migraÃ§Ãµes ficaram preservados para
  histÃ³rico, sem rota, navegaÃ§Ã£o ou oferta acessÃ­vel.
- Os testes confirmaram as cinco rotas legadas como 404 para GET e POST, a
  ausÃªncia na navegaÃ§Ã£o e a ausÃªncia no catÃ¡logo, sem alterar contrato ou dado.
- Foram aprovados 73 testes focados, Ruff, MyPy global, Django e migraÃ§Ãµes; a
  suÃ­te integral fechou com 781 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  cobranÃ§a, integraÃ§Ã£o ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 101 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” pÃ¡ginas independentes na Caixa DTE (V-094)

- A paginaÃ§Ã£o de mensagens passou a preservar a pÃ¡gina do histÃ³rico DTE,
  filtros e empresa; o histÃ³rico jÃ¡ preservava a pÃ¡gina de mensagens. As duas
  listas nÃ£o se reiniciam mais ao navegar.
- O teste com 31 resultados DTE e 26 mensagens sintÃ©ticas confirmou a segunda
  pÃ¡gina e os vÃ­nculos de ida e volta de ambas, sem preparar, enviar ou cobrar
  consulta.
- Foram aprovados 10 testes focados, Ruff, MyPy global, Django e migraÃ§Ãµes; a
  suÃ­te integral fechou com 781 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  Serpro, arquivo, consumo, cobranÃ§a ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 99 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” fila OFX preserva o contexto da ConciliaÃ§Ã£o (V-093)

- A fila OFX Ã— DomÃ­nio passou a conservar pÃ¡ginas de Processamentos, Movimentos
  e ExportaÃ§Ãµes, alÃ©m de seus prÃ³prios filtros; percorrÃª-la nÃ£o reinicia as
  outras trÃªs Ã¡reas.
- O teste chegou Ã  terceira pÃ¡gina de 101 correspondÃªncias sintÃ©ticas com as
  demais pÃ¡ginas selecionadas e validou o retorno, sem importar, conciliar,
  reprocessar ou exportar arquivo.
- Foram aprovados 39 testes focados (um skip de OCR), Ruff, MyPy global, Django
  e migraÃ§Ãµes; a suÃ­te integral fechou com 781 testes, trÃªs skips e 11
  subtestes. NÃ£o houve ERP, arquivo, OCR real ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 99 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” pÃ¡ginas independentes na ConciliaÃ§Ã£o (V-092)

- A paginaÃ§Ã£o dos movimentos normalizados agora preserva as pÃ¡ginas abertas de
  Processamentos e ExportaÃ§Ãµes e o contexto da ConciliaÃ§Ã£o, sem deslocar uma
  trilha quando a outra Ã© percorrida.
- O teste com 21 processamentos, 21 exportaÃ§Ãµes e 51 movimentos sintÃ©ticos
  confirmou a segunda pÃ¡gina de cada Ã¡rea e o retorno do movimento, sem importar,
  confirmar, reprocessar ou exportar arquivo.
- Foram aprovados 39 testes focados (um skip de OCR), Ruff, MyPy global, Django
  e migraÃ§Ãµes; a suÃ­te integral fechou com 781 testes, trÃªs skips e 11
  subtestes. NÃ£o houve ERP, arquivo, OCR real ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 99 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” histÃ³rico de Triagem recuperÃ¡vel por pÃ¡gina (V-091)

- O detalhe de arquivo passou a paginar 20 eventos persistidos por vez, mostrar
  o total e manter ordem cronolÃ³gica e parÃ¢metros de retorno, sem ocultar
  evidÃªncia antiga nem carregar toda a trilha no detalhe.
- O teste com 21 eventos sintÃ©ticos confirmou as duas pÃ¡ginas, os vÃ­nculos de
  navegaÃ§Ã£o e os eventos dos extremos sem decidir, arquivar ou gerar arquivo.
  A demonstraÃ§Ã£o continua isolada por sessÃ£o e nÃ£o foi usada como prova visual
  de volume; nÃ£o houve autenticaÃ§Ã£o inserida no navegador.
- Foram aprovados 57 testes focados, Ruff, MyPy global, Django e migraÃ§Ãµes; a
  suÃ­te integral fechou com 781 testes, trÃªs skips e 11 subtestes. NÃ£o houve
  caixa, scanner, OCR, agente, serviÃ§o externo ou custo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 99 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” candidatos de conciliaÃ§Ã£o recuperÃ¡veis por pÃ¡gina (V-090)

- O detalhe de movimento nÃ£o limita mais a 50 os candidatos de conciliaÃ§Ã£o:
  percorre o recorte existente em pÃ¡ginas de 25 e informa o total avaliado,
  mantendo confirmaÃ§Ã£o humana e evidÃªncia obrigatÃ³ria.
- O teste com 51 candidatos sintÃ©ticos confirmou as trÃªs pÃ¡ginas; a sessÃ£o
  fictÃ­cia percorreu a segunda em 390 px, sem overflow horizontal ou erro de
  console. NÃ£o houve conciliaÃ§Ã£o confirmada, arquivo, ERP ou serviÃ§o externo.
- Foram aprovados 39 testes focados (um skip de OCR), Ruff, MyPy global, Django
  e migraÃ§Ãµes; a suÃ­te integral fechou com 780 testes, trÃªs skips e 11
  subtestes. O banco temporÃ¡rio foi movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final manteve `HEAD` e `origin/main` no mesmo commit (0/0), sem pull,
  commit ou push; as 98 alteraÃ§Ãµes locais foram preservadas.

## 21/09/2026 â€” acumulador NFS-e validado por empresa (V-089)

- A decisÃ£o da revisÃ£o NFS-e agora aceita somente cÃ³digo jÃ¡ cadastrado em regra
  vigente ou histÃ³rico observado da mesma empresa; cÃ³digos inexistentes e de
  outras empresas sÃ£o recusados, sem criar regra ou lanÃ§amento.
- Foram aprovados 95 testes focados, Ruff, MyPy global e a suÃ­te integral com
  779 testes, trÃªs skips e 11 subtestes. NÃ£o houve ADN, certificado, custo ou
  serviÃ§o externo; o banco temporÃ¡rio foi movido Ã  Lixeira de forma recuperÃ¡vel.
- A demonstraÃ§Ã£o fictÃ­cia confirmou a lista local de acumuladores na decisÃ£o
  NFS-e em desktop e 390 px, sem overflow horizontal nem erro de console; ela
  nÃ£o foi usada como prova de catÃ¡logo real. O fetch final manteve `HEAD` e
  `origin/main` no mesmo commit (0/0), sem pull, commit ou push.

## 21/09/2026 â€” atenÃ§Ã£o de egressÃ£o recuperÃ¡vel por pÃ¡gina (V-088)

- O detalhe do escritÃ³rio passou a paginar 20 tentativas Claude incertas e a
  exibir seu total, no lugar de ocultar protocolos antigos; os parÃ¢metros da
  tela permanecem nos vÃ­nculos entre pÃ¡ginas.
- O teste com 21 auditorias fictÃ­cias confirmou a segunda pÃ¡gina e o protocolo
  mais antigo sem chamar IA, liberar reserva ou alterar consumo. A inspeÃ§Ã£o
  visual autenticada nÃ£o foi automatizada para nÃ£o inserir credenciais.
- Foram aprovados 57 testes focados, Ruff, MyPy global e a suÃ­te integral com
  778 testes, trÃªs skips e 11 subtestes. NÃ£o houve provedor, custo ou serviÃ§o
  externo; o banco temporÃ¡rio foi movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 96 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” fechamentos adiados recuperÃ¡veis por pÃ¡gina (V-087)

- A configuraÃ§Ã£o da plataforma passou a paginar 30 fechamentos ainda adiados
  e a exibir seu total, no lugar de cortar a lista em 30 ocorrÃªncias; os
  parÃ¢metros da tela permanecem nos vÃ­nculos entre pÃ¡ginas.
- O teste com 31 escritÃ³rios e ocorrÃªncias fictÃ­cias confirmou a segunda pÃ¡gina
  sem executar fechamento, reserva, faturamento ou mudar contratos. A inspeÃ§Ã£o
  visual autenticada nÃ£o foi automatizada para nÃ£o inserir credenciais.
- Foram aprovados 65 testes focados, com um skip de concorrÃªncia PostgreSQL,
  Ruff, MyPy global e a suÃ­te integral com 777 testes, trÃªs skips e 11
  subtestes. NÃ£o houve Asaas, custo ou serviÃ§o externo; o banco temporÃ¡rio foi
  movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 96 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” histÃ³rico do Copiloto recuperÃ¡vel por pÃ¡gina (V-086)

- O histÃ³rico aberto do Copiloto passou a paginar 12 conversas e a exibir seu
  total, no lugar de ocultar todas as conversas anteriores; a conversa em foco
  e a pÃ¡gina continuam presentes nos vÃ­nculos entre as navegaÃ§Ãµes.
- O teste com 13 conversas fictÃ­cias confirmou a segunda pÃ¡gina e a seleÃ§Ã£o da
  conversa mais antiga sem enviar pergunta, criar mensagem ou chamar IA. A
  demonstraÃ§Ã£o vazia confirmou a superfÃ­cie mÃ³vel sem overflow ou erro de
  console, sem alegar volume visual.
- Foram aprovados 49 testes focados, Ruff, MyPy global e a suÃ­te integral com
  776 testes, trÃªs skips e 11 subtestes. NÃ£o houve runtime, fallback, egressÃ£o,
  custo ou serviÃ§o externo; o ambiente temporÃ¡rio foi encerrado e movido Ã 
  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 94 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” trilhas de ConciliaÃ§Ã£o recuperÃ¡veis (V-085)

- Processamentos e exportaÃ§Ãµes passaram a paginar 20 registros de forma
  independente, em vez dos cortes de 12 e 8, preservando os parÃ¢metros da tela
  e a outra trilha.
- O teste com 21 execuÃ§Ãµes e 21 exportaÃ§Ãµes fictÃ­cias confirmou a segunda pÃ¡gina
  de cada uma sem importar, reprocessar, exportar ou baixar arquivos. A
  demonstraÃ§Ã£o confirmou apenas as Ã¡reas mÃ³veis, sem overflow ou erro de console.
- Foram aprovados 93 testes focados, com um skip de OCR local, Ruff, MyPy global
  e a suÃ­te integral com 775 testes, trÃªs skips e 11 subtestes. NÃ£o houve ERP,
  arquivo real, custo ou serviÃ§o externo; o ambiente temporÃ¡rio foi encerrado e
  movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 91 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” histÃ³rico de importaÃ§Ãµes recuperÃ¡vel no onboarding (V-084)

- A Ã¡rea de onboarding passou a paginar 20 lotes de importaÃ§Ã£o e a exibir o
  total, no lugar do corte nos oito mais recentes; a fonte e a prÃ©via continuam
  presentes nos vÃ­nculos entre pÃ¡ginas.
- O teste com 21 lotes fictÃ­cios confirmou a segunda pÃ¡gina sem enviar,
  confirmar ou alterar arquivo. A demonstraÃ§Ã£o vazia confirmou a superfÃ­cie
  mÃ³vel sem overflow ou erro de console, sem alegar volume visual.
- Foram aprovados 57 testes focados, Ruff, MyPy global e a suÃ­te integral com
  774 testes, trÃªs skips e 11 subtestes. NÃ£o houve arquivo real, DomÃ­nio,
  agente, credencial, custo ou serviÃ§o externo; o ambiente temporÃ¡rio foi
  encerrado e movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 90 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” histÃ³rico DTE recuperÃ¡vel por pÃ¡gina prÃ³pria (V-083)

- O histÃ³rico de resultados da Caixa DTE passou a paginar 30 itens, informar o
  total e preservar a pÃ¡gina independente da fila de mensagens e os parÃ¢metros
  correntes da tela.
- O teste com 31 itens DTE fictÃ­cios confirmou a segunda pÃ¡gina sem preparar
  consulta, alterar resultado ou autorizaÃ§Ã£o. A demonstraÃ§Ã£o vazia confirmou a
  superfÃ­cie mÃ³vel sem overflow ou erro de console, sem alegar volume visual.
- Foram aprovados 75 testes focados, Ruff, MyPy global e a suÃ­te integral com
  773 testes, trÃªs skips e 11 subtestes. NÃ£o houve Serpro, certificado,
  consumo, cobranÃ§a, custo ou serviÃ§o externo; o ambiente temporÃ¡rio foi
  encerrado e movido Ã  Lixeira de forma recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 89 alteraÃ§Ãµes locais existentes foram preservadas
  antes deste registro.

## 21/09/2026 â€” histÃ³rico de cobranÃ§a manual recuperÃ¡vel (V-082)

- O console da plataforma passou a paginar as faturas internas em pÃ¡ginas de
  12, expondo o total sem ocultar competÃªncias antigas.
- O teste com 25 faturas sintÃ©ticas confirmou a pÃ¡gina 3 e o vÃ­nculo de retorno
  sem alterar valores, contratos ou status.
- Foram aprovados 41 testes focados, Ruff, MyPy global e a suÃ­te integral com
  772 testes, trÃªs skips e 11 subtestes. NÃ£o houve cobranÃ§a, Asaas, cartÃ£o,
  Pix, boleto ou serviÃ§o externo. A inspeÃ§Ã£o visual autenticada permanece
  pendente por nÃ£o inserir credenciais no navegador.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 87 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” Radar da Reforma recuperÃ¡vel por pÃ¡gina (V-081)

- A lista de alertas do Radar passou a paginar 50 registros, no lugar do corte
  nos 80 primeiros, mantendo termo, fonte e tema em cada retorno.
- O teste com 101 alertas sintÃ©ticos confirmou a terceira pÃ¡gina e os filtros.
  A demonstraÃ§Ã£o, que contÃ©m somente trÃªs exemplos, confirmou o filtro IBS e a
  apresentaÃ§Ã£o mÃ³vel, sem alegar visualizaÃ§Ã£o em volume.
- Foram aprovados 77 testes focados, Ruff, MyPy global e a suÃ­te integral com
  771 testes, trÃªs skips e 11 subtestes. NÃ£o houve coleta, URL oficial, ERP ou
  serviÃ§o externo; o ambiente temporÃ¡rio foi encerrado e movido Ã  Lixeira.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 85 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” auditoria de conciliaÃ§Ã£o recuperÃ¡vel por pÃ¡gina (V-080)

- A trilha de auditoria deixou de ocultar eventos depois dos primeiros 200:
  agora apresenta 100 por pÃ¡gina, total do filtro e navegaÃ§Ã£o que conserva a
  aÃ§Ã£o selecionada.
- O teste com 201 eventos e a demonstraÃ§Ã£o local temporÃ¡ria confirmaram a
  terceira pÃ¡gina e o retorno Ã  segunda; em 390 px nÃ£o houve overflow
  horizontal ou erro de console.
- Foram aprovados 90 testes focados, Ruff, MyPy global e a suÃ­te integral com
  770 testes, trÃªs skips e 11 subtestes. NÃ£o houve arquivo bancÃ¡rio, ERP,
  DomÃ­nio ou serviÃ§o externo; o ambiente temporÃ¡rio foi encerrado e movido Ã 
  Lixeira de modo recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 84 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” ficha da empresa com histÃ³ricos recuperÃ¡veis (V-079)

- A ficha passou a paginar documentos NFS-e, revisÃµes abertas e mensagens DTE
  em seÃ§Ãµes independentes de 20 registros, preservando o retorno Ã  carteira.
- O teste com 21 itens de cada tipo e a demonstraÃ§Ã£o temporÃ¡ria confirmaram a
  pÃ¡gina 2 das trÃªs seÃ§Ãµes; o retorno da DTE manteve as outras pÃ¡ginas. Em 390
  px nÃ£o houve overflow horizontal nem erro de console.
- Foram aprovados 72 testes focados, Ruff, MyPy global e a suÃ­te integral com
  769 testes, trÃªs skips e 11 subtestes. NÃ£o houve ADN, Serpro, A1 ou serviÃ§o
  externo; o ambiente temporÃ¡rio foi encerrado e movido Ã  Lixeira.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 83 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” cobertura de certificados recuperÃ¡vel (V-078)

- A lista de empresas sem certificado A1 vÃ¡lido passou a paginar 20 itens, sem
  interferir na paginaÃ§Ã£o da carteira de certificados; a navegaÃ§Ã£o preserva os
  parÃ¢metros de busca e situaÃ§Ã£o existentes.
- O teste com 21 empresas e a demonstraÃ§Ã£o temporÃ¡ria com 25 pendÃªncias
  confirmaram a segunda pÃ¡gina e o retorno Ã  primeira. Em 390 px nÃ£o houve
  overflow horizontal ou erro de console.
- Foram aprovados 70 testes focados, Ruff, MyPy global e a suÃ­te integral com
  768 testes, trÃªs skips e 11 subtestes. NÃ£o houve A1, ADN ou serviÃ§o externo;
  o ambiente temporÃ¡rio foi encerrado e movido Ã  Lixeira de modo recuperÃ¡vel.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 81 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” histÃ³rico de Parcelamentos recuperÃ¡vel (V-077)

- O histÃ³rico por empresa passou a paginar as operaÃ§Ãµes, em vez de cortar apÃ³s
  20 tentativas, preservando a empresa em foco na navegaÃ§Ã£o.
- A demonstraÃ§Ã£o temporÃ¡ria com 21 operaÃ§Ãµes fictÃ­cias percorreu as duas
  pÃ¡ginas e preservou o aviso de recuperaÃ§Ã£o para resultado incerto, sem erro
  de console. Foram aprovados 77 testes focados, Ruff, MyPy global e a suÃ­te
  integral com 767 testes, trÃªs skips e 11 subtestes.
- NÃ£o houve chamada PARCSN/Serpro; o ambiente temporÃ¡rio foi encerrado.
- ApÃ³s atualizar as referÃªncias remotas, `HEAD` permaneceu sincronizado com
  `origin/main` (0 Ã  frente, 0 atrÃ¡s); as 80 alteraÃ§Ãµes locais foram
  preservadas.

## 21/09/2026 â€” fila de conciliaÃ§Ã£o sem corte silencioso (V-076)

- A fila OFX Ã— DomÃ­nio passou a paginar 50 resultados, mantendo busca e
  situaÃ§Ã£o; a montagem de candidatos continua limitada Ã  pÃ¡gina apresentada.
- O teste autenticado criou 101 correspondÃªncias sem par, alcanÃ§ou a pÃ¡gina 3
  e manteve os filtros no retorno. A demonstraÃ§Ã£o possui somente duas linhas,
  portanto nÃ£o foi usada para alegar inspeÃ§Ã£o visual da paginaÃ§Ã£o em volume.
- Foram aprovados 95 testes focados, Ruff, MyPy global e a suÃ­te integral com
  766 testes, trÃªs skips e 11 subtestes, sem arquivo bancÃ¡rio ou serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 80 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” carteira de Parcelamentos por lote autorizado (V-075)

- A carteira deixou de ocultar empresas acima de 100 registros e agora pagina
  30 por pÃ¡gina, preservando a pesquisa.
- O seletor em massa passou a declarar o escopo da pÃ¡gina e cada pÃ¡gina respeita
  o limite de 30 empresas jÃ¡ validado pelo backend. A jornada com 101 empresas
  fictÃ­cias alcanÃ§ou a pÃ¡gina 4, retornou Ã  3 e nÃ£o apresentou erro de console.
- Foram aprovados 76 testes focados, Ruff, MyPy global e a suÃ­te integral com
  765 testes, trÃªs skips e 11 subtestes. NÃ£o houve Serpro, PARCSN, DomÃ­nio ou
  outro serviÃ§o externo; o ambiente temporÃ¡rio foi encerrado.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 78 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” carteira de guias sem corte silencioso (V-074)

- Guias/DCTFWeb passou a paginar listas maiores que 100 resultados, mantendo
  busca, situaÃ§Ã£o e vencimento ao navegar entre as pÃ¡ginas.
- A demonstraÃ§Ã£o temporÃ¡ria com 101 guias fictÃ­cias confirmou pÃ¡gina 2, retorno
  Ã  pÃ¡gina 1 e ausÃªncia de erros de console. Foram aprovados 88 testes focados,
  Ruff, MyPy global e a suÃ­te integral com 764 testes, trÃªs skips e 11
  subtestes.
- O banco e servidor locais de QA foram encerrados; o diretÃ³rio temporÃ¡rio foi
  movido de forma recuperÃ¡vel para a Lixeira. NÃ£o houve chamada Serpro,
  DCTFWeb, DomÃ­nio ou outro serviÃ§o externo.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push; as 76 alteraÃ§Ãµes locais existentes foram preservadas.

## 21/09/2026 â€” revisÃ£o NFS-e e carteira sem corte silencioso (V-073)

- O detalhe local passou a mostrar os fatos normalizados necessÃ¡rios Ã  decisÃ£o;
  a demonstraÃ§Ã£o os preenche como fictÃ­cios e mantÃ©m a referÃªncia da contraparte
  pseudonimizada.
- A carteira agora pagina mais de 100 documentos sem perder o filtro. A pÃ¡gina
  2 e o retorno Ã  pÃ¡gina 1 foram confirmados em celular no navegador interno,
  sem overflow ou erro de console. Foram aprovados 79 testes focados, Ruff,
  MyPy e a suÃ­te integral com 763 testes, trÃªs skips e 11 subtestes.
- O banco e servidor locais de QA foram encerrados; o diretÃ³rio temporÃ¡rio foi
  movido de forma recuperÃ¡vel para a Lixeira.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0), sem
  pull, commit ou push.

## 21/09/2026 â€” contrato do runtime de IA e guarda de fallback verificados (V-072)

- O runtime privado OpenAI-compatÃ­vel respondeu em teste com evidÃªncia compacta;
  uma resposta local nÃ£o acionou fallback nem criou egressÃ£o, mesmo com a rota
  externa configurada.
- A ausÃªncia de opt-in continuou bloqueando o provedor e registrando a negaÃ§Ã£o.
  Foram aprovados 73 testes, 3 subtestes, Ruff e MyPy global; o ambiente foi
  totalmente simulado, sem modelo ou provedor real.
- O fetch final manteve `HEAD` e `origin/main` no mesmo commit (0/0), sem pull,
  commit ou push; as alteraÃ§Ãµes locais foram preservadas.

## 21/09/2026 â€” mÃ³dulos fictÃ­cios e Copiloto validados visualmente (V-071)

- Guias, DTE, Parcelamentos, ConciliaÃ§Ã£o, Radar e Copiloto renderizaram na
  demonstraÃ§Ã£o, com aviso explÃ­cito e sem erro de console.
- O Copiloto exigiu empresa e apresentou resposta simulada com fontes marcadas
  como sintÃ©ticas, sem egressÃ£o ou chamada externa.

## 21/09/2026 â€” revisÃ£o fiscal e isolamento de console verificados (V-070)

- A fila e o detalhe NFS-e fictÃ­cios apresentaram contexto, hash, evidÃªncia,
  confianÃ§a, XML e decisÃ£o explÃ­cita com retorno Ã  fila.
- A sessÃ£o de demonstraÃ§Ã£o recebeu acesso restrito ao abrir o console Mewstack;
  nenhum erro de console foi observado. A inspeÃ§Ã£o do console autenticado segue
  pendente por nÃ£o inserir credenciais automaticamente.

## 21/09/2026 â€” auditoria visual pÃºblica e demonstraÃ§Ã£o fictÃ­cia (V-069)

- A home, cadastro, abas/FAQ, viewport mÃ³vel e console foram verificados no
  navegador interno com base temporÃ¡ria; nÃ£o houve overflow nem erro de console.
- A demonstraÃ§Ã£o isolada alcanÃ§ou dashboard e Triagem, onde o anexo em
  quarentena permaneceu explicitamente bloqueado para abertura e download.
- A auditoria Ã© parcial: o Mac bloqueado impediu automaÃ§Ã£o nativa e nÃ£o houve
  acesso a console, integraÃ§Ãµes, dados reais ou ambiente publicado.

## 21/09/2026 â€” view Hub integralmente tipada e regressÃ£o focada (V-068)

- Os contratos locais de conciliaÃ§Ã£o, Triagem, certificados, setup e tokens
  foram explicitados sem chamar serviÃ§os externos ou modificar fluxos.
- Ruff, MyPy da view e MyPy global passaram; 119 testes locais passaram, com
  um Ãºnico skip esperado de OCR em portuguÃªs. A suÃ­te integral repetiu 762
  testes aprovados, 3 skips conhecidos e 11 subtestes aprovados.
- O fetch final confirmou `HEAD` e `origin/main` no mesmo commit (0/0); as
  alteraÃ§Ãµes locais da execuÃ§Ã£o foram preservadas, sem commit ou push.

## 21/09/2026 â€” NFS-e e DCTFWeb da view Hub refinados (V-067)

- ColeÃ§Ãµes, contexto, nÃºmeros, UUID e cotaÃ§Ãµes receberam contratos explÃ­citos;
  20 testes NFS-e/DCTFWeb passaram sem integraÃ§Ã£o externa.

## 21/09/2026 â€” primeira seÃ§Ã£o da view do Hub tipada (V-066)

- DemonstraÃ§Ã£o, dashboard, convites, mÃ³dulo, despacho NFS-e e filtros receberam
  contratos explÃ­citos; 86 testes locais passaram sem alteraÃ§Ã£o de integraÃ§Ã£o.
- A dÃ­vida da view do Hub caiu a 114 erros; nenhuma homologaÃ§Ã£o externa foi
  realizada.

## 21/09/2026 â€” serviÃ§os, agente e interface de IA tipados (V-065)

- Reserva do Copiloto, API do agente e estado transitÃ³rio de entrega da
  interface receberam contratos explÃ­citos, sem persistir novos campos nem
  acionar fallback externo.
- Ruff, MyPy e 68 testes passaram. A dÃ­vida global ficou em 131 erros de uma
  Ãºnica view do Hub; curadoria e egressÃ£o real continuam pendentes.

## 21/09/2026 â€” operaÃ§Ãµes Integra e NFS-e tipadas (V-064)

- ServiÃ§os, tarefas, reserva entre livros, despacho pÃ³s-commit e validaÃ§Ã£o
  decimal NFS-e receberam contratos explÃ­citos, mantendo as integraÃ§Ãµes sem
  execuÃ§Ã£o real.
- Ruff, MyPy e 57 testes DTE/DCTFWeb/PARCSN/NFS-e passaram. A dÃ­vida global
  caiu a 143 erros em 4 arquivos; Serpro, ADN e DomÃ­nio seguem nÃ£o homologados.

## 21/09/2026 â€” regressÃ£o integral atualizada (V-063)

- Django, migraÃ§Ãµes, diff e suÃ­te integral foram reexecutados apÃ³s V-060â€“V-062:
  762 testes, 3 skips conhecidos e 11 subtestes passaram em 27,52 s. O fetch
  final confirmou `HEAD` e `origin/main` no mesmo commit (0/0).
- NÃ£o houve integraÃ§Ã£o externa. Os limites dos skips permanecem Playwright
  Python opcional, OCR local e concorrÃªncia PostgreSQL.

## 21/09/2026 â€” seguranÃ§a, multipart e acesso DTE tipados (V-062)

- Scanner/polÃ­tica receberam fluxo binÃ¡rio explÃ­cito; multipart separou campos e
  bytes; e navegaÃ§Ã£o/reserva DTE receberam contratos estÃ¡ticos de requisiÃ§Ã£o e
  consumo.
- Quarenta testes locais passaram com Ruff/MyPy; a dÃ­vida global caiu a 160
  erros em 7 arquivos. Nenhum scanner, DomÃ­nio, Serpro ou dado real foi usado.

## 21/09/2026 â€” plataforma administrativa tipada e retestada (V-061)

- Tarefa de competÃªncia, snapshot contratual, validaÃ§Ã£o de conteÃºdo de webhook
  e contrato HTTP legal receberam tipos explÃ­citos, preservando regras e dados
  comerciais existentes.
- Ruff, MyPy e 69 testes de plataforma passaram; a dÃ­vida global caiu a 168
  erros em 11 arquivos. Nenhuma cobranÃ§a, evento Asaas ou alteraÃ§Ã£o comercial
  foi realizada.

## 21/09/2026 â€” coletores e fila de Triagem tipados (V-060)

- Cursor Graph, conteÃºdo IMAP, fÃ¡brica de conexÃ£o e consulta elegÃ­vel da fila
  receberam contratos explÃ­citos, preservando as leituras e checkpoints locais.
- Ruff, MyPy e 22 testes de Graph, IMAP, retentativa, ingestÃ£o e tarefas
  passaram. A dÃ­vida global caiu a 172 erros em 15 arquivos, sem OAuth, DNS,
  caixa, antimalware ou destino real.

## 21/09/2026 â€” regressÃ£o integral e relatÃ³rios/sincronizaÃ§Ã£o tipados (V-058/V-059)

- A verificaÃ§Ã£o Django, migraÃ§Ãµes e suÃ­te integral passaram: 762 testes, 3
  skips e 11 subtestes. Os skips continuam sendo limitaÃ§Ãµes conhecidas de
  Playwright Python, OCR local e concorrÃªncia PostgreSQL.
- RelatÃ³rios XLSX/PDF e a normalizaÃ§Ã£o da sincronizaÃ§Ã£o bancÃ¡ria receberam
  contratos estÃ¡ticos explÃ­citos; 7 testes de sincronizaÃ§Ã£o passaram. NÃ£o hÃ¡
  teste especÃ­fico de exportaÃ§Ã£o no repositÃ³rio. A dÃ­vida MyPy caiu para 185
  erros em 18 arquivos, sem consulta DomÃ­nio ou geraÃ§Ã£o com dados reais.

## 21/09/2026 â€” gateway e comandos de IA tipados (V-057)

- Payload do gateway e interfaces de comandos passaram a ter tipos explÃ­citos.
  Trinta e dois testes de comandos, escopo e acesso de IA passaram sem chamada
  Anthropic; comandos de custo continuam bloqueados por aprovaÃ§Ã£o especÃ­fica.
- Ruff, MyPy e diff passaram; a dÃ­vida global caiu a 197 erros em 20 arquivos.
  Curadoria, egressÃ£o, treino e prova de artefato seguem pendentes.

## 21/09/2026 â€” configuraÃ§Ã£o de plataforma tipada e retestada (V-056)

- FormulÃ¡rios, persistÃªncia, usuÃ¡rio de auditoria e seleÃ§Ã£o de plano passaram a
  ter contratos estÃ¡ticos explÃ­citos. Pagamentos, notificaÃ§Ãµes e aprovaÃ§Ã£o de
  fallback foram retestados sem chamar fornecedores.
- Ruff, MyPy e 55 testes passaram, com um skip PostgreSQL; a dÃ­vida global caiu
  para 205 erros em 24 arquivos. Nenhuma credencial, SMTP, Claude, Serpro ou
  Asaas real foi utilizado.

## 21/09/2026 â€” coletor Gmail e ingestÃ£o tipados (V-055)

- Cursor, checkpoint, data inicial, base64 e caminho de blob receberam
  prÃ©-condiÃ§Ãµes explÃ­citas. Quatorze testes de ingestÃ£o/retentativa, Ruff e
  MyPy passaram; a dÃ­vida global reduziu a 291 erros em 28 arquivos.
- Nenhuma caixa Google, OAuth ou provedor foi acessado. A etapa 06 continua
  aguardando homologaÃ§Ãµes externas.

## 21/09/2026 â€” cliente IMAP local tipado (V-054)

- Socket e respostas IMAP receberam contratos explÃ­citos, preservando busca
  somente leitura sem charset. Doze testes de conexÃ£o/retentativa sintÃ©tica,
  Ruff e MyPy passaram; a dÃ­vida global caiu a 296 erros em 30 arquivos.
- Nenhuma caixa, credencial ou provedor foi acessado. A homologaÃ§Ã£o segue nas
  etapas 06 e 12.

## 21/09/2026 â€” livros de tokens e faturamento tipados (V-053)

- Medidores legado e de tokens foram separados explicitamente no fechamento;
  franquia/preÃ§o e usuÃ¡rio de aceite sÃ£o materializados antes da persistÃªncia.
  Vinte e dois testes passaram, com concorrÃªncia PostgreSQL mantida como skip.
- Ruff, MyPy e diff passaram nos mÃ³dulos; a dÃ­vida global reduziu a 300 erros em
  31 arquivos. NÃ£o houve cobranÃ§a, Asaas, preÃ§o novo ou pagamento real.

## 21/09/2026 â€” transporte de e-mail local tipado (V-052)

- O backend passou a declarar configuraÃ§Ã£o, SMTP e sequÃªncia de mensagens sem
  alterar o carregamento tardio do modelo. Ruff, MyPy e 33 testes de
  configuraÃ§Ã£o passaram; a dÃ­vida global reduziu para 311 erros em 33 arquivos.
- NÃ£o houve conexÃ£o SMTP/DNS/Brevo, segredo ou envio real. A homologaÃ§Ã£o segue
  exclusivamente na etapa 12 conforme D-77/D-78.

## 21/09/2026 â€” PARCSN e tarefas agendadas tipados (V-051)

- O parser local passou a validar explicitamente o expoente decimal e os
  inteiros do payload; o decorador de tarefa tem contrato de retorno completo.
  Vinte testes de PARCSN/operaÃ§Ãµes passaram sem transporte Serpro.
- Ruff, MyPy e diff passaram nos mÃ³dulos; a dÃ­vida global chegou a 316 erros em
  34 arquivos. Credenciais, representaÃ§Ã£o, custo e prova Serpro seguem abertas.

## 21/09/2026 â€” limites de entrada da importaÃ§Ã£o explicitados (V-050)

- A prÃ©via local exige nome de arquivo antes de persistir e usa esse valor
  validado nos fluxos tabular e de backup; o mapa de capacidades foi tipado.
  NÃ£o houve arquivo ou backup real.
- Ruff e 57 testes do Hub passaram; o MyPy global caiu a 328 ocorrÃªncias. A
  tentativa de isolaÃ§Ã£o de imports expÃ´s erro interno do MyPy/django-stubs, nÃ£o
  mascarado como aprovaÃ§Ã£o. A etapa 09 continua sem layout/ERP/OCR homologado.

## 21/09/2026 â€” serviÃ§o de conciliaÃ§Ã£o tipado e retestado (V-049)

- Foram explicitados contratos locais de parser, checkpoint, armazenamento,
  relaÃ§Ãµes opcionais e regra de faixa, preservando a recusa de dados invÃ¡lidos.
  Bibliotecas de XLSX/PDF seguem sem stubs, com exceÃ§Ã£o limitada aos imports.
- Ruff e MyPy do serviÃ§o, 35 testes de conciliaÃ§Ã£o (um skip de OCR), Django,
  migraÃ§Ãµes e diff passaram. MyPy global caiu para 334 erros em 38 arquivos.
- NÃ£o houve ERP, arquivo real, OCR disponÃ­vel, fonte Radar ou exportaÃ§Ã£o
  homologada; a etapa 09 continua aberta por esses requisitos.

## 21/09/2026 â€” formulÃ¡rios de contrataÃ§Ã£o retestados (V-048)

- Ajustadas fronteiras de tipos de `LeadForm`, plano e proposta de tokens sem
  mudar preÃ§o, contrato, consumo ou cobranÃ§a. A suÃ­te focada aprovou 26 testes,
  com um skip de concorrÃªncia reservado ao PostgreSQL.
- Ruff, MyPy e diff passaram; MyPy global passou a 348 erros em 39 arquivos.
  NÃ£o houve chamada CNPJ, Asaas, criaÃ§Ã£o de cobranÃ§a ou qualquer custo.

## 21/09/2026 â€” formulÃ¡rios do Hub e cache CNPJ tipados (V-047)

- FormulÃ¡rios de escopo, importaÃ§Ã£o e conciliaÃ§Ã£o receberam tipos seguros para
  escolhas dinÃ¢micas, modelos, widgets e validaÃ§Ãµes. ReferÃªncias genÃ©ricas de
  Django sÃ£o adiadas para nÃ£o tentar subscrever classes em execuÃ§Ã£o.
- A suÃ­te de conciliaÃ§Ã£o aprovou 35 testes, com um skip esperado por OCR local;
  Ruff, MyPy, Django, migraÃ§Ãµes e diff passaram. O cache de CNPJ tambÃ©m sÃ³
  reutiliza dicionÃ¡rio de textos e nÃ£o chamou a fonte externa.
- A dÃ­vida MyPy global reduziu para 356 ocorrÃªncias em 40 arquivos. OCR,
  layouts, ERP, Radar, fontes e homologaÃ§Ãµes continuam fora desta evidÃªncia.

## 21/09/2026 â€” prÃ©-condiÃ§Ãµes de serviÃ§o da Triagem explicitadas (V-046)

- As verificaÃ§Ãµes jÃ¡ esperadas pelo serviÃ§o foram tornadas explÃ­citas para os
  tipos: relaÃ§Ãµes de empresa/tipo, nome e tamanho do upload, caminho interno e
  stream binÃ¡rio. NÃ£o houve mudanÃ§a de fluxo, regra de seguranÃ§a, banco,
  provedor, arquivo real ou migraÃ§Ã£o.
- Ruff e MyPy passaram no serviÃ§o; 35 testes de domÃ­nio, ingestÃ£o e agente
  Windows passaram em 7,47 s. Django, dry-run de migraÃ§Ãµes e diff passaram.
  A linha de base global reduziu para 399 erros em 42 arquivos.

## 21/09/2026 â€” formulÃ¡rios da Triagem tipados sem mudanÃ§a funcional (V-045)

- Foram eliminadas 127 ocorrÃªncias MyPy dos seis formulÃ¡rios. As fronteiras
  dinÃ¢micas do Django foram tipadas com precisÃ£o pragmÃ¡tica, os campos de
  empresa/documento ganharam tipos de modelo explÃ­citos e o tratamento de data
  preserva a validaÃ§Ã£o existente.
- Ruff e MyPy passaram nos mÃ³dulos alterados; 51 testes de polÃ­tica, IMAP,
  domÃ­nio e ingestÃ£o sintÃ©tica passaram em 14,77 s, e `git diff --check` ficou limpo. MyPy global
  reduziu de 535 erros em 46 arquivos para 408 em 43 arquivos.
- NÃ£o houve modificaÃ§Ã£o de tela, fluxo, banco, provedor, caixa real, destino ou
  migraÃ§Ã£o. A etapa 06 continua aberta pelas dependÃªncias Q-12 a Q-25/Q-31 e
  pela homologaÃ§Ã£o externa.

## 21/09/2026 â€” diagnÃ³stico global e primeiro lote de tipos da Triagem (V-044)

- A auditoria `uv run mypy .` achou 535 ocorrÃªncias em 46 arquivos. O nÃºmero Ã©
  uma linha de base de dÃ­vida tÃ©cnica, nÃ£o uma validaÃ§Ã£o verde nem um bloqueio
  de funcionamento local.
- O primeiro lote eliminou a divergÃªncia entre enum e chave de texto no mapa de
  apresentaÃ§Ã£o de caixas e tornou explÃ­cita a ausÃªncia de stubs de `defusedxml`.
  NÃ£o houve mudanÃ§a de fluxo, banco, provedor, dado operacional ou migraÃ§Ã£o.
- Ruff e MyPy passaram nos dois mÃ³dulos; 44 testes de polÃ­tica, domÃ­nio e
  ingestÃ£o de e-mail passaram em 7,12 s, e o diff nÃ£o tem espaÃ§o invÃ¡lido.
  A retomada segura Ã© reduzir a dÃ­vida em lotes revisÃ¡veis, preservando o
  diagnÃ³stico global atÃ© que cada mÃ³dulo tenha evidÃªncia prÃ³pria.

## 21/09/2026 â€” qualidade de tipos local (V-043)

- Corrigidas as 21 ocorrÃªncias MyPy encontradas durante V-042 em armazenamento
  privado da Triagem, validaÃ§Ã£o OAuth, caminho privado de conciliaÃ§Ã£o e modelos
  de livros de tokens. As alteraÃ§Ãµes preservam as assinaturas Django e nÃ£o
  mudam regra de negÃ³cio, migraÃ§Ã£o, provedor ou dado operacional.
- MyPy e Ruff passaram nos seis mÃ³dulos envolvidos. Django, dry-run de
  migraÃ§Ãµes e diff tambÃ©m passaram; 125 testes focados (um skip de OCR) e trÃªs
  subtestes cobriram Triagem, conciliaÃ§Ã£o, cobranÃ§a e IA.
- A suÃ­te integral iniciada posteriormente excedeu a janela de captura da
  sessÃ£o, sem resumo recuperÃ¡vel; ela nÃ£o Ã© apresentada como aprovaÃ§Ã£o. NÃ£o
  restou processo Pytest e `lastfailed` estava vazio. O ponto de retomada Ã©
  repetir a suÃ­te integral em terminal com captura persistente antes de usar
  esta alteraÃ§Ã£o como revalidaÃ§Ã£o global.

## 21/09/2026 â€” etapa 05: gate de identificadores pessoais no manifesto (V-042)

- D-94 formalizou o controle local: CPF, CNPJ ou e-mail reconhecÃ­vel em
  pergunta, resposta ou referÃªncia bloqueia o manifesto de treino e avaliaÃ§Ã£o
  antes de qualquer gravaÃ§Ã£o. O registro nÃ£o Ã© mascarado automaticamente; a
  anonimizaÃ§Ã£o exige revisÃ£o humana para preservar seu sentido contÃ¡bil.
- O comando de exportaÃ§Ã£o transforma a recusa em erro controlado e nÃ£o cria o
  JSONL. D-95 acrescentou criaÃ§Ã£o exclusiva: ele tambÃ©m recusa sobrescrever um
  artefato existente. Testes cobrem os trÃªs locais possÃ­veis do identificador,
  a ausÃªncia de artefato apÃ³s a falha e a preservaÃ§Ã£o do arquivo jÃ¡ existente.
- Ruff, Django, dry-run de migraÃ§Ãµes e 39 testes focados/3 subtestes passaram.
  A suÃ­te integral fechou com 762 aprovados, 3 skips esperados e 11 subtestes.
  NÃ£o houve egressÃ£o, Claude, dado de cliente, modelo, treino, GPU, custo ou
  deploy. A etapa 05 segue em andamento por curadoria, corpus e aprovaÃ§Ãµes
  Q-08/Q-09/Q-11/Q-34. MyPy nÃ£o fechou: a execuÃ§Ã£o a partir de `src/` reportou
  21 erros em quatro mÃ³dulos nÃ£o alterados (`triage`, `hub` e `platform`), que
  ficam registrados como dÃ­vida tÃ©cnica separada.

## 21/09/2026 â€” anÃ¡lise integral, etapa 04 e comparaÃ§Ã£o com GitHub (V-041)

- A documentaÃ§Ã£o canÃ´nica, o inventÃ¡rio, a matriz de evidÃªncias e o cÃ³digo
  atual foram confrontados. O produto permanece um SaaS multiempresa da
  Mewstack com agente Windows e mÃ³dulos operacionais; a condiÃ§Ã£o de venda
  continua sendo operaÃ§Ã£o verificÃ¡vel e recuperÃ¡vel, nÃ£o a existÃªncia de tela
  ou teste isolado.
- A prÃ³xima etapa do plano continua sendo Siescon. A preparaÃ§Ã£o correta jÃ¡
  modela o destino, mas o registro de adaptadores contÃ©m apenas DomÃ­nio; pedir
  Siescon Ã© recusado antes de ler lanÃ§amentos ou criar arquivo. NÃ£o foi criado
  SQL, endpoint, credencial ou layout especulativo. Q-33 continua exigindo
  versÃ£o/banco/mÃ©todo de leitura, schema, chave empresarial/cursor, ambiente e
  layout de importaÃ§Ã£o por canal seguro.
- Ruff, Django, dry-run de migraÃ§Ãµes, 35 testes focados (1 skip de OCR) e a
  suÃ­te completa (759 aprovados, 3 skips e 8 subtestes) passaram. Nenhuma
  integraÃ§Ã£o externa foi executada. `git fetch origin --prune` e a comparaÃ§Ã£o
  `HEAD...origin/main` retornaram 0 commits de cada lado; nÃ£o havia mudanÃ§a do
  GitHub a trazer.
- A etapa 04 fica em andamento e bloqueada, nÃ£o concluÃ­da. ApÃ³s receber o
  contrato Q-33, revisar o material antes de escrever adaptador, entÃ£o validar
  leitura idempotente e exportaÃ§Ã£o importada/conferida no ambiente autorizado.

## 20/09/2026 â€” etapa 11: pausa da auditoria local de interaÃ§Ã£o

- A continuidade segura selecionada foi a auditoria local de teclado, foco e
  estados de erro/vazio, em servidor descartÃ¡vel com SQLite e egressÃ£o externa
  bloqueada. O servidor e a aba de demonstraÃ§Ã£o foram encerrados ao parar.
- A regressÃ£o automatizada existente nÃ£o pÃ´de ser executada porque o pacote
  Node `playwright` nÃ£o estÃ¡ instalado neste checkout. A inspeÃ§Ã£o com navegador
  nativo tambÃ©m nÃ£o iniciou: o aplicativo Codex aguarda a concessÃ£o Ãºnica de
  Acessibilidade e GravaÃ§Ã£o de Tela. NÃ£o foram inferidos resultados de UI.
- Ponto de retomada: apÃ³s essa permissÃ£o, executar as jornadas sintÃ©ticas de
  teclado/foco/erro/vazio da etapa 11 e registrar apenas os estados de fato
  observados. NÃ£o hÃ¡ alteraÃ§Ã£o de cÃ³digo, configuraÃ§Ã£o, dados ou provedor neste
  registro.

## 20/09/2026 â€” etapa 10: contrato local do cliente Asaas (V-040)

- Implementado `apps.platform.asaas` com ambientes explÃ­citos, chave e
  transporte injetados, consulta por `externalReference`, criaÃ§Ã£o de cliente e
  cobranÃ§a avulsa sem dados de cartÃ£o. Falha ou retorno incerto nÃ£o faz nova
  tentativa automÃ¡tica de `POST`.
- `uv run pytest tests/test_asaas_client.py tests/test_platform_billing.py tests/test_platform_payments.py tests/test_token_billing.py tests/test_cica_contract_mfa.py tests/test_cica_operation_access.py -q` fechou com 49 aprovados e um skip de concorrÃªncia exclusivo do PostgreSQL. Ruff, Django, dry-run de migraÃ§Ãµes e diff passaram.
- A revalidaÃ§Ã£o integral fechou com 759 aprovados, 3 ignorados e 8 subtestes em
  28,99 s; os skips sÃ£o Playwright Python opcional, OCR portuguÃªs ausente e a
  concorrÃªncia de locks jÃ¡ coberta em PostgreSQL histÃ³rico.
- O contrato foi conferido na documentaÃ§Ã£o oficial Asaas e nÃ£o fez conexÃ£o,
  usou chave real, alterou configuraÃ§Ã£o ou criou objeto no provedor. Ainda falta
  orquestrar dados comerciais, cliente e `PaymentAttempt`, alÃ©m da homologaÃ§Ã£o
  autorizada de Pix, boleto, cartÃ£o e eventos na etapa 12.

## 19/09/2026 â€” etapa 11: inspeÃ§Ã£o local de jornadas e interfaces (V-039)

- Em servidor isolado com banco, mÃ­dia e massa sintÃ©ticos, 14 caminhos da Ã¡rea
  de trabalho foram verificados em desktop e 390 Ã— 844: cada um exibiu um `h1`,
  nÃ£o apresentou overflow horizontal nem campo visÃ­vel sem rÃ³tulo na checagem
  DOM. A Triagem fictÃ­cia percorreu fila, revisÃ£o, preparo e arquivamento
  privado na sessÃ£o; o console nÃ£o reportou erro.
- 77 testes de workspace, demonstraÃ§Ã£o e autenticaÃ§Ã£o passaram; um teste
  Playwright Python opcional foi ignorado porque o navegador interativo local
  foi usado nesta auditoria. Ruff, Django, migraÃ§Ãµes em dry-run e diff passaram.
- A inspeÃ§Ã£o nÃ£o cobre todas as Ã¡reas pÃºblicas, console, perfis, teclado/foco,
  contraste, carga/erro/vazio nem tarefas externas. Etapa em andamento; nÃ£o hÃ¡
  alegaÃ§Ã£o de aceite integrado ou aderÃªncia comercial final.

## 19/09/2026 â€” etapa 06: Triagem de Arquivos local (V-038)

- Revalidados quarentena privada, idempotÃªncia por entrega, cursor/leitura
  incremental simulados, bloqueio de binÃ¡rio nÃ£o verificado, scan/formato,
  revisÃ£o, cÃ³pia interna com hash e protocolo de agente Windows com escopo,
  hash, falha recuperÃ¡vel e repetiÃ§Ã£o. Nenhuma confirmaÃ§Ã£o ocorre sÃ³ pela
  intenÃ§Ã£o de arquivar.
- 72 testes de domÃ­nio e seis subtestes de protocolo Windows passaram; seis
  testes de interface/demo cobriram escopo de empresa, fila, bloqueio de arquivo
  nÃ£o verificado, cÃ³pia privada e isolamento por sessÃ£o. Ruff, Django,
  migraÃ§Ãµes em dry-run e diff passaram.
- Nenhuma caixa, OAuth, ClamAV, agente Windows, arquivo de cliente ou pasta
  real foi usada. Q-12â€“Q-25/Q-31, regras de catÃ¡logo/retenÃ§Ã£o/checklist e o
  piloto com prova no destino seguem pendentes; a etapa fica em andamento.

## 19/09/2026 â€” etapa 09: ConciliaÃ§Ã£o e Radar locais (V-037)

- Revalidado o processamento local de OFX/CSV/XLSX/PDF, hash e reimportaÃ§Ã£o,
  mapeamento, contas, movimentos, lanÃ§amentos equilibrados, evidÃªncia de
  conciliaÃ§Ã£o, exportaÃ§Ã£o/reexportaÃ§Ã£o auditÃ¡vel e retomada de execuÃ§Ã£o. A
  ambiguidade nÃ£o Ã© confirmada sÃ³ por data e valor.
- O Radar preserva fontes oficiais prÃ©-definidas, origem, atualizaÃ§Ã£o
  idempotente e falha isolada por fonte; a interface nÃ£o mostra o erro bruto.
  As fontes foram substituÃ­das por respostas controladas nos testes, portanto
  nÃ£o hÃ¡ alegaÃ§Ã£o de disponibilidade operacional.
- 46 testes de domÃ­nio passaram; o cenÃ¡rio de OCR em portuguÃªs foi ignorado
  porque Tesseract/modelo local nÃ£o existe. Quatro testes de interface/demo,
  Ruff, Django, dry-run de migraÃ§Ãµes e diff passaram. Sem dado de cliente,
  arquivo real, ERP, HTTP externo, custo ou deploy.
- Layouts aprovados, corpus/volume PostgreSQL, OCR, amostra de D-73, importaÃ§Ã£o
  conferida no destino e fontes reais do Radar continuam necessÃ¡rios. A etapa
  fica em andamento.

## 19/09/2026 â€” anÃ¡lise auditÃ¡vel de conclusÃ£o (V-036)

- Criada a matriz de evidÃªncias que liga as 14 etapas ao maior nÃ­vel provado, Ã s validaÃ§Ãµes e aos bloqueios concretos. O documento torna explÃ­cita a diferenÃ§a entre implementaÃ§Ã£o, validaÃ§Ã£o local, homologaÃ§Ã£o e venda.
- A matriz foi vinculada ao plano mestre e ao Ã­ndice de planejamento. A checagem de diff, Django e migraÃ§Ãµes passou; nÃ£o houve acesso externo, alteraÃ§Ã£o de ambiente ou custo.
- A anÃ¡lise mantÃ©m Q-33 como primeiro bloqueio de sequÃªncia e nÃ£o reclassifica nenhuma etapa incompleta como concluÃ­da.

## 19/09/2026 â€” etapa 07: demonstraÃ§Ã£o NFS-e local (V-035)

- Reconciliado o checklist com o comportamento que jÃ¡ existia desde V-005: ZIP fictÃ­cio por empresa, carteira inteira, manifesto de classificaÃ§Ãµes, filtro exclusivo por competÃªncia/emissÃ£o e atualizaÃ§Ã£o visual de acumulador permanecem restritos Ã  demonstraÃ§Ã£o e nÃ£o gravam decisÃ£o fiscal.
- Reexecutados 4 testes focados de NFS-e e a inspeÃ§Ã£o interativa da demonstraÃ§Ã£o criada em SQLite temporÃ¡rio. Datas DD/MM/AAAA foram normalizadas, o intervalo de setembro retornou os 24 itens da carteira, o acumulador manual transitou para 100% e a limpeza restaurou TransitÃ³ria a 0%; console sem erros.
- O banco e a conta temporÃ¡rios foram descartados apÃ³s a inspeÃ§Ã£o. Nenhum certificado, ADN, XML real, dado de cliente, pasta Windows ou provedor externo foi utilizado. A coleta e a homologaÃ§Ã£o fiscal seguem pendentes na etapa 07.

## 19/09/2026 â€” etapa 08: Central Integra Contador local (V-034)

- O checkout implementa DTE, DCTFWeb e PARCSN sob as decisÃµes D-38â€“D-42, com seleÃ§Ã£o de empresas aptas, autorizaÃ§Ã£o especÃ­fica de ciÃªncia, paginaÃ§Ã£o, cotaÃ§Ã£o/reserva/liquidaÃ§Ã£o e documento persistido. O transporte incerto nÃ£o Ã© repetido automaticamente.
- `uv run pytest tests/test_dte.py tests/test_dte_access.py tests/test_dte_dispatch.py tests/test_integra_client.py tests/test_integra_dctfweb.py tests/test_integra_parcelamento.py tests/test_parcelamento_operations.py -q`: 63 aprovados em 13,98 s. Ruff dos mÃ³dulos e testes envolvidos passou.
- NÃ£o houve configuraÃ§Ã£o de segredo, credencial, certificado, representaÃ§Ã£o, consulta, ciÃªncia DTE, declaraÃ§Ã£o, guia ou DAS real. O piloto Serpro, contrato/ambiente Q-28 e autorizaÃ§Ã£o de custo continuam obrigatÃ³rios; Q-36 mantÃ©m PARCSN como recorte Ãºnico.

## 19/09/2026 â€” etapa 10: controles locais de contrataÃ§Ã£o e cobranÃ§a (V-033)

- Auditoria confirmou que D-76/D-79 resolveram as regras Q-01â€“Q-06. O checkout separa contrato manual e Asaas, mede tokens inteiros por mÃ³dulo, reserva/liquida consumo de modo idempotente e fecha fatura por competÃªncia com preÃ§o congelado.
- `uv run pytest tests/test_platform_billing.py tests/test_platform_payments.py tests/test_token_billing.py tests/test_cica_contract_mfa.py tests/test_cica_operation_access.py -q`: 44 aprovados e 1 skip de concorrÃªncia PostgreSQL coberta em evidÃªncia histÃ³rica. Ruff dos arquivos de plataforma passou.
- NÃ£o houve conta, sandbox, credencial, cliente, cobranÃ§a, Pix, boleto, cartÃ£o ou webhook Asaas real. O cliente de criaÃ§Ã£o/operaÃ§Ã£o Asaas ainda nÃ£o existe; Q-08 e o ambiente Q-28 continuam bloqueando a homologaÃ§Ã£o.

## 19/09/2026 â€” etapa 05: escopo de conhecimento e treinamento (V-032)

- D-89 formalizou a estrutura tÃ©cnica de Ã¡rea (`geral`, contÃ¡bil, fiscal ou folha), empresa e perÃ­odo para fontes e exemplos. Registros existentes recebem o padrÃ£o geral; nÃ£o houve reclassificaÃ§Ã£o, exportaÃ§Ã£o ou exposiÃ§Ã£o de conteÃºdo.
- Fontes de uma empresa sÃ³ podem pertencer ao mesmo escritÃ³rio. A recuperaÃ§Ã£o por empresa recebe apenas suas fontes e as globais do escritÃ³rio, priorizando as especÃ­ficas; o contexto sem empresa exclui fontes de qualquer empresa. O manifesto QLoRA guarda esses metadados para manter sua proveniÃªncia auditÃ¡vel, mas o runner continua treinando somente com pergunta, resposta e fontes aprovadas.
- D-90 acrescentou modelo base, versÃ£o e hashes de manifesto/artefato Ã s avaliaÃ§Ãµes e versÃµes locais. Quando uma versÃ£o declara artefato, a publicaÃ§Ã£o recusa qualquer avaliaÃ§Ã£o com proveniÃªncia diferente; registros legados continuam legÃ­veis sem alegar vÃ­nculo. Vinte testes focados passaram.
- D-91 separou exemplos validados entre treino e avaliaÃ§Ã£o. O exportador seleciona um conjunto por vez, o hash da avaliaÃ§Ã£o Ã© registrado junto da avaliaÃ§Ã£o do adaptador e o runner QLoRA recusa o conjunto de avaliaÃ§Ã£o. Trinta e quatro testes focados passaram.
- D-92 adicionou retorno auditado de versÃ£o local: uma versÃ£o anterior sÃ³ Ã© reativada com avaliaÃ§Ã£o aprovada e proveniÃªncia compatÃ­vel, sem novo treino. Dezessete testes focados de publicaÃ§Ã£o/retorno passaram.
- `ruff` focado, migraÃ§Ãµes em dry-run e 26 testes de recuperaÃ§Ã£o, treinamento e runner passaram; a revalidaÃ§Ã£o integral fechou em 754 aprovados, 3 ignorados e 8 subtestes. NÃ£o houve chamada Claude, curadoria externa, modelo baixado, treino, GPU, publicaÃ§Ã£o ou custo. GovernanÃ§a de egressÃ£o e curadoria continuam em Q-08/Q-09/Q-11/Q-34.

## 19/09/2026 â€” anÃ¡lise integral e continuidade da etapa 04 (V-031)

- Revisados plano mestre, decisÃµes, validaÃ§Ãµes, inventÃ¡rio, documentaÃ§Ã£o de produto/tÃ©cnica, etapas e checkout. A anÃ¡lise consolidada registra objetivo, arquitetura, capacidades e limites em [analise-projeto-2026-09-19.md](analise-projeto-2026-09-19.md).
- A etapa 04 continua sendo o prÃ³ximo trabalho habilitado, mas nÃ£o pode receber adaptador Siescon sem o contrato Q-33. O material necessÃ¡rio Ã© versÃ£o/banco/mecanismo de leitura, ambiente e revogaÃ§Ã£o, schema/campos autorizados, identificador/cursor de empresa e layout de exportaÃ§Ã£o/importaÃ§Ã£o por canal seguro. NÃ£o houve conexÃ£o, solicitaÃ§Ã£o de segredo, leitura de dados ou arquivo fictÃ­cio Siescon.
- A estaÃ§Ã£o macOS recriou `.venv/` ignorado pelo Git com `uv sync --locked --all-extras`. A revalidaÃ§Ã£o encontrou 16 E501 e os corrigiu apenas com quebras de linha nos fluxos jÃ¡ existentes do agente e destino Windows. A primeira suÃ­te integral expÃ´s que o modo de biblioteca interna apagava o padrÃ£o de pastas Windows; o formulÃ¡rio passou a preservÃ¡-lo. Ruff, Django, dry-run de migraÃ§Ãµes e a suÃ­te integral passaram com 747 aprovados, 3 ignorados e 8 subtestes. V-031 contÃ©m os comandos e limites.
- Corrigidos os ponteiros vigentes que ainda apresentavam o escopo histÃ³rico da etapa 00 ou a etapa 01 como prÃ³ximo trabalho. NÃ£o foram alterados documentos histÃ³ricos nem inferidas regras de produto.

## 18/09/2026 â€” etapa 02: auditoria inicial de acesso e administraÃ§Ã£o

Etapa iniciada apÃ³s a conclusÃ£o tÃ©cnica da etapa 01. Auditoria local localizou cadastro, recuperaÃ§Ã£o, convite, MFA, escopo, contrato/teste, isolamento e console jÃ¡ implementados. A suÃ­te especÃ­fica fechou com 83 aprovados em 54,47 s (V-007). NÃ£o houve envio de e-mail, alteraÃ§Ã£o de cobranÃ§a nem integraÃ§Ã£o externa. Q-01â€“Q-06/Q-29 continuam condicionando as regras comerciais e a homologaÃ§Ã£o de e-mail; etapa segue aberta.

Cadastro inspecionado por Playwright em desktop e mÃ³vel: sem overflow, foco visÃ­vel e console limpo; sessÃµes fechadas. UI/UX Pro Max, Watermelon, referÃªncias SaaSFrame e Web Interface Guidelines aplicados conforme V-007. Sem mudanÃ§a de UI nesta auditoria.

D-76 aprovou as regras documentadas para implementaÃ§Ã£o e definiu `suporte@mewstack.com.br`. Implementados e-mails HTML de confirmaÃ§Ã£o, convite e recuperaÃ§Ã£o com texto de reserva; 62 testes e Ruff passaram (V-008). D-77 transferiu SMTP real, DNS e homologaÃ§Ã£o de entrega para a etapa 12; nenhum envio foi feito nesta fase.

Brevo definido como provedor SMTP transacional (D-78). A decisÃ£o nÃ£o configura conta, crÃ©dito, credenciais, domÃ­nio nem envio; tudo isso fica para a etapa 12.

## 18/09/2026 â€” retomada do plano (D-70)

Identificado o primeiro item pendente: build de treinamento na etapa 01. Corrigido o resumo desatualizado do plano mestre. D-71 manteve LlamaFactory como ferramenta interna e fixou a imagem oficial por digest. Corrigida a cÃ³pia invÃ¡lida do executor no Dockerfile; `cica-trainer:stage01` foi construÃ­do e o CLI iniciou (V-006). O digest tambÃ©m foi centralizado em `runtime/trainer/image.env` e incluÃ­do no CI; seu rebuild local passou. Sem modelo, treino ou GPU. Etapa segue aberta por Q-28/Q-30 e D-61.

Fedrizzi Contabilidade confirmado como ambiente disponÃ­vel para homologaÃ§Ã£o e proprietÃ¡rio definido como aprovador de cada mÃ³dulo (D-72). Faltam apenas acessos/amostras concretos por integraÃ§Ã£o e metas mensurÃ¡veis de aceite; etapa 01 continua aberta.

CritÃ©rios recomendados foram aprovados e registrados em D-73. Metas de aceite deixam de ser bloqueio; primeira homologaÃ§Ã£o Fedrizzi ainda depende da amostra e do acesso seguro da integraÃ§Ã£o que serÃ¡ exercitada. Etapa 01 segue aberta por D-61.

ValidaÃ§Ã£o integral posterior: 742 testes aprovados, 2 ignorados e 8 subtestes em 85,31 s; Django check, migrations dry-run e Ruff aprovados. CorreÃ§Ã£o D-74: inspeÃ§Ã£o segura do banco confirmou conector Fedrizzi `direct_odbc` e fonte DomÃ­nio local `ready`; nenhuma credencial, DSN ou dado empresarial foi exposto. A etapa 01 estÃ¡ concluÃ­da como validaÃ§Ã£o tÃ©cnica local; conexÃµes externas restantes pertencem Ã s prÃ³ximas etapas. EvidÃªncia V-006.

## 18/09/2026 â€” demonstraÃ§Ã£o NFS-e em ajuste

Pedido â€œmais bonitoâ€: refinado agrupamento, hierarquia, espaÃ§amento e estados visuais do filtro, mantendo D-69. InspeÃ§Ã£o desktop/mobile e evidÃªncias no complemento V-005. Sem nova regra de negÃ³cio.

Complemento D-69: substituÃ­do calendÃ¡rio nativo de emissÃ£o por digitaÃ§Ã£o brasileira e atalhos mensais. ValidaÃ§Ã£o cliente/servidor e filtragem dos dados antigos da demo corrigidas. EvidÃªncias e pesquisa no complemento V-005 de VALIDACOES.md. Etapa 07 continua aberta.

- RevisÃ£o visual posterior: CSS especÃ­fico da carteira, filtros em linha, acumulador com Ã­cone de ediÃ§Ã£o e foco, seleÃ§Ã£o destacada, adaptaÃ§Ã£o mÃ³vel e cache do JS atualizado. Playwright verificou claro/escuro, desktop/mobile, digitar/limpar/Enter e troca exclusiva do perÃ­odo. EvidÃªncia detalhada em V-005; nenhuma etapa homologada por esta revisÃ£o.

- Carteira demonstrativa passou a usar a emissÃ£o da NFS-e, com escolha exclusiva entre competÃªncia e intervalo de emissÃ£o.
- Download em lote separado em `Emitidas/CÃ“DIGO -/` ou `Tomadas/CÃ“DIGO -/`, com manifesto de classificaÃ§Ã£o; acumulador manual, TransitÃ³ria a 0% e classificadas da demonstraÃ§Ã£o a 97%.
- Corrigido Enter no acumulador: seleciona a nota e avanÃ§a o foco, sem tentar baixar uma seleÃ§Ã£o vazia.
- EvidÃªncia local, limites e inspeÃ§Ã£o Playwright em [V-005](../../VALIDACOES.md). Etapa 07 continua aberta.

## 17/09/2026 â€” etapa 01: estabilizaÃ§Ã£o tÃ©cnica parcial

- Ruff: 66 achados eliminados com formataÃ§Ã£o mecÃ¢nica e ordenaÃ§Ã£o de imports nas nove unidades apontadas.
- SeguranÃ§a de dependÃªncia: pypdf passou de 6.9.2 para 6.16.1; lockfile e requisitos foram atualizados. pip check e pip_audit aprovados; o pacote local Ã© ignorado pelo auditor por nÃ£o estar no PyPI.
- Base Django: check e dry-run de migrations aprovados; suÃ­te completa: **740 aprovados, 1 ignorado e 8 subtestes** em 70,07 s. Testes focados de token/faturamento/IA/fila/conciliaÃ§Ã£o: 66 aprovados.
- Agente Windows: service, configurador e MSI compilados; MSI de 79.285.770 bytes e checksum SHA-256 6ed0a1592fc3f0b5c5277e9dfc3ce8f27c000c6ca493cb3f5c245ac94c23f9b9 gerados em agent-windows/artifacts/.
- Ambiente atualizado em 18/09: Docker Desktop 4.91.0 e WSL 2.7.1 operacionais; PostgreSQL 17 e Redis 7.4 saudÃ¡veis por Compose. Migrations dos bancos principal e de conhecimento sem operaÃ§Ãµes pendentes. Worker Celery com pool `solo` consumiu tarefa via Redis; o pool `prefork` apresentou `WinError 5` no Windows, limitaÃ§Ã£o que nÃ£o representa o worker Linux de produÃ§Ã£o.
- CorreÃ§Ã£o PostgreSQL: aprovaÃ§Ã£o e exportaÃ§Ã£o de lanÃ§amentos usavam `FOR UPDATE` sobre joins opcionais; PostgreSQL rejeitava a consulta. Os locks foram restringidos ao `JournalEntry` principal, e 35 testes de conciliaÃ§Ã£o passaram no banco real. A suÃ­te crÃ­tica PostgreSQL fechou com 95 aprovados; uma regressÃ£o de quatro chamadas concorrentes com mesma chave confirmou um Ãºnico evento de consumo.
- Builds: `cica-backend:stage01` e `cica-multimodal:stage01` foram construÃ­das. O MSI do agente continua validado pelo checksum jÃ¡ registrado. A etapa 01 permanece aberta e bloqueada apenas por Q-37: referÃªncia LlamaFactory aprovada por digest para construir o runtime de treinamento. D-61 impede o encerramento antes disso. Ver [V-004](../../VALIDACOES.md) e [checklist](etapas/01-base-tecnica.md).

## 17/09/2026 â€” etapa 00: documentaÃ§Ã£o Ãºnica na raiz

Escopo limitado pelo responsÃ¡vel a **somente a primeira etapa (00)**. NÃ£o iniciadas correÃ§Ãµes de cÃ³digo ou demais etapas.

- Materializados [PLANO-MESTRE.md](../../PLANO-MESTRE.md), [DECISOES.md](../../DECISOES.md) e [VALIDACOES.md](../../VALIDACOES.md) na raiz, conforme solicitado.
- Registro D-01â€“D-45 preservado, inclusive distinÃ§Ã£o entre confirmado e apenas registrado; adicionados D-46â€“D-60 com fonte e alcance.
- Criados [14 arquivos de etapa com prompts](etapas/README.md), dependÃªncias, checklist, testes, aceite e limites; [inventÃ¡rio estÃ¡tico](inventario-conclusao.md) cobre mÃ³dulos, modelos, rotas/API, tarefas e serviÃ§os.
- Q-10 encerrada por D-50/D-51; demais perguntas agrupadas por dono/etapa e vinculadas sem duplicar decisÃµes. Nenhuma decisÃ£o comercial nova foi presumida.
- Corrigidas referÃªncias concorrentes e contradiÃ§Ãµes documentais: titularidade Serpro, coleta ADN, OAuth por escritÃ³rio, escopo da ConciliaÃ§Ã£o, disponibilidade Siescon e preparo da IA local.
- Resultados tÃ©cnicos anteriores Ã  ediÃ§Ã£o: 740 testes aprovados, 1 ignorado, 8 subtestes; Django e migrations dry-run sem pendÃªncias; 66 violaÃ§Ãµes Ruff ainda presentes. Ver V-001; nÃ£o sÃ£o novos testes de implementaÃ§Ã£o desta etapa.
- ConferÃªncia de documentos e conclusÃ£o: ver V-003 em VALIDACOES.md. Sem chamada paga, deploy, conexÃ£o a ERP, alteraÃ§Ã£o de banco ou treinamento real.

## HistÃ³rico anterior â€” preservar data e limites de cada entrada

Atualizado em 15/09/2026. A meta Ã© concluir cada mÃ³dulo da CICA pela tarefa real do escritÃ³rio, homologar dependÃªncias externas e sÃ³ entÃ£o liberar a oferta. Esta pÃ¡gina distingue trabalho local, teste simulado, validaÃ§Ã£o com fornecedor e aceite comercial. Cada linha descreve o estado **naquele marco**; resultados posteriores na mesma data substituem limites antigos. Para a fotografia atual, leia [estado operacional](estado-operacional.md), [decisÃµes](decisoes.md) e [dÃºvidas](duvidas-abertas.md).

| Data | Ãrea | MudanÃ§a ou prova local | Resultado e limite |
| --- | --- | --- | --- |
| 15/09 | Copiloto | Chave central `CICA_CLAUDE_API_KEY` lida do `.env`; polÃ­tica global e por escritÃ³rio; rota Claude disponÃ­vel antes do PC local e runtime local configurÃ¡vel para depois | 125 testes focados aprovados; transporte Claude ainda simulado. Chave nÃ£o estava configurada na Ãºltima inspeÃ§Ã£o e nenhuma chamada cobrada foi executada. Modelo completo, cotas, consentimento e egressÃ£o permanecem abertos. |
| 15/09 | Triagem | Entrada vendÃ¡vel definida como e-mail; rota principal mostra estado vazio, sem upload manual; provedor Gmail reconhecido no schema; cursor longo cifrado; revisÃ£o/download filtrados pelas empresas autorizadas do colaborador | 23 testes de domÃ­nio e 3 testes focados de rota aprovados. O serviÃ§o manual presente na Ã¡rvore de trabalho nÃ£o Ã© o fluxo aprovado; leitores Graph/Gmail/IMAP, quarentena antimalware, classificaÃ§Ã£o, destino Windows e checklist ainda faltam. |
| 15/09 | Oferta | PreÃ§o de Triagem removido do catÃ¡logo automÃ¡tico enquanto ela nÃ£o executa a entrada por e-mail e o arquivamento | As trÃªs regressÃµes comerciais do primeiro teste completo foram resolvidas. PreÃ§o final e franquias continuam decisÃ£o do responsÃ¡vel. |
| 15/09 | SuÃ­te completa | `uv run pytest -q` apÃ³s schema Gmail, escopo de revisÃ£o/download e textos de interface | **469 aprovados, 1 ignorado, 1 falha** em 29,45 s. Falta `.github/workflows/deploy-cobalchini.yml`; os testes dependem tambÃ©m de `.github/workflows/ci.yml`. |
| 15/09 | Lint e migrations | Ruff nos arquivos Python alterados; `manage.py check`; `makemigrations --check --dry-run`; `manage.py migrate triage` | Ruff, check e detecÃ§Ã£o de migrations passaram; a migration 0003 de provedor Gmail/cursor cifrado foi aplicada no banco local. |
| 15/09 | SeguranÃ§a da Triagem | POST de aprovaÃ§Ã£o e download do protÃ³tipo manual bloqueados nas rotas; detalhe informa que o anexo depende de e-mail e verificaÃ§Ã£o de seguranÃ§a | Testes focados 4/4; nenhum binÃ¡rio nÃ£o verificado pode ser servido por essas rotas. O serviÃ§o interno manual ainda existe em trabalho local e nÃ£o deve ser tratado como fluxo aprovado. |
| 15/09 | Interface | Estado vazio de e-mail, polÃ­tica Claude e detalhe de arquivo revisados pelas diretrizes web; inspeÃ§Ã£o Playwright em desktop/mobile, teclado, foco, erro e overflow | [Auditoria de interface](auditoria-ui-2026-09-15.md) registra telas e limites. Nome de arquivo longo e alvos mÃ³veis foram corrigidos; OAuth/conexÃ£o em carga nÃ£o pÃ´de ser alcanÃ§ado. |
| 15/09 | SuÃ­te completa apÃ³s bloquear o protÃ³tipo | `uv run pytest -q`; `manage.py check`; `makemigrations --check --dry-run`; Ruff focado; `git diff --check` | **470 aprovados, 1 ignorado, 1 falha** em 29,22 s. A Ãºnica falha continua sendo o workflow `.github/workflows/deploy-cobalchini.yml` ausente. Check, migrations, Ruff e whitespace passaram. |
| 15/09 | Contrato HTTP Sonnet | Teste com `urlopen` inteiramente simulado para `/v1/messages`, cabeÃ§alhos Anthropic, `claude-sonnet-5`, limite de saÃ­da, esforÃ§o baixo e ausÃªncia de `temperature` | 1 teste focado aprovado, Ruff passou. Nenhuma chamada externa cobrada foi feita; a chave real, resposta do fornecedor, uso e custo ainda dependem de um piloto autorizado. |
| 15/09 | SuÃ­te completa apÃ³s contrato Sonnet | `uv run pytest -q` | **471 aprovados, 1 ignorado, 1 falha** em 29,91 s. Permanece somente o workflow Cobalchini ausente. |
| 15/09 | Entrega Cobalchini preparada | Workflows CI e deploy manual protegido; imagem por digest, verificaÃ§Ã£o Cosign, Compose com arquivo de ambiente externo, migration, readiness, rollback e confirmaÃ§Ã£o ao CRMew | `tests/test_deployment_config_django.py`: 7 aprovados. NÃ£o houve deploy; Docker nÃ£o estÃ¡ instalado neste PC, portanto o Compose nÃ£o foi executado localmente. O host, as variÃ¡veis protegidas, a chave pÃºblica e a aprovaÃ§Ã£o de ambiente ainda precisam de validaÃ§Ã£o operacional. |
| 15/09 | SuÃ­te completa apÃ³s automaÃ§Ã£o de entrega | `uv run pytest -q` | **472 aprovados, 1 ignorado, 2 subtests aprovados** em 36,72 s. A ausÃªncia do workflow Cobalchini deixou de falhar; o teste de navegador Python Ã© opcional porque a inspeÃ§Ã£o visual usa Playwright MCP. |
| 15/09 | Webhook Asaas | Endpoint sem CSRF, oculto sem token, valida `asaas-access-token`, JSON e identificador do evento; deduplica pelo ID do Asaas e nÃ£o altera contrato manual ou ciclo de acesso | 13 testes focados de cobranÃ§a passaram; migration 0026 foi aplicada no banco local. Nenhum cliente, cobranÃ§a, webhook ou chamada ao Asaas foi criado externamente. |
| 15/09 | SuÃ­te completa apÃ³s receptor Asaas | `uv run pytest -q` | **475 aprovados, 1 ignorado, 2 subtests aprovados** em 36,96 s. O teste de navegador Python permanece opcional; as telas alteradas foram exercitadas pelo Playwright MCP conforme auditoria registrada. |
| 15/09 | Claude, chave real sem geraÃ§Ã£o | `configure_claude_local_key` e novo `verify_claude_token_endpoint` com texto sintÃ©tico e endpoint **gratuito** `/v1/messages/count_tokens` | Ambos passaram: chave aceita para `claude-sonnet-5`, 16 tokens contados. NÃ£o houve resposta da IA, uso de dado de cliente ou chamada cobrada. ConfiguraÃ§Ã£o global e cotas ainda precisam de ativaÃ§Ã£o/validaÃ§Ã£o. |
| 15/09 | Claude, teste pago preparado | `verify_claude_messages` usa uma mensagem sintÃ©tica, 64 tokens de saÃ­da no mÃ¡ximo e exige `--cost-approved`; transporte e bloqueio sem aprovaÃ§Ã£o tÃªm teste simulado | Comando sem flag foi recusado antes de qualquer acesso Ã  API. Ainda **nÃ£o foi executado com a chave real**; estimativa e condiÃ§Ã£o de aprovaÃ§Ã£o constam em [operaÃ§Ã£o da IA](ia-operacao.md). |
| 15/09 | ConexÃ£o das caixas | Pesquisa de documentaÃ§Ã£o oficial Microsoft, Google e Exchange; [jornada simples](conexao-caixas-email.md) documentada | A hipÃ³tese inicial de app OAuth central foi substituÃ­da pelo esclarecimento D-23: cada escritÃ³rio configura seu prÃ³prio aplicativo e consente sua caixa. IMAP genÃ©rico usa assistente TLS. Google pessoal requer decisÃ£o de verificaÃ§Ã£o do escopo restrito. |
| 15/09 | SuÃ­te completa apÃ³s a validaÃ§Ã£o da chave | `uv run pytest -q`, Ruff focado, `manage.py check` e `makemigrations --check --dry-run` | **478 aprovados, 1 ignorado, 2 subtests aprovados** em 30,83 s; check/migrations passaram. Esse marco antecede a chamada paga autorizada e o OAuth local registrados abaixo. |
| 15/09 | Claude, geraÃ§Ã£o autorizada | **Uma** chamada sintÃ©tica a `/v1/messages` com `claude-sonnet-5`, esforÃ§o baixo e atÃ© 64 tokens de saÃ­da, apÃ³s aprovaÃ§Ã£o especÃ­fica de custo do responsÃ¡vel | A Anthropic retornou texto, 16 tokens de entrada e 64 de saÃ­da; custo calculado US$ 0,000672 antes de cÃ¢mbio/impostos. Nenhum dado de cliente foi enviado; polÃ­ticas de cotas e uso do Copiloto por escritÃ³rio ainda nÃ£o foram homologados. NÃ£o repetir sem nova aprovaÃ§Ã£o especÃ­fica de custo. |
| 15/09 | OAuth da Triagem, trabalho local | BotÃµes Microsoft/Google, callback com `state`/PKCE, prova de leitura, credential cifrada por escritÃ³rio e desconexÃ£o; fluxo mantÃ©m sincronizaÃ§Ã£o desligada | 5 testes de OAuth passaram. Sem aplicativos de provedor registrados e sem caixas reais de teste; IMAP e leitura incremental ainda faltam. A autorizaÃ§Ã£o da caixa nÃ£o Ã© a prova de processamento dos anexos. |
| 15/09 | SuÃ­te e interface apÃ³s OAuth | `uv run pytest -q`, Ruff focado, `manage.py check`, `makemigrations --check --dry-run`, `git diff --check`; Playwright MCP em 1689 Ã— 1005 e 390 Ã— 844 | **483 aprovados, 1 ignorado, 2 subtests aprovados** em 29,61 s; checagens passaram. Estado vazio, caixa autorizada e desconectada, guia, confirmaÃ§Ã£o, teclado, foco, overflow e console foram inspecionados. [RevisÃ£o crÃ­tica](auditoria-triagem-oauth-2026-09-15.md) delimita estados externos nÃ£o alcanÃ§ados. |
| 15/09 | CorreÃ§Ã£o do estado de erro | Um erro da caixa aparecia como â€œCaixa autorizadaâ€ na faixa de status; agora indica erro/recebimento indisponÃ­vel e passo de reconexÃ£o/suporte | Estado reinspecionado em desktop/celular; 6 testes OAuth passaram, incluindo a regressÃ£o de status. SuÃ­te completa final: **484 aprovados, 1 ignorado, 2 subtests aprovados** em 31,61 s. |
| 15/09 | ConexÃ£o IMAP local | FormulÃ¡rio guiado, DNS pÃºblico com IP fixado, TLS com certificado/hostname verificados, `select(readonly=True)`/UID, credencial cifrada, throttling e recebimento desligado apÃ³s conectar | 7 testes IMAP focados passaram, incluindo DNS misto/privado e pinagem do socket. FormulÃ¡rio vazio/erro e espera sintÃ©tica inspecionados em desktop/mobile; sem servidor real nem anexos. [RevisÃ£o crÃ­tica](auditoria-triagem-oauth-2026-09-15.md). |
| 15/09 | SuÃ­te apÃ³s assistente IMAP | `uv run pytest -q`, Ruff focado, format dos arquivos novos, `node --check`, Django check e migrations | **490 aprovados, 1 ignorado, 2 subtests aprovados** em 29,49 s. A suÃ­te antecede somente um novo teste de pinagem de socket, que passou nos 7 testes IMAP focados; nÃ£o houve alteraÃ§Ã£o do cÃ³digo de produÃ§Ã£o depois. |
| 15/09 | RenovaÃ§Ã£o OAuth preparatÃ³ria | Refresh Microsoft/Google com segredo cifrado por escritÃ³rio e rotaÃ§Ã£o quando o provedor devolve novo refresh token; credencial desconectada/incompatÃ­vel bloqueada antes do transporte | 8 testes OAuth focados passaram com transporte simulado. Sem app registrado, token real, polling ou persistÃªncia de rotaÃ§Ã£o pelo leitor. Fontes oficiais registradas em [conexÃ£o de caixas](conexao-caixas-email.md). |
| 15/09 | SuÃ­te apÃ³s renovaÃ§Ã£o OAuth | `uv run pytest -q`, Ruff/format focados, Django check e migrations | **493 aprovados, 1 ignorado, 2 subtests aprovados** em 33,73 s; nenhum arquivo de migration novo. |
| 15/09 | PadrÃ£o Windows por empresa | FunÃ§Ã£o pura `Nome [DomÃ­nio cÃ³digo]`, sem escrita, com cÃ³digo exato obrigatÃ³rio, limpeza de caracteres invÃ¡lidos no nome e limite de 160 unidades UTF-16 | 5 testes focados e 6 subtests passaram. Falta confirmar fonte do nome/renomeaÃ§Ã£o, raiz no agente, Ã¡rvore abaixo da empresa, caminho absoluto, colisÃµes case-insensitive, links/junctions e hash. [PadrÃ£o](padrao-pastas-windows.md). |
| 15/09 | SuÃ­te e confirmaÃ§Ã£o da desconexÃ£o | `uv run pytest -q` apÃ³s o padrÃ£o Windows; confirmaÃ§Ã£o da caixa passou a modal com consequÃªncia e aÃ§Ã£o de manter conexÃ£o em primeiro foco. Playwright MCP em desktop/mobile e teclado | **498 aprovados, 1 ignorado, 8 subtestes aprovados** em 42,71 s. Modal, Tab/Enter/Escape, foco de retorno, POST real local, flash, largura mÃ³vel e console sem erro foram vistos em caixa sintÃ©tica. QA removido, aba e servidor fechados. Sem revogaÃ§Ã£o no provedor ou caixa real. [Auditoria](auditoria-triagem-oauth-2026-09-15.md). |

| 15/09 | Fedrizzi e console | Consulta local da organizaÃ§Ã£o `fedrizzi-contabilidade`, ordenaÃ§Ã£o dos 8 recentes e Playwright no painel/detalhe | Fedrizzi permanecia ativa; a ordenaÃ§Ã£o alfabÃ©tica a excluÃ­a apÃ³s QA. Recentes agora ordena por criaÃ§Ã£o. SÃ³ a organizaÃ§Ã£o QA sintÃ©tica `qa-operacional-20260915` foi desativada; os dados fiscais protegidos foram preservados. |
| 15/09 | Segundo fator e configuraÃ§Ã£o | Testes de saÃ­da com e sem `next`; Playwright em conta sintÃ©tica: confirmaÃ§Ã£o MFA, saÃ­da dos cÃ³digos e abertura de `/platform/configuracoes/` | Link de continuar passa a ser rota resolvida; cenÃ¡rio com destino explÃ­cito chegou Ã s configuraÃ§Ãµes. A configuraÃ§Ã£o mostra quais quatro variÃ¡veis Serpro centrais faltam. CÃ³digos/segredos MFA nÃ£o foram registrados em evidÃªncia. |
| 15/09 | Central Integra e caixa DTE | Escolha DTE/Parcelamentos/DCTFWeb, busca por DomÃ­nio e seleÃ§Ã£o em carteira Fedrizzi de 562 empresas; Playwright desktop/mobile e testes locais | A primeira iteraÃ§Ã£o selecionava as 562. A inspeÃ§Ã£o de dados revelou 8 sem CNPJ; a versÃ£o atual marca sÃ³ as **554 aptas** com 20 linhas visÃ­veis e mostra a exclusÃ£o/cadastro. Busca `DomÃ­nio 323` mostrou 1 resultado. O preparo nÃ£o chamou Serpro. Parcelamentos e consulta DCTFWeb seguem sem implementaÃ§Ã£o externa. |
| 15/09 | Guias/DCTFWeb primeiro uso | Playwright com sessÃ£o de suporte Fedrizzi em desktop e 390 Ã— 844, Tab/foco, link da conexÃ£o | Estado vazio corrigido aparece com caminho `/app/configuracoes/#dominio`, que abriu no navegador; sem overflow. Dados sÃ£o obrigaÃ§Ãµes locais DomÃ­nio, nÃ£o declaraÃ§Ã£o Serpro. NFS-e e ConciliaÃ§Ã£o vazias tambÃ©m ganharam prÃ³ximos passos; estados corrigidos precisam de reinspeÃ§Ã£o separada. |
| 16/09 | Carteiras operacionais de Guias, NFS-e e Radar | Pesquisa global, filtros de pendÃªncia/situaÃ§Ã£o, atalhos para filas e links ao caso exato; formulÃ¡rio compartilhado refeito para largura Ãºtil e celular | **611 testes aprovados, 1 ignorado e 8 subtestes aprovados**. Playwright confirmou controles de 44 px e reorganizaÃ§Ã£o responsiva em Guias, NFS-e e Radar, sem erros de console nos estados fictÃ­cios alcanÃ§ados. IntegraÃ§Ãµes externas continuam dependendo de homologaÃ§Ã£o real. |
| 16/09 | Certificados e cadastro mÃ³vel de empresas | Fila de vencimento/cobertura da carteira, pesquisa por empresa e DomÃ­nio, empresa exata como prÃ³ximo passo; tabelas viram cartÃµes no celular | A demo passou a simular cobertura somente na sessÃ£o, sem aceitar PFX/senha nem gravar na organizaÃ§Ã£o central. Playwright confirmou desktop, 390 Ã— 844, modal, foco, recarga da sessÃ£o, controles de 44 px e zero erro de console. **613 testes aprovados, 1 ignorado e 8 subtestes aprovados** antes do Ãºltimo ajuste apenas estrutural de cartÃµes. |
| 15/09 | SuÃ­te apÃ³s Central, MFA e estados vazios | `uv run pytest -q`; Ruff Python focado; `manage.py check` | **512 aprovados, 1 ignorado, 8 subtestes aprovados** em 38,15 s; Ruff e Django check passaram. Testes simulados e telas vazias nÃ£o homologam Serpro, ADN ou escritÃ³rios reais. |
| 15/09 | Triagem substitui Jornadas no catÃ¡logo e contratos de teste | MigraÃ§Ã£o local; `uv run pytest -q`, `manage.py check`, `makemigrations --check --dry-run`; consulta read-only do banco local | **515 aprovados, 1 ignorado, 8 subtestes aprovados** em 32,16 s; check/migraÃ§Ãµes passaram. Banco local: 0 jornadas, 0 habilitaÃ§Ãµes Jornadas, 6 habilitaÃ§Ãµes Triagem, 0 contratos/planos com Jornadas. O simulador legado foi removido. Ruff focado passou; Ruff global ainda aponta 9 problemas preexistentes fora desta troca. Sem homologaÃ§Ã£o de caixa real. |
| 15/09 | TarifaÃ§Ã£o oficial Integra Contador | Playwright no [produto da Loja Serpro](https://loja.serpro.gov.br/integra-contador/product/integracontador), aba â€œPreÃ§oâ€, e leitura do [catÃ¡logo oficial de serviÃ§os](https://apicenter.estaleiro.serpro.gov.br/documentacao/api-integra-contador/pt/catalogo_de_servicos/) | A faixa 1 vigente exibiu R$ 0,24/consulta, R$ 0,32/emissÃ£o e R$ 0,40/declaraÃ§Ã£o; faixas 2â€“8 diminuem. O catÃ¡logo classifica lista/detalhe da Caixa, recibo/declaraÃ§Ã£o completa DCTFWeb e consultas de Parcelamentos como **Consultar**, e as guias DCTFWeb/Parcelamentos como **Emitir**. A fatura Mewstack ainda precisa confirmar que o **Tipo** do catÃ¡logo determina a categoria faturada, sobretudo para o indicador **Monitorar**. O responsÃ¡vel decidiu usar faixa 1 para pesos. Nenhuma contrataÃ§Ã£o ou chamada paga foi feita. |
| 15/09 | OAuth configurado pelo escritÃ³rio | MigraÃ§Ã£o `triage.0004` aplicada localmente; Microsoft/Workspace usam app OAuth por escritÃ³rio com segredo cifrado e vÃ­nculo da caixa; Gmail pessoal usa caminho central Mewstack separado, gated por `TRIAGE_GOOGLE_PERSONAL_VERIFIED` | 14 testes OAuth locais passaram, incluindo escolha central quando hÃ¡ app Workspace, rejeiÃ§Ã£o de endereÃ§o Workspace no caminho pessoal e rejeiÃ§Ã£o de Gmail pessoal no caminho Workspace. Sem app externo registrado, retorno HTTPS de produÃ§Ã£o ou caixa real. O guia foi inspecionado em desktop/mobile e o formulÃ¡rio positivo/erro com QA sintÃ©tico. |
| 15/09 | SuÃ­te apÃ³s OAuth por escritÃ³rio e UI de conexÃ£o | `uv run pytest -q`, Ruff focado, `manage.py check`, verificaÃ§Ãµes de sintaxe JavaScript | **520 aprovados, 1 ignorado, 8 subtestes aprovados** em 41,92 s. Os fornecedores externos foram simulados; [auditoria renderizada](auditoria-triagem-aplicativos-2026-09-15.md) delimita os estados vistos. |
| 15/09 | DemonstraÃ§Ã£o pÃºblica sob controle do usuÃ¡rio | Removido ciclo automÃ¡tico de mÃ³dulos; corrigido bloco numÃ©rico da Triagem; abas acessÃ­veis com seleÃ§Ã£o por seta/Home/End e URL `?demo=...` | Playwright desktop 1366 Ã— 900 e celular 390 Ã— 844: tab/painel permaneceram iguais apÃ³s 6 segundos, foco visÃ­vel, rolagem horizontal ausente e console sem erros na pÃ¡gina normal. A demonstraÃ§Ã£o Ã© ilustrativa e nÃ£o prova operaÃ§Ãµes externas. |
| 15/09 | VerificaÃ§Ã£o final desta rodada | `uv run pytest -q`, Ruff nos arquivos Python alterados, `makemigrations --check --dry-run`, `node --check` dos dois scripts e `git diff --check`; [diretrizes Vercel atuais](https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md) reaplicadas aos arquivos de interface alterados | **521 aprovados, 1 ignorado e 8 subtestes aprovados** em 40,47 s. Nenhuma nova migraÃ§Ã£o detectada, scripts vÃ¡lidos e sem erros materiais na revisÃ£o estÃ¡tica da interface. Playwright desta rodada inspecionou guia OAuth e demonstraÃ§Ã£o em desktop/mobile; estados externos nÃ£o foram alcanÃ§ados. Abas Playwright fechadas. Conta/aplicativo/ativaÃ§Ã£o de mÃ³dulo QA desta rodada removidos; conta de plataforma QA desativada, senha inutilizada e 2 sessÃµes de suporte abertas fechadas. Fedrizzi permaneceu ativa e intocada. |
| 15/09 | Entrada de anexos e leitor IMAP incremental | `triage.0005` aplicada localmente; teste com IMAP sintÃ©tico, MIME com anexo, data interna antes/depois do marco, SELECT readonly, `BODY.PEEK[]`, UIDVALIDITY/cursor, reenvio e isolamento de dois escritÃ³rios | **525 aprovados, 1 ignorado e 8 subtestes aprovados** em 34,73 s. O mesmo arquivo em mensagens distintas gera duas entregas em quarentena atÃ© a polÃ­tica Q-20; repetir a mesma mensagem+parte nÃ£o duplica. Caminho fÃ­sico `.bin` nÃ£o usa extensÃ£o recebida. Sem caixa real, ativaÃ§Ã£o pelo escritÃ³rio, agenda, scanner antimalware ou leitores Graph/Gmail; nenhum e-mail externo foi acessado. |
| 15/09 | Veredito antimalware em quarentena | `triage.0006` aplicada localmente; adaptador candidato ClamAV [INSTREAM oficial](https://docs.clamav.net/manual/Usage/ClamdProtocol.html) somente por socket Unix local ou TCP loopback; teste com socket sintÃ©tico limpo, resposta incompleta, scanner ausente e detecÃ§Ã£o de ameaÃ§a | **528 aprovados, 1 ignorado e 8 subtestes aprovados** em 36,47 s. AmeaÃ§a confirmada rejeita o anexo; falha fica em quarentena com veredito persistente; resultado limpo tambÃ©m fica em quarentena atÃ© aprovaÃ§Ã£o da polÃ­tica de formatos/assinaturas. Nenhum daemon ClamAV estÃ¡ instalado neste PC, nenhuma varredura real foi homologada e nenhum recurso externo ou custo foi criado. |
| 15/09 | Leitor Microsoft Graph incremental | [Delta e anexos oficiais](https://learn.microsoft.com/en-us/graph/api/message-delta?view=graph-rest-1.0) lidos; `poll_graph_mailbox` exercitado com duas pÃ¡ginas, arquivo inline, link de outro domÃ­nio, reenvio e arquivo acima de 25 MB em transporte sintÃ©tico | **531 aprovados, 1 ignorado e 8 subtestes aprovados** em 37,55 s. O cursor avanÃ§ou apenas apÃ³s a pÃ¡gina completa; link externo e anexo grande nÃ£o avanÃ§aram o checkpoint. IDs imutÃ¡veis sÃ£o pedidos em cada chamada. O leitor lista anexos mesmo quando `hasAttachments=false`, conforme a [semÃ¢ntica oficial da mensagem](https://learn.microsoft.com/en-us/graph/api/resources/message?view=graph-rest-1.0). Sem app registrado/consentimento/caixa real, projeÃ§Ã£o `$select` e limites de um tenant real ainda requerem piloto; nenhuma chamada Graph externa foi feita. |
| 15/09 | Leitor Gmail/Workspace incremental | [SincronizaÃ§Ã£o e expiraÃ§Ã£o oficiais](https://developers.google.com/workspace/gmail/api/guides/sync), [histÃ³rico](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.history/list) e [anexos](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get) pesquisados; `poll_gmail_mailbox` testado com snapshot `historyId`, listagem paginada, eventos `messagesAdded`/`labelsAdded`, 404, replay no meio da pÃ¡gina e anexo grande com transporte sintÃ©tico | **535 aprovados, 1 ignorado e 8 subtestes aprovados** em 36,73 s. Checkpoint apÃ³s todos os anexos da pÃ¡gina; 404 reinicia full sync pelo novo snapshot sem perder entregas jÃ¡ recebidas. Nenhuma chamada Gmail externa foi feita; app central pessoal ainda depende de registro/verificaÃ§Ã£o Google e caixas reais de consentimento/piloto. |
| 15/09 | ExecuÃ§Ã£o periÃ³dica da Triagem | `triage.dispatch_active_mailboxes` incluÃ­da no Celery Beat a cada 5 minutos; fila apenas caixas com escritÃ³rio ativo, caixa ativa/status ativo e data inicial; worker usa lease com token e prazo para impedir sobreposiÃ§Ã£o e permitir recuperaÃ§Ã£o de crash; flag `TRIAGE_EMAIL_POLL_ENABLED=false` Ã© o padrÃ£o | **539 aprovados, 1 ignorado e 8 subtestes aprovados** em 36,55 s. Testes cobrem rotina desligada sem chamada ao provedor, seleÃ§Ã£o de caixas, execuÃ§Ã£o simultÃ¢nea bloqueada e falha saneada com lease liberada. NÃ£o hÃ¡ caixa real ativada nem autorizaÃ§Ã£o de custo para ligar a flag. A cadÃªncia de 5 min Ã© tÃ©cnica e configurÃ¡vel antes do piloto; SLA comercial, monitoramento e polÃ­tica de retentativa ainda nÃ£o foram aprovados. |
| 15/09 | Falhas e retentativas da Triagem | Conforme [Graph](https://learn.microsoft.com/en-us/graph/errors) e [Gmail](https://developers.google.com/workspace/gmail/api/guides/handle-errors), 429/5xx e indisponibilidade de rede recebem estado transitÃ³rio com backoff exponencial (5 min atÃ© 6 h, respeitando `Retry-After` atÃ© 24 h); scheduler pula caixa antes de `poll_retry_after`; credencial/contrato/dados invÃ¡lidos deixam caixa em erro para intervenÃ§Ã£o. IMAP separa socket/timeout de recusa do provedor. Migration `triage.0008` aplicada localmente | **544 aprovados, 1 ignorado e 8 subtestes aprovados** em 36,97 s. Cursor nÃ£o avanÃ§ou em falhas sintÃ©ticas e lease foi liberada. A tela entÃ£o ainda mostrava â€œrecebimento indisponÃ­velâ€ para caixa ativa com falha transitÃ³ria e â€œprecisa reconectarâ€ para qualquer erro permanente, mesmo quando a causa podia ser outra; ver revisÃ£o posterior da lista. Nenhuma consulta externa foi feita. |
| 15/09 | Lista operacional das caixas da Triagem | `present_mailbox` separa configuraÃ§Ã£o, leitura, retentativa, erro e desconexÃ£o; `triage.html` mostra Ãºltima/prÃ³xima consulta, remÃ©dio e estado vazio correto. `ui-ux-pro-max`, `watermelon-ui`, referÃªncias SaaSFrame, fonte atual Vercel e Playwright MCP foram consultados; [auditoria dos estados](auditoria-triagem-estados-caixas-2026-09-15.md) registra evidÃªncia e limites. | `uv run pytest -q`: **545 aprovados, 1 ignorado, 8 subtestes aprovados** em 36,60 s; Ruff e `manage.py check` passaram. Playwright desktop/mobile/escuro inspecionou somente caixas sintÃ©ticas, com console limpo; abas e servidor de QA fechados. AtivaÃ§Ã£o pelo escritÃ³rio, provedores reais e fila de anexos ainda nÃ£o foram validados. |
| 15/09 | Fila operacional da Triagem | Lista de anexos recebidos acima da conexÃ£o dos provedores, com etapa, seguranÃ§a, origem, filtro por GET e paginaÃ§Ã£o de 20; administrador vÃª itens ainda sem empresa e operador apenas suas empresas. Detalhe segue a mesma regra; download nÃ£o verificado continua bloqueado. [Auditoria das caixas e fila](auditoria-triagem-estados-caixas-2026-09-15.md) registra referÃªncias e inspeÃ§Ã£o. | `uv run pytest -q`: **546 aprovados, 1 ignorado, 8 subtestes aprovados** em 39,36 s; `manage.py check`, Ruff e `diff --check` passaram. Playwright desktop/mobile/claro/escuro testou trÃªs anexos sintÃ©ticos, filtro, vazio, foco e console sem erros/avisos; aba/servidor de QA fechados. NÃ£o houve anexo nem scanner real; classificaÃ§Ã£o, revisÃ£o e arquivamento permanecem pendentes. |
| 15/09 | Caixa DTE: separar abertura incerta da fila a abrir | Filtros/contadores excluem `reading`/`unknown` e ciÃªncia jÃ¡ observada de â€œA abrirâ€; a fila pendente mostra estados especÃ­ficos, links de acesso, filtro vazio correto e selects/indicadores legÃ­veis no escuro. â€œSelecionar todasâ€ foi inspecionado sem envio. [Auditoria DTE](auditoria-dte-fila-incerta-2026-09-15.md) registra pesquisa Serpro, referÃªncias SaaS e limites. | `uv run pytest -q`: **547 aprovados, 1 ignorado, 8 subtestes aprovados** em 37,35 s; 11 testes focados DTE/ciÃªncia, Ruff e `manage.py check` passaram. Playwright desktop/mobile/claro/escuro: quatro mensagens sintÃ©ticas, fila, filtro, aviso jurÃ­dico, foco, selecionador local; console final 0 erros/avisos, aba/servidor fechados. Contrato e ciÃªncia Serpro reais nÃ£o foram testados. |

| 15/09 | Caixa DTE: continuar pÃ¡ginas por empresa | Ponteiro Serpro salvo por item; operador prepara uma Ãºnica continuaÃ§Ã£o na prÃ³pria tabela, que entra na fila para cotaÃ§Ã£o/autorizaÃ§Ã£o de consumo individual. Formato de atÃ© 24 dÃ­gitos pesquisado na documentaÃ§Ã£o oficial; [auditoria da paginaÃ§Ã£o](auditoria-dte-paginacao-2026-09-15.md). | `uv run pytest -q`: **550 aprovados, 1 ignorado, 8 subtestes aprovados** em 36,34 s. Playwright desktop/mobile: aÃ§Ã£o/foco/estado apÃ³s POST, sem overflow do documento nem erros/avisos no console; cenÃ¡rio SQLite, aba e servidor encerrados. Nenhuma chamada paga ou resposta Serpro real foi feita. |

| 15/09 | Pesquisa e leitores de Parcelamentos | Cinco serviÃ§os PARCSN ordinÃ¡rio pesquisados nas pÃ¡ginas oficiais e registrados no catÃ¡logo; parsers locais de pedidos, detalhe, pagamentos, parcelas disponÃ­veis e DAS base64 limitam tamanho, conferem acordo e formato. [Pesquisa Parcelamentos](pesquisa-parcelamentos-integra-2026-09-15.md). | `uv run pytest -q tests/test_integra_parcelamento.py tests/test_integra_client.py`: **23 aprovados**; Ruff passou. Apenas payloads sintÃ©ticos: sem fila, autorizaÃ§Ã£o, armazenamento, UI, chamada Serpro ou emissÃ£o real. Modalidades da versÃ£o vendÃ¡vel aguardam escolha do responsÃ¡vel. |

| 15/09 | Carteira tÃ©cnica de tokens por mÃ³dulo | `TokenPriceBook`/rates/pesos/medidores/eventos e `token_billing.py` adicionados; reserva local com preÃ§o comum, franquia prÃ³pria, teto global e idempotÃªncia. `close_competence` cria uma fatura com linhas por mÃ³dulo sÃ³ apÃ³s flag e tabela ativa; recusa medidor legado misturado. GravaÃ§Ãµes normais congelam preÃ§o, franquia e pesos apÃ³s aceite. Flag `TOKEN_BILLING_ENABLED=false` no padrÃ£o. | `uv run pytest -q`: **559 aprovados, 1 ignorado, 8 subtestes aprovados** em 38,57 s; 5 testes focados de tokens, Ruff e migration check passaram apÃ³s a mudanÃ§a final de proteÃ§Ã£o. Valores e escritÃ³rios sintÃ©ticos, sem cobranÃ§a externa. Ainda nÃ£o hÃ¡ preÃ§os aprovados nem mÃ³dulos migrados para essa carteira; testar concorrÃªncia, QuerySet.update, retry/estorno, UX e fatura real antes de habilitar. |

| 15/09 | Fechamento mensal seguro | Beat diÃ¡rio Ã s 00:05 agora fecha sempre o Ãºltimo mÃªs completo; chamada manual ao mÃªs atual/futuro Ã© recusada. Fatura aguarda eventos/saldos reservados, e cotaÃ§Ã£o/reserva novas sÃ£o bloqueadas apÃ³s faturar a competÃªncia. Locks por organizaÃ§Ã£o alinham reserva, liquidaÃ§Ã£o e fechamento. [Auditoria do fechamento](auditoria-fechamento-competencia-2026-09-15.md). | `uv run pytest -q`: **563 aprovados, 1 ignorado, 8 subtestes aprovados** em 39,51 s; 18 testes focados de billing/token/tasks e Ruff passaram. Sem cobranÃ§a externa. Uma reserva pendente ainda interrompe a rodada dos escritÃ³rios seguintes; console individual e prova concorrente PostgreSQL faltam. |
| 15/09 | Fechamento parcial por escritÃ³rio | Rodada diÃ¡ria segue apÃ³s reserva pendente, registra estado Parcial e quantidade adiada. Adiamento persistido e exibido no console com competÃªncia/link do escritÃ³rio; retentativa resolve registro sem duplicar fatura. [Auditoria atualizada](auditoria-fechamento-competencia-2026-09-15.md). | **565 aprovados, 1 ignorado, 8 subtestes aprovados** em 39,10 s; Ruff, checks Django/schema e Playwright desktop/mobile com escritÃ³rio sintÃ©tico passaram. Console final sem erro; servidor/aba fechados. DiagnÃ³stico da reserva, retentativa pelo console e concorrÃªncia PostgreSQL faltam. Sem cobranÃ§a externa. |
| 15/09 | Triagem: saÃ­da da quarentena e biblioteca interna | VerificaÃ§Ã£o de formato apÃ³s antimalware limpo vinculado ao hash; aprovaÃ§Ã£o humana termina em pronto para arquivar; cÃ³pia privada distinta e hash conferido antes de marcar arquivado. ProtÃ³tipo manual e destino Windows sem agente nÃ£o sÃ£o tratados como arquivo entregue. [Auditoria](auditoria-triagem-formato-biblioteca-2026-09-15.md). | **579 aprovados, 1 ignorado, 8 subtestes aprovados** em 45,03 s; Ruff e migraÃ§Ãµes passaram. Testes usam scanner/arquivo/escritÃ³rio sintÃ©ticos. ClassificaÃ§Ã£o, revisÃ£o, download e homologaÃ§Ã£o real ainda faltam. |
| 15/09 | Triagem: detalhe e download conferido | Detalhe exibe origem/vereditos/estado, histÃ³rico com rÃ³tulos legÃ­veis e link somente para biblioteca interna arquivada. Download com empresa permitida, hash da cÃ³pia, resposta privada e auditoria; adulteraÃ§Ã£o Ã© recusada. [Auditoria da tela](auditoria-triagem-detalhe-download-2026-09-15.md). | **580 aprovados, 1 ignorado, 8 subtestes aprovados** em 40,97 s; Playwright desktop/mobile com teclado, foco, arquivo baixado, quarentena e console sem erro; abas/servidor fechados. RevisÃ£o e classificaÃ§Ã£o na tela ainda faltam. |
| 15/09 | Copiloto: uso Sonnet e auditoria de tentativa | Resposta simulada registra tokens de entrada/saÃ­da e cache; auditoria marca respondida/incerta/bloqueada, preservando reserva em timeout. MigraÃ§Ã£o marca permissÃµes antigas sem prova como incertas. [Auditoria](auditoria-copiloto-egress-2026-09-15.md). | **581 aprovados, 1 ignorado, 8 subtestes aprovados** em 39,50 s; Ruff/checks/schema passaram. Nenhuma chamada paga. |
| 15/09 | Copiloto: reserva durÃ¡vel antes da chamada | Mensagem/reserva de uso sÃ£o confirmadas antes do I/O local; cota, auditoria e hash do payload Claude sÃ£o confirmados antes da chamada externa, executada sem transaÃ§Ã£o aberta. Resultado e resposta sÃ£o persistidos depois. Teste transacional inspecionou a reserva dentro do mock do fornecedor. [Auditoria atualizada](auditoria-copiloto-egress-2026-09-15.md). | **582 aprovados, 1 ignorado, 8 subtestes aprovados** em 40,39 s; Ruff, Django e schema passaram. Nenhuma chamada paga. Falta reconciliaÃ§Ã£o de tentativa reservada apÃ³s morte do worker e retry seguro. |
| 15/09 | Copiloto: identificar tentativa perdida | Auditoria vinculada Ã  mensagem e Ã  reserva; tarefa agendada identifica tentativas Claude antigas e marca resultado incerto sem liberar a cota nem repetir chamada. Teste cobre tentativa perdida, reconciliaÃ§Ã£o idempotente e resposta comprovada tardia. [Auditoria atualizada](auditoria-copiloto-egress-2026-09-15.md). | **582 aprovados, 1 ignorado, 8 subtestes aprovados** em 42,08 s; Ruff, Django e schema passaram. Nenhuma chamada paga. Falta estado de interrupÃ§Ã£o na conversa, dedupe de POST, decisÃ£o de suporte e observabilidade da rotina. |
| 15/09 | Copiloto: envio e recuperaÃ§Ã£o pela conversa | Playwright encontrou POST com empresa vazia em conversa existente; corrigido. Nova conversa ganhou busca/seleÃ§Ã£o de empresa; mesma chave de envio nÃ£o duplica resposta/reserva; pergunta sem resposta mostra andamento/incerteza/interrupÃ§Ã£o e protocolo. [Auditoria da conversa](auditoria-copiloto-conversa-recuperacao-2026-09-15.md). | **585 aprovados, 1 ignorado, 8 subtestes aprovados** em 41,34 s; Ruff, Django e schema passaram. Playwright local isolado desktop/mobile/claro/escuro conferiu erro, vazio, busca, foco, envio e resposta; console dos estados finais 0 erros. Sem API paga. Falta decisÃ£o de suporte da reserva e piloto externo. |

| 15/09 | P0: revisÃ£o de caso NFS-e e configuraÃ§Ã£o de Triagem | Painel/empresa/fila abrem o caso exato; detalhe exibe evidÃªncia, XML original auditado e resultado da decisÃ£o. Fila de anexos separada de â€œGerenciar caixasâ€; erro IMAP foi inspecionado em navegador sintÃ©tico. [Prova e limites](execucao-p0-area-de-trabalho-2026-09-15.md). | `uv run pytest -q`: **588 aprovados, 1 ignorado e 8 subtestes aprovados**; Ruff focado e Django check passaram. Playwright desktop/celular/foco/erro/vazio sem overflow nem erro de console nos estados alcanÃ§ados; aba/servidor encerrados. Fedrizzi nÃ£o foi alterada. Sem Serpro, e-mail ou outra chamada paga. Demo isolada e homologaÃ§Ã£o real ainda pendentes. |
| 15/09 | P0: base da demo central e decisÃµes da Triagem | `Organization.is_demo`, MFA dispensado sÃ³ para membro exclusivo da demo; DTE/guia/Copiloto e caixa de exemplo sem fornecedor; mensagem DTE fictÃ­cia aberta com confirmaÃ§Ã£o, protocolo local e sem ciÃªncia oficial; anexos fictÃ­cios percorridos atÃ© aprovaÃ§Ã£o, arquivo Ã­ntegro e download. A revisÃ£o da Triagem agora ocorre no detalhe com motivo e confirmaÃ§Ã£o para rejeiÃ§Ã£o. [Isolamento e riscos restantes](auditoria-demo-isolamento-2026-09-15.md). | **597 aprovados, 1 ignorado e 8 subtestes aprovados**; Django check passou. Navegador sintÃ©tico desktop/celular, foco, abertura DTE e arquivamento Triagem, 0 erros de console nos estados alcanÃ§ados. Ruff foi corrigido apÃ³s a suÃ­te; repetir na prÃ³xima rodada. Ainda faltam isolamento de progresso dos visitantes, travas transversais, Parcelamentos e homologaÃ§Ã£o real; demo nÃ£o estÃ¡ pÃºblica. |
| 16/09 | P0: filas por carteira e painel de prÃ³xima aÃ§Ã£o | Guias, RevisÃµes, Triagem e ConciliaÃ§Ã£o ganharam pesquisa e filtros operacionais; a VisÃ£o Geral separa pendÃªncias por mÃ³dulo e abre cada fila jÃ¡ filtrada. RevisÃµes viram cartÃµes no celular, mantendo aÃ§Ã£o e evidÃªncia do caso exato. ReferÃªncias: `ui-ux-pro-max` (seleÃ§Ã£o em lote e feedback), Watermelon Astrix (pipeline de revisÃ£o), Vercel Web Interface Guidelines e produto existente. | **610 aprovados, 1 ignorado e 8 subtestes aprovados** em 56,17 s; Ruff focado, Django check e migrations passaram. Playwright desktop/mobile confirmou dashboard, filtros, foco, contagem, cartÃµes mÃ³veis, ausÃªncia de overflow e console limpo. Nenhum fornecedor externo foi chamado. SeleÃ§Ã£o em lote de emissÃ£o continua bloqueada atÃ© existir cotaÃ§Ã£o, autorizaÃ§Ã£o e atomicidade reais. |

## PrÃ³xima prova exigida por Ã¡rea

- **IA:** chave e modelo Sonnet 5 jÃ¡ passaram pela contagem gratuita. Faltam limites globais/por escritÃ³rio, consentimento e cenÃ¡rio autorizado de teste cobrado. Verificar resposta, erro recuperÃ¡vel, uso, custo e ausÃªncia de segredo no navegador/log. O PC local exigirÃ¡ teste de preferÃªncia do runtime e virada controlada.
- **Triagem:** escritÃ³rio conecta cada tipo de caixa pelo guia interno; primeiro poll respeita corte/cursor; cada anexo passa por proteÃ§Ã£o, identificaÃ§Ã£o, revisÃ£o e destino escolhido; hash de destino e checklist sÃ£o comprovados. DecisÃµes de taxonomia, formatos, padrÃ£o Windows e retenÃ§Ã£o estÃ£o em [dÃºvidas abertas](duvidas-abertas.md).
- **Serpro, ADN/NFS-e, DomÃ­nio e Siescon:** piloto com contrato, credenciais, certificados e amostras autorizados; verificar repetiÃ§Ã£o, falha, cota, escopo e resultado persistido. NÃ£o chamar um mock de homologaÃ§Ã£o externa.
- **Asaas e contrato manual:** uma fatura, pagamento e eventos idempotentes; contrato manual imune ao webhook; carÃªncia, somente leitura e reativaÃ§Ã£o pela regra confirmada.
- **ProduÃ§Ã£o:** resolver workflow/ambiente de deploy, SMTP/DNS, contatos e termos finais, saÃºde Celery, backup e restauraÃ§Ã£o. Recursos e APIs cobrados requerem confirmaÃ§Ã£o especÃ­fica de custo imediatamente antes da aÃ§Ã£o.
- **Telas:** repetir a auditoria para cada nova tela ou mudanÃ§a material; para os estados jÃ¡ alcanÃ§ados, consultar a [prova registrada](auditoria-ui-2026-09-15.md). ConexÃ£o OAuth, anexos recebidos por e-mail e seus estados de carga/erro aguardam implementaÃ§Ã£o.

Qualquer nova execuÃ§Ã£o acrescenta uma linha com comando/ambiente, resultado e limitaÃ§Ã£o. NÃºmeros de teste nÃ£o devem ficar como promessa permanente no README.
| 16/09 | Guias: carteira real de apuraÃ§Ãµes DomÃ­nio | `FOVGUIAINSS` entrou na allowlist ODBC somente leitura, com recorte de 18 meses, valor positivo e projeÃ§Ã£o mÃ­nima. A tela separa 3.022 apuraÃ§Ãµes locais de 241 empresas das guias oficiais, pesquisa a carteira e mostra empresa, competÃªncia, vencimento e valor reais sem declarar dÃ­vida ou pagamento. [Auditoria Fedrizzi](auditoria-guias-dctfweb-fedrizzi-2026-09-15.md). | 17 testes focados e a suÃ­te completa com **615 aprovados, 1 ignorado e 8 subtestes** passaram; Playwright autenticado na Fedrizzi em desktop/celular validou busca, 30 resultados por pÃ¡gina visual, cartÃµes mÃ³veis, aÃ§Ã£o 309 Ã— 44 px, zero overflow e console limpo. Nenhuma linha DomÃ­nio e nenhum fornecedor externo foram alterados/chamados. Serpro ainda precisa reconciliar declaraÃ§Ã£o, recibo, saldo e guia oficial. |
| 16/09 | DCTFWeb: contrato correto e prova do PDF | `GERARGUIA31` agora recebe categoria/ano/mÃªs conforme o Serpro; HTTP 200 sÃ³ conclui apÃ³s validar o PDF base64. Download oficial reutiliza a evidÃªncia cifrada e nÃ£o cria nova chamada. ApuraÃ§Ãµes importadas entram como `discovered` e nÃ£o podem ser emitidas antes da reconciliaÃ§Ã£o. | 47 testes focados e a su?te completa com **626 aprovados, 1 ignorado e 8 subtestes** passaram, incluindo payload oficial, competÃªncia invÃ¡lida, resposta sem PDF, documento corrompido, liberaÃ§Ã£o de uso e download sem fornecedor. `CONSDECCOMPLETA33` e `CONSRECIBO32` ainda precisam do fluxo pago de consulta e aceite. |
| 16/09 | DCTFWeb: declaraÃ§Ã£o completa e recibo | A apuraÃ§Ã£o abre cotaÃ§Ã£o separada de `CONSDECCOMPLETA33` e `CONSRECIBO32`; cada confirmaÃ§Ã£o reserva consumo, persiste estado/PDF e impede retentativa em resultado incerto. Downloads reutilizam a evidÃªncia cifrada. Demo gera resultado fictÃ­cio sem fornecedor. | **633 aprovados, 1 ignorado e 8 subtestes**; 21 focados. Nenhuma chamada paga foi feita. Falta configurar as tarifas no contrato Fedrizzi, homologar chamada autorizada e reconciliar a declaraÃ§Ã£o com a apuraÃ§Ã£o antes de promover guia para emissÃ£o. Playwright indisponÃ­vel nesta passagem por transporte MCP encerrado. |
| 16/09 | DCTFWeb: consumo migrado para tokens | DeclaraÃ§Ã£o completa, recibo e emissÃ£o de DARF reservam e liquidam `TokenUsageEvent` no mÃ³dulo `integra`. A confirmaÃ§Ã£o mostra peso inteiro, franquia e excedente; tabela/peso ausente bloqueia a operaÃ§Ã£o. O worker ainda concilia eventos legados jÃ¡ enfileirados. | 28 testes focados e suÃ­te completa com **633 aprovados, 1 ignorado e 8 subtestes**. Migration `hub.0030` aplicada. Nenhum peso ou preÃ§o foi inventado para a Fedrizzi e nenhuma chamada paga foi feita. Falta a Ã¡rea de proposta/aceite da tabela de tokens para uso sem administraÃ§Ã£o de banco. |
| 16/09 | Tokens: proposta comercial e aceite do escritÃ³rio | Comercial/Admin da Mewstack monta uma proposta em rascunho com valor Ãºnico do token, mensalidade/franquia da Central Integra, pesos inteiros DCTFWeb e teto mensal. Dono/Admin revisa todos os termos em ConfiguraÃ§Ãµes, confirma explicitamente e escolhe vigÃªncia futura. Termos aceitos congelam; mudanÃ§as exigem nova versÃ£o. O consumo ativo substitui a apresentaÃ§Ã£o legada por chamada. | **634 aprovados, 1 ignorado e 8 subtestes**. ConfiguraÃ§Ã£o local recebeu `TOKEN_BILLING_ENABLED=true`; o padrÃ£o seguro do cÃ³digo continua desligado e o `.env.example` documenta a ativaÃ§Ã£o. Nenhuma cobranÃ§a ou API externa foi acionada. Playwright continuou indisponÃ­vel por transporte MCP encerrado. |
| 16/09 | Parcelamentos: Ã¡rea de trabalho da demonstraÃ§Ã£o | A escolha antes indisponÃ­vel na Central agora abre uma jornada por empresa: consulta fictÃ­cia, acordo PARCSN, consolidaÃ§Ã£o, parcelas paga/disponÃ­vel e emissÃ£o fictÃ­cia de DAS. O estado fica isolado por sessÃ£o e a tela real recusa chamada enquanto tarifa e homologaÃ§Ã£o nÃ£o existem. | **13 testes de demo aprovados**, incluindo isolamento entre dois navegadores e ausÃªncia de mutaÃ§Ã£o compartilhada. Ruff e `manage.py check` passaram. O MCP Playwright permaneceu indisponÃ­vel (`Transport closed`), portanto esta rodada nÃ£o declara inspeÃ§Ã£o visual. Nenhuma chamada Serpro ou cobranÃ§a ocorreu. |
| 16/09 | Demo: ConciliaÃ§Ã£o segura por sessÃ£o | A tela apresenta OFX e candidatos DomÃ­nio sintÃ©ticos, permite resolver uma ambiguidade e mantÃ©m o resultado apenas na sessÃ£o. Upload real fica oculto na demo e o texto afirma que nÃ£o hÃ¡ escrita no DomÃ­nio. | **637 testes aprovados, 1 ignorado e 8 subtestes**; isolamento entre dois visitantes e ausÃªncia de `ReconciliationMatch` compartilhado cobertos. Playwright MCP seguiu indisponÃ­vel (`Transport closed`). |
| 16/09 | Landing: promessa alinhada e acesso Ã  demo | A pÃ¡gina pÃºblica agora oferece a demo fictÃ­cia quando o ambiente estÃ¡ realmente pronto, afirma 14 dias sem cartÃ£o e sem cobranÃ§a automÃ¡tica e explica ativaÃ§Ã£o gradual. Textos de NFS-e, DCTFWeb, Central e recebimento deixaram de prometer integraÃ§Ã£o antes da configuraÃ§Ã£o/homologaÃ§Ã£o. | **639 testes aprovados, 1 ignorado e 8 subtestes**. `ui-ux-pro-max`, Watermelon e as diretrizes Vercel foram consultados; Watermelon nÃ£o retornou referÃªncia prÃ³xima. Playwright MCP permaneceu indisponÃ­vel (`Transport closed`). |
| 16/09 | Caixa DTE migrada para tokens | Consulta da caixa por empresa e abertura de teor/poss?vel ci?ncia receberam pesos pr?prios na proposta da Central Integra. A autoriza??o mostra tokens, franquia e excedente em reais; cada item persiste o evento que permitiu a chamada. Tabela ativa usa `TokenUsageEvent`; trabalhos antigos ainda liquidam `UsageEvent` sem criar uma segunda cobran?a. | Migration `hub.0031` aplicada; **640 testes aprovados, 1 ignorado e 8 subtestes**, Ruff, Django check e schema limpos. Demo respondeu HTTP 200. Nenhuma chamada Serpro ou cobran?a externa foi feita. Watermelon n?o encontrou refer?ncia pr?xima; Playwright MCP permaneceu indispon?vel (`Transport closed`). |
| 16/09 | Guias Fedrizzi: carteira acess?vel e DCTFWeb em lote | O ciclo local da Fedrizzi saiu de `provisioning` para `active` como piloto interno autorizado, sem contrato, pre?o ou cobran?a. A tela autenticada leu 3.145 linhas ODBC e exibiu 3.022 apura??es de 241 empresas ativas; 30 linhas carregadas podem ser selecionadas de uma vez, com pr?via agregada de tokens e autoriza??o at?mica de declara??o ou recibo. A demo grava o lote somente na sess?o. | Valida??o autenticada retornou HTTP 200, 3.022 itens, 30 seletores e nenhum estado vazio antigo. **642 testes aprovados, 1 ignorado e 8 subtestes**; Ruff, Django check, schema e sintaxe JS limpos. Nenhuma consulta Serpro nem cobran?a foi executada. Playwright MCP permaneceu indispon?vel (`Transport closed`) e Watermelon n?o encontrou bloco semelhante. |
| 16/09 | Triagem: configuraÃ§Ã£o operacional de caixa e destino | Dono ou administrador configura na prÃ³pria tela a pasta/etiqueta, data inicial, filtros de remetente e assunto e a ativaÃ§Ã£o da leitura. Os trÃªs coletores aplicam os filtros antes de baixar anexos. O escritÃ³rio tambÃ©m escolhe biblioteca interna ou raiz Windows; o padrÃ£o da pasta mantÃ©m nome da empresa e cÃ³digo DomÃ­nio. Enquanto o agente local nÃ£o validar a raiz Windows, o arquivamento Ã© bloqueado com recuperaÃ§Ã£o explÃ­cita, sem gravar no destino errado. | **646 testes aprovados, 1 ignorado e 8 subtestes**; 47 testes focados de Triagem, Ruff, Django check e schema limpos. Render autenticado da Fedrizzi respondeu HTTP 200. Nenhuma caixa real, scanner, agente Windows ou API externa foi acionada. Watermelon nÃ£o encontrou referÃªncia prÃ³xima; Playwright MCP permaneceu indisponÃ­vel (`Transport closed`). |
| 16/09 | ConfiguraÃ§Ãµes: cobranÃ§a apresentada somente em tokens | A Ã¡rea do escritÃ³rio deixou de exibir franquia e excedente por chamada. Agora mostra somente proposta, valor do token, franquia por mÃ³dulo, pesos, teto, vigÃªncia e consumo. Uma tabela aceita para competÃªncia futura aparece como programada e nÃ£o como vigente; o endpoint legado de polÃ­tica por chamada recusa novas alteraÃ§Ãµes. | **646 testes aprovados, 1 ignorado e 8 subtestes**; 70 testes focados de workspace/contratos, Ruff, Django check e render autenticado da Fedrizzi limpos. Watermelon nÃ£o encontrou referÃªncia prÃ³xima. A auditoria Vercel foi aplicada; Playwright MCP permaneceu indisponÃ­vel (`Transport closed`). |
| 16/09 | Copiloto migrado para a carteira de tokens | O Comercial pode incluir o mÃ³dulo de IA numa proposta com mensalidade, franquia e peso inteiro por resposta. O dono vÃª termos de todos os mÃ³dulos antes do aceite e tambÃ©m apÃ³s a vigÃªncia. Com tabela ativa, `ai.answer` reserva e liquida `TokenUsageEvent`; a auditoria Claude referencia o mesmo evento. Sem termos de IA numa tabela vigente, a operaÃ§Ã£o fica bloqueada pela proteÃ§Ã£o contra mistura de medidores. | Migration `intelligence.0026` aplicada. **648 testes aprovados, 1 ignorado e 8 subtestes**; testes cobrem proposta incompleta, aceite transparente, resposta Sonnet simulada, liquidaÃ§Ã£o e vÃ­nculo de auditoria. Nenhum preÃ§o foi inventado e nenhuma chamada Anthropic foi feita. |
| 16/09 | Triagem: arquivamento Windows comprovado pelo agente | A aprovaÃ§Ã£o cria trabalho isolado por escritÃ³rio. O agente compara a raiz local com a raiz escolhida, recusa escape e reparse points, baixa sÃ³ o anexo validado, grava temporÃ¡rio, confere tamanho/SHA-256 e renomeia atomicamente. A tela separa fila, cÃ³pia, falha recuperÃ¡vel e destino confirmado; `Arquivado` sÃ³ ocorre apÃ³s a prova. | **651 testes aprovados, 1 ignorado e 8 subtestes** em 59,34 s; 100 testes focados de Triagem/workspace, Ruff, Django e os dois projetos .NET passaram. Nenhuma pasta real foi alterada. A homologaÃ§Ã£o no PC e compartilhamento Windows do primeiro escritÃ³rio ainda Ã© obrigatÃ³ria. Watermelon nÃ£o encontrou referÃªncia prÃ³xima; Playwright MCP permaneceu indisponÃ­vel (`Transport closed`). |

| 16/09 | Parcelamentos PARCSN: operaÃ§Ã£o real preparada | A Ã¡rea de trabalho pesquisa empresa/CNPJ/cÃ³digo DomÃ­nio, permite selecionar todas as linhas exibidas ou um lote de atÃ© 30, calcula tokens/excedente antes da autorizaÃ§Ã£o, persiste cada tentativa e protocolo, consulta pedidos/detalhe/parcelas e emite DAS. O PDF validado Ã© baixado do resultado salvo sem nova chamada. Falha de transporte fica em resultado incerto e nÃ£o Ã© repetida automaticamente. | **656 testes aprovados, 1 ignorado e 8 subtestes**; 14 testes focados de parser/operaÃ§Ã£o passaram. Django, migrations e Ruff passaram. A migration 0032 foi aplicada no banco local. Nenhuma chamada Serpro ocorreu. O piloto real continua obrigatÃ³rio e depende de tabela de tokens aceita; Playwright permaneceu indisponÃ­vel (Transport closed) e os navegadores CUA nÃ£o estavam disponÃ­veis. |

| 16/09 | Guias/DCTFWeb: agrupamento operacional validado na Fedrizzi | O DSN real retornou 3.145 componentes no recorte; 3.022 pertencem Ã s 562 empresas ativas. A fila agora agrupa duplicidades por empresa/competÃªncia em **2.943 competÃªncias para 241 empresas**, mostra quantidade de componentes, soma local e intervalo de vencimentos e gera uma Ãºnica seleÃ§Ã£o DCTFWeb por competÃªncia. | GET autenticado real retornou 200, 30 competÃªncias visÃ­veis e nenhum texto antigo de fonte ausente. 15 testes focados passaram. Nenhuma linha ODBC foi alterada e nenhuma chamada Serpro ocorreu. Watermelon nÃ£o encontrou referÃªncia prÃ³xima; Playwright permaneceu indisponÃ­vel (Transport closed). |

| 16/09 | DCTFWeb: reconciliaÃ§Ã£o entre documentos, DomÃ­nio e emissÃ£o | Depois que declaraÃ§Ã£o completa e recibo ficam disponÃ­veis, a confirmaÃ§Ã£o relÃª a empresa/competÃªncia no ODBC, agrega componentes e cria ou atualiza a guia `ready` com referÃªncia tÃ©cnica hash. Valores do navegador sÃ£o ignorados; ausÃªncia de qualquer PDF ou desaparecimento da apuraÃ§Ã£o bloqueia a promoÃ§Ã£o. A tela mantÃ©m a soma como cÃ¡lculo DomÃ­nio e manda conferir o valor oficial no DARF. | **658 testes aprovados, 1 ignorado e 8 subtestes**. Ruff, Django e migrations passaram. Nenhuma chamada Serpro ocorreu. Playwright continuou indisponÃ­vel (Transport closed). |
| 16/09 | NFS-e ADN: cliente, checkpoint e Ã¡rea de trabalho | Implementado `GET /contribuintes/DFe/{NSU}` com mTLS A1, CNPJ raiz, limite de 50 documentos, base64/gzip, XML seguro, lote transacional, dedupe por empresa, lease, backoff e espera de uma hora ao alcanÃ§ar o maior NSU. A tela mostra cobertura, status, erros, frescor e permite ativar/pausar/repetir atÃ© 100 empresas exibidas. `NFSE_ADN_SYNC_ENABLED` fica falso atÃ© o piloto restrito autorizado. | **670 testes aprovados, 1 ignorado e 8 subtestes** em 61,78 s. Ruff, Django, migrations e `git diff --check` passaram. A Fedrizzi renderizou 100 empresas na carteira. A demo provou progresso isolado por sessÃ£o sem alterar o escritÃ³rio central. Nenhuma chamada ADN ocorreu; Playwright permaneceu indisponÃ­vel (`Transport closed`). |

## 16/09/2026 ? console de escrit?rios e Concilia??o

- A lista de escrit?rios do console deixou de usar uma coluna estreita de bot?es ?Abrir?: a linha inteira agora ? um link sem?ntico, com foco vis?vel e composi??o m?vel em cart?o.
- A Concilia??o passou a exibir evid?ncia de `AccountingEntry`, comparar candidatos das duas fontes e preservar decis?es manuais na reconstru??o.
- Valida??o local: 671 testes aprovados, 1 ignorado e 8 subtestes; Ruff, `manage.py check` e migrations sem pend?ncias.
- A inspe??o Playwright permaneceu indispon?vel porque o MCP retornou `Transport closed`; a valida??o visual em navegador real ainda precisa ser repetida.

## 16/09/2026 ? cust?dia central do certificado Integra Contador

- O Console Mewstack agora recebe `.pfx`/`.p12` de at? 2 MB, valida senha, chave privada e certificado antes de salvar.
- PKCS#12 e senha ficam cifrados com AES-256-GCM no banco; a tela mostra somente nome, sujeito, validade e os 12 ?ltimos caracteres do SHA-256. N?o existe rota de download.
- O cliente Integra usa primeiro o certificado armazenado; `INTEGRA_CERTIFICATE_PATH` permanece apenas como fallback legado.
- Migration `platform.0032` aplicada localmente; 44 testes focados aprovados.
## 18/09/2026 â€” Etapa 02 concluÃ­da localmente (V-009)

- Fechada a etapa de cadastro, acesso e administraÃ§Ã£o no nÃ­vel de implementaÃ§Ã£o/teste local. As regras comerciais D-79 estÃ£o documentadas; a integraÃ§Ã£o de cobranÃ§a pertence Ã  etapa 10.
- APIs, isolamento e demonstraÃ§Ã£o foram executados em banco de testes; 22 testes de autorizaÃ§Ã£o/API e 4 testes de isolamento da demo passaram. O browser confirmou MFA, painel autenticado, equipe, empresas, configuraÃ§Ãµes, foco, responsividade e console limpo.
- A massa demo nÃ£o foi regravada: o comando recusou corretamente usar um slug operacional existente. SMTP/DNS/Brevo ficam para homologaÃ§Ã£o integrada na etapa 12 por D-77/D-78.
## 18/09/2026 â€” Etapa 03 iniciada: contrato DomÃ­nio Fedrizzi (V-010)

- A leitura autorizada do conector existente passou: 4 consultas fixas, 5 objetos, 13.875 linhas e nenhuma coluna obrigatÃ³ria ausente. A descoberta de 500 objetos/4.733 colunas sÃ³ confirmou metadados jÃ¡ registrados; nÃ£o imprimiu ou gravou dados DomÃ­nio.
- D-80 fixa o serviÃ§o nativo CICA como pacote Ãºnico. O Python fica somente para diagnÃ³stico/migraÃ§Ã£o atÃ© a sincronizaÃ§Ã£o nativa v2 estar homologada.
- Implementada a primeira projeÃ§Ã£o nativa: empresas DomÃ­nio em pÃ¡ginas de 500 via API v2 autenticada. O teste do agente passou e o serviÃ§o .NET compilou em Release sem aviso; uma pÃ¡gina interrompida nÃ£o desativa empresas ausentes.
- A estaÃ§Ã£o Fedrizzi tem DSN `contabil` SQL Anywhere 17 e permissÃµes/ferramentas para instalaÃ§Ã£o. O MSI foi gerado, mas nÃ£o instalado: nÃ£o existe endpoint HTTPS CICA nem CA de agente configurada, portanto instalar agora criaria serviÃ§o falho. V-011 registra o procedimento e a dependÃªncia sem expor DSN ou dados.

## 18/09/2026 â€” DependÃªncias de produÃ§Ã£o centralizadas na etapa 12 (D-87)

- O responsÃ¡vel definiu que toda atividade dependente do site em produÃ§Ã£o serÃ¡ feita somente na etapa 12.
- As etapas 01â€“11 permanecem responsÃ¡veis por implementaÃ§Ã£o, configuraÃ§Ã£o sem segredos, testes locais/isolados e documentaÃ§Ã£o. Nenhum deploy, credencial externa de produÃ§Ã£o, chamada real, piloto ou custo foi acionado por este registro.

## 18/09/2026 â€” Etapa 04 iniciada: descoberta Siescon (V-029)

- A inspeÃ§Ã£o local de metadados encontrou drivers SQL Anywhere 16/17, mas nenhum DSN, driver ou instalaÃ§Ã£o identificada como Siescon. NÃ£o foram lidos dados nem expostos segredos.
- O prÃ³ximo passo exige o contrato tÃ©cnico de Q-33 por canal seguro: versÃ£o do Siescon, mecanismo de leitura autorizado, acesso de homologaÃ§Ã£o e layout de exportaÃ§Ã£o/importaÃ§Ã£o. Sem isso, um adaptador seria especulativo e nÃ£o serÃ¡ implementado.

## 18/09/2026 â€” Etapa 04: base de exportaÃ§Ã£o neutra (V-030)

- `AccountingExport` agora registra destino e versÃ£o do adaptador. O layout DomÃ­nio continua preservado; Siescon Ã© recusado explicitamente atÃ© a revisÃ£o de contrato/layout, sem gerar arquivo ou escrever no sistema de origem.
- A fonte Siescon foi modelada e a matriz de capacidades foi registrada. A suÃ­te focada aprovou 36 testes; migraÃ§Ãµes e Ruff passaram. NÃ£o houve conexÃ£o ou exportaÃ§Ã£o Siescon.

## 22/09/2026 â€” Etapa 11, ondas 0 a 2 da revisÃ£o total de telas (V-100)

- Matriz das 89 rotas de interface (49 telas, 40 aÃ§Ãµes/downloads) registrada em `docs/planejamento/matriz-telas-2026-09-22.md`; varredura GET autenticada e passagem por 20 telas em 375 px sem overflow horizontal ou erro de console.
- DemonstraÃ§Ã£o voltou Ã  home: o `.env` local apontava `cica-demo` e a organizaÃ§Ã£o fictÃ­cia Ã© `escritorio-demo`. A faixa de demonstraÃ§Ã£o ganhou "Sair da demonstraÃ§Ã£o", que encerra a sessÃ£o e descarta o progresso do visitante.
- `GET /sair/` respondia 405 sem corpo (Django 5.0 removeu logout por GET; o projeto usa 6.0.8). Passou a responder com pÃ¡gina de confirmaÃ§Ã£o; o logout continua em POST, com teste de regressÃ£o.
- `refuse()` ganhou `kind="unavailable"`: 24 recusas de estado deixaram de ser rotuladas como falta de permissÃ£o. Estado vazio ganhou parcial Ãºnico e os dois casos fora do contrato foram convertidos.
- SuÃ­te completa no `.venv`: 781 aprovados, 2 ignorados. Ondas 3 a 8 continuam abertas; nada foi homologado.

## 22/09/2026 â€” Etapa 11, ondas 1 a 4 da revisÃ£o total de telas (V-101)

- FundaÃ§Ã£o: `.inline-alert` ganhou estilo real (era texto sem forma) com contraste AA calculado nos dois temas; aÃ§Ãµes em lote sÃ³ aparecem apÃ³s seleÃ§Ã£o em quatro filas; separador de milhar pt-BR ligado; avisos de demonstraÃ§Ã£o deixaram de repetir a faixa global.
- NÃºcleo diÃ¡rio: revisÃµes de NFS-e ganharam situaÃ§Ã£o e origem do acumulador; Empresas ganhou filtro e coluna de certificado e de revisÃ£o aberta; Caixa DTE e VisÃ£o geral passaram a mostrar a idade da pendÃªncia.
- Processamento: o detalhe do movimento da ConciliaÃ§Ã£o parou de perder filtro e pÃ¡gina; os indicadores mostram valor dos dois lados; o destino Windows da Triagem mostra saÃºde do agente e prova da Ãºltima gravaÃ§Ã£o.
- SuÃ­te completa no `.venv`: 788 aprovados, 2 ignorados. Ruff aprovado. Ondas 5 a 8 continuam abertas; nada foi homologado.

## 22/09/2026 â€” Etapa 11, landing e ondas 5 a 8 da revisÃ£o total (V-102)

- Landing: seÃ§Ã£o de marca virou seÃ§Ã£o de problema, contagem errada de etapas corrigida, "Entrar" voltou ao cabeÃ§alho no celular e cinco links passaram ao alvo mÃ­nimo de 24 px. O consentimento do cadastro ganhou nome acessÃ­vel completo.
- Onda 5: Radar com filtro de perÃ­odo, resumo e marca de "publicaÃ§Ã£o coletada"; Copiloto com limite explÃ­cito de rascunho e aviso de resposta sem fonte; aprendizado com vazio Ãºtil e ficha de escopo, diferenÃ§a e responsÃ¡vel.
- Onda 6: console Mewstack inspecionado visualmente pela primeira vez (base fictÃ­cia, sem senha digitada e sem contornar MFA), painel reorganizado por exceÃ§Ã£o, tÃ­tulo do detalhe corrigido e Equipe deixou de expor as contas de outros visitantes da demonstraÃ§Ã£o.
- Onda 7: tutorial guiado implementado â€” catÃ¡logo declarativo, preferÃªncia versionada por pessoa, diÃ¡logo nativo com Pular/Voltar/Fechar, botÃ£o "Como usar" e progresso sÃ³ em sessÃ£o na demonstraÃ§Ã£o.
- Onda 8: auditoria contra as Vercel Web Interface Guidelines nas superfÃ­cies alteradas, varredura em 375 px sem overflow e console limpo. SuÃ­te no `.venv`: 796 aprovados, 2 ignorados; Ruff e `makemigrations --check` limpos.
- Continuam abertos: regressÃ£o por perfil, leitor de tela, temas lado a lado, viewports 1024/768 e a configuraÃ§Ã£o do console sob MFA. Nada foi homologado.

## 22/09/2026 â€” Entrada da demonstraÃ§Ã£o resolvida pela organizaÃ§Ã£o, nÃ£o pelo slug (V-103)

- O `.env` corrigido nÃ£o bastava: `load_dotenv` nÃ£o sobrescreve variÃ¡vel jÃ¡ no ambiente, entÃ£o o servidor em execuÃ§Ã£o manteve `cica-demo` mesmo depois do autoreload trazer o cÃ³digo novo.
- `demo_office()` passou a usar o slug configurado quando ele existe e, caso contrÃ¡rio, a Ãºnica organizaÃ§Ã£o ativa com `is_demo=True`; duas marcadas mantÃªm a entrada fechada.
- Verificado no servidor do responsÃ¡vel sem reiniciar o processo; dois testes de regressÃ£o adicionados. SuÃ­te: 798 aprovados, 2 ignorados.

## 22/09/2026 â€” Chave de criptografia do banco de desenvolvimento (V-104)

- A massa fictÃ­cia de `db.sqlite3` estava cifrada com `test-v1` (settings de teste) e o desenvolvimento usa `local-v1`: a VisÃ£o geral quebrava ao ler NFS-e. `test-v1` entrou no mapa de chaves do `.env` local, com `local-v1` seguindo como ativa; nada foi apagado.
- `config/settings/local.py` passou a usar `load_dotenv(override=True)`, para que o `.env` venÃ§a o ambiente herdado pelo autoreload â€” a mesma armadilha que escondeu a demonstraÃ§Ã£o em V-103.
- Verificado em processo novo: chaves carregadas, documento decifrado e `/app/` em 200. SuÃ­te: 798 aprovados, 2 ignorados.

## 22/09/2026 â€” NFS-e: classificaÃ§Ã£o e barra de filtros (V-105)

- OrientaÃ§Ã£o guiada nÃ£o foca mais o texto do passo: o anel de foco aparecia em toda tela aberta porque `:focus-visible` casa com foco programÃ¡tico em `tabindex="-1"`. Passo anunciado por regiÃ£o viva, foco inicial em â€œAvanÃ§arâ€.
- A porcentagem de confianÃ§a saiu da NFS-e, da fila de revisÃµes, da VisÃ£o geral, do detalhe da revisÃ£o e do manifesto da demonstraÃ§Ã£o. Nova coluna **ClassificaÃ§Ã£o** (Classificada / NÃ£o classificada) antes do acumulador.
- A barra de filtros da carteira virou uma linha sÃ³ e aplica a cada mudanÃ§a, trocando apenas a regiÃ£o de resultados (atualizaÃ§Ã£o local, WCAG 3.2.2); o botÃ£o de envio permanece para quem estÃ¡ sem JavaScript.
- Verificado no servidor isolado de revisÃ£o em 1440 px e 375 px. SuÃ­te: 799 aprovados, 2 ignorados.

## 22/09/2026 â€” Parcelamentos funcional e revisÃ£o da importaÃ§Ã£o da ConciliaÃ§Ã£o (V-106)

- Parcelamentos: consulta direta na empresa em foco, detalhe do acordo renderizado (antes era buscado e pago, mas nunca exibido), carteira da demonstraÃ§Ã£o marca a consulta, parcela em atraso/mÃªs atual, reemissÃ£o de DAS falho, liberaÃ§Ã£o auditada de "resultado a confirmar" (antes bloqueava para sempre), atualizaÃ§Ã£o automÃ¡tica enquanto hÃ¡ fila e botÃµes com estado de envio.
- ConciliaÃ§Ã£o: importador OFX paralelo removido da tela; o envio Ãºnico alimenta as duas filas; perÃ­odo descartado removido; campo Empresa desalinhado corrigido; validaÃ§Ã£o de formato, tamanho e quantidade antes do envio; progresso ao vivo; etapa com nome legÃ­vel; demonstraÃ§Ã£o sem upload compartilhado; contadores da demonstraÃ§Ã£o sem depender do filtro.
- Verificado no servidor isolado em 1366 px e 375 px. Detalhes e limites em V-106.

## V-141 ? Assistente de configuracao retomavel

Implementado em 23/09/2026 sob D-122. Cada etapa pendente mantem seu estado e encaminha o administrador para a acao correspondente, sem ativar modulos, integracoes ou consumo. Validacao focalizada: 72 testes aprovados; regressao completa: 864 aprovados, 2 ignorados e 11 subtestes.


## V-142 â€” Roteiro do responsÃ¡vel para liberaÃ§Ã£o

23/09/2026. Criado `roteiro-do-responsavel-para-liberacao.md`, com as cinco aÃ§Ãµes iniciais e instruÃ§Ãµes objetivas por frente: o que o responsÃ¡vel providencia/decide, o que fornecedor e desenvolvimento fazem, como validar e que evidÃªncia encerra cada etapa. O documento aponta Q-33 e Q-39 como contratos tÃ©cnicos indispensÃ¡veis, preserva a leitura Ãºnica do backup DomÃ­nio Web, exige polÃ­tica/valores aprovados antes de IA ou cobranÃ§a e nÃ£o transforma documentaÃ§Ã£o em homologaÃ§Ã£o. Nenhum ambiente, segredo, chamada, dado real, contrataÃ§Ã£o ou custo foi acionado.

## V-143 â€” Primeiras correÃ§Ãµes da central operacional

24/09/2026. Carteira de colaborador agora exige atribuiÃ§Ã£o ativa e revogar a Ãºltima nÃ£o amplia acesso. Administrador local mantÃ©m visÃ£o total. PrÃ©via/fila ordenam pelo prazo efetivo, deixando sem prazo ao final. D-123/D-124 registrados antes das mudanÃ§as; testes de DTE/Parcelamentos atualizados para atribuiÃ§Ã£o explÃ­cita. RegressÃ£o integral: 869 aprovados, 2 ignorados e 15 subtestes em 77,61 s; Ruff, MyPy, Django e migraÃ§Ãµes sem pendÃªncias. Playwright MCP indisponÃ­vel (Transport closed). PrÃ³xima execuÃ§Ã£o: transformar a VisÃ£o geral na agenda pessoal e agregar fechamentos, mantendo separados escopo de leitura, responsabilidade pela tarefa e gestÃ£o administrativa. O checklist aberto estÃ¡ na etapa 11; estas correÃ§Ãµes nÃ£o encerram a meta.

## V-144 â€” Agenda pessoal como entrada da VisÃ£o geral

24/09/2026. D-125 separa Meu trabalho, Carteira e GestÃ£o. PaginaÃ§Ã£o de 30, agrupamento por prazo, filtro no recorte e responsÃ¡vel visÃ­vel substituem a prÃ©via de seis atividades. Testes de fronteira, perfil, filtro e segunda pÃ¡gina; 89 focados e regressÃ£o integral de 871 aprovados/2 ignorados/15 subtestes. Ruff, MyPy, Django e migraÃ§Ãµes passaram. UI/UX Pro Max, Watermelon e guidelines consultados; fontes e limites na etapa 11. Playwright indisponÃ­vel por Transport closed; nenhuma aba aberta. PrÃ³ximo passo: agregar fechamentos por empresa/competÃªncia/Ã¡rea, evidÃªncias e impedimentos sem presumir que uma lista vazia significa fechamento.

## V-145 â€” RecorrÃªncia mensal recuperÃ¡vel

24/09/2026. D-126, cursor por atribuiÃ§Ã£o (migration 0054), rotina transacional e tarefa Beat horÃ¡ria implementados; responsÃ¡veis invÃ¡lidos ficam sem atribuiÃ§Ã£o, com histÃ³rico. Primeira geraÃ§Ã£o e retomada/pause respeitam mÃªs corrente e limite por lote sem perder cursor. DocumentaÃ§Ã£o de falha/retomada no manual de homologaÃ§Ã£o. 878 testes aprovados, 2 ignorados, 19 subtestes; Ruff, MyPy, Django e migraÃ§Ãµes passaram. NÃ£o aplicado ao banco operacional nem ativado em produÃ§Ã£o. PrÃ³ximo passo: fechamentos agregados na agenda e integraÃ§Ã£o das pendÃªncias/retornos dos mÃ³dulos; concorrÃªncia PostgreSQL e operaÃ§Ã£o publicada permanecem sem prova.

## V-146 â€” Regra compartilhada de conclusÃ£o comprovada

24/09/2026. Identificada e corrigida conclusÃ£o falsa em assess_closing, que antes contava somente work_status. D-127 exige requisitos atuais e retorna causas; conclusÃ£o manual usa a mesma funÃ§Ã£o, inclusive para repetir uma aÃ§Ã£o jÃ¡ marcada concluÃ­da. Testes preservam pagamento separado e modo humano sem ERP. RegressÃ£o: 881 aprovados, 2 ignorados, 21 subtestes; Ruff, MyPy, Django e migraÃ§Ãµes sem pendÃªncia. Checklist e manual externo atualizados. PrÃ³xima execuÃ§Ã£o: implementar apresentaÃ§Ã£o de fechamentos por empresa/Ã¡rea/competÃªncia considerando todo o conjunto autorizado, com causas e navegaÃ§Ã£o, sem reduzir fechamento Ã s tarefas pessoais. Depois ligar mÃ³dulos/observaÃ§Ãµes e validar jornadas e fontes. NÃ£o houve mudanÃ§a de interface nem publicaÃ§Ã£o nesta entrega.

## V-147 â€” Fechamentos na VisÃ£o geral

24/09/2026. D-128 registrado antes da implementaÃ§Ã£o. ServiÃ§o de apresentaÃ§Ã£o, partial e estilos integram requisitos de fechamento na agenda sem confundir responsabilidade pessoal com conjunto da empresa. CompetÃªncia e paginaÃ§Ã£o preservadas nos links; sem requisitos Ã© ausÃªncia de cobertura. 884 testes aprovados/2 ignorados/21 subtestes; checagens tÃ©cnicas passaram. UI/UX Pro Max, Watermelon e guidelines utilizados; Playwright segue indisponÃ­vel por Transport closed. PrÃ³ximo passo: ligar pendÃªncias e resultados dos mÃ³dulos Ã s atividades/observaÃ§Ãµes de fonte de forma idempotente, com evidÃªncias e recuperaÃ§Ã£o, sem promover estados nÃ£o homologados. Checklist/manual atualizados; objetivo segue ativo.

## V-148 â€” Ponte da revisÃ£o NFS-e para a central

24/09/2026. D-129 e migration 0055; serviÃ§o idempotente ligado Ã  captura e decisÃ£o humana. Resolve_review passou a bloquear o caso em transaÃ§Ã£o e inclui artefato, histÃ³rico e atividade no mesmo commit. EvidÃªncia preserva autor/data, sem afirmar ERP fechado/importado. RecuperaÃ§Ã£o local por escritÃ³rio documentada. 889 testes aprovados/2 ignorados/21 subtestes; Ruff/MyPy/Django/migraÃ§Ãµes passaram. PrÃ³ximas aÃ§Ãµes: ligaÃ§Ã£o visual ao caso de origem e integraÃ§Ã£o dos demais mÃ³dulos com estados/evidÃªncias prÃ³prias; nÃ£o substituir aceitaÃ§Ã£o oficial por conclusÃ£o local. Meta continua ativa; nenhum ambiente publicado foi alterado.

## V-149 â€” Triagem conectada Ã  atividade de arquivamento

24/09/2026. D-130 e migration 0056; transiÃ§Ãµes humanas, seguranÃ§a e agente atualizam vÃ­nculo Ãºnico por arquivo identificado. AprovaÃ§Ã£o fica pendente, falha/rejeiÃ§Ã£o impedem, arquivamento com destino/data/hash conclui somente o trabalho local. Itens sem empresa ficam na fila prÃ³pria. RecuperaÃ§Ã£o explÃ­cita por escritÃ³rio documentada. RegressÃ£o de 891 aprovados, 2 ignorados e 21 subtestes; correÃ§Ã£o posterior de compatibilidade AF_UNIX revalidada separadamente conforme VALIDACOES. Nenhuma chamada externa ou cÃ³pia operacional realizada. PrÃ³ximas aÃ§Ãµes: navegaÃ§Ã£o atividade/origem; conectar ConciliaÃ§Ã£o/Serpro/folha/Radar; finalizar identificaÃ§Ã£o de documentos e validar jornadas reais. Meta permanece ativa.

## V-150 â€” AÃ§Ã£o contextual e proteÃ§Ã£o de escrita

24/09/2026. D-131 registrado e implementado: origem da atividade acessÃ­vel por link, permissÃµes separadas de consulta/escrita e bloqueio efetivo ao auditor/financeiro nos serviÃ§os. Detalhe preserva tokens e layout; fontes e auditoria de UI na etapa 11. RegressÃ£o de 893 aprovados/2 ignorados/23 subtestes; checagens tÃ©cnicas passaram. Playwright segue sem transporte, sem aba aberta. PrÃ³ximo passo: atribuiÃ§Ã£o explÃ­cita de tarefas de mÃ³dulo/avulsas e histÃ³rico de redistribuiÃ§Ã£o, seguida das demais pontes e fonte-observaÃ§Ã£o; testes atuais nÃ£o comprovam jornada externa nem produto completo.

## V-151 â€” ResponsÃ¡vel explÃ­cito alimenta a agenda pessoal

24/09/2026. D-132 e assign_activity: formulÃ¡rio no detalhe, destinatÃ¡rios autorizados, motivo/histÃ³rico, detecÃ§Ã£o de alteraÃ§Ã£o concorrente e recusa em tarefa encerrada. Corrigida renderizaÃ§Ã£o de atividade sem responsÃ¡vel. 895 testes aprovados/2 ignorados/23 subtestes; checagens tÃ©cnicas passaram. Guia de atribuiÃ§Ã£o/recuperaÃ§Ã£o e checklist atualizados; UI sem validaÃ§Ã£o renderizada pelo transporte Playwright indisponÃ­vel. PrÃ³ximas aÃ§Ãµes: conectar ConciliaÃ§Ã£o/Serpro/folha/Radar e tratar observaÃ§Ãµes de fontes, mantendo distinÃ§Ãµes de aceitaÃ§Ã£o/importaÃ§Ã£o real; concluir testes integrados e homologaÃ§Ã£o. Objetivo segue ativo.

## V-152 â€” ObservaÃ§Ãµes ordenadas e repetÃ­veis

24/09/2026. D-133: aplicada ordem por dimensÃ£o, repetiÃ§Ã£o exata, preservaÃ§Ã£o de fotografia/estados, tratamento de conflitos e evidÃªncia da observaÃ§Ã£o aplicada. Falha da primeira execuÃ§Ã£o era fixture que sobrescrevia o estado com instÃ¢ncia antiga; corrigida e regressÃ£o repetida atÃ© 897 aprovados/2 ignorados/23 subtestes. Checagens tÃ©cnicas passaram; checklist e manual atualizados. PrÃ³ximas aÃ§Ãµes: conectar resultados persistidos de ConciliaÃ§Ã£o/Serpro/folha/Radar e adaptadores comprovados, com semÃ¢ntica explÃ­cita; nÃ£o representar guia/PDF disponÃ­vel como obrigaÃ§Ã£o aceita. Meta permanece ativa.

## V-153 â€” ConciliaÃ§Ã£o ligada Ã  atividade local

24/09/2026. D-134 e migration 0057: projeÃ§Ã£o Ãºnica por arquivo, comprovaÃ§Ã£o por movimento, reabertura e recuperaÃ§Ã£o explÃ­cita. ValidaÃ§Ã£o final com 898 aprovados/2 ignorados/23 subtestes; checagens tÃ©cnicas passaram. Sem integraÃ§Ã£o externa ou mudanÃ§a de template. Checklist e manual registram limites e comando de recomposiÃ§Ã£o. PrÃ³xima execuÃ§Ã£o: corrigir reconfirmaÃ§Ã£o apÃ³s desfazimento preservando histÃ³rico, completar navegaÃ§Ã£o Ã  origem seguindo workflow UI obrigatÃ³rio, ligar demais mÃ³dulos/fontes e validar jornada integrada. NÃ£o considerar essa ponte como prova de importaÃ§Ã£o ERP nem conclusÃ£o do objetivo.

## V-154 â€” Ciclo de desfazimento e reconfirmaÃ§Ã£o

24/09/2026. D-135 e migration 0058: decisÃµes preservadas, legado identificado, reconfirmaÃ§Ã£o revalida capacidade e atualiza atividade na mesma transaÃ§Ã£o. 899 aprovados/2 ignorados/23 subtestes; 8 testes de pontes repetidos apÃ³s ajuste de tipagem; checagens tÃ©cnicas passaram. Nenhuma integraÃ§Ã£o real ou alteraÃ§Ã£o de template. PrÃ³ximo passo: navegaÃ§Ã£o da atividade ao arquivo e apresentaÃ§Ã£o das decisÃµes com workflow UI obrigatÃ³rio, seguida das pontes Serpro/folha/Radar e adaptadores comprovados. Validar PostgreSQL/volume e jornada externa; objetivo permanece ativo.

## V-155 â€” Contexto do arquivo acessÃ­vel pela atividade

24/09/2026. D-136: link protegido, filtro explÃ­cito no destino, busca/paginaÃ§Ã£o sem perder arquivo e retorno Ã  atividade. CenÃ¡rio inicialmente sem mÃ³dulo habilitado corrigido; 57 testes passaram e 9 foram repetidos apÃ³s reforÃ§ar recorte de movimentos. Auditoria UI registrada, Playwright sem transporte; nenhuma sessÃ£o aberta. PrÃ³ximo passo: apresentar histÃ³rico de decisÃµes no movimento, seguir integraÃ§Ãµes Serpro/folha/Radar e fontes comprovadas; validar jornada renderizada e ambiente externo. Meta ativa.

## V-156 â€” DecisÃµes consultÃ¡veis no fluxo da ConciliaÃ§Ã£o

24/09/2026. D-137 implementado; corrigida apresentaÃ§Ã£o de aÃ§Ãµes para perfil consultivo. 57 testes focados passaram apÃ³s verificaÃ§Ãµes de histÃ³rico/escape/paginaÃ§Ã£o/auditor; checagens tÃ©cnicas passaram. Manual e checklists atualizados; navegador indisponÃ­vel, sem prova visual. PrÃ³xima execuÃ§Ã£o: conectar resultados persistidos dos mÃ³dulos restantes (Serpro, folha, Radar) Ã s atividades e observaÃ§Ãµes, seguindo capacidades reais e sem transformar guia/documento em aceite oficial. Continuar revisÃ£o integrada, PostgreSQL/volume e homologaÃ§Ã£o externa. Meta ativa.

## V-157 â€” Fotografias de folha acessÃ­veis pela importaÃ§Ã£o

24/09/2026. D-138 e migration 0059 ligam rotina antes sem chamador Ã  entrada existente. GravaÃ§Ã£o atÃ´mica de lote, conflito de referÃªncia recusado e documento informado disponÃ­vel na ficha. Teste web completo e regressÃ£o 902/2/23 conforme VALIDACOES; checagens tÃ©cnicas passaram. Manual/modelo CSV entregues. PrÃ³ximo passo: prÃ©via detalhada e atividade de conferÃªncia por empresa/competÃªncia, com reabertura diante de dados novos e comprovaÃ§Ã£o humana vigente; seguir Serpro/Radar e fontes comprovadas. NÃ£o considerar importaÃ§Ã£o local como homologaÃ§Ã£o ERP ou conclusÃ£o da meta.

## V-158 â€” ConferÃªncia da folha acompanha novos recebimentos

24/09/2026. D-139 e migration 0060 implementados: atividade Ãºnica, reabertura, evidÃªncia humana posterior e recuperaÃ§Ã£o explÃ­cita. RegressÃ£o 903/2/23 e checagens tÃ©cnicas passaram. Sem novo template ou alegaÃ§Ã£o visual/externa. PrÃ³xima execuÃ§Ã£o: atalho contextual atividade â†’ comparaÃ§Ã£o e prÃ©via de folha antes de confirmar; continuar Serpro/Radar e observaÃ§Ãµes de fontes homologadas, testes de concorrÃªncia/volume e validaÃ§Ã£o de jornada. Meta permanece ativa.

## V-159 â€” Atividade da folha mantÃ©m contexto da competÃªncia

24/09/2026. D-140 implementado com links de ida/retorno, filtro persistente e escopo revalidado. 106 testes focados/8 subtestes e checagens tÃ©cnicas passaram. Auditoria UI documentada; Playwright indisponÃ­vel sem prova visual. PrÃ³xima execuÃ§Ã£o: prÃ©via detalhada antes da importaÃ§Ã£o, seguida das pontes Serpro/Radar e fontes comprovadas; continuar validaÃ§Ã£o integrada e homologaÃ§Ãµes. Meta ativa.

## V-160 â€” Conferir linhas antes de importar folha

24/09/2026. D-141 implementado com prÃ©via paginada, empresa/valores explÃ­citos, isolamento consultivo e nenhuma gravaÃ§Ã£o em GET. 80 testes focados e checagens tÃ©cnicas passaram. Playwright sem transporte e CUA sem navegador habilitado; nenhum resultado visual presumido. PrÃ³xima execuÃ§Ã£o: integrar resultados persistidos de Serpro/Radar Ã  central, respeitando efeitos/estados comprovados; avanÃ§ar observaÃ§Ãµes de fontes e homologaÃ§Ã£o, concorrÃªncia/volume e validaÃ§Ã£o visual quando disponÃ­vel. Meta ativa.

## V-161 â€” ComunicaÃ§Ã£o DTE alimenta anÃ¡lise humana

24/09/2026. D-142 e migration 0061: mensagem persistida gera atividade Ãºnica, abertura comprovada fornece evidÃªncia de consulta e resultado incerto impede conclusÃ£o. PermissÃ£o de ciÃªncia agora exige carteira vigente no serviÃ§o antes de consumo/provedor. AtualizaÃ§Ã£o da central ocorre apÃ³s commit do recibo, com recuperaÃ§Ã£o local por sync_dte_activities. Teste de falha encontrou incompatibilidade do callback parcial com o tratamento de erros do Django; substituÃ­do por funÃ§Ã£o nomeada, mantendo o recibo recuperÃ¡vel. Resultados finais em VALIDACOES.md.

PrÃ³xima execuÃ§Ã£o: navegaÃ§Ã£o contextual ao resumo seguro DTE, demais resultados Serpro/Radar e integraÃ§Ã£o das observaÃ§Ãµes Ã s fontes comprovadas. Continuar validaÃ§Ã£o visual, concorrÃªncia PostgreSQL, volume e homologaÃ§Ã£o externa. Nenhuma chamada real, custo ou publicaÃ§Ã£o nesta entrega; meta ativa.

## V-162 â€” AnÃ¡lise DTE precisa corresponder ao teor disponÃ­vel

24/09/2026. RevisÃ£o encontrou confirmaÃ§Ã£o anterior satisfazendo conclusÃ£o apÃ³s abertura. D-143 implementado com verificaÃ§Ã£o direta do recibo, reabertura auditada e preservaÃ§Ã£o da confirmaÃ§Ã£o posterior na recuperaÃ§Ã£o. 48 testes/8 subtestes e checagens tÃ©cnicas passaram; detalhes em VALIDACOES.md. Manual/checklist atualizados. Sem mudanÃ§a visual ou validaÃ§Ã£o externa. PrÃ³ximo passo continua sendo navegaÃ§Ã£o contextual segura, demais pontes Serpro/Radar e fontes comprovadas, seguido de validaÃ§Ã£o integrada/visual/PostgreSQL. Meta ativa.

## V-163 â€” Resumo DTE acessÃ­vel no contexto da atividade

24/09/2026. D-144 implementado com navegaÃ§Ã£o local de ida/volta, restriÃ§Ã£o de mÃ³dulo e conservaÃ§Ã£o do formulÃ¡rio humano. Teste do percurso confirma ausÃªncia de abertura/consumo/conclusÃ£o e recusa apÃ³s revogaÃ§Ã£o. Resultados e limitaÃ§Ã£o visual em VALIDACOES.md; manual/checklists atualizados. PrÃ³xima execuÃ§Ã£o: demais resultados Serpro/Radar alimentando a central e observaÃ§Ãµes ligadas Ã s fontes comprovadas, mantendo revisÃ£o de permissÃµes/recuperaÃ§Ã£o. Validar navegador e PostgreSQL quando disponÃ­veis; nÃ£o confundir testes locais com homologaÃ§Ã£o real. Meta ativa.

## V-164 â€” AnÃ¡lises do Radar entram na carteira

24/09/2026. D-145 implementado com seleÃ§Ã£o humana, serviÃ§o protegido, versionamento, prova, reabertura e recuperaÃ§Ã£o local. Coletor respeita apenas vÃ­nculos existentes; pÃ¡gina devolve anÃ¡lise Ã  central. Corrigida falha atual escondida por sucesso antigo na saÃºde da fonte. RegressÃ£o 915/2/23 e verificaÃ§Ã£o focada final conforme VALIDACOES.md. Manual/checklists/auditoria atualizados; nenhuma homologaÃ§Ã£o externa ou visual presumida.

PrÃ³xima execuÃ§Ã£o: revisar demais resultados Serpro (obrigaÃ§Ãµes/guias/parcelamentos) e ligaÃ§Ã£o das observaÃ§Ãµes Ã s fontes comprovadas, incluindo reavaliaÃ§Ã£o de fechamento. Continuar revisÃ£o integrada, volume/concorrÃªncia PostgreSQL, navegador e homologaÃ§Ã£o real autorizada. Meta permanece ativa.

## V-165 â€” AutorizaÃ§Ã£o DCTFWeb sobrevive Ã  fila

24/09/2026. RevisÃ£o encontrou ausÃªncia de revalidaÃ§Ã£o do solicitante no worker. D-146 implementado no serviÃ§o e na execuÃ§Ã£o, com falha recuperÃ¡vel e liberaÃ§Ã£o de reserva nÃ£o enviada. 29 testes finais e checagens tÃ©cnicas passaram; fixture comum/tela corrigido apÃ³s duplicaÃ§Ã£o detectada. Manual/checklist atualizados. Sem UI, migration, provedor real ou homologaÃ§Ã£o externa.

PrÃ³ximo passo: estender verificaÃ§Ã£o a emissÃ£o de guias e parcelamentos, entÃ£o integrar documentos/resultados Ã  central preservando distinÃ§Ã£o entre consulta, aceite, guia e pagamento. Continuar observaÃ§Ãµes de fontes comprovadas, concorrÃªncia/volume e validaÃ§Ã£o visual. Meta ativa.

## V-166 â€” RevogaÃ§Ã£o respeitada por guias e PARCSN

24/09/2026. D-147 implementado nos dois serviÃ§os/workers. RegressÃ£o 929/2/23 e checagens tÃ©cnicas passaram; fixtures passaram a declarar autorizaÃ§Ãµes reais do cenÃ¡rio. Manual/checklist atualizados. Sem migration/UI ou chamada externa.

PrÃ³xima execuÃ§Ã£o: corrigir emissÃ£o de guias apÃ³s transporte incerto/retorno sem PDF, preservando reserva e evitando reemissÃ£o cega; revisar estados e recuperaÃ§Ã£o na interface, seguindo workflow UI obrigatÃ³rio. O checklist genÃ©rico anterior foi corrigido, pois nÃ£o comprovava esse caso. Depois, ligar resultados Ã s atividades/fechamentos e continuar fontes, concorrÃªncia/volume, navegador e homologaÃ§Ã£o. Objetivo ativo.

## V-167 â€” Regra de reemissÃ£o corrigida pelo proprietÃ¡rio

24/09/2026. ImplementaÃ§Ã£o provisÃ³ria de incerteza testada (932/2/23 e 23 focados finais), mas bloqueio de reemissÃ£o foi rejeitado pelo proprietÃ¡rio. D-149 substitui essa inferÃªncia: permitir reemissÃ£o cobrada por guia; modalidade do adicional perguntada, ainda pendente. Preservar incerteza/evidÃªncias e revisar serviÃ§o, UI e testes para a regra efetiva. NÃ£o liberar o estÃ¡gio provisÃ³rio nem considerar testes como aprovaÃ§Ã£o de produto. Nenhuma migration aplicada fora de testes. Objetivo ativo; continuar trabalhos independentes enquanto aguarda definiÃ§Ã£o comercial.

## V-168 â€” PreservaÃ§Ã£o de tentativas enquanto aguarda definiÃ§Ã£o comercial

24/09/2026. D-150 implementado em FiscalGuideAttemptEvent/guide_history, serviÃ§o e worker. Migration 0064 aditiva, somente em testes. HistÃ³rico preserva estado legado conhecido e identifica sua limitaÃ§Ã£o, solicitaÃ§Ã£o, protocolos, retorno criptografado e referÃªncia de consumo. Nova tentativa limpa resultado anterior somente apÃ³s preservÃ¡-lo. Testes focados 26 aprovados; regressÃ£o final 935/2/23 em 92,03 s; Ruff/MyPy/check/migrations aprovados. Nenhuma mudanÃ§a de UI nem chamada externa.

PrÃ³xima execuÃ§Ã£o: disponibilizar histÃ³rico com escopo autorizado e workflow de interface obrigatÃ³rio; implementar reemissÃ£o com confirmaÃ§Ã£o de custo apÃ³s resposta de D-149, sem inventar tarifa. Integrar resultados Ã s atividades/fechamentos respeitando consulta, emissÃ£o, aceite e pagamento distintos; continuar recuperaÃ§Ã£o, fontes comprovadas e validaÃ§Ãµes visual/PostgreSQL/externa. Manual e checklist atualizados. Objetivo permanece ativo; esta entrega nÃ£o conclui reemissÃ£o nem a central.

## V-169 â€” Consulta de tentativas preservadas

24/09/2026. D-151 implementado em guide_detail, partial/CSS especÃ­ficos, rota de PDF por evento e testes de tela/acesso. PaginaÃ§Ã£o de 20 eventos; dados brutos nÃ£o exibidos; PDF anterior mantÃ©m referÃªncia Ã  tentativa e revalida acesso. Rodada conjunta 100 aprovados/1 falha de fixture; corrigido perfil inexistente, rodada final 28 aprovados em 58,62 s. Ruff/MyPy/check/migrations passaram. Sem migration nova, provedor real ou consumo.

PrÃ³xima execuÃ§Ã£o: validar visualmente quando transporte Playwright estiver disponÃ­vel; implementar reemissÃ£o apÃ³s modalidade de adicional respondida em D-149. Prosseguir nas pontes de resultados com atividades/fechamentos, sem transformar consulta/guia em aceite/pagamento. Pendentes recuperaÃ§Ã£o estruturada, fontes homologadas, PostgreSQL e piloto. Meta permanece ativa.

## V-170 â€” Escopo de leitura por mÃ³dulo e empresa

24/09/2026. D-152 implementado na consulta de carteira dos mÃ³dulos Guias/Integra, preservando regras de administraÃ§Ã£o e suporte existentes. Corrigido contador DTE que abrangia todo o escritÃ³rio. Testes finais 939 aprovados, 2 ignorados, 25 subtestes; Ruff/MyPy/check/migrations passaram. Sem migration nova, mudanÃ§a visual ou chamada externa. Manual/checklist atualizados.

PrÃ³xima execuÃ§Ã£o: auditar a cobertura efetiva da central contra o objetivo e consolidar pendÃªncias atuais, pois checklists de entregas histÃ³ricas ainda contÃªm itens depois tratados. Inspecionar os pontos de chamada das pontes e as observaÃ§Ãµes: record_source_observation hoje sÃ³ Ã© chamado nos testes. Implementar ligaÃ§Ãµes sustentadas por dados persistidos/contratos comprovados; nÃ£o inventar aceite oficial, fechamento de ERP, aplicaÃ§Ã£o por empresa ou cobranÃ§a. D-149 segue aguardando resposta; navegador, PostgreSQL, recuperaÃ§Ã£o e fontes reais permanecem pendentes. Objetivo ativo.

## V-171 â€” Cobertura consolidada e correÃ§Ã£o de resoluÃ§Ã£o NFS-e

24/09/2026. Matriz na etapa 11 confronta cada requisito com os pontos de chamada presentes. Pontes existentes confirmadas; ausÃªncia de ligaÃ§Ã£o dos demais resultados Serpro e de adaptadores Ã  rotina de observaÃ§Ãµes registrada expressamente. Corrigido reaproveitamento de prova NFS-e e conflito da segunda resoluÃ§Ã£o no histÃ³rico de acumuladores, encontrado no teste de percurso. 85 testes finais passaram; Ruff/MyPy/check/migrations passaram. Sem migration/UI nova nem chamadas reais.

PrÃ³xima execuÃ§Ã£o: priorizar integraÃ§Ã£o dos resultados Serpro persistidos ainda ausentes da central. Definir qualquer fluxo de negÃ³cio nÃ£o coberto com o proprietÃ¡rio, preservando distinÃ§Ã£o entre emissÃ£o, consulta, aceite e pagamento; nÃ£o inferir fechamento oficial. Para fontes ERP, descobrir contrato/dado comprovado antes de alimentar record_source_observation. D-149 segue pendente. Continuar homologaÃ§Ã£o e validaÃ§Ã£o visual/concorrÃªncia quando os ambientes estiverem disponÃ­veis; nÃ£o marcar completo.

## V-172 â€” PostgreSQL local e concorrÃªncia real entre conexÃµes

24/09/2026. Encontrada imagem PostgreSQL 17 existente no Docker local; executada validaÃ§Ã£o isolada com tmpfs/loopback, sem usar o banco existente. ConfiguraÃ§Ã£o test_postgresql adicionada e procedimento no manual. Primeira suÃ­te identificou falhas reais de locks em relaÃ§Ãµes opcionais; corrigidas conforme D-154. Testes streaming corrigidos para usar fechamento do cliente Django. Resultado final: 942 aprovados, 1 ignorado, 25 subtestes em 177,22 s; checagens estÃ¡ticas/migrations aprovadas. ContÃªiner encerrado e remoÃ§Ã£o confirmada; nenhuma publicaÃ§Ã£o/custo ou chamada Serpro.

Q-40 enviada ao proprietÃ¡rio: separar emissÃ£o, conferÃªncia e pagamento ou exigir conferÃªncia dentro da atividade de emissÃ£o. NÃ£o implementar a conclusÃ£o dependente sem resposta. D-149 permanece pendente. PrÃ³xima execuÃ§Ã£o: ligaÃ§Ãµes Serpro/central apÃ³s decisÃµes aplicÃ¡veis, contrato de observaÃ§Ãµes das fontes e validaÃ§Ã£o visual. Playwright MCP vinha sem transporte; Puppeteer estÃ¡ instalado no reporting, mas seu Chrome esperado nÃ£o estÃ¡ no cache. Isso nÃ£o comprova ausÃªncia de outros navegadores locais; verificar alternativas sem perfil pessoal se necessÃ¡rio. Manter limites de D-73, sem confundir teste PostgreSQL com homologaÃ§Ã£o completa.


**AtualizaÃ§Ã£o V-173 (24/09/2026):** Playwright local com Edge disponÃ­vel, apesar do MCP sem transporte. Central validada em 52 combinaÃ§Ãµes de pÃ¡gina/perfil/tema/viewport, 17 verificaÃ§Ãµes, sem overflow ou erro de console. Capturas desktop/mobile inspecionadas; carteira e leitura do auditor verificadas. NÃ£o foram validados todos os fluxos de alteraÃ§Ã£o, carregamento ou fontes reais. Scripts repetÃ­veis: qa_ui_server.py (QA_REVIEW_SUITE=central), qa_central_fixture.py e qa_central_browser.cjs. Contextos/navegador e servidor encerrados. D-149/Q-40 seguem pendentes; meta ativa.

**AtualizaÃ§Ã£o V-174 (24/09/2026):** D-155 projeta resultados Serpro persistidos em atividades Ãºnicas, com evidÃªncia, impedimento e retorno Ã  origem. Guia/DAS disponÃ­vel nÃ£o conclui pagamento, aceite ou fechamento; DCTFWeb conclui sÃ³ obtenÃ§Ã£o; PARCSN conclui sÃ³ consulta. Migration 0065 e sync_serpro_activities recompÃµem estado sem fornecedor. Corrigida atribuiÃ§Ã£o tardia ao solicitante sem substituir responsÃ¡vel manual. RegressÃ£o: 944 aprovados, 3 ignorados, 25 subtestes; navegador local: 64 combinaÃ§Ãµes/21 verificaÃ§Ãµes sem erro/overflow. D-149/Q-40, recuperaÃ§Ã£o externa e fontes reais continuam pendentes.

**V-177 (24/09/2026):** corrected the invalid visible action after completion: evidence remains permitted and auditable, but block and second-completion controls no longer appear. The synthetic journey covered evidence, completion, trail, agenda return, and mobile: 64 screens/23 checks without console errors or overflow. Focused tests 45/8, Ruff, Django, migrations, and script syntax passed. No real source, cost, transmission, reissue, or commercial change; D-149 remains pending.

**V-178 (24/09/2026):** full local regression passed with 948 tests, 3 known skips, and 25 subtests in 81.08 s. It validates local module integration after the central review, without claiming external sources, costed reissue, transmission, recovery timing, volume, or pilot acceptance.

**V-179 (24/09/2026):** D-157 requires an exact declared capability under source lock before an observation can alter processing or obligation state. Missing-capability, stale-source, and disabled-source tests preserve activity state and create no observation. Focused tests 32/8 plus Ruff, MyPy, Django and migrations passed; no external call, cost, migration, or source homologation. Full local regression after the change: 949 passed, 3 skipped, 25 subtests in 80.61 s.

**V-180 (24/09/2026):** expanded unified recovery validation to persisted NFS-e, guide, DCTFWeb, and PARCSN records in one command, with idempotent replay. Focused recovery tests: 17 passed; Ruff, MyPy command, Django, and migrations passed. No external provider, issuance, transmission, consumption, or cost.

**V-181 (24/09/2026):** registrada D-158: nao inferir qualquer custo, tarifa ou repasse; D-149 autoriza reemissao com custo adicional, mas seus parametros continuam dependentes do proprietario. Ampliado o teste de `recover_operational_center`: NFS-e, Triagem, Conciliacao, folha, DTE, guia, DCTFWeb e PARCSN persistidos recompõem uma atividade cada e o segundo replay nao duplica. 17 testes focados, Ruff, check e migrations passaram. Sem chamada externa, custo ou migration. Proxima lacuna local: Radar e falhas por dominio; permanecem fontes reais, D-73, volume, piloto e D-149.

**V-182 (24/09/2026):** teste de recuperacao do Radar acrescentado: uma publicacao previamente vinculada por pessoa e reprojetada com `radar=1`; nao ha coleta, vinculacao inferida, atividade ou evento duplicado. Suite focada das pontes: 18 aprovados; Ruff, check, migrations e diff-check passaram. Proxima lacuna: observacoes ERP sem adaptador homologado e validacoes externas D-73/piloto; D-149 continua pendente de parametros comerciais.

**V-183 (24/09/2026):** D-159 impede que um retorno tardio de fonte desativada a reative ou altere a atividade; o registro fica em historico e falhas podem indicar indisponibilidade preservando `disabled`. 51 testes das pontes/central e 8 subtestes passaram, com Ruff, MyPy da operacao, check, migrations e diff-check. Proxima lacuna implementavel: percurso administrativo de reativacao com permissao e UI; adaptadores ERP e homologacao externa continuam pendentes. Nenhuma chamada externa ou custo.

**V-184 (24/09/2026):** D-160 implementada na configuracao: reativacao de fonte exige owner/admin, sem suporte, checkbox explicito, preserva capacidades/fotografia e retorna a `not_configured`; auditoria registra transicao e nao ha chamada externa. Testes owner/auditor passaram isoladamente. UI revisada com UI/UX Pro Max, Watermelon Agndex, Refero Basedash, SaaSFrame Prelude e Karbon; WIG revisada. Playwright Edge local: 66 telas/24 verificacoes, desktop/mobile, foco, sem overflow/console; servidor e navegador encerrados. Proxima lacuna: contratos e adaptadores ERP homologados; D-149 ainda aguarda parametros de cobranca.

**V-185 (24/09/2026):** D-161 implementada: geracao recorrente exige relacoes do mesmo escritorio e responsavel operacional com carteira atual; atribuicao invalida vira atividade sem responsavel com evento, e formulario recusa novo vinculo invalido. Central: 36/8; recorrencia: 7 aprovados, 1 skip PostgreSQL, 4 subtestes. Checagens tecnicas passaram. Playwright Edge local: 70 telas/28 verificacoes, modelos desktop/mobile, sem overflow/console; QA encerrado. Proxima lacuna: homologar contrato ERP/control plane e validar em PostgreSQL/carga; D-149 segue pendente de parametros comerciais.

## V-186 — Ficha da empresa segue o prazo efetivo da central

24/09/2026. Corrigida a ordenacao local da lista de atividades na ficha de empresa. Ela agora replica D-124, ja aplicado em agenda e fila: usa prazo interno quando houver; senao usa legal; itens sem data ficam por ultimo, com desempate estavel. O teste de view cobre um prazo legal vencido, um prazo interno futuro com legal anterior e uma atividade sem prazo.

Validacao: teste focado 1 aprovado/75 desmarcados; Ruff, MyPy, Django check, migrations e diff-check sem erro. A revisao Playwright/Edge sintetica passou com 82 telas e 40 verificacoes, incluindo ficha em 1440/390 px para owner, operator e auditor, sem overflow ou console error. Captura desktop revisada. Nenhuma fonte, custo, reemissao, transmissao ou homologacao externa foi acionada. Proximo trabalho permanece contrato ERP/adaptador, validacao com fontes reais, recuperacao D-73, carga e piloto; D-149 continua pendente de parametros comerciais.

## V-187 — Escrita da central revalida vínculo atual

24/09/2026. D-162 elimina confiança em objeto de membro antigo nas operações de atividade. Antes de registrar evidência, impedir, concluir ou redistribuir, o serviço busca o vínculo atual no escritório e exige usuário ativo, perfil operacional, carteira da empresa e, para redistribuir, papel atual de owner/admin. Um autor diferente do membro também é recusado. O teste cobre rebaixamento após carregar o membro, ator externo e administrador rebaixado que ainda teria concessão de empresa; estado, eventos e evidências permanecem intactos.

Validação: `tests/test_operational_center.py` 38 aprovados/12 subtestes em 30,68 s; Ruff, MyPy, Django check, migrations e diff-check passaram. Sem alteração visual, fonte, custo, emissão, transmissão ou publicação. Controle externo, concorrência PostgreSQL, fontes reais, recuperação D-73, volume, piloto e parâmetros D-149 continuam pendentes.

**Complemento V-187 (24/09/2026):** regressão HTTP da área do escritório: `tests/test_hub_workspace_views_django.py` aprovou 76 testes em 59,27 s, cobrindo carteira, detalhes e POSTs das atividades após a revalidação de vínculo.

**Regressao integral V-187 (24/09/2026):** `pytest -q` passou com 962 aprovados, 3 skips conhecidos e 29 subtestes em 91,62 s. Os skips permanecem Playwright Python opcional e cenarios de locks PostgreSQL cobertos no ambiente proprio; o resultado nao homologa fontes externas, recuperacao cronometrada, volume, piloto ou D-149.

## 24/09/2026 â€” RevisÃ£o integral da landing (D-163 / V-188)

Pedido: simplificar a landing, pesquisar referÃªncias online e reforÃ§ar clareza e identidade. Entregues nova narrativa, pauta ilustrativa estÃ¡tica, recursos por tarefa, FAQ/CTAs e CSS exclusivo com tokens da marca. Mantidos gates de demo/Copiloto e limites comerciais. Aplicados ui-ux-pro-max, Watermelon e auditoria atual das Web Interface Guidelines. Pesquisa e diagnÃ³stico em [relatÃ³rio](../cica-landing-review-2026-09-24.md).

27 testes focados passaram; Django check, Ruff e diff-check limpos. Playwright MCP: 12 combinaÃ§Ãµes 320â€“1440 px/claro-escuro, teclado/foco, links, FAQ, tema e contexto sem JS. Zero overflow/console; contraste renderizado mÃ­nimo 5,45:1. Capturas inspecionadas e contextos, aba e servidor encerrados. Sem acesso a dados reais, chamadas pagas, mensagens, rastreamento ou publicaÃ§Ã£o. V-188 registra os estados e limites exatos; nenhuma promessa quantitativa de venda. PrÃ³ximo trabalho comercial depende de mediÃ§Ã£o e homologaÃ§Ã£o jÃ¡ previstas, sem iniciar outra etapa por inferÃªncia.

## 24/09/2026 â€” V-189: sequÃªncia efetiva do agente DomÃ­nio Local

Corrigido um retorno prematuro no processador .NET: a sincronizaÃ§Ã£o de empresas encerrava `RunOnce` antes de a fase jÃ¡ allowlisted de extratos bancÃ¡rios comeÃ§ar. Agora a paginaÃ§Ã£o de empresas apenas encerra sua prÃ³pria fase, e a de extratos Ã© executada se o serviÃ§o nÃ£o tiver sido cancelado. TambÃ©m foi corrigido o argumento da URL autenticada em `AgentClient.DownloadAsync`, eliminando a falha de build do projeto. Build Release concluÃ­da; 43 testes Python relacionados ao agente/central passaram, junto de Ruff, MyPy, Django check e migraÃ§Ãµes. NÃ£o houve ODBC real, envio, custo, MSI ou homologaÃ§Ã£o externa. A prova de paginaÃ§Ã£o, cancelamento, retomada e idempotÃªncia continua no piloto da etapa 12.


## 24/09/2026 — V-190: checklist da central reconciliado

A matriz da etapa 11 foi comparada às entregas V-125 a V-189. Itens locais concluídos deixaram de aparecer como pendentes; continuaram abertos apenas contratos e provas externas que ainda não existem. Não houve mudança de código, fonte, custo, publicação ou alegação de homologação.

## 24/09/2026 — V-191: recuperação local e recorrência revisadas

Auditados o replay unificado e a recorrência da central. O Radar mantém a seleção humana como condição de projeção; portanto, a recuperação não cria análise para empresa que nunca a pediu. As demais pontes recuperam fatos locais persistidos e o segundo replay não duplica atividades. Suite central: 63 aprovados, 1 skip PostgreSQL, 16 subtestes; Ruff, check e migrations passaram. Nenhuma chamada externa, custo, transmissão ou homologação. Permanecem pendentes contrato de estados ERP, recuperação medida, volume, piloto e D-149.

## 24/09/2026 — V-192: UI da central revisada em jornada sintética

Revisadas agenda, fechamentos e estilos relacionados sob ui-ux-pro-max e Web Interface Guidelines atualizadas. Playwright/Edge local percorreu 82 telas/40 verificações, três perfis, temas claro/escuro e 1440/390 px; cenário adicional em 844×390 com movimento reduzido confirmou foco visível, ausência de overflow e console limpo. Inspeção visual de agenda móvel e gestão desktop aprovada. Watermelon não estava exposto nesta sessão. Servidor, contextos e navegador foram encerrados. Nenhuma fonte, custo, envio ou homologação foi acionado; fontes reais, carga, leitor de tela, recuperação medida e piloto seguem pendentes.

## 24/09/2026 — V-193: contrato de observações das fontes pesquisado

Pesquisa oficial reforçou que Domínio tem estados internos e eSocial distintos, enquanto o Siescon público descreve seu Gerenciador de tarefas sem expor contrato de API/layout. Atualizado manual de homologação com requisitos objetivos para o fornecedor antes de adaptar ou declarar capacidades. Sem leitura de fonte, credencial, custo ou mudança de código de integração.

## 24/09/2026 — V-194: regressão integrada após auditoria de integridade

Revisados modelo e serviço de observações quanto a replay, conflito temporal, indisponibilidade, reabertura e retorno tardio. A regressão integral passou: 962 aprovados, 3 skips conhecidos e 29 subtestes em 101,79 s. Não houve chamada externa, custo, envio, publicação ou homologação; pendências externas preservadas.

## 24/09/2026 — V-195: correção visual no endereço efetivo

As capturas do proprietário revelaram HTML antigo com CSS novo na porta 8000, fora da instância isolada usada em V-188. Dois listeners foram identificados por netstat; o processo antigo foi encerrado após confirmação e a instância atual preservada. Cache de templates locais removido sem mudar produção. Após os pedidos de design e ai-design-skills, instalada/aplicada landing-page-design: Manrope local com OFL, escala e espaçamento, botões sem flechas, FAQ com seis perguntas fixas. A regra global foi atualizada para exigir essa skill em toda landing. Auditoria completa atualizada dos arquivos e Playwright MCP em 12 combinações; 4 testes aprovados, check/Ruff/diff-check sem falhas. Abas/contextos fechados, servidor do usuário ativo. Sem publicação, custo ou medição de venda; detalhes e limites em V-195.

## 24/09/2026 — V-196: landing reconstruída do zero

O retorno do proprietário substituiu a restauração da tela anterior por uma reconstrução integral. Foram refeitos HTML, copy, hierarquia, prova visual e CSS. A paleta agora é neutra, com papel quente, grafite e terracota; verde aparece somente como estado positivo. A nova central de fechamento mostra fila, responsáveis, progresso e próxima decisão com dados declaradamente fictícios. O teste de 14 dias permanece como ação principal, enquanto demo, Copiloto e integrações respeitam seus gates e limites reais.

Aplicadas as skills relevantes de landing, conversão, marca, design system, UI e UX; consultados Watermelon, Front, Karbon e Pennylane. A auditoria das guidelines corrigiu contrastes e `theme-color`. Playwright MCP verificou 320–1440 px, claro/escuro, teclado, foco, FAQ, links, sem JavaScript, console e rede, sem overflow ou falha de contraste após a correção. 27 testes focados, Django check, Ruff e diff-check passaram. Capturas foram inspecionadas, abas encerradas e servidor 8000 preservado. Sem publicação, custo, rastreamento ou alegação de aumento de vendas; detalhes em V-196 e no relatório da landing.

## 24/09/2026 — V-197: rotina e integrações sem aparência de template

Atendido o ajuste pontual do proprietário: a sequência de três benefícios foi substituída por uma atividade operacional completa, e os três cards de status das integrações viraram uma faixa única com Domínio, Integra Contador, e-mail e Siescon. Removidas da landing as ressalvas de configuração, validação e preparação; recursos e FAQ foram alinhados à apresentação de produto pronto definida em D-169.

UI/UX Pro Max e guidelines atuais foram reconsultados; Watermelon não retornou composição correspondente, e cards/bento foram deliberadamente evitados. Após corrigir contraste residual, Playwright MCP aprovou 12 combinações de largura/tema, os recortes desktop/mobile, FAQ por teclado, contexto sem JavaScript e console limpo. 4 testes, Django check, Ruff e diff-check passaram. Abas fechadas e servidor 8000 mantido.

## 25/09/2026 — V-198: Fedrizzi sincronizada e gate de ativação confirmado

Executadas leituras allowlisted no DSN Fedrizzi `contabil`: 576 empresas foram identificadas; a sincronização local espelhou 576 empresas e 10.000 registros normalizados sem escrever no Domínio. A consulta de guias retornou 3.335 registros, mas o contrato atual não disponibiliza vencimento. O console de desenvolvimento recebeu vínculo local e auditado de owner, sem convite/e-mail, e habilitou os sete módulos pelo próprio formulário. Nenhuma chamada cobrada, emissão, transmissão ou integração externa foi feita.

A inspeção do console em Edge confirmou seleção dos módulos sem erro de console. A área da Fedrizzi, em desktop e celular, recusou corretamente a operação com “Ativação pendente”: não há contrato vigente. O fluxo não foi burlado. Para prosseguir com agenda, modelos e testes operacionais reais, o responsável precisa definir no Console o contrato de homologação sem cobrança ou o contrato real, incluindo prazo/status; não foi presumido preço, prazo ou cobrança.

## 25/09/2026 — V-199: Fedrizzi como parceiro interno de homologação

Registrada D-170 e implementada uma condição explícita de parceiro interno, distinta de demo e de contrato. O Console permite a Developer/Admin ativar a operação sem contrato comercial e sem cobranças; o encerramento requer confirmação e devolve acesso pendente. Aplicada na Fedrizzi pelo formulário do Console: `active`, 0 contrato comercial, 7 módulos e 576 empresas. Nenhuma chamada externa, emissão, transmissão, ciência ou consumo foi executado.

Corrigido também o texto de Integrações, que ainda dizia “teste de 14 dias”; ele agora descreve corretamente a homologação interna sem cobrança. Playwright/Edge aprovou Console, Integrações e área de trabalho no ambiente Fedrizzi em desktop, celular e paisagem reduzida, sem overflow ou console error. Regressão Console/área: 103 aprovados em 60,13 s; Ruff, MyPy, check e migrations passaram. Ainda faltam modelos/prioridades aprovados para materializar a pauta real, pois os dados atuais não fornecem vencimentos de guia e eles não serão inferidos.

## V-200 — Prévia navegável das áreas da landing

25/09/2026. D-171 tornou a prova de produto da landing uma demonstração navegável. `home.html` agora apresenta tabs nativas para Central, Meu trabalho, Empresas, Documentos, Fiscal e Conciliação; cada uma exibe um recorte de trabalho consistente, inteiramente fictício. `cica-product-demo.js` controla o estado acessível, as setas Home/End/esquerda/direita, a âncora compartilhável `#demonstracao-*` e o retorno pelo histórico do navegador. Sem JavaScript, Meu trabalho continua renderizado como a tela inicial. A demonstração não autentica, não consulta a Fedrizzi nem qualquer outra fonte, e não tem ações que escrevem ou geram consumo.

UI/UX Pro Max foi aplicado para estado ativo, URL refletindo a tela e foco de teclado. Watermelon MCP não estava exposto nesta sessão. A pesquisa de referências usou [Karbon](https://karbonhq.com/solution/project-management) para a pauta por responsável, cliente e prazo, [SaaSFrame](https://www.saasframe.io/examples/latitude-project-dashboard) para a hierarquia de navegação lateral, e [Asana](https://help.asana.com/s/article/reporting-with-dashboards) para a leitura de tarefas e estados. Foram adaptados somente hierarquia, densidade e feedback; nenhuma interface, texto proprietário ou dado externo foi copiado.

A fonte atual das Web Interface Guidelines foi relida e a auditoria de `home.html`, `cica-landing.css` e `cica-product-demo.js` não encontrou violação material: buttons nativos, `tablist`/`tabpanel`, foco visível de 3 px, hover, movimento reduzido, texto com quebra e URL do estado. O MCP Playwright não estava disponível; a validação equivalente local em Edge percorreu as seis telas em 1440 e 390 px, clique, teclado, deep-link, retorno do histórico, contexto sem JavaScript e console. Não houve overflow horizontal nem erro de console. Capturas inspecionadas: `.playwright-mcp/landing-review/demo-desktop.png` e `demo-mobile.png`; contextos e browser foram fechados.

`pytest tests/test_cica_landing_django.py -q`: 4 aprovados em 65,30 s. `manage.py check --settings=config.settings.local`, sintaxe Node e `git diff --check` dos arquivos de escopo passaram. Limites: isto valida uma apresentação fictícia, não permissões, dados, operações ou resultados dos módulos autenticados.

## V-201 — Camada visual autenticada alinhada à landing

25/09/2026. D-172 substituiu a linguagem visual compartilhada das telas autenticadas sem tocar seus comportamentos. `cica-auth.css` e `cica-brand.css` agora aplicam Manrope local, papel quente, grafite, terracota, campos, botões, foco e feedback coerentes em login, cadastro, convites, recuperação e MFA. `workspace.css` aplica os mesmos tokens a todo o shell autenticado: cabeçalho, navegação, formulários, painéis, tabs, mensagens, setup e módulos que herdavam o tema anterior. Verde segue restrito a estados positivos. As URLs, forms, permissões, dados, integrações e gates operacionais foram preservados.

UI/UX Pro Max orientou hierarquia de onboarding, foco e configuração responsiva. Watermelon MCP não estava disponível. Referências: [Karbon](https://karbonhq.com/resources/videos/karbon-practice-management-best-practices-how-other-firms-are-using-karbon/) para setup de prática, [Asana](https://asana.com/resources/collections/getting-started-with-asana) para onboarding guiado e [SaaSFrame](https://www.saasframe.io/examples/latitude-project-dashboard) para hierarquia de workspace. Foram adaptados apenas padrões de densidade, orientação e estados, dentro da identidade CICA.

A validação local em Edge abriu login, cadastro, visão geral e configuração da Fedrizzi em 1440 e 390 px. Em todas as oito combinações: sem overflow horizontal, foco visível de 3 px e console sem erros. A configuração e a área de trabalho usaram o escritório parceiro interno Fedrizzi e não chamaram fonte, IA, Serpro ou cobrança. Capturas: `.playwright-mcp/d172-login-final.png`, `d172-final-signup-desktop.png`, `d172-final-workspace-desktop.png` e `d172-final-setup-mobile.png`. A fonte atual das Web Interface Guidelines foi aplicada: controles nativos, foco, responsividade, texto longo, movimento reduzido e estado de navegação na URL permanecem cobertos. O MCP Playwright não estava exposto; os contextos equivalentes locais foram fechados.

Validação automatizada em andamento nesta entrada: `test_cica_auth_flow.py`, `test_cica_signup_flow.py` e `test_hub_workspace_views_django.py`; `manage.py check --settings=config.settings.local` e `git diff --check` passaram. Limite: a camada compartilhada transforma a aparência de todas as telas que a consomem; refinamentos de estrutura específica continuam necessários se uma tela especializada revelar um problema em uso real.

## 28/09/2026 — V-202: NFS-e isolado, backup 07129 e Fly.io preparado

Corrigido o menu da assinatura exclusivamente NFS-e para refletir o bloqueio que as views já aplicavam. Em cenário sintético, Playwright confirmou redirecionamento ao Fiscal, ausência de Visão geral/Atividades e 403 nas rotas não contratadas em desktop e celular. Foram aplicados UI/UX Pro Max, consulta ao Watermelon sem resultado correspondente, referências de permissões SaaS e auditoria atual das Web Interface Guidelines. Treze testes focados, Ruff, MyPy, Django check e diff-check passaram.

O backup autorizado 07129 foi validado, extraído em área temporária e iniciado no SQL Anywhere, sem alterar o original. A autenticação interna recusou as credenciais disponíveis; é necessária a credencial de “Usuário Externo” criada nesse escritório para ler os registros. O agente recebeu o contrato allowlisted de `EFACUMULADOR`, em lotes de 500, e o build Release e os dois testes do endpoint passaram. O servidor e a extração temporários foram eliminados; nenhum dado identificável foi registrado.

No Fly.io foram criados a organização `cica` e o app vazio `cica-contabil`; configuração validada, sem deploy ou infraestrutura faturável. O próximo passo é a aprovação específica do custo recorrente para Postgres, Redis, storage e máquinas, seguida pelos segredos, migrações e homologação operacional. Detalhes e limites estão em D-175/V-202.

## 28/09/2026 — V-203: produção Fly.io e credencial do backup 07129

Após a aprovação explícita da arquitetura de aproximadamente US$ 11,28/mês, foram publicados web, worker/beat, Postgres não gerenciado, Valkey autogerenciado e Tigris privado em `gru`. Migrações principal/knowledge, check de produção, health de banco/cache, página pública, estáticos versionados, ping Celery e ciclo criar/ler/apagar no storage passaram. DNS Fly: `cica-contabil.fly.dev`, `66.241.125.197` e `2a09:8280:1::19f:191b:0`. O hostname próprio ainda precisa ser informado para certificado e configuração Django. Limitações de HA, WAL, Sentry e mTLS estão registradas em D-177/V-203.

A cópia temporária do backup 07129 foi reaberta. O contêiner usa a chave separada do Domínio Web; o login/senha informado para gerar o backup foi recusado pelo SQL Anywhere, com e sem a barra escrita antes de `@`. Nenhuma empresa ou acumulador real foi extraído/importado. Falta a credencial interna de “Usuário Externo” do banco Domínio.

## 28/09/2026 — V-204: Bianchi & Rizzotto preparado para carga NFS-e

O proprietário confirmou que o backup 07129 pertence à Bianchi & Rizzotto. O tenant `bianchi-rizzotto` foi criado em produção com somente NFS-e habilitado e fonte de backup preparada; demais módulos ficaram explicitamente desabilitados. Não foi criado contrato, preço, usuário nem dado fiscal fictício. A produção confirma zero empresas e zero acumuladores até a leitura real.

A tentativa adicional com o usuário padrão `Externo` também foi recusada. A cópia extraída foi preservada sob ACL restrita e o servidor local encerrado. O único bloqueio para executar a carga é a senha do Usuário Externo existente no snapshot do Domínio.

## 28/09/2026 — V-204: conexão pública revalidada

Após a captura de `ERR_CONNECTION_RESET`, a produção foi diagnosticada sem alteração. Web e worker estavam iniciados, o check Fly passava, banco e cache estavam `ok`, DNS A/AAAA e TCP/443 funcionavam, o TLS era válido e HTTP redirecionava para HTTPS. A página inicial respondeu 200 em vinte tentativas consecutivas, entre 62 e 196 ms, sem erro, reinício ou OOM nos logs disponíveis.

A falha transitória não foi reproduzida; por isso não houve restart nem redeploy. O histórico mostra uma primeira release falha durante a publicação e as cinco seguintes concluídas, mas não há telemetria retida suficiente para afirmar que essa foi a causa da captura. A validação visual não foi repetida porque o MCP não ofereceu browser nesta sessão. Detalhes e limites estão em V-204.

## 28/09/2026 — V-205: domínio próprio preparado, correção DNS pendente

Registrada D-179 para `cicacontabil.com.br` e `www`. Os certificados foram criados no Fly e os dois hostnames foram incluídos explicitamente em `ALLOWED_HOSTS` e nas origens CSRF. Web e worker reiniciaram normalmente e o health de banco/cache voltou a passar.

A zona HostGator ainda publica dois registros A: o Fly `66.241.125.197` e o legado `162.240.81.81`. O segundo distribui conexões para fora da aplicação e impede a verificação dos certificados. Falta removê-lo no painel DNS; A/AAAA do Fly e CNAME de `www` devem permanecer. Sem acesso ao painel ou browser nesta sessão, essa alteração externa não foi simulada nem marcada como concluída.

O proprietário removeu posteriormente o A legado. Nameservers autoritativos, Cloudflare e Google passaram a retornar somente o Fly, e os certificados Let's Encrypt de apex e `www` ficaram ativos. A falha restante era o cache DNS local do Windows ainda contendo `162.240.81.81`. Após limpar esse cache, cinco requisições ao domínio raiz e três ao `www` retornaram 200 pelo IP correto, com TLS válido. O domínio próprio ficou operacional nos testes executados.

O Edge já aberto ainda conservou o estado anterior e mostrou timeout. Uma instância isolada do próprio Edge, com perfil temporário novo, abriu o HTML completo do domínio; proxy, IPv4, TLS e health continuavam normais. A pendência ficou limitada ao cache/socket da sessão antiga do navegador. As abas do usuário foram preservadas, sem encerramento forçado.

## 28/09/2026 — V-209: carga real do backup 07129 concluída

O Domínio local foi alinhado ao ajuste oficial 10.6A-08.10, com checksum e assinatura do instalador validados. `GERENTE`/`lua` abriu a cópia restaurada e o fluxo suportado do produto criou um usuário externo somente leitura. A origem confirmou 208 empresas e 15.701 acumuladores, sem órfãos, duplicidades de chave ou nomes vazios.

O lote `d4578c99-7258-490e-aa99-c992cf5d9703` foi importado exclusivamente no tenant `bianchi-rizzotto` e terminou com 15.909 registros criados, zero atualizados, zero ignorados e zero erros. O destino contém 208 empresas, 15.701 acumuladores e 15.701 históricos; a fonte está pronta e somente NFS-e permanece habilitado. Uma saturação transitória do Postgres legado foi contornada por retomada idempotente em páginas menores, sem ampliar o custo; health final de banco/cache e todos os checks do Postgres passaram.

## 28/09/2026 — V-210: histórico compacto por contraparte e serviço

A cópia temporária revelou as tabelas fiscais `efservicos` e `efentradas`, relacionadas a clientes/fornecedores e ao acumulador da própria empresa. A extração agregou os registros antes da saída e pseudonimizou CNPJ/CPF com o mesmo SHA-256 truncado usado pela coleta NFS-e. Não foram enviados nomes, notas, valores, descrições ou XMLs históricos.

Produção recebeu 49.199 observações únicas de 188 empresas no lote `b4551285-7f15-4c20-9a13-7bbba68ba3ff`, sem atualização, descarte, órfão ou critério vazio. A fonte ganhou a capacidade `accumulator_observations`; 9.379 chaves historicamente ambíguas foram identificadas para revisão, nunca para escolha arbitrária. O agente e a ponte de backup foram preparados para repetir a agregação. Build Release: zero avisos/erros. Testes focados: 9 aprovados. Ruff: aprovado. A coleta ADN segue desabilitada e a proteção local de ambiguidade precisa ser publicada antes de ativá-la.

## 29/09/2026 — V-211: exceção temporária de MFA do administrador

Por instrução explícita do proprietário, somente `suporte@mewstack.com.br` deixou de exigir MFA temporariamente. O vínculo TOTP inválido foi removido, não havia códigos de recuperação e o evento `accounts.mfa.temporarily_disabled` registrou a alteração. Senha, papel `admin`, demais contas e política global permaneceram inalterados.

O Playwright autenticou pelo formulário público e chegou diretamente ao Console em `/platform/`, sem tela de segundo fator. A aba de validação foi fechada. A reativação futura depende de novo pareamento e nova instrução do proprietário.

## 29/09/2026 — V-212: Console do escritório e convites

D-188 simplificou o detalhe do escritório em duas decisões principais e um bloco avançado recolhido. O convite deixou de pressupor proprietário e passou a oferecer proprietário, administrador, gestor, operador, financeiro e auditor. O resumo de erro agora preserva a falha operacional e aponta campos inválidos; a transação continua impedindo convite sem entrega.

Produção foi consultada sem mutação: SMTP e remetente não estão configurados e não existe convite para o endereço observado. Localmente, 29 testes, Ruff, Django check e diff check passaram. Playwright local cobriu desktop, tablet e celular em claro, escuro e sistema, incluindo movimento reduzido, foco, Escape, erro de campo, overflow, nomes acessíveis e console; todas as instâncias foram encerradas. O conector MCP de navegador não disponibilizou browser. Não houve deploy nem envio externo.

## 29/09/2026 — V-213: correção do fluxo de login/MFA do administrador

A dispensa temporária de D-187 passou a valer em todo o Console. O gate duplicado de Configurações foi removido e as rotas diretas de cadastro, verificação e QR agora retornam ao Console ou 404 sem criar TOTP para a conta dispensada. O dispositivo não confirmado associado ao segredo exposto foi eliminado; a conta terminou com zero dispositivos e zero códigos de recuperação.

Foram aprovados 973 testes, 29 subtestes, Ruff, MyPy, Django check e migrations check. Snapshots de PostgreSQL e Valkey precederam a publicação. O backup contínuo da Fly foi revertido após pressão de I/O e a topologia voltou ao custo/tamanho anterior. A release 12 deixou web e worker saudáveis na mesma imagem; health de banco/cache e checks do PostgreSQL passaram. O código publicado confirmou Console e Configurações 200, cadastro MFA redirecionando para `/platform/` e QR 404. O browser Playwright não estava disponível, portanto não há alegação de inspeção visual nova em produção.

## 29/09/2026 — V-214: corretor removido do nome no convite

O campo de nome do modal de convite recebeu `spellcheck=false`, eliminando a marcação vermelha e o indicador do corretor sem alterar foco ou validação. Vinte e nove testes e Ruff passaram; o rolling deploy terminou com web e worker saudáveis. Playwright não estava disponível na sessão.

## 29/09/2026 — V-215: importação simples e em lote de certificados

D-192 substituiu o cadastro manual por uma única superfície de arraste/seleção para `.pfx` e `.p12`. O CNPJ é lido da extensão oficial ICP-Brasil e correlacionado exatamente a uma empresa acessível; o nome comum do certificado fornece o rótulo. O lote aceita senha comum ou convenções explícitas no nome do arquivo por regras locais e limitadas. Não há IA nem transmissão externa. Falha de abertura, duplicidade, ambiguidade, tamanho excessivo ou empresa ausente produz resultado não reconhecido sem persistir o arquivo ou expor nome e senha.

Cinco testes novos e 76 regressões do workspace passaram com Ruff, MyPy, Django check, migrations check e diff check. A execução integral teve 977 aprovados, 2 ignorados e 2 falhas alheias que passaram isoladamente. Playwright cobriu desktop e celular, claro/escuro, movimento reduzido, foco, Escape, lote misto, responsividade e console; abas e servidor local foram encerrados. A pesquisa externa supriu a ausência de resultado pertinente no Watermelon. Não houve deploy, certificado real ou ativação da coleta.

## 29/09/2026 — V-216: fila de certificados e senha por arquivo

D-193 removeu o teto funcional de 50 itens por meio de uma fila sequencial no navegador. Nomes no padrão usado pelo escritório (`Empresa - SENHA.pfx`) e o sufixo numérico separado por espaço são interpretados localmente. Quando a senha não abre o A1, somente o item corrente pausa e a tela oferece digitação, nova tentativa ou pular, preservando o restante do lote. O servidor continua sem devolver ou registrar nome bruto e senha.

A validação visual local percorreu o fluxo completo em celular com dois arquivos, duas pausas e resumo final, sem erro de console. A versão de assets foi incrementada para impedir cache do fluxo antigo. A homologação com A1 real continua condicionada ao certificado autorizado e não foi simulada como concluída.

Snapshots de PostgreSQL e Valkey foram agendados antes do deploy. A release 15 terminou com migration job, canário, web e worker aprovados. O health externo retornou 200 com banco/cache `ok`; o Celery reconectou ao Valkey e ficou `ready`. A regressão focada final somou 114 aprovados e 1 ignorado opcional, com Ruff, MyPy, Django check, migrations check, sintaxe Node e diff check aprovados.

## 29/09/2026 — V-217: central de certificados recuperável

D-195 reorganizou a central para mostrar primeiro as empresas sem A1 e depois todos os certificados cadastrados, com contagens separadas de cobertura, vencimento e pendências. O filtro inicial deixou de esconder certificados válidos. O modal nasce fechado e só abre por ação explícita; fechar, Escape ou “Cancelar fila” interrompem a requisição corrente. Nome e senha continuam somente no navegador. Respostas HTML/500 agora viram uma etapa curta de tentar novamente ou pular, sem erro técnico bruto e sem interromper os próximos arquivos.

O upload de A1 vigente prepara a sincronização da empresa e, quando o gate ADN estiver habilitado, agenda a primeira tarefa após o commit. Certificado vencido não habilita coleta; o dispatcher também exclui vencidos e revogados, mantendo cada empresa isolada. A mensagem de ativação informa que empresas inválidas foram ignoradas e que as válidas continuam normalmente. O gate real de D-189 permanece fechado até o piloto autorizado.
## 29/09/2026 — V-218: fila oficial sequencial e notas classificadas na lista

D-201 a D-203 foram publicados na release 21. A coleta processa uma empresa por vez, persiste último e maior NSU por página, continua a mesma empresa enquanto houver páginas e só então libera a próxima. A Bianchi passou de 1.327 para 1.746 documentos observados; uma retomada pós-deploy concluiu 50 documentos com NSU 50/50, sem erro ou retry. Health de banco/cache e máquinas web/worker passaram.

A lista principal agora agrupa por empresa, usa apenas Todas/Classificadas/Não classificadas, abre por padrão a competência anterior e permite classificar e baixar o ZIP sem mudar de tela. A antiga área Revisões foi removida da navegação. Noventa e cinco testes focados e as verificações estáticas passaram; Playwright local cobriu desktop e celular e foi encerrado. A inspeção visual adicional em produção ficou indisponível por ausência de browser no MCP. O pacote permanece de conferência, não importação automática no Domínio, até resolver Q-39.

## 29/09/2026 — V-219: acumulador sem botão salvar e lote por filtro

D-204 foi implementada na central de NFS-e. O operador vê o número fiscal da nota, corrige o acumulador por um campo com catálogo e recebe feedback `Salvando…`/`Salvo` sem recarregar. Cada correção acrescenta artefato, histórico e auditoria, e a exportação resolve a ponta da cadeia imutável. A seleção aceita nota, empresa, página ou todos os classificados do filtro e informa a abrangência antes do download.

Ruff, sintaxe Node, Django check e migrations check passaram; a regressão focal fechou em 19 aprovados. Playwright MCP verificou desktop e celular, salvamento real `23` → `24`, seleção global, teclado, foco, movimento reduzido, ausência de overflow e console limpo; a aba e o servidor foram encerrados. A suíte integral teve 991 aprovados e duas falhas em asserções legadas que ainda exigem a tela de revisões retirada por D-202. Não houve deploy nem homologação do importador Domínio; Q-39 continua aberta.

## 30/09/2026 — V-220: Neon em produção, exportação ACU e detalhe de empresa

Os bancos principal e knowledge foram migrados ao Neon somente depois de contagem e hash de conteúdo idênticos. O Fly permaneceu com web, worker e Valkey; a release 27 concluiu e o Postgres Fly antigo foi mantido intacto para rollback. O pacote percorre o XML inteiro por nome local `ACU`, e a prova com XML real confirmou uma tag com o código vigente sem alterar o original. O smoke autenticado da Bianchi confirmou HTTP 200 nas telas centrais e corrigiu o 404 de empresas pausadas. A coleta chegou a 14.452 documentos, com sucesso registrado nas 56 sincronizações e retentativa do 404 legado. Q-39 continua sendo o limite para declarar importação Domínio homologada.

## 30/09/2026 — V-221: PostgreSQL Fly parado

Por D-208, a máquina do banco legado `cica-contabil-db` foi parada depois de reconfirmar os quatro URLs de banco no Neon. O site, o health, web, worker e consultas reais pelos dois aliases permaneceram saudáveis; o acervo continuou crescendo no Neon e chegou a 14.552 NFS-e. A máquina e seu volume foram preservados para rollback e não foram destruídos.

## 30/09/2026 — V-223: reauditoria de facilidade de uso

V-227: links Empresas → NFS-e agora usam ID autorizado, com contexto explícito, persistência entre filtros/atalhos e download limitado à empresa. Três testes e sete subtestes passaram; Playwright desktop/celular percorreu teclado, seleção e saída para carteira. Ruff/MyPy/JS aprovados. Browser e servidor encerrados; sem publicação.

V-226: Empresas passou pela nova revisão com pesquisa prévia. Corrigidos busca de CNPJ sem pontuação, contador filtrado, identificação de pausada e nomes dos filtros de certificados. A validação de cadastro já recusava CNPJ inválido; agora o modal mantém erro visível e foco correto. Vinte e dois testes e dois subtestes passaram, além de Ruff/MyPy/diff check e Playwright desktop/celular. Browser e servidor encerrados; sem publicação.

V-225 acrescentou histórico de downloads com nomes claros, identificação técnica recolhida e caminho direto para novo pacote. A falha de abertura do arquivo passa a ser tratada antes de marcar download. Browser desktop/celular validado e encerrado; checks estáticos passaram. Regressão integral iniciada para a barreira de publicação; produção segue na versão 31.

Resultado final V-225: 1.002 testes e 36 subtestes aprovados, três skips conhecidos; corrigidos o título legado no teste e a emissão fictícia do proprietário demo por sessão. MyPy passou em 221 arquivos após explicitar duas variáveis de texto no validador do runner, cujos seis testes também passaram. Ruff src/runtime/tests aprovado. Publicação continua pendente.

Continuação V-224: validado o lote de 165 notas em duas páginas no tenant sintético comum; corrigidos estado parcial da seleção, rótulo da ação por página e recusa de filtros/seleções inválidos. Regressão final: 23 testes e sete subtestes aprovados, além de Ruff, MyPy e sintaxe JS. Navegador e servidores QA encerrados. Sem deploy.

D-211 e o goal ativo exigem reauditoria inclusive de telas anteriores, com pesquisa prévia por tela. NFS-e recebeu acesso explícito ao lote, instrução contextual, nomenclatura clara, aba ativa única e seleção coerente. Corrigida a pasta mensal do ZIP na virada UTC/local. V-223 registra referências, 29 testes aprovados, verificações estáticas e Playwright desktop/celular com downloads fictícios. Implementação local; publicação e revisão das demais jornadas continuam abertas.

## 30/09/2026 — V-222: Neon suspende sem interromper trabalho

Continuação 01/10/2026, V-231: preparado serviço PostgreSQL com digest validado e suíte integral antes dos builds no CI existente. Sete testes de segurança da configuração passaram; YAML/ordem/porta/ausência de continue-on-error verificados localmente. Nenhuma execução GitHub ou publicação foi acionada; enforcement remoto permanece pendente.

Continuação 01/10/2026, V-230: regressão PostgreSQL local expôs locks inválidos nas projeções de Guias, DCTFWeb e Parcelamentos e falhas do harness (fechamento direto de streaming/data variável). Correções realizadas conforme D-154; repetição integral aprovou 1.012 testes/39 subtestes, com somente um skip opcional de browser. Migração 0067 validada com 1.001 notas históricas e reversão. Sem produção ou fornecedor acionado.

V-230 encerrada: três testes adicionais de projeção com quatro conexões simultâneas passaram. Contêiner exclusivo encerrado/removido automaticamente e ausência confirmada; somente dados sintéticos descartados. Pendências externas e publicação continuam abertas.

Continuação local V-229/D-212: corrigida exposição de metadados de pacotes fora da carteira na lista de downloads. Novo vínculo pacote/notas permite autorização integral no SQL antes de paginar. Migração/backfill local e testes de autorização passaram; Playwright confirmou lista restrita, download e vazio após mudança de carteira em desktop/celular. Publicação e validação PostgreSQL continuam pendentes, com gate de troca dos escritores documentado em VALIDACOES.md.

Regressão V-229 encerrada: 1.009 testes/39 subtestes aprovados, três skips explícitos; Ruff global e MyPy em 221 arquivos passaram. Nenhuma publicação foi realizada.

Continuação local V-228: histórico NFS-e de empresa pausada passou a respeitar o mesmo acesso do cadastro, sem entrar na carteira ativa nem reativar coleta. Mensagem de pausa, retorno ao cadastro, edição oculta e limpeza de filtros com empresa preservada. 61 testes/nove subtestes passaram e o teste específico passou novamente após o ajuste final; Playwright desktop/mobile baixou 83 documentos e recuperou o ZIP pelo histórico. Limites e referências em VALIDACOES.md. QA encerrado; sem publicação.

D-210 separou liveness de readiness no Fly, alinhou em 15 minutos somente as varreduras de recuperação e retirou da agenda integrações desativadas. Enfileiramento normal, coleta NFS-e, leases, checkpoints e retentativas permanecem imediatos. O endpoint Neon mantém 0,25–1 CU e agora suspende após cinco minutos ociosos.

As releases 30 e 31 publicaram a mudança diretamente pelo Fly. Um erro de autenticação do builder e um panic posterior do `flyctl` foram observados na segunda publicação; a imagem já havia sido aplicada, e o worker principal foi iniciado e validado explicitamente. Estado final verificado: web e worker versão 31, liveness e readiness 200, banco/cache `ok`, Celery `pong`, dois aliases PostgreSQL acessíveis e 59 sincronizações NFS-e preservadas. A primeira hora tranquila medida consumiu 387 CU-segundos contra aproximadamente 900 antes da otimização.

## 01/10/2026 — V-232: reauditoria das simulações Integra

Parcelamentos/lote DCTFWeb isolados por sessão também para membro demo autorizado. Corrigido separador de milhar no identificador do formulário, encontrado pelo clique real; teste extrai valor renderizado. 64 testes focados e quatro repetidos após ajuste passaram; Ruff/MyPy aprovados. Desktop/mobile e teclado nos limites de V-232. Navegador encerrado; sem publicação. Consulta individual e descoberta do lote permanecem pendentes.

## 01/10/2026 — V-233: consulta individual encontrável e isolada

Consulta DCTFWeb demo não aciona mais serviço persistente; conclusão fica por sessão e o texto distingue simulação de documento oficial. Atalho por guia torna a consulta acessível na carteira. Cinquenta testes passaram; Ruff/MyPy aprovados. Playwright percorreu o caminho da carteira ao resultado em desktop/mobile e teclado, e a recuperação de competência inválida. Auditoria de guidelines concluída nos templates; referências/limites em V-233. Browser e QA encerrados, sem publicação. Lote e estados reais continuam pendentes.

## 01/10/2026 — V-234: lote descoberto antes da seleção

Ação de revisão de lote visível, instrução página/limite, seleção ausente para consulta somente; centavos sem localização, UUID canonicalizado e competência inválida recusada. Playwright percorreu carteira QA extensa, seleção e prévia bloqueada sem contrato em desktop/mobile. Sobreposição mobile encontrada e corrigida. 110 testes/11 subtestes, Ruff/MyPy/JS aprovados. Browser/QA encerrados; sem publicação nem Serpro. Evidências e limites em V-234.

## 01/10/2026 — V-235: acompanhamento e estados DCTFWeb

Fixture local dos cinco estados criada; atualização de resultado via GET e identificação de registro incerto adicionadas, sem repetição de consulta. Dez combinações estado/largura percorridas, PDF sintético baixado e fila escura conferida. Regressão completa: 1.025 aprovados/43 subtestes, seis skips explícitos; depois 23 DCTFWeb/quatro subtestes passaram com o ajuste final. Ruff/MyPy aprovados; QA/browser encerrados. Limites em V-235; sem publicação nem fornecedor.

## 01/10/2026 — V-245: recuperação do seletor de aparência

Logs de produção confirmaram token CSRF incorreto, não domínio/origem. O seletor passa a
renovar o token antes do POST sem relaxar a proteção, e rejeições HTML recebem página CICA
com retorno seguro; APIs continuam JSON. Playwright reproduziu um campo deliberadamente velho,
confirmou refresh 200 → POST 302 → tema aplicado e inspecionou o fallback 403 responsivo.
Dezoito testes passaram; JS, Ruff, MyPy e diff check foram aprovados. Release Fly 34 publicada;
o mesmo cenário passou em `cicacontabil.com.br`, web/worker/check saudáveis e liveness/readiness
200 com banco/cache `ok`. Pesquisa, auditoria e limites estão em V-245.

## 01/10/2026 — V-244: filtro mensal dos fechamentos

O filtro criticado na Visão geral foi recomposto como campo vertical com contorno completo e
ação curta: compacto no desktop, largura integral no celular, erro junto ao mês e feedback após
submit. Playwright validou claro/escuro, 1440 e 375 px, teclado, foco, competência inválida,
URL/resultado e console sem erros. 38 testes/12 subtestes passaram; o teste específico passou
novamente após a asserção final. Auditoria e limites em V-244; sem publicação.

## 01/10/2026 — V-243: descoberta e busca na Conciliação

A central passou a apresentar importar → processar → revisar → exportar e mantém a importação
visível. Quatro seletores de empresa ganharam combobox pesquisável por nome/código, confirmação
explícita, contagem/limite, teclado e fallback nativo. A auditoria atual manteve o submit
acionável e focou o arquivo ausente. Playwright percorreu desktop/mobile, claro/escuro,
movimento reduzido, URL, erros e modo sem JavaScript com 240 empresas; correções de `Esc`,
seleção implícita e validação foram rechecadas. 51 testes/24 subtestes, JS, Ruff, MyPy e diff
check aprovados. Browser/QA encerrados; sem upload real, Q-39, carga, publicação ou homologação.
Fontes e limites em V-243.

## 01/10/2026 — V-242: seleção segura na configuração da Conciliação

Empresa explícita inválida, fora da carteira ou ambígua não cai mais na primeira empresa;
POST exige empresa no corpo e ações/UUIDs inválidos são recusados antes de qualquer mutação.
Erros ganharam resumo navegável, associação ao campo, conteúdo preservado e recuperação pelo
próprio seletor. Playwright validou desktop/mobile, tema escuro, movimento reduzido, teclado,
foco, erro e fallback sem JavaScript com carteira sintética de 240 empresas; o overflow mobile
encontrado foi corrigido. 96 testes/96 subtestes e repetição final de quatro testes/24 subtestes
passaram; Ruff, MyPy e diff check aprovados. Fontes, auditoria e limites em V-242; sem publicação
ou homologação externa. Regressão SQLite completa: 1.039 testes/139 subtestes aprovados,
seis skips explícitos, em 108,81 s; provas PostgreSQL não foram repetidas.

## 01/10/2026 — V-241: limite das rotas avançadas da demo

D-211 registrado antes do guard. Doze rotas avançadas de Conciliação demo recusadas antes do acesso operacional; central fictícia preservada, recusa com retorno contextual. 94 testes e 72 subtestes aprovados; Ruff/MyPy/diff check aprovados. Playwright desktop/mobile/landscape validou recusa, teclado, foco, temas e retorno; configuração não-demo continua 200. Console somente com os HTTP 403 esperados. QA/browser encerrados. Regressão integral e limites detalhados em V-241; sem publicação/homologação.

Regressão completa SQLite final: 1.037 testes e 115 subtestes aprovados, seis skips explícitos, 115,01 s. Não substitui prova de concorrência PostgreSQL.

## 01/10/2026 — V-240: comparação demo de Conciliação

Membro demo usa a mesma simulação privada que visitante; auditor bloqueado, upload recusado. Demo mostra diretamente a comparação, sem painéis compartilhados, e busca vazia orienta filtros. 91 testes focados e cinco repetidos após ajuste final aprovados; Ruff/MyPy/diff check aprovados. Navegador desktop/mobile verificou confirmação, cancelamento/foco, evidência, isolamento e preservação da navegação não-demo. QA/browser encerrados. V-240 detalha limites; endpoints avançados permanecem em revisão, sem publicação/homologação.

## 01/10/2026 — V-239: contador DTE por carteira e sessão

Resultado final da repetição SQLite: 1.031 testes e 43 subtestes aprovados, seis skips, 108,98 s; sem falha. PostgreSQL não repetido nesta rodada.

Central Integra alinhada à fila: escopo integral para lote real e progresso privado para qualquer entrada demo. Dados de sessão inválidos não produzem lote parcial. Cobertura de carteira, revogação e sessões ampliada; Playwright verificou contador 0→1→0 e isolamento 1/0 em dois contextos. Primeira regressão completa revelou fixture com total divergente; corrigida sem relaxar bloqueio, repetição registrada em V-239. Ruff/MyPy passaram; QA/browser encerrados. Sem publicação/fornecedor.

## 01/10/2026 — V-238: acesso direto ao preparo e revisão DTE

Preparação deixa de ficar recolhida, ganha atalho principal no topo e revisão tem atalho secundário. Links preservam filtros/seleção e funcionam sem JS; texto demo corrigido, seleção por teclado verificada, busca dependente de JS escondida no fallback. Fluxo local desktop/mobile, erro vazio, foco e modo escuro conferidos. 13 testes DTE aprovados após corrigir asserção ampla; limites do teste de busy state em V-238. Sem publicação/Serpro; browser/QA encerrados.

## 01/10/2026 — V-237: escopo integral da fila DTE

Lista, contador e POST de decisão agora exigem acesso atual a todos os itens da consulta pendente. Complemento registrado em D-212 antes da implementação. 12 testes DTE aprovados, Ruff e MyPy da view aprovados. Playwright desktop/mobile validou filtros, foco e estados vazios/bloqueados; carteira restrita coberta por integração, não por navegador. Sem layout novo, fornecedor ou publicação. Sessão e servidor QA encerrados; próximos itens e limites em V-237/etapa 08.

## 01/10/2026 — V-236: isolamento DTE e confirmação explícita

Membro demo usa sessão como visitante; removida abertura persistente compartilhada, preservados confirmação/permissões e bloqueio de paginação externa. Histórico vazio corrigido e centavos preservados nos formulários. 65 testes focados passaram; Playwright confirmou fluxo local e isolamento entre dois contextos da mesma conta. Ruff/MyPy aprovados. Navegador/QA encerrados; limites em V-236, sem publicação ou consulta fiscal real.

## 01/10/2026 — D-213 / V-246: popular a demo em produção

Confirmada a ausência de atividades no tenant demo publicado. Implementado populador transacional e repetível, com guarda is_demo, seis modelos, duas competências e três personas sem senha utilizável. Corrigida a agenda pessoal de visitantes/administradores demo; detalhes de consulta e recusa de POST preservam registros compartilhados. Full suite final: 1.046 aprovados, cinco skips PostgreSQL e 139 subtestes. Publicada imagem derivada da release 32 com somente seis arquivos; release 33 executou o seed sem falha. Inventário final: 84 atividades, 42 atribuições, 60 evidências, 168 eventos; replay criou zero. Playwright verificou telas reais desktop/mobile, teclado, foco, filtros, detalhe, evidência, vazio/erro e console; capturas inspecionadas. Web/worker/health saudáveis; browser e QA exclusivo encerrados. Nenhuma fonte externa, cobrança, mensagem, senha redefinida ou escrita em tenant operacional. Não conclui homologações pendentes; rotina de atualização mensal é manual pelo comando documentado.
## 01/10/2026 — D-215 / V-247: página inicial orientada à próxima ação

Visão geral recomposta após pesquisa: resumo contextual, próxima ação, escopos autoexplicativos,
quatro filtros acionáveis e agenda de dez cartões com prazo relativo/exato e exceções úteis.
Responsável não se repete na visão pessoal; fechamento fica recolhido com estado preservado na
URL. Playwright percorreu desktop/mobile, claro/escuro, teclado, foco, filtros, paginação, vazio
e erro; sem overflow ou console errors. Full suite final: 1.047 testes/139 subtestes, seis skips;
repetição focada pós-isolamento do CSS: 137/19. Ruff, MyPy, Django e migrações aprovados. Fontes,
auditoria e limites em V-247; sem mutação de tenant real ou homologação externa.

Publicada release Fly 37 por imagem mínima derivada da release 34, com somente quatro arquivos da
dashboard. Release command, web, worker e health passaram; readiness informou banco/cache `ok`.
Entrada demo real confirmou POST 302, `/app/` 200, CSS 200 e a nova hierarquia no HTML. Browser
indisponível na retomada impediu repetir a inspeção visual no domínio; a inspeção local anterior
permanece a evidência visual desta entrega.

## 01/10/2026 — D-216 / V-248: NFS-e em lote legível e pacote por empresa

Reauditoria funcional iniciada na produção: a ação em lote já estava encontrável e operacional,
mas o ZIP omitia o nome da empresa nos diretórios. O gerador demo e o pacote não-demo passaram a
usar caminho seguro `código - empresa`, também no manifesto/fotografia. A central NFS-e ganhou
tipografia mobile legível, inputs de 16 px e ações principais de 44 px, sem alterar regra fiscal.

Pesquisa prévia: UI/UX Pro Max; Watermelon sem resultado em duas buscas; padrões públicos de
Linear, Google Drive, Carbon e MUI; Web Interface Guidelines atuais lidas e arquivos finais
auditados. Playwright local e publicado cobriu desktop/mobile/paisagem, claro/escuro, teclado,
foco, filtros, vazio, loading, falha de rede, seleção e downloads emitidas/tomadas. Os ZIPs da
produção confirmaram pasta e manifesto com nome da empresa; console limpo e sem overflow.

147 testes/82 subtestes focados e regressão integral com 1.048 testes/139 subtestes passaram;
seis skips explícitos. Ruff, MyPy, Django e migrações passaram. Release Fly 38 publicada por
overlay de quatro arquivos sobre a release 37; web/worker/health, liveness e readiness saudáveis.
Q-39 e a homologação Domínio continuam abertos; nenhuma fonte fiscal ou tenant operacional foi
alterado. Browser Playwright e QA local encerrados.

## 01/10/2026 — D-217 / V-249: coleta NFS-e orientada à ação

Reauditoria da coleta com UI/UX Pro Max, Watermelon (sem correspondência em duas buscas), padrões
de GitHub Actions, Power Platform e AWS Step Functions e Web Interface Guidelines atuais. A tela
agora explicita simulação, situação, próximo passo e exceções; configuração fica recolhida. Ações
demo são privadas à sessão, repetição não despacha task real e empresa sem A1 válido não ativa.

Onze testes focados, Ruff, MyPy, Node, Django e migrações passaram. Playwright local validou
desktop/mobile, temas, movimento reduzido, teclado, foco, erro/recuperação e overflow. Release 43
publicada com build completa após rollback imediato da tentativa de manifesto incompleto; health,
readiness, dashboard, NFS-e, assets e endpoint da fila responderam 200. O browser automatizado não
estava disponível para repetir a inspeção visual publicada; a produção foi conferida por sessão
demo HTTP e conteúdo. Q-39, carteira real, carga e piloto continuam pendentes.

## 01/10/2026 — D-219 a D-222 / V-251 e V-252: senha e conferência NFS-e

O mínimo de senha foi alinhado a oito caracteres em cadastro, ativação e redefinição, com prova
de sete inválida e oito válida. Na NFS-e, a comparação autorizada com o HubCobalchini levou para
a lista os papéis prestador/tomador, entrada/saída, contraparte, competência, valores e retenções
explícitas. O download da demo virou uma ação única que separa Emitidas/Tomadas e usa apenas
`CÓDIGO-` por empresa.

Depois da correção direta do proprietário, o contrato errado `ACU` foi removido do adaptador: a
cópia derivada agora lê/escreve `infNFSe/valores/acum`, preserva namespace e bloqueia XML sem
`infNFSe`; o original não muda. A coleta normaliza `acum`, prioriza `dhProc` e só classifica o
movimento por coincidência inequívoca do CNPJ. O pacote continua privado e não homologado (Q-39).

Playwright local verificou NFS-e em desktop/mobile, escuro, redução de movimento, teclado, foco,
filtros, retenções, seleção e vazio, sem overflow/console. Regressão integral final: 1.066 testes,
139 subtestes, seis skips; Ruff, MyPy, Django, migrações e diff passaram. Browser e QA encerrados;
nenhum deploy, tenant real ou provedor foi alterado.

## 01/10/2026 — D-223 e D-224 / V-253 e V-254: histórico e retenções NFS-e

Acumuladores e Exportações foram reauditorados para descoberta e recuperação: busca no banco,
filtros, paginação, contexto de origem, escopo, período, responsável, estado e código do pacote.
Depois, a Central NFS-e recebeu relatórios PDF e XLSX do recorte atual com entrada/saída, detalhes
da nota e ISS, PIS, COFINS, CSLL, IRRF e INSS separados. O total ignora agregados inconsistentes
e soma apenas valores retidos explícitos; texto fiscal não pode virar fórmula no Excel.

UI/UX Pro Max, Watermelon (sem correspondência em duas buscas), documentação oficial da NFS-e,
HubCobalchini autorizado e Web Interface Guidelines atuais foram aplicados. Playwright validou
desktop/mobile, tema, movimento reduzido, foco, alvos e overflow. PDF foi renderizado página a
página; XLSX foi reaberto e conferido estruturalmente, pois artifact-tool/LibreOffice não estavam
disponíveis. Validação focada: 41 testes e sete subtestes; a regressão integral concluiu com 1.068
testes, 139 subtestes e seis skips, além de Ruff, MyPy, Django e migrações. Nenhuma fonte, tenant
real, publicação ou cobrança foi acionada; Q-39 e amostra real permanecem.

## 02/10/2026 — D-225 / V-255: histórico NFS-e de empresa pausada

A reauditoria confirmou o acesso histórico explícito para proprietário sem carteira restrita e a
recusa para operador com carteira definida. A tela ganhou contexto de consulta, manteve downloads e
relatórios e deixou de oferecer semanticamente classificação bloqueada. Também foi corrigida a
contagem contraditória de revisão aberta quando a nota já possuía acumulador. UI/UX Pro Max,
Watermelon, GitHub, Slack, Jira, QuickBooks e as Web Interface Guidelines atuais orientaram a
decisão. Playwright cobriu desktop/mobile, escuro, movimento reduzido, teclado, vazio, seleção,
download, overflow e console; browser/QA encerrados. Foram aprovados 27 testes e sete subtestes
focados e a regressão integral com 1.068 testes, 139 subtestes e seis skips; Ruff, MyPy, Django e
migrações também passaram. Sem fonte fiscal, tenant real ou deploy.

## 02/10/2026 — D-226 / V-256: recuperação global de erros

Foram registrados handlers CICA para 400, 403, 404 e 500 com status real, resposta neutra para não
enumerar recursos protegidos, ação de recuperação e JSON preservado em `/api/`. As respostas não
ficam em cache e bloqueiam sniffing. O 500 não consulta banco para escolher destino e possui um
fallback final sem template, reversão de URL ou reflexão da exceção.

UI/UX Pro Max, Watermelon (sete blocos encontrados no retry), GitHub Docs, MDN, Slack, Atlassian e
as Web Interface Guidelines atuais orientaram a composição. Playwright MCP validou desktop/mobile,
claro/escuro, movimento reduzido, teclado, foco de 3 px, alvos de 49 px, ausência de overflow,
assets 200 e retorno ao início 200. Somente o status esperado do documento de erro apareceu no
console; sem falha de JavaScript/asset. Browser, servidor e scripts temporários foram encerrados.

Sete testes focados passaram em 32,01 s. A regressão integral aprovou 1.075 testes e 139 subtestes,
com seis skips explícitos, em 149,97 s. Ruff, MyPy, Django check e migrações passaram. Nenhum dado
real, tenant, publicação, serviço externo ou cobrança foi acionado.

## 02/10/2026 — D-227 / V-257: Conciliação por exceção recuperável

A reauditoria não-demo encontrou duas promessas incorretas: falhas de importação podiam ficar atrás
das métricas sem próximo passo e um layout salvo para arquivo já concluído afirmava processamento
iniciado. A próxima ação agora prioriza mapeamento, conta, OCR ou falha; cada linha mostra orientação
segura e ação específica, sem renderizar a exceção bruta. Reaplicação de regras só aparece quando
existem movimentos e o resultado do salvamento do layout informa se algo realmente entrou na fila.

UI/UX Pro Max, Xero, QuickBooks, BlackLine e SaaSFrame orientaram a sequência e a recuperação;
Watermelon não encontrou bloco em duas buscas. A inspeção Playwright revelou campos de 40 px, links
de erro de 32 px e a tabela ilegível em 390 px. O estado final usa alvos de 44 px, cartões rotulados,
foco de 3 px, largura 356 px, zero overflow, erro focado com escolhas preservadas e nenhum segredo ou
erro de console. Browser e servidor QA foram encerrados. As Web Interface Guidelines atuais foram
reaplicadas sem achado material final.

64 testes e 24 subtestes focados passaram em 37,05 s; a regressão integral aprovou 1.077 testes e
139 subtestes, com seis skips explícitos, em 146,27 s. Ruff, MyPy, Django check, Node, migrações e
diff-check passaram. Nenhum arquivo bancário, tenant, integração, publicação ou cobrança real foi
acionado; revisão/exportação completa e destino Domínio real continuam dependentes de Q-39.

## 02/10/2026 — D-228 / V-258: revisão individual e entrega verificável

A revisão individual da Conciliação passou a mostrar um próximo passo derivado do estado, preservar a
data no campo nativo, focar erros e impedir geração de lançamento antes de os dados estarem completos.
Ações secundárias foram recolhidas. No histórico de exportações, downloads e confirmações revalidam o
SHA-256; confirmação exige aceite explícito, hash, permissão e gate Q-39, registra ator/instante, é
idempotente e não impede baixar o arquivo depois. Conteúdo adulterado não avança o estado.

UI/UX Pro Max, QuickBooks, Xero e Ramp orientaram a separação entre revisão, decisão e sincronização;
Watermelon não encontrou resultado em duas buscas. A auditoria atual das Web Interface Guidelines
levou ao bloqueio de envio duplicado. Playwright MCP percorreu desktop e 390 px, tema escuro, movimento
reduzido, teclado, foco, erro e confirmação sintética; corrigiu data vazia, ação precoce, hash quebrado,
painel esticado e alvo de 39 px. Estado final sem overflow ou aviso/erro no console. Browser e QA foram
encerrados ao fim da rodada.

60 testes e 24 subtestes focados passaram em 33,36 s; a regressão integral aprovou 1.080 testes e 145
subtestes, com seis skips explícitos, em 132,86 s. Ruff, MyPy, Django check, Node, migrações e auditoria
de interface passaram. Nenhum dado real, integração, publicação ou cobrança foi acionado; Q-39 segue
bloqueando o destino Domínio real.

## 03/10/2026 — D-229 / V-259: configuração contábil sem falso requisito

A configuração da Conciliação dizia “pronto” com zero contas e apresentava período/automação como
pré-requisitos. O serviço, porém, exige conta contábil para partidas, usa conta financeira quando um
extrato precisa identificar a origem e somente bloqueia datas cobertas por período explicitamente
fechado. A interface agora declara essas diferenças, oferece uma próxima ação e mantém opcionais como
opcionais.

Os cinco formulários simultâneos viraram painéis sob demanda; só o essencial faltante abre no início.
Deep-link, aviso de edição não salva, resumo de erro focado, valores preservados, loading e retorno à
seção foram verificados. As seis listas têm paginação de 25 registros e cartões em 390 px. Período
exige motivo dentro de confirmação progressiva. Auditor autorizado consulta sem controles e não
consegue executar POST.

UI/UX Pro Max, QuickBooks, Xero e SAP orientaram preparação, plano de contas e proteção de períodos;
Watermelon não encontrou resultado em duas buscas. A fonte atual das Web Interface Guidelines foi
aplicada. Playwright MCP validou desktop/mobile, escuro, movimento reduzido, teclado, foco de 3 px,
alvos de 44 px, deep-link, erro, prevenção de saída, ausência de overflow e console limpo. Browser e
servidor QA foram encerrados ao final.

62 testes e 24 subtestes focados passaram em 36,75 s; a regressão integral aprovou 1.082 testes e 145
subtestes, com seis skips explícitos, em 136,66 s. Ruff, MyPy, Django check, Node e migrações passaram.
Nenhum dado real, integração, publicação ou cobrança foi acionado; Q-39 permanece aberta.

## 03/10/2026 — D-230 / V-260: auditoria legível e segura da Conciliação

A trilha deixou de usar código técnico e UUID como hierarquia principal. Cada evento agora explica a
atividade, categoria, responsável, instante, registro afetado e resultado; apenas metadados de uma
lista segura ganham rótulo de negócio. Código e referências permanecem disponíveis sob detalhe
técnico, sem JSON bruto, hash de IP, request id, hash de arquivo ou payload financeiro.

Busca, atividade, sucesso/falha e intervalo são combináveis e ficam na URL. Filtro inválido retorna
zero com próximo passo, datas usam limites indexáveis e a página contém 50 eventos. O resumo distingue
histórico, resultado atual e falhas. Permissões e escopo de escritório não mudaram.

UI/UX Pro Max e as referências GitHub, Microsoft Purview, Cloudflare, Atlassian e GitLab orientaram
hierarquia e filtros; Watermelon não encontrou resultado em duas buscas. A fonte atual das Web
Interface Guidelines foi reaplicada. Playwright MCP validou desktop e 390 px, escuro, movimento
reduzido, teclado, foco, erro, detalhe, filtros, 44 px, overflow e console; a sobreposição do alerta
mobile encontrada na primeira rodada foi corrigida. Browser e servidor QA foram encerrados ao final.

63 testes e 24 subtestes focados passaram em 35,11 s; a regressão integral aprovou 1.083 testes e 145
subtestes, com seis skips explícitos, em 137,47 s. Ruff, MyPy, Django check, migrações e diff-check
passaram. Nenhum dado real, integração, publicação ou cobrança foi acionado; Q-39 permanece aberta.

## 03/10/2026 — V-261: importação e prévia operacional da folha

Aplicada D-231 no setup: fluxo em três passos, ajuda contextual, pré-validação sem escrita, diagnóstico por linha, confirmação bloqueada com pendências, duplicata concluída direcionada ao histórico e isolamento dos formulários por ação. O histórico foi adaptado para cartão no celular.

Dez testes focados passaram em 24,41 s. A regressão integral aprovou 568 testes em 8,77 s, com um skip explícito, em quatro processos e bancos SQLite isolados. Ruff, MyPy (221 arquivos), Django check, migrações e diff-check passaram. Playwright validou desktop e mobile escuro, movimento reduzido, teclado/foco, erro/vazio, 44 px, overflow e console. Nenhum sistema externo foi acionado; homologação CSV/XLSX real continua aberta.

## 03/10/2026 — D-232 / V-262: conferência da folha por competência

A ficha da empresa passou a exibir pessoas, bruto, descontos, encargos e líquido de cada fonte e a abrir a conferência pelo mês. Os seletores ficam limitados à competência, duas fontes são pré-selecionadas sem execução automática e existe uma única ação por mês comparável. O resultado explica quanto a fonte conferida ficou a mais ou a menos, separa totais ausentes e aponta a atividade como próximo passo sem mudar seu estado.

UI/UX Pro Max orientou período, reflow e recuperação contextual; Watermelon não encontrou composição em duas buscas. Materiais públicos de QuickBooks, Rippling, Gusto e ADP foram usados como referência de relatórios agregados, e as Web Interface Guidelines atuais foram reaplicadas. Playwright validou 1440 × 900 e 390 × 844, claro/escuro, movimento reduzido, descoberta, comparação, erro focado, ajuda associada, 44 px, overflow e console. Foram corrigidos corte horizontal mobile, coluna redundante, ação duplicada e foco tardio. Browser e servidor QA foram encerrados ao final.

Dezesseis testes focados passaram em 54,09 s. A regressão integral aprovou 568 testes em 8,338 s, com um skip explícito, em quatro processos e bancos SQLite isolados. Ruff, MyPy dos módulos alterados, Django check, migrações, sintaxe JavaScript e diff-check passaram. Nenhum dado real, integração, publicação ou cobrança foi acionado; a homologação com duas fontes reais autorizadas permanece aberta.

## 03/10/2026 — D-233 / V-263: Caixa Postal DTE orientada à leitura segura

A Caixa Postal passou a funcionar como uma caixa de trabalho: assunto, empresa, origem, datas e situação formam o contexto; cada mensagem tem uma única ação “Abrir resumo”. O histórico vira cartões no celular. O resumo local continua separado da abertura do teor, que exige confirmação própria por poder registrar ciência no ambiente real. Na demo, abertura e protocolo ficam isolados na sessão e não chamam o Serpro.

UI/UX Pro Max e as referências públicas da Receita Federal, DET, Microsoft 365 Message Center e Outlook orientaram ordem recente, lido/não lido, filtros e separação da ação sensível; Watermelon não encontrou composição em duas buscas. A fonte atual das Web Interface Guidelines foi reaplicada. Playwright MCP validou central e detalhe em 1440 × 900 e 390 × 844, claro/escuro, movimento reduzido, teclado, foco de 3 px, vazio, erro focado, preparo, simulação local, abertura fictícia, alvos de 44 px, ausência de overflow e console limpo.

Treze testes focados passaram em 54,79 s; a regressão integral aprovou 568 testes em 8,394 s, com um skip explícito, em quatro processos e bancos SQLite isolados. Ruff, Django check, sintaxe JavaScript, migrações e diff-check passaram. Nenhum dado real, consulta Serpro, publicação ou cobrança foi acionado; credenciais, contrato e piloto DTE autorizado continuam dependências externas.

## 03/10/2026 — D-234 / V-264: Radar como fila de triagem fiscal

A tabela do Radar escondia as ações em 390 px dentro de 650 px roláveis. Ela foi substituída por uma fila recente em cartões: fonte, tema, data, resumo e limite fiscal ficam juntos; “Analisar impacto” e “Abrir fonte oficial” permanecem visíveis. A saúde das fontes foi compactada e abre na falha. Vazio, filtros e paginação oferecem recuperação e URL canônica.

O detalhe separa leitura de decisão. O filtro local encontrou 1 e 0 resultados dentro de 240 empresas sem remover o `select` nativo. Erro de servidor focou o resumo, loading desabilitou o botão com texto de andamento, retorno preservou filtros e o filtro local não disparou alerta falso de edição. Owner criou/retomou uma atividade; Auditor recebeu “Ver análises”, não formulário, e continuou sem POST.

UI/UX Pro Max, Feedly, PolicyNote, Thomson Reuters Checkpoint Edge, Lexis+ e Google Alerts orientaram fila, filtros e triagem; Watermelon não encontrou composição em duas buscas. As Web Interface Guidelines atuais foram reaplicadas. Playwright MCP validou desktop/mobile, temas, movimento reduzido, teclado/foco, vazio, falha, loading, permissão, 44 px, ausência de overflow e console limpo.

Doze testes focados passaram em 53,55 s. A regressão integral aprovou 568 testes em 8,714 s, com um skip explícito, em quatro processos e bancos SQLite isolados. Ruff, Django check, JavaScript, migrações e diff-check passaram. Nenhuma fonte externa, publicação ou cobrança foi acionada; completude da coleta e aplicabilidade fiscal real permanecem dependências externas.

## 03/10/2026 — D-235 / V-265: fechamento dos relatórios de retenções NFS-e

O relatório foi revalidado contra o HubCobalchini e a documentação atual da NFS-e Nacional. A lista
expõe total e tributos retidos por nota; PDF e Excel `.xlsx` preservam filtros, movimento e seis
tributos separados. O detalhamento ganhou alvo de 44 px e texto maior, e o botão identifica `.xlsx`.

Playwright baixou os dois formatos, percorreu desktop/mobile, escuro, movimento reduzido, teclado,
foco, vazio, overflow e console. As três páginas do PDF foram renderizadas e inspecionadas; a
estrutura, fórmulas e tipos da planilha foram reabertos. Quarenta e um testes e sete subtestes focados
passaram em 55,92 s; a regressão integral aprovou 568 testes em 8,762 s, com um skip explícito. Ruff,
Django check, migrações e diff-check passaram. Browser e servidor QA foram encerrados. Sem publicação
ou dado real; amostra fiscal autorizada e retorno Domínio Q-39 permanecem dependências externas.

## 03/10/2026 — D-236 / V-266: Guias e DCTFWeb orientadas ao próximo passo

A carteira agora distingue apuração local, documentos DCTFWeb e guia oficial; o próximo passo vem
antes da carteira extensa e cada estado tem uma ação principal. Consulta individual e lote mostram
escopo, progresso e custo/bloqueio antes de qualquer autorização. Erros brutos e chaves de serviço
foram retirados da superfície, mantendo referência recolhida para suporte. Incerto não oferece retry.

UI/UX Pro Max, Manual DCTFWeb 2025, QuickBooks Tax Center e Stripe orientaram hierarquia, período,
lote e recuperação; Watermelon não encontrou composição em duas buscas. As Web Interface
Guidelines atuais foram reaplicadas. Playwright validou desktop/mobile/landscape, temas, movimento
reduzido, lote, filtros/vazio, modal/teclado/foco, falha/incerto, PDF demo, 44 px, overflow e console.

Vinte e seis testes focados passaram; a regressão integral aprovou **569 testes em 8,589 s, com um
skip explícito**. Ruff,
MyPy, Django check, migrações e diff-check passaram. Browser/QA encerrados. Sem Serpro, custo,
publicação ou dado real; contrato/credenciais, D-149/Q-40 e transições reais continuam abertas.
## 03/10/2026 — V-268: fechamento técnico das retenções NFS-e

Confirmada a entrega de retenções explícitas (ISS, PIS, COFINS, CSLL, IRRF e INSS), movimento de
entrada/saída e relatórios PDF/XLSX sob os filtros da Central NFS-e. A suíte focada aprovou 111
testes/7 subtestes e a regressão integral 1.087 testes/145 subtestes, com 6 skips documentados.
Ruff, MyPy, Django check, migrations e diff check passaram. O MCP visual estava indisponível;
nenhuma nova validação de navegador foi alegada e as evidências renderizadas de V-265 permanecem.
Sem deploy, amostra fiscal real ou chamada externa.
## 03/10/2026 — V-267: Parcelamentos úteis para o contador

A tela passou a seguir empresa → acordo → parcela → DAS, mantendo a carteira como escolha secundária. Consultas, emissões e lotes ganharam revisão de escopo/consumo; falhas e incertezas mostram orientação segura sem mensagem bruta; nova tentativa após estado incerto exige conferência humana no e-CAC. A demo emite PDF privado à sessão, marcado como fictício e sem validade fiscal. Playwright validou desktop, mobile escuro/reduced-motion, landscape, lote, busca vazia, modal, Tab/Escape, retorno de foco, download, overflow e console. Dezenove testes focados e verificações estáticas passaram; a regressão integral final aprovou 1.088 testes e 145 subtestes, com 5 skips PostgreSQL explícitos. Também foram eliminadas duas fontes de instabilidade da suíte: renderização do seletor de tema sem `request` e testes que presumiam resolução/ordenação temporal do Windows. Watermelon não encontrou composição pertinente; Receita, Stripe, QuickBooks e Xero orientaram a hierarquia e os estados. Sem Serpro, custo, dado real ou publicação.

## 03/10/2026 — D-268 / V-269: ficha de atividade orientada à decisão

A ficha agora responde primeiro onde, quando, com quem e qual é o próximo passo. Condições de
conclusão, responsável e evidências precedem estados técnicos; códigos ficam recolhidos e eventos
ganham rótulos humanos. Evidência, impedimento e conclusão são intenções separadas. Formulários
inválidos preservam dados e foco. A revisão de conclusão torna explícita a resolução de impedimento
quando as demais condições já foram atendidas. Auditor permaneceu estritamente consultivo.

UI/UX Pro Max e referências de Asana, Linear e ClickUp orientaram a hierarquia; Watermelon não
encontrou analogia em duas buscas. A fonte atual das Web Interface Guidelines foi reaplicada.
Playwright MCP percorreu desktop, mobile escuro e landscape, movimento reduzido, estados pendente,
vazio, pronto, impedido e inválido, permissões Owner/Auditor, teclado/modal/foco, histórico, overflow
e console. Setenta e sete testes e 12 subtestes focados passaram; Ruff, MyPy, Django, migrações,
JavaScript e diff-check passaram. Sem integração, dado real, custo ou publicação.
Regressão integral final: 1.090 testes e 145 subtestes aprovados; seis skips explícitos dependem do
Playwright Python opcional ou de locks reais no PostgreSQL.

## 03/10/2026 — D-271 / V-272: fechamentos por competência como fila contábil

O painel embutido na visão geral passou a informar atenção, comprovação, lacunas e empresas da página
antes dos detalhes. Exceções aparecem primeiro; cada empresa/área mostra progresso, próximo passo e
ação para a atividade. Concluídos ficam separados e ausência de requisitos permanece lacuna explícita.
Competência inválida não volta ao mês corrente: o recorte fica vazio e o erro recebe foco.

UI/UX Pro Max orientou feedback e cartões responsivos; Watermelon não encontrou analogia em duas
buscas. FloQast, Financial Cents e QuickBooks Books Review orientaram progresso, exceções e revisão por
período. A fonte atual das Web Interface Guidelines foi reaplicada. Playwright MCP validou desktop e
mobile escuro/reduced-motion, teclado, foco, detalhe, navegação, erro, overflow e console limpo; as
capturas finais estão em `artifacts/closing-v272-desktop-final.png` e
`artifacts/closing-v272-mobile-dark-final.png`. A regressão aprovou 1.095 testes e 145 subtestes, com
seis skips explícitos; Ruff, MyPy, Django, migrações e diff-check passaram. Browser e servidor foram
encerrados. Sem integração externa, dado real, custo ou publicação.

## 03/10/2026 — D-269 / V-270: central de atividades como fila de decisão

A central deixou de misturar trabalho atual e encerrado no recorte inicial. Prioridades aparecem
antes do refinamento; área, situação, fonte, empresa, competência e responsabilidade usam um único
formulário; filtros ativos são removíveis e a URL não conserva campos vazios. Parâmetro inválido,
escopo alheio ou prazo conflitante retorna zero registros, mensagem recuperável e foco.

Cada item mostra próximo passo, prazo relativo/exato, responsável e situação. No celular, a tabela
vira cartão sem esconder coluna; o conflito inicial com a largura mínima compartilhada foi detectado
visualmente e corrigido. UI/UX Pro Max confirmou reflow; Watermelon não encontrou analogia em duas
buscas. Linear, ClickUp, Asana e Microsoft Planner orientaram filtros, URL e dimensões de leitura.
As Web Interface Guidelines atuais foram reaplicadas sem achado material restante.

Playwright validou desktop, mobile escuro e landscape, movimento reduzido, filtros, chips, vazio,
erro focado, teclado, Owner/Auditor, URL limpa, retorno do navegador, 44 px, overflow e console.
Foram aprovados 135 testes/19 subtestes focados e 1.093 testes/145 subtestes integrais; seis skips
explícitos dependem do Playwright Python opcional ou de locks PostgreSQL. Ruff, MyPy, JavaScript,
Django, migrações e diff-check passaram. Sem dado real, fonte externa, custo ou publicação.

## 03/10/2026 — D-272 / V-273: cadastro de empresas como carteira de ação

A lista deixou de exigir leitura de cinco colunas técnicas para descobrir trabalho. Prioridades da
carteira aparecem antes da busca; filtros secundários ficam em refinamento e cada empresa mostra o
próximo passo com destino direto. Empresas pausadas não geram falso alerta. O filtro “sem código”
foi incluído e parâmetros inválidos agora retornam recorte vazio e erro focado, nunca a carteira
inteira. Cadastro duplicado preserva os campos e recebe resumo de erro no modal.

UI/UX Pro Max reforçou feedback, reflow e legibilidade. Watermelon não encontrou analogia em duas
buscas. Foram adaptados padrões de QuickBooks Accountant, TaxDome, Karbon e Financial Cents. As Web
Interface Guidelines atuais foram reaplicadas e corrigiram foco, alvos, tipografia e links de A1.
Playwright MCP percorreu desktop, mobile escuro/reduced-motion e landscape, prioridades, busca,
refinamento, vazio, erro, modal, Escape, 44 px, overflow e console final limpo. Capturas finais:
`artifacts/companies-v273-desktop-final.png` e
`artifacts/companies-v273-mobile-dark-final.png`.

Foram aprovados 24 testes e 2 subtestes focados e 1.097 testes/145 subtestes integrais; seis skips
explícitos dependem do Playwright Python opcional ou de locks PostgreSQL. Ruff, MyPy, Django,
migrações e diff-check passaram. Browser e servidor foram encerrados. Sem dado real, chamada
externa, custo ou publicação.

## 05/10/2026 — D-274 / V-274: reclassificação NFS-e pelo backup em produção

Os leiautes Krek confirmaram `infNFSe/valores/acum`. Foi criada rotina de prévia/aplicação com
fotografia pai/filho, streaming, evidência append-only, origem de resolução `backup`, proteção de
decisões humanas e auditoria. A ramificação Neon prévia permite restauração até 12/10.

A release Fly 45 aplicou a migração e permaneceu saudável. A prévia percorreu 29.042 notas; a
aplicação criou 16 artefatos, 39 revisões, atualizou 666 sugestões e resolveu 16 casos. 24.386 notas
ficaram em revisão por não possuírem correspondência única segura. Reexecução: zero mudanças. Os 16
XMLs derivados foram analisados com um único `acum` diretamente em `valores` e nenhum `ACU`. A
memória web foi elevada temporariamente para a operação e devolvida a 512 MB.

Regressão: 1.106 testes, 145 subtestes, seis skips explícitos; Ruff, MyPy, Django, migrações e
diff-check aprovados. Playwright desktop/mobile e a auditoria atual das Web Interface Guidelines
aprovaram a ficha tocada; browser e QA foram encerrados. Q-39 permanece aberta.
## 05/10/2026 — D-275 / V-275: auditoria integral e plano de conclusão

Solicitação: avaliar todo o CICA como produto, pesquisar sistemas similares online e criar plano.
Entregues diagnóstico funcional, matriz de telas/tarefas, pontos fortes, 14 achados principais,
referências de mercado, oportunidades fora do escopo atual, linguagem e roteiro de teste com usuários.
O plano mestre recebeu estado reconciliado das etapas 00–13, 31 pacotes, seis ondas, dependências,
responsáveis, aceites e próximo prompt. Sem implementação dos pacotes ou publicação.

Pesquisa pública e inspeção de código distinguiram trabalho faltante de homologação e de hipótese.
Playwright MCP percorreu 54 combinações em ambiente isolado atual, mais cenários sintéticos por
perfil. Detalhes, capturas, recusas esperadas e limites em V-275. Navegador e servidores abertos
nesta tarefa encerrados; alterações preexistentes preservadas. Documentação segue como memória
única, sem novo plano concorrente. Próximo passo recomendado: PC-01/02 e material de Q-39.
## 05/10/2026 — D-276 / V-276: revisão integral da classificação NFS-e (Bianchi & Rizzotto)

Solicitação: entender por que poucas notas eram classificadas e por que uma recebeu acumulador
indevido. Auditoria em produção mostrou 29.069 notas, 4.716 classificadas e 24.392 em revisão;
99,9% das notas foram normalizadas antes da chave de direção e guardavam como contraparte o
primeiro CNPJ do XML (a própria empresa em serviço prestado). As 49.199 observações do backup
são só por cliente/fornecedor, sem código de serviço e sem direção. Casos concretos: notas de
serviço prestado da empresa 57 classificadas como "COMPRA DE MERCADORIA A PRAZO".

Correções: direção e contraparte derivadas do XML imutável (`nfse_match_data`, com raiz do CNPJ
para filial); histórico do lado oposto não concorre; acumulador fora do catálogo ativo (ou do
cadastro manual) não é escolhido nem exportado; histórico unânime do fornecedor classifica e
conflito vai para revisão; código de serviço `cTribNac` comparado ao item LC 116; decisão humana
grava a chave completa (corrige `MultipleObjectsReturned`); XML exportado preserva bytes,
prefixos e declaração, inserindo só `infNFSe/valores/acum`; reclassificação pagina por pk
(PgBouncer sem cursor de servidor) e carrega uma empresa por vez, cabendo em 512 MB sem custo
adicional; agente e extrator passam a enviar a direção das observações (migração 0069).

Fontes: documentação Domínio "Como configurar importação NFS-e Padrão Nacional" (acumuladores
separados em Serviços e Entradas, por item de serviço e cliente/fornecedor) —
https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=10162 ; formato
`cTribNac` de seis dígitos (item, subitem, desdobro) — https://buscadorncm.com.br/nfse/ctribnac .

Publicado como releases Fly 47 e 48. Prévia em produção: 29.076 notas, 24.566 classificáveis,
19.909 artefatos novos, 20 trocas (empresa 57), nenhuma decisão humana alterada. Pendência: as
observações do backup continuam sem direção até nova extração do `.dom` (chave e usuário externo).
As três notas nº 453 do CICA estavam sem acumulador e trazem município IBGE 4305108; o "4012"
exibido pelo Domínio não vem do XML do CICA.

Aplicação em produção (run `c0390284`): 29.076 notas lidas, 19.909 artefatos novos, 19.910
revisões resolvidas pelo backup, 1.556 sugestões atualizadas, 23 revisões novas, nenhuma decisão
humana alterada. Estado final: 24.610 de 29.079 notas com acumulador e 4.510 revisões abertas
(antes: 4.716 e 24.392). Validação só leitura em 400 notas sorteadas: zero acumulador fora do
catálogo ativo, zero incoerência nome × direção, XML derivado com um único `acum` em
`infNFSe/valores` e idêntico ao original fora dele. Empresa 57 conferida (notas 864, 866, 870,
874 em "PRESTAÇÃO DE SERVIÇO A PRAZO OFICINA"). Health 200, sem erro nos logs, VMs inalteradas.
Regressão local: 1.131 testes; duas falhas preexistentes no trabalho não versionado (texto
"Código de serviço" no detalhe da revisão e download por auditor).

Releases 49–50: `acum` inserido logo após `infNFSe/valores/vLiq`; pacote separado em
`NFS-e/Emitidas|Tomadas|Tipo-a-confirmar/<código>-/<competência>/` e manifesto com movimento e
importador Domínio (Serviços/Entradas). Teste externo de importação da nota 453 (ADRIANO →
GGBPLAST) confirmou leitura sem erro; a nota é saída da empresa 109 (ADRIANO) e o CICA aplica o
acumulador 1, usado 60 vezes para esse cliente no histórico — o teste a importara como entrada.
Pacote real gerado em produção dentro de transação desfeita: pasta `Emitidas/109-`, manifesto
"Serviços", XML idêntico ao original fora do `acum`.

Release 51: filtros e contadores Entradas/Saídas não funcionavam porque liam
`normalized_data.direction`, ausente em 99,9% das notas (normalização antiga e imutável). Criado
`NfseDocumentSide` (migração 0070) com lado, contraparte e nome derivados do XML; a captura grava
o lado e `backfill_nfse_sides` preencheu as 29.088 notas da Bianchi & Rizzotto em produção.
Filtros, contadores, relatório de retenções e nome da contraparte leem o lado gravado. Resultado
em produção: 21.139 saídas, 7.450 entradas, 499 a confirmar; nota 453 como saída com tomador
GGBPLAST. Regressão local: 1.134 testes, mesmas duas falhas preexistentes.


## 22/09/2026 — Etapa 14 aberta e fase 1 do módulo Rentabilidade (V-281)

- O Lucrums (`Mewstacks/ProjetoARD`) deixa de ser sistema vizinho e entra como oitavo módulo, código `profitability`. Os dois repositórios foram sincronizados localmente e o corte de origem é `d9d4ebb`; o branch de instalador do lado do Lucrums já estava mergeado em `main`.
- A verificação que sustenta o resto: os dois backends são forks do mesmo boilerplate, com Django, Python, Celery e cryptography nas mesmas versões e com `OrganizationScopedModel`, `EncryptedTextField` e `blind_index` equivalentes. Logo a base do Lucrums é descartada e move-se só o produto. D-281 a D-285 registram isso e as quatro decisões de arquitetura; Q-41 a Q-45 ficam abertas.
- Fase 1 entregue: `contracts/` na raiz com os treze SHA-256 do manifesto conferidos, motor de cálculo e normalização portados sem alterar uma conta, onze modelos de domínio e métrica, casador de pessoas e `recompute_competencia` com custo, agrupamento por raiz de CNPJ e deduplicação entre ERPs.
- Por D-282 a carteira continua sendo `hub.ClientCompany` e a `Empresa` do Lucrums não veio: uma segunda entidade faria as telas de rentabilidade contornarem o filtro de `CompanyAccessGrant`, que é regressão de controle de acesso e não duplicação.
- 65 testes do módulo, 89% de cobertura no app, 863 na suíte inteira sem regressão. Ruff, mypy, `manage.py check` e `makemigrations --check` limpos.
- Nada de tela, ingestão ou conector ainda. A margem depende de Q-41, que segue aberta: o levantamento de origem não achou fonte de honorários em nenhum dos dois ERPs, então com dado real o módulo apura custo e horas, não rentabilidade.

## 22/09/2026 — Etapa 14, fase 3: ingestão do ERP para Rentabilidade (V-282)

- O catálogo de consultas fixado por SHA-256 veio do Lucrums e é o que o conector da CICA não tinha: contrato divergente não é despachado nem aplicado, e o hash da consulta fica gravado na execução para uma auditoria poder dizer qual SQL gerou um número.
- Por D-287 a cifra de envelope da origem não veio. O agente já se autentica por mTLS com assinatura do corpo e a CICA já cifra em repouso; um segundo sistema de chaves cobriria trecho já coberto. A página fica cifrada em repouso pelo campo da CICA, com soma conferida antes de aplicar.
- A ponte de D-282 virou comportamento: a linha do ERP acha a empresa que a carteira já tem antes de cadastrar outra, inclusive a gêmea do outro ERP pelo documento. Só o Domínio escreve `dominio_code`, e escritório que exige esse código recusa empresa só do Siescon em vez de furar a própria regra.
- Dois defeitos próprios corrigidos com teste: o perfil de ERP era um-para-um, então duas gêmeas não cabiam na mesma empresa; e o `distinct` das métricas não valia por causa da ordenação padrão do modelo.
- A autenticação do agente não foi reimplementada — as três funções do `agent_v2` ganharam nome público e são importadas, com teste provando que agente revogado também é recusado aqui.
- `PROFITABILITY_SYNC_ENABLED` nasce desligada: catálogo vazio e nenhuma execução aberta. Suíte: 916 aprovados, 3 ignorados; 86% de cobertura no app.
- Nada de tela ainda. Nenhum agente real, ODBC, ERP ou rede foi tocado.

## 22/09/2026 — Etapa 14: módulo Rentabilidade declarado e visível (V-283)

- Os quatro pontos de declaração estão feitos — código, migração, catálogo e o grupo "Gestão" na navegação —, mais o azulejo do painel com os clientes de margem negativa ou em atenção. A visão geral mostra totais da competência e a carteira da menor margem para a maior.
- A tela lê a carteira filtrada por `CompanyAccessGrant`, não a do escritório: é o fecho de D-282 do lado da interface, com teste provando que a margem por cliente não escapa do filtro nem atravessa inquilinos.
- Falta de dado não vira margem: cliente sem hora aparece como "Sem horas no mês" e as situações de ausência usam borda tracejada em vez da cor das faixas. Q-42 continua necessária para o limiar de cobertura da carteira inteira.
- Por D-288 o módulo fica fora dos módulos padrão do cadastro enquanto Q-41 e Q-43 estiverem abertas: ligá-lo no teste gratuito daria a todo escritório novo uma tela sem como responder o que promete.
- Nenhuma dependência de front foi introduzida — sem build, Tailwind, HTMX, CDN ou script inline. Suíte: 928 aprovados, 3 ignorados.

## 22/09/2026 — Etapa 14, fase 2: telas do módulo Rentabilidade (V-284)

- Colaboradores com os vínculos do ERP, ficha da pessoa com a composição do custo anual, horas, análises por recorte, configuração do cálculo e a seção de rentabilidade dentro da ficha de empresa que o hub já tinha. A lista de clientes e a tela de conectores não foram portadas: a CICA já as tem.
- A ficha do colaborador exibe os mesmos valores do vetor do contrato — R$ 64.690,00 de custo anual, R$ 37,09 por hora —, agora conferidos pela interface e não só pelo serviço.
- Por D-286 o gráfico é SVG desenhado por script próprio servido de `static/`, sem biblioteca externa, build, CDN ou script inline. A mesma série sai como tabela ao lado, que é o que leitor de tela percorre, e por isso o SVG é `aria-hidden`.
- Falta de dado não vira número em nenhuma tela: sem horas, custo, resultado, margem e honorário sugerido saem como travessão com a explicação ao lado; sem salário vigente o custo do colaborador também é travessão, e não zero.
- Gravar um parâmetro de custo reprojeta todas as competências na hora, senão esta tela e a ficha do cliente passariam a se contradizer até a importação seguinte.
- D-288 foi ampliada: o módulo ficou fora também da demonstração, não só do cadastro, porque uma demonstração que o abre já o está anunciando. A lista passou a viver em um lugar só.
- Suíte: 955 aprovados, 3 ignorados. Inspeção visual em navegador, responsividade e leitor de tela seguem pendentes e pertencem à etapa 11.

## 22/09/2026 — Etapa 14, fase 4: conector Windows unificado (V-285)

- Antes de qualquer porte, um achado: o agente Windows **não compilava**. `AgentClient` passava um `Uri` para um parâmetro `string` desde `0ac1038`, e nenhum fluxo de integração contínua construía esse projeto. Corrigido, e os quatro projetos do agente entraram no CI — que é o que teria apanhado isso.
- O catálogo de consultas fixado por SHA-256 veio do conector do Lucrums e é o que a CICA não tinha: o SQL vivia solto no código-fonte. Agora a nuvem manda o código e o hash, o SQL sai do catálogo incorporado, e divergência derruba o serviço na subida em vez de falhar calado de madrugada.
- Por D-289 tudo permanece em .NET 8; por D-80 o pacote continua único, com o ERP vindo da configuração em vez de compilado no binário.
- A ponte ODBC de 32 bits entrou, autorizada por D-290: o Pervasive do Siescon não tem driver de 64 bits. Fala por stdin/stdout, sem rede, e a credencial nunca vai pela linha de comando. A conversão de valores subiu para a biblioteca de contratos, porque na origem havia uma cópia de cada lado da ponte.
- Q-33, Q-44 e Q-45 foram resolvidas por D-289 e D-290, e a etapa 04 deixou de estar bloqueada por falta de contrato técnico.
- 17 testes do agente, 955 na suíte Python. Nada foi executado contra Windows, ODBC ou ERP real.

## 22/09/2026 — Etapa 14, fase 5: documentação e material Siescon

- O material Siescon do Lucrums entrou em `docs/siescon/`, porque D-290 o tornou a base técnica do adaptador. O limite viaja junto e está no índice da pasta: o layout foi inferido, não documentado pelo fornecedor.
- O README dos contratos contradizia o próprio manifesto — dizia que três contratos Siescon nasciam não validados, quando três dos quatro estão validados — e descrevia o ERP compilado no binário, que é do projeto de origem e não vale aqui por D-80. Os dois trechos foram corrigidos.
- O README do agente ganhou as seções de contratos, ponte de 32 bits e atualização.
- D-291 registra que o atualizador automático do conector de origem não é absorvido: V-022 diz que o agente da CICA não baixa nem instala MSI sozinho, e reverter isso num porte seria decidir pelo responsável.
- Não foram copiados do projeto de origem: a SPA React, os apps de base do backend (conta, organização, auditoria, privacidade, comuns), o segredo local, o banco de desenvolvimento, o ambiente virtual de PDF e a pasta `tmp/pdfs`.

## 22/09/2026 — Etapa 14, continuidade da fase 2: ficha analítica do cliente (V-286)

- A carteira e a ficha transversal da empresa agora levam a uma análise própria do módulo, sem criar outra entidade de empresa: evolução, conciliação diária de horas automáticas × F9, atividades, equipe, unidades do grupo, referências e histórico ficam na mesma rota por competência.
- A ficha preserva a semântica dos dados ausentes: sem horas não há custo, margem nem honorário sugerido; custo parcial continua identificado. O gráfico próprio de D-286 foi reutilizado e a série também sai como tabela auditável.
- `CompanyAccessGrant` passou a recortar não só a empresa aberta, mas também horas, atividades, unidades e médias de comparação. O custo individual por pessoa continua reservado a dono e administrador.
- O plano da etapa foi consolidado em sete fases, do congelamento da origem à liberação, marcando o que já está concluído, o que depende das etapas 11 e 12 e o que Q-41 a Q-43 ainda bloqueiam. A documentação deixou de chamar o autoatualizador de pendência, em conformidade com D-291.
- Provas locais: 37 testes de tela do módulo; suíte integral com 967 aprovados, 3 ignorados e 11 subtestes aprovados; `ruff`, `mypy`, checks do Django, ausência de migração pendente e `git diff --check` limpos. Não houve navegador, Windows, ODBC, ERP, rede externa, cobrança ou dado real.

## 22/09/2026 — Etapa 14, continuidade da fase 4: configurador e MSI único (V-287)

- A revisão encontrou uma integração pela metade: a ponte Pervasive x86 já entrava no diretório do serviço, mas o configurador só conseguia gravar Domínio. Ele agora seleciona Domínio Web, Domínio Local ou Siescon, filtra a arquitetura correta do registro e testa Siescon pela ponte sem credencial em argumento de processo.
- Domínio e Siescon passaram a compartilhar um contrato de perfil usado pelo configurador e pelo serviço. A configuração protegida grava `SourceSystem`; instalações antigas sem o campo continuam Domínio.
- O WiX continua sendo um único produto e ganhou descrição neutra, reparo de mesma versão, atalho no menu Iniciar e supressão da abertura do configurador em instalação silenciosa. O diagnóstico recusa pacote sem a ponte x86.
- `build.ps1` agora limpa somente suas saídas próprias, verifica todos os executáveis e falha diante de retorno não zero. O CI recebeu um job Windows que gera o MSI e reconcilia seu SHA-256 com `release.json`; D-291 foi preservada e nenhum autoatualizador entrou.
- Serviço, configurador e ponte compilaram sem avisos; 20 testes .NET passaram; WiX/XML e workflow YAML passaram em validação estática. A suíte Python manteve 967 aprovados, 3 ignorados e 11 subtestes. O MSI não foi gerado localmente porque WiX não suporta macOS; a primeira execução do job Windows, instalação, assinatura e ERP real seguem pendentes.

## 28/09/2026 — Etapa 14 revalidada após pull; herança visual corrigida (V-288)

- `git pull --ff-only` confirmou CICA `main` em `d501fbe` e ProjetoARD `main` em `d9d4ebb`, sem novos commits remotos. O trabalho da etapa 14 permanece na worktree local separada, 20 commits além da `main`, com alterações não commitadas preservadas.
- Contrato de cálculo idêntico ao ProjetoARD. Lint, MyPy, Django, migrações, compilação dos três projetos .NET e 20 testes .NET passaram. A suíte Python aprovou 967 testes, 3 ignorados e 11 subtestes, mas a cobertura global ficou em 80,11%, abaixo do piso documental de 85%; o módulo Rentabilidade isolado ficou em 87%.
- A inspeção em navegador com SQLite e dados fictícios revelou que oito templates descartavam os estilos herdados do workspace. Corrigida a herança; visão geral e ficha analítica foram vistas em desktop e celular, sem overflow ou erro de console. Quatro telas adicionais abriram em ambos os tamanhos, também sem overflow. Os 169 testes específicos passaram após a correção. A formatação .NET dos dois arquivos apontados pelo verificador foi normalizada; o verificador voltou a passar.
- Não se marcou a etapa como concluída: o MSI exige execução do job Windows, o adaptador Siescon e as consultas não validadas precisam de base autorizada, Q-41 a Q-43 seguem abertas e a homologação real permanece na etapa 12. Nenhum código foi integrado à `main` ou enviado ao GitHub nesta entrega.

## 09/10/2026 — guia funcional para QA (V-293)

- `CICA-QA.md` criado na raiz com mapa do produto, perfis, funções, roteiros de teste e modelo de evidência.
- Fonte: plano vigente, decisões, validações, etapas e rotas; nenhuma regra ou homologação foi criada.
- README e checklist da etapa 00 atualizados. Links locais e diff conferidos em V-293.
- Próximo uso: QA escolhe release/ambiente e executa os casos pertinentes; estados externos continuam abertos.

## 10/10/2026 — revisão de fluxos e plano de finalização (D-295/V-294)

- Responsável confirmou a validação externa NFS-e como concluída; a informação foi aceita sem nova exigência de comprovante ou repetição.
- Inventariadas 366 rotas e 1.216 controles; mapeadas as 19 operações do catálogo Serpro. Inspeção estática apontou a revalidação de acesso no worker DTE e o escopo da chave de cache OAuth como investigações prioritárias.
- Suíte local: 1.376 aprovados, 6 ignorados, 4 erros ambientais de setup; os arquivos envolvidos passaram com `--basetemp` (6 testes). Sem chamada externa, execução botão a botão, inspeção renderizada ou deploy.
- Plano por família, controles, operação Serpro e gate de liberação registrado em `auditoria-fluxos-serpro-finalizacao-2026-10-10.md`; etapas 11/12 continuam abertas.

## 10/10/2026 — Proteções Serpro locais (D-296/D-297, V-295)

- Worker DTE agora revalida autorização atual por item antes da consulta e libera a reserva sem faturamento se o solicitante perdeu acesso. O teste de revogação confirmou que não há chamada ao cliente.
- Token OAuth foi isolado por identidade criptográfica de credencial/ambiente/contratante/certificado, sem segredo na chave de cache; teste cobriu duas identidades.
- 38 testes DTE/Integra, Ruff, MyPy e `git diff --check` passaram. Não houve chamada Serpro, consumo, deploy ou homologação externa.

## 10/10/2026 — Smoke Serpro com confirmação (D-298, V-296)

- `integra_smoke` virou prévia sem rede por padrão. Execução exige `--execute`; produção faturável exige confirmação adicional de custo.
- Testes de prévia, bloqueio e execução explícita passaram dentro da bateria Serpro/DTE de 41 testes. Nenhuma chamada externa foi feita.

## 10/10/2026 — regressão completa após proteções Serpro (V-297)

- 1.385 testes e 145 subtestes passaram em 184,02 s com temporário dentro do repositório.
- Seis testes foram ignorados por dependências declaradas de Playwright Python ou concorrência PostgreSQL; não foram tratados como aprovados.
- Próxima frente do goal: executar a matriz renderizada de rotas, controles, papéis e estados, com evidência por ação aplicável.

## 10/10/2026 — tentativa de QA renderizado (V-298)

- Aplicados ui-ux-pro-max e Web Interface Guidelines à revisão; Watermelon não retornou referência para dashboard/tabela.
- Navegador integrado indisponível e módulo Node Playwright ausente. Os scripts locais de QA sintético foram localizados, mas não executados.
- Verificação estática não encontrou os anti-padrões pesquisados. A matriz renderizada por botão, papel, estado e viewport continua pendente e não foi declarada validada.

## 02/11/2026 — Verificação e correções do conciliador CONTAD (D-302/D-303, V-302)

- PDF de quatro páginas extraído/renderizado/inspecionado; preservado fora do Git.
  Responsável confirmou Domínio local, agente no PC da cliente com acesso ainda
  a fornecer e inclusão de pagar/receber. Q-28/Q-46/Q-47 atualizadas.
- Implementadas proteções de identidade, conta, natureza, fonte independente,
  exclusividade e concorrência; migração aditiva 0076 e auditoria somente leitura.
  Consulta .NET de vínculo alinhada ao `EXISTS` já allowlisted. A UI não apresenta
  espelho bancário como lançamento do Razão.
- Regressão SQLite: 1.415 aprovados, 10 skips, 145 subtestes. Bateria PostgreSQL:
  125 aprovados, 1 skip OCR, 24 subtestes, incluindo três concorrências reais.
  Ensaio de 200 transações sintéticas íntegro em 0,974 s. Builds serviço/configurador/
  ponte e 23 testes .NET passaram. Ruff/check/migrações/diff passaram; quatro
  arquivos passam no MyPy, e views conserva dez erros anteriores comprovados em HEAD.
- Playwright Node isolado validou upload/erros/confirmar/auditor e seis combinações
  de viewport/tema, teclado/foco/movimento reduzido, sem overflow ou erros JS;
  capturas inspecionadas e browsers fechados. Corrigido o teste de migração NFS-e
  para restaurar o esquema atual ao fim do teste.
- [Relatório e próximo passo](verificacao-conciliador-contad-2026-11-02.md).
  Etapa 09 permanece aberta: Razão/títulos/DE-PARA IA, integração dos fluxos e
  piloto CONTAD ainda pendentes. Nenhum ERP real, instalação, custo ou deploy.

Complemento V-302: regressão integral em PostgreSQL descartável concluída com
**1.423 testes e 145 subtestes aprovados, 2 skips** (OCR e Playwright Python),
em 178,68 s. Todas as concorrências locais passaram. Instância PostgreSQL e
servidor de QA desta sessão encerrados ao fim; logs e capturas sintéticas
mantidos em `.tmp/auditoria-conciliador-2026-11-02/`, ignorado pelo Git.

## 02/11/2026 — Consolidação GitHub e pendências (D-304/V-303)

- Responsável autorizou enviar todas as alterações atuais ao GitHub. `main`
  estava alinhada com `origin/main` em `aad2f5a`; sem reset ou descarte.
- Preparados código/testes/migração e documentos de diagnóstico, contrato e
  verificação anteriores, além da [lista de conclusão](pendencias-conclusao-2026-11-02.md).
- Workflow de push executa CI; deploy exige dispatch separado, não acionado.
  Ruff global exigiu somente uma quebra de linha no docstring de um script,
  que não foi executado. Testes funcionais permanecem os comprovados em V-302.
- Envio confirmado: `main` avançou de `aad2f5a` para `1b978d4` com 27 arquivos
  de código, testes e documentação. SHA conferido diretamente no remoto,
  comparação local/remoto 0/0 e árvore limpa. Registro de confirmação em commit
  documental adicional; nenhum deploy ou integração real foi executado.

## 03/11/2026 — Continuidade CONTAD com Sicredi e Razão independente (D-305/V-304)

- Base `b499cd1`, árvore inicialmente limpa. Registradas antes da implementação
  as confirmações: títulos no Domínio; saída de relatório e arquivo de importação.
  Acesso ao PC ainda prometido. PDF/OFX tratados como dados locais; assinatura
  de e-mail não define regra contábil. Binários/identificadores fora do Git.
- PDF de seis páginas renderizado/inspecionado; 163 movimentos coincidem com
  OFX em data/valor/multiplicidade, saldos de 100 para 0 centavos. Não é Razão.
- Entrada de partidas completas `ledger-csv-v1`, vínculo persistido da fonte
  (0077), ponte das duas filas, confirmação/desfazimento/retry, auditoria de
  projeção e relatório privado implementados. Fonte escriturada não é reexportada.
  Sicredi preserva documento/página/região/saldo e valida sequência.
- Regressão integral PostgreSQL: **1.452 testes/151 subtestes aprovados, 2 skips,
  212,71 s**. Concorrência entre filas e importações concorrentes executadas.
  Ensaio com 200 lançamentos sintéticos completos, retry e nenhuma sobra no
  relatório; não é piloto/precisão/aceite real D-73.
- Ruff/check/migrações/diff aprovados; seis serviços passam MyPy. Views conserva
  os mesmos dez erros anteriores comprovados com HEAD. Playwright Node validou
  percurso, download privado, auditor com carteira, teclado/foco, claro/escuro,
  desktop/celular/paisagem sem overflow ou erros JS; capturas inspecionadas.
- [Contrato e operação](../conciliacao-razao-normalizado.md), checklists e matriz
  atualizados. Razão/títulos diretos, regras de parcelas/baixas, DE-PARA com IA,
  importação contábil, recuperação operacional, treinamento e aceite permanecem
  pendentes. Instalação depende do acesso prometido; não houve custo ou deploy.

Encerrados servidor de QA e PostgreSQL descartável. Links, Ruff global e diff
conferidos; logs MyPy atual/HEAD idênticos. Mudanças permanecem locais, sem
commit/push e sem arquivos da cliente no conjunto de alterações.

## 03/11/2026 — Pacote Windows do agente testado (D-306/V-305)

- Preservadas alterações D-305; branch isolada `codex/agent-windows-validation`,
  baseada em `b499cd1`, sem merge/deploy ou dados de cliente.
- CI anterior gerava MSI sem disponibilizá-lo. Criados teste de ciclo instalado
  e retenção de MSI/hash/manifesto/inventário/logs. Primeiro ensaio comprovou
  ACL herdada indevida; corrigida no MSI para SYSTEM/Administradores.
- Rodada final Windows Server 2022: 23 testes .NET e **25 verificações aprovadas**,
  incluindo ACL, configurador, ponte, diagnóstico, DPAPI, reparo, reinício e remoção.
  Ajuste de precisão de horário no roteiro manteve os critérios de frescura.
- Run 41664064414, SHA `57acd4f9738209842f4d3be546859c164adcba88`; pacote 1.0.0
  baixado e hash confrontado com manifesto/relatório. ZIP local de transferência
  com instruções em `agent-windows/artifacts/`, ignorado pelo Git.
- Repetidos localmente três builds sem avisos/erros, 23 testes .NET e 23 Python.
  Pacote sem assinatura Authenticode, pronto para ensaio controlado; acesso ao
  PC, driver/DSN, pareamento e ERP da cliente ainda pendentes. Não houve deploy.

Encerramento: branch remota confirmada em `158e4ae`, sem merge em main. Pacote
local novamente conferido, hashes dos 15 arquivos preexistentes preservados,
Ruff/diff/CRC aprovados e worktree isolada arquivada com confirmação. Binários
e evidência temporária continuam fora do Git.


## 03/11/2026 — Teste Windows 11 Desktop (D-307/V-306)

- Reutilizada branch isolada e artefato V-305, sem rebuild, merge ou alteração
  no produto. Workflow público `windows-11-arm`, hash fixado antes de executar.
- Run 41669715057 / commit 57427c7 aprovados: Windows 11 Enterprise cliente
  build 26200 ARM64, 25 verificações de instalação, serviço, GUI, ponte,
  diagnóstico, ACL/DPAPI, reparo, reinício e remoção. Mesmo MSI 1.0.0/SHA de V-305.
- Relatórios e logs baixados; cópia JSON em `agent-windows/artifacts/windows-11-arm/`.
  Evidência de Server 2022 preservada. Sem DSN, driver, pareamento ou ERP real.
- Responsável confirmou PC de teste via RDP e sessão pronta. Interface continuou
  recusando acesso com “Computer Use permissions are not granted”, mesmo após
  recarregar o runtime. Não houve inspeção/instalação no PC. Orientação oficial
  de permissões consultada; Windows 11 Intel/AMD continua pendente do acesso.
- 15 hashes de arquivos preexistentes preservados; sem dados da cliente,
  binários versionados, publicação, nova contratação ou custo presumido.


## 03/11/2026 — Agente testado e mantido no Windows 11 Pro x64 (D-307/V-307)

- Helper habilitado e permissões conferidas. PC por RDP: Windows 11 Pro,
  build 26200, ProductType=1, AMD64, sem agente/configuração anterior.
- Keyboard Mode Unicode autorizado temporariamente para corrigir os símbolos;
  pacote original baixado e hash fixado conferido no PC. Sem nova integração.
- Roteiro de PC preparado, com recusa de instalação preexistente e sem remover
  o produto ao terminar. Corrigida resolução de caminhos no Windows PowerShell
  antes da instalação; novo hash/parser conferidos e RunAs normal.
- 24 verificações aprovadas, instalação/reparo saída 0, serviço final Running,
  configuração sintética removida, agente em espera sem ERP. MSI inalterado.
- JSON/logs preservados em Downloads do PC; SHA do relatório registrado em
  V-307, resumo local em `agent-windows/artifacts/windows-11-x64/`.
- Não houve pareamento, SQL, dados da cliente, aceite CONTAD, deploy ou custo.

Encerramento V-307: Scancode/tela cheia restaurados; configurador deixado aberto
sem salvar/parear. Hashes locais MSI/roteiro e os 15 arquivos preexistentes
conferidos. Sem commit/push novo ou ampliação para integração real.

## 03/11/2026 — Teste do conciliador com o PC disponível (D-308/V-308)

- Pedido atual registrado antes da execução, mantendo D-74 e Q-28/Q-46/Q-47.
- No configurador instalado, selecionado Domínio Local; DSN de sistema e
  driver SQL Anywhere 16 encontrados. Botão de teste retornou ODBC 28000
  (usuário/senha recusados). Solicitada correção direta no RDP, sem senha no chat.
- Sem salvar/parear, enviar dados ou alterar DSN/segurança. Configurador
  conservado aberto e tela cheia restaurada; teclado permaneceu Scancode.
- Nova travessia local do endpoint bancário v2 até relatório/decisão das duas
  filas: 7 cenários novos aprovados; regressão PostgreSQL dirigida com 157 testes
  e 24 subtestes aprovados, um skip OCR, 30,32 s. São dados sintéticos, sem
  executar o serviço Windows contra o servidor. Não recontar os sete testes.
- Anexos Sicredi reconferidos localmente: 163 movimentos por arquivo, zero
  sobras de data/valor, sequência de saldos válida. Sem prova de Razão/conta.
- Evidências locais ignoradas pelo Git: XMLs `.tmp/agent-*results.xml` e
  `.tmp/agent-conciliador-2026-11-03/sicredi-check.json`. Sem publicação ou custo.
- Sincronização Windows real e piloto continuam pendentes; o erro de
  autenticação não equivale a conclusão ou a credenciais alteradas.
- PostgreSQL de QA encerrado; Ruff/diff-check finais limpos e 15 hashes
  preexistentes preservados. Resumo local em `.tmp/agent-conciliador-2026-11-03/summary.json`.

## 03/11/2026 — Conexão Domínio corrigida no Windows 11 (D-308/V-309)

- Esclarecida resposta: confirmação anterior foi no ODBC/Domínio. Configurador
  1.0.0 ainda retornava 28000. Diagnóstico .NET somente com DSN passou, sem
  imprimir registro ou credencial.
- Corrigida substituição de autenticação com opção explícita do DSN, compatível
  com configuração antiga, helper compartilhado e sem fallback. UI nativa
  conferida no Windows com mouse/teclado/estado dos campos.
- Branch isolada reutilizada: código 605436b, roteiro 50c0463. Builds locais
  sem avisos/erros e 28 testes; CI 41706460758 com 28 testes e 25 checks
  aprovados. Sem merge/deploy do site.
- MSI 1.0.1/hash conferidos no Mac e PC; atualização real aprovada, saída 0,
  serviço Running automático LocalSystem e sem configuração. Roteiro recusa
  configuração preexistente; sem bypass da política de execução.
- Configurador atualizado confirmou conexão Domínio. Sem salvar/parear.
  Scancode restaurado; resultado mantido aberto. ODBC LocalSystem pendente.
- Sondagem vazia HTTPS retornou 503 por CA não configurada. Sem código/CSR,
  dados financeiros ou alteração de produção. Fly CLI somente leitura não
  forneceu configuração utilizável (saída 1).
- Relatório/logs originais preservados no PC; hash e resumo transcrito local,
  MSI/CI em `agent-windows/artifacts/windows-1.0.1/`, fora do Git. V-309 separa
  relatório de atualização e sucesso visual posterior.
- Checklists 03/09/12 e registro de dúvidas atualizados; continuam pendentes
  autorização da configuração hospedada, destino/recorte, pareamento e piloto
  real. O bloqueio não equivale a conclusão.

Encerramento V-309: TRX local preservado; 15 hashes financeiros intactos,
MSI/roteiro conferidos e diff-check aprovado. Worktree arquivada com confirmação
depois de conservar código/evidência. Configurador aberto com sucesso visível,
sem configuração salva ou pareamento. Alteração de produção não executada.

## 04/11/2026 — Implementação do plano CONTAD, D-309/V-310

- Lidos plano, decisões, validações e etapas/dúvidas na ordem exigida. Registrado
  D-309 antes dos comportamentos dependentes; baseline preserva estado anterior.
- Implementados bloqueios de duplicidade nas duas cadeias e revisão/exportação
  sob trava de empresa. Auditoria histórica permanece somente leitura.
- Recorte persistido em cadastro/agente com migração aditiva 0031, protocolo
  compatível, filtros antes do envio e validação atômica da página no servidor.
  Ausência de recorte impede financeiro v2. Piloto não aciona outros módulos.
- Endurecidos CA/CSR/mTLS/gateway, com bootstrap separado e cabeçalhos públicos
  sobrescritos; preparado procedimento da etapa 12. Não criado segredo/CA real.
- Ajustados orientação de movimento conciliado, rótulo de candidatos e OCR no
  runtime Linux. Testes de interface feitos com dados e sessão sintéticos.
- Regressão PostgreSQL: 1.502 testes/151 subtestes aprovados, um skip opcional.
  .NET: 38 testes e builds sem avisos/erros; CI MSI 1.0.2: 25 verificações.
  Nginx/Django TLS real local, Redis/Celery e restauração sintética aprovados;
  V-310 registra os tempos e limites sem equipará-los a produção/Windows.
- Branch isolada `codex/agent-windows-validation`, commit fc7b378 e run
  41845516300 preservados. MSI/hash conferido no Mac; transferência ao PC
  não respondeu, nenhum instalador executado. PC conserva 1.0.1.0 e ausência de
  configuração. Não alterados DSN, firewall, credenciais ou ERP. Scancode
  restaurado; terminal de diagnóstico criado nesta rodada fechado.
- Pesquisa somente leitura autorizada pelo responsável escolheu candidato
  Fedrizzi de uma empresa/conta bruta/janeiro de 2026 com 115 itens. IDs só na
  evidência ignorada; falta confronto bancário/contábil, zero itens independentes
  homologados e nenhum envio. Não repetida pergunta pelos identificadores.
- Cadastro hospedado permanece 503 por CA; sessões CLI não acessam o app e
  responsável confirmou não dispor desse acesso. Não repetir solicitação nesta
  rodada. Nenhuma alteração hospedada, importação ERP ou execução de IA.
- Plano, decisões, validações, checklists 03/09/12, dúvidas Q existentes, matriz
  CONTAD, pendências e instalação atualizados. Worktree do agente arquivada;
  contêineres/rede/servidores temporários próprios encerrados após evidências.
  PC-19 continua aberto para fontes/regras, pareamento, importação conferida,
  recuperação real, treinamento e aceite. Bloqueio não constitui conclusão.

Complemento V-310: a revisão de entrada mTLS acrescentou recusa segura de
cabeçalho de gateway com caracteres não ASCII. A regressão final de cinco
módulos aprovou **80 testes PostgreSQL em 58,71 s**, sem skips, depois dessa
alteração; não se soma esse número aos testes únicos da suíte integral.
A persistência DPAPI recebeu arquivo temporário criptografado, flush e troca
atômica, mantendo o arquivo anterior em caso de falha; ciclos sem mudança de
recorte/destino não regravam configuração. Serviço/configurador compilaram com
zero avisos/erros. Mac: 37 testes .NET aprovados e um skip explicitamente Windows;
revalidação do pacote Windows preparada no commit `fc7b378`.

Fechamento do pacote V-310: run **41845516300** concluído com **38 testes .NET
sem skips e 25 checks MSI aprovados**; checksum final `e5bef0da853b740d3286087a863ad74922e2252ab6d969a2d8e2e333512158cc`
conferido contra o arquivo, manifesto e relatório CI. Artefato final em
`agent-windows/artifacts/windows-1.0.2/run-41845516300/`; candidato anterior
preservado por run. O CI registrou avisos não bloqueantes de runtime Node das
ações e ICE61 de atualização da mesma versão; os builds .NET tiveram zero
avisos/erros. Não houve execução do MSI no PC. Worktree arquivada, serviços de
QA próprios encerrados e alterações anteriores preservadas.

## 04/11/2026 — Dispensar CA privada do agente, D-310/V-311

- Registrada a decisão do responsável antes de mudar o contrato: piloto passa
  a HTTPS/HMAC explícito, mantendo recorte, segredo, revogação, DPAPI e TLS.
- Backend deixa de consultar CA no novo modo; configurador não cria CSR/PFX;
  serviço dispensa certificado/renovação. Legado certificado preservado, sem
  fallback silencioso. Configurador também usa gravação atômica/ACL antes da escrita.
- Regressão integral: 1.522 testes Python/151 subtestes aprovados, um skip.
  CI final 41854423194: 44 .NET e 26 checks Windows, incluindo LocalSystem sem PFX.
  Dez cenários HTTPS reais sintéticos sem CA de cliente aprovados; V-311 registra
  tentativas/correções, tempos, arquivos, hash e limites.
- MSI 1.0.3 preservado por run, checksum conferido. CI não inclui dados reais.
  Nenhum MSI executado no PC; sem deploy/conta Fly disponível, sem novo pedido
  de acesso. PC continua 1.0.1.0; nenhum dado transmitido, ERP alterado ou custo contratado.
- Plano/decisões/validações, etapas 03/09/12, Q-28, matriz, pendências e instalação
  atualizados. Exigência de CA/mTLS como gate superada; demais condições reais
  continuam. Worktree e serviços de QA próprios encerrados após preservar evidência.

## 05/11/2026 — Continuidade PC-19/CONTAD, D-311/V-312

- Solicitação anexada lida com plano/decisões/validações/etapas e dependências.
  Base main b499cd1, baseline privado de 7.199 arquivos. Nenhum reset, limpeza,
  pull, commit geral, push ou deploy; trabalho anterior preservado.
- Registrada D-311 antes das correções: snapshots exportados protegidos contra
  reaprovação/exportação nova e reexportação a partir de fatos mutáveis.
  Aplicação/reaplicação de regras usa trava comum e revalida decisão humana.
- Preparados contrato offline de títulos/parcelas/baixas e DE-PARA determinístico
  em rascunho com revisão/contas/conflitos/autorizações. Sem SQL novo, conta
  inventada, ativação automática ou IA/custo. Q-46/Q-47 continuam abertas.
- Regressão final PostgreSQL: 1.578 testes + 151 subtestes aprovados, um skip,
  430,32 s. Ruff global, MyPy três módulos, Django/migrações/whitespace passaram.
  Rodadas intermediárias não somadas ao total único. Sem QA Playwright novo.
- .NET Mac: 43 aprovados/um skip Windows; 43 arquivos do agente comparados ao
  commit 1bf8549 (somente documentação difere). MSI 1.0.3/hash reconferidos,
  sem reinstalação/CI Windows nesta rodada. Evidência Windows V-311 é histórica.
- ZIP local de 806 arquivos, SHA-256 em V-312/manifesto. Roteiro de configuração,
  migrações aditivas e retorno preparado. Não é imagem/release hospedada.
- PostgreSQL sintético restaurado em outro banco: 182 tabelas/15 sequências,
  dois arquivos, 200 movimentos/200 fontes independentes/dez alocações iguais;
  5,726 s. RPO, Neon/objetos/knowledge e rollback publicado não demonstrados.
- Aplicada skill PDF para leitura/inspeção dos anexos locais. Encontrado plano
  de contas de 14 páginas; 754 linhas candidatas extraídas em arquivo privado,
  sem importação/semântica presumida. Relatórios bancários não viraram Razão.
- Responsável confirmou que relatórios solicitados ainda não existem e RDP
  está logado. Cancelar menu nativo/elevar janela superou a leitura transitória
  desconectada. Domínio Contabilidade aberto; responsável fez login diretamente
  e autorizou atualização oficial. Falhou por executável ausente no caminho
  configurado; nenhuma instalação/conversão/consulta SQL nova. DSN e processos
  de outros trabalhos preservados. Não pedir novamente documentos inexistentes.
- Evidências reais em `.tmp/contad-delivery-2026-11-05/`, ignoradas/restritas.
  Plano, validações, etapas 03/09/12, dúvidas únicas, matriz e pendências
  atualizados. Publicação, transmissão, fonte contábil real, IA autorizada,
  Q-46/Q-47, recuperação operacional, treinamento e aceite continuam abertos.

Continuidade operacional: localizado ajuste assinado na rede; assinatura válida
Thomson Reuters e recusa por exigir versão completa 10.6A-10 sobre 10.6A-09.
Responsável confirmou backup concluído e recuperável. Baixado pacote completo
do repositório oficial; assinatura válida conferida. Assistente completou a
instalação base 10.6A-10 em `C:\Contabil`, somente componente Domínio Contábil,
sem novos termos, fechamento forçado, backup em nuvem ou LogMeIn. Ajuste 2 de
05/11 também completou. Aplicação reaberta até a tela de autenticação, com
senha vazia; login direto solicitado ao responsável. Scancode restaurado.
Sem consulta SQL nova, conversão de base observada ou relatórios obtidos.
Registros iniciais de falha acima são históricos; não pedir novamente pacote,
DSN ou confirmação de backup.

## 05/11/2026 — Continuidade D-312/V-313

- Nova solicitação para continuar a implementação; arquivos de continuidade
  relidos, main b499cd1 preservada, sem reset/pull/limpeza/commit/push/deploy.
- Login Domínio confirmado; versão 10.6A-10 -02. Conta contábil do candidato
  identificada na consulta de extrato e Razão limitado emitido. PDF observado
  no Windows (141 KB); cópia Mac não confirmada, nenhuma linha normalizada.
- Consultados fechamento e parâmetros sem gravar: candidato original com
  fechamento contábil 11/2023 e títulos desmarcados. Responsável autorizou
  procurar outro recorte somente leitura. Alternativa com menu de títulos,
  fechamento fiscal 09/2026 e contábil 11/2014; pesquisa não é homologação.
- A Pagar limitado à emissão/posição de setembro gerado; PDF conferido no
  Explorer (116 KB exibidos) e cabeçalho aberto no leitor, sem executar IA.
  Não apresenta conta/chave de baixa/data de pagamento nessa visão. Cinco
  consultas delimitadas de recebimentos/pagamentos/parciais sem dados,
  registradas privadamente com filtros. Não inferida ausência geral. Consultas
  fechadas sem gravar parâmetros/lançamentos; Scancode restaurado e sessão logada.
- D-312 registrada antes do núcleo offline de prévia de alocações e da CLI:
  seleções explícitas, escopo/capacidade dos dois lados, agrupamentos/parciais,
  componentes/estornos; diferenças de data e revisão obrigatória preservadas.
  Sem ORM, SQL novo, rede, IA, persistência, ativação no agente ou gate contábil.
- 85 testes focados aprovados, cobertura combinada 97,44%, Ruff global/MyPy e
  whitespace passaram; CLI executada com fontes sintéticas. Não somar repetições
  ou apresentar a regressão completa V-312 como atual para esses módulos.
- Nova candidata local de 809 arquivos, 2.022.148 bytes, SHA-256 em V-313;
  todos os hashes de ZIP/workspace iguais, CLI incluída. Pacote V-312 preservado.
- Evidências privadas ignoradas no diretório de 05/11; plano/validações/etapas,
  dúvidas, matriz, pendências e contrato atualizados. Publicação/homologação/
  liberação continuam pendentes dos gates PC-19.
- Conferência final: 809 hashes ZIP/workspace iguais, 7.199 arquivos iniciais
  presentes, base b499cd1 preservada e evidências privadas 0600; whitespace aprovado.

## 05/11/2026 — Publicação na main D-313/V-314

- Responsável autorizou expressamente “pode publicar na main”; D-313 registrada
  antes do commit/push. Destino público Mewstacks/CicaContabil, main, mesma base
  b499cd1. Sem divergência, force, reset, limpeza ou outras branches/worktrees.
- Inventário revisado de 84 arquivos, sem dados/relatórios/configuração real ou
  artefatos binários; nenhum padrão de segredo encontrado na verificação limitada.
- Ruff global/whitespace aprovados; 809 hashes de fonte iguais à candidata
  V-313, 40 arquivos não Markdown do agente iguais ao commit Windows 1bf8549.
  Não repetida regressão completa local nem testes Windows nesta rodada.
- Criado e enviado commit 4fede1e7f5b1bcfaec8b430a3b0f0d8c4d579b1d; push normal
  b499cd1→4fede1e confirmado por ls-remote. CI 42067809017 iniciado para esse SHA.
- CI 42067809017 terminou aprovado: SQLite 1.617 testes/151 subtestes e 18
  skips; PostgreSQL 1.633/151 e dois skips Playwright/OCR. .NET Linux 43
  aprovados/um skip Windows; build/manifesto MSI e três builds Docker aprovados.
  Sem novo teste de instalação Windows, deploy ou imagens publicadas.
- Confronto por git archive: 809 hashes do commit iguais à candidata V-313.
  Registros do envio/CI preparados em commit documental separado, sem alterar
  a implementação. Logs/resultados ignorados no diretório privado de publicação.
- Evidências ignoradas em `.tmp/contad-main-publication-2026-11-05/`.
  Código publicado no GitHub; aplicação hospedada, fontes reais, importação,
  PC/serviço, D-73, treinamento, homologação e liberação continuam pendentes.

## 05/11/2026 — Reconferência dos anexos CONTAD V-315

- Pergunta do responsável sobre a possibilidade de testar com os anexos já
  fornecidos. Leitura local no escopo existente D-305/D-311, base 8aeeff5.
- Parsers publicados confirmaram 163 movimentos em cada PDF/OFX, zero sobras
  por data/valor, FITIDs presentes/únicos, sequência de saldos e fechamento iguais.
- PDF de seis páginas renderizado/inspecionado; imagem é assinatura de e-mail.
  Nenhuma escrita em banco, ERP, transmissão, IA, interface ou alteração de código.
- Evidências/hash/renderizações privados em `.tmp/contad-files-review-2026-11-05/`,
  pasta 0700 e arquivos 0600. Teste real da entrada bancária é possível;
  integração/homologação completa continua dependente de fontes contábeis,
  regras revisadas e importação conferida. Não somar repetições ou duplicar
  a amostra pelos dois formatos. Atualizados plano/validação/checklist/matriz/Q.

## 05/11/2026 — Percurso bancário D-314/V-316

- Responsável autorizou prosseguir após V-315; decisão D-314 antes de criar
  banco/mídia isolados. Base 8aeeff5 e registros locais anteriores preservados.
- Importação HTTP real dos 163 eventos por formato em cenários separados,
  sem duplicar a amostra. Despacho suspenso/retomado em eager, reenvio idêntico/
  renomeado, sobreposição/conta errada, revisão obsoleta, ignorar/restaurar,
  reaplicação, retomada, relatórios e perfis: run-03 com 42/42 aprovadas.
- Corrigidas duas falhas de produto: ignorar humano reaberto pela reaplicação
  e aviso de proteção bloqueando relatório. Tentativas/fixtures intermediários
  preservados e descritos em V-316, sem somar repetições ao total final.
- PostgreSQL 17.11 descartável somente sintético: 134 testes/24 subtestes,
  zero skips, 46,71 s; Ruff global/MyPy dois módulos/whitespace aprovados.
- CUA/Playwright confirmou filtros/paginação, salvar fatos originais e download
  de CSV com 163 linhas/zero Razão, zero erros de console; captura privada.
  Limite de retorno ao filtro após salvar registrado, sem mudar interface.
- Candidata de 809 arquivos/hashes conferidos, SHA-256 em V-316. Dados reais,
  banco/mídia, relatórios e capturas ficam em `.tmp/contad-bank-pilot-2026-11-05/`.
  Aba/servidor/contêiner próprios encerrados. Nenhum ERP, IA, deploy ou aceite.
- Publicadas correções/testes/registros anônimos na main, commit 700b496,
  15 arquivos revisados; SHA remoto conferido. CI 42079806454 iniciado, resultado
  ainda separado da prova local. Dados/scripts/relatórios/captura privados fora
  do envio. Registro documental de confirmação acompanha commit separado.


## 05/11/2026 — Continuidade independente D-315/V-317

- Responsável pediu avançar no que não exige interferência; D-315 registrada
  antes da correção. PC-19/03/09/12 preservados, sem conexão nova à cliente.
- Dez redirecionamentos do detalhe agora usam helper existente para conservar
  origem da fila após ação; nenhuma regra contábil, permissão ou schema mudou.
- 93 testes/24 subtestes aprovados, zero skips, 31,80 s; Ruff global, Django
  check, migrações e whitespace aprovados. Nova regressão focada SQLite;
  PostgreSQL/Windows não repetidos para essa navegação.
- CUA/Playwright com 61 itens sintéticos em banco/mídia novos conferiu filtros,
  página 2, salvar, ignorar/restaurar e teclado, desktop/celular e claro/escuro;
  foco 3 px, sem overflow/console errors. Contas vazias; zero partidas/exportações.
- UI/UX Pro Max e Web Design Guidelines aplicados; Watermelon indisponível.
  Troca de tema perde painel do hash com query preservada; observado e não
  alterado. Tentativas/limites em browser-results.json e V-317.
- CI anterior 42079806454 aprovado para 700b496: SQLite 1.634/151 e 20 skips;
  PostgreSQL 1.652/151 e dois skips; agente/build Windows/três imagens aprovados.
  Não equivale a teste remoto da nova navegação ou implantação.
- Preparada candidata de 809 arquivos, 2.023.623 bytes, hashes ZIP/workspace
  iguais, SHA-256 em V-317. Evidências privadas ignoradas em
  `.tmp/contad-navigation-2026-11-05/`; dados reais V-316 preservados.
- Aba/servidor próprios encerrados, viewport restaurado. Publicação corretiva
  de fonte/testes/registros segue a autorização D-313; nenhum deploy, ERP,
  pareamento, transmissão, IA paga, treinamento ou aceite nesta execução.
- Publicação concluída: `ed01dd51293be441ef7011763799ae557608cd5f`, 12 arquivos, push normal
  e SHA remoto conferido. Confronto por git archive confirmou os 809 hashes
  de fonte iguais ao ZIP. CI 42082634894 em execução; agente Linux já aprovado.
  Resultado remoto novo ainda não é tratado como aprovado.
- RDP existente observado desconectado por outra conexão (0x5); sem reconectar
  ou interromper outro trabalho. AnyDesk CONTAD ainda não foi disponibilizado.
- Captura normal de viewport `retorno-fila-confirmado.png` salva/inspecionada;
  servidor/aba exclusivos de captura também encerrados.

## 05/11/2026 — Comparação técnica CICA × Pandolfo D-316/V-318

- Responsável pediu análise comparativa dos sistemas, incluindo Pandolfo
  local e GitHub. Registrado D-316 antes da entrega documental dependente.
- Lidos registros canônicos/etapa 00/dúvidas do CICA e inspecionados código,
  arquitetura, planos e evidências dos dois sistemas. Preservado o trabalho
  local: CICA inicialmente limpo; Pandolfo um commit adiante e `.review/`.
- Conector GitHub sem acesso ao repositório privado; CLI autenticada permitiu
  conferir main, árvore completa, blobs, arquivos, workflow, jobs e CI.
  O delta local Pandolfo é um comando de cadastro e um teste, sem alteração
  dos motores comparados; não houve pull/fetch ou escrita nesse projeto.
- Medido código próprio rastreado com recortes e exclusões documentados;
  Pandolfo Python 101.577/TSX+TS 28.404, CICA Python 68.224 e outras camadas
  separadas. Não inferir esforço, produtividade ou qualidade só pelas linhas.
- Na conferência final apareceram alterações concorrentes no leitor SPED/ECF
  do Pandolfo; preservadas sem intervenção. Métricas reconferidas nos blobs
  dos commits identificados para excluir esse estado parcial da comparação.
- CI CICA b4a0b56/ed01dd5 aprovado agora confirmado; Pandolfo 7dceb17 com
  instalação de navegador incompatível com runner, demais passos frontend
  até build aprovados e backend cancelado. Não reexecutar nem corrigir por
  inferência desta solicitação de análise.
- Entregue `comparacao-cica-pandolfo-2026-11-05.md`, atualizados plano,
  validações e checklist da etapa 00. Conferidos links locais, contagens,
  whitespace e ausência de alteração de código de aplicação. Sem deploy,
  produção, ERP, programa fiscal, IA, homologação ou mudança de aceite.
- Conferência final: contagens iguais nos commits fixados, nove links locais
  existentes e `git diff --check` aprovado. Evidência estática ignorada em
  `.tmp/cica-pandolfo-comparison-2026-11-05/static-checks.json`.

## 06/11/2026 — Banco legado Fly parado D-317/V-319

- Pedido inicial: mover `cica-contabil-db` de CICA para mewstack. Responsável
  depois autorizou cancelar ou somente parar se não estivesse mais em uso.
  D-317 registrado antes da ação; escolhida parada, preservando rollback.
- CLI Fly autenticada confirmou os dois destinos; aplicação/Valkey já na
  mewstack. Consulta de plugins não encontrou conector Fly aplicável; usada CLI
  disponível. Documentação oficial registra restrição de mover Fly Postgres.
- SSH às máquinas web/worker confirmou quatro URLs e dois aliases efetivos
  somente no Neon, sem exibir segredos. Sessões PostgreSQL em transação somente
  leitura e TCP mostraram apenas clientes da própria máquina do legado naquele
  instante, sem leitura de conteúdo contábil ou alegação sobre uso histórico.
- Máquina `7817961a377e68` encontrada ligada, parada às 10:02:42 BRT; código
  zero e estado `stopped` reconfirmado. Mesmo volume de 3 GB/retenção cinco dias
  preservado. Nenhum banco recriado, volume excluído ou transferência tentada;
  o app permanece em CICA pela alternativa autorizada mais recente.
- Site e readiness 200 antes/depois, nos domínios público e Fly; banco/cache
  `ok`, web/worker iniciados e worker reserva já parado preservado. urllib
  inicial sem resposta HTTP (URLError); curl com validação TLS confirmou saúde.
- Evidências privadas ignoradas em `.tmp/cica-db-move-2026-11-06/`; baseline
  das alterações locais anteriores preservada. Atualizados plano, D-317, V-319
  e checklist da etapa 12. Armazenamento/rootfs continuam sujeitos à cobrança;
  sem contratação, destruição, deploy, commit/push, restore ou homologação nova.

## 15/10/2026 — Origem da espécie na importação Domínio (D-318, V-320)

- Investigação pedida pelo proprietário a partir de telas do cliente. A rota real de importação é o
  Importador por conjunto de dados, não a tela de Configuração de Importação NFS-e Padrão Nacional.
- Leitura dos três conjuntos do cliente, mantidos fora do repositório: `codi_esp` em `efentradas` com
  `origem_coluna = F` e `valor_fixo = 1` nos três. A espécie é fixa no conjunto, não vem do XML.
- O caminho de importação observado corresponde à estrutura de pastas de `create_nfse_export`.
- Espécie correta na base atual: 39; valor por cliente, não embutido em nada da CICA.
- Nenhum arquivo foi alterado, nenhum conjunto gerado ou reimportado, nenhum código da CICA tocado e
  nenhuma importação homologada. Q-39 continua aberta quanto ao retorno verificável.

## 15/10/2026 — Conjuntos gerados com espécie 39 (D-318, V-320)

- Pedido explícito do proprietário: fixar a espécie 39 nas notas de serviço importadas.
- Gerados `TOMADOS SEM ITENS V6`, `TOMADOS COM ITENS V6` e `PRESTADOS V4` a partir dos vigentes, com
  `codi_esp` de 1 para 39 e `nome_conjunto` sufixado `ESP39`. Originais preservados.
- Conferência por reversão das edições e comparação byte a byte: idêntica ao original nos três.
- Não importados no Domínio, nenhuma nota reimportada, nada homologado. Q-39 segue aberta.

## 05/11/2026 — Carteira de backup: ativar, desativar e corte por fotografia (D-319, V-321)

- Pedido explícito do proprietário: escritório de origem backup não tem agente atualizando, então
  precisa dizer quem ainda atende; e o backup novo deve tirar quem saiu. Conflito resolvido por ele:
  o backup prevalece sobre a desativação manual.
- Nova página `app/configuracoes/carteira/`, vinculada na navegação de Configurações apenas quando
  a fonte é `dominio_web_backup` com capacidade `companies`, sem conector Domínio e sem controle
  central. Ativar e desativar por empresa, com auditoria `hub.company.activation_changed`.
- `complete_backup` passou a desativar as empresas da fonte que não vieram na fotografia, somente em
  lote completo e sem erro de linha. Desativa, não exclui.
- 14 testes novos; 35 de regressão dirigida aprovados. Verificação real no navegador em QA isolado
  encontrou e corrigiu dois defeitos que os testes não pegavam (quebra do rótulo do botão e `action`
  perdido pelo estado ocupado do botão).
- Sem migração, sem deploy, sem custo e sem tocar em produção. Nada homologado.

## 06/11/2026 — Merge do origin/main e renumeração dos registros locais

- A `main` local estava oito commits atrás do remoto; o trabalho de NFS-e/espécie e o da carteira de
  backup tinha sido escrito sobre essa base velha e recebeu IDs já ocupados no remoto.
- `origin/main` incorporado por merge. Conflito em quatro documentos, todos do tipo "ambos
  acrescentaram no fim": conteúdo remoto preservado e os blocos locais recolocados ao final.
  `views.py` e `urls.py` mesclaram sozinhos; a rota e a view novas continuam íntegras.
- Renumerados: espécie da NFS-e de D-300/V-300 para **D-318/V-320**; carteira de backup de
  D-301/V-301 para **D-319/V-321**. As referências cruzadas foram ajustadas nas etapas 03 e 07, nas
  dúvidas abertas, neste registro e nos comentários de `backup_bridge.py`, `views.py`,
  `operations.css` e do arquivo de testes.
- 200 testes aprovados e 26 subtestes nos dois lados do merge (carteira de backup, cadastro,
  conciliação, agente), com quatro skips já documentados do ambiente. `manage.py check`,
  `makemigrations --check` e Ruff limpos.
- Observação não resolvida, anterior a esta sessão e também presente no remoto: `D-192` e `V-204`
  aparecem duas vezes cada. Não foram tocados.
- Nada foi enviado ao remoto.

## 06/11/2026 — D-320: prévia CONTAD, instalação guiada e preflight

- Plano aprovado colocado em execução para PC-19/03/09/12: arquivo privado de
  conferência dentro do CICA, explicitamente não homologado, sem importar no ERP.
- Main origin/d338abc incorporada por fast-forward com cópia/stash preservados;
  três conflitos de apêndices resolvidos. Por escolha humana, IDs locais mantidos
  e assuntos remotos renumerados por origem para D-318/D-319 e V-320/V-321.
  Registros históricos acima conservam a perspectiva da execução que os escreveu.
- Criados módulo/modelo/migração hub.0078, formulário, rotas e tela própria da
  prévia; snapshot/arquivo imutáveis, dedupe, carteira, aprovação, integridade e
  atualidade protegidos. Gate de exportação false e lista de UUIDs vazia.
- 40 testes da prévia mais dois de linguagem aprovados em PostgreSQL sintético.
  Regressão final 1.715/163 aprovada após a correção de auditoria, um skip
  opcional, 291,22 s. Atalho Conciliação → Prévia também conferido no navegador. Ruff/check/makemigrations/MyPy do módulo
  novo aprovados; limite anterior forms.py:523 mantido, sem alegar tipagem global.
- PostgreSQL 18.6 descartável: migrações e 42 testes focados aprovados, 21,62 s;
  imagem oficial fixada. Sem dado real ou restauração Neon/Tigris.
- CUA/Playwright sintético cobriu desktop/celular, claro/escuro, envio/repetição,
  período inválido, foco/Tab/Enter e download real íntegro; console sem erros.
  Corrigidos texto sob título e histórico móvel; sem redesenho da interface.
- AnyDesk não acessível pela ferramenta mesmo após nova instância e reinício;
  responsável escolheu executar testes. Diagnóstico humano identificou SQL
  Anywhere 17 no DSN x86 original, nenhum DSN de sistema x64 ou agente inicial.
  Transferiu MSI/pasta, conferiu SHA256, instalou e informou 1.0.3, Running /
  Automatic e awaiting_configuration. ACL preservada; sem ODBC/pareamento/envio.
- Credencial somente leitura indisponível: configuração aguarda técnico Domínio.
  Sem senha no chat, extração do registro, SQL novo, importação ERP ou IA paga.
- Fly autenticado confirmou release 71, aliases Neon, hub.0075/intelligence.0030
  e gates; metadados privados. Banco PostgreSQL 18.6, storage Tigris; recuperação
  ainda não confirmada. Não houve deploy/migração remota ou dump local.
- CONTAD confirmado como escritório próprio e provisionado em activation_pending,
  UUID ae13d06f-6461-43a8-a9cc-3e0e0eafde50, auditoria e zero membros. Futuro login
  indicado pelo responsável mantido fora do Git; nenhum convite/senha criados.
- Candidata de 816 arquivos reaberta/hash conferido, manifesto atualiza migrações
  de retorno. Pacote anterior preservado; checks/limites detalhados em V-322.
  Publicação fonte/CI será registrada separadamente se concluída.

Continuidade da publicação D-320: fonte enviada à main em f86ae4d, SHA remoto
e 816 hashes conferidos. CI 42231907397 aprovado nos três jobs; contagens/skips
em V-322. Preservados fora do commit os documentos locais anteriores. Acesso
Neon resolvido pelo seletor da organização compartilhada; janela atual de seis
horas, sem snapshots/agenda. Backup pontual de bancos/53 objetos e ensaio isolado
com retenção de sete dias aprovados até US$ 1,00; execução em andamento, sem
liberar o gate de deploy antes do resultado.

Continuidade D-320, recuperação antes do deploy: custo pontual até US$ 1,00
aprovado; snapshot snap-hidden-tree-b6xt5ssj e 53 cópias Tigris privadas
pareadas, manifesto SHA-256 9cb388132280969bf4e43ef03cd8c60a82684f3a8782b1df613c5577d9453443.
Restore isolado dos dois aliases PostgreSQL 18.6: esquemas/migrações e todas
as contagens iguais; hashes de sete tabelas críticas do default e quatro do
knowledge iguais. Todos os 53 arquivos referenciados restaurados em temporário
no Fly e hashes iguais; limpeza concluída. Expiração em sete dias, compute
idle, chave CICA temporária revogada/401 e tokens locais removidos. Produção
preservada. Gate pontual cumprido; não conclui recuperação recorrente/D-73.
Deploy com build local iniciado a partir do ZIP exato, após CI aprovado;
primeira tentativa sem acesso ao socket Docker abortou antes do build, sem
mudar aplicação; retentativa usa socket Colima já existente, sem builder pago.

Entrega operacional D-320: deploy/release Fly 72 concluído, fonte f86ae4d/
CI 42231907397 aprovado, imagem contad-f86ae4d-20261106. Migrações dos dois
aliases hub.0078/intelligence.0031, endpoint original. Em web e worker, todos
os 645 arquivos do runtime iguais à candidata. HTTP health nos dois domínios
200/banco/cache ok, worker ready, check Fly passing, agente inválido 401 e
prévia/download anônimos redirecionados ao login. Somente UUID CONTAD na lista
de prévia, exportação false. Reserva parada e 512 MB preservados. CONTAD sem
membros/activation_pending; agente Windows 1.0.3 ainda em espera, sem ODBC,
pareamento, envio ou importação. Faltam técnico/credencial somente leitura,
DSN x64/recorte, acesso/ativação e gates Q-28/Q-46/Q-47/D-73/treinamento/aceite.
Registros documentais não substituem esses resultados pendentes.

Continuidade D-320 em 06/11/2026: responsável informou disponibilidade da
credencial EXTERNO; registro/checklist atualizados para não repetir o pedido.
Preparada próxima instrução guiada: abrir ODBC x64/driver SQL Anywhere 17.
Nenhum segredo recebido, DSN modificado, conexão testada ou pareamento executado
nesta mensagem; faltam os resultados próprios, recorte e ativação já registrados.

D-320, continuidade guiada: operador abriu a tela SQL Anywhere 17. Orientado
nome novo CICA_CONTAD e consulta somente leitura do parâmetro Server name na
conexão x86, sem gravar alterações nela. DSN/teste ODBC continuam pendentes.

D-320: Server name srvContabil confirmado pelo operador; preparado teste do
novo DSN CICA_CONTAD com EXTERNO digitado localmente, sem gravar antes do
resultado. Host/porta/banco não inferidos, conexão original preservada.

D-320: operador informou Test Connection successful no novo CICA_CONTAD x64/
SQL Anywhere 17, servidor srvContabil e EXTERNO local. Sucesso interativo
informado, sem prova do configurador/LocalSystem ou permissões. Preparado
próximo passo: novo DSN salvo sem senha e teste explícito no configurador;
sem Conectar à CICA/pareamento/salvamento de configuração do serviço nesta fase.

D-320: captura confirma CICA_CONTAD no configurador x64. Operador clicou
Testar e não percebeu retorno; orientada leitura do status abaixo dos botões,
confirmado no código instalado. Sem prova de sucesso/falha do configurador,
sem novo pareamento ou envio. Serviço LocalSystem ainda não validado.

D-320: operador informou conexão confirmada no configurador CICA instalado,
depois da orientação de autenticação EXTERNO explícita. Registrado sucesso
local informado, sem prova de serviço LocalSystem/pareamento/envio. Próximo
passo Q-28: obter empresa/código, conta e competência do piloto; consultar
somente o estado do CONTAD no backend antes de preparar manifesto restrito.

Q-28/D-320: responsável confirmou SURIA (nome inicial URIA), competência 09/2026,
com fontes bancárias em Downloads. PDF/OFX Sicredi conferidos por cabeçalho e
hash, mesmos do piloto V-316 e período 09/2026; originais preservados. OFX
usa conta com identificador longo, mesmo sufixo do PDF; relação requer conferência.
Preparação privada gerada, sem usar plano de contas de outra empresa ou emitir
código genérico. Preflight READ ONLY do CONTAD ainda sem empresas/contas/membros/
contratos/agentes. Operador não sabe código Domínio; próximo passo é consulta
Controle > Empresas, sem alteração do ERP. Sem upload financeiro/pareamento.

Q-28/D-320: operador informou código Domínio 212 para SURIA/09-2026.
Decisão, preparação privada, dúvidas e checklists atualizados. Removida somente
a pendência do código da empresa; conta/referência, relação bancária, IDs
internos, acesso/ativação e prova do serviço continuam pendentes. Preparada
orientação de consulta da conta existente em Lançamentos de Extrato Bancário,
sem incluir/gravar/importar. Nenhuma alteração remota, transmissão ou novo teste.

Q-28/D-320: captura de Escrita Fiscal seguida de captura de Lançamentos de
Extrato Bancário aberta pelo operador. Campo da conta vazio e mês 11/2026;
não classificado como ausência de movimentos do piloto. Orientação preparada:
SURIA/212, consulta de contas existentes por F2 e filtro 09/2026; sem cadastrar,
gravar ou importar. Conta/referência/IDs seguem pendentes; atalho conferido em
fonte oficial Domínio (6705). Nenhuma mudança remota, pareamento ou envio.

Q-28/D-320: recebida captura com BANCO SICREDI/09-2026, origem Importação e
linhas visíveis conciliadas. Ampliado localmente o campo da conta para inspeção,
sem leitura segura do número destacado; preparada solicitação de transcrição
somente do código. Observação adicionada à preparação privada, preservando
pendências de referência/IDs/relação bancária e acesso. Nenhuma alteração ERP,
consulta SQL, pareamento ou transmissão; não houve novo teste funcional.

Q-28/D-320: operador transcreveu conta contábil 8 — BANCO SICREDI, SURIA/212,
09/2026. Atualizados decisão, preparação privada, plano, checklists e dúvidas;
mantidas pendências de vínculo da conta bancária, IDs e acesso/ativação.
Preparada consulta local do Razão somente dessa conta em 01–30/09/2026,
conforme soluções oficiais 1817/3132, sem consolidar outras empresas.
Razão ainda não recebido, nenhum SQL novo, alteração ERP, pareamento ou envio.

Q-28/D-320: Razão.pdf localizado em Downloads, quatro páginas da SURIA/conta 8/
09-2026, hash af1ca6b11f558765531bb8009538ce585bbe781629732b281d355427273889d9.
Preservado original; inspecionadas quatro renderizações, 163 linhas extraídas
por coordenadas, números distintos, datas, saldos sucessivos e totais conferidos.
Fontes bancárias com hashes iguais a V-316; normalização histórica reutilizada.
Multiconjuntos de data/valor iguais (163), duas chaves repetidas; não confirmadas
alocações, partidas completas, homologação ou 200 eventos independentes.
Detectada divergência entre saldos da captura de extrato Domínio e os PDFs;
solicitada conferência da empresa ativa/origem e vínculo da conta, sem alterar
saldos. Atualizados decisão, plano, checklists, dúvidas e preparação privada.
Derivados financeiros ignorados/restritos; nenhum dado financeiro enviado,
SQL novo, alteração ERP/remota, IA paga, configuração, pareamento ou teste do agente.

Q-28/D-320: operador confirmou a janela de extrato na SURIA/212 e não sabe
confirmar o vínculo bancário da conta contábil 8. Registradas respostas sem
repetir perguntas; divergência de saldos permanece sem causa, sem alteração.
Pesquisadas soluções oficiais Domínio 1878/238 e APIs Microsoft GetSchema/
ConnectionTimeout. Preparado roteiro restrito CICA-Consulta-Recorte-SURIA.ps1,
dois SELECTs parametrizados/cabeçalhos e contagens, schema exato e máximo
20 candidatos, senha EXTERNO digitada apenas no PC; sem históricos/valores/envio.
Recebida autorização específica para execução manual guiada dessa sonda.
Revisão estática passou; não há PowerShell no Mac, consulta ou resultado do PC.
Hash final 054d736be382097ad6c76d15eb240d7aeff84895c7e097603c12e632c1f4ed4a.
Atualizados registros/preparação privada e preparada transferência/comando com
conferência de hash. Pareamento, transmissão, vínculo/IDs e demais gates pendentes.

Q-28/D-320: tentativa humana da sonda parou no Get-FileHash, roteiro não
encontrado no caminho esperado em Downloads/Windows; não executou ODBC.
Reconferido arquivo original do Mac, 7.093 bytes/hash final idêntico. Preparada
localização restrita pelo nome nas subpastas de Downloads, com execução somente
de cópia com hash aprovado; se não localizada, transferir do Mac. Nenhuma
alteração de roteiro, conexão, credencial, ERP ou backend; resultado da sonda pendente.

Q-28/D-320: operador retornou resultado posterior de sucesso da sonda autorizada:
um cabeçalho de empresa 212/conta contábil 8/09-2026 com 163 itens. ID e JSON
guardados na evidência privada; revisão técnica do candidato consistente com
os PDFs/recorte. Tentativa de caminho inexistente superada. scope_reviewed=false
preservado, sem promover candidato a manifesto aprovado. Vínculo bancário,
origem da diferença de saldos, acesso/ativação e LocalSystem continuam pendentes.
Nenhuma senha recebida, dado financeiro enviado ao CICA, alteração ERP/remota,
configuração ou pareamento; não repetir sonda ou pedir ID novamente.

Q-28/D-320: responsável quer verificar os pontos pela interface. Conferida
documentação oficial 43/1878; preparada consulta da conta 8 existente em
Arquivos > Contas Contábeis, sem alteração. Cadastro pode não informar conta
bancária; nome genérico não comprova vínculo. Causa do saldo inicial não
determinada por esses artigos, sem inventar log/auditoria ou preenchimento
automático. Ainda sem captura do cadastro ou nova ação ERP/SQL; gates mantidos.

Q-28/D-320: recebida captura do cadastro da conta 8 — BANCO SICREDI, Analítica,
Ativa, classificação compatível com o Razão. Agência/conta bancária e origem
do saldo não aparecem. Registrada evidência privada e limite, sem repetir
captura ou inferir vínculo. Preparada orientação de saída sem gravar e revisão
do arquivo de importação/quem a realizou. Nenhuma alteração ERP, novo SQL,
configuração, pareamento ou envio; pendências preservadas.

Entrega documental D-320 solicitada pelo responsável: criado resumo simples
docs/contad-continuidade-2026-11-06.md e prompt privado
/Users/pedromachado/Downloads/CONTAD-prompt-continuidade.txt para outra sessão
retomar no mesmo workspace. Registrados implantação e testes já feitos,
evidências do PC versus verificações locais, pendências e próximo dado útil.
Dados financeiros/identificador de extrato/login continuam fora do Git;
prompt restrito, sem credenciais. Conferidos caminhos, links e consistência
com a preparação privada; atualização apenas documental, sem testes funcionais,
SQL, alteração remota, deploy, commit/push ou criação de sessão. Alterações
anteriores preservadas; bloqueios não marcados como conclusão.

## Retomada CONTAD — D-320/V-323 (06/11/2026)

Responsável solicitou continuar pelos dois arquivos de continuidade. Conferidos
HEAD 9057ca4, alterações locais preexistentes e preparação privada. A pergunta
de origem do saldo foi corrigida após resposta humana: empresa fechada e arquivos
fornecidos para teste são evidência autorizada do corpus; não bloqueá-lo por
essa pergunta nem presumir dissolução legal ou causa da diferença observada.

Implementados leitor do Razão PDF observado e CLI privada de confronto com
OFX/PDF bancário, sem interface/banco/ERP. Corrigidas no desenvolvimento duas
particularidades do layout: histórico sobreposto mistura as palavras com
tolerância vertical ampla e deduplicação de glifos pode remover zeros distintos.
Leitura preserva a camada numérica, colunas e totais explícitos. Arquivos de
teste sintéticos cobrem essas falhas, escopo, ambiguidade e gravação segura.

Rodada final: 139 testes aprovados/cinco skips de concorrência PostgreSQL,
Ruff global/MyPy dos dois módulos/Django/migrações aprovados. CLI real final
executada com conexão de banco e sockets bloqueados, originais intactos/hashes
anteriores iguais e 163 linhas iguais à extração independente anterior.
Relatório privado 0600: 159 candidatos únicos, dois grupos ambíguos, zero sobras
por data/valor e saldos dos PDFs coincidentes; seis contrapartidas vazias mantidas.

Atualizados decisões, plano, validações, dúvidas/checklists e continuidade.
Evidências em .tmp/contad-ledger-evidence-2026-11-06, fora do Git. Sem novo acesso
externo, SQL, pareamento, transmissão, liberação, custo, publicação ou aceite;
nenhum trabalho anterior descartado. Novos eventos independentes: zero.

## Deploy e pendências CONTAD — D-321/V-324 (06/11/2026)

Responsável solicitou publicação/conclusão, confirmou PC disponível e escolheu
ativação sem convite, somente Conciliação/perfil Proprietária/contrato R$ 200
existente, sem iniciar cobrança automática. Preflight somente leitura confirmou
release 72 e cadastro vazio; login informado ainda sem conta. Testado roteiro
de ativação em banco isolado, com/sem usuário existente, incluindo fechamento
financeiro sem gerar invoice. Corrigida chave proibida de metadados no ensaio
local antes da produção. Executada ativação com auditoria: office active,
contrato individual sem plano, módulo reconciliation; sem fatura/Asaas/convite/
senha/usuário novos. Acesso pessoal permanece pendente, respeitando a escolha.

Comando administrativo de conferência incluído no runtime e CLI no manifesto;
100 testes focados sem skips, Ruff global/MyPy aprovados. Publicação main
651368c/SHA remoto idêntico, candidata 820 arquivos/hashes e imagem amd64
conferidas; ensaio do comando sintético na imagem sem rede/banco, 0600 aprovado.
Registro Docker recebeu imagem. CI 42282953292 em execução; deploy ainda
aguarda aprovação do CI. Configuração atual/tamanhos/reserva preservados.

Metadados do backup D-320 reconferidos no Tigris: manifesto/hash, 53 objetos
e expiração sete dias, sem nova cópia/recurso/restore. Trabalhos anteriores
locais D-316/D-317/V-318/V-319 e etapa 00 permaneceram fora do commit.
Recorte de pareamento apresentado ao responsável em Q-28; ainda sem resposta
na observação, sem código emitido ou dado financeiro transmitido.


Conclusão da publicação D-321: CI 42282953292 aprovado para 651368c (PostgreSQL
1.755 testes/163 subtestes, dois skips; agente/pacote e três imagens aprovados).
Deploy pela imagem conferida concluído na release 73. Conferidos web/worker,
647 fontes/hashes, migrações/endpoint Neon, 512 MB, reserva parada, health e
proteção de acesso; sem ampliar recursos ou gates. V-324 registra os detalhes.

Resposta humana posterior autorizou somente SURIA/212/conta 8/09-2026/extrato
identificado. Empresa/conta e manifesto preparados e código temporário entregue
em arquivo privado. No PC, operador precisou do HTTPS e depois do código;
orientações fornecidas. Captura posterior revelou falha icacls antes de salvar
configuração. Backend confirmou consumo do código sem heartbeat/conector/
linhas. Registrada correção em D-321 antes de revogar credencial órfã e
substituir código, preservando recorte/DSN/MSI; configurador deve abrir elevado.
Prova LocalSystem/sincronização continua em andamento, sem homologação presumida.


Resultado final do PC e backend: “Recorte configurado”, Running/LocalSystem/
ready; após reinício Running/Auto/LocalSystem/ready. Campo de senha encontrado
por nome no DSN dedicado; remoção restrita orientada após D-321, sem ler valores.
Novo reinício retornou false/Running/ready às 20:17:39 UTC. Conferência final
backend posterior: agente/conector saudáveis, 163 itens/espelho, zero duplicados
ou fora do recorte; datas/valores iguais ao corpus aceito, fatos contábeis
independentes continuam zero. Credencial órfã revogada e códigos consumidos;
arquivo de pareamento agora contém só comprovante, sem código reutilizável.
Atualizados plano, V-324, checklists, dúvidas e continuidade; publicação final
somente documental sem repetir CI/deploy. Gates remanescentes explicitados,
sem marcar homologação ou acesso pessoal como concluídos.


## Acesso pessoal Grazi — D-321/V-325 (06/11/2026)

Responsável solicitou conta com o e-mail já informado e senha simples. Registrada
autorização posterior antes de criar credencial/vínculo; papel Proprietária já
aprovado, ausência de convite mantida. Preflight confirmou login inexistente e
estado do escritório/agente/contrato preservado. Quatro testes iniciais aprovados;
processo extra no web foi morto por OOM, sem usuário/vínculo/auditoria parcial,
com health/agente seguindo 200. Preparação de senha/política/Argon2 movida ao Mac,
transação reduzida executada no worker existente, sem ampliar recursos.

Quatro testes finais com Argon2 real aprovados, 15,01 s, incluindo login, acesso
à importação, proteção de conta existente/repetição e rollback de auditoria.
Conta ativa Grazi/owner somente CONTAD criada com auditoria, sem staff/plataforma,
convite/e-mail/fatura ou alteração de módulos/contrato/agente. Senha só no arquivo
privado 0600 de entrega; cópias transitórias privadas limpas após verificação.

Conferência HTTPS real com senha/CSRF: login 302 para app, Conciliação 200,
CONTAD/Grazi/SURIA 212 e Nova importação/campo de arquivo/origem disponíveis.
Sessão de verificação encerrada por POST, anônimo 302 ao login. Estado remoto
final confirma vínculo único, último login, Argon2, 163 movimentos/healthy,
zero arquivos importados/convites/faturas. Nenhum bypass MFA ou teste visual
novo. Atualizados plano/checklists/continuidade/V-325; publicação documental
sem novo código/deploy, preservando alterações locais anteriores. Acesso pessoal
concluído; fontes/regras/Q-47/D-73/recuperação/treinamento e aceite seguem abertos.

## Prompt de finalização CONTAD — D-322/V-326 (06/11/2026)

Responsável esclareceu objetivo de todas as empresas do escritório e pediu
prompt para outra sessão concluir o sistema, extração Domínio, testes e passos
contratuais. Registrada D-322 antes de produzir instrução dependente; relidos
plano/decisões/validações, etapas 03/09/12, matriz PC-19 e contratos de fontes.

Criado prompt canônico de 2.546 palavras/nove seções, com escopo de carteira
completa, estado operacional real V-324/V-325, cadastros/contas/Razão/títulos,
evolução do protocolo, testes e critérios D-73, publicação, Windows, recuperação,
treinamento/aceite e limites de custo/escrita. Inclui credencial por caminho
privado, sem seu conteúdo, e orientação de não repetir decisões respondidas.

Cópias privadas idênticas nos dois nomes de prompt em Downloads; anterior
preservado em .tmp. Conferidos hash/UTF-8/estrutura/referências e ausência de
login/senha reais. Atualizados plano, checklists/dúvidas e continuidade, sem
nova sessão, execução externa, mudança funcional, publicação ou homologação.
Trabalhos anteriores preservados; coleta atual permanece no piloto restrito.

## 06/11/2026 — Carteira CONTAD publicada parcialmente, D-323/V-327

Fonte e9311eb enviada à main, CI 42294764025 aprovado e backend release 74
publicado/verificado. 825 blobs iguais ao commit; imagem sobre base imutável 73
com onze arquivos Python aditivos/alterados, configuração e camadas preservadas,
651 hashes runtime iguais em web/worker. Migrações/Neon original, recursos,
worker/readiness, acesso Grazi e doze fingerprints CONTAD conferidos. Nenhum
upload ou decisão contábil na verificação HTTPS. Alterações locais anteriores
D-316/D-317/D-322/etapa 00 preservadas fora do índice e commits próprios.

PostgreSQL local final: 1.788/163, um skip; CI PostgreSQL 1.787/163, dois skips;
Windows 52 testes/26 checks, MSI 1.0.4 e parser PowerShell aprovados. Tentativas
locais anteriores falharam por sobreposição de banco de teste e disco Docker;
provas finais/limites discriminados em V-327, sem apagar resultados anteriores.

Histórico financeiro desde 09/2026 confirmado. Operador respondeu ainda
indisponível; inventário/upgrade reais aguardam essa ação. PC permanece 1.0.3,
manifesto piloto, 163 eventos preservados e zero scan de carteira. Protocolo e
cadastros não substituem contas, Razão/títulos, IA, Q-46/Q-47, D-73, recuperação
recorrente, treinamento ou aceite. Guia preparado, sem execução humana. Projeto
permanece aberto; próximo insumo: metadados/situações do PC, roteiro em Downloads.

## 07/11/2026 — Recuperação da carteira, release 75, D-323/V-328

Corrigido cursor preso após cobertura inconsistente; recusa abandona somente
leitura aberta, preserva dados e reinicia na próxima abertura. Erro/horário
persistidos e diagnóstico administrativo somente leitura implementados. Foco
PostgreSQL 62 aprovados; regressão final local 1.801/163, um skip; CI exato
1.800/163, dois skips. Falha inicial de transação aninhada corrigida e registrada.

Fonte c8b0c50 publicada, CI 42355490505 aprovado, release 75 verificada: 828 blobs
da candidata, 653 hashes runtime, dois aliases/migrações, recursos/saúde/worker,
acesso Grazi e doze fingerprints CONTAD iguais. Túnel SSH falhou em duas leituras;
organização permaneceu acessível e mesma prova concluída por Fly Machines exec,
sem mudar permissões/infra. Backup original reconferido após observar término
do processo anterior. Fonte/imagem, tentativas e limites detalhados em V-328.

Sem alterar manifesto real, agente/MSI, UI ou SQL ERP. Inventário ainda não
recebido; último relato do operador indisponível. Carteira real, fontes de
contas/Razão/títulos, IA, Q-46/Q-47, D-73, recuperação recorrente, treinamento e
aceite continuam pendentes. Trabalhos locais anteriores preservados fora dos
commits. Não declarar conclusão do projeto por esta correção operacional.

## 09/11/2026 — Windows Server oficial: plano e desenvolvimento local, D-324/V-329

Adaptado prompt canônico anexado, incluindo avanços release 75 e sequência:
Server observado → instalação/candidato sem coleta → provas LocalSystem/ODBC/
ACL/DPAPI/reinício → corte atômico/oficial e anterior revogado → inventário e
carteira completa desde 09/2026 → fontes/aceite. Três cópias privadas idênticas
em Downloads, originais preservados; guia técnico e checklists atualizados.

Implementados vínculo de substituição e candidato pending, proteção contra
coleta/cliente antigo, oficial único/ativo, emissão privada sem overwrite e
ativação explícita com revisão/heartbeat, auditoria/rollback/idempotência.
Piloto/carteira serializam ingestão com o corte, preservando fatos/scans e
reiniciando leitura própria no novo agente. Fonte/workflows preparam 1.0.5.

Regressão final PostgreSQL 17 tmpfs: **1.837 testes/163 subtestes aprovados,
um skip** (357,06 s). Foco SQLite: 30/seis skips de concorrência cobertos no
PostgreSQL. .NET: 59/um skip Windows; alvo net8, execução Mac/runtime 10.0.11
por RollForward. Serviço/configurador/ponte compilados sem erros/avisos; Ruff,
MyPy seis módulos, Django e ausência de migrações faltantes aprovados. Falhas
iniciais de nome de rota, trava excessiva/deadlock e contexto MyPy corrigidas;
não foram omitidas nem contabilizadas como aprovação (V-329). Container desta
rodada removido; demais projetos não alterados.

Responsável disponibilizou AnyDesk, mas ferramenta retornou timeout -10005 ao
obter a janela por três mecanismos. Sem observação/ação no Server. Ao recomendar
revisão .NET 8 (D-289, suporte termina em 10/11/2026), responsável pediu conferir
compatibilidade do Server provavelmente antigo. Consultada matriz Microsoft;
solicitado texto winver sem senha/mudança. Versão real ainda desconhecida,
alvo preservado; não houve autorização incondicional/migração para .NET 10.

Sem commit/push/CI remoto/deploy, MSI 1.0.5 emitido ou instalação/corte reais,
SQL ERP, custos ou IA externos. Última publicação provada é release 75/V-328;
esta rodada não reconferiu produção live. Dez arquivos preexistentes preservados
por confronto com snapshot HEAD+diff; dezenove arquivos fonte/teste/workflow
com hashes privados. PC-19, Q-28/Q-46/Q-47, D-73, recuperação, treinamento e
aceite permanecem abertos; implantação oficial exige primeiro identificar Server.

## 10/11/2026 — Passo a passo do operador no Server, D-324/V-330

Entregue roteiro de instalação/testes no procedimento técnico canônico, sem
criar outro plano: passos 1–3 de preparação agora; demais passos condicionados
a Windows compatível, MSI novo validado e backend de substituição publicado.
Conferidos serviço/pastas/campos/estados no código e manifestos disponíveis:
Downloads ainda 1.0.4 e artefato genérico 1.0.0 não substituem 1.0.5. Corrigido
nome do arquivo protegido para agent.config. ODBC interativo, reabertura DPAPI,
heartbeat e leitura real LocalSystem são evidências distintas. Roteiro não
manda instalar SDK/Python, copiar segredos, desligar a rede do Server ou executar
ensaio destrutivo de CI. Estado real do Windows ainda não informado.

Entrega somente documental, conferência estática/git diff --check, sem execução
de comandos no Server, instalação/pareamento/promoção, publicação ou teste de
aplicação novo. Preservados trabalhos locais e gates D-324/Q-28/Q-46/Q-47/D-73.

## 10/11/2026 — Windows Server identificado, D-324/V-331

Captura winver fornecida pelo operador identifica Server 2022 Standard,
21H2/build 20348.5761. Reconsultada matriz .NET 10: Server 2022 x64 incluído;
compatibilidade de plataforma confirmada, sem validar agente/ODBC ou trocar
runtime. Imagem privada preservada, registros/guia/checklists atualizados.
Próximo passo guiado: PowerShell x64, serviço/configuração existentes, depois
ODBC. Sem ação remota, instalação, pareamento, código ou teste de aplicação novo.

## 10/11/2026 — DSNs do Server observados, D-324/V-332

Segunda captura mostra PowerShell elevado/processo x64, consulta sem serviço
listado e configuração ausente. Aba DSN de Sistema do ODBC 64 bits lista
Contabil 32/SQL Anywhere 17, Contabil 64/SQL Anywhere 16 e duas conexões e-Robo
64 (drivers 16/17). A linha selecionada é 32 e não configurável nesse gerenciador;
orientação seguinte seleciona Contabil 64 apenas para conferir servidor/banco,
sem salvar/alterar/extrair senha. CICA_CONTAD não aparece; teste de conexão
continua pendente. Sem ação remota, instalação, pareamento ou troca de runtime.

## 10/11/2026 — Identificadores ODBC recebidos, D-324/V-333

Imagem de Login mostra servidor SrvContabil, banco Contabil e Host/Port vazios,
Authentication Database/ação remota para banco em execução. Credenciais vazias
na tela. Orientação prepara novo CICA_CONTAD de sistema x64/SQL Anywhere 16,
preservando o original e sem senha no DSN. Não foram criados DSN, testada conexão
ou instalados componentes nesta sessão; aguardar resultado local. Network e
Advanced desconhecidos; não declarar clone integral, destino homologado ou
LocalSystem validado por esses campos. Evidência privada/continuidade atualizadas.

## 10/11/2026 — Falha de autenticação no teste ODBC, D-324/V-334

Teste informado pelo operador retornou login Integrated recusado por login_mode.
Documentação SAP conferida; próximo passo corrige somente Authentication para
Database no DSN dedicado e fornece EXTERNO/senha temporariamente no Windows para
Test Connection, limpando antes de salvar. Sem alterar política do banco ou
DSN original. DSN/driver e tela Login atuais não visíveis nessa mensagem;
resultado do reteste continua pendente. Sem ação remota/instalação/pareamento.

## 10/11/2026 — Teste ODBC bem-sucedido informado, D-324/V-335

Operador confirmou sucesso no reteste após orientar Database/EXTERNO no Windows.
Próximo passo local é limpar credenciais temporárias e salvar CICA_CONTAD;
sem confirmação de limpeza/persistência por enquanto. Teste interativo não
prova serviço/LocalSystem, instalação ou sincronização. Mantidos pacote/backend
novos pendentes e dados/DSN original preservados. Entrega desta rodada é
registro/orientação, sem executar comandos remotos ou novo teste de aplicação.

## 10/11/2026 — DSN salvo e .NET 10 LTS aprovado, D-325/V-336/V-337

Operador confirmou limpeza das credenciais temporárias/salvamento de CICA_CONTAD;
não repetido teste ou leitura de segredos. Responsável aprovou .NET 10 LTS
depois da identificação do Server 2022. D-325 registrado antes de migrar os
cinco projetos e CI; pacotes Microsoft/runtime autocontido em 10.0.15, produto
1.0.5 e arquiteturas x64/x64/x86 preservados. Adaptado carregamento de PFX
à API atual, mantendo chave efêmera e validação HTTPS.

Testes .NET: 59 aprovados, três exclusivos de Windows pendentes. Dois testes
novos não executam no Mac por EphemeralKeySet; exigidos no fluxo Windows.
Três publicações Windows locais aprovadas sem avisos/erros, PE e runtimes
conferidos; auditoria NuGet não apontou vulnerabilidades. Evidências privadas
em `.tmp/contad-net10-2026-11-10/`. Regressão Python V-329 preservada, sem
alteração de backend nesta migração. Documentação/prompt e cópias sincronizados.

Sem MSI novo, CI remoto, publicação, deploy ou operação na cliente. Próximo
gate: gerar/homologar MSI da fonte exata em Windows e backend compatível antes
do pareamento. Instalação/LocalSystem/corte e demais gates permanecem abertos;
a aprovação do runtime não os resolve nem autoriza custos/publicação por inferência.

## 10/11/2026 — Branch e MSI .NET 10 homologados em Windows descartável, D-326/V-338

Autorização humana registrada antes do envio. Branch isolada
codex/contad-official-agent-net10 preserva os trabalhos locais anteriores.
CI inicial 42862054949 aprovado; referência ProtectedData redundante do
configurador removida e CI final 42863201809/fonte 53b834b aprovado novamente:
62 testes .NET, zero skips, 26 checks do ciclo instalado. Serviço LocalSystem,
ACL/DPAPI, configurador, ponte x86, reparo, reinício e remoção testados com dados
sintéticos. Aviso NU1510 resolvido; aviso WiX ICE61 preexistente documentado.
MSI 1.0.5 autocontido 10.0.15 sem assinatura de editor, SHA-256 e artefatos
conferidos e preservados em Downloads junto do roteiro e relatório.

Plano/checklists/prompts atualizados, commits restritos à entrega na branch.
Sem merge, release ou deploy em produção, instalação na cliente, ODBC real,
pareamento/corte. Próximo gate é publicar/conferir backend compatível no escopo
que vier a ser autorizado; somente depois instalar/parear e testar no Server.

## 10/11/2026 — Backend pronto para instalar/parear o Server, D-327/V-339

Responsável autorizou os processos necessários após entrega do MSI. Registrado
D-327 antes da publicação; CI completo 42865006431/fonte 03ed5b0 aprovado:
1.836 testes PostgreSQL/163 subtestes, dois skips, três imagens e agente Windows.
Release externa 76 reconciliada e preservada como base/retorno; oito arquivos
Python acrescentados/alterados, 661 hashes e camadas/configuração conferidos.

Publicada release 77 sem mudar recursos/manifesto; intelligence.0035 nos dois
aliases, web/worker/HTTPS/banco/cache e doze fingerprints CONTAD aprovados.
Agente anterior ativo, dados/usuários/contrato preservados. Código novo emitido
em arquivo privado de uso único, válido até 15:48:07 de 10/11 (Brasília), sem
valor em logs/Git/ZIP; temporário remoto removido. Pacote MSI original mantido,
roteiro e cópias atualizados. Sem acesso ao Windows, instalação/candidato/corte
ou coleta nova; usuário deve instalar e devolver estados seguros para a próxima
verificação. ODBC sob LocalSystem e demais gates não foram considerados cumpridos.

## 10/11/2026 — 502 no login por falta de memória (D-328, V-341)

- O proprietário relatou 502 ao enviar a senha. Diagnóstico pelos logs do Fly: o kernel matava o
  worker Gunicorn por OOM, três vezes em 86 segundos, com ~216 MB de RSS cada, em uma máquina web
  de 512 MB rodando `--workers 2`.
- O `fly status` enganava: máquina `started` e health check passando, porque o processo morto e
  recriado era o worker dentro dela.
- Escolha do proprietário entre as saídas apresentadas: reduzir para `--workers 1`, sem custo novo.
  A alternativa de dobrar a memória foi descartada por envolver custo.
- Não é conserto da causa: `reportlab` é importado no nível do módulo em `nfse_reports.py`, e a
  imagem ainda traz `pdfminer`, `pypdfium2` e `boto3`. Tornar esses imports preguiçosos continua
  pendente.

## 10/11/2026 — "Empresas atendidas" vai para o menu Configurações (D-319, V-321)

- O proprietário abriu o menu Configurações na Bianchi & Rizzotto procurando a função de inativar
  empresa e não achou: o link estava na barra interna da página de Integrações, um nível abaixo.
- A entrada passou para o menu de navegação, logo abaixo de "Integrações", e saiu do rodapé da
  página, para existir em um lugar só. A condição de exibição é a mesma.
- `_backup_managed_source` saiu de `views.py` e virou `backup_managed_source` em
  `apps.hub.services`, compartilhada por navegação e view. A ordem das consultas foi invertida para
  a mais seletiva primeiro, porque a navegação roda em toda página: escritório sem fonte de backup
  custa uma consulta.
- 16 testes do módulo aprovados, três deles novos sobre o menu renderizado. Conferência no servidor
  QA isolado confirmou a entrada no lugar certo, apontando para `/app/configuracoes/carteira/`.
- Os IDs locais haviam sido renumerados na main remota: o que estava como D-317/V-319 é agora
  D-319/V-321. Duas referências que eu havia escrito em `services.py` e `navigation.py` foram
  corrigidas para D-319.

## 10/11/2026 — Conexão SVAPL02 confirmada e consolidação autorizada, D-329/V-340

Imagem confirma ODBC no configurador; código anterior expirou. Releases 78/79
retiraram a implementação que estava somente na branch técnica. Detectadas
colisões de IDs e obtida autorização humana para consolidar/main preservando
ambas as frentes. Aplicação sem sobreposição de arquivos; próximo passo é
integrar/testar/publicar antes de emitir outro código. Sem corte ou coleta nova.

## 10/11/2026 — Integração do agente e liberação consolidada (D-329/V-342)

- PR 3 integrado em main 272f977, árvore idêntica à fonte validada 5c20766;
  CI 42882756516 aprovado. Registros renumerados, demais correções preservadas.
- Imagem sobre a release 79, somente oito arquivos do agente; 661 hashes,
  migrações, saúde, worker, 12 fingerprints e recursos conferidos na release 80.
- Código anterior expirado sem uso/zero candidato; novo código privado 0600
  entregue até 17:30:50, temporário remoto removido, fora de Git/ZIP.
- MSI 1.0.5 mantido; pacote/roteiro/prompt e cópias atualizados. ODBC interativo
  já comprovado em V-340; próxima ação operador é parear e devolver estados.
- Sem acesso/ação no Windows, corte oficial, nova coleta, custo ou aceite.
  Provas LocalSystem/DPAPI/ODBC e demais gates continuam abertos.

## 10/11/2026 — Candidato pareado e prova ODBC SYSTEM preparada (D-330/V-343/V-344)

- Captura humana: Running/Auto/LocalSystem/awaiting_activation após reinício.
  Backend confirmou SVAPL02 pending, novo fingerprint e manifesto herdado,
  código consumido e anterior ativo. Onze conjuntos de dados anteriores intactos.
- Preparada ferramenta sem ler configuração/senhas existentes: senha digitada
  só no Windows, DPAPI/ACL temporária, tarefa SYSTEM com SELECT mínimo, relatório
  seguro, remoção da tarefa/credencial. Teste CI usa DSN inexistente/credencial sintética.
- CI exato 42890385615/fonte 05fc97d aprovado em Windows 2022/PowerShell 5.1;
  PR 4 integrado, script/hash/roteiro entregues. Fonte inicial de teste usava DSN
  sintético longo e falhou na asserção; encurtado e versão final revalidada.
- MSI 1.0.5/backend release 80 preservados; sem reinstalação/deploy/corte/coleta.
  Próximo passo operador: executar teste e devolver JSON seguro; conferir ODBC,
  ACL/versão/horário e heartbeat antes de corte. Q-28 e demais gates abertos.

## 10/11/2026 — SVAPL02 oficial e primeiro ciclo comprovado (V-345/V-346)

- Prova humana ODBC SYSTEM/x64/ACL/versão/limpeza aceita; preflight live aprovado.
- Corte transacional às 17:08:35 Brasília: único oficial ativo SVAPL02, anterior
  revogado e auditoria única. Assinaturas reais: anterior 401, novo 200/coleta true.
- Recepção real e ready/1.0.5 às 20:09:33 UTC, onze fingerprints/piloto preservados;
  MSI/backend/recursos/saúde intactos. Nenhum lote ou heartbeat artificial enviado.
- Reinício complementar pós-corte solicitado. Colagem sem separadores falhou
  antes da ação; versão em linha única enviada, JSON ainda aguardado. AnyDesk
  novamente retornou timeout -10005, sem observar/controlar Server.
- Documentação/pacote/relatório atualizados para estado real; prova pendente não
  marcada concluída. Carteira/fontes/aceite e demais gates continuam abertos.

## 10/11/2026 — Reinício pós-corte aprovado e instalação encerrada (V-347)

- Operador devolveu os dois JSONs após linha corrigida com separadores:
  Running/Auto/LocalSystem, ready/1.0.5 às 20:23:26 UTC, ciclo concluído.
- Backend conferido somente leitura: ciclos reais às 20:24/20:25, conector
  healthy, heartbeat 20:26:50, único oficial e anterior revogado/sem novo heartbeat.
- Onze fingerprints anteriores idênticos; mesmo manifesto/piloto, zero scan,
  release 80/configuração/imagens/recursos/estados de Machines preservados.
- Plano/checklists/validações/relatório/prompt/cópias e pacotes atualizados.
  MSI/script intactos; nenhuma reinstalação, nova coleta ampliada ou deploy.
- Fecha o retorno pendente em V-346. Instalação, troca oficial e teste de
  retomada do serviço concluídos; carteira/fontes/aceite continuam nos seus gates.

## 10/11/2026 — Carteira preparada e inventário real em diagnóstico (D-331/V-348)

- Backend: prévia/aplicação administrativa com evidência/CAS/revisão/auditoria,
  identidade/dados preservados e bloqueio de corte concorrente.
- PostgreSQL: 112 focados; regressão 1.881/163, um skip opcional. Estáticas e
  imagem candidata de 663 hashes offline aprovadas; CI integral ainda em curso.
- Windows CI 42897681292 validou sonda; tentativa real no SVAPL02 falhou sem
  inventário. CI 42898977773 validou diagnóstico seguro/etapas/IM002; entregue
  script de hash dc5e9b19 e solicitado retorno. Sem hipótese de causa presumida.
- Publicação/carteira reais não declaradas por essa preparação. Piloto/manifesto/
  MSI/instalação preservados; fontes/gates contábeis e aceite continuam abertos.

## 11/11/2026 — Inventário concluído e backend da carteira publicado (V-349)

- Retorno humano: 601 objetos/5.674 colunas/502 empresas e hash; JSON completo
  ainda no Windows. Registrada conclusão sem aprovar situações ou nova coleta.
- CI final 42900012334/d39acd0 aprovado, PR 5/main 5cfa462 integrado com árvore
  idêntica. Nova imagem de dois módulos/663 hashes sobre release 80, mesma base.
- Release 81: dois processos/aliases/runtime, worker, readiness, recusa de agente
  inválido, doze fingerprints e recursos/configuração/reserva conferidos.
- SVAPL02 permanece único oficial; ciclo real pós-deploy e conector healthy,
  mesmo piloto/163 movimentos e zero scan. Não foi aplicado configure_agent_portfolio.
- Registro Docker exigiu renovar autenticação existente; um download GitHub 502
  foi repetido. Sem novo recurso/backup/chave, MSI/driver/DSN ou custo de IA.
- Atualizados plano/prompt/cópias/contrato/checklists/pacotes. Próximo insumo:
  JSON completo/revisão das situações/fontes, sem repetir a sonda concluída.

## 11/11/2026 — Seleção de ativas na origem e atualização preparada (D-332/V-350)

- Original recebido/hash reconferido; estrutura e contagens conferidas, sem aprovar
  M ou relações financeiras. Responsável não sabe conferir A/M: primeiro recorte A,
  sem atribuir revisão à Grazi nem classificar M como inativo.
- Agente1.0.6 e backend v2/v3 implementados/testados, contagem/paginação filtradas,
  protocolo anterior preservado e recepção recusa registros fora da seleção.
- Regressão local PostgreSQL isolada1.893/163; CI integral43061206044 aprovado;
  Windows2022/67 testes/26 checks e upgrade1.0.5→1.0.6 DPAPI/retomada aprovados.
- PR6/main7a02775 integrado; release82/664 hashes web-worker, recursos/configuração,
  doze fingerprints, piloto/agentes e backup preservados; saúde/worker conferidos.
- Pacote1.0.6 entregue e execução pontual solicitada. Falta JSON real do SVAPL02;
  manifesto não ampliado e nenhum scan da carteira. Não declarar projeto concluído.
- Entrada AnyDesk não verificável/limite de licença respeitado; sem consulta ERP
  comprovada ou contratação. Fonte financeira continua nos gates Q-28/Q-46/Q-47.

## 11/11/2026 — Upgrade real e recusa de formato localizada (V-351/D-333)

- Recebido upgrade1.0.6/ready/bytes preservados; oficial/heartbeat/backend82 conferidos.
- Prévia e aplicação única A às17:15:17 UTC, auditoria técnica; staging privado removido.
- Scan146/cursor0 abriu, sem enviar cadastros. Erro real às17:18:30 aponta limite14 dígitos.
- Sonda agregada Windows/seis cenários validada e executada na cliente às17:27:45:
  12 inscrições11,133 inscrições14 e uma vazia, sem divulgar documentos/nomes/valores.
- Onze fingerprints originais preservados, nenhuma fonte financeira nova.
- D-333 registrado antes do código: espelho literal em campos próprios, sem
  interpretação de TIPOI_EMP/CNPJ/CPF ou mudança de UI/regra comercial.
- Correção1.0.7 em validação; coleta ainda incompleta, não marcar projeto concluído.

## 11/11/2026 — Inscrição literal e146 empresas sincronizadas (V-352)

- D-333: campos de origem sem inferir espécie fiscal;143 testes PG focados,
  CI integral1.872 SQLite/1.903 PG/163 subtestes, Windows74 e upgrade aprovados.
- PR7/main1a0f30b integrado; release83/665 hashes e migração0080 nos dois aliases,
  recursos/configuração/backup/original financeiro conferidos.
- AnyDesk aceito, mas entrada não funcionou. D-334 publicou ZIP genérico por HTTPS
  no repositório oficial; hash/TLS/artefatos verificados, sem dados da cliente.
- Operador usou um comando de download/verificação/extração/upgrade: ready1.0.7
  às18:31:19 UTC, bytes protegidos preservados, sem reboot ou novo pareamento.
- Scan original concluiu146/146,145 criações/uma atualização/zero ignorados.
  Releituras reais mantiveram146/IDs/valores, zero duplicatas, último ciclo18:34:23 UTC.
- Onze fingerprints protegidos e campos originais da SURIA/CNPJ/contato iguais;
  nenhuma fonte financeira nova ou classificação de M. Não declarar projeto concluído.
- Plano/checklists/prompt/cópias/relatório e entrega atualizados; download direto
  não é auto-instalação permanente. Próximo trabalho: relações/fontes e demais gates.

## 11/11/2026 — Relações das fontes preparadas (D-335/V-353)

- Preservado1.0.7/carga146; inventário original/hash reutilizado, sem nova descoberta.
- Criada consulta fixa e limitada de chaves/relações, sem linhas financeiras.
- Análise local valida ordem composta/IDs/pares FK e confronta nomes com o inventário.
-46 testes locais e12 cenários Windows5.1 aprovados, incluindo JSON PowerShell→Python.
- HTTPS/commit fixo/hash iguais aos bytes testados; comando sem transferência manual
enviado ao operador. Retorno real ainda pendente, sem novo pareamento ou MSI.
- PR8 criada e anexada; CI integral em andamento. Sem deploy ou fonte financeira nova.

Retorno de operação D-335: responsável informou JSON grande aberto no AnyDesk,
mas conteúdo ainda não recebido/conferido. Ferramenta CUA retorna timeoutReached
na vinculação e observação da janela; não afirmar leitura remota. Solicitada cópia
GZip/Base64 com SHA do relacoes.json já salvo, por clipboard para este chat;
sem refazer consulta, senha, instalação ou transferência manual do script.

## 11/11/2026 — Catálogo real recuperado (V-354)

Envelope GZip do operador recuperado/hash conferido; JSON1.950.830 bytes privado.
Nove tabelas/51 colunas de índices/1.496 relações analisadas sem inconsistências.
FK de rateio usa nume_ccu→nume_lan; relação bancária usa I_CONTA_CAIXA→codi_cta.
Não há FK lançamentos/caixa→CTCONTAS; continuar prova de plano e partidas,
sem habilitar fonte financeira ou repetir a consulta já concluída.

Fechamento técnico V-353: CI integral43082799730/fa980f5 aprovado, sem
alterar backend83/serviço1.0.7 ou recursos de produção. Integração PR8 segue
a autorização D-329; D-336 prepara conferência pontual, sem coleta financeira.

## 11/11/2026 — Perfil real e próximo agrupamento (V-355/V-356)

Perfil/16 cenários Windows aprovados e download exato conferido. Retorno real:
1.405 registros/163 banco8,contas correspondentes/zero fanout,567 unilaterais.
D-337 registrado antes do normalizador: preservar partidas e conferir lotes,
sem importar registro unilateral como lançamento completo ou ativar financeiro.

## 11/11/2026 — Lotes reais e normalizador (V-357/V-358/V-359)

16 cenários Windows dos lotes aprovados, script HTTPS/hash conferido e executado.
163 lotes/177 registros reais equilibrados/completos no período e um efeito por lote.
Normalizador local preserva registros e exige cobertura/escopo/balanço;43 testes
novos e89 focados aprovados. PR9/CI integral em andamento; sem dados financeiros
importados, alteração do oficial1.0.7/backend83, dataset novo ou escrita ERP.

Fechamento V-359: PR9/main094a93d integrado após CI43091250239/2d40869 integral
aprovado:1.961 SQLite/1.992 PG/163 subtestes,74 Windows, instalação/upgrade e
três builds. Nove arquivos próprios sincronizados ao diretório principal sem
substituir alterações anteriores; seis recibos privados preservados fora do Git.
Normalizador ainda não recebeu snapshot real com textos/valores. Sem deploy ou
novo MSI; não declarar projeto concluído, fonte financeira ativada ou homologação.


## 12/11/2026 — Integração nativa e nova versão (D-338/V-360)

Implementados contrato SQL fixo incorporado/hasheado, job do oficial sem alterar
carteira A, fonte JSON privada, importação idempotente/atômica e migrações aditivas.
Texto/documento por partida preservados; banco usa histórico literal de sua partida.
Preparado upgrade1.0.7→1.0.8 com DPAPI/identidade/DSN preservados e bootstrap HTTPS.
Preflight confirmou oficial/conta8/zero Razão independente antes desta coleta.
Testes locais/PG focados aprovados; validação integral final/Windows/publicação
e snapshot real ainda em execução, sem homologação ou aprovação/exportação.


Fechamento técnico D-338/V-360: PR10/main0f08388e e CI43218624356 aprovados.
MSI1.0.8/upgrade Server2022 validados, pacote oficial publicado/hash conferido.
Backend84 saudável em ambas as máquinas, migrações aditivas confirmadas,693
arquivos/12 fingerprints/ambiente/recursos/reserva/gates preservados. Job único
212/8/setembro enfileirado e repetição idempotente. Bootstrap único enviado ao
operador por indisponibilidade da ferramenta AnyDesk; aguarda execução e coleta
real. D-73/Q-46/Q-47 e aceite seguem pendentes, sem declaração de conclusão.


## 12/11/2026 — Oficial1.0.8 e conferência real (V-361)

Upgrade confirmado pelo operador; job concluiu163 lançamentos/334 partidas a
partir de177 registros reais. Todos equilibrados/literais/em rascunho. OFX163 e
Razão163 coincidem por data/direção/valor; diferença líquida zero. Repetição criou0
e ignorou163; originais e gates preservados. Relatório privado entregue com
limites de cobertura/saldo e revisão humana explícitos. Sem novo pareamento,
escrita ERP, classificação de contas, aprovação ou exportação. Integração/coleta
inicial concluídas; Q-46/Q-47/D-73 não foram convertidos em aceite por inferência.


## 12/11/2026 — Prompt para outra sessão e publicação documental (D-339/V-362)

Consolidado prompt atual com leitura obrigatória, Git/worktrees, estado1.0.8/84,
carteira A146,177 registros/163 lançamentos/334 partidas reais, conferência OFX,
replay0/163, testes, infraestrutura e fontes privadas. Explicita que a1.0.8 cobre
o job inicial fixo e não a sincronização financeira recorrente da carteira inteira.
Q-46/Q-47/M/D-73/recuperação e aceite não foram presumidos concluídos.

Novo atalho no plano, aviso no prompt histórico e atualização vigente de Q-28
evitarão reabrir provas superadas. Cópia TXT privada preparada nos Downloads.
Commit/push somente desta documentação pelo checkout isolado atualizado; código
anterior já publicado. Preservado o diretório principal com trabalho preexistente.
Sem nova sessão, deploy, coleta ERP, consumo de IA, alteração de configuração ou
novos testes de aplicação nesta entrega documental.

## 12/11/2026 — Retomada da bateria CONTAD (D-340/V-363)

Main remota 7114caa conferida. Quatro cenários sintéticos acrescentados
para duas falhas transitórias, falha de contrato e interrupção antes do recibo.
Reenvio e rollback de banco/arquivo passaram. SQLite focado 167/4 skips.
SQLite integral 1.987 aprovados, 163 subtestes, 33 skips e duas falhas de porta
loopback. PostgreSQL descartável bloqueado por memória compartilhada. xUnit em
processo aprovou 85 testes com três skips Windows. Recibos de V-361 conferidos.
A rodada não altera os critérios pendentes de recuperação e aceite D-73.

## 12/11/2026 — Recorte de evidência Q-28/Q-46 (D-341/V-364)

O analisador ganhou seleção local de objetos e preservou a saída legada.
Recorte real privado de sete objetos e 52 relações a partir dos mesmos
insumos de V-350/V-354. Cinco candidatos de títulos/baixas exigem suas
chaves próprias e provas de semântica. SQLite focado com 173 aprovados e
quatro skips. Regressão com 1.993 aprovados, 163 subtestes, 33 skips e dois
testes de porta local desmarcados. Docker local bloqueado e envio ao GitHub
recusado pela revisão automática. CI PostgreSQL pendente.

## 12/11/2026 — Regressão pública e recuperação sintética CONTAD (D-342/V-365)

PR #11 em rascunho, head e38c9f2, quatro arquivos conferidos por hash.
CI 43233720276 aprovado. SQLite 1.994, PostgreSQL 2.026 e 163 subtestes
em cada suíte. Agente Linux 85, Windows 88 e três construções Docker.
Ensaio local restaurou os aliases SQLite e a fonte privada, verificou
hash e repetiu o recibo sem duplicar lançamentos. Guia CONTAD atualizado
com as provas para Q-28/Q-46/Q-47/D-73. AnyDesk expirou sem acesso à sessão.

## 12/11/2026 — Verificação do que falta para finalizar (D-343/V-366)

Pedido atual limitado a verificação; conciliados plano, registros, etapas e
Q existentes. Fonte nativa ainda fixa no piloto212/8/setembro, com seis
arquivos críticos idênticos por hash à referência origin/main local7114caa.
Identificados como restantes carteira financeira/contas completas, títulos/
baixas, DE-PARA com IA, saldos/regras, leiaute/importação, métricas operacionais,
treinamento e aceite; suíte conserva os demais pacotes aplicáveis.

Responsável confirmou correção da espécie NFS-e ainda pendente. Registrado
em D-343/Q-39 específico, sem revogar D-295 ou confundir com Q-47 contábil.
Atualizados a lista de pendências vigente, plano, dúvidas e resumos/checklists
das etapas 00/03/07/09/12. O histórico foi preservado, inclusive as provas
concluídas de instalação/corte, A146, fonte inicial e CI V-365.

Preservado HEAD b65dfe7 e as alterações locais anteriores. Sem implementação,
testes funcionais novos, fetch/push, serviço externo, deploy, coleta, escrita
ERP, custo ou novo aceite. CI/produção citados somente pelas evidências
anteriores; recuperação pontual/sintética não encerra recuperação recorrente.

Conferência final: 11 documentos atualizados somente por inserções, com todos
os trechos anteriores preservados; 12 links locais novos existentes, IDs D/Q/V/PC
resolvidos e definições D-343/V-366 únicas. `git diff --no-index --check` entre
as cópias anteriores e os documentos atualizados passou. Os 94 arquivos com
alterações preexistentes fora desta entrega conservaram seus hashes SHA-256.


## 12/11/2026 — Desenvolvimento iniciado para concluir hoje (D-344–346/V-367)

Checkout isolado atualizado pela main7114caa; diretório principal preservado.
Implementados modelos/migração, fonte privada, alocações revisadas persistidas,
recibos de reenvio, desfazimento auditado e CLI. SQLite integral do primeiro
recorte:2017/163,34 skips; bateria final PostgreSQL de títulos/catálogos:181
aprovados, incluindo concorrência, identidade, fontes e revogação de acesso.
Ruff/MyPy/Django/migrações/diff aprovados; sem fonte real ou novo deploy.

Responsável pode acompanhar testes hoje, mas não conhece o menu dos títulos;
descoberta ficou com o executor. Pesquisa oficial identificou o fluxo da
Escrita; seletor antigo excluía nomes abreviados. Preparado complemento fixo
apenas de metadados, testes Windows sintéticos e analisador privado com hash.
D-346 autoriza publicação em branch/PR rascunho/CI padrão. Windows e CI final
aguardam execução. Q-46/Q-47/D-73 e aceite continuam próprios, sem novo plano.


Refinamento: PR12 aberto pela CLI após403 do conector. O teste Windows foi
corrigido para ler JSON completo e limpar o exit do cenário negativo final;
os dez cenários já haviam passado em c5307ef. Conferência adicional recarrega
a fonte persistida, com27 testes SQLite aprovados/um skip. Registros documentais
preexistentes fora do recorte foram retirados somente da branch; raiz preservada.


## 12/11/2026 — Estrutura fiscal real recebida (V-368)

Transporte humano conferido por SHA/bytes e descompressão. Catálogo fiscal:
15 objetos/557 colunas/189 linhas de índice/536 pares de FK/242 relações.
Chaves de nota/parcela/pagamento e vínculo contábil comprovados estruturalmente;
empresa fiscal por fili_lan preservada distinta de codi_emp contábil. Valores,
tipos/componentes/estorno e fonte financeira ainda exigem prova própria.
Originais/análise privados fora do Git; sem nova leitura ERP nesta análise.


### 12/11/2026 — Perfil fiscal agregado preparado (D-348/V-369)

Catálogo real V-368 usado para preservar chaves completas e empresa fiscal no
JOIN. Nove testes de consultas e78 de consultas/catálogos, Ruff aprovados.
Harness12 cenários no CI padrão; aguardar prova Windows antes do comando.
CI anterior43265387462/fdbda60 integral aprovado,2071 PostgreSQL/2038 SQLite,
163 subtestes,88 testes Windows, agente e três imagens. Sem merge/deploy ou
nova consulta ERP. Perfil só conta códigos/sinais/vínculos; não homologa Q-46.


### 12/11/2026 — Perfil Windows aprovado e referências oficiais (V-369/V-370)

Corrigida medição PowerShell5.1 de dicionários ordenados;12 cenários aprovaram
na etapa específica43270180630/a560b7d. HTTPS/12813 bytes/SHAbe28c75b…576e4
conferidos; comando enviado ao operador, aguardando JSON real. Regressão integral
desse run ainda em andamento; run43265387462/fdbda60 anterior integral aprovado.
Conjuntos oficiais6168/6169 lidos estaticamente sem macros/importação: mapas por
família, código9 diferente. Não infere Serviços, principal/líquido ou estorno.
Arquivos próprios do perfil/workflow sincronizados por baseline/hash na raiz;
trabalho local alheio preservado. Sem nova consulta ERP/deploy/homologação.


### 12/11/2026 — Perfil real e conferência por lote (D-350/V-371/V-372)

JSON real SVAPL02 recebido: duas leituras idênticas e ligações diretas à conta8
zeradas, com multiplicidades contábeis presentes. Original/contagens detalhadas
privados; contratos/flags/partições/limites conferidos, sem semântica homologada.
Complemento fixo por lote/contas preparado,12 cenários relacionais/90 testes e
Ruff aprovados.15 cenários Windows ainda aguardam CI exato antes do comando.
Nenhuma nova consulta ERP, montante, agente/DSN alterado, deploy ou aceite.


### 12/11/2026 — Complemento de lotes Windows aprovado (V-372)

Etapa específica43274063310/54ba2fb aprovada,15 cenários. HTTPS/13659 bytes/
SHA c9ad8b44…11e5d conferidos; comando fixado/hash enviado. Retorno novo aguarda
operador; perfis anteriores preservados. CI integral desse run ainda em andamento.
CI anterior43270180630/a560b7d integral aprovado:2080 PostgreSQL/2047 SQLite,
163 subtestes,88 Windows,12 cenários e três imagens. Sem novo ERP/deploy/aceite.


### 12/11/2026 — Recusa real e correção limitada dos vínculos (V-373)

Retorno completed=false em reading_saidas_account_shapes, RuntimeException sem
SQLState. Nenhum recorte completo ou lotes homologados. Não inferir a causa;
novos códigos estáticos de recusa,1024 grupos de contas/sem truncamento e
transporte gzip/hash4MiB preparados.90 testes locais/Ruff aprovados;17 cenários
Windows aguardam CI exato. Mesma fonte/recorte, sem montantes ou ERP escrito.


### 12/11/2026 — Revisão dos vínculos aprovada no Windows (V-373)

Etapa específica43275171024/0effa47 aprovada com17 cenários:129 grupos,
limite1024/recusa1025, transporte e códigos exatos. HTTPS/14597 bytes/
SHA369312e1…7ef41 conferidos, comando revisado enviado e retorno aguardado.
Regressão integral desse run ainda em andamento. Falha anterior preservada;
causa não inferida e nenhuma fonte/baixa contábil homologada.


### 12/11/2026 — Vínculos reais e captura fiscal preparada (V-374–376)

Recebido e conferido o transporte revisado: duas leituras idênticas, hash e
42.100 bytes completos; nenhum vínculo direto ou no lote à conta8. Catálogo
de contas já retido consultado em READ ONLY, sem nova consulta ERP. Referências
continuam brutas e não demonstram caixa ou natureza contábil por nome.

Implementada candidata1.0.9/contrato fiscal com consultas fixas, fila explícita,
recepção privada autenticada e revisão obrigatória. 89 testes focados PostgreSQL,
86 SQLite e guarda adicional de replay aprovados; .NET97/3 skips locais, Ruff,
MyPy e Django aprovados. Upgrade preservando DPAPI/identidade/SYSTEM preparado
para CI Windows. Não foi instalado ou enfileirado job real; Q-46/Q-47/D-73 e
carteira financeira seguem pendentes. CI anterior0effa47 concluído integralmente.


Continuidade V-376: CI43284808251/2ef5769 recusou seis testes Windows por
hash divergente antes do ODBC; Linux97/3 skips aprovado. Reproduzida conversão
CRLF com core.autocrlf=true. Regra LF explícita adicionada aos contratos de
títulos e scripts de upgrade, mantendo os hashes e SQL originais. Conferidos
os bytes do manifesto e as doze consultas sob a conversão Windows simulada.
Essa correção aguarda novo CI exato; a candidata anterior não é distribuível.


### 12/11/2026 — Candidata1.0.9 pronta para etapa operacional (D-352/V-376)

CI43285420180/84a3190 integral aprovado:2092 SQLite,2126 PostgreSQL,163
subtestes por ambiente e100 Windows, incluindo MSI/upgrade1.0.8→1.0.9 com
DPAPI/SYSTEM/reinício preservados. Artefato/merge de teste/árvore/hash conferidos.
Imagem local714 hashes preserva base/configuração da release84; smoke sem rede
ou banco aprovado. Backup53 objetos e configuração atual reconferidos.
Restauração sintética dos dois aliases e fonte privada, seguida de replay sem
duplicação/revisão mantida, aprovada; não substitui D-73 operacional.

Pacote e proposta concretos preparados nos Downloads. Próxima captura Q-46
contém valores originais e exige confirmar atribuição do solicitante; ainda
sem job, publicação, instalação, coleta monetária, normalização ou aceite.


### 12/11/2026 — Backend85 publicado; aguardando upgrade do SVAPL02 (D-353/V-377)

Responsável autorizou operação/coleta original pela Grazi. PR12 integrado,
pacote1.0.9 publicado e download HTTPS/hash conferido. Release85 aplicada
sobre base84,714 hashes/migrações conferidos no web/worker; saúde e mesmas
máquinas/capacidade preservadas.14 grupos de dados anteriores inalterados.
Prévia da fila com acesso atual da Grazi aprovada, sem criar pedido.

AnyDesk voltou a falhar por timeout; comando x64 elevado do pacote testado
solicitado ao responsável. Aguardar JSON1.0.9 saudável para enfileirar a
captura já autorizada; não pedir novamente consentimento/DSN/pareamento.
Fonte original será privada e pendente de revisão; Q-46/Q-47/D-73 abertos.


### 12/11/2026 — Captura real concluída e exemplos Q-46 disponíveis (V-378/V-379)

Operador confirmou1.0.9 pronto/DPAPI preservado/sem reboot; backend revalidou
oficial/heartbeat/contrato. Job autorizado pela Grazi enfileirado uma vez e
capturado:822 parcelas/546 componentes/590 vínculos, fonte/hash conferidos,
zero normalizações ou lançamentos novos e14 fingerprints anteriores iguais.

Recorte técnico JSON privado de sete casos preparado com origem/hash, campos
literais e perguntas de juros/retenções. Repetição não duplicou documento/
auditoria; download exige login. Confirmação humana de C01/C02 solicitada;
montantes e documentos permanecem privados na CICA. Sem nova implantação
ou consultas ERP adicionais. Q-46 semântico e demais gates ainda abertos.


### 12/11/2026 — Adiamento do confronto humano Q-46 (D-355/V-380)

Responsável sem acesso ao Domínio; C01/C02 adiados, sem data presumida.
Captura/exemplos preservados e semântica pendente. Continuar o desenvolvimento
independente por comparação técnica de fontes retidas, sem coleta adicional
ou ativação financeira. Não repetir a solicitação de conferência agora.


### 12/11/2026 — Comparador de fontes retidas preparado (D-355/V-381)

Implementados módulo/comando administrativo de comparação por chaves completas,
sem interpretação financeira ou alterações de dados.88 testes locais/duas
verificações PostgreSQL pendentes, Ruff/MyPy/Django/migrações aprovados.
Código genérico e fixtures sintéticas preparados para CI D-346. Nenhuma nova
coleta, consulta ERP, interface, dado privado público ou aceite C01/C02.


### 12/11/2026 — Comparador publicado com conferência humana adiada (V-382)

CI43335886670/e3a968f integral aprovado e PR13 integrado por árvore idêntica.
Backend86 publicado sobre85 com somente dois arquivos novos;716 hashes em
web/worker, configuração/máquinas/schemas e saúde conferidos. Autocomparação
READ ONLY da fonte retida repetida com1958 linhas inalteradas; recibo,
auditorias,14 grupos de dados e sete exemplos preservados. Nenhuma coleta
ERP, captura, normalização, alocação ou lançamento novo. C01/retenções e
C02/juros continuam adiados por D-355, sem nova solicitação, data ou aceite.
Limites Q-46/Q-47/D-73 e demais pendências conservados.


### 13/11/2026 — Pendências além do Domínio reconciliadas (V-383)

Revisão documental/estática distingue desenvolvimento, homologação e aceite
da CONTAD e preserva pendências próprias da suíte. Atualizado o documento
canônico existente com V-367–382; instalação/carga/captura/persistência e
comparador não são reabertos. C01/C02 seguem adiados. Sem nova operação
externa, teste funcional, custo ou autorização presumida.


## 13/11/2026 — D-356/V-384: execução dos cinco pontos CONTAD

Pedido: finalizar carteira financeira, títulos, DE-PARA IA, retorno e aceite.
Responsável orientou menor custo de IA (sem teto/dados definidos) e pular
por agora o teste Domínio. Decisão registrada antes do código.

Entrega técnica local `ecdb9a7`, branch/worktree
`codex/contad-cinco-pontos` em
`/Users/pedromachado/.codex/worktrees/contad-five-points/CicaContabil`.
Escopos explícitos do Razão/candidata1.0.10, ponte revisada de títulos, IA
com governança/revisão e aferição D-73 por fatos. Guias atualizados; nenhuma
interface alterada, fonte real normalizada por inferência ou operação publicada.

Executados pytest integral SQLite(2169/35 skips/163 subtestes), integral
PostgreSQL(2207/um skip/163 subtestes) e bateria final PostgreSQL(54/zero skips),
.NET(101/três skips Windows), três builds, Ruff, MyPy10 módulos, Django e
migrações/diff. Tempos/árvores e limites detalhados emV-384. PostgreSQL
descartável encerrado; produção, oficial e fontes privadas preservados.

Continuam por executar: coleta/recorrência/contas reais da carteira, fonte
financeira/banco/saldos Q-46, IA com dados/teto autorizados, retorno Q-47 e
200 fatos revisados/precisão/desempenho/recuperação/aceite D-73. C01/C02 não
foram solicitados novamente. A próxima operação exige candidata Windows e
backend exatos verificados; fonte publicada1.0.9/backend86 não contém estes
avanços. Código preparado/testado não encerra o contrato.


### Continuidade V-385 — validação externa da candidata

D-346 reaproveitada para branch pública de código/fixtures genéricos. PR14/
CI43426219942 e artefato14037727378; Windows104/zero skips, MSI e ensaio
1.0.9→1.0.10 conferidos. Fonte/code tree idênticos ao mergeCI. Imagem candidata
local preserva base86/configuração/20 camadas e14 arquivos da alteração;
719 hashes e smoke sem rede/banco conferidos. CRLF antigo diagnosticado e
preservado. Pasta privada da proposta em Downloads/CICA-CONTAD-1.0.10-ecdb9a7.
RegressõesCI aprovadas; três builds Docker ainda em andamento neste registro.
Sem operação real ou aceite; detalhes e encerramento do CI emV-385.


### D-357 — operação autorizada após a candidata concreta

CI43426219942 integral aprovado, Windows104/zero skips e três imagens.
Responsável autorizou publicação, implantação e atualização1.0.10. Iniciar
preflight/backup/fingerprints e preservar a base86/configuração/recursos;
registrar resultado real próprio. Não repetir autorização nem presumir
upgrade/aceite. IA paga/coleta ampliada/retorno mantêm seus requisitos.


## 13/11/2026 — D-357/V-386–387: publicação autorizada executada

PR14/main dbb9ab4; imagem680b16… na release87,725 hashes iguais emweb/
worker, aliases e0038/0039, configuração e recursos preservados. Treze grupos
financeiros/operacionais idênticos; identidade cadastral contra baseline
validada e timestamps rotineiros separados, conformeV-386. HTTP200/401
conferidos. Backup antigo/53 objetos reconferido sem novo snapshot/RPO/restore.
Medição READ ONLY do piloto: leitura/validação1,537s, zero fatos novos.

Antes de instalar, corrigida negociação para rollback86 (somente400 permite
pedido legado). Seis testes novos, PR15/mainc2bfb60, CI43431911165 integral,
Windows110/zero skips. MSI final5fa4c7… e pacote3f2f56… publicados por versão
e download HTTPS conferido; candidata inicial05f36b… superada, não publicada
no canal oficial. Backend Python não mudou na correção do agente.

AnyDesk retornou timeout por nome/bundleID; inventário confirma app em execução.
Comando privado de upgrade1.0.10 entregue ao responsável para PowerShellx64
elevado noSVAPL02 e retorno somente do JSON seguro. Autorização não foi
repetida. Não há instalação/ciclo1.0.10 comprovados até o retorno.
Carteira inteira, semântica/saldos/banco, IA real/cotas/dados, Q-47 e D-73
seguem abertos; não declarar os cinco pontos finalizados.


### 13/11/2026 — D-357/V-388: oficial1.0.10 instalado

Recibo real MSI final/exit0, configuração cifrada preservada, Running/Auto/
LocalSystem e sem reboot. Conferência READ ONLY posterior do mesmo oficial
com heartbeat13:53:31UTC e conector healthy. source_review_required é revisão
semântica da fonte fiscal capturada, preservada; não reinstalar. Cinco pontos
financeiros/IA/retorno/aceite permanecem abertos; Domínio adiado.


### 13/11/2026 — D-356/V-389: ficha privada DE-PARA

Preparadas18 contas literais da fonte retida para seleção humana, arquivo
local0600 em Downloads. Metadados atuais sem provedor/chave central/modelo
e política/aprovação do escritório; nenhum gasto/API. Sem contas ativadas
por inferência ou fonte enviada. Q-08/Q-09 e revisão humana permanecem.


### 13/11/2026 — D-358/V-390: credencial Claude e guia assistido

Titular autenticou o console e chave específica foi criada/guardada
localmente0600/0700. GET de modelos HTTP200/14, sem inferência/dados CONTAD;
saldo promocionalUS$20,87 observado, sem compra/meio de pagamento novo.
Guia privado0600 com proposta de12 contas/uso retido e consulta dos campos
Tipo/Situação preparado; sem ativação ou novo acesso ERP. Q-08/Q-09/Q-11,
conferência humana e critérios operacionais seguem pendentes.


### 13/11/2026 — D-359/V-391: preparo DE-PARA pelo catálogo retido

Autorização genérica recebida; lote privado3 projeções técnicas/12 candidatas
preparado e teto numérico R$0,10 apresentado. Correção1af4937/PR16 permite
sugerir sem criar contas; regras ainda exigem plano confirmado.70 SQLite/
41 PostgreSQL e candidata local725 hashes/dois arquivos aprovados. CI
43453526955 em execução; sem inferência, merge/deploy, nova coleta ou MSI.


### 13/11/2026 — D-359/V-392: backend88 e tentativa única IA

PR16/1af4937 integrado em8a3a533; CI integral2183SQLite/2218PG/110Windows
aprovado após repetição isolada da falha de janela. Backend88/725 hashes/
secret store/saúde e14 grupos protegidos antes/depois da inferência
conferidos com limites emV-392. Uma chamadaHTTP200/973entrada/420saída,
sem sugestões; lote unknown e reserva10centavos mantidos, política restaurada
e uso externo desabilitado. Consumo estimadoUS$0,0003073, sem compra.
Correção de configuração/metadata em preparo; outra inferência exige nova
aprovação. Sem MSI/coleta/contas/regras/ERP ou aceite.


### 13/11/2026 — D-359/V-393: correção Haiku sem nova chamada

Fonte dea3868/PR17/CI43462110728 iniciado;52 SQLite/53 PostgreSQL, Ruff/
MyPy e candidata local725 hashes aprovados. Correção controla raciocínio
apenas na classificação curta e preserva usage da resposta vazia. Espera
do teste Windows agora verifica readiness por até20s, sem mudar a aplicação.
Payload corrigido privado preparado, sem nova inferência/autorização ou
deploy. Produção88 permanece com política externa desabilitada.


### 13/11/2026 — D-359/V-394: correção publicada, nova chamada não executada

PR17/dea3868 integrado em7bd1bd5, CI integral2190SQLite/2225PG/110Windows
aprovado. Backend89/725 hashes/saúde e14 grupos protegidos conferidos,
sem recursos/migração/MSI novos. Novo lotev2 prepared por hash634fa811…,
primeiro unknown/reserva/custo preservados, política externa desabilitada.
Proposta de outra única chamada atéR$0,10 adicionais pronta para resposta
humana; nenhuma inferência nova executada. Demais gates seguem próprios.


### 13/11/2026 — D-359/V-395: segunda chamada concluída e revisão preparada

Após autorização específica de mais uma chamada por até R$0,10, lotev2
bf56d148-f1f6-42c3-a604-338b1972cfa7 succeeded: duas sugestões/três casos,
HTTP200/972entrada/58saída/zero cache. Consumo estimado desta chamada
US$0,0001262, total das duas US$0,0004335 em créditos, sem compra/retry.
Primeiro unknown e duas reservas preservados; conferência READ ONLY provou
somente duas egressões, política central/escritório desabilitados e aprovação
revogada. Executor voltou a ALLOW_NEW_INFERENCE=False.
Ficha privada0600 dos três casos/históricos originais entregue, SHA925e5799…a243309;
envoltório de evidência não pronto para criar regras.14 grupos protegidos,
bancos/migrações e oficial preservados, worker respondeu; zero contas/regras
ou novas fontes ERP. Revisão contábil/ativação separada e demais quatro
frentes/cobertura/aceite ainda pendentes; Q-47 permanece adiado.


### 13/11/2026 — D-356/V-396: descoberta financeira e amostra de aceite

PR18/c8147ba: sonda de códigos/contagens das empresas A e análise offline,
sem valores/nomes/documentos ou criação de contas/jobs.70 testes novos/102
com regressão local, Ruff/MyPy e22 cenários Windows específicos aprovados;
CI43473250820 integral em execução. HTTPS/hashb33cc662…1d546f8 conferidos e
comando comentado entregue para execução local após timeout AnyDesk-10005.
Amostra real f0429066…3280:163 fatos distintos congelados por identidade/hash,
referência humana vazia e previsões ocultas; ficha/pacote0600 entregues.
Zero revisados; faltam no mínimo37 fatos adicionais, sem precisão/aceite
atribuídos.14 grupos protegidos/endpoints/migrações preservados. Backend89/
1.0.10, IA desabilitada e adiamentos Q-47/C01/C02 mantidos; sem compra,
inferência, nova coleta financeira ou intervenção no ERP.


### 13/11/2026 — D-356/V-397: retorno real da cobertura e complemento de contas

Perfil70728bytes/SHA21136b2a…9e1231 conferido,146 códigos A coincidentes
com o cadastro no backend READ ONLY.94566 linhas contábeis agregadas em242
grupos de09/10-2026,32 empresas sem linhas,14 sem parâmetros e120 cadastros
de caixa sem referência bancária. Fonte/análise/matriz privadas0600 entregues;
nenhum valor financeiro, conta, job ou regra criado. CI inicial43473250820
integral aprovado,2260SQLite/2295PG e três builds. Complemento de contas
configuradas pela chave declarada do catálogo, fonte2df61a8 no PR18, com80
local/115 regressão, Ruff/MyPy e HTTPS/hash conferidos; CI43475605920 iniciado.
Aguardará Windows específico antes da execução local. Backend89/1.0.10,
amostra163 ainda sem revisão, IA desabilitada e adiamentos preservados.


### 13/11/2026 — D-356/V-398:43 contas configuradas e ficha guiada

Retorno21668bytes/SHA99c90475…16d01cfa conferido,43 contas em11 empresas e
135 sem essa configuração. Todas correspondem à chave do catálogo, flags
A/A literais; configurações146 idênticas entre perfis. Piloto212/8 ausente
dessa lista e preservado, sem nova pergunta de banco/instalação. Fonte/análise
0600 guardadas, nomes já retidos recuperados READ ONLY e ficha guiada43 casos
entregue, SHAbd8b1e3b…05a9ba86, sem revisão humana/contas/jobs/regras.
CI43475605920:2270SQLite/2305PG/163 subtestes/três builds e30 cenários
Windows específicos aprovados; upgrade/empacotamento Windows integral ainda
termina. Revisão contábil real solicitada; valor/coleta, títulos, IA revisada,
Q-47 adiado e200/95%/demais D-73 permanecem abertos. Produção89/1.0.10 mantida.


Fechamento V-398: CI integral43475605920/110Windows e30 cenários aprovados;
PR18 integrado em1b85ed9, árvore final idêntica à fonte/merge de teste e
oito arquivos efetivos sobre a main anterior. Sem deploy/MSI novo, memória
ou dado privado no Git. Esclarecida a revisão na ficha privada; nenhuma
confirmação contábil foi recebida. Demais gates permanecem abertos.


### D-360/V-399 — Uso operacional no aplicativo, 13/11/2026

- [x] Inspecionar sessão CONTAD autenticada e identificar desvio para classificação sem plano.
- [x] Preparar conferência de extrato/Razão no início, revisão de registros existentes, relatório e retorno, sem ficha externa como porta de entrada.
- [x] Validar confirmação/desfazer/CSV em dados sintéticos e isolamento/papéis na regressão local.
- [ ] Concluir CI integral da candidata exata, implantação compatível e prova autenticada da interface publicada.
- [ ] Manter revisão humana real, carteira ampliada, títulos/saldos/banco, DE-PARA revisado e critérios D-73 como pendências próprias.

Candidata2a5ddfc/PR19, CI43487952368 em execução; release89 ainda vigente.
Sem novo consumo IA, agente ou importação Domínio. D-360 altera prioridade
da entrega, não cria homologação ou decisão em nome da contadora.


Complemento V-399: CI43487952368 aprovou2280 testes/169 subtestes, mas falhou
na regra D-277 de prosa sob títulos;37 skips. Dois textos removidos e dados/
período mantidos sem explicação sob o título.13 testes de conferência+copy
aprovados em68,01s. Fonte final451e129/CI43489092702 em execução. Imagem
finala6a8660c47da/729 hashes SHA6c34c72bdc7b409c7c42d88685ca24947b5a9846ebf33764ffaa37864c269cfa,
configuração/camadas89 preservadas e724 arquivos rastreados conferidos contra
a fonte após normalizar finais de linha. Sem mudança de dependências/agente.
QA final confirmou documento DOC-0/fonte, confirmar e desfazer, sem plano de contas
ativo; desktop e390px sem overflow e zero erros de console. Prévia
real anterior à implantação:163 extrato/163 Razão,163 pendentes/zero plano,
relatório1,516s e três avisos de cobertura. Isso é leitura limitada do piloto,
não desempenho D-73 nem comprovação de saldo/cobertura integral. Produção89
continua preservada enquanto CI final termina.


Fechamento V-399 — entrega operacional publicada às19:28UTC de13/11/2026.
CI43489092702/fonte451e129 aprovado integralmente:2281 SQLite/37 skips/
169 subtestes em379,93s;2316 PostgreSQL/2 skips/169 subtestes em491,70s;
110 Windows/zero skips, diagnóstico ODBC e instalação/upgrade descartáveis,
três imagens. PR19 integrado em12f6f561372dea55bfb529a74bb628e4121c3274 às19:27:17UTC,
mesma árvore62654f132569561a975c7c923a0993702c153a29 da fonte validada.
Os dois CIs anteriores falhos permanecem registrados, sem ampliar baseline.

Backend90 complete, imagem a6a8660c47da360099e7f676877947d6ae0751869c40a0c53c44c77f7a7206cb;
729 hashes SHA6c34c72bdc7b409c7c42d88685ca24947b5a9846ebf33764ffaa37864c269cfa
conferidos em web891e63ef665e58 e worker1857691da097e8, inclusive rota e CSS
manifestado. Configuração da aplicação idêntica; mesmas três máquinas,
capacidade, comandos, serviços e volumes. Só imagem/metadados de release
mudaram nos dois processos; legado287e35db920e48 continua parado/intacto.
Release command e readiness banco/cache aprovados; worker responde ao ping.
Nenhum novo MSI publicado/instalado, agente oficial1.0.10 preservado.

Sessão real CONTAD permaneceu autenticada. CUA/Playwright verificou ação
principal Abrir conferência, página163 extrato/163 Razão,50 movimentos por
página/quatro páginas, revisão de registro existente sem formulário de nova
escrituração e botão de confirmação habilitado. Primeiro movimento tem duas
opções; nenhuma correspondência foi confirmada pelo executor. CSV real baixado e
conferido com163 linhas bank e163 ledger, cópia privada em Downloads.
Após download houve referência de nó obsoleta na automação; árvore completa
atualizada permitiu abrir a revisão normalmente. Não foi erro de aplicação.
Retorno à conferência aprovado, zero erros de console e viewport real330px
sem overflow. Aba foi deixada aberta como entrega para a cliente.

Leitura limitada do contexto real:1,098s/0,102s/0,196s,163+163 registros,
zero confirmados/contas contábeis/exportações. Nas50 linhas visíveis48 possuem
uma candidata exata e duas possuem duas; são sugestões sem revisão humana.
Não são métricas de classificação95%,200 fatos aceitos, cobertura de toda a
carteira ou desempenho de todas as empresas.14 grupos protegidos, endpoints/
versões/tips dos dois bancos e mesmo oficial conferidos inalterados após a
implantação/consulta. Heartbeat19:29:55UTC. Recibos/política IA idênticos,
zero novo consumo, política desabilitada e aprovação revogada preservadas.

Artefatos privados0600: CONTAD-comecar-a-usar-2026-11-13.txt,
CONTAD-relatorio-conferencia-2026-11-13.csv, CONTAD-conciliacao-publicada-2026-11-13.png,
imagens de ensaio desktop/mobile e recibo da entrega, em Downloads deste Mac.
Nenhum relatório, dado financeiro, imagem privada ou memória local publicado
no Git. Guia genérico atualizado em docs/pt-BR/contad-conciliacao.md.

Concluído o percurso técnico para uso assistido da conta piloto já carregada,
sem ficha43 como condição geral. Não concluir os cinco pontos integrais:
carteira ampliada, títulos/baixas/saldos/banco, revisão/ativação DE-PARA,
200 fatos revisados/95%, medições representativas/recuperação, treinamento e
aceite reais continuam pendentes. Q-47/C01/C02 seguem adiados pelo responsável.


## 13/11/2026 — D-361/V-400, sete pontos autônomos

Fonteff3bac3 em checkout isolado/PR20, CI43498802673 em execução. Corrigidos
vínculos imutáveis do aceite;69+2 testes financeiros e11 do percurso aprovados.
Ensaio PostgreSQL sintético195 tabelas/1objeto/restore1,283s e9 guardas; fontes
reais offline163+163 e saldos iguais, relatórios1,17–1,63s. Guia/ficha de
treinamento prontos, nenhum treino/aceite humano realizado. Memória, checklist
e limites emV-400 atualizados; demais dados/alterações locais preservados.
Produção90 preservada até CI. Sem novaIA, coleta, regra, conta, importaçãoERP
ou mensagem. Q-28/Q-46/D-73 continuam; Q-47/C01/C02 adiados.


Fechamento D-361/V-400: PR20/main1f8d9c5 e release91 publicados após CI integral
2297SQLite/2332PostgreSQL/110Windows e três imagens.729 hashes/14 grupos e
configuração final preservados; máquina legada foi restaurada exatamente após
Fly atualizar sua imagem/metadados, permanecendo parada. Readiness/pingworker
e ficha163 READ ONLY aprovados, zero revisões humanas. MetadadosTigris atuais
conferidos com limites; RPO/recuperação real não encerrados. Ficha91/recibo e
resultado privados emDownloads; fonte em checkoutisolado. Sete pontos permanecem
com suas dependências humanas/externas, descritas emV-400, sem bloqueio concluído.


## 16/11/2026 — D-362/V-401, entrega assistida do piloto

Plano de uso assistido aprovado; decisão registrada antes da execução.
Preparados roteiro/ficha/recibo privados, guia canônico atualizado com
instruções da árvore publicada.11 testes do percurso aprovados na análise
anterior deste chat; readiness atual200/banco/cache ok. Sessão existente
reautenticada pelo humano e piloto163+163 aberto no Chrome.

Confirmação humana de exercício observada; responsável esclareceu que não
foi revisão das fontes reais. Filtro mostra1 conferido/162 pendentes.
Desfazer aberto para execução pela operadora; relatório de hoje ainda sem
prova. Treinamento completo, correção/relatório e primeira operação real
permanecem pendentes nesta anotação; não há aceite D-73. Sem código/deploy,
MSI, IA, importaçãoERP ou mensagens; alterações locais preservadas.


Fechamento D-362/V-401: exercício desfeito e nova confirmação humana observados
às09:48, histórico preservado; resumo1 conferido/162 pendentes. Revisão real
foi declarada pelo responsável, nota“documento” continua genérica. Executor
baixou e conferiu CSV163+163/uma alocação em cada lado, guardado0600 na pasta
privada da entrega. Não atribuir esse download à cliente. Roteiro/ficha/resultado/
recibo prontos; checklists, plano, pendências e validações atualizados.
Treinamento completo depende de referência auditável, download autônomo e
explicação do CSV; nenhum aceite formal ou conclusão D-73. Sem código/deploy,
consumo, coletaERP ou mensagem; alterações anteriores preservadas.


### 16/11/2026 — Pré-cadastro das demais contas preparado (D-365/V-404)

43 candidatas/11 empresas identificadas nos perfis existentes, sem dados
bancários/revisões completos. Implementadas persistência separada, importação
atômica e revisão pela cliente; carteira aponta o próximo passo. Pré-cadastro
não cria fonte financeira ou conta utilizável. Validação local/QA em andamento;
CI/publicação/importação real ainda pendentes. Fontes privadas e piloto preservados.


### 16/11/2026 — Contas pré-cadastradas na release94 (D-365/V-404)

CI43895994663 aprovado, PR23/main055a0db com árvore idêntica; migração0083
conferida nos dois aliases e imagem748 hashes igual em web/worker. Mesma
infraestrutura, legado parado, saúde/assets/worker aprovados. Prévia real
146/43/11 conferida;43 candidatas pendentes importadas, um evento técnico
com ator nulo; replay criou zero.14 grupos anteriores e piloto163/163 intactos.
Cliente dispõe de lista/detalhe para informar banco/referência/nome/direção
com prova; nenhuma validação humana atribuída.134 demais empresas sem
candidata identificada nas fontes. Ficha existente e guia atualizados.
Navegador estava em uso e não foi alterado; interface ensaiada com dados
sintéticos, produção conferida READ ONLY no servidor. Demais gates abertos.


### 16/11/2026 — D-367/V-406: fechar uso da cliente em títulos/baixas

Checkout isolado da95, fontes reais preservadas. Construído percurso semCLI
e revisão DE-PARA sem novas chamadas. Corrigidos capacidade global, revisão
cumulativa, restauração da fotografia vigente, rollback de fontes e ativação
de regras concorrente/auditada. PostgreSQL238+3focados e QA sintético passaram;
0085 ensaiada no runtime95. CI/publicação final seguem antes da entrega.


### 16/11/2026 — D-367/V-406 publicado, release96

PR25 integrado após CI43925999340; árvore exata e imagem verificadas.0085
aplicada nos dois recorders; web/worker preservam capacidade/configuração,
legado parado.15 grupos protegidos idênticos, saúde/worker/assets e leitura
do novo percurso aprovados. Entrega técnica encerrada; somente dependências
reais de fontes, revisão humana e itens adiados permanecem. Backup não foi
usado como bloqueio. Evidências e limites completos em V-406.


### 16/11/2026 — Esclarecimento da autonomia extrato × Domínio (V-406)

Conferido o código publicado: formatos limitados a OFX/QFX/CSV/XLSX/PDF;
upload não aciona coleta do Razão. Registrada lacuna técnica de solicitação
e acompanhamento pela interface, separada das validações da cliente.
Somente leitura; nenhuma nova captura ERP ou alteração de runtime.


### 16/11/2026 — D-368/V-407: extrato e coleta mensal pela interface

Implementação em checkout isolado da96, preservando raiz suja. Após testes/QA e correções das tabelas móveis, CI43937515442 aprovou84e62cb; PR26 integrado como17660ea com árvore idêntica. Pacote1.0.11 publicado a partir do artefato Windows testado. Hub0086/intelligence0040 aplicadas e backend97 publicado só nas duas máquinas existentes, com dois parâmetros do canal do agente.

Web/worker,787 hashes,12 assets, saúde e15 grupos de dados anteriores verificados. Carteira:146 empresas,43 candidatas/11 empresas,134 sem candidata; piloto163+163 preservado. Leitura de acesso/reutilização do vínculo do piloto sem gravação aprovada. Agente oficial real ainda informa automatic_counts=false; nenhuma coleta financeira nova foi solicitada.

Responsável sem acesso ao SVAPL02 hoje; não repetir pedido. Atualização e primeira coleta real pendentes de acesso. Registrada lacuna técnica adicional: títulos de outras empresas/períodos ainda precisam de captura generalizada/autônoma; a interface de revisão D-367 não equivale a essa coleta. Dados de contas, plano, semântica, DE-PARA e aceite permanecem humanos; Q-47/C01/C02 adiados. Backup fora da prioridade.


### 16/11/2026 — D-369/V-408: ampliar a captura de títulos e baixas

Pedido explícito de implementar/publicar. Checkout isolado da97, controles/alterações locais preservados. Contrato v2 mantém consultas fixas e amplia empresa/competência sem contagens humanas; captura por empresa não cria vínculo bancário. Registro de captura separado protege rollback97. Revisão financeira posterior mantém capacidade global da baixa entre contas. Acesso ao servidor indisponível hoje; sem nova solicitação de acesso.


**Fechamento D-369/V-408 —16/11/2026:** release98/PR27 e agente1.0.12 publicados após CI43949218680; fonte integrada/testada com árvore idêntica. Migração0041,796 hashes/14 assets, saúde/worker e15 grupos protegidos verificados. Prévia somente leitura146×12 aprovada, incluindo empresas sem conta; fonte v1 intacta e zero novas coletas/normalizações/decisões de produção. A captura fora do piloto está implementada pela tela. Resta tecnicamente aplicar1.0.12 no SVAPL02 e comprovar recepção real, quando houver acesso. Dados, vínculos, semântica e regras reais permanecem humanos; Q-47/C01/C02 adiados e backup fora da prioridade. Pacote único substitui1.0.11 pendente; não refazer pareamento/DSN nem pedir acesso novamente hoje.


### 17/11/2026 — Análise de prontidão para testes da cliente (D-370/V-409)

Pedido de análise completa atendido com auditoria documental, três revisões
paralelas, código exato da release98 e novas validações. Checkout principal
b65dfe7 e alterações anteriores preservados; fonte auditada32bc89d/tree1cc5f9c
em worktree isolado, sem mudança de aplicação.

Produção somente leitura às08:53BRT: web/worker796 hashes exatos, site/login,
banco/cache e ping do worker aprovados.146 empresas/uma conta/43 candidatas
pendentes; agente com heartbeat recente ainda sem capacidades das novas
coletas. PR27/CI43949218680 e artefatos1.0.12 reconferidos; sem instalação ou
nova consultaERP. Atualização1.0.12 e recepção real continuam pendência técnica.

SQLite3046/53 skips e PostgreSQL3098/um skip,181 subtestes em cada base,
aprovados; .NET149/três Windows reservados e checks Django/migrações/Ruff
aprovados. SmokePlaywright28+3 navegação/teclado, somente sintético, sem erros;
92 arquivos anteriores preservados. Container de teste, servidor e navegador
próprios encerrados. Nenhum recurso alheio foi parado.

P2 reproduzido: histórico do Razão corta20 pedidos antes de filtrar competência,
escondendo pedidos anteriores sem apagar dados. Sem correção nesta análise.
Cadência de um job por tipo/ciclo com pausa1min limita lote grande; estimativa
estrutural de29h para1752 títulos não é benchmark real. Parecer e roteiro
consolidados no documento canônico de pendências, plano e checklists atualizados.

Piloto retido pode iniciar testes hoje. Autonomia da carteira, revisões humanas,
amostra/métricas/recuperação e aceite integral continuam abertos; Q-47/C01/C02
adiados e backup fora da prioridade do início dos testes. Sem deploy, chamadaIA,
mensagem, alteração comercial ou decisão contábil em nome da cliente.


## 17/11/2026 — D-372/V-411: preparação publicada e coleta real validada; carteira parcial

- [x] Registrar nova autorização e preservar checkout canônico/alterações existentes.
- [x] Reconciliar fontes146/43 e validar em READ ONLY o piloto/extrato/setembro:163 movimentos, vínculo íntegro e agente conectado.
- [x] Receber complemento cadastral real:43 nomes/classificações comprovados; zero referências bancárias nas tabelas consultadas (17/11,11:28BRT; V-411).
- [x] Preparar 43 fichas com nomes/classificações comprovados, proveniência e lacunas explícitas.
- [ ] Concluir vínculos bancários efetivos das demais empresas com extrato/plano; 145 ainda sem conta operacional.
- [x] Receber novo snapshot automático e comparar ao OFX retido, preservando decisões (17/11,11:00BRT; V-411).
- [x] Fechar evidências, checklist e disponibilidade parcial para testes da cliente (V-411/release 100).

Autoria: única membership habilitada da cliente; pedido de coleta solicitado via URL preenchida ao responsável. Sem emprestar identidade, criar permissões ou declarar aceite contábil. Automação AnyDesk ainda timeout.


**D-372/V-411 — coleta real concluída em17/11 às11:00BRT:** solicitação pela tela autorizada, novo Razão recebido pelo agente1.0.13 e163/163 movimentos compatíveis com o OFX por data/direção/valor, diferença líquida zero. Fontes e decisões anteriores preservadas; dois grupos repetidos e162 movimentos aguardam conferência individual. Preparação das demais empresas permanece em andamento, aguardando complemento cadastral; não declarar carteira integral pronta.

<!-- D372-WINDOWS-CHECKPOINT-2026-11-17 -->
**D-372/V-411 — complemento cadastral preparado:** leitor independente com
37 cenários Windows aprovados no step do CI44101060487; download imutável
e SHA conferidos, comando entregue para execução local no SVAPL02 porque
AnyDesk retorna timeout. Fonte real ainda não recebida; nenhuma conta nova
ativada. A coleta/comparação SURIA está concluída; carteira integral continua
em preparação, sem inferir referências bancárias ou aprovação humana.

<!-- D372-REAL-DETAILS-RECEIVED-2026-11-17 -->
**D-372/V-411 — fonte cadastral real recebida e validada:**146 empresas,
43 candidatas com nomes e catálogo comprovados,120 caixas,zero referências
bancárias/Iceberg. Leitor PR29/CI44101060487 concluído. Preparação imutável das
43 fichas implementada e em validação/publicação; nada ativado automaticamente.
Piloto SURIA segue com coleta real/comparação concluídas. Carteira integral
continua com lacunas bancárias e de vínculo, sem aceite contábil presumido.

<!-- D372-V411-PUBLISHED-2026-11-17 -->
### Fechamento técnico — release 100, 17/11/2026

PR30/main 1b4511ba e CI44106692496 aprovados; migração 0087 aplicada sem alterar
15 grupos protegidos. Imagem/runtime 801 verificados em web/worker, health live/ready,
worker e 14 assets aprovados. Capacidade, legado parado e canal 1.0.13 preservados
após restauração dos dois overrides removidos pelo deploy genérico.

43 complementos aplicados às 12:25 BRT com fonte real validada e autoria técnica;
replay interno/externo zero. Ficha real conferida pela tela, nenhuma confirmação
submetida. Arquivos temporários de origem retirados do servidor. Detalhes e hashes
em V-411; fontes/recibos privados retidos. Não há novo comando Windows necessário.

Cliente pode testar o piloto SURIA e revisar 43 fichas de 11 empresas. Coleta real
163/163 compatível, diferença líquida zero; dois grupos ambíguos e 162 revisões
pendentes. 145 empresas ainda sem conta operacional, devido às lacunas efetivas de
extrato/plano/vínculo bancário. Carteira integral e homologação permanecem abertas.

## 17/11/2026 — D-373/V-412: descoberta completa e preparação em lote

- [x] Registrar autorização e preservar checkout/estado publicado.
- [x] Identificar limitação da descoberta anterior e aprovar contrato completo com proveniência.
- [ ] Validar leitor Windows ampliado e receber fonte real das146 empresas.
- [ ] Preparar catálogo/vínculos em lote com prévia, replay e fatos/ambiguidades explícitos.
- [x] Validar confirmação mínima e acesso por empresa/módulo, UI/UX e Playwright sintéticos; repetir fluxo real após fonte/publicação.
- [ ] Aprovar CI da fonte exata, publicar e conferir dados/runtime/saúde/fluxo real.
- [ ] Registrar cobertura efetiva e lacunas restantes, sem declarar homologação humana.

Primeira tentativa real encerrou em TEXT_CONTRACT; correção do leitor e testes
registrados em V-412. Código local preparado; fonte ampliada e deploy pendentes.

Segunda tentativa: ROW_LIMIT acima de100mil contas. Ensaio confirmouOOM/rollback
sem dadosreais; arquitetura de processamento emfluxo e migração0088quatro tabelas
substituem protótipos anteriores. Ver D-373 e checkpoint de capacidadeV-412.


Checkpoint D-373/V-412 de consistência e memória — terceira tentativa real,
leitor5d62cd3, completou as duas passagens e recusou SOURCE_CHANGED. A seção
divergente não foi informada; não afirmar que somente contagens mudaram.
Manifesto v3 mantém cadastro/chaves idênticos, preserva as duas contagens e
intervalos UTC e permite apenas variação em contagens positivas. Fonte70bb143,
SHA2561cff13a2c964008acffa989d6a15a228669796e069beafb12454395379bc6e86;
107 cenários locais do leitor aprovados. Windows44136610838 e cruzamento dos
ZIPs PowerShell5.1 em andamento; ainda sem quarto comando liberado.

Backend congelado:232 testes aprovados/5 exclusivosPG separados;39 testesv3
PostgreSQL aprovados. Ruff global/MyPy focado aprovados. CI9fc parou em três
apontamentos Ruff somente nos testes SQL; contagem passou a percorrer o cursor
sem montar SQL adicional, mantendo as consultas do leitor;13 testes SQL passaram.
CI integral final permanece pendente. Keyset LIMIT500 no catálogo/LIMIT2 nos
blocos dispensa cursores de servidor; índicePG verificado. Ensaio100mil contas
mais100mil modelos com app ativo/512MiB passou prévia/aplicação/replay/integridade/
ficha, zeroOOM; pico398,6MiB.250mil e gate com fonte real permanecem pendentes.

Migração0088 de QUATRO estruturas ensaiada no runtime100 e PostgreSQL isolado:
prévia sem escrita, duas aliases, replay/retomada, rollback de DDL/recorder e
recusa de divergências aprovados.195 linhas antigas preservadas. Hash migração
7ab588371354697ab3199cbeae468b9756435b9217c9da9fb039cf5541655979;
helper98b49b8a9e0406c26bd9f2be31677ed6a9b9970f4311717102f227fba48d5f45.
Ensaios anteriores de três tabelas e imagens anteriores são superados.
QA ZIP sintético:23 verificaçõesPlaywright, zeroJS; fluxo de banco reaproveitado
no mês novo distingue confirmação humana da observação na fonte. Não houve
fonte completa real recebida, importação real nem deploy: release100 preservada.


Checkpoint final local v3 — Windows44136610838 aprovado,107/107 cenários
(30 positivos/77 recusas), incluindo100.009 contas, ACL e limpeza. Os dois ZIPs
gerados no PowerShell5.1 (leituras idênticas e contagens distintas) passaram no
parser do backend, com override de hash apenas na fixture em memória. Pin de
produto1cff13a2 mantido. Quarto comando, fonte70bb143, enviado ao responsável;
resultado e arquivo real ainda pendentes. QA por navegador com ZIPv3 de
contagens diferentes passou23 verificações, zeroJS; capturas desktop1440 em
contextos novos claro/escuro inspecionadas, browser/servidor próprios encerrados.

Revisão encontrou e corrigiu repetição de source_metadata nos joins de cobertura
do replay: reutiliza-se a instância já validada do lote para todas as empresas.
Isso evita146 cópias do manifesto em memória; três regressões focadas passaram,
incluindo SQL sem join duplicador e identidade da instância. Helper operacional
recebe a mesma correção; novo CI integral/candidata final continuam pendentes.

Reconferência autenticada somente leitura em produção confirmou runtime100
801arquivos/SHA1b09fc44,146empresas/43candidatas/43complementos/uma conta,
agente oficial recente e pontas0087/0041 nas duas aliases. Prévia do runner
0088 exato aprovada sem DDL/recorder: quatro estruturas ausentes, única migração
prevista0088, estado antes/depois idêntico e diretório temporário removido.
Sem aplicação, importação ou deploy; isso não libera a carteira completa.

## 19/11/2026 — D-376/V-416: frentes técnicas sem dependência da cliente

Corrigido o deadlock entre confirmação de Razão e exportação Domínio (trava do
arquivo-fonte deixava de incluir a organização). Reprodução 6/15 falhas antes,
15/15 aprovadas depois; regressão determinística nova. Demais pendências CONTAD
dependem da cliente, do SVAPL02 ou do login Neon do responsável (V-416).
Publicado na release v105 após CI aprovado; produção conferida antes/depois.

## 19/11/2026 — D-377/D-378/V-417: vínculo pelo OFX e amostra D-73 reprodutível

Fonte isolada a partir da main d29f5d7. O OFX da conta passa a pré-preencher banco
e agência/conta no formato que a importação exige (antes, referência digitada à
mão faria o primeiro OFX ser recusado); nada é gravado nem vinculado sozinho.
Comando `select` escolhe fatos D-73 não congelados com semente registrada.
SQLite integral 3.395 aprovados; PostgreSQL 1.356 do recorte; Playwright 11
verificações. Medição real de retomada em produção recusada pela permissão da
sessão (script pronto). Não publicado. Pendências e roteiros em
docs/pt-BR/contad-pendencias-2026-11-19.md.

## 19/11/2026 — V-418: release v106 e retomada medida

PR #38 (vínculo pelo OFX D-377 e amostra D-73 reprodutível D-378) publicado na
release v106 após CI; produção conferida antes/depois. Retomada técnica medida em
produção: após os reinícios de hoje o agente voltou em ~62 s, zero perda em 72 h.
Restauração do banco, amostra de 200 e aceite continuam pendentes (V-418).

## 19/11/2026 — D-380/V-419: exportação Domínio na release v107

Exportação pelo leiaute oficial do Importador do Domínio (conjunto 19), contas de
contrapartida pelo plano Domínio da empresa e comando de liberação publicados na
v107 com a prévia liberada para a CONTAD. Falta o teste de importação no Domínio
pela CONTAD; depois a CICA registra a homologação e a exportação definitiva abre.

## 20/11/2026 — V-428: roteiro do teste de importação no Domínio

Roteiro da chamada de teste com a CONTAD (`docs/pt-BR/contad-teste-importacao-dominio.md`):
preparação, geração e aprovação dos lançamentos, prévia, importação no Importador
(conjunto 19), conferência, registro da liberação e o que fazer em caso de erro.
Guia e pendências corrigidos para o nome atual da tela (*Arquivos e histórico →
Prévia para conferência*). O envio de extrato em um passo já estava em produção
(D-384–D-388, v108–v112); o rascunho antigo sem commit foi preservado e não retomado.

## 20/11/2026 — D-389/V-429/V-430: saldos pelo OFX e telas da v113

O relatório de conferência passa a mostrar saldo inicial e final do banco também para
OFX, a partir do saldo final informado no próprio arquivo, só quando o arquivo comprova
a cobertura; conferido contra o PDF Sicredi do mesmo mês (saldos iguais). Suíte SQLite
completa aprovada. Telas da conciliação reabertas em produção (1366/375 px, só leitura):
sem transbordo, sobreposição ou texto cortado; atalhos secundários com 39 px anotados.
Não publicado: merge/deploy aguardam autorização.

## 20/11/2026 — V-431: release v114 (saldos do banco pelo OFX)

D-389 publicada na release v114 após CI aprovada e merge (`6bd9e52`). Imagem OCI com os
dois arquivos alterados sobre a v113; produção conferida antes e depois. O relatório da
SURIA passou a mostrar os saldos do banco calculados pelo OFX.

## 20/11/2026 — V-432: empresas sem conta de banco no plano

129 das 146 empresas já oferecem a conta do banco na importação. As empresas 55, 252 e 264
têm plano, mas só Caixa em Disponibilidades, sem conta de bancos; 14 não têm plano. Depende
da CONTAD criar a conta no Domínio ou confirmar outra forma de escrituração.

## 20/11/2026 — D-390/V-433: precisão D-73 pelas confirmações automáticas

A amostra D-378 não mediria nada na CONTAD (nenhum movimento classificado por regra). Por
decisão do responsável, a precisão D-73 passa a ser medida nas confirmações automáticas D-388:
a proprietária confere, desfaz as erradas e registra a revisão na conferência do extrato; o
comando `auto_confirmation_acceptance` calcula mantidas/revisadas (mínimo 200, 95%).
Implementado e testado; publicação pendente de autorização.

## 20/11/2026 — V-434: release v115 (revisão das confirmações automáticas)

D-390 publicada na release v115 após CI aprovada. A conferência da SURIA mostra as 159
confirmações automáticas aguardando a revisão da proprietária. O merge entrou antes do fim da
CI por falha no comando de espera; o deploy esperou a CI aprovar.

## 21/11/2026 — D-391/V-435: DE-PARA pelo Razão

O DE-PARA passa a ser sugerido pelas contrapartidas que a própria CONTAD escriturou no Razão,
só com evidência repetida e unânime e sem casar outra conta no histórico. Na SURIA, 14 regras
cobririam 137 de 153 movimentos. A proprietária revisa e ativa cada regra na tela “Sugestões pelo
Razão”. IA fica como segunda opinião, bloqueada até chave/limites e nova autorização de envio.

## 22/11/2026 — V-436: release v116 e 14 sugestões DE-PARA da SURIA

D-391 publicada na release v116. As 14 regras sugeridas pelo Razão da SURIA foram criadas em
rascunho, nenhuma ativa; a proprietária revisa e ativa em *Revisar DE-PARA → Sugestões pelo Razão*.

## 22/11/2026 — D-392/V-437: DE-PARA automático para todas as contas

As sugestões pelo Razão passam a ser recalculadas sozinhas sempre que pares extrato × Razão são
confirmados em qualquer conta, e rascunhos sem evidência são retirados. Regras continuam sendo
ativadas só por pessoa. Pendente: publicação e rodar `create-all` uma vez.

## 22/11/2026 — V-438: release v117 (DE-PARA automático)

D-392 publicada na release v117; `create-all` rodado (1 conta, nada novo). O teste dependente do
relógio `test_only_recent_official_can_change[change5]` falhou em duas CIs seguidas e precisou de
reexecução: correção pendente.

## 22/11/2026 — V-439: teste instável do relógio corrigido

O teste que falhava quando a CI passava de 6 minutos calculava os horários na coleta; agora calcula
na execução. Só teste; sem deploy.

## 21–22/10/2026 — Contraprova, sucessor do Tax Envel (D-300 a D-302, V-300)

- **21/10:** decisões D-300 (incorporação como módulo, nome, fontes e chave de acesso em claro), D-301 (regras padrão de conferência) e D-302 (retenção: 24 h para arquivos, 90 dias para resultado) registradas antes do comportamento; Q-46 (regras fiscais) e Q-47 (contrato do Domínio) abertas; PC-32 e a etapa 15 criados. Motor em Python puro com dinheiro em centavos, leitura em fluxo e geradores sintéticos.
- **22/10:** módulo Django (`/app/contraprova/`, grupo Fiscal): fila com arrendamento, recuperador e purga no Beat, quatro ferramentas, telas no padrão da CICA, downloads XLSX, CSV e TXT, migração de dados que preserva o escritório só-NFS-e. Lado servidor da consulta de UF ao Domínio (`/api/agent/v2/contraprova/`) e agente Windows (contrato `fiscal_counterparts.v1`, binder de parâmetros, `ContraprovaProcessor`) atrás de `CONTRAPROVA_AGENT_ENABLED` desligado.
- Regressão completa: 1.869 testes; cobertura do pacote 97,6%. Sem deploy, sem commit, módulo fora do cadastro e da demonstração. Próximo passo: Q-46, Q-47 e o ensaio do agente na base real (etapa 12).
- **20/11:** produto vendável, épicos E0 e E1 (D-303 a D-309, V-301). Spec e plano em `docs/specs/`. Guarda do legado (`test_legacy_contract`, `test_migration_safety`, `legacy_snapshot`), migração 0078 só aditiva, coleta por procuração com e-CNPJ do escritório (`nfse_procuracao.py`, fila própria atrás de `NFSE_PROCURACAO_SYNC_ENABLED` desligada), tela Procurações, pedido por e-mail por clique, escritório novo nasce em modo `procuracao`. Sem deploy, sem commit, sem chamada ao ADN real. Próximo passo: aprovação do plano para E2 a E9, piloto real da procuração e decisão de capacidade do worker (custo).
- **20/11 (E2 a E8, plano aprovado):** E2 carteira por planilha, passos do assistente com fato verdadeiro e Turnstile desligado até haver chave (D-310, D-311, V-302). E3 cobrança automática por Asaas só para contrato convertido por autoatendimento, carência de 7 dias e somente leitura por D-79, limites de plano por raiz de CNPJ, página de assinatura (D-312, D-313, V-303; Q-48). E4 exportação do escritório, retenção da carteira, `product_readiness`, termos alinhados a D-192 (D-314, V-304; Q-49). E5 alarmes da coleta e prova de carga, que achou 205 consultas para 200 empresas (D-315). E6 telas em 768 px e foco (V-305). E8 portão de qualidade e proposta de CI sem editar o workflow (D-316, `docs/ci-proposta.md`). E7 só especificação (`docs/specs/modulos-pacote-fiscal.md`). E9: proposta de preços e minutas em `docs/comercial/` e `docs/legal/` (não aprovadas). Sem deploy, sem commit, sem chamada ao Asaas nem ao ADN reais. Próximo passo: aprovar a grade de preços, sandbox Asaas, Q-48 e Q-49, e o piloto da procuração.
- **21/11 (MCP do Domínio, Fase 1 núcleo, gate 1 aprovado):** pacote `dominio-mcp/` (M0 a M8), decisões D-317 a D-328 e provas V-308 a V-310. Servidor MCP somente leitura por stdio (L0 conhecimento, quatro rotinas L1 e consulta estruturada L2), provado no banco real: pack em 21 a 33 s, cancelamento com término confirmado, `movimento_fiscal` igual a uma agregação L2 independente. Recuperação do esquema (A3) **não atendida** (top-1 de 50% contra a meta de 70%). Revisão adversarial do Codex em duas rodadas: 18 achados reproduzidos por teste e corrigidos (texto livre passou a só ler). Nenhum cliente real testado, sem deploy, sem commit. Próximo passo: gate 2 (aprovar o diff), decisão do dono sobre o aceite do catálogo, janela de carga e lote da contadora.
- **23/11 (MCP do Domínio, Fase 1b):** por autorização do responsável (D-330) entraram os três incrementos: L3 como SQL em gramática mínima **traduzido** para a consulta L2 (herda toda a política; 100 ataques recusados, só perfil `local` com `raw_sql`, checado no registro e no despacho), HTTP só em loopback com `Host` fixo, recusa de `Origin` e token de 256 bits, e o pacote `.mcpb` (Windows x64, Python 3.12) instalado numa pasta nova com venv vazio e conversando com um cliente MCP real; a prova achou o defeito do `pywintypes` fora do `PYTHONPATH`. 835 testes e 20 vivos passam (V-312). Sem push, merge nem deploy; o `.mcpb` ainda não foi instalado no Claude Desktop (teste manual), e a Fase 2 segue sem spec revisada nem custo aprovado.
- **23/11 (MCP do Domínio, Fase 2, gateway OAuth):** pedido "continua a fase 2" (sem custo, sem envio). Entrou o gateway MCP externo atrás de `MCP_GATEWAY_ENABLED` desligado (D-333, V-314): `django-oauth-toolkit` 3.4.1, app `apps/mcpgateway`, endpoint `/mcp` com seis leituras do Hub, consentimento com escritório por pessoa e cliente. O Codex recusou a revisão duas vezes; um revisor Claude independente achou 20 itens e os confirmados foram corrigidos com teste vermelho primeiro. Falta: ferramentas do Domínio no endpoint (fila e agente), tela de conectores, `cleartokens` agendado, teste com Claude e ChatGPT reais e ligar em produção (OK explícito).

## 10/12/2026 — D-492/V-564: francesinha com tarifas e custas

- [x] Reproduzir a recusa da francesinha de novembro da SURIA e registrar a D-492.
- [x] Separar débitos dos títulos no leitor, com testes e conferência nos PDFs reais de agosto, outubro e novembro.
- [ ] Publicar e conferir o passo 3 de novembro em produção.

## 10/12/2026 — D-493 a D-497/V-565: nova ordem do mês pedida pela CONTAD

- [x] Transcrever a reunião, ler os arquivos da cliente e aprovar o plano (fases 1 a 4; fase 5 pendente, P-493).
- [x] Registrar D-493 a D-497 antes do código.
- [x] Leiaute de lote com separador; extrato do banco prevalece; leitor da CEF; aba CAIXA; quadro de extratos do mês;
  arquivo sem o Razão com cobertura; vários OFX num envio; anexos do passo 3 mais estáveis.
- [ ] Itens não entregues listados na etapa 09 (D-493 item 3, cruzamento entre extratos, saldo do Caixa, 6110).
- [x] Publicado na v210; novembro da SURIA refeito em produção pelo OFX do Sicredi, com ensaio desfeito antes
  (149 itens do Domínio substituídos, V-566).

## 10/12/2026 — V-567: itens pendentes da nova ordem do mês (D-493, D-495)

- [x] “Já no Domínio” no passo 3, levado ao arquivo por escolha da contadora.
- [x] Passo 3 cruza os extratos importados de todas as contas do mês; cada conta põe no arquivo pela própria página.
- [x] Saldo da aba CAIXA conferido linha a linha; saque do banco × entrada do Caixa como transferência.
- [ ] D-496 (6110) à espera do leiaute oficial; fase 5 (P-493) fora desta entrega.
- [x] Extratos da CEF (3) e do Caixa (14) de novembro da SURIA importados em produção, com ensaio antes (V-568).

## 11/12/2026 — D-498/V-569: o que faltava das fases 1 a 4

- [x] Registrar a D-498 antes do código.
- [x] Quadro do mês com saldos e ações (retirar, voltar, substituir); conta nova pelo OFX na tela; aplicação como
  extrato; anexos do passo 3 guardados no navegador; busca da posição em segundo plano.
- [x] Testes novos e telas conferidas no navegador em desktop e celular, com recarga no meio do anexo.
- [x] Publicado na v212; aplicação de novembro da SURIA importada em produção, com ensaio antes (39 movimentos, V-569).
- [ ] D-496 (6110) à espera do leiaute oficial; fase 5 (P-493) fora desta entrega; passo 3 de novembro pela tela
  com a sessão da contadora.

## 11/12/2026 — D-499/V-570: centro de custo (6110) pelo leiaute oficial do Domínio

- [x] Ler o leiaute oficial (Central de Soluções do Domínio, solução 672): 6000, 6100 e 6110.
- [x] Registrar a D-499 e emitir o 6110 depois do 6100 quando o lançamento tem centro de custo.
- [x] Testes do leiaute; arquivo sem centro de custo igual ao de antes.
- [ ] Importação de um arquivo com 6110 no Domínio pela contadora.

## 11/12/2026 — D-500/V-571: fase 5, posição de títulos gerada pela CICA e conciliação de clientes e fornecedores

- [x] D-500 registrada antes do código. Fecha a P-493 com as escolhas do responsável:
  - notas do mês pelo agente;
  - conciliação título a título com o Domínio.
- [x] Contrato `contracts/notes/` e agente 1.0.16. A fila só entrega as notas a quem anuncia 1.0.16.
- [x] O passo 3 usa:
  - abertura gerada pela CICA no mês anterior, ou a do Domínio no primeiro mês;
  - as notas do mês;
  - gravação da posição final.
- [x] Quadro "Clientes e fornecedores no fim do mês" conferido no computador e no celular.
- [x] Servidor v214; CI 48839081384 verde; release `agent-v1.0.16` publicada (V-571).
- [x] Agente 1.0.16 instalado no SVAPL02 pelo SSH, a pedido do responsável (V-571).
- [x] Notas de novembro lidas no Domínio real pelo SSH e passo 3 de novembro da SURIA gravado sem autor (V-573).
- [ ] Leitura das notas pelo agente a partir da fila: alguém da CONTAD clica em "Buscar posição de títulos do Domínio".

### 12/12/2026 — D-502/V-575: ajustes de tela do passo 3

- [x] Revisão em produção das telas de novembro da SURIA (V-574) e correção da avaliação errada do "Já no Domínio".
- [x] Saldo zero do OFX, origem da planilha, ordem e sinal dos valores, atalhos e layout publicados (v216) e conferidos
  em computador, tela média e celular.


### 13/12/2026 — D-503/V-576: SURIA apagada em produção para importar do zero

- [x] D-503 registrada antes da execução, com o critério da D-472 confirmado pelo responsável.
- [x] Levantamento só leitura, ensaio revertido e exclusão de 3.877 registros da empresa 212; empresa, plano,
  descoberta e auditoria preservados (V-576).
- [x] Cópia privada em Downloads conferida por sha256.
- [ ] Nova importação dos arquivos da SURIA pela tela, pelo responsável.

### 13/12/2026 — D-504/V-577: conta do plano sem banco e agência

- [x] D-504 registrada antes do código.
- [x] Chave `plano:<empresa>:<conta>` quando o arquivo não informa a conta; OFX posterior adotado sem mudar a chave.
- [x] Testes, suíte completa e CI `49165542464` verdes (V-577).
- [x] Publicada na release v217 em 14/12/2026 (V-577).
- [ ] Nova importação dos arquivos da SURIA pela tela, pelo responsável.

### 14/12/2026 — D-505/V-578: vários extratos num envio, conta de cada arquivo

- [x] D-505 registrada antes do código (opção A escolhida pelo responsável).
- [x] Leitura dos arquivos, tabela “Conta de cada arquivo” e “Importar todos” no uso direto; contas de caixa e de
  aplicação do plano cadastráveis pela tabela.
- [x] Testes novos e janela conferida no navegador com dados sintéticos, no computador e no celular (V-578).
- [x] Suíte completa local e CI `49350151368` verdes (V-578).
- [x] Publicada na release v218 em 14/12/2026 (V-578).
- [ ] Nova importação dos arquivos da SURIA pela tela, pelo responsável.

### 14/12/2026 — D-506/V-579: uma importação por empresa e mês

- [x] D-506 registrada antes do código (“Sim, com arquivo único”).
- [x] Aba Importações por empresa e mês; página do mês com extratos, documentos, pôr no arquivo e arquivo do Domínio.
- [x] Testes novos e conferência no navegador com dados sintéticos, no computador e no celular (V-579).
- [x] CI `49369530888` verde e publicada na release v219 em 14/12/2026 (V-579).
- [ ] Nova importação dos arquivos da SURIA pela tela, pelo responsável.

### 14/12/2026 — D-507/V-580: página do mês sem a tabela por conta

- [x] D-507 registrada antes do código (“pode tirar essa tela”).
- [x] Tabela “Cada conta do mês” retirada do passo 2; o aviso de leitura de cada conta continua visível.
- [x] Testes da página do mês ajustados e conferência da tela com dados fictícios (V-580).
- [x] CI `49397626563` verde e publicada na release v220 em 14/12/2026 (V-580).

### 14/12/2026 — D-508/V-581: leitura concluída e margens da página do mês

- [x] D-508 registrada antes do código (relato do responsável no chat).
- [x] Aviso local dos escaneados aponta para o botão; passo 2 mostra a leitura concluída e fecha o envio.
- [x] Margens dos passos 3 e 4; suíte completa local e conferência com dados fictícios (V-581).
- [x] CI `49410948598` verde e publicada na release v221 em 14/12/2026 (V-581).

### 14/12/2026 — D-509/V-582: já no Domínio conciliado vai ao arquivo quando escolhido

- [x] D-509 registrada antes do código (“Levar mesmo assim”).
- [x] Marca `already_in_dominio` no lançamento da caixa e exceção na trava só para ele; teste novo e suíte completa local (V-582).
- [x] CI `49450834026` verde e publicada na release v222 em 15/12/2026 (V-582).
- [ ] Repetir “Pôr tudo no arquivo” do mês do relato, pelo responsável.

### 15/12/2026 — D-510/V-583: nome dos arquivos anexados em “Documentos do mês”

- [x] D-510 registrada antes do código (pedido do responsável no chat).
- [x] Lista “Arquivos anexados” no passo 2 e nome dos escaneados guardado; testes e conferência com dados fictícios (V-583).
- [x] Publicada na release v223 em 15/12/2026 (V-583).

### 15/12/2026 — D-511/V-584: só o que falta no Domínio e descarte do arquivo gerado

- [x] Causa do arquivo de 3 lançamentos da SURIA apurada em produção, só leitura (V-584).
- [x] D-511 registrada antes do código (resposta do responsável no chat).
- [x] Caixa desmarcada, completa quando marcada, pendências por conta e descarte; testes e conferência com dados fictícios.
- [x] Publicada na release v224 em 15/12/2026 (V-584).
- [ ] Na SURIA: descartar o arquivo, desfazer o mês e ler os documentos de novembro de novo (responsável ou CONTAD).

### 15/12/2026 — D-512/V-585: o arquivo do Domínio sai sozinho

- [x] D-512 registrada antes do código (pedido do responsável no chat).
- [x] Geração automática depois da leitura, telas do mês e do extrato refeitas; testes e conferência com dados fictícios (V-585).
- [x] Publicada na release v225 em 15/12/2026 (V-585).
- [ ] Conferir a geração automática com um mês real em produção.
- [x] SURIA, novembro: o arquivo de 3 lançamentos não foi importado (resposta do responsável no chat).
- [x] Corrigido: os “já no Domínio” não voltam depois do descarte (V-586).
- [x] Correção publicada na release v226 em 15/12/2026 (V-586).
- [ ] Descartar o arquivo da SURIA na página do mês (responsável ou CONTAD).

### 15/12/2026 — D-513/V-587: 201 movimentos para decidir na SURIA

- [x] D-513 registrada antes do código (“Pode corrigir”, responsável no chat).
- [x] Lista conferida em todas as contas e Caixa e Aplicação ligados ao Razão; testes, e leitura dos dados reais da SURIA: 201 → 30 (V-587).
- [x] Publicada na release v227 em 15/12/2026 (V-587).
- [ ] Depois de publicar: conferir se o Razão da Aplicação e do Caixa da SURIA chegou e quantos movimentos restam.

### 15/12/2026 — D-514/V-588: tela do passo 2 menor

- [x] D-514 registrada antes do código (pedido do responsável no chat).
- [x] Lista recolhida e agrupada; testes e conferência no navegador com dados fictícios (V-588).
- [x] Publicada na release v228 em 15/12/2026; bloco da SURIA montado em produção, só leitura: 30 movimentos em 12 linhas (V-588).

### 15/12/2026 — D-515/V-589: o que restava para decidir na SURIA

- [x] D-515 registrada antes do código (“Pode fazer”, responsável no chat).
- [x] Nota, rendimento do mês e aviso de IA parada; testes e leitura dos dados reais da SURIA: 21 linhas → 1 (V-589).
- [x] Publicada na release v229 em 15/12/2026, autorizada pelo responsável (V-589).
- [ ] Trocar a chave da IA na Fly (responsável).
- [ ] Conferir a diferença de R$ 52,33 nos rendimentos de 11/2026 (contadora).

### 15/12/2026 — D-516/V-590: ajustar na tabela o que ficou fora do arquivo

- [x] D-516 registrada antes do código (pedido do responsável no chat).
- [x] Tabela editável, decisões que podem ser desfeitas e baixa mostrada só na conta dela; testes e leitura dos dados da SURIA (V-590).
- [x] Publicada na release v230 em 15/12/2026, autorizada pelo responsável (V-590).

### 15/12/2026 — D-517/V-591: regra do DE-PARA com `PIX_DEB`

- [x] Chave da IA trocada pelo responsável e passada pedida pela tela na conta Sicredi da SURIA; a IA respondeu.
- [x] D-517 registrada antes do código; correção, testes e simulação com dados reais (V-591).
- [x] Publicada na release v232 em 15/12/2026, autorizada pelo responsável: “Corrige e publica” (V-591).

### 15/12/2026 — D-518/V-592: explicar o que não entrou no arquivo

- [x] D-518 registrada antes do código (pedido do responsável no chat); textos, conta do rendimento e testes (V-592).
- [x] Publicada na release v233 em 15/12/2026, autorizada pelo responsável (V-592).

### 15/12/2026 — D-519/V-593: tirar as legendas do que não entrou no arquivo

- [x] D-519 registrada antes do código (pedido do responsável no chat); três textos retirados e testes ajustados (V-593).
- [x] Publicada na release v234 em 15/12/2026, autorizada pelo responsável (V-593).

### 15/12/2026 — D-520/V-594: DE-PARA completo da empresa na competência

- [x] D-520 registrada antes do código (pedido do responsável no chat); página, retirada das linhas contraditas e testes.
- [x] Simulação com novembro da SURIA em produção, só leitura (V-594).
- [x] Publicada na release v235 em 15/12/2026, autorizada pelo responsável (V-594).

### 15/12/2026 — D-521/V-595: trocar o painel de regras pelo DE-PARA do mês

- [x] D-521 registrada antes do código (aprovada pelo responsável no chat); painel retirado, ordem das contas e testes.
- [x] Publicada na release v236 em 15/12/2026, autorizada pelo responsável (V-595).

### 16/12/2026 — D-522/V-596: “Para você decidir” com os lançamentos montados e ajustáveis

- [x] D-522 registrada antes do código (pedido do responsável no chat); tabela única no passo 2, contas sugeridas, rendimentos
  um a um, repetir conta e testes (V-596).
- [x] Publicada na release v237 em 16/12/2026, autorizada pelo responsável (V-596).
- [x] Contas dos 20 rendimentos reais da SURIA conferidas pelo print do responsável: 13, 134 e 232 (V-597).

### 16/12/2026 — D-523/V-597: não sugerir o rendimento que o Domínio já tem, só o que falta

- [x] D-523 registrada antes do código (pedido do responsável no chat); o que falta em receita e imposto, e testes (V-597).
- [x] Publicada na release v238 em 16/12/2026, autorizada pelo responsável (V-597).
- [x] Conferida na tela real da SURIA pelo print do responsável: 73,15 de rendimento e 20,82 de imposto (V-598).

### 16/12/2026 — D-524/V-598: “Para você decidir” com todas as contas do mês numa lista só

- [x] D-524 registrada antes do código (aprovada pelo responsável no chat); lista única, contagem do mês e testes (V-598).
- [x] Publicada na release v239 em 16/12/2026, autorizada pelo responsável (V-598).
- [ ] Conferência na tela real da SURIA depois de publicada.

### 16/12/2026 — D-525/V-599: página do extrato sem “O que os documentos explicaram”

- [x] D-525 registrada antes do código (pedido do responsável no chat); parte retirada e testes ajustados (V-599).
- [x] Publicada na release v240 em 16/12/2026, autorizada pelo responsável (V-599).

### 16/12/2026 — D-526/V-600: arquivos usados em “Documentos do mês” na página do extrato

- [x] D-526 registrada antes do código (pedido do responsável no chat); lista de arquivos, contagem do passo e testes (V-600).
- [x] Publicada na release v241 em 16/12/2026, autorizada pelo responsável (V-600).

### 16/12/2026 — D-527/V-601: DE-PARA do mês em PDF e passo 3 sem o aviso “Falta decidir”

- [x] D-527 registrada antes do código (pedido do responsável no chat); PDF, aviso retirado e testes (V-601).
- [x] Publicada na release v242, com autorização do responsável no chat.

### 16/12/2026 — D-528/V-602: conciliação por empresa como tela principal, com um botão por empresa e competência

- [x] D-528 registrada antes do código (pedido do responsável no chat); botão único, entrada do menu e testes (V-602).
- [x] Publicada na release v243, com autorização do responsável no chat.

### 16/12/2026 — D-529/V-603: aviso no arquivo com lançamentos que já estão no Domínio

- [x] D-529 registrada antes do código (“Sim, avisar”, responsável no chat); aviso nas três telas e testes (V-603).
- [x] Publicada na release v244, com autorização do responsável no chat.

### 16/12/2026 — D-530/V-604: posição de títulos do Domínio buscada sozinha

- [x] D-530 registrada antes do código (“Sim, automático”, responsável no chat); busca automática, tela e testes (V-604).
- [x] Publicada na release v245, com autorização do responsável no chat.
- [x] Correção do “Atualizar”, que ia para o endereço errado desde a D-498 (V-605).
- [x] Correção publicada na release v246, com autorização do responsável no chat.
- [x] Primeiro pedido automático conferido no log às 14:10, com as primeiras leituras aceitas (V-605).

### 16/12/2026 — D-531/V-606: agente 1.0.17 com leitura em sequência

- [x] D-531 registrada antes do código (“Sim, preparar”, responsável no chat); agente, prioridade na fila e testes (V-606).
- [x] Servidor na v247, release `agent-v1.0.17` e SVAPL02 atualizado às 15:11, com autorização do responsável no chat.
- [x] Leitura em sequência medida no log: 5 leituras em 10 segundos com o agente 1.0.17.
