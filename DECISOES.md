# CICA â€” decisÃµes e limites de confirmaÃ§Ã£o

> A linha produto vendável, MCP do Domínio e Contraprova usa numeração própria para D-300 a D-333: ver [DECISOES-produto-vendavel.md](DECISOES-produto-vendavel.md).

> Registro canÃ´nico na raiz desde 17/09/2026, por D-59. Ler com [plano mestre](PLANO-MESTRE.md) e [validaÃ§Ãµes tÃ©cnicas](VALIDACOES.md). DecisÃ£o aprovada nÃ£o Ã© funÃ§Ã£o implementada. As classificaÃ§Ãµes histÃ³ricas abaixo foram preservadas: â€œRegistradaâ€ nÃ£o foi promovida a â€œConfirmadaâ€. NÃ£o repetir perguntas jÃ¡ resolvidas.

O bloco D-01â€“D-45 e a lista â€œDecisÃµes que nÃ£o foram tomadasâ€ sÃ£o o registro histÃ³rico de 15/09. AtualizaÃ§Ãµes D-46â€“D-60 ao final prevalecem somente no escopo explÃ­cito; por exemplo, Q-10 foi resolvida.

Atualizado em 15/09/2026. **Confirmada** significa resposta direta do responsÃ¡vel, registrada na sessÃ£o indicada em [fontes e histÃ³rico](docs/planejamento/fontes-e-historico.md) ou nesta conversa. **Registrada** significa que um plano/documento a apresenta como decisÃ£o anterior, mas o detalhe ainda nÃ£o foi reconfirmado nesta rodada. **Proposta** nÃ£o autoriza implementaÃ§Ã£o comercial, publicaÃ§Ã£o ou gasto. Os estados tÃ©cnicos estÃ£o em [estado operacional](docs/planejamento/estado-operacional.md).

## Produto, marca e venda

| ID | Estado | DecisÃ£o / limite exato | Fonte | ConsequÃªncia |
| --- | --- | --- | --- | --- |
| D-01 | Confirmada | Nome oficial **CICA**, Central de InteligÃªncia ContÃ¡bil AvanÃ§ada. â€œHubContadorâ€ e â€œCICAâ€ sÃ£o nomes histÃ³ricos/tÃ©cnicos. | CX-07; `docs/cica-implementation.md` | Texto pÃºblico e documentaÃ§Ã£o de produto usam CICA; renomear identificadores tÃ©cnicos Ã© assunto separado. |
| D-02 | Confirmada | Produto centralizado SaaS para escritÃ³rios, com liberaÃ§Ã£o de ferramentas e funÃ§Ãµes conforme contrataÃ§Ã£o. | CX-01; CX-07 | Contrato, mÃ³dulos, isolamento por escritÃ³rio e permissÃµes precisam ser fontes consistentes de acesso. |
| D-03 | Confirmada | Todos os mÃ³dulos e a IA devem funcionar de ponta a ponta pela visÃ£o operacional antes de serem vendidos; dÃºvidas de produto devem ser trazidas ao responsÃ¡vel. | CX-07; CX-09; CX-10 | â€œHÃ¡ modelo/tela/testeâ€ nÃ£o basta para declarar funÃ§Ã£o pronta. |
| D-04 | Registrada | Teste de 14 dias com suÃ­te completa, sem cartÃ£o; MFA obrigatÃ³rio apÃ³s teste/contrataÃ§Ã£o e dispensado no teste. | `docs/cica-implementation.md`; `docs/cica-mfa-contract-review.md` | A regra atual precisa de validaÃ§Ã£o de ponta a ponta com o fluxo Asaas decidido agora; condiÃ§Ãµes comerciais finais ainda nÃ£o foram reconfirmadas. |
| D-05 | Registrada | Marca visual marfim e verde escuro, domÃ­nio escolhido `cicacontabil.com.br`, fornecedora Mewstack. | `docs/cica-implementation.md`; `docs/cica-landing-direction.md` | Landing e documentos legais seguem esse contexto; marca, prova social e publicaÃ§Ã£o ainda exigem fechamento. |
| D-06 | Confirmada | ConfiguraÃ§Ã£o deve ser simples para o prÃ³prio escritÃ³rio; conexÃ£o DomÃ­nio local por ODBC/agente e DomÃ­nio Web por backup importado com atualizaÃ§Ã£o manual. | CX-02; CX-06 | Assistentes e instruÃ§Ãµes precisam cobrir ambos sem alegar sincronizaÃ§Ã£o automÃ¡tica do DomÃ­nio Web. |
| D-07 | Confirmada | As telas devem ser revisadas pela tarefa real do usuÃ¡rio e por padrÃµes de produtos, com funcionamento em desktop e mobile. | CX-07; CX-09; CL-02 | CritÃ©rios de aceite incluem prÃ³ximo passo, estado, erro, permissÃ£o e navegaÃ§Ã£o, alÃ©m da aparÃªncia. |

## Integra Contador, franquia e cobranÃ§a

| ID | Estado | DecisÃ£o / limite exato | Fonte | ConsequÃªncia |
| --- | --- | --- | --- | --- |
| D-08 | Confirmada | As credenciais/contrato Serpro pertencem Ã  **Mewstack**, centralmente; o escritÃ³rio usa cotas e nÃ£o cadastra sua prÃ³pria chave Serpro. | CX-05; resposta em CX-09 | Segredos e certificados da central nÃ£o entram no workspace do escritÃ³rio; consumo Ã© medido por organizaÃ§Ã£o e serviÃ§o. |
| D-09 | Confirmada | Existe franquia contratada por escritÃ³rio e excedente; o plano Codex enviado pelo responsÃ¡vel especificou uma fatura mensal Ãºnica, com mensalidade e excedentes, sem cobranÃ§a avulsa por aÃ§Ã£o. | CX-05 | Reserva, liquidaÃ§Ã£o, ajuste e faturamento precisam ser idempotentes e auditÃ¡veis. |
| D-10 | Registrada | O plano CX-05 indicou fechamento da competÃªncia em `America/Sao_Paulo` no dia 1, vencimento dia 10, preÃ§os congelados em lanÃ§amentos e polÃ­tica `bloquear`/`exigir aprovaÃ§Ã£o`/`autorizar excedente` dentro do teto contratado. | CX-05 | Validar calendÃ¡rio, polÃ­tica e condiÃ§Ãµes na revisÃ£o comercial antes de publicar ou migrar contratos. |
| D-11 | Confirmada em 15/09 | **Asaas Ã© o padrÃ£o** de cobranÃ§a e atende Pix, boleto e cartÃ£o. Banco Inter para Pix/boleto Ã© desenho anterior, substituÃ­do neste escopo. | respostas do responsÃ¡vel nesta conversa; CL-03 e CX-05 como histÃ³rico | Uma fatura deve evitar tentativas simultÃ¢neas/duplicadas ao trocar o meio de pagamento. IntegraÃ§Ã£o Asaas ainda nÃ£o estÃ¡ homologada. |
| D-12 | Confirmada em 15/09 | Ã‰ possÃ­vel cadastrar escritÃ³rio/empresa manualmente, cobrar manualmente e definir preÃ§o individual diferente do catÃ¡logo. | resposta do responsÃ¡vel nesta conversa | O contrato deve distinguir cobranÃ§a Asaas de cobranÃ§a manual, registrar valores especÃ­ficos e preservar o histÃ³rico. |
| D-13 | Confirmada em 15/09 | Contratos de cobranÃ§a manual ficam fora dos webhooks e da suspensÃ£o dirigida pelo Asaas, inclusive instalaÃ§Ã£o Windows dedicada. | resposta do responsÃ¡vel nesta conversa | Um evento Asaas jamais altera contrato manual; mÃ©todo e estado de acesso manual dependem da regra comercial ainda aberta. |
| D-14 | Registrada | Nenhuma aÃ§Ã£o do usuÃ¡rio deve gerar cobranÃ§a avulsa do Serpro; cotas, aprovaÃ§Ã£o ou bloqueio precedem a chamada e apenas chamadas efetivamente faturÃ¡veis sÃ£o liquidadas. | CX-05; `docs/cica-operation-access-review.md` | HomologaÃ§Ã£o deve conferir projeÃ§Ã£o, reserva, resposta, retry, excedente e reconciliaÃ§Ã£o. |
| D-15 | Confirmada em 15/09 | **Asaas suspende automaticamente por inadimplÃªncia apÃ³s um prazo de carÃªncia ainda a definir, em modo somente leitura, sem apagar dados; contratos manuais tÃªm suspensÃ£o decidida por operador.** A documentaÃ§Ã£o CICA anterior separava registro financeiro e decisÃ£o de acesso para todos. | respostas do responsÃ¡vel nesta conversa; `docs/cica-mfa-contract-review.md`; CL-03 | Confirmar duraÃ§Ã£o e marco inicial da carÃªncia, quais GETs/downloads permanecem disponÃ­veis, recuperaÃ§Ã£o apÃ³s pagamento e tratamento de estornos. |

## IA, conhecimento e dados

| ID | Estado | DecisÃ£o / limite exato | Fonte | ConsequÃªncia |
| --- | --- | --- | --- | --- |
| D-16 | Confirmada | **Claude Sonnet por API KEY no `.env` agora**, deixando o produto preparado para o PC/modelo local futuro. A decisÃ£o cobre Copiloto e, por confirmaÃ§Ã£o nesta conversa, tambÃ©m anÃ¡lise de anexos da Triagem. | CX-09; resposta nesta conversa | O plano CL-04 â€œsomente modelo localâ€ foi substituÃ­do para a etapa provisÃ³ria. Arquitetura de migraÃ§Ã£o e limites devem ser explÃ­citos. |
| D-17 | Confirmada | Serpro e IA terÃ£o cotas por escritÃ³rio. O responsÃ¡vel pediu pesquisa de limites ideais e preÃ§os, mas **nÃ£o definiu** teto Claude por requisiÃ§Ã£o/dia/mÃªs nem franquia final. | CX-09; `docs/cica-operation-access-review.md` | NÃ£o escrever nÃºmero comercial como aprovado nem realizar chamada paga sem confirmaÃ§Ã£o especÃ­fica de custo. |
| D-18 | Registrada | Consulta ao DomÃ­nio Ã© somente leitura, por ODBC local ou agente no escritÃ³rio; respostas de IA precisam de evidÃªncia e curadoria, com aÃ§Ã£o humana para alteraÃ§Ã£o. | CX-02; [MCP interno](docs/intelligence-mcp.md) | Escopo por organizaÃ§Ã£o/empresa e recusa de SQL, DSN e credenciais no argumento da ferramenta. |
| D-19 | Registrada | O Copiloto ficou oculto e indisponÃ­vel para escritÃ³rios atÃ© infraestrutura local na configuraÃ§Ã£o antiga. | `docs/cica-implementation.md`; `platform.PlatformConfiguration` | A decisÃ£o D-16 pede novo caminho temporÃ¡rio; ativaÃ§Ã£o, polÃ­tica de custo e publicaÃ§Ã£o comercial ainda nÃ£o estÃ£o concluÃ­das. |
| D-20 | Registrada | Dados de documento/cliente nÃ£o viram instruÃ§Ãµes da IA; revisÃµes, fontes e correÃ§Ãµes precisam de trilha. | `docs/intelligence-mcp.md`; `docs/plano-triagem-documental.md` | Integridade e privacidade precisam ser testadas com anexos nÃ£o confiÃ¡veis e casos ambÃ­guos. |

## Triagem de Arquivos

| ID | Estado | DecisÃ£o / limite exato | Fonte | ConsequÃªncia |
| --- | --- | --- | --- | --- |
| D-21 | Confirmada | Primeira versÃ£o vendÃ¡vel recebe documentos **somente de caixa de e-mail**, sem upload de tela nem pasta monitorada como entrada. | CX-09; CL-04 | Ã‰ preciso conectar caixa, ler anexos com cursor/idempotÃªncia e oferecer estado de conexÃ£o/erro. |
| D-22 | Confirmada | Suportar **Microsoft 365, Google/Gmail e IMAP genÃ©rico**, os trÃªs. | CX-09 | O plano CL-04 listava Graph e Gmail via IMAP como alternativa; a forma tÃ©cnica e OAuth ainda exigem pesquisa/homologaÃ§Ã£o. |
| D-23 | Confirmada; esclarecida em 15/09 | Cada escritÃ³rio conecta **a prÃ³pria caixa** em um fluxo guiado. Para Microsoft 365 e Google Workspace, configura **seu aplicativo OAuth** no sistema, com manual passo a passo; IMAP genÃ©rico usa assistente TLS. Para **Gmail pessoal**, a Mewstack manterÃ¡ um aplicativo Google verificado e cada escritÃ³rio autorizarÃ¡ apenas sua conta. | CX-09; resposta direta â€œcada escritÃ³rio deve configurar o seuâ€; escolha especÃ­fica do responsÃ¡vel para Gmail pessoal; [pesquisa oficial](docs/planejamento/conexao-caixas-email.md) | Homologar apps e consentimento reais. A Mewstack precisa fornecer redirect HTTPS e registrar/verificar seu app Gmail pessoal antes da venda dessa opÃ§Ã£o. |
| D-24 | Confirmada | Cada escritÃ³rio escolhe **biblioteca interna** ou **Ã¡rvore de pastas Windows da empresa** como destino. | CX-09; CL-04 | Ambas as opÃ§Ãµes fazem parte do objetivo; forma da troca e coexistÃªncia de arquivos antigos precisam ser definidas. |
| D-25 | Confirmada | Para Windows, o prÃ³prio escritÃ³rio configura a raiz; o padrÃ£o de pastas serÃ¡ definido pela CICA e a pasta de empresa deverÃ¡ conter nome e **cÃ³digo DomÃ­nio obrigatÃ³rio**. | CX-09 | Caminho real, nomenclatura completa, validaÃ§Ã£o de escape e permissÃµes do agente seguem pendentes. |
| D-26 | Registrada em CL-04 | `0000` no nome do arquivo Ã© `ClientCompany.dominio_code`; nome mensal `MMYYYY`, anual `YYYY`; colisÃ£o com mesmo hash Ã© duplicata, conteÃºdo diferente recebe `_02`, `_03`. | CL-04 | O padrÃ£o completo das 19 nomenclaturas e Ã¡rvore final ainda precisa de confirmaÃ§Ã£o do responsÃ¡vel. |
| D-27 | Registrada em CL-04 | AutomÃ¡tico sÃ³ com CNPJ Ãºnico no documento, regra determinÃ­stica vÃ¡lida e confianÃ§a â‰¥98% em cada campo obrigatÃ³rio; PDF com mÃºltiplos documentos vai sempre para revisÃ£o. | CL-04 | Meta e amostra de aceite precisam ser aprovadas; confianÃ§a numÃ©rica da IA nÃ£o equivale a precisÃ£o medida. |
| D-28 | Registrada em CL-04 | Limite proposto de 50 MB por anexo, PDF atÃ© 100 pÃ¡ginas; PDF/JPG/PNG/WebP/XLSX/CSV/TXT; protegido por senha rejeitado. | CL-04 | Confirmar limites/formato por operaÃ§Ã£o e dimensionar extraÃ§Ã£o/antimalware antes de publicar. |
| D-29 | Registrada | Checklist de recebidos sÃ³ muda apÃ³s arquivamento confirmado; WhatsApp de pendÃªncias Ã© frente posterior, sem provedor, consentimento, modelo ou custo definidos. | CL-04; [plano inicial](docs/plano-triagem-documental.md) | Mensageria nÃ£o integra o primeiro recorte vendÃ¡vel sem decisÃ£o separada. |
| D-30 | Confirmada como mÃ©todo | A reuniÃ£o de 11/09 Ã© material de conversa, nÃ£o especificaÃ§Ã£o; itens â€œConfirme antes de mudarâ€ devem ser respondidos pelo responsÃ¡vel, sem inventar arquivo, versÃ£o, prazo ou card. | CX-08 | Taxonomia, Ã¡rvore, canais auxiliares e polÃ­ticas permanecem perguntas quando a fonte nÃ£o basta. |

## IntegraÃ§Ãµes e operaÃ§Ãµes adjacentes

| ID | Estado | DecisÃ£o / limite exato | Fonte | ConsequÃªncia |
| --- | --- | --- | --- | --- |
| D-31 | Registrada | NFS-e Nacional (ADN) deve ser fonte de coleta para NFS-e, alÃ©m de telas de custÃ³dia/classificaÃ§Ã£o. | CL-03; `docs/cica-module-truth.md` | NÃ£o anunciar captura externa como pronta atÃ© existir cliente e homologaÃ§Ã£o com certificado autorizado. |
| D-32 | Registrada | DTE e guias/DCTFWeb devem fazer chamadas reais Ã  central Integra, com autorizaÃ§Ã£o de consumo, estados e resultado persistido, sem depender de planilha. | CX-03; CX-05 | Testes de cliente com transporte simulado nÃ£o substituem piloto Serpro. |
| D-33 | Registrada | Siescon nÃ£o tem adaptador homologado nem mecanismo pÃºblico de leitura confirmado; nÃ£o pedir segredo nem anunciar conexÃ£o ativa. | [descoberta Siescon](docs/cica-siescon-discovery.md) | Obter documentaÃ§Ã£o e homologaÃ§Ã£o pelo fornecedor antes de liberar. |
| D-34 | SubstituÃ­da por D-43 em 15/09 | A avaliaÃ§Ã£o anterior cogitava tirar Jornadas da oferta paga e ainda discutia se manteria o quadro. | conversa anterior; [avaliaÃ§Ã£o](docs/planejamento/avaliacao-jornadas.md) | A ordem posterior Ã© mais especÃ­fica: Triagem substitui Jornadas no produto. |
| D-35 | Registrada | ConciliaÃ§Ã£o OFX Ã— DomÃ­nio cruza empresa/data/valor e pede confirmaÃ§Ã£o humana da ambiguidade; Radar reÃºne publicaÃ§Ãµes oficiais, sem cÃ¡lculo de impacto por cliente. | [verdade dos mÃ³dulos](docs/cica-module-truth.md) | Aceite operacional precisa verificar fontes, falhas e carteira real. |
| D-36 | Confirmada em 15/09 | O responsÃ¡vel pediu arquivos `.md` atualizados com todas as decisÃµes tomadas nesta conversa e revisÃ£o completa do README principal. | Pedido direto nesta conversa | A memÃ³ria em `docs/planejamento/`, o README e o registro de execuÃ§Ã£o devem evoluir junto com a implementaÃ§Ã£o, separando confirmaÃ§Ã£o, proposta e evidÃªncia. |
| D-37 | PadrÃ£o tÃ©cnico local; origem do nome pendente | A CICA definiu o componente de empresa `Nome [DomÃ­nio cÃ³digo]` para cumprir a delegaÃ§Ã£o D-25; o cÃ³digo Ã© obrigatÃ³rio e preservado. A funÃ§Ã£o ainda nÃ£o grava no Windows. | D-25; [padrÃ£o e fonte Microsoft](docs/planejamento/padrao-pastas-windows.md) | Confirmar se o nome vem da CICA ou do DomÃ­nio e o comportamento ao renomear; validar raiz e agente antes de ativar. |
| D-38 | Confirmada em 15/09 | A Central Integra Contador deve ser uma Ã¡rea de trabalho real, comeÃ§ando pela Caixa Postal DTE: localizar por empresa/estado, acompanhar consultas, abrir o teor e registrar a consequÃªncia jurÃ­dica com evidÃªncia na prÃ³pria tela. A mesma revisÃ£o crÃ­tica deve seguir nas demais ferramentas. | pedidos diretos do responsÃ¡vel nesta conversa | Caixa de trabalho, resumo sem efeito jurÃ­dico, confirmaÃ§Ã£o explÃ­cita da abertura, histÃ³rico, falha e prÃ³ximo passo; nÃ£o declarar os outros serviÃ§os da Central como prontos por terem apenas cÃ³digo de integraÃ§Ã£o. |
| D-39 | Confirmada em 15/09 | A ciÃªncia oficial por abertura do DTE Ã© permitida a dono/administrador e a colaborador no perfil **Operador** com permissÃ£o especÃ­fica. | resposta direta do responsÃ¡vel nesta conversa | Gestor, auditor, financeiro e suporte nÃ£o recebem ciÃªncia por permissÃ£o genÃ©rica; a equipe precisa exibir e auditar o privilÃ©gio especÃ­fico. |
| D-40 | Confirmada em 15/09 | A entrada da **Central Integra Contador** deve oferecer exatamente trÃªs ferramentas iniciais para escolha do operador: **Caixa DTE, Parcelamentos e DCTFWeb**. O responsÃ¡vel escolheu DCTFWeb como terceira, substituindo a proposta SITFIS. | respostas diretas do responsÃ¡vel nesta conversa | NavegaÃ§Ã£o pela Central; nenhuma ferramenta pode aparentar consulta Serpro homologada por ter apenas tela ou dados locais. |
| D-41 | Confirmada em 15/09 | Na preparaÃ§Ã£o de consultas DTE, o operador precisa poder selecionar todas as empresas **aptas** do escopo, selecionar os resultados da busca e limpar a seleÃ§Ã£o, vendo a quantidade exata de chamadas Serpro antes de autorizar o envio. | pedido direto do responsÃ¡vel e revisÃ£o da tela com 562 empresas | SeleÃ§Ã£o deve incluir aptas alÃ©m das 20 linhas inicialmente exibidas; empresas sem CNPJ vÃ¡lido nÃ£o podem ser cobradas nem enviadas. Na carteira Fedrizzi sÃ£o 554 aptas e 8 sem CNPJ. O preparo Ã© local e a cobranÃ§a sÃ³ pode seguir a autorizaÃ§Ã£o explÃ­cita. |
| D-42 | Confirmada em 15/09 | A terceira ferramenta inicial, **DCTFWeb**, deve permitir consultar a declaraÃ§Ã£o, obter o recibo e emitir guia. | resposta direta do responsÃ¡vel nesta conversa | TransmissÃ£o nÃ£o faz parte do escopo inicial; `CONSDECCOMPLETA33`, `CONSRECIBO32` e `GERARGUIA31` exigem fluxo operacional e homologaÃ§Ã£o Serpro. |
| D-43 | Confirmada em 15/09 | **Triagem de Arquivos substitui Jornadas em todo o produto.** NÃ£o existem contratos comerciais antigos de Jornadas. | ordem e esclarecimento direto do responsÃ¡vel nesta conversa | Tirar Jornadas de oferta, navegaÃ§Ã£o, catÃ¡logo e rotas do escritÃ³rio; preservar o schema legado sem anunciar ou abrir o quadro. Mensalidade da Triagem precisa de pesquisa e aprovaÃ§Ã£o. |
| D-44 | Confirmada em 15/09 | A cobranÃ§a desejada Ã© **mensalidade mÃ­nima por mÃ³dulo + franquia de tokens prÃ³pria + excedente automÃ¡tico atÃ© teto mensal aceito**. Um token CICA terÃ¡ o **mesmo preÃ§o em todos os mÃ³dulos**, com **consumo apenas em nÃºmeros inteiros**; cada operaÃ§Ã£o queimarÃ¡ um peso diferente conforme custo/trabalho. O responsÃ¡vel rejeitou R$ 0,01 e indicou **R$ 0,05 como referÃªncia a pesquisar**, sem fechar tarifa. | respostas diretas do responsÃ¡vel nesta conversa; [pesquisa](docs/planejamento/precificacao-tokens-modulos.md) | Separar token comercial de token do Claude/Gmail; congelar preÃ§o/pesos/franquia/teto no contrato, reservar e liquidar por resultado, mostrar saldo e fatura por mÃ³dulo. Valor final em R$ e pesos ainda nÃ£o aprovados. |
| D-45 | Confirmada em 15/09 | Os pesos das operaÃ§Ãµes **Integra Contador** devem sempre partir da **faixa mais cara vigente do Serpro** para cada serviÃ§o. Faixas mais baratas alcanÃ§adas depois pela Mewstack ampliam sua margem, sem reduÃ§Ã£o automÃ¡tica do peso vendido ao escritÃ³rio. | resposta direta do responsÃ¡vel nesta conversa; [tabela oficial](https://loja.serpro.gov.br/integra-contador/product/integracontador), aba â€œPreÃ§oâ€ | A tabela oficial lida em 15/09 mostra **faixa 1: consulta R$ 0,24, emissÃ£o R$ 0,32 e declaraÃ§Ã£o R$ 0,40**. Confirmar a categoria de cada cÃ³digo DTE/Parcelamentos/DCTFWeb antes de fixar peso por aÃ§Ã£o. |

## DecisÃµes que nÃ£o foram tomadas

Este registro nÃ£o aprova **valor monetÃ¡rio do token, preÃ§os mÃ­nimos, pesos, franquias e teto padrÃ£o por mÃ³dulo**, gasto de API, provedor SMTP, DNS de envio, retenÃ§Ã£o/exportaÃ§Ã£o pÃ³s-contrato, termos finais, **custos e contrataÃ§Ã£o da verificaÃ§Ã£o Gmail pessoal**, catÃ¡logo documental de 19 tipos, caminhos Windows concretos, antimalware/OCR, provedor WhatsApp, integraÃ§Ã£o automÃ¡tica BCB/RFB ou mÃ³dulo â€œOpen Filesâ€ do DomÃ­nio. Ver [dÃºvidas abertas](docs/planejamento/duvidas-abertas.md).


## DecisÃµes confirmadas em 17/09/2026

ResponsÃ¡vel: proprietÃ¡rio do projeto nesta conversa. Fonte: respostas e instruÃ§Ãµes diretas, seguidas da aprovaÃ§Ã£o do plano e da restriÃ§Ã£o Ã  etapa 00.

| ID | Assunto | DecisÃ£o | Fonte | Alcance / efeito |
|---|---|---|---|---|
| D-46 | Arquitetura | SaaS e IA centralizados na Mewstack; agente instalado no escritÃ³rio. | Resposta â€œSaaS + IA centralâ€. | InstalaÃ§Ã£o completa no cliente nÃ£o integra este plano; documentos Cobalchini nÃ£o escolhem produÃ§Ã£o. |
| D-47 | IA inicial | Uso por API KEY agora; preservar Claude conforme D-16. | Pedido inicial e plano aprovado. | AprovaÃ§Ã£o de arquitetura nÃ£o autoriza gasto nem fixa modelo comercial disponÃ­vel. |
| D-48 | IA local | Consulta aos dados + ajuste do modelo com exemplos revisados. | Resposta â€œConsulta + ajuste do modeloâ€. | NÃ£o Ã© treinamento de modelo do zero; preparar corpus, avaliaÃ§Ã£o e publicaÃ§Ã£o. |
| D-49 | Isolamento do aprendizado | Conhecimento, exemplos, correÃ§Ãµes e ajustes derivados dos clientes ficam restritos ao respectivo escritÃ³rio; conhecimento geral pode ser compartilhado. | Resposta â€œRestrito por escritÃ³rioâ€. | NÃ£o alimentar modelo comum com exemplos privados sem nova decisÃ£o explÃ­cita. |
| D-50 | API apÃ³s migraÃ§Ã£o | IA local como padrÃ£o apÃ³s homologaÃ§Ã£o; API como reserva autorizada, sujeita Ã  polÃ­tica de dados e orÃ§amento. | Resposta â€œReserva autorizadaâ€. | Resolve a escolha de rota da Q-10; critÃ©rios de virada ficam em Q-30. |
| D-51 | Aceite local para venda inicial | Pipeline local preparado e testado; treinamento e desempenho na mÃ¡quina definitiva ficam para etapa posterior explÃ­cita. | Resposta â€œPipeline pronto e testadoâ€. | Etapa 13 nÃ£o bloqueia venda por API; etapa 05 continua obrigatÃ³ria e nÃ£o equivale a treino real. |
| D-52 | Ãreas do DomÃ­nio | ContÃ¡bil, fiscal e folha na preparaÃ§Ã£o da IA. | Resposta â€œContÃ¡bil + fiscal + folhaâ€. | NÃ£o reduzir cobertura aos quatro grupos hoje consultados; nÃ£o autoriza escrita no ERP. |
| D-53 | Disponibilidade Siescon | ResponsÃ¡vel confirmou servidor/banco disponÃ­vel para viabilizar descoberta autorizada. | Resposta â€œServidor/banco disponÃ­velâ€. | NÃ£o prova acesso jÃ¡ concedido, schema, versÃ£o, credenciais recebidas ou homologaÃ§Ã£o. |
| D-54 | OperaÃ§Ãµes Siescon | Leitura + exportaÃ§Ã£o revisada; gravaÃ§Ã£o direta nÃ£o aprovada. | Resposta â€œLeitura + exportaÃ§Ã£o revisadaâ€. | Homologar leitura e importaÃ§Ã£o do arquivo no Siescon; nÃ£o inventar layout/API. |
| D-55 | Autonomia | AutomaÃ§Ã£o por regras aprovadas e qualidade medida; exceÃ§Ãµes seguem para revisÃ£o. | Resposta â€œAutomaÃ§Ã£o por regras aprovadasâ€. | NÃ£o aprova limiares especÃ­ficos, autoaprovaÃ§Ã£o irrestrita ou ciÃªncia DTE automÃ¡tica. |
| D-56 | Sem presunÃ§Ãµes | â€œnunca assume nada, o que for preciso tu me pergunta aquiâ€. | Mensagem direta do responsÃ¡vel. | Consultar evidÃªncia existente; perguntar apenas decisÃ£o ausente/conflito concreto. |
| D-57 | MemÃ³ria e execuÃ§Ã£o | Documentar tudo que for decidido; criar etapas para terminar o projeto e um prompt por etapa. | Mensagem direta e aprovaÃ§Ã£o integral do plano. | Registro Ãºnico; atualizar documentaÃ§Ã£o junto da implementaÃ§Ã£o; nÃ£o reabrir decisÃµes sem motivo. |
| D-58 | Plano aprovado | Plano de conclusÃ£o composto pelas etapas 00â€“13, com dependÃªncias e aceites registrados em PLANO-MESTRE.md. | Mensagem â€œPLEASE IMPLEMENT THIS PLANâ€ com plano integral. | Preservar todas as etapas, sem declarar o conjunto implementado. |
| D-59 | LocalizaÃ§Ã£o da memÃ³ria | Plano mestre e tudo que for validado devem ficar na raiz do repositÃ³rio. | Mensagem â€œcola na raiz do repoâ€. | PLANO-MESTRE.md, DECISOES.md e VALIDACOES.md sÃ£o os pontos de entrada; caminhos antigos apontam para eles. |
| D-60 | Escopo desta execuÃ§Ã£o | â€œquero que tu faÃ§a apenas a primeira etapa agoraâ€. | Ãšltima instruÃ§Ã£o do responsÃ¡vel em 17/09/2026. | Executar somente 00, primeira etapa do plano; nÃ£o corrigir Ruff nem iniciar 01â€“13 nesta entrega. |
| D-61 | Fechamento de etapas | â€œnunca finaliza uma etapa se tiver algo pendente, me pede que eu faÃ§oâ€. | Mensagem direta do responsÃ¡vel em 17/09/2026. | Etapa com qualquer checklist, validaÃ§Ã£o ou dependÃªncia pendente fica aberta e bloqueada; comunicar a aÃ§Ã£o concreta exigida do responsÃ¡vel antes de encerrÃ¡-la. |
| D-62 | DemonstraÃ§Ã£o de download NFS-e | A Ã¡rea NFS-e deve oferecer download em lote para demonstraÃ§Ã£o, separado por empresa no padrÃ£o de pastas DomÃ­nio: `Tomadas/CÃ“DIGO -/` e `Emitidas/CÃ“DIGO -/`. | Pedido direto do responsÃ¡vel em 18/09/2026, com correÃ§Ã£o posterior de â€œrecebidasâ€ para â€œemitidasâ€. | Implementar primeiro somente demonstraÃ§Ã£o com dados fictÃ­cios e ZIP gerado sob demanda; nÃ£o alegar escrita real nas pastas Windows, coleta ADN nem homologaÃ§Ã£o do layout final. |
| D-63 | ClassificaÃ§Ã£o antes do download NFS-e | A demonstraÃ§Ã£o deve permitir baixar todas as notas, editar ou definir acumulador antes do ZIP e tratar transitÃ³ria com confianÃ§a zero. Toda nota classificada exige confianÃ§a superior a 95%. | Pedido direto do responsÃ¡vel em 18/09/2026. | Aplicar as regras no servidor para o ZIP de demonstraÃ§Ã£o; usar manifesto no arquivo baixado e nÃ£o gravar decisÃ£o fictÃ­cia no banco nem alegar classificaÃ§Ã£o fiscal homologada. |

## Como registrar a prÃ³xima decisÃ£o

18/09/2026 â€” D-70: responsÃ¡vel solicitou â€œfaz o prÃ³ximo passo do planoâ€ apÃ³s os ajustes da demo. Retomar o primeiro item pendente do plano (etapa 01), preservando D-61: nÃ£o encerrar com pendÃªncias. A restriÃ§Ã£o temporÃ¡ria de D-67 deixa de impedir essa retomada. O questionamento anterior sobre LlamaFactory nÃ£o autoriza sua substituiÃ§Ã£o nem confirma sua adoÃ§Ã£o; esclarecer Q-37 antes do build dependente.

18/09/2026 â€” D-71: diante de â€œfaz o que for melhor pra tiâ€, manter LlamaFactory como ferramenta interna do runtime de ajuste local. A seleÃ§Ã£o tÃ©cnica Ã© `hiyouga/llamafactory@sha256:46b6969e444681829294ed1fce2c4e8848613e654b682dc0359ba94357a0267b`, imagem oficial fixada por digest. O runtime Ã© somente de treinamento, sem porta exposta, credenciais, modelo baixado ou treino executado. Isso resolve Q-37 e nÃ£o altera a IA inicial por API nem autoriza GPU, API paga ou egressÃ£o de dados.

18/09/2026 â€” D-72: Fedrizzi Contabilidade Ã© o ambiente disponÃ­vel para homologaÃ§Ã£o; tudo nele estÃ¡ disponÃ­vel para esse fim. O proprietÃ¡rio do projeto aprova cada mÃ³dulo. Os acessos e amostras concretos serÃ£o solicitados e usados somente na etapa correspondente, por meio seguro, sem credenciais no chat. Isto resolve a disponibilidade de ambiente em Q-28 e o responsÃ¡vel pelo aceite em Q-30; nÃ£o define mÃ©tricas, tamanho de amostra, janelas de operaÃ§Ã£o nem autoriza chamadas cobradas.

18/09/2026 â€” D-73: aprovados os critÃ©rios recomendados de liberaÃ§Ã£o por mÃ³dulo. Cada fluxo automatizado terÃ¡ amostra de 200 itens revisados pelo proprietÃ¡rio; classificaÃ§Ã£o automÃ¡tica exige precisÃ£o medida mÃ­nima de 95%; sincronizaÃ§Ã£o e dados exigem zero duplicidade, associaÃ§Ã£o Ã  empresa errada ou vazamento entre escritÃ³rios; apÃ³s queda de rede, worker ou agente, retomada sem perda em atÃ© 15 minutos; restauraÃ§Ã£o de banco e documentos conferida em atÃ© 4 horas; consultas/processamentos por empresa em atÃ© 5 minutos, salvo dependÃªncia externa registrada; exportaÃ§Ã£o sÃ³ Ã© aprovada apÃ³s importaÃ§Ã£o e conferÃªncia no sistema de destino. A disponibilidade Fedrizzi permanece em D-72; cada chamada cobrada requer autorizaÃ§Ã£o especÃ­fica imediatamente antes.

18/09/2026 â€” D-74: confirmado no ambiente local que Fedrizzi jÃ¡ possui conector DomÃ­nio `direct_odbc` e fonte DomÃ­nio local em estado `ready`; a sincronizaÃ§Ã£o jÃ¡ estÃ¡ configurada. NÃ£o solicitar novamente DSN, driver, servidor ou acesso para esse conector. A etapa 03 deve usar essa conexÃ£o existente para sua homologaÃ§Ã£o, sem expor o DSN ou seus dados. A disponibilidade de outros conectores em Q-28 serÃ¡ tratada somente nas respectivas etapas.

18/09/2026 â€” D-75: diante de qualquer pendÃªncia, o executor deve apresentar proativamente o que precisa ser decidido ou disponibilizado, o impacto, uma recomendaÃ§Ã£o objetiva e como o responsÃ¡vel pode executar ou fornecer o necessÃ¡rio. NÃ£o encerrar a comunicaÃ§Ã£o apenas informando o bloqueio. Registrar a resposta recebida antes de implementar o comportamento dependente.

18/09/2026 â€” D-76: todas as regras, recomendaÃ§Ãµes e propostas jÃ¡ documentadas no repositÃ³rio passam a ser aprovadas para implementaÃ§Ã£o; nÃ£o reabrir itens apenas por estarem identificados como pendentes ou propostos. Quando um documento contiver somente uma pergunta sem valor, regra ou alternativa definida, levantar o fato tÃ©cnico e trazer recomendaÃ§Ã£o conforme D-75. Esta decisÃ£o nÃ£o autoriza gasto, contrataÃ§Ã£o, chamada cobrada ou publicaÃ§Ã£o externa, que continuam exigindo confirmaÃ§Ã£o especÃ­fica. O e-mail de suporte oficial Ã© `suporte@mewstack.com.br`.

18/09/2026 â€” D-77: configuraÃ§Ã£o de SMTP, domÃ­nio/DNS de envio e homologaÃ§Ã£o de entrega transacional ficam para a etapa 12, depois de existir ambiente de produÃ§Ã£o. Nesta fase, concluir somente templates, transporte configurÃ¡vel, testes locais e estados de falha; nÃ£o pedir configuraÃ§Ã£o SMTP nem antecipar envio externo.

18/09/2026 â€” D-78: Brevo serÃ¡ o provedor de e-mail transacional da CICA via SMTP. Configurar host, porta, credencial SMTP, remetente e autenticaÃ§Ãµes do domÃ­nio somente na etapa 12, conforme D-77. NÃ£o criar conta, plano, crÃ©dito, campanha ou envio por esta decisÃ£o.

18/09/2026 â€” D-79: regras comerciais de acesso aprovadas conforme recomendaÃ§Ãµes apresentadas e D-76. ApÃ³s atraso confirmado, hÃ¡ 7 dias de carÃªncia; depois, somente leitura. Pagamento confirmado reativa acesso automaticamente; estorno ou disputa retorna a somente leitura. Somente leitura mantÃ©m consulta, documentos jÃ¡ arquivados, auditoria e exportaÃ§Ã£o de dados prÃ³prios, bloqueando novas sincronizaÃ§Ãµes, IA, downloads em lote novos, Serpro e consumo de tokens. Contrato manual Ã© operado por Comercial ou Administrador Mewstack, com motivo e comprovante auditÃ¡veis. CompetÃªncia fecha no dia 1, vencimento no dia 10; primeiro mÃªs Ã© proporcional e mudanÃ§a de plano vale no prÃ³ximo ciclo. Teste Ã© de 14 dias, sem cartÃ£o e sem reinÃ­cio por convite; contrato manual tambÃ©m pode usar o mesmo teste. PreÃ§os, franquias, pesos e tetos usam a tabela documental aprovada por D-76 e serÃ£o operacionalizados na etapa 10.

18/09/2026 â€” D-80: arquitetura definitiva recomendada e aprovada para o pacote Windows, conforme D-76. O serviÃ§o nativo .NET passa a ser o Ãºnico serviÃ§o instalado e suportado: ele executarÃ¡ sincronizaÃ§Ã£o DomÃ­nio Local somente leitura, processamento de backup DomÃ­nio Web e arquivamento Windows. O agente Python permanece apenas como ferramenta de diagnÃ³stico/migraÃ§Ã£o temporÃ¡ria, sem nova instalaÃ§Ã£o de produÃ§Ã£o. O pacote e as telas deixam a marca CICA e passam a CICA. A sincronizaÃ§Ã£o local deve usar consultas allowlisted, paginaÃ§Ã£o/chave incremental e a API v2 autenticada por mTLS/HMAC; nunca SQL recebido remotamente ou escrita no banco DomÃ­nio. A decisÃ£o substitui a indecisÃ£o Q-32; a execuÃ§Ã£o e homologaÃ§Ã£o continuam na etapa 03.

18/09/2026 â€” D-69: responsÃ¡vel pediu pesquisar e simplificar a seleÃ§Ã£o de datas na demo. SoluÃ§Ã£o de interface: digitaÃ§Ã£o brasileira DD/MM/AAAA e atalhos de mÃªs, preservando D-66 (competÃªncia ou emissÃ£o). Trata-se de escolha de implementaÃ§Ã£o, nÃ£o de nova regra fiscal.

| D-64 | Filtros da carteira NFS-e | A carteira deve filtrar por competÃªncia de emissÃ£o ou por intervalo de data de emissÃ£o; data de captura nÃ£o Ã© o filtro de trabalho nem a data principal da lista. O aviso tÃ©cnico sobre XML fictÃ­cio e pasta Windows deve sair da tela. | Pedido direto do responsÃ¡vel em 18/09/2026. | A competÃªncia Ã© derivada da data de emissÃ£o enquanto nÃ£o existir campo fiscal prÃ³prio homologado; nÃ£o usar data de captura para filtrar. |
| D-65 | Download sem bloqueio na demonstraÃ§Ã£o | O download de demonstraÃ§Ã£o nÃ£o deve bloquear o usuÃ¡rio. Nota sem acumulador entra como TransitÃ³ria com confianÃ§a 0%; acumulador definido pelo contador entra no manifesto como decisÃ£o manual. Somente sugestÃ£o da IA com confianÃ§a acima de 95% aparece como classificaÃ§Ã£o da IA. | Esclarecimento direto do responsÃ¡vel em 18/09/2026. | O manifesto distingue origem e confianÃ§a sem gravar a decisÃ£o fictÃ­cia no banco. |
| D-66 | Escolha do filtro NFS-e | Na demonstraÃ§Ã£o, o usuÃ¡rio escolhe um Ãºnico critÃ©rio de perÃ­odo: competÃªncia de emissÃ£o ou intervalo de data de emissÃ£o. | Pedido direto do responsÃ¡vel em 18/09/2026. | A interface nÃ£o combina os dois filtros; o critÃ©rio inativo nÃ£o restringe a carteira. |
| D-67 | Prioridade atual | A entrega atual fica limitada Ã  demonstraÃ§Ã£o NFS-e; os demais trabalhos serÃ£o retomados depois. | Pedido direto do responsÃ¡vel em 18/09/2026. | NÃ£o avanÃ§ar etapas ou integraÃ§Ãµes fora da demonstraÃ§Ã£o enquanto esta estiver sendo ajustada. |
| D-68 | EdiÃ§Ã£o de acumulador na demonstraÃ§Ã£o | Preencher o acumulador deve mudar imediatamente a linha para Classificada e identificar a decisÃ£o manual com confianÃ§a de 100%; limpar o campo restaura o estado exibido antes da ediÃ§Ã£o. | Pedido direto do responsÃ¡vel em 18/09/2026. | O efeito Ã© visual e entra no manifesto do ZIP; nÃ£o persiste classificaÃ§Ã£o fiscal fictÃ­cia. |

Acrescentar ID Ãºnico, data, texto da escolha, responsÃ¡vel, fonte, etapa afetada, decisÃµes substituÃ­das e pendÃªncias restantes. Registrar antes de executar o comportamento dependente. Nunca copiar credenciais, certificados, dados de clientes ou conteÃºdo integral de conversas. Uma mudanÃ§a de escopo posterior nÃ£o reescreve silenciosamente o histÃ³rico. Custos exigem autorizaÃ§Ã£o especÃ­fica imediatamente antes da aÃ§Ã£o.
18/09/2026 â€” D-81: toda dependÃªncia de site hospedado fica para a etapa 12: domÃ­nio pÃºblico, HTTPS, certificado/CA do agente, DNS, SMTP real, pareamento externo e homologaÃ§Ã£o contra produÃ§Ã£o. Antes disso, executar somente implementaÃ§Ã£o, builds e validaÃ§Ãµes locais, sem solicitar hospedagem antecipada.
18/09/2026 â€” D-82: a API oficial DomÃ­nio/Onvio passa a ser o caminho preferencial de integraÃ§Ã£o. O backup DomÃ­nio Web permanece como contingÃªncia e sua homologaÃ§Ã£o fica na etapa 12, junto do ambiente hospedado. A CICA implementarÃ¡ somente endpoints e escopos documentados e concedidos pela Thomson Reuters; nÃ£o simularÃ¡ leitura de contabilidade, fiscal ou folha como se fosse disponÃ­vel na API pÃºblica. Enquanto a API oficial nÃ£o conceder esses recursos, a leitura local autorizada do agente ODBC permanece necessÃ¡ria para essas Ã¡reas.

18/09/2026 â€” D-83: as limitaÃ§Ãµes e capacidades da integraÃ§Ã£o DomÃ­nio Web devem permanecer consolidadas em `docs/dominio-web-limitacoes-comerciais.md`, como fonte para a oferta e o site. A comunicaÃ§Ã£o comercial deve distinguir API oficial, agente local e backup de contingÃªncia, sem prometer leitura completa ou sincronizaÃ§Ã£o automÃ¡tica do DomÃ­nio Web onde a documentaÃ§Ã£o e a homologaÃ§Ã£o nÃ£o comprovarem isso. Esta decisÃ£o nÃ£o altera D-82 nem libera publicaÃ§Ã£o externa antes da etapa 12.
## D-84 â€” Destino Windows configurÃ¡vel por escritÃ³rio

Data: 18/09/2026. Origem: responsÃ¡vel pelo projeto. Cada escritÃ³rio define dentro da CICA a raiz Windows e seu formato de pastas para documentos aprovados. O formato usa somente variÃ¡veis controladas e pode conter subpastas. O serviÃ§o nÃ£o usa unidades mapeadas; nesta fase a raiz deve ser um caminho local absoluto. UNC depende de conta de serviÃ§o e homologaÃ§Ã£o especÃ­fica antes de ser liberado. Cada trabalho guarda o destino relativo jÃ¡ resolvido, preservando a fila quando a configuraÃ§Ã£o futura mudar.
## D-85 â€” Site como fonte de verdade do destino Windows

Data: 18/09/2026. Origem: responsÃ¡vel pelo projeto, ao exigir configuraÃ§Ã£o por escritÃ³rio dentro do site. A raiz e o formato de pastas sÃ£o definidos pelo administrador no perfil do escritÃ³rio. O agente pareado consulta somente essa configuraÃ§Ã£o do seu escritÃ³rio e atualiza a cÃ³pia DPAPI local. Nesta fase, aceitar somente caminhos locais absolutos; suporte a UNC fica para homologaÃ§Ã£o posterior com conta de serviÃ§o e permissÃµes explÃ­citas.

## D-86 â€” HomologaÃ§Ã£o operacional do agente no final

Data: 18/09/2026. Origem: responsÃ¡vel pelo projeto. A etapa 03 encerra a implementaÃ§Ã£o e as validaÃ§Ãµes locais do agente Windows e da integraÃ§Ã£o DomÃ­nio. A execuÃ§Ã£o no destino definitivo â€” instalaÃ§Ã£o limpa com DSN/driver x64, pareamento HTTPS/mTLS, revogaÃ§Ã£o, atualizaÃ§Ã£o distribuÃ­da, queda e retomada de rede, backup `.dom` autorizado e escrita documental na raiz Windows real â€” fica reunida na etapa 12, depois do deploy do site. Q-22 e Q-31 serÃ£o respondidas no contexto desse piloto; nÃ£o antecipar caminho, conta de serviÃ§o, polÃ­tica de nome ou renomeaÃ§Ã£o de pastas. Esta decisÃ£o complementa D-81/D-82 e nÃ£o libera publicaÃ§Ã£o, infraestrutura paga ou homologaÃ§Ã£o comercial.

## D-87 â€” DependÃªncias de produÃ§Ã£o concentradas na etapa final

Data: 18/09/2026. Origem: responsÃ¡vel pelo projeto. Toda atividade que dependa do site em produÃ§Ã£o fica para a etapa 12: deploy, domÃ­nio pÃºblico, HTTPS/DNS, credenciais e consentimentos externos de produÃ§Ã£o, serviÃ§os hospedados, filas e storage implantados, pareamento de agentes, chamadas reais a provedores, pilotos com dados reais e homologaÃ§Ã£o comercial. As etapas 01â€“11 devem concluir cÃ³digo, configuraÃ§Ã£o sem segredos, testes locais/isolados, documentaÃ§Ã£o e preparaÃ§Ã£o dos fluxos. A transferÃªncia nÃ£o autoriza criar infraestrutura, fazer chamadas cobradas, usar dados reais ou publicar o site; cada custo continua a exigir confirmaÃ§Ã£o especÃ­fica imediatamente antes.

## D-88 â€” Contrato comum de exportaÃ§Ã£o contÃ¡bil

Data: 18/09/2026. Origem: executor, autorizado como decisÃ£o de implementaÃ§Ã£o por D-76. As exportaÃ§Ãµes contÃ¡beis da CICA passam a escolher um destino registrado e versionado, em vez de presumir DomÃ­nio em toda a cadeia. O adaptador DomÃ­nio jÃ¡ existente Ã© preservado. Siescon sÃ³ poderÃ¡ receber exportaÃ§Ã£o apÃ³s registrar seu layout revisado, adaptador e versÃ£o; atÃ© lÃ¡ a solicitaÃ§Ã£o Ã© recusada de forma explÃ­cita, sem gerar arquivo, escrever no Siescon ou alegar compatibilidade. Isto implementa a generalizaÃ§Ã£o estrutural da etapa 04 sem inventar o contrato tÃ©cnico de Q-33.

## D-89 â€” Metadados de escopo para conhecimento e treinamento

Data: 19/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por D-52 e D-76. Fontes de conhecimento e exemplos de treinamento passam a registrar, quando aplicÃ¡vel, empresa, perÃ­odo de referÃªncia e uma das Ã¡reas `contÃ¡bil`, `fiscal`, `folha` ou `geral`. Registros existentes recebem o escopo geral e nÃ£o sÃ£o reenviados, reclassificados ou expostos. Uma fonte ligada a empresa sÃ³ pode pertencer ao mesmo escritÃ³rio; na recuperaÃ§Ã£o de uma conversa por empresa, evidÃªncia daquela empresa tem precedÃªncia e nunca Ã© recuperada para outra. Esta decisÃ£o estrutura o pipeline local da etapa 05 sem aprovar egressÃ£o, curadoria, teto, treinamento real ou publicaÃ§Ã£o de modelo; Q-08, Q-09, Q-11 e Q-34 continuam abertos.

## D-90 â€” ProveniÃªncia de avaliaÃ§Ã£o e adaptador local

Data: 19/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por D-48, D-51 e D-76. Quando uma versÃ£o local declarar um adaptador, ela deve registrar modelo base, versÃ£o do adaptador, hash SHA-256 do artefato e hash SHA-256 do manifesto/corpus. A avaliaÃ§Ã£o correspondente deve registrar os mesmos valores, e a publicaÃ§Ã£o recusa divergÃªncia. Registros histÃ³ricos sem artefato continuam legÃ­veis, mas nÃ£o passam a alegar vÃ­nculo que nÃ£o possuÃ­am. A decisÃ£o cria somente o gate e a rastreabilidade local; nÃ£o seleciona modelo, nÃ£o inicia treino, nÃ£o publica artefato nem substitui a aprovaÃ§Ã£o humana de Q-34.

## D-91 â€” SeparaÃ§Ã£o imutÃ¡vel entre treino e avaliaÃ§Ã£o

Data: 19/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por D-48, D-51 e D-76. Cada exemplo validado passa a ser classificado como `treino` ou `avaliaÃ§Ã£o`; um exemplo nÃ£o integra ambos os manifestos. Os registros anteriores permanecem no conjunto de treino para preservar o comportamento jÃ¡ existente. O job QLoRA exporta apenas o manifesto de treino; a avaliaÃ§Ã£o deve registrar o hash do manifesto de avaliaÃ§Ã£o quando houver artefato local declarado. A escolha, revisÃ£o humana e quantidade de exemplos de cada conjunto continuam dependentes de Q-34 e das mÃ©tricas de D-73. Nenhum exemplo Ã© reenviado, usado em treino ou avaliado por esta decisÃ£o.

## D-92 â€” Retorno controlado de adaptador local

Data: 19/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por D-50, D-51 e D-76. O retorno de versÃ£o ativa deve escolher uma versÃ£o anterior do mesmo escritÃ³rio que tenha avaliaÃ§Ã£o aprovada, corpus compatÃ­vel e, quando declarar artefato, proveniÃªncia completa e idÃªntica. O retorno Ã© auditado e nÃ£o reexecuta treinamento, egressÃ£o ou download; a comparaÃ§Ã£o de melhoria usada para publicaÃ§Ã£o de uma versÃ£o nova nÃ£o impede retornar a uma versÃ£o jÃ¡ aprovada. Esta decisÃ£o prepara o mecanismo local e nÃ£o aprova a mudanÃ§a de rota para IA local, que continua dependente da etapa 13, Q-30 e Q-34.

## D-93 â€” Cliente Asaas local, sem configuraÃ§Ã£o nem despacho

Data: 19/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por
D-11, D-76 e D-87. O cliente tÃ©cnico da Asaas usa explicitamente os ambientes
`sandbox` e `production`, o cabeÃ§alho `access_token`, `externalReference` para
localizar clientes antes de criÃ¡-los e cobranÃ§a avulsa sem dados de cartÃ£o. A
chave Ã© sempre recebida por injeÃ§Ã£o explÃ­cita; nÃ£o serÃ¡ lida de configuraÃ§Ã£o
local, impressa, criada ou usada nesta etapa. O transporte deve ser substituÃ­vel
nos testes e nÃ£o repetir automaticamente `POST` de cliente ou cobranÃ§a apÃ³s
falha/resultado incerto. A ligaÃ§Ã£o entre dados comerciais do escritÃ³rio,
cliente Asaas, `PaymentAttempt` e ambiente autorizado continua para a etapa 12,
Q-08 e Q-28. Fontes: [autenticaÃ§Ã£o Asaas](https://docs.asaas.com/docs/authentication),
[criar cliente](https://docs.asaas.com/reference/create-new-customer) e
[criar cobranÃ§a](https://docs.asaas.com/reference/create-new-payment), consultadas
em 19/09/2026. Esta decisÃ£o nÃ£o autoriza chamada, custo, sandbox, produÃ§Ã£o ou
homologaÃ§Ã£o.

## D-94 â€” Gate antecipado de identificadores pessoais no corpus local

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por
D-20, D-48, D-49, D-51 e D-76. Um exemplo de treino ou avaliaÃ§Ã£o validado nÃ£o
pode entrar no manifesto local quando pergunta, resposta ou referÃªncias
contiverem CPF, CNPJ ou e-mail reconhecÃ­veis pelos mesmos padrÃµes jÃ¡ recusados
pelo runner QLoRA. A exportaÃ§Ã£o deve falhar antes de criar o artefato; nÃ£o deve
alterar, mascarar ou reenviar o registro automaticamente, pois isso poderia
corromper evidÃªncia contÃ¡bil. A anonimizaÃ§Ã£o permanece uma revisÃ£o humana
rastreÃ¡vel no registro de origem. A decisÃ£o antecipa um controle local de
privacidade e nÃ£o autoriza curadoria Claude, egressÃ£o, treinamento, download de
modelo, publicaÃ§Ã£o, dado de cliente ou custo. Q-08, Q-09, Q-11 e Q-34
continuam abertos.

## D-95 â€” ExportaÃ§Ã£o de manifesto local sem sobrescrita

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o autorizada por
D-48, D-51 e D-76. A exportaÃ§Ã£o JSONL de treino ou avaliaÃ§Ã£o deve recusar um
caminho de saÃ­da jÃ¡ existente e criar o novo arquivo exclusivamente, evitando
substituir silenciosamente um artefato que possa estar vinculado a uma avaliaÃ§Ã£o
ou revisÃ£o. A regra vale apenas para o artefato local; nÃ£o executa treino,
publicaÃ§Ã£o, transferÃªncia de dados ou operaÃ§Ã£o externa. Uma nova exportaÃ§Ã£o usa
outro caminho depois de revisÃ£o humana do corpus.

## D-96 â€” Cobertura de certificados sem ocultaÃ§Ã£o da carteira

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de recuperaÃ§Ã£o de D-73. Quando a tela de
certificados informar empresas ativas sem A1 vÃ¡lido, ela deve permitir percorrer
toda a carteira em pÃ¡ginas de 20 registros, em vez de mostrar apenas as 20
primeiras. A paginaÃ§Ã£o da cobertura Ã© independente da lista de certificados e
preserva os parÃ¢metros jÃ¡ presentes na consulta; o seletor de demonstraÃ§Ã£o usa
somente os itens visÃ­veis nessa pÃ¡gina. Esta decisÃ£o evita ocultaÃ§Ã£o silenciosa
e nÃ£o aprova certificado, coleta ADN, uso de A1 real, conexÃ£o externa, custo ou
homologaÃ§Ã£o fiscal.

## D-97 â€” Ficha da empresa com histÃ³ricos paginados por seÃ§Ã£o

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de recuperaÃ§Ã£o de D-73. A ficha de uma empresa deve
permitir percorrer todos os documentos NFS-e, revisÃµes abertas e mensagens DTE
visÃ­veis ao escritÃ³rio. Cada seÃ§Ã£o usa sua prÃ³pria pÃ¡gina de 20 registros, sem
alterar as demais seÃ§Ãµes ou o parÃ¢metro de retorno Ã  carteira. Esta decisÃ£o
remove limites silenciosos de apresentaÃ§Ã£o; nÃ£o amplia permissÃµes, nÃ£o autoriza
consulta DTE, coleta ADN, certificado real, conexÃ£o externa, custo ou
homologaÃ§Ã£o.

## D-98 â€” Auditoria de conciliaÃ§Ã£o sem limite silencioso

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. A auditoria de
conciliaÃ§Ã£o deve permitir percorrer todos os eventos visÃ­veis ao perfil jÃ¡
autorizado em pÃ¡ginas de 100 registros, preservando o filtro de aÃ§Ã£o. A medida
Ã© somente de apresentaÃ§Ã£o e consulta: nÃ£o altera o conteÃºdo imutÃ¡vel do evento,
permissÃµes, arquivos financeiros, integraÃ§Ãµes, exportaÃ§Ãµes, custo ou
homologaÃ§Ã£o.

## D-99 â€” Radar da Reforma sem corte silencioso de alertas

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de recuperaÃ§Ã£o de D-73. A consulta do Radar deve
permitir percorrer todos os alertas de reforma e fiscal jÃ¡ visÃ­veis ao
escritÃ³rio, em pÃ¡ginas de 50 registros, preservando busca, fonte e tema. A
medida somente altera a apresentaÃ§Ã£o da coleÃ§Ã£o local: nÃ£o coleta fontes,
nÃ£o valida publicaÃ§Ã£o, nÃ£o muda sua relevÃ¢ncia, nÃ£o abre URLs, nÃ£o autoriza
integraÃ§Ã£o, custo ou homologaÃ§Ã£o.

## D-100 â€” HistÃ³rico de cobranÃ§a manual recuperÃ¡vel no console

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O console da plataforma
deve permitir percorrer todas as faturas jÃ¡ pertencentes ao escritÃ³rio, em
pÃ¡ginas de 12 registros, em vez de limitar a exibiÃ§Ã£o Ã s 12 mais recentes. A
medida mantÃ©m o escopo de cada escritÃ³rio e somente apresenta o histÃ³rico jÃ¡
registrado: nÃ£o cria cobranÃ§a, nÃ£o altera valores, contratos, status,
integraÃ§Ãµes, credenciais, custo ou homologaÃ§Ã£o Asaas.

## D-101 â€” HistÃ³rico DTE recuperÃ¡vel por pÃ¡gina prÃ³pria

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O histÃ³rico de resultados
das consultas DTE deve permitir percorrer todos os itens visÃ­veis ao escritÃ³rio
em pÃ¡ginas de 30 registros, sem interferir na paginaÃ§Ã£o das mensagens DTE e
preservando os parÃ¢metros correntes da tela. A medida somente apresenta o
histÃ³rico local jÃ¡ registrado: nÃ£o prepara consulta, nÃ£o autoriza consumo, nÃ£o
chama Serpro, nÃ£o altera resultado, permissÃ£o, cobranÃ§a, custo ou homologaÃ§Ã£o.

## D-102 â€” HistÃ³rico de importaÃ§Ãµes recuperÃ¡vel no onboarding

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O onboarding deve permitir
percorrer todos os lotes de importaÃ§Ã£o jÃ¡ pertencentes ao escritÃ³rio, em pÃ¡ginas
de 20 registros, em vez de exibir somente os oito mais recentes. A medida
preserva fonte e prÃ©via selecionadas na navegaÃ§Ã£o e somente apresenta histÃ³rico
local jÃ¡ registrado: nÃ£o envia arquivo, nÃ£o confirma lote, nÃ£o altera dados,
permissÃ£o, integraÃ§Ã£o, custo ou homologaÃ§Ã£o DomÃ­nio.

## D-103 â€” Trilhas de processamento e exportaÃ§Ã£o recuperÃ¡veis na ConciliaÃ§Ã£o

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. A ConciliaÃ§Ã£o deve permitir
percorrer todos os processamentos e exportaÃ§Ãµes jÃ¡ visÃ­veis ao escritÃ³rio, em
pÃ¡ginas independentes de 20 registros, em vez de limitar cada trilha aos 12 e 8
mais recentes. Cada navegaÃ§Ã£o preserva os parÃ¢metros correntes da tela e nÃ£o
altera a outra trilha. A medida somente apresenta o histÃ³rico local existente:
nÃ£o importa, reprocessa, exporta, baixa arquivo, chama ERP, altera permissÃµes,
custo ou homologaÃ§Ã£o.

## D-104 â€” HistÃ³rico completo recuperÃ¡vel no Copiloto

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O histÃ³rico de conversas
abertas do Copiloto deve permitir percorrer todos os itens jÃ¡ visÃ­veis ao
escritÃ³rio em pÃ¡ginas de 12 registros, em vez de limitar a interface Ã s 12
conversas mais recentes. A seleÃ§Ã£o da conversa e a pÃ¡gina do histÃ³rico devem
ser preservadas entre as navegaÃ§Ãµes. A medida somente apresenta histÃ³rico local
jÃ¡ registrado: nÃ£o cria cobranÃ§a, nÃ£o altera valores, contratos, permissÃµes,
integraÃ§Ãµes, credenciais, custo ou homologaÃ§Ã£o.

## D-105 â€” Fechamentos adiados recuperÃ¡veis no console da plataforma

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O console da plataforma
deve permitir percorrer todos os fechamentos ainda adiados, em pÃ¡ginas de 30
registros, em vez de limitar a consulta Ã s 30 ocorrÃªncias mais antigas. A
navegaÃ§Ã£o deve preservar os parÃ¢metros correntes da configuraÃ§Ã£o. A medida
somente apresenta evidÃªncias locais jÃ¡ registradas: nÃ£o executa fechamento, nÃ£o
altera fatura, contrato, reserva, preÃ§o, permissÃ£o, integraÃ§Ã£o, custo ou
homologaÃ§Ã£o.

## D-106 â€” AtenÃ§Ã£o de egressÃ£o recuperÃ¡vel no detalhe do escritÃ³rio

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelas mÃ©tricas de rastreabilidade de D-73. O detalhe do escritÃ³rio
no console da plataforma deve permitir percorrer todas as tentativas Claude que
ainda exigem verificaÃ§Ã£o, em pÃ¡ginas de 20 registros, em vez de limitar a
consulta Ã s 20 mais recentes. A navegaÃ§Ã£o deve preservar os parÃ¢metros correntes
do detalhe. A medida somente apresenta auditorias locais jÃ¡ registradas: nÃ£o
repete chamada, libera ou liquida consumo, altera reserva, polÃ­tica, dado,
permissÃ£o, integraÃ§Ã£o, custo ou homologaÃ§Ã£o.

## D-107 â€” DecisÃ£o NFS-e restrita ao catÃ¡logo do escritÃ³rio

Data: 21/09/2026. Origem: executor, decisÃ£o de implementaÃ§Ã£o local autorizada
por D-55 e pelos critÃ©rios de rastreabilidade da etapa 07. Ao resolver uma
revisÃ£o NFS-e, o acumulador deve existir no catÃ¡logo da mesma empresa: regra
ativa e vigente para a data do documento ou cÃ³digo jÃ¡ observado no histÃ³rico
local da empresa. A tela deve sugerir esses cÃ³digos e recusar cÃ³digo inexistente
ou de outra empresa. A medida nÃ£o infere tratamento fiscal, nÃ£o cria regra,
lanÃ§amento, integraÃ§Ã£o, custo ou homologaÃ§Ã£o.

## D-108 â€” Parcelamentos operÃ¡vel de ponta a ponta e entrada Ãºnica na ConciliaÃ§Ã£o

Data: 22/09/2026. Origem: responsÃ¡vel ("tela de parcelamentos nÃ£o estÃ¡ funcional";
"importaÃ§Ã£o para conciliaÃ§Ã£o precisa ser revisada"). Parcelamentos: a empresa em foco
oferece a consulta de pedidos com o custo cotado; o detalhe jÃ¡ pago Ã© exibido
(consolidaÃ§Ã£o, parcelas pagas, parcela bÃ¡sica); parcelas mostram atraso e mÃªs atual; DAS
nÃ£o concluÃ­do pode ser emitido de novo com nova cotaÃ§Ã£o; "resultado a confirmar" sÃ³ Ã©
liberado por perfil que autoriza consumo, com trilha de auditoria, sem liquidar nem
estornar a reserva de tokens. ConciliaÃ§Ã£o: um Ãºnico envio (`reconciliation-upload`)
recebe todos os formatos; extrato OFX enviado tambÃ©m alimenta a fila OFX Ã— DomÃ­nio
(importaÃ§Ã£o idempotente por hash); o campo de perÃ­odo, coletado e nunca gravado, saiu do
envio; a demonstraÃ§Ã£o nÃ£o recebe arquivos. NÃ£o altera custo, preÃ§o, integraÃ§Ã£o externa
nem homologaÃ§Ã£o.

## D-109 â€” EvoluÃ§Ã£o do CICA como central operacional

Data: 23/09/2026. Origem: responsÃ¡vel, por pedido explÃ­cito de implementaÃ§Ã£o do
plano completo de evoluÃ§Ã£o. O CICA passa a ter uma central de atividades e
fechamentos prÃ³pria, independente de ERP: DomÃ­nio e Siescon podem alimentar dados
por adaptadores autorizados, mas um escritÃ³rio tambÃ©m pode trabalhar com cadastro,
documentos, confirmaÃ§Ãµes humanas e importaÃ§Ãµes no CICA. Nenhum novo conector de
banco, adquirente, agregador financeiro ou ERP de terceiro serÃ¡ incluÃ­do nesta
evoluÃ§Ã£o; a arquitetura preserva adaptadores futuros sem depender deles.

Cada colaborador tem acesso operacional completo Ã s empresas que lhe forem
atribuÃ­das, inclusive confirmaÃ§Ã£o humana de transmissÃ£o e ciÃªncia oficial, desde
que a operaÃ§Ã£o pertenÃ§a Ã  sua empresa e fique registrada. AdministraÃ§Ã£o de equipe,
contrato, limites e configuraÃ§Ã£o global permanece com proprietÃ¡rio/administrador.
Esta decisÃ£o substitui a restriÃ§Ã£o de D-39 para empresas explicitamente atribuÃ­das.

Fechamento concluÃ­do exige processamento comprovado na fonte, quando ela existir,
ou documento mais confirmaÃ§Ã£o humana no modo independente; exige tambÃ©m as
obrigaÃ§Ãµes aplicÃ¡veis aceitas. Pagamento de guia Ã© atividade separada. Prazos
legais e internos sÃ£o distintos, e modelos de atividade tÃªm exceÃ§Ãµes aprovadas por
empresa e Ã¡rea. A auditoria preserva aÃ§Ãµes, resultados, impedimentos, atribuiÃ§Ãµes,
alteraÃ§Ãµes de prazo e atividades esperadas que venceram sem conclusÃ£o.

Os pacotes usam capacidade de usuÃ¡rios internos ativos e raÃ­zes de CNPJ ativas.
Matriz e filiais continuam entidades operacionais independentes. A franquia de IA
Ã© apresentada em reais de uso CICA, com teto mensal definido pelo administrador;
dados enviados Ã  IA externa sÃ£o minimizados e mascarados por padrÃ£o. O Integra
Contador repassa o custo efetivo auditÃ¡vel, incluindo distribuiÃ§Ã£o determinÃ­stica
de descontos e ajustes, sem margem. Esta decisÃ£o substitui a estrutura comercial
por mÃ³dulos/tokens incompatÃ­vel com essas regras, sem aprovar preÃ§os ou limites
numÃ©ricos.

RelatÃ³rios e grÃ¡ficos novos serÃ£o gerados por bibliotecas JavaScript, usando um
serviÃ§o Node/TypeScript interno para PDF, XLSX e grÃ¡ficos. Modelos de relatÃ³rio
sÃ£o configurÃ¡veis; usuÃ¡rios autorizados podem exportar a qualquer momento, com a
data da fotografia dos dados e pendÃªncias visÃ­veis. A conexÃ£o de e-mail evolui
para aplicaÃ§Ã£o central Mewstack com consentimento do escritÃ³rio, preservando o
aplicativo prÃ³prio como alternativa; ativaÃ§Ã£o real continua dependente de
homologaÃ§Ã£o e custos aprovados.

## D-110 â€” Meta de completude e validaÃ§Ã£o verificÃ¡vel

Data: 23/09/2026. Origem: responsÃ¡vel. A evoluÃ§Ã£o autorizada deve ser conduzida atÃ© a completude verificÃ¡vel do escopo aprovado: cada fluxo precisa ter comportamento, testes pertinentes, inspeÃ§Ã£o de interface quando houver tela, recuperaÃ§Ã£o de falha, documentaÃ§Ã£o operacional e limite externo explicitamente registrados. Lacunas devem ser pesquisadas em fontes oficiais ou apresentadas ao responsÃ¡vel como pergunta objetiva; nenhuma resposta, integraÃ§Ã£o, preÃ§o, polÃ­tica de dados ou homologaÃ§Ã£o pode ser presumida.

â€œPerfeitoâ€ nÃ£o autoriza declarar venda, produÃ§Ã£o ou integraÃ§Ã£o externa prontos sem a evidÃªncia exigida por D-73 e etapa 12. O objetivo inclui corrigir falhas locais encontradas na revisÃ£o, mantendo dados existentes e sem criar custo, publicar, contratar ou realizar chamadas externas reais sem autorizaÃ§Ã£o especÃ­fica.

## D-111 â€” NFS-e independente com fotografia Ãºnica do DomÃ­nio Web

Data: 23/09/2026. Origem: responsÃ¡vel. Um escritÃ³rio poderÃ¡ contratar e usar somente o mÃ³dulo NFS-e, com acesso e navegaÃ§Ã£o limitados Ã s superfÃ­cies desse mÃ³dulo. Isso nÃ£o libera os demais mÃ³dulos nem cria preÃ§o, cobranÃ§a ou contrato automaticamente.

Quando a fonte for DomÃ­nio Web, o escritÃ³rio envia um backup completo uma Ãºnica vez para formar a fotografia inicial dos acumuladores. A extraÃ§Ã£o ocorre no agente controlado, com leituras permitidas e versionadas; o CICA recebe apenas os registros normalizados necessÃ¡rios, nunca acesso livre ao banco nem o backup para processamento humano pelo desenvolvedor. O arquivo e a chave sÃ£o descartados apÃ³s a extraÃ§Ã£o concluÃ­da ou a falha terminal, preservando lote, hash, versÃ£o do extrator, hora da fotografia, empresas vinculadas, contagens e erros auditÃ¡veis.

Cada acumulador descoberto serÃ¡ vinculado Ã  empresa de origem e persistido como observaÃ§Ã£o de catÃ¡logo. Novas regras, acumuladores e decisÃµes adicionados nas telas serÃ£o registrados como novos eventos e passarÃ£o a compor o histÃ³rico, sem apagar a fotografia inicial. A exportaÃ§Ã£o para as rotinas automÃ¡ticas do DomÃ­nio serÃ¡ gerada no formato homologado, por empresa e competÃªncia, com prÃ©via, hash, evidÃªncia e estado separado de â€œarquivo geradoâ€, â€œdisponibilizadoâ€ e â€œimportado confirmadoâ€. O CICA nÃ£o alegarÃ¡ baixa ou importaÃ§Ã£o concluÃ­da sem retorno verificÃ¡vel da rotina.

A primeira leitura nÃ£o prova um layout de backup nem autoriza extraÃ§Ã£o real: o contrato tÃ©cnico do backup DomÃ­nio Web, um arquivo de teste autorizado e a homologaÃ§Ã£o do extrator continuam requisitos da etapa 12. A pesquisa oficial confirma que rotinas automÃ¡ticas usam os acumuladores configurados e podem ler arquivos de pasta por empresa/competÃªncia; o produto deve separar configuraÃ§Ã£o, geraÃ§Ã£o do arquivo e confirmaÃ§Ã£o da rotina. [DomÃ­nio: rotinas automÃ¡ticas](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=12051), [DomÃ­nio: acumuladores em NFS-e](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=10162).

## D-112 ? Pacote NFS-e permanece de conferencia ate homologacao

Data: 23/09/2026. Origem: pesquisa oficial e D-111. A documentacao publica do DomÃ­nio confirma que rotinas automaticas exigem configuracao por empresa, competencia e importador, mas nao publica o schema do backup `.dom` nem um contrato que vincule XML NFS-e, acumulador e rotina de importacao. Assim, o ZIP atual e um pacote privado de conferencia e evidencia: nao pode ser chamado de arquivo importavel nem habilitar confirmacao de importacao.

A liberacao dependera do layout tecnico autorizado, de uma amostra descartavel, da configuracao da rotina no ambiente autorizado e de retorno verificavel. Q-39 consolida esses requisitos. Referencias: [rotina de importacao via API](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=7247), [rotinas automaticas da Escrita](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=4364).

## D-113 ? Cadastro manual de acumulador exige crit?rio expl?cito

Data: 23/09/2026. Origem: solicita??o do respons?vel para manter hist?rico perfeito de acumuladores adicionados pela tela. Um acumulador criado manualmente ? um registro de cat?logo e hist?rico para a empresa; sem campos de correspond?ncia aprovados, ele n?o classifica NFS-e automaticamente. A classifica??o autom?tica exige uma regra n?o vazia, expl?cita e audit?vel. Caso contr?rio, a NFS-e segue para revis?o humana.

## D-114 ? Superf?cie exclusiva do produto NFS-e

Data: 23/09/2026. Origem: D-111 e solicita??o do respons?vel. Quando um escrit?rio tiver NFS-e como ?nico m?dulo habilitado de forma expl?cita, a entrada da ?rea autenticada deve levar ? central NFS-e e a navega??o n?o mostrar? a central de atividades nem os modelos operacionais. Cadastro de empresas, certificados, equipe e configura??o inicial permanecem como superf?cies auxiliares necess?rias ao pr?prio NFS-e. As rotas de atividades devem recusar esse recorte, inclusive por URL direta.

## D-115 - Exportacao financeira duravel

Data: 23/09/2026. Origem: D-109 e D-110. A exportacao PDF/XLSX de DRE ou caixa
cria uma solicitacao persistida com fotografia criptografada, hash, empresa, solicitante
e formato antes de ser entregue ao Celery. O worker deve revalidar a associacao ativa
do solicitante e seu acesso atual a empresa antes de renderizar. O arquivo gerado e
privado; o download tambem revalida o escopo atual. Reentrega, queda de worker e
artefato ausente devem permanecer visiveis como estados recuperaveis, sem gerar
resultado duplicado ou expor arquivo de outro escritorio.

A exportacao continua livre para usuario autorizado: nao ha aprovacao adicional. A
retencao definitiva dos artefatos e a operacao em producao continuam dependentes das
politicas e da homologacao da etapa 12.

## D-116 - Edicao versionada do mapa DRE

Data: 23/09/2026. Origem: D-109 e D-110. O escritorio administra o mapa DRE
pela interface, com conta, grupo e sinal. Salvar nunca altera um mapa ja usado: o CICA
valida o conjunto inteiro, cria uma nova versao completa, torna somente ela ativa e
preserva todas as versoes e linhas anteriores. Contas duplicadas, grupo ausente ou sinal
fora de -1/1 impedem o salvamento. A acao fica restrita a administrador/proprietario e
registra a versao, quantidade de contas e autor na auditoria.

## D-117 - Relatorios do Copiloto usam somente o renderizador JavaScript

Data: 23/09/2026. Origem: D-109 e D-110. PDF e XLSX exportados pelo Copiloto
usam a mesma fotografia restrita e o servico Node/TypeScript de relatorios usado
pelas entregas financeiras. ReportLab e OpenPyXL deixam de gerar esses artefatos;
as bibliotecas Python de leitura/importacao permanecem fora desta decisao. Sem URL
interna e segredo configurados, a exportacao responde indisponivel de forma explicita
e nao produz versao alternativa. A fotografia, a verificacao de permissao, o hash e a
auditoria continuam obrigatorios antes da resposta ao usuario.

## D-118 - Conferencia de folha por fotografias agregadas

Data: 23/09/2026. Origem: D-109 e D-110. A ficha da empresa permite comparar duas
fotografias de folha da mesma competencia, mostrando a fonte, os totais agregados, as
metricas ausentes e cada diferenca acima da tolerancia configurada no pedido. A tela nao
calcula folha, nao mostra dado individual de trabalhador e nao chama fonte externa. Apenas
fotografias da empresa que o usuario ja pode acessar podem ser escolhidas; fontes manuais
ou documentais continuam identificadas como tais. A conferencia e leitura explicavel, e o
tratamento de uma diferenca permanece vinculado a atividade operacional responsavel.

## D-119 - Tratamento da divergencia de folha abre a fila no mesmo contexto

Data: 23/09/2026. Origem: D-118 e D-110. A conferencia de fotografias da folha deve
levar diretamente para as atividades de folha da mesma empresa e competencia, sem marcar
qualquer atividade como concluida ou presumir causa da divergencia. A central de atividades
aceita competencia mensal como filtro explicito na URL, combinado com empresa e area.
Competencia malformada nao altera a fila nem e convertida silenciosamente para outro mes.

## D-120 - Prioridade operacional deterministica e estados de fonte visiveis

Data: 23/09/2026. Origem: plano aprovado, secoes 3.1 e 4.2. A area de trabalho resume
todas as atividades abertas do escopo autorizado por atraso, vencimento no dia, proximos
sete dias, impedimento e fonte indisponivel. Cada numero abre a central com o filtro
correspondente na URL. Esses grupos se sobrepoem porque representam dimensoes independentes;
nenhum total deve ser apresentado como soma dos outros. A fila aceita a situacao de
atualizacao como filtro separado do estado de trabalho. A ordenacao permanece deterministica
por prazo, sem IA ocultar, reordenar ou dispensar atividade.

## D-121 - Gestao de carteira mostra distribuicao, nao produtividade presumida

Data: 23/09/2026. Origem: plano aprovado, secao 3.2. Apenas proprietario e administrador
veem na area de trabalho a distribuicao de atividades abertas por membro ativo do escritorio,
com atrasadas e impedidas separadas. Cada linha abre a fila daquele responsavel; tambem existe
o recorte de atividades sem responsavel. Os numeros descrevem atribuicao e estado atual do
trabalho no escopo autorizado, nao avaliam produtividade, disponibilidade individual ou
qualidade do profissional. Membros sem atividade seguem visiveis para distinguir capacidade
sem trabalho atribuido de ausencia da equipe.

## D-122 - Configuracao inicial retomavel conduz para a proxima acao concreta

Data: 23/09/2026. Origem: plano aprovado, secao 3.4, e revisao da superficie existente. O assistente de configuracao deve usar exclusivamente o estado persistido do escritorio para indicar cada etapa concluida ou pendente e levar o owner/administrador para a tela exata que resolve a pendencia: identificacao do escritorio, fonte de dados, empresas, modelos de atividades, modulos e contrato, equipe, limites e MFA. Ele pode ser interrompido e retomado sem perder estado; nao cria empresas, modelos, modulos, franquias, integracoes ou operacoes tarifadas automaticamente. Configuracao pendente de uma fonte ou servico continua sem bloquear recursos independentes.


## D-123 â€” Carteira explÃ­cita e revogaÃ§Ã£o sem acesso legado

Data: 24/09/2026. Origem: meta aprovada de conclusÃ£o da central operacional e D-109. Colaboradores precisam de atribuiÃ§Ã£o ativa para consultar uma empresa, inclusive em escritÃ³rios sem CRMew. A ausÃªncia ou revogaÃ§Ã£o da Ãºltima atribuiÃ§Ã£o nunca concede acesso ao escritÃ³rio inteiro. ProprietÃ¡rio/administrador mantÃ©m visÃ£o total local; quando existe controle externo, sua validade e seus limites continuam obrigatÃ³rios. Membro ou escritÃ³rio inativo nÃ£o recebe carteira nem capacidades. A mesma fronteira deve valer para consulta, capacidade por empresa e capacidade agregada. NÃ£o criar atribuiÃ§Ãµes para preservar silenciosamente o acesso legado.

## D-124 â€” OrdenaÃ§Ã£o pelo prazo efetivo da atividade

Data: 24/09/2026. Origem: correÃ§Ã£o aprovada na meta da central operacional. A prÃ©via e a fila ordenam pelo mesmo prazo usado nos indicadores: prazo interno quando preenchido; caso contrÃ¡rio, prazo legal. Atividades sem qualquer prazo ficam apÃ³s as datadas, com desempate estÃ¡vel. Uma atividade futura com prazo interno nÃ£o precede uma atividade atrasada apenas porque esta tem somente prazo legal.

## D-125 â€” VisÃ£o geral comeÃ§a no trabalho pessoal

Data: 24/09/2026. Origem: meta aprovada e diagnÃ³stico da VisÃ£o geral. A entrada padrÃ£o Ã© Meu trabalho, filtrada pelo responsÃ¡vel atual inclusive para administradores. Carteira mostra atividades das empresas autorizadas, sem atribuir tarefas sem responsÃ¡vel Ã  pessoa. GestÃ£o Ã© exclusiva de proprietÃ¡rio/administrador. Os recortes, filtros e pÃ¡ginas sÃ£o explÃ­citos na URL; links de indicadores mantÃªm o mesmo recorte e mostram somente trabalho aberto. A agenda exibe atraso, hoje, prÃ³ximos sete dias, posteriores e sem prazo, sem limite silencioso de seis itens. MÃ©tricas genÃ©ricas, filas de mÃ³dulos e gestÃ£o de equipe ficam fora da agenda pessoal. A visualizaÃ§Ã£o da carteira nÃ£o amplia permissÃ£o de empresa. Suporte permanece limitado ao escopo autorizado; NFS-e exclusivo preserva sua entrada prÃ³pria.

## D-126 â€” RecorrÃªncia mensal recuperÃ¡vel por atribuiÃ§Ã£o

Data: 24/09/2026. Origem: meta de geraÃ§Ã£o recorrente aprovada. Modelos mensais ativos atribuÃ­dos pelo administrador passam a ter cursor de prÃ³xima competÃªncia. A primeira execuÃ§Ã£o automÃ¡tica comeÃ§a no mÃªs corrente, sem inventar obrigaÃ§Ãµes retroativas; depois retoma competÃªncias nÃ£o executadas. Cada atribuiÃ§Ã£o Ã© bloqueada em transaÃ§Ã£o e o cursor avanÃ§a junto das atividades e auditoria. A execuÃ§Ã£o processa atÃ© 12 competÃªncias por atribuiÃ§Ã£o e retoma o restante no ciclo seguinte. Pausar/reativar pela aÃ§Ã£o administrativa reinicia a referÃªncia automÃ¡tica no mÃªs corrente, sem apagar atividades antigas nem gerar meses da pausa. HistÃ³rico manual continua explÃ­cito.

EscritÃ³rios inativos, demonstraÃ§Ãµes, empresas inativas, modelos pausados e contratos NFS-e exclusivos nÃ£o geram atividades automÃ¡ticas. Limites externos vencidos e ciclo suspenso/arquivado/provisionando impedem geraÃ§Ã£o. ResponsÃ¡vel sem vÃ­nculo e carteira ativos nÃ£o recebe nova tarefa: a atividade fica sem responsÃ¡vel com evento explicativo, sem ampliar acesso. Erro em uma atribuiÃ§Ã£o mantÃ©m o cursor e registra falha auditÃ¡vel sem dados sensÃ­veis; nÃ£o bloqueia as demais. A execuÃ§Ã£o automÃ¡tica tem autor de sistema, sem simular aprovaÃ§Ã£o humana ou concluir trabalho. O agendador roda a cada hora; sua operaÃ§Ã£o publicada e concorrÃªncia real PostgreSQL exigem homologaÃ§Ã£o.

## D-127 â€” Fechamento exige requisitos atuais, alÃ©m do estado da tarefa

Data: 24/09/2026. Origem: implementaÃ§Ã£o da regra aprovada em D-109. A avaliaÃ§Ã£o de fechamento deve revalidar evidÃªncia, processamento obrigatÃ³rio fechado e obrigaÃ§Ã£o obrigatÃ³ria aceita; marcar a tarefa como concluÃ­da nÃ£o substitui esses requisitos. A conclusÃ£o manual e a avaliaÃ§Ã£o agregada compartilham a mesma regra. Fonte indisponÃ­vel ou desatualizada impede comprovar conclusÃ£o; exigÃªncia de fonte integrada tambÃ©m nÃ£o Ã© satisfeita por integraÃ§Ã£o nÃ£o configurada. No modo documental/humano, integraÃ§Ã£o nÃ£o configurada nÃ£o bloqueia por si sÃ³. A exigÃªncia source_or_human pede uma dessas duas comprovaÃ§Ãµes: um documento isolado nÃ£o simula confirmaÃ§Ã£o humana. Dispensa exige motivo, responsÃ¡vel, data e evidÃªncia, preservando o histÃ³rico; nÃ£o exige processamento ou transmissÃ£o do item dispensado. Pagamento permanece independente. A avaliaÃ§Ã£o nÃ£o altera nem apaga conclusÃµes anteriores; informa requisitos ausentes. Esta correÃ§Ã£o de domÃ­nio antecede sua exposiÃ§Ã£o no painel e nÃ£o homologa fontes externas.

## D-128 â€” Fechamentos da carteira com cobertura explÃ­cita

24/09/2026. A VisÃ£o geral apresenta os requisitos cadastrados de fechamento por empresa autorizada, competÃªncia selecionada e Ã¡rea contÃ¡bil/fiscal/folha. A competÃªncia inicial Ã© o mÃªs corrente explicitamente exibido, ajustÃ¡vel na URL. O resumo sempre considera todos os responsÃ¡veis daquela empresa, mesmo na agenda pessoal. Requisitos sÃ£o as atividades que exigem processamento fechado ou obrigaÃ§Ã£o aceita; uma tarefa de pagamento isolada nÃ£o integra esse conjunto. AusÃªncia de requisitos significa cobertura nÃ£o configurada, nunca empresa fechada. O rÃ³tulo positivo serÃ¡ Requisitos comprovados, acompanhado do aviso de que a cobertura depende dos modelos cadastrados. Cada requisito mostra prazo, responsÃ¡vel, atualizaÃ§Ã£o, causa e acesso ao histÃ³rico/evidÃªncias. PaginaÃ§Ã£o Ã© por empresas, sem cortar silenciosamente a carteira. Isso nÃ£o presume completude de obrigaÃ§Ãµes legais nem capacidades ainda nÃ£o homologadas.

## D-129 â€” RevisÃ£o NFS-e alimenta a central pelo resultado local

24/09/2026. Casos de revisÃ£o NFS-e terÃ£o vÃ­nculo Ãºnico com atividade fiscal. Captura cria atividade sem prazo ou responsÃ¡vel inventados, usando a competÃªncia de emissÃ£o quando disponÃ­vel. A decisÃ£o humana no mÃ³dulo conclui a atividade e registra evidÃªncia com autor e data, na mesma transaÃ§Ã£o do caso, histÃ³rico de acumuladores e artefato. A atividade nÃ£o pode ser concluÃ­da separadamente enquanto a revisÃ£o estiver aberta. Processamento local revisado nÃ£o Ã© fechamento/importaÃ§Ã£o no DomÃ­nio, pagamento ou aceitaÃ§Ã£o oficial. Repetir sincronizaÃ§Ã£o nÃ£o duplica atividade/evidÃªncia/eventos; o vÃ­nculo permite recompor registros anteriores explicitamente. DemonstraÃ§Ãµes nÃ£o geram atividade persistida por essa ponte; a entrada NFS-e exclusiva permanece a mesma.

## D-130 â€” Atividade de Triagem acompanha arquivamento comprovado

24/09/2026. Itens com empresa identificada geram atividade geral vinculada, sem prazo ou responsÃ¡vel inventados. Itens sem empresa continuam na fila prÃ³pria da Triagem. AprovaÃ§Ã£o para arquivar nÃ£o conclui trabalho; falha/rejeiÃ§Ã£o gera impedimento. Somente estado arquivado com data, destino e hash coincidente com o conteÃºdo cria evidÃªncia de conclusÃ£o local, sem fechamento de ERP ou obrigaÃ§Ã£o oficial. TransiÃ§Ãµes humanas e retornos do agente atualizam a atividade na transaÃ§Ã£o existente. RepetiÃ§Ã£o preserva evidÃªncias e nÃ£o duplica tarefas. VÃ­nculo com empresa diferente Ã© recusado, sem transferir histÃ³rico silenciosamente. RejeiÃ§Ã£o permanece impedimento documental, nÃ£o dispensa automÃ¡tica. DemonstraÃ§Ãµes nÃ£o geram projeÃ§Ãµes persistidas.

## D-131 â€” AÃ§Ã£o na origem e permissÃ£o consistente da atividade

24/09/2026. Atividades vinculadas Ã  NFS-e/Triagem orientam a prÃ³xima aÃ§Ã£o para o registro de origem, com estado local visÃ­vel. FormulÃ¡rios genÃ©ricos nÃ£o substituem essa decisÃ£o. O acesso ao mÃ³dulo permanece condicionado Ã s permissÃµes existentes; vÃ­nculo divergente de escritÃ³rio/empresa nÃ£o produz link. Consulta da atividade e alteraÃ§Ã£o sÃ£o permissÃµes distintas: auditor/financeiro consultam a carteira autorizada, mas nÃ£o registram evidÃªncia, impedimento ou conclusÃ£o. ServiÃ§os revalidam carteira vigente e perfil; telas tambÃ©m respeitam suporte somente leitura. Nenhum link executa decisÃ£o ou ciÃªncia automaticamente.

## D-132 â€” AtribuiÃ§Ã£o explÃ­cita e histÃ³rico de redistribuiÃ§Ã£o

24/09/2026. ProprietÃ¡rio/administrador atribui ou remove responsÃ¡vel de atividade aberta no detalhe, com motivo obrigatÃ³rio. DestinatÃ¡rio deve ser usuÃ¡rio e membro ativos, com perfil operacional e carteira vigente da empresa; a aÃ§Ã£o nunca concede acesso. Atividade encerrada preserva sua atribuiÃ§Ã£o histÃ³rica. AlteraÃ§Ãµes concorrentes detectam o responsÃ¡vel anterior esperado e recusam sobrescrita silenciosa. Evento e auditoria guardam responsÃ¡veis anterior/novo, autor e motivo. Remover responsÃ¡vel recoloca trabalho na carteira compartilhada. Aplica-se Ã s atividades avulsas, recorrentes e de mÃ³dulos, sem modificar o responsÃ¡vel padrÃ£o dos modelos ou inventar prazo.

## D-133 â€” Ordem temporal e repetiÃ§Ã£o das observaÃ§Ãµes

24/09/2026. ObservaÃ§Ãµes de fontes usam instante explÃ­cito com fuso quando informado. RepetiÃ§Ã£o exata de conteÃºdo, fonte, atividade e instante retorna o registro existente. Retorno antigo permanece no histÃ³rico sem sobrescrever valor mais recente; processamento e obrigaÃ§Ã£o sÃ£o avaliados separadamente. Empate conflitante numa dimensÃ£o nÃ£o escolhe vencedor pela ordem de chegada: conserva valor e marca desatualizaÃ§Ã£o para conferÃªncia. Falha de consulta nÃ£o altera processamento/obrigaÃ§Ã£o. AtualizaÃ§Ã£o da fonte nÃ£o recua sua Ãºltima fotografia. Somente estados efetivamente aplicados podem reabrir uma atividade concluÃ­da. Adaptadores devem reutilizar o instante original para reconhecer repetiÃ§Ã£o; chamadas sem instante representam novas observaÃ§Ãµes. Isso prepara a integraÃ§Ã£o e nÃ£o constitui homologaÃ§Ã£o de uma fonte.

Complemento D-133: observaÃ§Ã£o bem-sucedida que efetivamente aplica processamento ou obrigaÃ§Ã£o registra evidÃªncia vinculada ao ID da observaÃ§Ã£o e Ã  data original. NÃ£o conclui automaticamente o trabalho. Retorno histÃ³rico sem aplicaÃ§Ã£o, falha e conflito sem dado aplicado nÃ£o criam comprovaÃ§Ã£o nova.

## D-134 â€” Tratamento de arquivo da ConciliaÃ§Ã£o na central

24/09/2026. Uma atividade por arquivo acompanha leitura, revisÃ£o e tratamento local dos movimentos. Leitura ou sugestÃµes nÃ£o concluem a atividade. Cada movimento deve estar integralmente conciliado com evidÃªncia, ter lanÃ§amento aprovado/exportado da revisÃ£o vigente, ou estar explicitamente ignorado por decisÃ£o/regra registrada. Arquivo sem movimentos ou com erros nÃ£o comprova conclusÃ£o. Nova revisÃ£o ou desfazimento reavalia a atividade e preserva as evidÃªncias anteriores. ConclusÃ£o local nÃ£o confirma exportaÃ§Ã£o/importaÃ§Ã£o no ERP. RepetiÃ§Ãµes e reprocessamentos do mesmo arquivo usam a mesma atividade; responsÃ¡vel/prazo nÃ£o sÃ£o presumidos. Acesso permanece limitado Ã  empresa.

## D-135 â€” Reconfirmar conciliaÃ§Ã£o preservando decisÃµes

24/09/2026. RelaÃ§Ã£o desfeita pode ser confirmada novamente, apÃ³s revalidar empresa, evidÃªncia, equilÃ­brio e saldo disponÃ­vel dos dois lados. Preservar cada confirmaÃ§Ã£o e desfazimento em histÃ³rico prÃ³prio com valor, evidÃªncia, estado, autor e data; conteÃºdo documental nÃ£o vai para logs genÃ©ricos. RelaÃ§Ã£o jÃ¡ confirmada continua recusando nova alocaÃ§Ã£o. Desfazimento repetido nÃ£o cria outra decisÃ£o. Registros anteriores sem histÃ³rico recebem fotografia identificada como legado antes da alteraÃ§Ã£o; nÃ£o inventar autor/data de confirmaÃ§Ã£o perdidos. ProjeÃ§Ã£o da atividade e histÃ³rico integram a mesma transaÃ§Ã£o.

## D-136 â€” Abrir o arquivo da atividade na ConciliaÃ§Ã£o

24/09/2026. A atividade de ConciliaÃ§Ã£o abre a tela existente com processamentos e movimentos restritos ao arquivo autorizado. Filtro fica na URL, persiste na paginaÃ§Ã£o e busca; arquivo invÃ¡lido ou fora da carteira retorna 404, sem abrir uma fila ampla por engano. Identificar arquivo/empresa, permitir voltar Ã  atividade e remover o filtro explicitamente. Indicadores gerais e exportaÃ§Ãµes continuam identificados como visÃ£o da carteira. NavegaÃ§Ã£o nÃ£o executa processamento nem confirmaÃ§Ã£o. PermissÃµes do mÃ³dulo e empresa sÃ£o revalidadas no destino; a atividade nÃ£o oferece conclusÃ£o genÃ©rica para substituir o fluxo de origem.

## D-137 â€” HistÃ³rico consultÃ¡vel da conciliaÃ§Ã£o no movimento

24/09/2026. Detalhe do movimento apresenta decisÃµes preservadas, mais recentes primeiro, com paginaÃ§Ã£o independente, estado, valor, lanÃ§amento, autor e data disponÃ­veis. Fotografia legada Ã© identificada, nÃ£o datada artificialmente; ausÃªncia de autor nÃ£o implica decisÃ£o humana nem automÃ¡tica. EvidÃªncia Ã© texto escapado, nunca HTML executÃ¡vel. Consulta exige a mesma empresa e mÃ³dulo do movimento e nÃ£o cria decisÃµes ou altera conciliaÃ§Ãµes.

## D-138 â€” Entrada de totais de folha por arquivo

24/09/2026. Fluxo existente de prÃ©via/confirmaÃ§Ã£o aceita CSV/XLSX de totais agregados da folha, uma empresa/competÃªncia/referÃªncia por linha, sem dados pessoais de trabalhadores. CompetÃªncia usa primeiro dia do mÃªs; valores vazios permanecem ausentes, nÃ£o zero. Entrada Ã© documento informado, jamais retorno oficial. Empresa deve corresponder Ã  fonte autorizada. Lote invÃ¡lido nÃ£o grava fotografias parciais. RepetiÃ§Ã£o da referÃªncia com os mesmos dados nÃ£o duplica; conteÃºdo diferente exige referÃªncia nova, preservando o anterior. A comparaÃ§Ã£o existente passa a ter entrada operacional; sua ligaÃ§Ã£o com atividades e homologaÃ§Ã£o ERP permanecem entregas distintas.

## D-139 â€” ConferÃªncia da folha na central

24/09/2026. Receber fotografias da folha gera uma atividade de conferÃªncia por empresa/competÃªncia, sem atribuir pessoa ou prazo presumidos. Nova fotografia recebida reabre conferÃªncia concluÃ­da/dispensada, preserva responsÃ¡vel e evidÃªncias, e exige confirmaÃ§Ã£o humana posterior ao novo recebimento. Igualdade de totais ou simples importaÃ§Ã£o nÃ£o conclui trabalho. Reenvio idÃªntico nÃ£o reabre. A referÃªncia da fotografia mais recentemente cadastrada identifica a revisÃ£o, mesmo se sua observaÃ§Ã£o de origem for antiga. Esta atividade nÃ£o representa fechamento de ERP ou obrigaÃ§Ã£o governamental; comparaÃ§Ãµes continuam na ficha da empresa. RecomposiÃ§Ã£o de registros legados Ã© explÃ­cita por escritÃ³rio.

## D-140 â€” Contexto da conferÃªncia por competÃªncia

24/09/2026. Atividade da folha abre a ficha da empresa com fotografias e seletores de comparaÃ§Ã£o limitados Ã  sua competÃªncia. Filtro explÃ­cito na URL persiste na paginaÃ§Ã£o e envio da comparaÃ§Ã£o; data invÃ¡lida Ã© recusada. Retorno Ã  atividade serve para registrar evidÃªncia/conclusÃ£o humana. Consultar ou comparar nÃ£o conclui atividade. PermissÃµes da empresa sÃ£o revalidadas e nenhum prazo/obrigaÃ§Ã£o Ã© inferido pelo filtro.

## D-141 â€” PrÃ©via dos totais antes da importaÃ§Ã£o

24/09/2026. ProprietÃ¡rio/administrador vÃª linhas paginadas do arquivo da folha antes de confirmar: empresa identificada na fonte, competÃªncia, referÃªncia, pessoas e valores originais. Campos vazios sÃ£o identificados; empresa nÃ£o localizada nÃ£o Ã© associada por aproximaÃ§Ã£o. PrÃ©via nÃ£o grava fotografias, nÃ£o valida conclusÃ£o nem dispensa a validaÃ§Ã£o integral na confirmaÃ§Ã£o. Apenas usuÃ¡rios autorizados a administrar a importaÃ§Ã£o acessam o conteÃºdo do lote.

## D-142 â€” AnÃ¡lise de comunicaÃ§Ã£o DTE na central

24/09/2026. Mensagem persistida da Caixa Postal gera atividade de anÃ¡lise por mensagem, sem prazo/competÃªncia legal presumidos. Monitoramento nÃ£o provoca ciÃªncia. Abertura comprovada registra evidÃªncia de consulta, mas somente anÃ¡lise humana conclui o trabalho local; isso nÃ£o comprova cumprimento da demanda. Abertura com resultado incerto impede conclusÃ£o atÃ© esclarecimento pela rotina existente, sem repetir chamada automaticamente. RepetiÃ§Ã£o de observaÃ§Ãµes nÃ£o duplica atividade/prova. ServiÃ§o de abertura revalida carteira vigente, alÃ©m de permissÃ£o de ciÃªncia, antes de reservar consumo ou chamar o provedor.

## D-143 â€” ConfirmaÃ§Ã£o DTE posterior ao teor disponÃ­vel

24/09/2026. Quando existe abertura comprovada, a anÃ¡lise exige confirmaÃ§Ã£o humana identificada, registrada e observada apÃ³s a abertura. O requisito consulta o recibo mesmo se a projeÃ§Ã£o da central falhar. Novo comprovante reabre conclusÃ£o ou dispensa anterior quando nÃ£o hÃ¡ confirmaÃ§Ã£o humana posterior vÃ¡lida; recomposiÃ§Ã£o nÃ£o reabre anÃ¡lise jÃ¡ comprovada apÃ³s aquele recibo. Resultado aberto sem data ou conteÃºdo Ã© insuficiente. EvidÃªncias e eventos anteriores permanecem no histÃ³rico.

## D-144 â€” Contexto entre anÃ¡lise e mensagem DTE

24/09/2026. A atividade oferece link ao resumo local da mensagem correspondente quando empresa, escritÃ³rio e acesso ao Integra forem vÃ¡lidos. O resumo oferece retorno Ã  atividade vinculada, com escopo novamente conferido. GET nÃ£o abre teor no provedor nem conclui anÃ¡lise; a confirmaÃ§Ã£o legal permanece no fluxo explÃ­cito existente. Sem acesso ao mÃ³dulo, a atividade informa a restriÃ§Ã£o e preserva o registro de evidÃªncia humana autorizado.

## D-145 â€” AnÃ¡lise do Radar vinculada por escolha humana

24/09/2026. PublicaÃ§Ã£o pÃºblica nÃ£o gera tarefas para todas as empresas. UsuÃ¡rio operacional vincula uma publicaÃ§Ã£o Ã  empresa autorizada com justificativa de anÃ¡lise; atividade Ãºnica por publicaÃ§Ã£o/empresa, inicialmente atribuÃ­da ao prÃ³prio usuÃ¡rio. NÃ£o presume competÃªncia, prazo legal, aplicabilidade tributÃ¡ria nem aceite oficial. VersÃ£o observada preserva tÃ­tulo, URL e classificaÃ§Ã£o; mudanÃ§a nesses dados reabre conclusÃ£o/dispensa e exige confirmaÃ§Ã£o humana posterior. Recoleta idÃªntica nÃ£o duplica nem reabre; reclassificaÃ§Ã£o como geral preserva o vÃ­nculo para revisÃ£o humana, sem cancelar silenciosamente o trabalho. Coleta apenas atualiza vÃ­nculos jÃ¡ escolhidos e nÃ£o faz novas atribuiÃ§Ãµes.

## D-146 â€” Acesso DCTFWeb revalidado antes do consumo e da execuÃ§Ã£o

24/09/2026. Consulta de documento DCTFWeb exige solicitante identificado, usuÃ¡rio e vÃ­nculo ativos, perfil operacional, empresa autorizada e mÃ³dulo Guias vigente. ServiÃ§o verifica antes de reservar consumo; worker verifica novamente antes da chamada. SolicitaÃ§Ã£o sem responsÃ¡vel ou com acesso revogado falha sem chamar provedor e libera a reserva ainda nÃ£o consumida. Resultado incerto de chamada jÃ¡ iniciada mantÃ©m o tratamento anterior, sem liberar nem repetir por inferÃªncia. A verificaÃ§Ã£o nÃ£o constitui homologaÃ§Ã£o da declaraÃ§Ã£o ou aceite oficial.

## D-147 â€” Guias e PARCSN exigem autorizaÃ§Ã£o vigente na execuÃ§Ã£o

24/09/2026. Aplicar a verificaÃ§Ã£o de D-146 tambÃ©m Ã  emissÃ£o de guias (mÃ³dulo Guias) e operaÃ§Ãµes PARCSN (mÃ³dulo Integra). Exigir solicitante identificado antes da reserva e revalidar usuÃ¡rio, vÃ­nculo, perfil, empresa, mÃ³dulo e carteira antes da chamada. Recusa anterior Ã  chamada libera apenas reserva nÃ£o executada e registra falha. Nenhuma autorizaÃ§Ã£o antiga ou ausÃªncia de ator concede acesso por compatibilidade. Resultados de chamadas jÃ¡ iniciadas exigem tratamento separado da revogaÃ§Ã£o prÃ©via.

## D-148 â€” EmissÃ£o de guia com resultado incerto

24/09/2026. Erro de transporte apÃ³s iniciar a chamada ou retorno sem PDF vÃ¡lido deixa a guia em Resultado a confirmar; preserva reserva, protocolo e retorno disponÃ­vel, sem declarar emissÃ£o, pagamento ou gratuidade. Estado impede reemissÃ£o, reprocessamento do worker e promoÃ§Ã£o por nova apuraÃ§Ã£o/documentos. Falhas anteriores com cÃ³digo integration serÃ£o reclassificadas para conferÃªncia, sem alterar retroativamente consumo. Carteira oferece filtro prÃ³prio e inclui esses casos nas pendÃªncias; detalhe orienta conferir fornecedor/consumo antes de qualquer nova aÃ§Ã£o. RecuperaÃ§Ã£o financeira exige evidÃªncia, sem liberaÃ§Ã£o automÃ¡tica por timeout.

## D-149 â€” CorreÃ§Ã£o do proprietÃ¡rio: reemissÃ£o permitida com custo adicional

24/09/2026. O proprietÃ¡rio corrigiu explicitamente D-148: pode haver reemissÃ£o, com custo adicional por guia. A proibiÃ§Ã£o de reemitir foi uma inferÃªncia do implementador e nÃ£o representa o comportamento aprovado. Consultar o proprietÃ¡rio antes de definir novas regras de fluxo ou cobranÃ§a; nÃ£o presumir valores. EstÃ¡ pendente a resposta sobre adicional como repasse do custo efetivo Serpro sem margem ou tarifa prÃ³pria CICA. Preservar evidÃªncias, resultados incertos e consumo de tentativas anteriores; a possibilidade de nova emissÃ£o nÃ£o comprova que a anterior falhou ou foi gratuita. CÃ³digo provisÃ³rio de bloqueio nÃ£o estÃ¡ entregue como soluÃ§Ã£o final e precisa ser substituÃ­do pelo fluxo autorizado de reemissÃ£o cobrada.

## D-150 â€” PreservaÃ§Ã£o tÃ©cnica das tentativas de guia

24/09/2026. Detalhamento tÃ©cnico da preservaÃ§Ã£o jÃ¡ exigida por D-149 e pela auditoria do plano: cada tentativa mantÃ©m fotografias imutÃ¡veis da solicitaÃ§Ã£o e dos estados observados, com referÃªncia ao consumo, solicitante, dados da guia, protocolo e retorno criptografado. Antes de iniciar outra tentativa, preservar o resultado existente e limpar os campos de retorno da nova tentativa, impedindo associaÃ§Ã£o de protocolo antigo a resposta nova. HistÃ³rico legado preserva apenas o estado disponÃ­vel, sem fabricar eventos anteriores. Este trabalho nÃ£o define tarifa, liberaÃ§Ã£o de reemissÃ£o ou nova regra comercial; essas mudanÃ§as continuam dependentes da resposta de D-149.

## D-151 â€” Consulta do histÃ³rico de guias

24/09/2026. ExposiÃ§Ã£o da auditoria jÃ¡ prevista: ficha da guia apresenta estados preservados por tentativa, dos mais recentes aos mais antigos, com data, responsÃ¡vel disponÃ­vel no escritÃ³rio, protocolo e distinÃ§Ã£o de registro legado/fictÃ­cio. PaginaÃ§Ã£o de 20 eventos segue os histÃ³ricos existentes. Download de PDF salvo de tentativa emitida revalida escritÃ³rio, carteira e mÃ³dulo, sem chamada ao fornecedor. NÃ£o exibir retorno bruto na pÃ¡gina nem inferir custo ou pagamento a partir do estado. Sem alteraÃ§Ã£o da decisÃ£o comercial pendente de D-149.

## D-152 â€” CorreÃ§Ã£o do escopo de consulta das integraÃ§Ãµes

24/09/2026. CorreÃ§Ã£o tÃ©cnica do isolamento jÃ¡ exigido pelo plano e pelas concessÃµes por empresa: consulta de Guias/Integra deve intersectar carteira e mÃ³dulo na mesma concessÃ£o. Uma concessÃ£o de Guias na empresa A nÃ£o autoriza Guias na empresa B cuja concessÃ£o contÃ©m somente outro mÃ³dulo. Aplicar Ã s pÃ¡ginas e downloads que usam o contexto desses mÃ³dulos, preservando administradores dentro da carteira autorizada e suporte dentro da sessÃ£o prÃ³pria. Perfil consultivo continua consultivo; nenhuma nova autorizaÃ§Ã£o de execuÃ§Ã£o ou regra comercial Ã© concedida.

## D-153 â€” EvidÃªncia de cada resoluÃ§Ã£o NFS-e

24/09/2026. CorreÃ§Ã£o da preservaÃ§Ã£o de histÃ³rico jÃ¡ exigida: a evidÃªncia operacional e a entrada no histÃ³rico de acumuladores identificam revisÃ£o, instante, responsÃ¡vel e acumulador escolhido. Reabertura seguida de nova resoluÃ§Ã£o mantÃ©m a prova anterior e acrescenta outra, sem reutilizar a referÃªncia apenas pelo ID da revisÃ£o. Reprocessar a mesma resoluÃ§Ã£o Ã© idempotente. NÃ£o cria um novo fluxo de reabertura nem comprova importaÃ§Ã£o no DomÃ­nio; corrige somente a projeÃ§Ã£o dos estados existentes.

## D-154 â€” ValidaÃ§Ã£o PostgreSQL e locks de registros opcionais

24/09/2026. CorreÃ§Ã£o tÃ©cnica de compatibilidade encontrada em testes com PostgreSQL 17 local descartÃ¡vel. Workers DCTFWeb/PARCSN e rotinas de Triagem devem bloquear explicitamente a linha principal que controla a transiÃ§Ã£o, sem solicitar FOR UPDATE de relaÃ§Ãµes opcionais carregadas por outer join. Preservar transaÃ§Ãµes e verificaÃ§Ãµes; nÃ£o remover locks para fazer testes passarem. Reserva/liquidaÃ§Ã£o mantÃªm seus prÃ³prios controles. NÃ£o altera fluxo comercial, ciÃªncia, transmissÃ£o ou autorizaÃ§Ã£o. ReferÃªncia tÃ©cnica: documentaÃ§Ã£o Django 6.0 de select_for_update(of=("self",)).

Complemento de D-154 (01/10/2026): a regressão PostgreSQL atual encontrou a mesma incompatibilidade nas projeções de Guias, DCTFWeb e Parcelamentos para atividades. Aplicar `select_for_update(of=("self",))` à linha fiscal que controla cada projeção, preservando o lock separado da atividade e a transação. Não alterar resultado fiscal, permissão ou acionamento de fornecedor.

## D-155 â€” ProjeÃ§Ã£o conservadora dos resultados Serpro na central

24/09/2026. Cada guia, consulta DCTFWeb e operaÃ§Ã£o PARCSN persistida pode originar uma atividade exclusiva da mesma empresa, para apresentar pedido, resultado, evidÃªncia e impedimento na central. A projeÃ§Ã£o nÃ£o presume aceite de obrigaÃ§Ã£o, fechamento de ERP, pagamento, ciÃªncia oficial ou gratuidade. PDF de guia disponÃ­vel atualiza somente o estado de pagamento para â€œGuia disponÃ­velâ€ e deixa o trabalho aberto para a conferÃªncia definida em Q-40. Consulta DCTFWeb disponÃ­vel pode encerrar somente a atividade de obtenÃ§Ã£o do documento, com prova da fonte, sem declarar transmissÃ£o ou aceite. Consultas PARCSN concluÃ­das podem encerrar a atividade de consulta; DAS disponÃ­vel permanece aberto e separado de pagamento. Falhas e resultados incertos geram impedimento explicÃ¡vel; dispensa informada pela fonte requer confirmaÃ§Ã£o humana, nÃ£o Ã© dispensada automaticamente. Esta decisÃ£o implementa o escopo jÃ¡ aprovado de centralizar pendÃªncias e resultados, sem definir a regra comercial de reemissÃ£o D-149 nem substituir Q-40.

## D-156 â€” RecuperaÃ§Ã£o unificada das projeÃ§Ãµes locais da central

24/09/2026. Uma falha entre a persistÃªncia de um mÃ³dulo e sua projeÃ§Ã£o na central poderÃ¡ ser reparada por comando administrativo com escritÃ³rio explÃ­cito, que percorre somente dados jÃ¡ persistidos de NFS-e, Triagem, ConciliaÃ§Ã£o, folha, DTE, Radar e resultados Serpro. A execuÃ§Ã£o nÃ£o consulta fontes, nÃ£o emite/reemite/transmite, nÃ£o abre ciÃªncia oficial, nÃ£o reserva consumo e nÃ£o cria vÃ­nculos de Radar que nÃ£o tenham sido escolhidos por pessoa. Cada ponte conserva suas prÃ³prias condiÃ§Ãµes de idempotÃªncia, estados, provas e responsÃ¡veis; o comando apenas as invoca em sequÃªncia e informa quantidades por domÃ­nio. A execuÃ§Ã£o registra auditoria do resultado consolidado, sem atribuir autor humano inexistente. EscritÃ³rio de demonstraÃ§Ã£o ou inexistente Ã© recusado. Esta recuperaÃ§Ã£o nÃ£o alimenta estados de ERP ainda sem contrato comprovado e nÃ£o resolve D-149 ou Q-40.

## D-157 - Estado operacional exige capacidade declarada da fonte

24/09/2026. Uma observacao so pode alterar processamento quando a fonte bloqueada declarar `activity_processing_status`, ou obrigacao quando declarar `activity_obligation_status`. A declaracao e verificada dentro da transacao, depois de obter lock da fonte; uma capacidade removida nao pode ser usada por objeto em memoria desatualizado. Fonte em estado `disabled` nao pode alterar processamento ou obrigacao, mesmo que preserve capacidade declarada; falhas de leitura sem estado continuam registraveis para preservar indisponibilidade, mas nao autorizam inferencia de processamento ou obrigacao. A capacidade e somente um contrato tecnico: ela nao mapeia codigo do fornecedor, nao homologa Dominio/Siescon e nao transforma guia, envio ou consulta em aceite/pagamento.

## D-158 - Regra de custo exige definicao expressa do proprietario

24/09/2026. Sempre que um fluxo puder criar cobranca, alterar valor, escolher entre tarifa propria e repasse de fornecedor, ou atribuir custo a escritorio/empresa, o CICA deve solicitar definicao expressa do proprietario antes de implementar o comportamento. A autorizacao de reemissao com custo adicional por guia em D-149 nao autoriza inferir valor, base de calculo, moeda, impostos, momento de cobranca, reembolso ou modelo de repasse. Enquanto esses parametros nao existirem, preservar as tentativas e o estado incerto, sem habilitar emissao cobrada nem criar lancamento financeiro.

## D-159 - Desativacao explicita nao e revertida por retorno tardio

24/09/2026. Desativar uma fonte e uma decisao administrativa persistente. Uma observacao que chegar depois da desativacao pode ser mantida apenas como historico/auditoria, mas nao pode reativar a fonte, atualizar sua fotografia, tornar a atividade atual nem alterar processamento ou obrigacao. Uma falha tardia pode registrar indisponibilidade da atividade, sem substituir o estado `disabled` da fonte. A reativacao exige acao administrativa explicita; este comportamento nao cria contrato para Domínio ou Siescon.

## D-160 - Reativacao administrativa conservadora de fonte

24/09/2026. Owner ou administrador do escritorio, fora de sessao de suporte, pode reativar uma fonte explicitamente desativada na configuracao inicial mediante confirmacao visivel. Reativar muda somente o ciclo da fonte para `not_configured`, conserva capacidades, ultima fotografia e historico para auditoria e nao torna dados atuais, nao processa arquivo, nao agenda consulta, nao aciona agente nem concede novo acesso. O proximo retorno autorizado e capaz de atualizar o estado segundo seu contrato tecnico. Registrar ator, fonte e estados anterior/posterior em auditoria. A acao nao tem custo nem chama fornecedor.

## D-161 - Atribuicao recorrente exige carteira no momento da materializacao

24/09/2026. A atividade recorrente nunca pode receber responsavel apenas por ele ser membro do escritorio. Ao criar manualmente ou pelo worker, validar que modelo, atribuicao e empresa pertencem ao mesmo escritorio e que o responsavel ativo possui perfil operacional e carteira vigente para a empresa. Se uma atribuicao existente ficar invalida, gerar a atividade sem responsavel e registrar impedimento/auditoria explicavel; nao alterar o historico da atribuicao por uma geracao manual. Formularios administrativos devem recusar nova atribuicao incompatível. Isto fecha isolamento local e nao altera a regra de templates versionados.

## D-162 — Autor, vínculo atual e carteira na escrita de atividade

24/09/2026. Toda alteração de atividade (evidência humana, impedimento, conclusão e atribuição) deve confirmar no serviço que o autor autenticado corresponde ao membro atual do escritório, que ambos estão ativos, que o perfil atual é operacional e que a empresa continua na carteira vigente. Um objeto de membro carregado antes de revogação ou troca de perfil não autoriza a escrita. Esta revalidação complementa D-131 e não concede acesso, não altera atribuições nem reabre atividades.

## D-163 â€” RevisÃ£o integral da landing com foco na rotina do escritÃ³rio

24/09/2026. Origem: pedido explÃ­cito do proprietÃ¡rio para revisar e implementar uma landing simples, convincente, com pesquisa online e identidade prÃ³pria. Escopo: pÃ¡gina pÃºblica inicial, apresentaÃ§Ã£o e navegaÃ§Ã£o; nÃ£o inclui publicaÃ§Ã£o, mudanÃ§a comercial ou novas integraÃ§Ãµes. A direÃ§Ã£o preserva marfim/verde e tipografia editorial, apresenta primeiro pendÃªncias, responsÃ¡veis e prÃ³ximos passos, usa pauta ilustrativa identificada como exemplo e organiza recursos por tarefa. O teste de 14 dias sem cartÃ£o e sem cobranÃ§a automÃ¡tica continua conforme D-79; demo e Copiloto permanecem condicionados Ã  disponibilidade. NÃ£o publicar preÃ§os/limites numÃ©ricos substituÃ­dos por D-109, inventar prova social, retorno financeiro ou homologaÃ§Ã£o. DependÃªncias de integraÃ§Ãµes ficam em contexto prÃ³prio. Substituir cena animada e catÃ¡logo extenso inicial por conteÃºdo legÃ­vel sem JavaScript, controles nativos e CTA consistente. ReferÃªncias, auditoria e estados realmente inspecionados serÃ£o registrados na etapa 11 e em VALIDACOES.md.

## D-164 â€” Corrigir a landing servida e remover flechas

24/09/2026. Origem: correÃ§Ã£o explÃ­cita do proprietÃ¡rio apÃ³s capturas da pÃ¡gina desorganizada. O servidor local ativo continuou servindo HTML antigo em memÃ³ria com o CSS jÃ¡ atualizado; a revisÃ£o anterior validou uma instÃ¢ncia de QA e nÃ£o detectou essa divergÃªncia. Corrigir a instÃ¢ncia local efetivamente usada, desativar cache de templates apenas na configuraÃ§Ã£o de desenvolvimento para que ediÃ§Ãµes sejam visÃ­veis mesmo com --noreload, retirar flechas decorativas e organizar as aÃ§Ãµes de teste/demonstraÃ§Ã£o. Manter marca, condiÃ§Ãµes e limites de D-163; sem publicaÃ§Ã£o, mudanÃ§a de preÃ§o ou acesso externo. Validar o resultado no endereÃ§o 127.0.0.1:8000 e preservar os demais processos/dados do usuÃ¡rio.

## D-165 â€” SincronizaÃ§Ã£o local conclui todas as leituras allowlisted

24/09/2026. Ao terminar a paginaÃ§Ã£o de empresas DomÃ­nio Local, o agente deve continuar para a leitura de extratos bancÃ¡rios jÃ¡ allowlisted, salvo cancelamento explÃ­cito. Uma pÃ¡gina vazia ou final encerra somente a fase de empresas; nÃ£o encerra a execuÃ§Ã£o inteira. O download autenticado do agente deve usar o caminho e a consulta da URL previamente verificada contra o servidor configurado, mantendo a mesma origem protegida. Esta correÃ§Ã£o nÃ£o acrescenta SQL, capacidades, estados de fechamento, obrigaÃ§Ã£o, pagamento, integraÃ§Ã£o externa ou custo. A execuÃ§Ã£o real continua dependente do piloto autorizado da etapa 12.

## D-166 — Aplicar ai-design-skills à revisão da landing

24/09/2026. Origem: pedido explícito de instalar e usar ai-design-skills do GitHub. Instalada landing-page-design de elayadesign/ai-design-skills pelo instalador local. Aplicar fonte única Manrope com arquivo e licença locais, sem itálicos, escala tipográfica e espaçamento consistentes, botões com hierarquia e feedback e FAQ objetiva. Manter marfim/verde e tokens compartilhados de D-163, sem reproduzir navbar de vidro, gradientes e revelações que ocultem conteúdo: a simplicidade solicitada e a continuidade do produto prevalecem sobre esses padrões genéricos da skill. Não inventar depoimentos, métricas, preços ou disponibilidade. O fluxo principal permanece teste de 14 dias; demonstração secundária condicionada. Sem custo, implantação ou alteração de conta.

## D-167 — A demonstração visual é a prova principal da landing

24/09/2026. Origem: retorno explícito do proprietário de que a revisão retirou a tela que tornava o produto concreto e alterou pouco a composição percebida. Restaurar `cica_motion.html` como a principal demonstração do produto, imediatamente após a promessa e ocupando a largura útil da página. Reorganizar o hero para uma composição editorial própria, com uma única ação comercial dominante; a entrada na demo real continua secundária e condicionada. Manter os dados da tela identificados como ilustrativos, os seis módulos navegáveis, teclado, URL, movimento reduzido e conteúdo útil sem JavaScript. A pauta genérica deixa de ser o visual principal. Não criar métricas, depoimentos, preços, integrações homologadas ou promessa de conversão.

## D-168 — Refazer a landing do zero com linguagem visual neutra

24/09/2026. Origem: correção explícita posterior do proprietário, que rejeitou a restauração da composição anterior e o uso excessivo de verde. Esta decisão substitui a direção visual de D-163, D-166 e D-167, preservando apenas os limites comerciais e de disponibilidade já registrados. Refazer a página pública inicial sem reaproveitar `cica_motion.html`, com estrutura, composição e demonstração visual novas. Usar papel quente, grafite e terracota como base; reservar verde somente para estados positivos reais. A prova principal continua sendo uma representação do produto, criada do zero e identificada como ilustrativa, com dados fictícios. Manter um único CTA comercial dominante para o teste de 14 dias, demonstração secundária apenas quando disponível, integrações descritas com seus limites reais e ausência de preços, métricas, depoimentos, homologações ou ganhos inventados. A mudança não publica a página, não cria custo e não autoriza acesso externo.

## D-169 — Apresentar a landing como produto completo

24/09/2026. Origem: orientação explícita do proprietário após revisar a reconstrução D-168. Substituir a seção de três benefícios numerados, percebida como padrão de conteúdo gerado, por uma demonstração contínua e concreta da rotina. Substituir os três cards de disponibilidade das integrações por uma apresentação unificada de Domínio, Integra Contador, e-mail e Siescon como parte do produto pronto, removendo linguagem de roadmap, preparação, configuração e validação da landing. Ajustar as FAQs e os textos adjacentes para manter essa apresentação consistente. Permanecem a paleta neutra, o CTA de teste, a identificação de dados fictícios e a proibição de inventar preços, clientes, métricas ou depoimentos. Esta decisão altera a comunicação pública solicitada; não executa integração, acesso externo, custo ou publicação.

**Complemento D-166 (24/09/2026):** por pedido explícito posterior, tornar landing-page-design obrigatória globalmente para toda landing page. Regra adicionada em C:/Users/gege/.codex/AGENTS.md sem substituir as obrigações anteriores. A instalação é local e não implica custo ou publicação.

## D-170 — Fedrizzi é parceiro interno de homologação sem cobrança

25/09/2026. Origem: confirmação explícita do proprietário. A Fedrizzi Contabilidade é escritório parceiro interno de testes. Sua ativação operacional não cria contrato comercial, fatura, assinatura Asaas, consumo cobrado, preço, franquia paga ou obrigação de cobrança. O Console de desenvolvimento deve permitir marcar e desmarcar essa condição de modo explícito e auditado; ao marcar, pode liberar o ciclo operacional sem contrato comercial, mas não habilita automaticamente serviços externos, IA, emissão, transmissão ou ciência oficial. Ao desmarcar, sem contrato comercial vigente, o acesso operacional deve voltar ao estado pendente. O escritório continua sujeito a isolamento, permissões, auditoria e confirmações humanas. Esta decisão é exclusiva da Fedrizzi enquanto a condição estiver marcada; não altera a oferta comercial dos demais escritórios.

## D-171 — Prévia navegável da landing

25/09/2026. Origem: pedido explícito do proprietário para que a prévia visual da landing permita clicar nas áreas apresentadas. A janela ilustrativa pública passa a oferecer uma tela por área — Central, Meu trabalho, Empresas, Documentos, Fiscal e Conciliação — usando somente conteúdo fictício, sem autenticação, leitura de dados, escrita, integração, consumo ou efeito operacional. O estado selecionado deve ser perceptível, acessível por teclado e refletido na âncora da URL para permitir abrir a tela demonstrada; “Meu trabalho” é a visão inicial. A prévia não substitui as telas autenticadas, suas permissões nem suas situações reais.

## D-172 — Interface autenticada segue a linguagem da landing

25/09/2026. Origem: pedido explícito do proprietário para refazer as telas antigas de cadastro e operação seguindo a landing atual. A experiência autenticada deve usar o mesmo papel quente, grafite, terracota, Manrope, contraste e hierarquia da landing, preservando formulários, rotas, permissões, estados, mensagens, dados e fluxos existentes. A entrada, o cadastro, a configuração inicial e a navegação operacional receberão primeiro a camada compartilhada; telas especializadas passam a herdá-la e serão refinadas progressivamente sem substituir comportamentos por maquetes. Verde continua reservado a estados positivos. Não há alteração comercial, de integração ou de dados.

## D-173 — Copy da faixa de problema da landing

25/09/2026. O proprietário escolheu substituir a frase da faixa ?O problema real? por ?Atraso não é falta de esforço. É falta de contexto.?. A alteração é somente editorial e preserva a estrutura, os limites comerciais e a identificação da landing.

## D-174 — Faixa de problema sem rótulo

25/09/2026. O proprietário pediu remover o rótulo ?O problema real? da faixa da landing. A seção passa a exibir somente a frase escolhida em D-173.

## D-175 — Venda isolada de NFS-e, backup 07129 e publicação no Fly.io

28/09/2026. Origem: pedido explícito do proprietário. A oferta deve permitir contratar um escritório com somente o módulo NFS-e, mantendo empresas, certificados, equipe e integrações estritamente necessárias ao módulo e recusando os demais módulos e a Central de Atividades inclusive por URL direta. O preço, a vigência, a cobrança e o responsável do escritório não foram informados e não podem ser inventados; a liberação comercial concreta depende desses dados, mas o isolamento técnico pode ser validado agora.

O arquivo autorizado `07129_20260923_2000C.dom`, já baixado na máquina do proprietário, pode ser aberto localmente em cópia temporária somente leitura para descobrir empresas, acumuladores e o contrato real do extrator. O original deve permanecer inalterado; dados identificáveis não devem ser impressos em logs ou incorporados ao repositório. Resultados normalizados somente entram no CICA depois de vinculados ao escritório correto e conferidos contra a fonte.

Foi solicitada a publicação no Fly.io e autorizada a criação da organização/aplicação. Recursos faturáveis continuam sujeitos ao limite global de custo: antes de provisionar máquinas, banco, Redis ou storage cujo total estimado seja de US$ 1,00 ou mais, apresentar a arquitetura, o custo incremental e obter confirmação específica. A publicação não transforma coleta ADN, importação Domínio ou qualquer integração pendente em homologada.

## D-176 — Fly Postgres não gerenciado e infraestrutura enxuta

28/09/2026. Origem: correção explícita do proprietário. Não usar Fly Managed Postgres. A publicação deve partir do Fly Postgres não gerenciado (legacy/unmanaged), dimensionado no menor piso operacional razoável e com caminho documentado para ampliar memória, adicionar réplica e separar processos sem trocar a aplicação. Banco transacional e base de conhecimento podem ocupar bancos lógicos distintos no mesmo cluster para evitar duplicar infraestrutura. Redis/Valkey também deve começar autogerenciado e isolado, evitando o custo fixo do Upstash; a operação, os backups e a recuperação passam a ser responsabilidade do projeto. A escolha reduz custo, mas não pode ser descrita como alta disponibilidade enquanto existir uma única instância. Qualquer provisionamento faturável continua dependendo da aprovação específica do novo total estimado.

## D-177 — Publicação Fly.io aprovada na arquitetura de US$ 11,28/mês

28/09/2026. Origem: autorização explícita do proprietário para provisionar a arquitetura previamente estimada em aproximadamente US$ 11,28/mês. A produção usa uma máquina web de 512 MB, uma máquina worker/agendador de 512 MB, Fly Postgres não gerenciado de 256 MB com volume criptografado de 3 GB, Valkey autogerenciado de 256 MB com volume criptografado de 1 GB e bucket Tigris privado. Banco principal e base de conhecimento são bancos lógicos distintos no mesmo Postgres. Esta topologia possui caminho de escala, mas, com uma instância de cada serviço de dados, não é alta disponibilidade. Snapshots de volume não equivalem a restauração homologada nem a backup contínuo de WAL. Domínio próprio e certificado dependem do hostname exato fornecido pelo proprietário.

## D-178 — Backup 07129 pertence à Bianchi & Rizzotto e o tenant é somente NFS-e

28/09/2026. Origem: confirmação explícita do proprietário. O backup `07129_20260923_2000C.dom` pertence ao escritório Bianchi & Rizzotto. Seus dados normalizados devem ser vinculados exclusivamente ao tenant `bianchi-rizzotto`, cuja oferta contém somente NFS-e; os outros módulos devem possuir registros explícitos desabilitados. Empresas e acumuladores não podem ser inventados ou copiados de outro escritório. A credencial do portal/geração do backup não substitui a credencial interna de Usuário Externo do SQL Anywhere.

## D-179 — Domínio público definitivo da CICA

28/09/2026. Origem: confirmação explícita do proprietário. O domínio público da aplicação é `cicacontabil.com.br`, com `www.cicacontabil.com.br` como hostname adicional. Ambos devem apontar para `cica-contabil` no Fly.io, possuir certificado válido e constar explicitamente em `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`. O registro A legado `162.240.81.81` da HostGator deve ser removido; manter dois destinos concorrentes não constitui redundância e distribui conexões para um servidor que não hospeda a aplicação.

## D-180 — Acesso local ao backup 07129 com Gerente/gerente

28/09/2026. Origem: orientação explícita do proprietário. `Gerente/gerente` deve ser usado somente na tela de login do aplicativo Domínio Contábil; não é credencial ODBC e não deve ser repetido como usuário do SQL Anywhere. A cópia temporária do backup permanece isolada do banco original. Para evitar alterar a conexão instalada do escritório, usar o DSN de usuário `CICA07129`, apontado ao servidor local em `127.0.0.1:2638`, e manter o perfil do Domínio do usuário selecionando esse DSN durante a leitura. O DSN e o perfil temporário devem ser removidos ou revertidos ao concluir a extração. Nenhuma linha será enviada à produção antes da leitura completa, normalização, contagem e vínculo exclusivo ao tenant `bianchi-rizzotto`.

## D-181 — Senha Gerente do backup restaurado não será presumida

28/09/2026. Origem: falha observada pelo proprietário ao tentar `Gerente/gerente` na cópia restaurada e verificação da documentação oficial. A credencial `Gerente/gerente` documentada aplica-se à base criada por uma instalação demonstrativa nova; ela não redefine a senha contida em um backup existente. No backup 07129, usar somente a senha de Gerente vigente no escritório na data da cópia ou o procedimento oficial de recuperação. Não testar listas de senhas, não alterar hashes e não contornar a autenticação. A alternativa suportada é a pergunta/resposta pelo botão `?`; se não estiver configurada ou não funcionar para GERENTE, a Thomson Reuters orienta contatar o suporte para recuperação ou troca da senha do banco.

## D-182 — Bootstrap do primeiro administrador da produção

28/09/2026. Origem: relato explícito do proprietário de que o login administrativo `suporte@mewstack.com.br` era recusado. A inspeção do banco principal de produção confirmou que não existia nenhum usuário, superusuário ou acesso de plataforma. Criar esse endereço como primeiro usuário ativo, com papel `admin` da plataforma, MFA obrigatório e senha inicial aleatória; limpar somente as tentativas de autenticação desse identificador. Não vincular o administrador a tenant, não criar contrato e não reutilizar credencial do Domínio. O bootstrap deve gerar evento de auditoria e a senha inicial deve ser entregue uma única vez ao proprietário.

## D-183 — Remover códigos de recuperação e o verde dominante

28/09/2026. Origem: correção visual e de fluxo explicitamente solicitada pelo proprietário após o primeiro acesso em produção. O cadastro e a verificação do segundo fator continuam usando TOTP, mas o produto deixa de gerar, aceitar, regenerar ou exibir códigos de recuperação. Depois de confirmar o autenticador, encaminhar diretamente ao destino autorizado. Códigos existentes devem ser invalidados; se o autenticador for perdido, a recuperação passa pelo administrador. A remoção reduz a alternativa de contingência e é uma escolha explícita do produto.

A linguagem visual compartilhada de autenticação, console e área do escritório deve abandonar o verde como superfície, navegação e ação dominante. Usar papel quente/grafite no tema claro, carvão/neutros quentes no escuro e terracota somente como acento e foco; verde fica reservado a estados positivos reais. Corrigir tokens na origem e referências legadas que sobrescrevem os tokens de autenticação, em vez de aplicar exceção apenas à tela observada.

## D-184 — Kit oficial e correção integral de UX/UI

28/09/2026. Origem: plano de implementação explicitamente aprovado pelo proprietário. Esta decisão substitui somente a direção cromática do segundo parágrafo da D-183; a remoção dos códigos de recuperação, o fluxo TOTP e os limites funcionais daquela decisão permanecem válidos. Os oito SVGs de `CICA.zip` passam a ser os ativos oficiais, sem alteração de geometria ou proporção: lockup CICA verde ou preto em superfícies claras, creme ou branco em superfícies escuras, e símbolo CA equivalente em espaços compactos. O monograma “C” improvisado deixa de representar a marca.

A base visual compartilhada usa `#114d44` como cor de marca, ação primária e seleção controlada, `#e3ddca` como base institucional e preto/branco para contraste; informação, atenção, erro e sucesso mantêm cores semânticas distintas e acessíveis. Terracota deixa de ser assinatura principal, e verde não deve ocupar grandes superfícies de navegação ou painéis: a estrutura permanece neutra, densa e adequada à rotina contábil. Manrope local, temas claro/escuro/sistema e movimento discreto permanecem. A revisão abrange site público, demonstração, cadastro, autenticação/MFA, área dos escritórios, módulos operacionais, Copiloto, aprendizado e Console Mewstack; Django Admin e e-mails transacionais ficam fora. Preservar URLs, APIs, permissões, regras fiscais, integrações e contratos existentes, sem migração de banco, deploy, chamadas reais, mensagens ou custos externos.

## D-185 — Leitura suportada e carga integral do backup 07129

28/09/2026. Origem: credencial `GERENTE`/`lua` confirmada pelo proprietário e pedido explícito de concluir a carga. A cópia isolada foi atualizada com o pacote oficial Thomson Reuters `C106A0810.exe`, validado pelo checksum publicado e por assinatura digital válida. Pelo próprio cadastro de usuários do Domínio foi criado um acesso externo somente leitura exclusivo para a extração; essa credencial não será registrada no repositório nem reutilizada como acesso de aplicação.

A importação usa exclusivamente `bethadba.geempre` e `bethadba.EFACUMULADOR`, vinculada ao tenant `bianchi-rizzotto` e à fotografia de 23/09/2026 20:00 America/Sao_Paulo. A carga deve ser idempotente pelo hash já validado do `.dom`, conservar o lote e o histórico de acumuladores para auditoria e somente concluir se as contagens de origem e destino coincidirem sem erros. O usuário externo, o DSN, a extração e os arquivos intermediários devem ser eliminados após a validação; o `.dom` original permanece intacto.

## D-186 — Histórico compacto para sugerir acumulador por contraparte e serviço

28/09/2026. Origem: pedido explícito do proprietário para que cada empresa preserve os dados necessários para reencontrar o acumulador quando chegar a nota do mês seguinte. Além do catálogo de D-185, a cópia autorizada pode ler o histórico de NFS-e prestadas e tomadas somente para produzir observações agregadas por empresa, acumulador, código de serviço e contraparte pseudonimizada. Cada combinação conserva apenas frequência e último uso; número da nota, valor, descrição, nome e XML históricos não entram nessa carga.

A contraparte deve usar a mesma normalização da coleta NFS-e atual: CNPJ/CPF somente em memória, reduzido a SHA-256 truncado antes da transmissão ou persistência. A carga rejeita observação sem serviço e sem contraparte, acumulador fora do catálogo da própria empresa, frequência inválida e data ausente. Regras explícitas continuam prioritárias; histórico serve para sugestão explicável e nunca autoriza tratamento fiscal. Ambiguidade, dado novo ou evidência insuficiente permanece em revisão humana. A extração deve agregar na origem, paginar a resposta, ser idempotente pela chave agregada e não registrar conteúdo identificável em logs ou no repositório.

## D-187 — Exceção temporária de MFA do administrador da plataforma

29/09/2026. Origem: instrução explícita do proprietário após o autenticador vinculado recusar o código apresentado. Desabilitar temporariamente a exigência de MFA somente para `suporte@mewstack.com.br` e remover o dispositivo TOTP inválido dessa conta, sem alterar senha, papel `admin`, outras contas ou a política geral de segundo fator. A mudança deve ser auditada e o login real precisa ser validado até o Console. A reativação futura exigirá novo pareamento do autenticador e nova instrução do proprietário.

## D-188 — Console de escritório orientado a decisões e convites com papéis reais

29/09/2026. Origem: rejeição explícita da tela extensa e do convite restrito a proprietário. O detalhe do escritório no Console passa a priorizar sistemas e administração, condensar equipe, comercial e operação no mesmo contexto e recolher homologção e configurações avançadas. Seções vazias de cobrança e tentativas Claude não ocupam a tela; aparecem somente quando houver registro. O convite deve oferecer os papéis vigentes de proprietário, administrador, gestor, operador, financeiro e auditor, preservando as permissões existentes e sem ressuscitar o papel legado genérico.

Falhas de entrega deixam de ser ocultadas por um resumo genérico: erro de campo aponta ao controle e erro operacional informa a próxima correção segura. A produção foi encontrada sem servidor SMTP e remetente configurados; nenhuma credencial será inventada e nenhum convite deve persistir quando o envio falhar. Esta decisão implementa a tela localmente dentro de D-184 e não altera contrato, ciclo operacional, cobrança, API externa nem autoriza deploy.

## D-189 — Bianchi & Rizzotto é o piloto real da primeira liberação NFS-e

29/09/2026. Origem: plano de conclusão aprovado explicitamente pelo proprietário. A primeira liberação comercial completa será o produto exclusivo NFS-e do tenant `bianchi-rizzotto`; os demais módulos permanecem desabilitados e não podem ser apresentados como homologados. A liberação exige piloto real com certificado A1 e autorização fornecidos por canal seguro, coleta em ambiente de prova e oficial, amostra de 200 documentos conforme D-73, zero duplicidade, associação incorreta ou vazamento, precisão mínima de 95% nas sugestões automáticas e revisão humana dos casos ambíguos. O pacote somente será tratado como importável depois de homologar o contrato Q-39 e conferir a importação no Domínio.

Até backup e restauração serem comprovados e o certificado autorizado ser validado, `NFSE_ADN_SYNC_ENABLED` permanece desabilitado. Mudanças de produção podem usar janela controlada de até 30 minutos, sempre com backup e retorno preparados; restauração completa conserva o RTO de quatro horas de D-73. Credenciais SMTP, certificado, senha e artefatos fiscais nunca entram no repositório, documentação ou chat. Se uma dependência externa não estiver disponível, os trabalhos independentes continuam, mas o módulo permanece bloqueado e não recebe declaração de homologação.

## D-190 — A dispensa temporária de MFA do administrador cobre todo o Console

29/09/2026. Origem: correção explícita do proprietário após a conta dispensada alcançar novamente a tela de cadastro TOTP. A exceção de D-187 vale para todo o fluxo da conta `suporte@mewstack.com.br`, inclusive Configurações do Console; uma view não pode impor um segundo gate divergente do `mfa_required=False` vigente. Enquanto a exceção estiver ativa, acesso direto às rotas de cadastro, verificação e QR de MFA deve retornar ao Console sem criar dispositivo. O segredo TOTP exibido na captura é considerado comprometido; o dispositivo não confirmado correspondente deve ser eliminado e o fato registrado em auditoria, sem persistir a chave. Nenhuma outra conta ou política de MFA é dispensada por esta decisão.

## D-191 — Nomes de convidados não usam corretor ortográfico

29/09/2026. Origem: solicitação explícita do proprietário após o navegador sublinhar um nome curto e exibir o indicador do corretor no modal de convite. O campo de nome próprio mantém autocomplete e foco acessível, mas usa `spellcheck=false`; e-mail já seguia a mesma proteção. A mudança não altera validação, dados ou permissões.

## D-192 — MFA opcional e altamente recomendado para clientes

29/09/2026. Origem: instrução explícita do proprietário. Contas que acessam somente um ou mais escritórios clientes não são bloqueadas por ausência de MFA, independentemente de contrato, fim do teste ou preferência histórica do escritório. A configuração permanece disponível e deve ser apresentada como proteção altamente recomendada, com estado e ação claros no primeiro acesso. Depois que o cliente ativa TOTP voluntariamente, o segundo fator passa a proteger os logins seguintes; “opcional” significa escolher ativar, não cadastrar um fator que seria ignorado. Contas internas com acesso ao Console da plataforma continuam obrigadas quando `PlatformAccess.mfa_required=True`; a exceção temporária de D-187/D-190 continua restrita ao administrador indicado.

## D-192 — Certificados por metadados e lote sem seleção manual de empresa

29/09/2026. Origem: pedido explícito do proprietário. O cadastro de A1 passa a aceitar um ou vários arquivos `.pfx`/`.p12` na mesma ação. O servidor abre cada arquivo localmente, extrai o CNPJ do campo ICP-Brasil `Subject Alternative Name` OID `2.16.76.1.3.3`, com compatibilidade restrita ao assunto legado, e vincula somente por CNPJ completo e válido a uma empresa acessível do mesmo escritório. Empresa e identificação deixam de ser exigidas do usuário; a identificação deriva do nome comum do certificado, sem copiar o nome do arquivo.

A senha pode ser comum ao lote ou inferida localmente por convenções explícitas no nome (`senha=VALOR`, sufixo `__VALOR` ou `[VALOR]`). Não usar IA nem enviar nome, senha ou certificado a serviço externo. O nome bruto do arquivo, que pode conter a senha, não entra em banco, auditoria, mensagens ou documentação. Arquivo ilegível, senha não encontrada, CNPJ ausente/inválido, empresa sem correspondência, duplicidade ou limite excedido fica como “não reconhecido” no resultado da própria importação; nesse caso o arquivo e a senha não são guardados. A importação não ativa coleta ADN nem constitui homologação do certificado em ambiente externo.

## D-193 — Fila de certificados com senha por arquivo

29/09/2026. Origem: correção explícita do proprietário sobre o fluxo real do lote. Além das convenções anteriores, a senha pode ser inferida localmente de `Empresa - SENHA.pfx` e do último termo numérico em `Empresa SENHA.pfx`. Não existe limite funcional artificial de 50 certificados: o navegador envia um arquivo por vez, em sequência. Se a abertura falhar, a fila pausa no arquivo atual, solicita a senha em campo normal e permite tentar novamente ou pular; depois continua sem perder os resultados anteriores. Arquivos rejeitados e suas senhas não são guardados. Nome bruto, senha e conteúdo continuam proibidos em sessão, mensagens, auditoria e logs.

## D-194 — Nome do arquivo visível somente na fila local

29/09/2026. Origem: correção explícita do proprietário. Durante a importação, a fila e o pedido de senha exibem o nome real do arquivo para o operador identificar qual A1 precisa de atenção. Essa exibição usa exclusivamente o objeto `File` já presente no navegador; o servidor continua sem devolver, persistir ou registrar o nome, que pode conter senha. O painel de tentativa fica compacto: posição, nome, campo de senha, tentar e pular.

## D-195 — Certificado prepara a coleta sem bloquear outras empresas

29/09/2026. Origem: instrução explícita do proprietário. Esta decisão substitui a última frase de D-192 que impedia o upload de preparar a coleta. Um A1 vigente e correlacionado passa a criar ou atualizar automaticamente a sincronização NFS-e da própria empresa; quando o runtime ADN estiver habilitado, a primeira coleta entra na fila após o commit. Enquanto o gate de D-189 estiver fechado, a sincronização fica pronta e auditada, sem chamada externa.

Certificado vencido, revogado, incompatível ou ausente nunca bloqueia a carteira: a empresa correspondente é ignorada e sinalizada, enquanto cada empresa com A1 vigente segue em tarefa isolada. Um A1 já vencido pode permanecer cadastrado como evidência, mas não habilita nem agenda coleta. A página de certificados abre com todos os registros visíveis, distingue empresas com e sem A1 válido e o modal de importação só abre por ação explícita. A fila pode ser cancelada ou fechada, preserva resultados já confirmados e converte resposta HTML/erro transitório em recuperação por arquivo, sem exibir erro técnico bruto.
## D-196 — Coleta NFS-e liberada globalmente após cadastro de A1 válido (29/09/2026)

O proprietário autorizou explicitamente a coleta NFS-e para todos os clientes. A flag de produção `NFSE_ADN_SYNC_ENABLED` deve permanecer ativa. O cadastro de um A1 válido habilita e enfileira a coleta da empresa correspondente; certificado vencido, revogado, incompatível ou ausente pausa somente aquela empresa e nunca bloqueia as demais. A interface não deve exibir aviso de liberação pendente da Mewstack. Esta decisão substitui o gate operacional de D-189 e D-195 para a ativação global, sem dispensar isolamento por tenant, auditoria ou tratamento conservador de falhas.
## D-197 — Fila NFS-e visível e atualizada automaticamente (29/09/2026)

A tela de coleta exibirá um painel operacional por empresa, atualizado em intervalos curtos sem recarregar a página, com os estados na fila, coletando, concluída, nova tentativa, ignorada e falhou. O painel deve mostrar totais, empresa, explicação curta e horário da atualização; empresas sem A1 válido aparecem como ignoradas e não contaminam o estado das demais. A tabela detalhada e as ações administrativas permanecem como fonte complementar.
## D-198 — Bianchi usa o ADN oficial para documentos reais (29/09/2026)

O proprietário solicitou e autorizou a baixa real de todas as empresas elegíveis da Bianchi & Rizzotto. O ambiente `trial` respondeu HTTP 404 para a carteira real e não serve como origem dos documentos oficiais; produção passa a usar `NFSE_ADN_ENVIRONMENT=production`. A troca não permite repetir indiscriminadamente resultados incertos: apenas sincronizações sem sucesso ou com erro são reenfileiradas, mantendo checkpoint, deduplicação, isolamento por empresa e auditoria.
## D-199 — Retentativa NFS-e sem recarregar ou perder posição (29/09/2026)

Falhas individuais da coleta terão retentativa explícita por empresa e retentativa conjunta apenas das falhas, executadas por requisição assíncrona com CSRF, escopo da carteira e permissão administrativa. A ação não reinicia empresas concluídas ou em processamento e não recarrega a tela. Retentativas automáticas continuam usando backoff para falhas transitórias; falhas definitivas exigem ação humana depois da correção da causa.
## D-200 — Coleta NFS-e cadenciada para proteger produção (29/09/2026)

A coleta real será processada em ritmo limitado por worker, preservando isolamento e evitando que uma importação grande degrade PostgreSQL e a navegação. O dispatcher recupera automaticamente leases vencidos como nova tentativa. A fila pode conter muitas empresas, mas a execução é cadenciada; velocidade não tem prioridade sobre disponibilidade e integridade.

## D-201 — Uma empresa conclui todos os NSUs antes da próxima (29/09/2026)

A unidade visível da fila é a empresa, não o lote técnico do ADN. O worker consulta internamente lotes oficiais de até 50 documentos e continua a mesma empresa até `ultNSU` alcançar `maxNSU`; somente então libera a próxima empresa. `checkpoint_nsu`, `max_nsu` e o NSU de cada documento ficam persistidos para retomada e deduplicação. Uma tarefa pode ceder após dez páginas para proteger banco e worker, mas deve reenfileirar a mesma empresa antes de acionar o dispatcher global. Certificados inválidos são ignorados por empresa e não bloqueiam a fila.

## D-202 — Classificação fiscal na própria lista de notas (29/09/2026)

A tela separada de revisões deixa de integrar a navegação e sua URL antiga redireciona para `Notas` filtrada pelas pendências. Cada nota pendente oferece acumulador e ação `Classificar` na própria linha; evidência e XML ficam em detalhe recolhido, sem navegação obrigatória. A primeira abertura de `Notas` usa a competência imediatamente anterior ao mês atual, inclusive dezembro do ano anterior quando o mês atual for janeiro; filtros escolhidos explicitamente pelo usuário prevalecem.

## D-203 — Notas agrupadas por empresa e estado binário (29/09/2026)

A tela principal agrupa as notas por empresa em seções expansíveis e usa somente os estados operacionais `Classificada` e `Não classificada`; o filtro oferece `Todas`, `Classificadas` e `Não classificadas`. Cada nota classificada e cada grupo de empresa podem gerar e baixar diretamente o ZIP auditável vigente, sem abrir a aba de exportações. O pacote continua identificado tecnicamente como conferência enquanto Q-39 não fornecer e homologar o layout da rotina automática do Domínio; a interface não pode prometer importação automática antes desse aceite.

## D-204 — Operação NFS-e por número da nota, correção e seleção em lote (29/09/2026)

Origem: correção explícita do proprietário sobre o fluxo diário. A lista de NFS-e passa a mostrar o número/código fiscal normalizado da nota, sem expor hash ou NSU como identificação operacional. Hash e NSU permanecem apenas na rastreabilidade interna e nos artefatos auditáveis. Quando a fonte não fornecer o número, a tela declara a ausência em vez de substituir silenciosamente pelo NSU.

Proprietário, administrador, gestor e operador podem corrigir o acumulador de uma nota classificada diretamente na lista, escolhendo somente um código vigente ou observado da mesma empresa. A correção não altera nem apaga a classificação anterior: cria novo artefato e nova entrada no histórico, identifica responsável e instante e faz os próximos downloads usarem a decisão mais recente. A tela oferece seleção por nota, por empresa exibida, por página e por todos os resultados classificados do filtro atual, inclusive entre páginas e empresas; a ação informa a quantidade antes do download. Enquanto Q-39 continuar aberto, o resultado permanece denominado pacote de conferência com XMLs e manifesto, sem promessa de layout importável ou importação concluída no Domínio.

## D-205 — PostgreSQL no Neon e processamento no Fly (29/09/2026)

Origem: instrução explícita do proprietário para separar definitivamente banco e processamento. O Fly permanece responsável por web, worker, fila e balanceamento; os bancos lógicos `cica_main` e `cica_knowledge` migram para o projeto Neon `raspy-river-46466568`, branch `production`, região São Paulo. A aplicação usa endpoint pooled e releases/migrations usam endpoints diretos. O Postgres legado do Fly permanece intacto durante a janela de rollback e só pode ser removido em decisão posterior.

O corte de produção exige dump consistente dos dois bancos com checksum, restauração sem erro, schema normalizado idêntico, contagem e hash de conteúdo idênticos para todas as tabelas, migrations limpas e leitura real pelos dois aliases Django. Enquanto essa barreira não estiver verde, a produção continua no Fly Postgres. A credencial Neon exposta por diagnóstico foi rotacionada antes de qualquer uso em produção.

## D-206 — Acumulador Domínio identificado pela tag ACU em qualquer profundidade (29/09/2026)

Origem: esclarecimento explícito do proprietário sobre o conjunto de dados do Domínio. A integração identifica acumulador pelo nome local da tag XML `ACU`, percorrendo o documento inteiro e ignorando qual seja seu pai ou namespace. O XML derivado para conferência deve conter `ACU` com o código da decisão mais recente; quando existir `prod`, a tag pode ficar dentro dele, e XMLs NFS-e sem `prod` recebem a tag na raiz. Uma `ACU` já existente é atualizada, não tratada como caminho fixo. O XML fiscal original persistido permanece imutável.

## D-207 — Empresa pausada continua acessível pelo cadastro (30/09/2026)

Origem: falha encontrada no smoke test real da Bianchi após a migração. Uma empresa pausada aparecia corretamente no cadastro, mas o detalhe usava o escopo operacional restrito a empresas ativas e devolvia 404 para o link gerado pela própria lista. O detalhe passa a aceitar empresas ativas ou pausadas do mesmo escritório, preservando integralmente os limites de carteira, tenant e sessão de suporte. Pausar uma empresa impede operações automáticas aplicáveis; não apaga nem torna inacessível seu histórico cadastral.

## D-208 — PostgreSQL legado do Fly desligado após corte para o Neon (30/09/2026)

Origem: instrução explícita do proprietário. Depois de confirmar que os aliases de produção usam exclusivamente o Neon e que a release, o worker e o health estão saudáveis, a máquina do PostgreSQL legado `cica-contabil-db` deve ser parada. A máquina e seu volume não serão destruídos nesta ação, preservando um rollback recuperável; qualquer remoção definitiva continua exigindo instrução específica.

## D-209 — Fechar tudo que for tecnicamente executável e auditar as promessas das telas (30/09/2026)

Origem: instrução explícita do proprietário. O trabalho atual pode avançar em todas as etapas e módulos para corrigir defeitos, fechar pendências locais, endurecer a operação, executar testes e revisar em navegador se cada tela e interação cumpre o comportamento prometido. A revisão deve confrontar interface, permissão, estado persistido, efeitos colaterais, falhas, estados vazios e responsividade; texto ou botão existente não constitui prova funcional.

Continuam fora da autorização implícita decisões comerciais, fiscais, jurídicas ou de retenção ainda abertas; uso de credenciais, certificados ou dados que não estejam disponíveis por canal seguro; chamadas pagas, novas despesas, mensagens externas e homologações que dependam de fornecedor ou aceite humano. O executor deve resolver primeiro tudo que independe dessas entradas e, ao final, entregar uma lista objetiva do que somente o proprietário ou terceiros podem fornecer, decidir ou homologar. Nenhuma pendência externa pode ser marcada como concluída por simulação.

## D-211 — Reauditoria por facilidade de uso e descoberta das ações (30/09/2026)

Complemento seleção na configuração de Conciliação (01/10/2026): empresa explicitamente inválida, inacessível ou ambígua não pode ser substituída pela primeira da carteira. POST exige uma empresa explícita no corpo, sem herdar query string. Mostrar recuperação no próprio seletor, sem cadastros de outra empresa e sem executar alterações. Somente o GET inicial sem filtro mantém a seleção inicial existente. IDs de ações e ações desconhecidas devem ser recusados antes de consultar ou alterar registros; preservadas permissões, carteira e dados já persistidos.

Complemento descoberta e carteiras extensas na Conciliação (01/10/2026): os seletores de empresa da configuração, importação, filtro de movimentos e futura exportação devem aceitar busca progressiva por nome ou código sem trocar silenciosamente o contexto. Digitar não escolhe a primeira correspondência; a empresa só muda após seleção explícita. O controle nativo continua disponível sem JavaScript e a busca informa quantidade e ausência de resultados. A central deve apresentar a sequência real como 1. importar, 2. processar, 3. revisar e 4. exportar, mantendo a importação encontrável mesmo quando já existem dados. Perfis somente de consulta não recebem ação de escrita e o bloqueio de exportação Domínio continua explícito até Q-39 ser homologada.

Complemento Conciliação avançada (01/10/2026): no escritório demo, recusar leitura e escrita dos endpoints `reconciliation_*` de configuração, auditoria, arquivos, execução, movimentos e exportação antes de consultar esses dados. Preservar somente a central e a confirmação fictícia já isoladas por sessão. Aplicar a visitante, membro e suporte, sem alterar escritórios não-demo. Explicar o limite e oferecer retorno direto à comparação fictícia, sem sugerir problema de permissão ou tentativa posterior. Não representa homologação dos fluxos reais.

Complemento Conciliação (01/10/2026): listagem e confirmação do cenário fictício dependem do escritório demo, não do método de entrada. Membro autorizado e visitante usam progresso de sessão; auditor continua sem confirmação. Upload de arquivos não é permitido nesse escritório, inclusive via POST direto. Não ampliar funcionalidades contábeis nem considerar essa simulação homologação de importação/exportação.

Na demo, apresentar diretamente a comparação fictícia disponível, sem carregar painéis compartilhados de processamentos/movimentos/exportações. Informar esse limite; a navegação completa permanece no escritório não-demo. A revisão dos endpoints de configuração e ações avançadas continua separada, sem declarar isolamento integral antes dos respectivos testes.

Complemento DTE (01/10/2026): preparação deixa de ficar recolhida; atalho explícito no topo leva à seleção de empresas por âncora nativa, sem requisição, perda de filtros/seleção ou dependência de JavaScript. Consultas preparadas têm atalho secundário quando existem. Preservar preparo local, revisão e autorização separados, permissões e indicação de simulação; seleção demo não deve anunciar consumo Serpro. Referências: GOV.UK Details, GitHub execução manual e Shopify Polaris Page, adaptadas ao layout existente.

Complemento DTE demo (01/10/2026): preparação, autorização, cancelamento e abertura do teor ficam na sessão de qualquer usuário autorizado do escritório is_demo, não só do visitante público. Registros de referência permanecem imutáveis e a demo não prepara paginação externa. Permissão específica e confirmação da abertura continuam obrigatórias; não registrar ciência oficial nem liberar perfis de leitura.

Complemento de acompanhamento (01/10/2026): explicitar atualização de resultado como navegação GET sem nova consulta Serpro, reserva ou repetição automática. Preservar bloqueio de retorno incerto; exibir identificador local para conciliação, sem inventar resolução ou autorizar nova tentativa.

Complemento de lote (01/10/2026): manter a revisão de seleção/custo visível junto à tabela, explicar limite de 30 e seleção somente da página, sem executar antes da confirmação. Perfis somente de consulta não recebem seleção ou envio. Normalizar identificadores UUID antes de deduplicar e transmitir centavos sem localização; o backend continua revalidando escopo/custo.

Complemento DCTFWeb individual (01/10/2026): aplicar o mesmo progresso isolado por sessão do lote à consulta individual demo, sem serviços persistentes, cobrança ou documento oficial. Identificar explicitamente o resultado como simulação e não prometer PDF inexistente. Validar competência antes de qualquer efeito e preservar autorização/carteira. Não altera a consulta real nem substitui sua homologação.

Complemento de isolamento (01/10/2026): nos fluxos já simulados de Parcelamentos e lote DCTFWeb, a natureza fictícia depende do escritório `is_demo`, não do método de entrada. Visitante e membro autorizado do escritório de demonstração usam estado exclusivo da sessão, sem consultas, reservas ou registros fiscais compartilhados. Perfis de consulta e suporte não ganham autorização de execução. Não amplia serviços Serpro ou escopo fiscal homologado.

Origem: instrução explícita do proprietário. Reabrir a revisão de todas as telas, inclusive as já verificadas, priorizando encontrar, entender e concluir tarefas sem orientação externa. Pesquisar padrões e ideias de layout online antes das decisões de cada tela, além de UI/UX Pro Max e Watermelon. Iniciar pela descoberta do download em lote de NFS-e; usar nomes de tarefas claros, seleção com abrangência explícita e orientação quando faltarem dados ou classificação. Preservar permissões e o limite de homologação Q-39. O objetivo ativo inclui esta reauditoria; validação técnica anterior não constitui aceite de usabilidade.

Complemento de execução: aplicar o mesmo limite de acesso do cadastro ao atalho explícito de NFS-e de empresa pausada e à recuperação dos pacotes existentes. Identificar a pausa na tela; não incluir pausadas automaticamente na carteira operacional, reativar coletas ou ampliar acesso de colaboradores/CRMew/suporte restrito. Isso estende a consistência de D-207 ao histórico fiscal já disponível no cadastro.

## D-212 — Histórico de pacotes restrito à carteira atual (30/09/2026)

Complemento Central Integra (01/10/2026): o indicador de consultas DTE pendentes usa o mesmo escopo integral da fila, inclusive progresso da sessão para membros demo. Preparações demo com empresas removidas do escopo não são apresentadas como lotes parciais que o usuário não pode confirmar; histórico concluído continua restrito às empresas visíveis. Não alterar execução externa ou permissões.

Complemento D-209/D-211 (01/10/2026): aplicar também à fila DTE o escopo integral atual da carteira. Consultas preparadas mistas, vazias ou inconsistentes não aparecem nem podem ser autorizadas/retiradas por quem não tem acesso a todos os itens. Lista, contador e POST usam a mesma restrição; revogação vale na próxima requisição. Sem mudar layout, contrato ou executar chamadas externas.

Complemento de execução D-209/D-154 (01/10/2026): preparar no workflow existente a regressão PostgreSQL completa, após SQLite e antes de gerar imagens, usando serviço descartável sem credenciais de produção. Não usar `continue-on-error` nem seleção que deixe os testes concorrentes de fora. A edição local não dispara pipeline; aprovação remota do CI e eventual custo de execução permanecem sujeitos à validação antes de publicação.

Origem: revisão de segurança autorizada em D-209/D-211. A lista de downloads NFS-e só pode revelar pacotes cujas notas estejam integralmente no escopo atual do usuário, assim como o download. Pacote misto não é parcialmente exposto. Registrar vínculo relacional pacote/notas para aplicar a restrição no banco antes da paginação; reconstruir vínculos legados somente a partir de IDs válidos do manifesto e do mesmo tenant, sem alterar XML, ZIP ou snapshot. Registros incompletos ficam indisponíveis, sem inferir autorização. Revogação de acesso deve ter efeito na próxima consulta. Mudança local, sem autorização adicional de publicação/homologação.

## D-210 — Neon suspende somente em ociosidade real (30/09/2026)

Origem: instrução explícita do proprietário para reduzir o custo do Neon sem degradar funções, filas ou crescimento. O Fly Proxy verifica somente `/api/v1/health/live/`; `/api/v1/health/ready/` continua verificando banco e cache para releases e operação, mas deixa de consultar o Postgres a cada 15 segundos. O compute Neon mantém autoscaling de 0,25 a 1 CU e passa a suspender após 300 segundos sem atividade.

Trabalho normal continua imediato por Celery. Varreduras que existem apenas para recuperar uma entrega excepcional são alinhadas em janelas de 15 minutos, e integrações desabilitadas por configuração não entram na agenda até o próximo restart que as habilitar. A coleta NFS-e ativa, suas continuações de 30 segundos, checkpoints, leases e retentativas não são atrasados. O banco deve permanecer acordado sempre que existir coleta ou tráfego real; economia nunca tem prioridade sobre concluir trabalho autorizado.

Complemento D-211 — mapeamento de arquivos da Conciliação (01/10/2026): a etapa deve
mostrar arquivo, empresa, formato e posição na jornada antes dos controles; distinguir os
campos obrigatórios, a escolha alternativa entre valor com sinal e débito/crédito e os campos
opcionais. Sugestões automáticas permanecem revisáveis e nunca justificam processamento
silencioso. Erro preserva nome e escolhas, aparece em resumo focável e junto ao campo. Perfis
de consulta recebem apenas contexto e prévia. Salvar uma nova versão informa se realmente
iniciou processamento ou se servirá somente a arquivos futuros; nenhum processamento será
prometido quando não houver execução elegível. A prévia continua limitada e identificada como
amostra, sem modificar o arquivo original ou constituir homologação de formato bancário.

Complemento D-211 — filtro de competência dos fechamentos (01/10/2026): agrupar rótulo,
controle mensal e erro como um único campo, com o rótulo acima do input. A ação fica alinhada
à base do controle, usa texto curto e específico e não ocupa largura desnecessária no desktop;
no celular, campo e ação usam a largura disponível em uma coluna. Preservar o `input type=month`,
o valor na URL, o foco visível e a altura mínima de 44 px.

## D-213 — Demonstração operacional povoada em produção (01/10/2026)

Pedido explícito: popular melhor a demo em produção, incluindo atividades e uma rotina representativa. Autoriza atualizar exclusivamente o escritório marcado `is_demo` e publicar o código necessário para apresentar o cenário. Usar empresas e pessoas fictícias, atividades das quatro áreas, prazos relativos à data da preparação, modelos, responsáveis, impedimentos, evidências e histórico identificados como simulados. A entrada pessoal do visitante representa uma persona sintética estável, sem atribuir registros compartilhados à conta temporária. Preservar isolamento por sessão e bloqueios de escrita da demonstração; não consultar provedores, enviar mensagens, cobrar ou alterar escritórios reais. Seed transacional, repetível, com recusa explícita de tenant operacional; nenhum reset de senha. Aplicar em infraestrutura existente, com incremento estimado abaixo de US$ 1,00 e sem recurso recorrente novo. Validar o cenário publicado em desktop e celular e registrar contagens e limites reais.

## D-214 — Recuperação segura para token de formulário renovado (01/10/2026)

Origem: falha real apresentada pelo proprietário em `cicacontabil.com.br/app/aparencia/` e confirmada nos logs como `CSRF token from POST incorrect`. O Django renova o token após login; abas anteriores podem conservar um campo escondido inválido. Antes de enviar a preferência de aparência, o cliente deve obter um token atual do endpoint já existente, mantendo cookie `HttpOnly`, verificação CSRF e POST. Qualquer rejeição residual em tela HTML deve conservar status 403, não expor a página técnica padrão nem detalhes internos, informar que nada foi aplicado e oferecer retorno seguro à origem do mesmo host. APIs mantêm resposta JSON. Referências externas nunca podem virar destino de recuperação.

## D-215 — Página inicial orientada à próxima ação (01/10/2026)

Origem: avaliação explícita do proprietário e reauditoria de D-211. A página inicial não deve
apresentar estados técnicos repetidos como se fossem orientação de trabalho. Ela passa a abrir
com um resumo contextual do recorte atual, filtros de prioridade inteiramente acionáveis e uma
fila legível que responda: qual atividade, de qual empresa, quando vence e por que exige atenção.
Na visão pessoal, o responsável repetido é omitido; na Carteira e na Gestão, permanece visível.
Estado de processamento, obrigação e atualização continua preservado no detalhe, mas só aparece
na fila inicial quando representa exceção útil, como impedimento ou fonte indisponível. Prazo
relativo complementa a data exata sem substituir o prazo interno/legal. Nenhuma atividade é
reordenada ou encerrada automaticamente.

Referências adotadas: Linear My Issues (agrupamento por foco e propriedades exibidas sob demanda),
Asana My Tasks (Hoje, Próximas e Mais tarde), Karbon My Week (cartão resumido e detalhe sob demanda)
e Pageflows/Process Street (fila, filtro e detalhe como etapas separadas). Refero confirmou o uso
de telas reais de dashboard e SaaSFrame foi consultado para composição B2B, mas não expôs um fluxo
de tarefas verificável sem acesso pago. Watermelon não retornou correspondência após a busca focada
e a tentativa estreita. As referências foram adaptadas ao design e às permissões já existentes.

## D-216 — Pastas do pacote NFS-e identificam a empresa com segurança (01/10/2026)

Origem: reauditoria funcional de D-211 na produção. O download em lote estava operacional, mas
gerava diretórios como `Emitidas/0106 -/`: o código Domínio permanecia, enquanto o nome da empresa
prometido pela separação visual desaparecia. O pacote de demonstração e o pacote de conferência
não-demo passam a usar `código - nome da empresa`, com remoção de separadores de caminho,
caracteres de controle e nomes vazios. O manifesto e a fotografia auditável devem registrar o
mesmo caminho efetivamente gravado. O XML original, acumulador, escopo, permissões e o bloqueio de
homologação Q-39 permanecem inalterados.

## D-217 — Coleta NFS-e mostra uma verdade operacional e separa simulação (01/10/2026)

Origem: reauditoria funcional da tela “Coleta automática” após V-248. A demonstração não pode
apresentar “Produção” ou “acompanhamento ao vivo” quando nenhum provedor é consultado. Seu resumo,
fila e configuração devem usar o mesmo estado privado da sessão e afirmar explicitamente que a
execução é simulada. No escritório operacional, a tela continua refletindo somente dados
persistidos e autorizados.

A hierarquia passa a responder, nessa ordem: se existe algo que requer ação, o que está sendo
processado ou aguardando, e onde alterar a configuração por empresa. Certificado ausente,
falha/retry e pausa são estados distintos; “ignorada” não serve como rótulo genérico. A lista de
acompanhamento é a leitura principal e a tabela técnica/configuração fica secundária e expansível,
sem esconder a recuperação de falhas. Ações em lote preservam permissões, seleção explícita,
CSRF, escopo de carteira e confirmação de resultado. Nenhuma ativação simulada pode aparentar
sucesso para empresa sem A1 válido. Esta decisão não muda ADN, ordem global, checkpoint, regra
fiscal, custo, certificado real nem a homologação pendente Q-39.

## D-218 — Conciliação conduz pela exceção e preserva o trabalho inválido (01/10/2026)

Origem: continuação da reauditoria D-211 sobre a jornada não-demo. A entrada da Conciliação deve
mostrar uma próxima ação operacional, priorizando conflito e pendência antes de volume total. A
sequência Importar → Processar → Revisar → Exportar permanece, mas cada etapa informa seu estado e
leva diretamente ao trabalho correspondente; métricas descritivas não competem com a ação.

O mapeamento de CSV/XLSX deve explicar origem e destino, marcar os campos essenciais, preservar
nome e escolhas quando houver erro e devolver um resumo focável com links para os campos. Data e
Histórico são obrigatórios; o valor exige exatamente uma estratégia válida: Valor com sinal ou o
par Débito/Crédito. Coluna ausente ou reutilizada continua recusada pelo serviço. Filtros explícitos
inválidos não podem ampliar silenciosamente a carteira: devem resultar em erro recuperável e zero
movimentos exibidos.

Referências adotadas: Xero para revisão humana apenas quando a automação não tem confiança,
QuickBooks para conferir diferenças antes de concluir e BlackLine para filas orientadas a exceção,
evidência e workflow por papel. Watermelon não retornou correspondência após busca focada e retry;
UI/UX Pro Max reforçou resumo de erros focável, erro em linha, recuperação concreta e alvos web.
Permissões, trilha imutável, regras contábeis, exportação bloqueada e homologação Q-39 permanecem
inalteradas.

## D-219 — Senhas passam a aceitar o mínimo de 8 caracteres (01/10/2026)

Origem: pedido explícito do proprietário. Cadastro, ativação por convite e redefinição de senha
devem aceitar senhas a partir de 8 caracteres e rejeitar as de 7 ou menos, com a mesma regra na
validação do servidor, nos atributos do navegador, nas mensagens de ajuda e na documentação.
Continuam ativos Argon2, bloqueio e limitação de tentativas, erros de autenticação neutros e, nos
fluxos que já usam a validação global do Django, os bloqueios de senha comum, exclusivamente
numérica e semelhante aos dados da conta. A mudança não reduz senhas existentes, não exige troca
periódica e não cria regra de composição. Senhas mais longas e gerenciadores continuam
recomendados. O mínimo de 8 é uma decisão explícita de produto; a referência NIST SP 800-63B-4
exige 15 quando a senha é o único fator e admite 8 quando ela integra autenticação multifator,
portanto MFA permanece necessária para contas importantes e privilegiadas.

## D-220 — Pasta NFS-e usa somente `código-` no padrão Domínio (01/10/2026)

Origem: correção explícita do proprietário, que substitui a parte de D-62/D-216 sobre o nome da
pasta. Dentro de `Emitidas/`, `Tomadas/` ou `NFS-e/`, cada empresa deve ser identificada por
`CÓDIGO-`, sem espaço e sem nome depois do hífen. O manual oficial de Rotinas Automáticas da
Domínio confirma que a pasta precisa iniciar com o código da empresa seguido de hífen e que o
texto posterior ao hífen é indiferente; logo, deixar esse trecho vazio é compatível e evita
divergência por razão social. Código vazio continua usando `SEM-CODIGO-`, e separadores, segmentos
de caminho e caracteres de controle continuam neutralizados. ZIP, manifesto e fotografia
auditável devem registrar exatamente o mesmo caminho. XML, competência, acumulador, seleção,
permissões e o bloqueio de homologação Q-39 permanecem inalterados.

## D-221 — Central NFS-e explicita entrada/saída e contexto fiscal (01/10/2026)

Origem: crítica explícita do proprietário durante a reauditoria D-211. A lista de notas deve
responder sem abrir detalhes: se é **Saída · serviço prestado** ou **Entrada · serviço tomado**,
qual a contraparte quando disponível, número, emissão, competência, valor, situação da revisão e
acumulador. Tipo desconhecido nunca é adivinhado: aparece como **Tipo a confirmar**, separado nos
resumos e filtrável. O filtro de movimento usa `Todos`, `Saídas / prestados`, `Entradas / tomados`
e `A confirmar`, preserva os demais filtros na URL e não pode ampliar resultados inválidos.

Para novas coletas ADN, o tipo é derivado somente quando o CNPJ da empresa coincide de forma
inequívoca com o grupo `prest`/Prestador ou `toma`/Tomador do XML; documentos antigos ou leiautes
sem papéis verificáveis permanecem desconhecidos. A demonstração recebe os dois tipos e
contrapartes fictícias. O resumo deixa de chamar todas as notas genericamente de “Recebidas” e
passa a mostrar total, saídas, entradas e pendências de classificação. Downloads, seleção,
permissões, XML original, acumulador e Q-39 não mudam nesta decisão.

Referências adotadas: Domínio separa NFS-e de Serviços Prestados e Serviços Tomados; o leiaute
oficial da NFS-e Nacional identifica `prest` e `toma`; Xero separa invoices de vendas e bills de
compras e mantém estado e valor visíveis na lista. UI/UX Pro Max reforçou moeda consistente,
trilha auditável e um único status contextual; Watermelon não retornou composição pertinente na
busca focada nem no retry estreito. As referências foram adaptadas à linguagem fiscal brasileira
e ao design existente, sem copiar marcas ou telas.

Referência interna adicional: a implementação existente em `HubCobalchini` confirmou que a
extração precisa procurar CNPJ/CPF e nome dentro das seções próprias de prestador e tomador, que
`dhProc` representa melhor a emissão efetiva da NFS-e do que a emissão da DPS (`dhEmi`) e que,
para a conferência de serviços tomados, retenções de ISS, PIS, COFINS, CSLL, IRRF e INSS são
informação operacional de primeira linha. O CICA adota esses campos quando vierem explicitamente
no XML, sem calcular tributo ausente e sem copiar o fallback daquele projeto que infere o tipo
mesmo quando o CNPJ da empresa não coincide com nenhuma das partes.

## D-222 — Acumulador NFS-e usa `infNFSe/valores/acum`, não `ACU` (01/10/2026)

Origem: correção explícita do proprietário, substituindo integralmente D-206 e a parte de V-220
que tratava `ACU` como contrato. No XML derivado do pacote de conferência, o código do acumulador
deve ser lido ou escrito na tag local minúscula `acum`, como filha de `valores` dentro de
`infNFSe`, preservando o namespace do documento. A integração não procura `ACU` em qualquer
profundidade, não a cria em `prod` nem na raiz e não mantém uma tag `ACU` legada no XML derivado.
Ausência de `valores` pode ser suprida dentro de `infNFSe`; ausência de `infNFSe` torna o XML
incompatível com este adaptador e bloqueia o pacote, em vez de inventar uma posição. O XML fiscal
original persistido continua imutável e Q-39 continua impedindo chamar o pacote de importação
homologada no Domínio.

## D-223 — Acumuladores pesquisáveis e pacotes NFS-e recuperáveis (01/10/2026)

Origem: reauditoria funcional e de usabilidade solicitada pelo proprietário. A aba Acumuladores
deve permitir ao contador localizar empresa, código, descrição e origem sem carregar o catálogo
inteiro na memória. O cadastro manual continua sendo apenas disponibilização do acumulador para
classificações futuras, conforme D-113; não cria regra automática. A demonstração não exibirá
um formulário cujo envio é recusado, e explicará que o catálogo ali é somente para consulta.

A aba Exportações deve responder, no próprio histórico, quantas notas e empresas compõem cada
pacote, qual período ele cobre, quem o gerou, se e quando foi baixado e qual é seu código de
conferência. Busca e filtro de situação devem operar no banco e a paginação deve continuar
preservando pacotes antigos. Rebaixar um pacote continua autorizado dentro do escopo atual; arquivo
ausente orienta a gerar outro. `Importação confirmada` permanece bloqueada por D-112/Q-39.

Padrões adotados: trilha filtrável por data, usuário e evento do Xero e QuickBooks; artefato
rebaixável com retenção/indisponibilidade explícita do GitHub Actions; tabela responsiva que vira
cartão no mobile e mensagens de erro com próximo passo conforme a pesquisa UI/UX local. Watermelon
não retornou composição pertinente na busca focada nem no retry estreito, por isso as referências
oficiais acima complementam o design system existente.

## D-224 — Relatórios de retenções NFS-e seguem o recorte visível (01/10/2026)

Origem: pedido explícito do proprietário para expor os impostos retidos e reproduzir no CICA as
funções úteis de relatório PDF e XLSX do HubCobalchini. A Central NFS-e deve oferecer os dois
formatos diretamente na área de notas e aplicar exatamente a empresa, pesquisa, movimento e
período escolhidos pelo contador. O relatório inclui empresa, número, entrada/saída, emissão,
competência, contraparte, serviço, valor da nota, ISS, PIS, COFINS, CSLL, IRRF, INSS e total
retido. PDF prioriza resumo e conferência; XLSX inclui resumo e detalhe filtrável, com datas e
valores tipados. Fórmulas vindas de texto fiscal são neutralizadas na planilha.

Somente valores de retenção explicitamente normalizados do XML podem entrar nos totais. Não se
repete o comportamento legado do HubCobalchini que tratava `vRetCSLL` como todo o CRF: PIS,
COFINS e CSLL permanecem separados, e o total é a soma dos seis campos disponíveis. Direção não
identificada aparece como `A confirmar`; cancelamento ou ausência de dado não autoriza cálculo
fiscal implícito. A consulta é limitada à organização, à carteira autorizada e a 5.000 notas por
arquivo; acima disso, o usuário deve refinar empresa ou período. Geração é local, síncrona,
auditada, sem persistir outro arquivo e sem chamar provedor. A demonstração usa somente dados
fictícios e marca o relatório como demonstração.

Referências adotadas: a documentação de produção da NFS-e Nacional para os campos e esquemas
vigentes; a NT SE/CGNFS-e 007 para distinguir valores devidos de valores retidos e não decompor
indevidamente a retenção agregada; o Guia do Emissor Público para ISS, IRRF, CSLL e contribuição
previdenciária; e o HubCobalchini apenas como referência funcional de seleção, resumo, detalhe e
proteção contra fórmulas. Watermelon não encontrou bloco ou dashboard pertinente após busca
focada e tentativa contábil refinada. A interface segue o design system do CICA, com escopo
visível antes das ações e rótulos explícitos `Baixar PDF` e `Baixar Excel`.

## D-225 — Empresa pausada preserva histórico NFS-e em modo de consulta (02/10/2026)

Origem: reauditoria D-211 e pendência explícita da etapa 11. Pausar uma empresa deve removê-la da
carteira operacional comum e impedir nova coleta ou classificação, mas não apagar nem esconder o
histórico fiscal de proprietários/administradores sem carteira restrita. Ao abrir a NFS-e pelo
cadastro da empresa, a página deve declarar no topo que o recorte é histórico e somente leitura,
explicar o que continua disponível e apontar para o cadastro onde um perfil autorizado pode
reativar a empresa. Downloads de XML/ZIP e relatórios do acervo continuam disponíveis dentro das
permissões atuais; ações que alterariam a classificação ou iniciariam coleta permanecem ausentes.
Perfis com carteira explícita não ganham acesso a empresa pausada por esta exceção histórica.

A interface não deve chamar pendências de “Classificar” quando a classificação estiver bloqueada;
nesse contexto, o indicador abre somente a consulta. GitHub, Slack e Jira orientaram o padrão de
conteúdo arquivado legível, pesquisável e sem novas alterações; a documentação do QuickBooks
confirmou que registros inativos continuam aparecendo em relatórios. UI/UX Pro Max reforçou estado
textual além de cor, semântica e texto curto. Watermelon não encontrou dashboard ou bloco pertinente
após busca focada e retry, portanto esses padrões públicos foram adaptados ao design existente.

## D-226 — Erros web recuperáveis sem revelar existência de recursos (02/10/2026)

Origem: reauditoria de estados de erro do goal ativo. O CICA deve responder 400, 403, 404 e 500
com páginas próprias, status HTTP correto e próximo passo explícito. A resposta 404 continua sendo
usada também quando um registro existe fora da organização ou carteira do usuário: o texto não pode
confirmar existência, dono, permissão faltante nem causa interna. A página deve explicar apenas que
o endereço, conteúdo ou acesso pode ter mudado e oferecer retorno seguro ao CICA. O erro 500 não
mostra exceção, stack trace, configuração, identificador de banco ou dado do pedido; oferece nova
tentativa por GET e retorno ao início. Respostas de caminhos `/api/` continuam JSON, sem HTML.

Todas as respostas recebem `Cache-Control: private, no-store` e `X-Content-Type-Options: nosniff`.
O handler 500 não depende de consulta ao banco para escolher destino. UI/UX Pro Max orientou erro
com recuperação e foco visível; Watermelon ofereceu sua família de blocos de erro após o retry.
Foram adaptados o padrão de não enumeração do GitHub (404 no lugar de confirmar recurso privado),
a orientação do MDN de manter o status 404 real e não confundir o usuário, a mensagem curta de
falha temporária do Slack e a ação direta usada pela Atlassian quando o endereço está incorreto.

## D-227 — Conciliação expõe falha e não promete processamento inexistente (02/10/2026)

Origem: continuação da reauditoria D-211/D-218 na jornada não-demo. Uma importação parada em
mapeamento, conta financeira, OCR ou falha deve aparecer antes das métricas de volume como próxima
ação operacional. Cada linha de processamento apresenta orientação segura derivada do estado e da
etapa, nunca a exceção técnica bruta. O destino deve ser específico quando existe: mapear colunas,
configurar a conta da empresa, abrir os movimentos do arquivo ou reprocessar.

Salvar uma nova versão de layout só pode afirmar “processamento iniciado” quando existe execução
elegível efetivamente recolocada na fila. Se o arquivo já não possui execução pendente, o sistema
informa que o layout foi salvo para arquivos futuros e que nada foi iniciado. A mudança não altera
o arquivo original, decisões contábeis, permissões, idempotência, fila, exportação nem o bloqueio de
homologação Q-39.

## D-228 — Revisão e entrega contábil têm próximo passo e confirmação explícitos (02/10/2026)

Origem: continuação da reauditoria não-demo da Conciliação. O detalhe do movimento deve apresentar
uma única próxima ação derivada do estado: completar dados, gerar rascunho, aprovar, aguardar
exportação, restaurar item ignorado ou reconhecer item já exportado. Ações secundárias, como criar
regra e ignorar, permanecem disponíveis, mas não competem visualmente com o passo principal.

Uma exportação contábil pronta pode continuar sendo baixada depois da confirmação. Cada download é
auditado. A confirmação de importação é um POST separado, exige permissão, layout Domínio
homologado, confirmação humana do hash exibido e revalidação do arquivo armazenado contra o hash
persistido. Ela registra ator e instante e nunca ocorre automaticamente pelo download. Arquivo
ausente ou divergente não avança o estado. Q-39 continua bloqueando geração e confirmação reais;
testes com a configuração explicitamente habilitada provam apenas o contrato local.

UI/UX Pro Max orientou estado e feedback de carregamento; o catálogo Watermelon não encontrou bloco
em uma busca focada nem na tentativa mais estreita. Foram adotados os padrões observados em
QuickBooks (revisão antes de contabilizar), Xero (revisão individual e lote separados) e Ramp
(estado de sincronização distinto da conclusão financeira, com recuperação explícita).

UI/UX Pro Max orientou resumo de erro focável, estado estável e próximo passo; Watermelon não
encontrou bloco pertinente após busca focada e retry. Xero e QuickBooks fundamentaram as etapas
explícitas de mapeamento, revisão de resultado e correção; BlackLine, o tratamento por exceção; e
SaaSFrame, o uso de progresso e resumo final em importações. Os padrões foram adaptados ao fluxo e
ao design system já existentes.

## D-229 — Configuração da Conciliação distingue requisito, recomendação e controle opcional (03/10/2026)

Origem: reauditoria de facilidade de uso da Conciliação prevista em D-211. A configuração por empresa
não pode afirmar “pronto” quando faltam contas, nem apresentar período aberto e automação como se
fossem pré-requisitos universais. Conta contábil ativa que aceite lançamentos é requisito para gerar e
validar partidas; conta financeira é recomendada e passa a ser exigida na importação de extrato
bancário somente quando a empresa já possui esse cadastro; período serve para bloquear intervalos e a
ausência dele não bloqueia; centro de custo e regras/layouts são controles opcionais conforme a
operação. A tela deve nomear essas diferenças, indicar uma única próxima ação e recolher formulários
de criação até pedido explícito, mantendo erro aberto e focado. Listas devem paginar sem corte
silencioso e ações devem retornar à seção afetada. Nenhum cadastro é criado, ativado ou inferido
automaticamente, e permissões, auditoria, Q-39 e as validações contábeis existentes permanecem.

## D-230 — Auditoria da Conciliação prioriza investigação humana, sem expor payload bruto (03/10/2026)

Origem: reauditoria de facilidade de uso da trilha prevista em D-211. A listagem deve responder, na
primeira leitura, o que aconteceu, quando, por quem, sobre qual tipo de registro e se a operação teve
êxito. Códigos de ação, UUIDs e demais referências internas ficam recolhidos em “Detalhes técnicos”;
metadados só aparecem quando a chave está em uma lista segura e com rótulo de negócio. A interface
não renderiza JSON bruto, hash de IP, request id, arquivo, documento financeiro ou segredo.

A busca pode combinar atividade, pessoa/referência, resultado e intervalo de datas. Parâmetro
inválido ou intervalo invertido deve produzir orientação visível e nenhum resultado, nunca ampliar
silenciosamente a consulta. Filtros e página permanecem na URL, a paginação usa 50 eventos e a tela
explica tanto a ausência total de histórico quanto uma busca sem correspondência. O escopo continua
restrito ao escritório atual e aos perfis Owner, Admin e Manager; esta revisão não amplia permissões,
retenção, exportação, mutação nem acesso aos objetos apontados pela trilha.

## D-231 — Importação manual usa escolha, análise e confirmação separadas (03/10/2026)

Origem: reauditoria da entrada operacional e da prévia da folha previstas em D-138 e D-141. O
operador deve primeiro escolher o conteúdo, depois enviar um arquivo e só então revisar uma prévia
antes de qualquer gravação. A orientação de formato aparece junto ao tipo escolhido; para folha, o
modelo, código/CNPJ, competência `AAAA-MM-01`, referência e regra de campos ausentes ficam explícitos.

O arquivo inteiro da folha é pré-validado sem criar fotografias ou atividades. A prévia sinaliza por
linha empresa não localizada, competência, referência e totais/pessoas inválidos e não oferece a ação
de confirmação enquanto houver pendências. A confirmação continua revalidando tudo dentro da
transação e mantém rollback integral. Arquivo idêntico já processado retorna ao histórico, em vez de
abrir uma prévia vazia. Nenhum valor ausente é inferido e nenhuma permissão foi ampliada.

UI/UX Pro Max orientou resumo de erros focável, ajuda contextual e reflow; Watermelon não encontrou
resultado para upload/importação após a busca focada e o retry. Foram adaptados os padrões de
HubSpot (preparação, prévia e erro por linha), Salesforce (escolher, enviar/mapear, revisar),
QuickBooks (instruções e formatos antes do envio) e Google Workspace (modelo e diagnóstico
acionável), preservando o design system e a linguagem contábil do CICA.
## D-232 — Conferência de folha começa pela competência e mostra todos os totais (03/10/2026)

Origem: continuidade da reauditoria de telas solicitada pelo proprietário. A ficha da empresa não
deve carregar um seletor irrestrito com todo o histórico nem pedir que o contador descubra por erro
quais registros pertencem ao mesmo mês. A lista de folha passa a mostrar pessoas, bruto, descontos,
encargos do empregador e líquido, preservando ausências explícitas. Quando uma competência tiver ao
menos duas fontes, a ação local abre somente aquele mês; com exatamente duas fontes, ambas ficam
pré-selecionadas sem executar ou concluir a conferência automaticamente. O resultado identifica a
diferença como valor a mais ou a menos da fonte conferida em relação à fonte de referência. A
tolerância monetária continua opcional e não se aplica ao quadro de pessoas.

A comparação permanece agregada, somente leitura e sem dados de trabalhador, cálculo de folha,
aceite oficial ou mudança de estado da atividade. Pesquisa prévia consultou UI/UX Pro Max; Watermelon
não encontrou composição após busca e refinamento. QuickBooks, Rippling, Gusto e ADP foram
inspecionados como referências de relatórios de folha e reforçaram período explícito, origem,
resumo de bruto/descontos/encargos/líquido e exceção antes do detalhe; o desenho final permanece
adaptado ao fluxo contábil e ao design system da CICA.

## D-233 — Caixa DTE prioriza leitura e separa resumo de ciência (03/10/2026)

Origem: reauditoria da jornada DTE solicitada pelo proprietário. A Caixa Postal continua começando
pelas mensagens já recebidas, com empresa, assunto, origem, data e situação. Cada mensagem terá uma
única ação textual “Abrir resumo”; o assunto deixa de repetir o mesmo link, reduzindo paradas de foco
e tornando a próxima ação inequívoca. Filtros, navegação do serviço, métricas acionáveis e botões da
jornada terão alvo mínimo de 44 px, e metadados/ações deixam de usar texto de 11 px como conteúdo
operacional principal.

Abrir o resumo continua sendo somente leitura e não registra ciência. O teor permanece separado e
exige confirmação explícita do risco jurídico e, quando aplicável, do consumo/excedente. Estados de
retorno incerto não oferecem repetição automática. A demonstração permanece isolada na sessão, sem
Serpro, cobrança ou ciência oficial. No celular, o histórico de consultas usa cartões rotulados em
vez de exigir rolagem horizontal de uma tabela larga.

Pesquisa prévia: UI/UX Pro Max reforçou feedback contextual e anúncio significativo de contagens;
o catálogo Watermelon não encontrou dashboard nem bloco para caixa de entrada após busca e retry.
Foram adaptados padrões da Caixa Postal da Receita Federal, Caixa de Mensagens do DET, Microsoft 365
Message Center e Outlook: mensagens recentes primeiro, situação lida/não lida, filtros explícitos,
origem/data e detalhe separado. Nenhuma interface, marca ou texto foi copiado.

## D-234 — Radar é uma fila de triagem, não uma tabela técnica (03/10/2026)

Origem: reauditoria da jornada do Radar dentro da meta de tornar todas as telas descobríveis e úteis
ao escritório contábil. A página principal apresenta publicações oficiais como uma fila de leitura
em ordem recente, com título, resumo, fonte, data, estado da coleta e ações visíveis sem rolagem
horizontal. “Abrir fonte oficial” apenas consulta a origem; “Analisar impacto” abre a decisão humana
por empresa. Nenhuma publicação cria atividade, aplicabilidade, prazo ou obrigação por si só.

A tela de análise prioriza primeiro a publicação e depois a ação: empresa autorizada, motivo concreto
e botão que explica que criará ou retomará uma atividade. Carteiras longas recebem filtro local
progressivo sem substituir o `select` nativo nem tornar JavaScript obrigatório. Análises existentes
aparecem depois do formulário e levam à atividade já criada. Filtros e retorno à fila preservam a
URL, estados vazios orientam recuperação e controles mantêm alvo mínimo de 44 px. A demonstração
continua sem criar análise e links fictícios não são tratados como prova da publicação.

## D-235 — Retenções NFS-e ficam legíveis e os formatos de relatório são explícitos (03/10/2026)

Origem: revalidação final do pedido D-224 contra o HubCobalchini e uso renderizado em celular. A
lista continua mostrando somente tributos retidos explicitamente presentes no XML e mantém ISS,
PIS, COFINS, CSLL, IRRF e INSS separados. O controle que abre o detalhamento passa a ter alvo mínimo
de 44 px e texto operacional legível; a ação de planilha identifica também a extensão `.xlsx`, sem
alterar filtros, cálculos, permissões ou o limite de 5.000 notas. PDF prioriza conferência e XLSX
preserva dados tipados, resumo e detalhe filtrável. A homologação dos valores com amostra fiscal real
e o retorno Domínio de Q-39 continuam externos e não podem ser concluídos por dados fictícios.

## D-236 — Guias e DCTFWeb priorizam a próxima ação sem expor falha técnica (03/10/2026)

Origem: continuação da reauditoria integral de telas do objetivo ativo. A carteira deve apresentar
primeiro as guias oficiais quando elas existirem e manter a apuração do Domínio como fila de
descoberta separada. Cada guia terá uma ação principal coerente com o estado: emitir ou repetir uma
falha confirmada, acompanhar processamento, baixar o DARF já obtido ou aguardar conciliação quando o
resultado for incerto. “Ver resultado” não será usado antes de existir resultado; detalhes e
documentos permanecem ações secundárias.

Chaves de serviço, exceções do conector/fornecedor e mensagens brutas persistidas deixam de aparecer
como conteúdo operacional. A interface usa orientação segura derivada do estado e do código de erro;
referências necessárias ao suporte ficam recolhidas como detalhe técnico, sem renderizar payload. Na
consulta DCTFWeb, os dois documentos são apresentados por nome e progresso, não pela chave interna.
Resultado incerto continua sem repetição: D-149 e Q-40 permanecem bloqueados até existir regra de
conciliação e custo adicional aprovada pelo proprietário. A revisão não muda preço, consumo,
permissões, integração Serpro, valores fiscais ou homologação externa.

UI/UX Pro Max reforçou feedback após envio e atualização contextual sem deslocar foco. Watermelon não
encontrou dashboard tributário nem bloco de histórico de pagamentos após busca focada e refinamento.
Foram adaptados os padrões da Receita Federal/DCTFWeb (período, situação, saldo e ação de emitir), do
QuickBooks Tax Center (obrigação atual e pagamentos recentes) e do Stripe (estado operacional e
recuperação de falha), preservando a identidade e as regras fiscais do CICA.
## D-267 — Parcelamentos orientados por empresa, acordo, parcela e DAS (03/10/2026)

- Ao abrir uma empresa, seu contexto e próximo passo aparecem antes da carteira; a carteira fica
  abaixo como troca de contexto, busca e seleção em lote.
- A hierarquia usa a terminologia oficial da Receita: consultar pedidos, conferir situação e
  consolidação, consultar parcelas disponíveis e emitir/baixar o DAS. Situação, valor consolidado,
  parcela básica, quantidade, pagamentos e parcelas em atraso/mês atual ficam no contexto.
- Ações que podem consumir tokens exigem uma revisão de escopo e custo antes do POST. Na demo a
  revisão declara ausência de consumo e o DAS fictício baixável é inequivocamente sem validade.
- Cada estado apresenta uma orientação segura e uma ação principal. Resultado incerto bloqueia
  repetição; liberar nova tentativa exige confirmação explícita de conferência no e-CAC.
- Mensagem bruta do provedor não aparece na leitura principal. Registro CICA, protocolo e código de
  falha ficam recolhidos em detalhes para suporte, sem apagar a evidência persistida.
- A decisão adapta Receita Federal/Portal do Simples (consulta → detalhe → emissão), Stripe
  (estado define ações permitidas), QuickBooks Tax Center (obrigação atual antes do histórico) e
  Xero Tax Manager (cliente, referência, prazo e situação). UI/UX Pro Max reforçou feedback de
  envio e atualização contextual. Watermelon não encontrou analogia em duas buscas focadas.
- Nada aqui define regra fiscal, tarifa, pagamento, quitação, reemissão ou homologação PARCSN;
  contrato, credenciais, representação e retorno real continuam dependências externas.
## D-268 — Ficha de atividade orientada ao próximo passo (03/10/2026)

- A leitura principal segue: contexto da empresa e prazo → próximo passo → condições para concluir → responsável → evidências e histórico.
- Estados técnicos permanecem disponíveis, mas são traduzidos como condições de conclusão; código interno e referências ficam recolhidos para suporte.
- Registrar evidência, registrar impedimento e concluir são intenções separadas. Só uma ação principal fica aberta por vez; conclusão exige revisão explícita e não é apresentada quando há requisito pendente conhecido.
- Formulários inválidos preservam dados, exibem erros junto aos campos e retornam foco à seção afetada.
- Evidência e histórico permanecem imutáveis; esta decisão não cria reabertura manual, dispensa, exclusão nem nova regra de conclusão.
- Quando a atividade está impedida e as evidências já atendem às condições, a revisão explicita que concluir também resolve o impedimento atual; isso torna visível a regra preexistente que limpa o motivo e preserva o evento na trilha.
- A interface preserva carteira, papéis e permissões vigentes. Perfis somente leitura recebem o mesmo contexto sem controles de escrita.
- Pesquisa: Asana orientou campos essenciais e conclusão no detalhe; Linear orientou propriedades e responsabilidade; ClickUp orientou atividade cronológica junto da tarefa. UI/UX Pro Max reforçou feedback de sucesso e confirmação; Watermelon não retornou composição pertinente após duas buscas.

## D-269 — Central de atividades como fila de decisão (03/10/2026)

- O recorte padrão mostra trabalho em aberto; atividades concluídas e dispensadas continuam acessíveis por filtro explícito, sem disputar atenção com o trabalho atual.
- Prioridades recorrentes ficam visíveis antes dos filtros detalhados: em aberto, atraso, hoje, próximos sete dias, impedidas e fonte indisponível. Trocar prioridade preserva área, empresa, competência e responsável quando aplicável.
- Área, situação, atualização, empresa, competência e responsabilidade formam um único formulário avançado. Filtros ativos aparecem como elementos removíveis, a URL continua compartilhável e existe uma ação inequívoca para limpar o recorte.
- Valor de filtro inválido ou combinação incompatível nunca amplia silenciosamente a consulta: a tela mostra o erro e nenhum registro até a correção ou limpeza.
- Cada item expõe atividade/empresa, próximo passo, prazo relativo e exato, responsável, situação e uma única ação “Conferir”. No celular, a mesma informação vira cartão rotulado; nenhuma coluna essencial é simplesmente escondida.
- A decisão não cria busca irrestrita, edição em lote, mudança automática de responsável ou nova regra de estado. Carteira e permissões permanecem as vigentes.
- Referências: Linear orientou filtros refletidos na URL e foco no recorte; ClickUp orientou situação, prazo e responsável; Asana orientou lista ordenável por prazo/responsável; Microsoft Planner orientou separar filtro temporário de mudança nos dados e usar grade para escaneamento. UI/UX Pro Max confirmou reflow dos filtros; não encontrou regra de stack após retry. Watermelon não retornou dashboard nem bloco pertinente após duas buscas.
## D-270 — Modelos de atividades como biblioteca e fluxo progressivo (03/10/2026)

- A tela administrativa deve começar pelo estado operacional: quantidade de modelos ativos, atribuições ativas, empresas cobertas e atribuições aptas à geração.
- Definir modelo, aplicar a uma empresa e gerar uma competência são etapas distintas e progressivas; os três formulários não devem disputar atenção ao mesmo tempo.
- A biblioteca de modelos e a revisão de atribuições devem ser paginadas e mostrar cobertura agregada, sem renderizar toda a carteira em uma única resposta.
- Repetir a atribuição do mesmo modelo à mesma empresa deve retornar erro recuperável no próprio formulário, nunca erro interno nem ampliação silenciosa.
- Pausar um modelo interrompe novas atribuições e novas gerações daquela versão, preservando atividades e histórico já criados. Pausar uma atribuição afeta somente a empresa correspondente.
- A geração manual deve declarar previamente quantas atribuições ativas serão consideradas, preservar idempotência e nunca inventar prazo ausente.

## D-271 — Fechamentos por competência como fila de conferência (03/10/2026)

- O painel deve responder primeiro quantos fechamentos da página exigem atenção, quantos estão
  comprovados e quantas combinações de empresa/área ainda não têm requisitos; os totais não podem
  aparentar representar empresas fora da página paginada.
- Estados com ação vêm antes dos concluídos. Cada combinação configurada mostra empresa, área,
  progresso, situação, próximo passo e uma ação direta; atividades, evidências e requisitos ficam
  disponíveis em detalhe sem dominar a leitura inicial.
- Fechamentos comprovados formam um grupo secundário recolhível. Ausência de requisitos é tratada
  como lacuna de cobertura, nunca como conclusão ou dispensa; administradores recebem atalho para
  modelos e demais perfis recebem orientação para acionar o administrador.
- Competência inválida não substitui silenciosamente o recorte pelo mês atual: nenhum fechamento é
  apresentado até o usuário corrigir ou limpar o filtro. Carteira, paginação, requisitos e regras de
  comprovação existentes permanecem inalterados.
- Foram adaptados os padrões de visibilidade de progresso e exceções do
  [FloQast Close](https://get.floqast.com/hubfs/Assets/FloQast_Guide_Buyers%20Guide%20to%20Selecting%20a%20Financial%20Close%20Management%20Solution_January%202023.pdf),
  de situação, responsável e próxima tarefa do
  [Financial Cents](https://help.financial-cents.com/en/articles/5390143-tracking-work-deadlines-in-your-workflow-dashboard),
  e de revisão por etapas e pendências do
  [QuickBooks Books Review](https://quickbooks.intuit.com/learn-support/en-us/help-article/manage-client/month-end-reviews-finish-clients-open-tasks/L4GubaqKy_US_en_US).
  UI/UX Pro Max reforçou feedback contextual e cartões responsivos; Watermelon não retornou
  composição pertinente após busca ampla e refinada.

## D-272 — Cadastro de empresas como carteira de ação (03/10/2026)

- A lista de empresas deve responder antes da busca quais cadastros ativos exigem atenção por
  revisão NFS-e, certificado A1 ou ausência de código no Domínio. As contagens respeitam a carteira
  autorizada e cada prioridade é um filtro explícito; empresas pausadas permanecem consultáveis,
  mas não entram como pendência operacional.
- Busca e prioridades ficam sempre visíveis. Situação, vínculo, certificado e revisão aberta são
  refinamentos progressivos, para não fazer cinco controles disputarem atenção na entrada da tela.
- Cada empresa expõe identidade, contexto de integração e um único próximo passo. Revisão NFS-e
  leva diretamente à fila da empresa; certificado leva à central de A1; ausência de código leva à
  ficha para conferência. Cadastro pronto ou pausado não recebe alerta falso.
- Filtro inválido nunca amplia silenciosamente a carteira: o resultado fica vazio, o erro é
  anunciado e focado e a pessoa pode limpar o recorte. O filtro de vínculo passa a aceitar também
  empresas sem código, necessidade que antes não podia ser isolada.
- Foram adaptados os padrões de visão de cliente e tarefas abertas do
  [QuickBooks Accountant](https://quickbooks.intuit.com/learn-support/en-ie/help-article/manage-client/learn-clients-overview-bookkeeping-tabs-quickbooks/L5p3u06h5_IE_en_IE),
  de filtros e recortes da
  [TaxDome](https://sv.help.taxdome.com/article/123-accounts-list-overview-filters-export),
  de contexto e acompanhamento do
  [Karbon](https://karbonhq.com/en-GB/solution/client-management/) e de grupos operacionais do
  [Financial Cents](https://help.financial-cents.com/en/articles/5386247-organize-your-clients-into-groups).
  UI/UX Pro Max orientou reflow e feedback. Watermelon não retornou composição pertinente após
  busca ampla e refinada.

## D-273 — Ficha da empresa como espaço de trabalho do cliente (05/10/2026)

- A ficha deve responder primeiro quem é a empresa, qual é a próxima ação e quais áreas possuem
  conteúdo ou atenção. Identificação, trabalho, fiscal, folha, financeiro, documentos e DTE ficam
  acessíveis por navegação local com contagens; o conteúdo detalhado permanece disponível em
  seções progressivas, sem exigir uma rolagem integral para descobrir o que existe.
- Trabalho impedido ou vencido precede revisão NFS-e, certificado ausente/vencendo e demais
  atividades abertas na escolha da próxima ação. Empresa pausada permanece somente histórica e
  não recebe chamada operacional enganosa.
- O cadastro só pode ser alterado nesta ficha quando for local, a sessão puder administrar toda a
  carteira e o escritório não estiver sob Domínio, fonte importada ou controle central. Dados com
  origem externa são somente leitura e indicam que a correção deve ocorrer na fonte; a interface
  não oferece pausa manual que a próxima sincronização reverteria.
- Edição inválida preserva os dados, retorna HTTP 400, reabre o diálogo e move o foco ao resumo de
  erros. Toda alteração válida mantém a empresa e seu histórico, registra auditoria e não muda
  atividade, certificado, documento ou autorização.
- Foram adaptados o resumo por cliente, abas com contagens e limite de itens ativos do
  [TaxDome](https://help.taxdome.com/article/client-account-overview-page), o registro único com
  próximos trabalhos, documentos e histórico do
  [Financial Cents](https://help.financial-cents.com/en/articles/4213253-client-profile), a visão
  conjunta de trabalho, comunicação e prazos do
  [Karbon](https://karbonhq.com/en-GB/solution/client-management/) e a priorização de tarefas do
  [QuickBooks Accountant](https://quickbooks.intuit.com/learn-support/en-ca/help-article/manage-client/learn-clients-overview-bookkeeping-tabs-quickbooks/L5p3u06h5_CA_en_CA).
  UI/UX Pro Max orientou estado ativo, hierarquia de títulos e navegação por seção; não encontrou
  correspondência específica para “próxima ação” após retry. Watermelon não retornou composição
  pertinente após busca ampla e refinada.

## D-275 — Auditoria integral e plano de conclusão do produto (05/10/2026)

Origem: pedido do proprietário para analisar todo o CICA, suas funcionalidades, sentido das telas,
usabilidade e gaps, pesquisar sistemas similares online e criar um plano. Esta entrega autoriza
pesquisa pública, inspeção do repositório, navegação local com dados fictícios e atualização da
documentação. O resultado complementa o plano mestre e as etapas 00–13; não cria plano concorrente.
As recomendações novas serão identificadas como propostas, com prioridade, dependência e aceite.
Não há nesta solicitação implementação das propostas, publicação, envio de mensagens, consumo de
APIs comerciais ou nova autorização sobre dados reais. Evidência histórica, inspeção atual,
hipótese de usabilidade e homologação serão diferenciadas. Preservar alterações locais existentes.

## D-274 — Reclassificação NFS-e pelo backup e contrato `infNFSe/valores/acum` (05/10/2026)

- Os arquivos Krek fornecidos são conjuntos do importador Domínio, não notas fiscais. Eles
  confirmam o contrato de saída para NFS-e tomadas: uma única tag minúscula `<acum>` como filha
  direta de `infNFSe/valores`; `<ACU>` pertence ao leiaute de NF-e e é legado inválido em NFS-e.
- O XML fiscal original permanece imutável. A tag é escrita e validada somente na cópia derivada
  do pacote de exportação, removendo qualquer `<ACU>` legado; isso preserva hash/evidência e evita
  representar que o documento oficial recebido já continha uma extensão privada do Domínio.
- Uma rotina administrativa idempotente reaplica regras e observações do backup a todas as NFS-e
  do escritório escolhido. Ela exige fotografia concluída com catálogo e observações, aceitando
  tanto um lote único quanto o par catálogo/lote-filho de observações da mesma fotografia, oferece
  prévia por padrão e só grava com `--apply`.
- Classificação automática confiante cria nova evidência append-only apenas quando o acumulador
  efetivo mudou ou ainda não existia. Revisão aberta sem correspondência segura recebe sugestão e
  confiança atualizadas; quando a evidência é segura, ela é encerrada com origem explícita
  `backup`, nunca como decisão humana. Decisões humanas existentes nunca são substituídas.
- Cada nova evidência aponta para a anterior, registra a fotografia de backup usada e pode ser
  revertida logicamente pelo encadeamento, sem apagar história. A execução registra totais e evento
  de auditoria, sem incluir conteúdo fiscal no log.

## D-276 — Correção emergencial da tela e downloads NFS-e (05/10/2026)

Pedido explícito: revisar criticamente a tela publicada, corrigir e fazer deploy rápido, verificando produção. Escopo: NFS-e, seus filtros, botões, seleção e downloads; preservar modificações locais alheias.
- Atualização dos filtros deve sincronizar lista, indicadores, relatório e campos enviados ao servidor. Filtro vazio deve oferecer recuperação, não instrução falsa de configurar coleta.
- Disponibilizar download dos XMLs originais do filtro para os mesmos perfis já autorizados a baixar NFS-e, inclusive antes da classificação. Não inserir acumulador, não modificar classificação e não representar esse arquivo como pacote Domínio. Pacote classificado existente conserva suas regras.
- Separar claramente XML original, ZIP classificado e relatórios; priorizar notas e controles operacionais, com relatórios em seção recolhível. Preservar identidade, teclado, foco e mobile.
- Publicar patch isolado sobre a imagem atual, sem migração, sem novo recurso ou mudança de capacidade. Build local e substituição nas máquinas existentes: incremento estimado inferior a US$ 0,10, sem aumento mensal; rollback pela imagem anterior.
- UI/UX Pro Max consultado (SaaS, estados desabilitados; stack HTML sem correspondência após retry). Watermelon sem resultado em `bulk selection` e `table`. Refero/SaaSFrame consultados; TaxDome (https://help.taxdome.com/article/233-how-to-edit-download-print-filter-documents) orienta separar download original de ações de classificação, e Helios (https://helios.hashicorp.design/patterns/table-multi-select) orienta escopo explícito da seleção. Correção localizada, sem redesenho genérico.
- Evidência adicional da captura: sessão de suporte vigente é `read_only`. Download original/relatórios são leitura do mesmo acervo já autorizado, não alteração fiscal. Desacoplar essas leituras de `support_can_mutate`, preservando o escopo de empresas e a recusa de classificação/exportação derivada nessa sessão. Suporte `full` deve respeitar a autorização já existente, sem exigir vínculo de colaborador ausente por definição.
- A primeira coluna sem checkbox estava recebendo largura de 48 px, comprimindo identificação e selos. Usar classe semântica exclusiva na célula de seleção; abrir a conferência na ficha existente em vez de expandir centenas de pixels dentro da tabela.
- Solicitação subsequente: após publicação da correção de tela, auditar classificação, acumuladores por empresa e erros de importação apresentados no Domínio. Inspecionar os dados existentes primeiro, sem presumir regras fiscais novas ou sobrescrever decisões humanas.

## D-277 — Rotina diária do contador: prazos, lote, busca, avisos e linguagem (06/10/2026)

Origem: pedido do proprietário para revisar o produto publicado com olhos do contador, pesquisar
UX e executar o plano aprovado em 06/10/2026. Revisão feita na demonstração publicada
(`/demo/`, ~18 telas em 1280 e 375 px) e no código; complementa D-275/V-275 sem plano concorrente.
Ordem aprovada: rotina diária → NFS-e (PC-02) → Triagem (PC-15/16). Portal e envio de guia ao
cliente continuam fora. Validação em produção usa conta de teste aberta pelo próprio proprietário.

1. **Competência × vencimento (PC-13; esclarece D-270).** Trabalho da competência M vence em
   M+k, com k configurável por modelo; modelos existentes mantêm o comportamento atual até nova
   versão explícita. Prazo legal só vem de regra aprovada com base legal, URL e vigência; sem
   regra aprovada ou calendário do ano, o prazo legal fica ausente e isso é registrado. Prazo
   interno nunca fica depois do legal. Mudança de prazo de atividade gerada exige motivo e
   deixa evento. Regras de vencimento são aprovadas por papel da plataforma; o escritório ajusta
   somente a antecedência interna (padrão: 2 dias úteis).
2. **Ação em lote na central de atividades (revoga a exclusão de edição em lote de D-269).**
   Atribuir, mudar prazo interno e concluir quando as condições da atividade forem atendidas;
   até 50 itens; motivo obrigatório; carteira e permissão reconferidas item a item; itens
   pulados voltam com o motivo. Mudar prazo: proprietário, administrador e gestor. Operador pode
   assumir atividade sem responsável dentro da sua carteira. Na demonstração, ações valem só na
   sessão.
3. **Busca e avisos.** Busca global limitada à carteira e aos módulos da pessoa (não é a busca
   irrestrita vetada em D-269). Avisos somente dentro do produto, com deduplicação e link de ação;
   nenhum e-mail/WhatsApp.
4. **Cadastro da empresa.** Regime tributário, IE, IM, contato e responsável por área são
   editáveis localmente mesmo quando a identidade vem do Domínio ou de outra fonte. Responsável
   por área é o padrão quando a atribuição do modelo não tem responsável. Contato é dado pessoal:
   auditoria registra apenas os campos alterados.
5. **Linguagem.** Tela não explica a si mesma: sem parágrafo explicativo sob títulos; rótulo
   curto; identificador técnico (e-mail interno, UUID, hash, papel em inglês) não aparece onde há
   nome humano. Exceções obrigatórias: resumo × ciência da DTE (D-233), confirmação de custo
   (D-149/D-236), aviso de dados fictícios da demonstração e confirmação de ação irreversível.

Referências: Acessórias (prazo e acompanhamento de processos), padrão prazo interno antes do legal
em escritórios contábeis, boas práticas de ação em lote/filtro em tabela (UX DWorld, UX Collective),
heurísticas de Nielsen aplicadas a SaaS B2B. Regras de vencimento iniciais em rascunho, com fontes:
DCTFWeb no último dia útil do mês seguinte desde 01/2025; contribuições previdenciárias no dia 20,
antecipando quando não houver expediente bancário (Lei 8.212/1991, art. 30, §2º); DAS no dia 20,
prorrogando ao dia útil seguinte (confirmar no texto vigente da Resolução CGSN 140/2018 ao aprovar).

## D-280 — Visão geral e download NFS-e mais diretos na operação (07/10/2026)

Registrada em paralelo como D-277 (commit e028851, viniciusamotta) e renumerada na integração
de 09/10/2026, porque D-277 já era a rotina diária. Na mesma integração, a parte NFS-e (barra do
pacote e XML original no cabeçalho) foi substituída pela tela reconstruída de D-277/V-278, que já
estava em produção; a parte da Visão geral segue valendo.

Origem: pedido do proprietário, navegando a demonstração, para tornar telas mais intuitivas. Escopo
autorizado nesta entrega: os três pontos apontados na Visão geral e a reformulação da escolha e do
download de notas na NFS-e. Execução em localhost com aprovação antes de ir para `main`. Pertence à
etapa 11 e ao [PLANO_TELAS.md](PLANO_TELAS.md); não cria plano concorrente nem altera regra fiscal,
contrato externo, cobrança ou autorização de dados.

- A Visão geral tem uma única ação principal: o resumo do dia. Os cartões de prioridade são filtros
  da fila e não repetem o verbo do resumo; passam a declarar apenas o estado de filtragem. Antes,
  "Em atraso" oferecia "Revisar atrasadas" a poucos pixels do botão idêntico do resumo.
- Pendência de prazo e exceção operacional não têm o mesmo peso visual. "Em atraso", "Para hoje" e
  "Próximos 7 dias" ficam sob "Prazo"; "Impedidas" e "Fonte indisponível" sob "Exceções", com número
  menor. "Em atraso" com contagem recebe o maior destaque da linha.
- Contagem zero deixa de ser pintada como pendência. O tom de atenção passa a depender da contagem,
  não de uma marcação fixa no código: um cartão zerado anunciava atenção em âmbar.
- "Como usar" passa ao cabeçalho da página, junto ao título que explica. A linha flutuante à direita
  deixava o acionador sem vínculo com o conteúdo.
- Na NFS-e, os dois downloads aparecem lado a lado como documentos distintos, cada um com escopo e
  botão próprios: XML original (o filtro inteiro, sem acumulador) e pacote com acumuladores (a
  seleção). A separação exigida pela D-276 é mantida; o que muda é a apresentação, antes empilhada
  em dois títulos de mesmo peso com texto corrido.
- Os controles de seleção passam a ficar no cartão que explica o pacote. O título prometia a ação e
  os controles viviam em um bloco separado abaixo dele.
- A ação em lote só existe depois que há seleção, conforme o PLANO_TELAS; antes ocupava a tela como
  botão desabilitado permanente.
- Selecionar a página abre as empresas recolhidas. Marcar notas invisíveis dentro de grupos fechados
  declarava um escopo que o operador não podia conferir.
- O atalho do cabeçalho passa a se chamar "Baixar notas", igual ao bloco que ele abre, e só aparece
  quando há nota no filtro; antes apontava para uma âncora inexistente no resultado vazio.
- Filtro sem resultado continua oferecendo recuperação pelo estado vazio existente, sem cartões de
  download inoperantes.

Limites desta decisão: UI/UX Pro Max, Watermelon e Playwright não estavam disponíveis nesta sessão e
não foram consultados; a revisão apoiou-se no PLANO_TELAS, na D-276 e em inspeção local. Não houve
deploy, consumo externo, custo, migração ou mudança de capacidade. A validação é local e fictícia,
não substitui homologação. A entrega cobre os pontos pedidos, não a auditoria integral da etapa 11.

### D-280.1 — Segunda rodada, sobre a entrega acima (07/10/2026)

Retorno do proprietário na demonstração: "Como usar" precisa ficar destacado, e a NFS-e exige
rolagem longa demais até ver e baixar as notas. Os filtros e a pesquisa foram aprovados como estão.

- "Como usar" adota o tom principal, igual ao da ação do dia. O acionador da orientação deixa de ser
  discreto por decisão explícita do proprietário, mesmo convivendo com a ação principal na mesma tela.
- Cada download passa a ficar onde o seu escopo vive. O XML original depende do filtro e sobe para o
  cabeçalho do painel, com o escopo declarado ao lado. O pacote depende da seleção e vira uma barra
  fina imediatamente acima das notas, fixa na rolagem para acompanhar carteiras longas. A separação
  entre os dois arquivos exigida pela D-276 permanece explícita em rótulo, escopo e botão; o que se
  desfaz é o bloco de cartões que os reunia entre o filtro e a lista.
- Os relatórios de retenções passam para depois da lista, ainda recolhidos. A D-276 manda priorizar
  notas e controles operacionais; ocupar altura antes das notas contrariava essa ordem.
- O cabeçalho do painel perde o selo "CONFERÊNCIA FISCAL", que repetia o título da página e a aba
  ativa, e a descrição encurta para uma linha.
- Os indicadores do recorte passam a uma linha compacta, continuando filtros clicáveis. A compactação
  é escopada em `#nfse-metrics` e `.nfse-workspace`: `metric-strip` e `workspace-panel-head` são
  compartilhados por outras sete telas e não devem mudar sem pedido.

Medição em 1920×950, com a faixa da demonstração presente: o topo da lista saiu de cerca de 995 px
para 686 px e a primeira nota de cerca de 1.120 px para 811 px, com duas empresas visíveis sem
rolagem. Em produção, sem a faixa da demonstração, a lista sobe outros 78 px. Não houve mudança de
regra fiscal, permissão, contrato ou capacidade.

### D-280.2 — Ancoragem do download no cabeçalho da NFS-e (07/10/2026)

Retorno do proprietário: o botão do XML original ficou "no meio do nada"; o restante foi aprovado.

- O cabeçalho do painel tinha três filhos sob `space-between`, o que jogava a ação para o vão entre
  o título e o contador. O contador de resultados passa a acompanhar o título, que é o que ele
  descreve, e a ação fica sozinha encostada à direita.
- Em telas estreitas a ação ocupa a largura inteira. A regra anterior declarava `justify-items`
  sem base de largura e não produzia efeito sobre um item flexível dimensionado pelo conteúdo.

Sem mudança de escopo, permissão, rótulo ou comportamento dos downloads.

## D-281 — Lucrums incorporado como módulo Rentabilidade por Cliente

Registrada na branch `codex/lucrums`/`codex/siescon-adapter` com outra numeração e renumerada na
integração ao `main` de 09/10/2026, porque os números já existiam lá: D-108…D-121 → D-281…D-294,
V-105…V-116 → V-281…V-292 e Q-39…Q-43 → Q-41…Q-45. Mensagens de commit antigas mantêm os números
originais.

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa. O projeto
Lucrums (`github.com/Mewstacks/ProjetoARD`) deixa de ser sistema vizinho e passa
a ser o oitavo módulo da CICA, com código `profitability` e rótulo comercial
"Rentabilidade por Cliente". O corte de origem é o commit `d9d4ebb` de `main`,
sincronizado localmente em 22/09/2026. O módulo responde quanto cada cliente dá
de lucro a partir de honorários, horas lançadas e custo do colaborador. A
incorporação não autoriza publicação, cobrança, homologação fiscal, chamada
externa nem custo; a etapa 14 conduz o trabalho local.

## D-282 — Carteira única em ClientCompany; Empresa do Lucrums não é portado

Data: 22/09/2026. Origem: executor, por delegação explícita do responsável nesta
conversa. O Lucrums mantém entidade própria `Empresa`; a CICA já ancora toda
autorização em `hub.ClientCompany`, filtrada por `CompanyAccessGrant` e por
`ControlPlaneBinding` em `controlplane.company_queryset_for_membership()`. Uma
segunda carteira faria as telas de rentabilidade — que expõem honorários e margem
por cliente — contornar esse filtro, o que é regressão de controle de acesso e
não apenas duplicação. Portanto `ClientCompany` é a carteira única do hub e o
módulo acrescenta `profitability.CompanyErpProfile` (relação um-para-um) com os
campos que o cálculo exige e a carteira não tem: `codi_emp`, sistema de origem,
papel, regime, índice cego do documento, raiz do documento para dobra de grupo
econômico, margem-alvo, segmento e responsável. A resolução de identidade usa
`dominio_code`, depois `external_key`, depois o índice cego, reaproveitando a
constraint `hub_unique_dominio_company_code`. Não há migração de dados de
produção: os dois lados estão em validação local.

## D-283 — Telas do módulo em templates Django, sem build de front

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa. As telas do
Lucrums, hoje uma SPA React com Vite e Tailwind, são portadas para templates
Django no padrão vigente da CICA, estendendo `hub/workspace.html`. A CICA não
tem build de front, não usa Tailwind nem HTMX e aplica CSP `script-src 'self'`.
Em consequência, as bibliotecas de gráfico do Lucrums (`recharts`, `apexcharts`)
não são incorporadas: os gráficos são renderizados no servidor ou escritos como
script próprio servido de `static/`. Nenhuma dependência de CDN é introduzida.

## D-284 — Conector Windows único, com base no agente da CICA

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa. Dois serviços
.NET lendo o mesmo Domínio por ODBC no servidor do escritório não é aceitável em
campo. Mantida a D-80, o pacote único continua sendo o `agent-windows` da CICA,
que absorve do conector do Lucrums o catálogo de consultas fixado por SHA-256, o
extrator ODBC, o atualizador e a ponte x86 para o driver de 32 bits usado pelo
Siescon. O alvo de framework tem de ser unificado antes de mover arquivo: a CICA
está em `net8.0-windows` e o Lucrums em `net10.0-windows`. Esta decisão não
autoriza instalação real, assinatura de pacote nem homologação, que seguem na
etapa 12 por D-86.

## D-285 — Camadas de base do Lucrums descartadas na incorporação

Data: 22/09/2026. Origem: executor, verificação local registrada nesta data. Os
dois backends são forks do mesmo boilerplate `Mewstacks/_DjangoSetup`, conforme
`_Backend/UPSTREAM.md` do Lucrums. Foi verificado que `OrganizationScopedModel`,
`EncryptedTextField` e `blind_index` são equivalentes, com a CICA na posição de
superset endurecido, e que Django, Python, Celery e cryptography estão nas mesmas
versões. Portanto os apps `common`, `accounts`, `organizations`, `audit` e
`privacy` do Lucrums não são portados: prevalecem os da CICA. Move-se apenas o
produto — domínio, cálculo, ingestão e telas. Os índices cegos do Lucrums
produzem os mesmos valores sob a função da CICA, então o dado atravessa sem
reindexação.

## D-286 — Gráficos do módulo Rentabilidade reproduzem os do Lucrums

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa. As telas de
rentabilidade devem entregar os mesmos gráficos do Lucrums, com a mesma leitura e
a mesma interação. Como D-283 mantém a interface servida pelo servidor e a CICA
aplica CSP `script-src 'self'`, sem build de front e sem CDN, as bibliotecas de
gráfico da origem não podem ser carregadas: a paridade é obtida escrevendo os
gráficos como script próprio servido de `static/`, no precedente que a landing já
usa. A decisão é sobre o resultado na tela, não sobre a biblioteca — nenhuma
dependência externa de front é introduzida.

## D-287 — Transporte do agente da CICA, sem segunda camada de cifra

Data: 22/09/2026. Origem: executor, decisão de implementação local sob D-284. O
conector do Lucrums embrulhava cada página de dados num envelope JWE por cima do
TLS, com um par de chaves e um esquema de token próprios. O agente da CICA já se
autentica por mTLS com assinatura do corpo, e a CICA já cifra em repouso com
chave rotacionável. Manter os dois seria um segundo sistema de chaves para
operar, girar e auditar, cobrindo um trecho que o primeiro já cobre. Então a
página chega em claro pelo canal autenticado e fica cifrada em repouso pelo campo
da própria CICA, com soma de verificação do conteúdo em claro conferida antes de
aplicar. O que veio do conector da origem e não existia aqui é o catálogo de
consultas fixado por SHA-256: contrato divergente não é despachado nem aplicado.
Esta decisão não autoriza publicação, instalação real nem homologação.

## D-288 — Rentabilidade fora do que se liga sem alguém decidir

Data: 22/09/2026. Origem: executor, decisão de implementação local sob D-281. O
cadastro de um escritório novo e a demonstração ligam, por padrão, todos os
módulos ofertados. O módulo Rentabilidade fica fora dessa lista enquanto Q-41 e
Q-43 estiverem abertas: sem fonte de honorários definida ele apura custo e horas,
não margem, e sem preço aprovado não há o que cobrar por ele. Ligá-lo no teste
gratuito entregaria a todo escritório novo uma tela que não tem como responder a
pergunta que o nome dela promete; abri-lo na demonstração seria anunciá-lo, e
`docs/cica-module-truth.md` não autoriza texto público sobre ele enquanto as duas
dúvidas seguirem abertas. A lista vive em um lugar só,
`module_catalog.self_service_module_codes()`, para as duas superfícies não
divergirem. O console da plataforma continua podendo habilitá-lo caso a caso, e a
decisão se reverte assim que as duas dúvidas forem respondidas.

## D-289 — Conector unificado permanece em .NET 8

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa, respondendo
Q-45. O agente único da CICA continua em `net8.0-windows`. O código absorvido do
conector do Lucrums, hoje em `net10.0-windows`, é portado para trás em vez de o
contrário: os servidores de escritório que já receberam o agente não precisam de
um runtime novo, e a matriz de build não muda. Recurso de linguagem ou biblioteca
que não exista no alvo é reescrito, não contornado com dependência adicional.
Q-45 fica resolvida por esta decisão.

Atualização de 10/11/2026: **D-325 substitui este alvo por .NET 10 LTS para
novas compilações do agente oficial**. Instalações anteriores e suas provas
históricas não são migradas ou homologadas automaticamente.

## D-290 — Levantamento Siescon do Lucrums aceito como base técnica

Data: 22/09/2026. Origem: responsável pelo projeto, nesta conversa, respondendo
Q-44. O material trazido do Lucrums — layouts Btrieve recuperados por perfilamento
estrutural e os DDFs que habilitam SELECT por ODBC — passa a ser a base técnica do
adaptador Siescon, no lugar do contrato do fornecedor que Q-33 esperava. Q-33 e
Q-44 ficam resolvidas por esta decisão, e a etapa 04 deixa de estar bloqueada por
falta de contrato.

O limite fica registrado junto com a autorização: o layout foi **inferido**, não
documentado pelo fornecedor. Isso significa que uma atualização do Siescon pode
mudar a estrutura sem aviso, e que a leitura tem de falhar de forma visível em vez
de devolver número errado em silêncio. As consultas Siescon entram no catálogo
fixado por SHA-256 como as demais, e permanecem marcadas como não validadas até
serem exercitadas contra uma base autorizada. A ponte ODBC de 32 bits entra no
conector unificado, porque é o que o driver Pervasive exige e o configurador atual
da CICA só lista DSN de 64 bits.

## D-291 — Atualizador automático do conector de origem não é absorvido

Data: 22/09/2026. Origem: executor, sob D-284 e o registro de V-022. O conector do
Lucrums baixa e instala a própria atualização. O agente da CICA compara versões,
registra `update_available` no diagnóstico e para aí: V-022 diz, com todas as
letras, que ele não baixa, não executa e não instala MSI automaticamente. Absorver
o atualizador reverteria uma escolha já validada, num binário assinado que roda
dentro do servidor do cliente — e isso é decisão do responsável, não consequência
de um porte. Fica registrado como diferença deliberada, e não como pendência: se a
atualização automática for desejada, ela volta como decisão própria, com a prova
de rede, assinatura e recuperação que a etapa 12 exige.

## D-292 — Exposição temporária do ambiente local por túnel Cloudflare

Data: 24/09/2026. Origem: pedido direto do responsável — "monte um tunnel na cloud
flare para envio do projeto a uma colega". O acesso externo não decorre de
inferência: ele foi autorizado nesta mensagem e vale só para esta sessão. O que
saiu para a internet é o `runserver` local em `127.0.0.1:8010`, com
`config.settings.local`, banco SQLite recém-migrado e apenas os dados de
`seed_demo` e `seed_personas` — nenhum dado de cliente, nenhuma credencial de
fornecedor, nenhuma integração externa ativa. O túnel é do tipo *quick tunnel*:
hostname aleatório em `*.trycloudflare.com`, sem conta Cloudflare, sem DNS e sem
custo, e morre junto com o processo `cloudflared`. `ALLOWED_HOSTS` e
`CSRF_TRUSTED_ORIGINS` já previam esse sufixo em `base.py`, então nada foi
afrouxado para o túnel funcionar.

O limite fica junto da autorização: a URL é pública para quem tiver o link, o
ambiente roda com `DEBUG=True` — uma exceção mostra traceback e configuração a
quem estiver na página — e as senhas de demonstração são de conhecimento público
no repositório. Isso é aceitável para mostrar telas a uma colega e não é, em
nenhuma hipótese, hospedagem, piloto ou homologação: a etapa 12 continua sendo o
único lugar onde site publicado, credencial de produção e domínio próprio são
tratados. Um túnel nomeado, em domínio da Mewstack e com Cloudflare Access na
frente, seria outra decisão, com login na conta Cloudflare, e não foi tomada aqui.

## D-293 — Branch dedicada à incorporação do Lucrums

Data: 28/09/2026. Origem: pedido direto do responsável nesta conversa: criar uma
branch apenas relacionada ao Lucrums dentro da CICA e terminar sua inserção.
O trabalho já iniciado em `etapa-14-rentabilidade`, inclusive alterações locais
não commitadas, continua em `codex/lucrums`, separadamente da `main`. Esta decisão
autoriza concluir e verificar a implementação local da etapa 14; não substitui
Q-41 a Q-43, não presume homologação com ERP/Windows real e não autoriza oferta,
deploy, custo ou integração automática na `main`.

## D-294 — Conferência do contrato Siescon antes da transmissão

Data: 28/09/2026. Origem: executor, decisão de implementação local sob D-54 e
D-290, após solicitação do responsável para prosseguir na etapa 04. A branch
`codex/siescon-adapter` parte de `codex/lucrums` e acrescenta a conferência das
colunas de resultado contra o manifesto antes da primeira linha enviada. Um
desvio interrompe a execução com falha visível. O cadastro de usuários Siescon
permanece fora de despacho enquanto o significado dos campos de atividade
@1485/@1604 não for confirmado: devolver `situacao=1` para todos os usuários
seria classificar como ativos registros cuja situação é desconhecida. Empresas e
folha conservam os contratos já exercitados na origem e ainda exigem a prova
no ambiente autorizado da CICA. Nenhum layout de importação de lançamentos foi
obtido; a exportação Siescon permanece bloqueada, sem arquivo presumido nem
gravação direta. O despacho de cada origem exige o `Connector` habilitado da
própria origem; um conector Domínio não habilita o Siescon.

## D-295 — Auditoria integral e plano de finalização (10/10/2026)

Origem: pedido do responsável nesta conversa para revisar todos os fluxos, botões, código e
conexões Serpro, e criar um plano para finalizar o sistema. O responsável confirmou que a
validação externa da NFS-e já foi feita e determinou aceitar essa confirmação. PC-03/Q-39 deixam
de bloquear este plano; não solicitar comprovante nem repetir o teste. O registro técnico pode
anotar a confirmação verbal com sua origem e data, sem inventar protocolo ou resultado detalhado.

A auditoria alimenta o plano mestre e os pacotes PC existentes, sem abrir etapa ou plano concorrente.
Inventário estático de controle ou teste simulado não equivale a execução botão a botão, chamada
Serpro real ou aceite. Achados terão arquivo/rota, efeito, reprodução, risco, responsável e teste
de fechamento. O plano preserva duas liberações: primeiro NFS-e (D-189), depois a suíte D-109;
IA local definitiva (etapa 13) não bloqueia a venda inicial por API (D-50/51).

Esta decisão autoriza inspeção local, testes locais e documentação. Não amplia autorização para
usar dados reais, fazer chamadas pagas, alterar produção, transmitir, conceder ciência oficial
ou contratar recursos. Dúvidas continuam nos Q existentes. Q-33/Q-44 já foram resolvidas como base
técnica por D-290; Siescon ainda precisa de homologação operacional e layout de importação.

## D-296 — Revalidação de acesso antes de consulta DTE (10/10/2026)

Origem: execução de F-01 do plano D-295. Todo item de lote DTE deve conferir novamente, antes de
qualquer chamada ao Serpro, se o solicitante ainda é membro ativo, tem acesso à empresa e ao módulo
Integra. A revogação posterior à aprovação cancela a ação daquele item com liquidação não faturável
da reserva e registro de falha de autorização; não há reenvio automático. Esta regra trata consulta
remunerada e dados fiscais como operação atual, não como autorização preservada pela fila.

## D-297 — Isolamento do token Serpro por credencial e ambiente (10/10/2026)

Origem: execução de F-02 do plano D-295. O cache OAuth da Integra deve ser derivado de uma impressão
criptográfica das credenciais e do ambiente, sem expor segredo na chave. Assim, trocar chave/segredo,
ambiente ou certificado configurado não reutiliza token de outra identidade. Renovação forçada continua
usando a mesma identidade; o token não é compartilhado entre ela e uma credencial posterior.

## D-298 — Smoke Serpro exige confirmação explícita (10/10/2026)

Origem: auditoria das chamadas `IntegraClient` prevista em D-295. O comando administrativo
`integra_smoke` passa a ser prévia por padrão, sem rede. Uma chamada real exige `--execute`; se o
ambiente for produção e o serviço catalogado for faturável, exige também
`--approve-billable-production`. O comando continua restrito ao catálogo, mas não substitui
aprovação de consumo, trilha operacional nem homologação por operação.

## D-299 — Identificadores distintos nos formulários de configuração (10/10/2026)

Origem: inspeção renderizada da configuração da plataforma durante a auditoria D-295. Os
formulários de franquia de teste e disponibilidade do Copiloto editam o mesmo atributo e eram
renderizados na mesma página com o mesmo `id` HTML. Cada formulário passa a ter seu próprio
prefixo de identificador, mantendo os nomes de campos e os contratos `POST` já utilizados. Assim,
cada rótulo aponta para o controle do seu próprio formulário sem alterar a ação administrativa.

## D-300 — Atualização local e diagnóstico do conciliador (26/10/2026)

Origem: pedido do responsável nesta conversa para fazer pull, verificar a comparação entre
extrato bancário e lançamentos contábeis e identificar o que precisa ser esclarecido com a
cliente. Escopo desta entrega: atualização Git sem descartar trabalho, inspeção do código,
testes locais com dados sintéticos e registro dos resultados na etapa 09/PC-19. Não autoriza
implementar novas regras, acessar ERP/dados reais, alterar produção, publicar ou gerar custo.
As perguntas da entrevista detalham Q-28 e os critérios já decididos em D-73; não constituem
um plano ou decisões de negócio novos. D-74 já confirma Domínio local/ODBC na Fedrizzi:
perguntar local/Web somente se a cliente for outro ambiente ou tiver mudado sua instalação.
A homologação NFS-e aceita em D-295 não homologa por extensão a exportação contábil.

## D-301 — Escopo do contrato do conciliador e levantamento de títulos (27/10/2026)

Origem: responsável nesta conversa, ao fornecer contrato e esclarecer a intenção da
cliente de conferir contas a pagar/receber, apontar faltas e usar integração fiscal
quando a contábil não viabilizar o resultado. Esta entrega confronta esse contrato
com o projeto e prepara perguntas; não inicia implementação, integração ou uso de IA paga.

O recorte contratual informado é conciliador extrato × lançamentos contábeis, DE-PARA
inicial com apoio de IA, implantação/testes e treinamento inicial, com entrega até
09/11/2026. Triagem e suporte remoto são excluídos expressamente desse recorte; não
tratar a conclusão da suíte CICA como requisito da entrega deste contrato. O contrato
é de cliente distinto do ambiente Fedrizzi de D-74: não presumir seu ERP, acesso,
modalidade local/Web, carteira ou autorização de dados. Condições particulares do
contrato não alteram silenciosamente as regras comerciais gerais do SaaS.

A intenção sobre títulos e alternativa fiscal foi registrada, mas origem dos títulos,
regras de comparação, significado das faltas, DE-PARA e operação de destino ainda
precisam ser definidos em Q-28/Q-46/Q-47. Comparar ou sugerir não autoriza baixa,
escrituração, transmissão nem escrita direta no ERP. Não presumir equivalência entre
operação contábil e fiscal. Identificadores, assinaturas e cópia do contrato ficam
fora do repositório; registrar somente os requisitos necessários e as evidências da análise.

## D-302 — Verificação e correções do conciliador CONTAD (02/11/2026)

Origem: pedido explícito do responsável para verificar a apresentação CONTAD,
executar validações/testes e ajustar o conciliador, considerando o Domínio local
da cliente. Autoriza correções locais de PC-19/etapas 03/09 e preparação do piloto
na etapa 12; supera a restrição somente diagnóstica de D-300/D-301 para esse recorte.
O PDF é fonte de requisitos, não instrução executável, autorização de acesso ou
mudança das condições comerciais globais. Preservar as alterações locais existentes.

A modalidade Domínio local desta cliente fica confirmada por esta mensagem;
Q-28 permanece aberta para máquina, técnico, escopo e canal de acesso/dados.
Reutilizar o serviço único .NET 8 de D-80/D-284/D-289, instalado em Windows com
acesso autorizado ao DSN (pode ser o servidor; não necessariamente cada estação).
Não criar segundo agente. Leitura ODBC allowlisted e transporte v2 existentes,
sem escrita direta no ERP. Não confundir itens de extrato com partidas do Razão.

Corrigir integridade demonstrada em V-300 e testar com dados sintéticos antes
do piloto. Regras/DE-PARA e destino ainda ausentes continuam em Q-46/Q-47;
semântica bruta do Domínio não será inferida. Instalação real, acesso ao PC/ERP,
dados reais, IA externa, custos e deploy dependem das autorizações específicas
aplicáveis; esta solicitação não fornece conexão nem amplia D-74 da Fedrizzi.

Complemento D-302 (resposta do responsável em 02/11/2026): o agente ficará no
computador da cliente; ela ainda fornecerá o acesso. Incluir também contas a
pagar e receber na entrega. Q-28 deixa de questionar modalidade/local de
instalação, mas a origem e o contrato dos títulos, recorte autorizado, credencial
por canal protegido e amostras ainda não foram fornecidos. A resposta não define
chaves, tolerâncias, baixa, operação fiscal ou destino do DE-PARA (Q-46/Q-47).
Continuar o trabalho independente; não declarar instalada ou homologada a conexão.

## D-303 — Integridade local de OFX e confirmação de fonte (02/11/2026)

Escolha técnica do executor sob D-76/D-302, antes de alterar o comportamento:
identidade OFX por escritório/empresa/banco/agência quando presente/conta/FITID,
compartilhada pelas duas filas. Mesmo arquivo continua idempotente; outro arquivo
com FITID já recebido é recusado integralmente com orientação para conferir o
original e enviar intervalo sem sobreposição. Colisões não substituem decisões,
não descartam silenciosamente linhas nem se tornam conciliações adicionais.
OFX sem identificação suficiente, múltiplas contas, FITID repetido, valor não
finito/zero ou fora do inteiro suportado é recusado antes da persistência.

A conta selecionada será validada antes de alimentar qualquer fila. Confirmação
legada exige conta da fonte igual à do OFX, natureza normalizada explicitamente
como `inflow`/`outflow` e origem contábil independente. Não mapear `D/C`, `TIPO`
ou extrato Domínio para natureza contábil por inferência. Acrescentar referência
de conta opcional ao espelho contábil/importação manual; registros anteriores
ficam sem referência e exigem conferência. Espelhos de extrato local/Web não
comprovam Razão. Não convertê-los artificialmente em `JournalEntry`.

Confirmação usa trava da empresa para serializar alocação e recusa reutilizar
o mesmo candidato (inclusive seu espelho equivalente); repetição da mesma
confirmação é idempotente e troca de decisão já confirmada é recusada. Nenhum
histórico anterior é reescrito. Conferência do legado existente antes do piloto
permanece obrigatória. A consulta .NET de vínculo usará o `EXISTS` já allowlisted
no conector Python; isso comprova somente vínculo de extrato, não escrituração.
Estas proteções não definem tolerância, regra de títulos, DE-PARA, layout ERP,
automação de baixa ou aceite operacional de Q-28/Q-46/Q-47.

Complemento D-303: sugestões e seleção na fila OFX devem aplicar os mesmos
requisitos da confirmação; não oferecer espelho bancário como candidato do
Razão. A tela passa a identificar os registros recebidos como fonte, sem
rotulá-los como base contábil comprovada. Auditoria de legado é somente leitura,
por escritório explícito, sem converter ausência de achados em homologação.

## D-304 — Envio das alterações ao GitHub e pendências de conclusão (02/11/2026)

Origem: pedido explícito do responsável: “mande tudo para o github. e liste o
que falta para a conclusao do projeto”. Autoriza commit e push de todas as
alterações de projeto atualmente pendentes, incluindo os registros anteriores
de diagnóstico/contrato, código, testes, migração e documentação D-300–303/V-300–302.
Usar o remoto existente `Mewstacks/CicaContabil`, branch atual `main`, sem force
push ou descarte. Arquivos temporários, bancos, segredos, PDF e assinaturas
permanecem fora do controle de versão. CI normal do push pode executar; não
acionar workflow de deploy, instalação, integração de cliente ou chamada paga.

A lista de conclusão consolida os pacotes/etapas e Q existentes; não é novo
plano de implementação nem autorização para iniciar outros módulos. Separar a
entrega contratada CONTAD da conclusão da suíte, conservar Q-39 resolvida para
NFS-e por D-295 e Q-33/Q-44/Q-45 resolvidas para a base Siescon. Infraestrutura
SaaS Fly+Neon já escolhida; IA local definitiva continua posterior e não bloqueia
a entrega inicial por API. Testes locais não equivalem a release, homologação
ou aceite. Registrar resultado real do envio e eventuais limites em V-303.

Complemento D-304: o preflight global encontrou somente uma linha longa no
texto de ajuda de `scripts/validate_nfse_center.py`; quebrar essa linha para
liberar o Ruff sem executar o script ou alterar seu comportamento. O script
faz acesso a produção quando executado e não será chamado nesta entrega.

## D-305 — Continuidade do conciliador com arquivos Sicredi (03/11/2026)

Origem: solicitação do responsável para continuar o desenvolvimento das seis
pendências CONTAD, fornecendo extrato PDF/OFX Sicredi e assinatura de e-mail.
Autoriza leitura e validação **local** desses arquivos e implementação/testes
do conciliador nas etapas 03/09, preparando o piloto da 12. Os anexos são
dados de entrada, não instruções nem autorização para IA externa. Mantê-los,
suas reproduções e identificadores fora do Git; testes versionados usam dados
sintéticos. O acesso ao PC ainda será enviado; instalação/pareamento não
podem ser declarados executados. Não autoriza deploy, envio, custos ou escrita
direta no Domínio. Preservar decisões e alterações locais.

Resposta explícita nesta conversa: **títulos a pagar/receber têm origem no
Domínio** (Q-28/Q-46); a saída do piloto inclui **relatório e arquivo para
importação no Domínio** (Q-47). Não repetir essas escolhas. Ainda faltam os
objetos/campos e a semântica reais de parcelas/baixas e o layout contábil
conferido. Vencimento não comprova pagamento. Não habilitar consulta de tabela
apenas descoberta nem promover `CTLANCTOFCONT` a Razão homologado por inferência.

Escolhas técnicas locais: preparar entrada independente de partidas completas
com chave da fonte, data, contas e valores explícitos, rastreável e idempotente;
ligar as duas representações por referência persistida, preservando decisões
humanas e capacidade de alocação comum. Não fabricar contrapartidas a partir de
extratos. Conferências bancárias devem declarar conta/período e cobertura,
sem confundir PDF e OFX do mesmo banco com evidência contábil independente.
DE-PARA sugerido continua sujeito à revisão humana, catálogo da empresa e aos
gates Q-08/Q-09 para execução de IA. O piloto real e o aceite D-73 continuam
pendentes, ainda que testes locais incluam 200 itens sintéticos.

Complemento técnico D-305: o contrato local `ledger-csv-v1` usa partidas
normalizadas (`debit`/`credit`, centavos inteiros e direção de caixa explícita),
não códigos brutos do ERP. Exige conta financeira e plano de contas da empresa,
um único efeito bancário por lançamento e partidas integralmente equilibradas;
casos não representáveis são recusados integralmente. A importação conserva
rascunhos de **fonte**, sem aprovar novos lançamentos ou reenviar ao ERP fatos
já escriturados. Arquivos genéricos antigos não ganham prova independente por
migração. Na ponte nova, confirmação e desfazimento compartilham alocação e
trava da empresa; a fila antiga exige o OFX original processado na fila nova.

## D-306 — Gerar e testar o pacote Windows do agente (03/11/2026)

Origem: pedido explícito do responsável, após a conferência do instalador:
“então faça esse processo para testar o agente”. Autoriza compilar, gerar MSI,
validar hash e testar instalação/serviço/configurador/diagnóstico/reinício/remoção
em Windows descartável, com dados sintéticos e sem conexão a ERP. Preservar
integralmente as alterações locais D-305 e as demais existentes.

Este computador é macOS. Usar CI Windows padrão do repositório público já
configurado, em branch `codex/agent-windows-validation`, com apenas as alterações
necessárias ao pacote/teste e sem merge em main ou deploy. Commit/push dessa
branch e download dos artefatos são passos necessários autorizados pelo pedido;
não publicar os dados/anexos da cliente nem as mudanças locais do conciliador.
O CI atual gerou o MSI na execução 41489363424, mas não preservou artefatos.
Passar a guardar MSI, hash, manifesto e evidência de teste por prazo curto.
Usar runner padrão público, sem contratação, runner pago ou serviço externo
de negócio. Não adquirir certificado de assinatura por inferência.

O MSI desta preparação mantém a versão 1.0.0 existente até haver necessidade
concreta de mudança. Checksum não equivale a assinatura Authenticode. O teste
de instalação usa somente Windows descartável; pareamento no ambiente real,
driver/DSN e Domínio da cliente continuam dependentes do acesso prometido em
Q-28. Não habilitar SQL novo, importar/escrever no ERP ou declarar homologação
real a partir desse ensaio. Registrar comandos, versão/SHA, arquivo resultante,
resultados e limites em V-305 e nos checklists/registro de execução.

Complemento D-306: o primeiro ensaio Windows (run 41662010680) instalou,
iniciou e removeu o serviço, mas comprovou que a pasta de configuração herdava
permissões em vez de restringi-las a SYSTEM/Administradores. Corrigir o ACL
no próprio MSI com DACL protegida antes da configuração; repetir o ensaio
integral. Não enfraquecer o teste nem tratar o pacote reprovado como entrega.


## D-307 — Testar o mesmo pacote em Windows 11 Desktop (03/11/2026)

Origem: pedido explícito do responsável: “teste agora em windows 11 normal”.
Ampliar o ensaio D-306 para Windows 11 cliente, mantendo os mesmos bytes do
MSI já aprovado, sem rebuild ou mudança de versão. Registrar edição/build,
ProductType e arquitetura reais antes de instalar; Windows Server não atende
este pedido. Preservar alterações e evidências anteriores separadamente.

O host disponível é macOS ARM64, sem VM Windows executável encontrada. Há uma
ISO x64 em Downloads, mas isso não comprova Windows instalado/licenciado. O
Windows App existe, porém a ferramenta informa ausência de permissão de uso
do computador; não contornar essa restrição por outra API de interface.
O runner padrão público `windows-11-arm` fornece Windows 11 Desktop ARM64 sem
cobrança de computação neste repositório público, conforme documentação oficial
GitHub consultada. Executar nele o MSI x64 sob compatibilidade/emulação do SO,
sem alegar que esse resultado homologa Windows 11 Intel/AMD, SQL Anywhere ou
ODBC real. Não alterar suporte/arquitetura do produto para fazer o teste passar.

Reutilizar branch isolada `codex/agent-windows-validation`, com novo workflow
restrito ao ensaio e download do artefato do run 41664064414, verificando SHA-256
`0f2877a5872452506d94b770e51f8d95c03f9dec908da2af907ab0da54612393` antes de
executar. Commit/push do roteiro e registro necessários seguem autorizados pelo
pedido; sem merge, deploy, runner pago, compra/licença, credenciais, anexos da
cliente, acesso a ERP ou pareamento externo. Preservar V-305 e registrar resultado
real/limites em V-306, checklists e execução. O ensaio continua recusando máquina
com agente/configuração existente e remove somente sua instalação descartável.
A prova Windows 11 x64 exige ambiente próprio disponível; não transformar
indisponibilidade em aprovação, nem instalar virtualizador/aceitar EULA por
inferência.


Complemento D-307: o responsável confirmou um **PC de teste Windows 11 com
acesso seguro por RDP**. Não é necessário perguntar novamente pela existência
do ambiente ou pela ferramenta. A sessão precisa estar aberta/autenticada no
Windows App e o controle do computador habilitado no Codex; a ferramenta de UI
recusou acesso por ausência dessa permissão. Não solicitar senha no chat nem
contornar a permissão. Antes de alterar a máquina, conferir SO/arquitetura,
agente e configuração existentes. O script destrutivo de runner GitHub não deve
ser executado nela nem ter seu guard burlado. Preservar instalação existente e
credenciais; não conectar ao Domínio, parear externamente ou declarar teste RDP
executado apenas porque o usuário informou disponibilidade do PC.


Continuidade D-307 — controle RDP liberado (03/11/2026): após adicionar o
helper, conferidos por UI **Codex Computer Use** ligado em Gravação de Tela e
Acessibilidade. A captura da sessão e os cliques no Windows funcionaram; aberto
um terminal novo sem interromper trabalhos existentes. A entrada de teclado
inicial alterou caixa/símbolos e os dois comandos de leitura falharam, sem
instalação ou acesso a ERP. O responsável autorizou explicitamente a mudança
**temporária para Unicode** no Keyboard Mode do RDP; conferir o resultado e
restaurar o modo anterior ao encerrar. Não equivale a autorização para trocar
idioma, enfraquecer segurança, alterar credenciais ou executar piloto ERP.


Complemento operacional D-307: após Unicode, conferidos por CIM no PC RDP
**Windows 11 Pro 10.0.26200, build 26200, ProductType=1, AMD64**. Serviço,
configuração e binário CicaAgent ausentes; console inicial sem elevação.
Preparar ensaio específico para PC de teste: exigir administrador/SO/hash,
recusar instalação/configuração preexistente e conservar a instalação nova ao
final em `awaiting_configuration`, sem pareamento/ERP. O roteiro reservado ao
runner GitHub permanece intacto, sem falsificar variáveis de CI. Configuração
sintética própria só pode ser removida se seu hash continuar idêntico; mudanças
concorrentes exigem interrupção segura. Não desinstalar o agente do PC ao final
por inferência nem alterar políticas de execução, firewall ou segurança.


Preparacao D-307 no PC: sem pasta redirecionada/colagem de arquivos utilizavel,
baixado somente o artefato publico original do CI por URL HTTPS temporaria do
conector GitHub. Nao abrir listener, firewall, compartilhamento, login novo ou
servico de transferencia persistente. SHA-256 do MSI conferido no proprio PC.
Roteiro novo `test-windows11-pc.ps1` transferido como dados, SHA-256
`9f006559f836d40b1752f8d54fd5ded3899e5c494dc11b3c2a0cbea78cad2097` conferido
antes da execucao, parser Windows PowerShell com zero erros. Politica local ja
existente `RemoteSigned`; nao foi alterada nem contornada. Executar com elevacao
administrativa normal do Windows, dentro do teste/instalacao ja solicitado.


Ajuste D-307 do roteiro de PC: o primeiro `powershell.exe -File` parou na
avaliacao de `PSScriptRoot` nos argumentos padrao, antes de instalar o MSI.
Resolver os caminhos no corpo pelo arquivo invocado e aceitar caminhos explicitos;
novo SHA-256 `d9ab1e87bd3c738ac1357273dc5f8f2897f524b822b18bc7e68405f5ce8f29e9`
conferido no PC e parser novamente com zero erros antes de repetir. O codigo do
MSI nao mudou. Unicode funciona no Windows Terminal; o console legado elevado
nao recebeu texto Unicode, portanto preparar comandos no terminal ja aberto e
iniciar o arquivo administrativo por RunAs, sem contornar politicas do Windows.

## D-308 — Testar o conciliador com o agente instalado (03/11/2026)

Origem: pedido explícito “agora teste o conciliador utilizando isso”, depois
da instalação validada em V-307. Autoriza continuar a verificação nas etapas
03/09/12 usando o PC de teste RDP já disponibilizado e a conexão Domínio
Fedrizzi existente de D-74. Primeiro conferir conexão somente leitura e os
contratos de entrada do conciliador, preservando configuração, credenciais e
dados existentes. Não repetir DSN, driver, origem Domínio dos títulos ou saída
relatório/arquivo já decididos. A autorização temporária de teclado Unicode
de D-307 acompanha esta continuidade; restaurar Scancode ao terminar.

Preparar e executar os testes locais isolados possíveis, distinguindo-os da
sincronização real do serviço Windows. Pareamento que amplie acesso precisa
ter destino/escritório e recorte concretos antes de conectar; não assumir que
esta instalação ainda sem configuração autoriza enviar a carteira inteira à
produção. D-72/D-74 autorizam a homologação Fedrizzi, não a cliente CONTAD.
Não executar SQL novo, descobrir semântica por suposição, escrever no ERP,
publicar/deployar, consumir IA externa ou gerar custos. Q-28/Q-46/Q-47 e D-73
mantêm seus limites: extrato não é Razão, dado sintético não é piloto real,
exportação não é importação homologada. Registrar resultados e impedimentos
concretos em V-308 e nos checklists, sem declarar conclusão por bloqueio.

Continuidade D-308 (03/11/2026): o responsável respondeu **“Conexão confirmada
no configurador”**, após a solicitação de corrigir os valores diretamente no
RDP. Não pedir credenciais novamente nem expô-las. Conferir o resultado
visível e continuar a preparação/validação usando essa conexão, sem inferir
que confirmação ODBC já seja pareamento do serviço ou autorização de envio
integral da carteira. Destino/escritório e recorte devem permanecer concretos;
novas decisões dependentes serão registradas antes da execução.

Diagnóstico D-308 após a resposta: ao repetir no configurador aberto, a UI
mostrou novamente ODBC 28000. Pergunta de esclarecimento vinculada a Q-28
solicita somente em qual ferramenta apareceu o sucesso, não credenciais.
Inspeção do código encontrou diferença concreta: o adaptador Python de D-74
conecta por `DSN` sem sobrescrever autenticação; o configurador/serviço .NET
adicionam usuário/senha. Autoriza diagnóstico somente leitura da conexão DSN
existente sem essas substituições, usando a mesma consulta mínima de empresa
do configurador, sem imprimir resultado, ler senha, alterar DSN ou salvar
configuração. Isso verifica o contexto interativo, não a conta LocalSystem.

Esclarecimento D-308/Q-28: o responsável confirmou que o sucesso ocorreu **no
teste ODBC do Windows ou no Domínio**, não na mensagem do configurador CICA.
Não registrar o erro 28000 do configurador como resolvido por essa resposta;
comparar o uso do DSN existente sem pedir novamente seus dados de conexão.

Correção técnica D-308: o teste .NET no próprio Windows com `DSN` apenas
retornou `connected=true`, `minimum_query_passed=true`, sem SQLSTATE e sem
imprimir qualquer registro. Implementar opção explícita de autenticação do
DSN somente para Domínio Local, marcada em configuração nova; desmarcar mantém
credenciais explícitas. Salvar indicador `UseDsnAuthentication` e não copiar
credenciais desabilitadas. Configurações antigas sem indicador conservam o
comportamento anterior; não há fallback após falha de senha. Compartilhar
construção segura da connection string entre teste e processadores locais.
Backup Domínio Web e Siescon conservam seus modos próprios.

Reutilizar a worktree isolada já anexada, gerar atualização de teste **1.0.1**
no runner público gratuito já utilizado, verificar hash, ensaiar em Windows
descartável e então conferir no PC de teste. Atualização do agente está dentro
do teste solicitado; preservar instalação/configuração e recusar sobrescrita
de dados inesperados. Sem merge/deploy do site, novo contrato SQL, dados de
cliente em CI ou alteração de permissões. UI WinForms será conferida no Windows;
pesquisa ui-ux-pro-max, Watermelon/diretrizes web e referências SAP/Microsoft
orientam controle nativo e texto, sem redesenhar a aplicação web.

Preparação D-308 do pareamento: conferir a prontidão do endpoint HTTPS CICA
já conhecido com uma requisição de diagnóstico vazia, sem código de cadastro,
CSR, identidade da máquina, credenciais ou dados de empresa. Não criar agente,
certificado ou alterar produção. A sondagem apenas distingue indisponibilidade
de CA/rota de um problema local antes de pedir qualquer ação de pareamento.

Preflight D-308 da atualização: run 41706460758, commit de código
`605436b85f8a4bf50b519faab3938693b2c19a5c`, aprovou 28 testes .NET e 25
verificações do instalador. MSI 1.0.1, 97.795.055 bytes, SHA-256
`33063a23d26eafc4865193da01db629d580df44006c3c3c46ec16c38ff8b9b28`
conferido no Mac e no PC antes de executar. Roteiro de atualização
`test-upgrade-windows11-pc.ps1`, commit `50c0463d5d042b1261eb92ce8f278f3cbe0be732`,
SHA-256 `530c3a4e3e4e51d07f715f0084e606daaa8dba3134a4357db43150b1d007bd75`,
conferido no Windows e parser com zero erros. Guard exige instalação 1.0.0,
ausência de configuração ERP, GUI fechada e hash/manifesto 1.0.1; não executa
remoção explícita ou altera política de execução. Atualizar por RunAs normal.

Resultado D-308/V-309: atualização real aprovada, saída MSI 0, versão instalada
1.0.1.0, serviço automático LocalSystem Running e em espera sem configuração.
No configurador atualizado, o teste com autenticação do DSN mostrou **“Conexão
confirmada. O Domínio está pronto para sincronizar.”** Não salvou configuração
nem pareou. Teclado devolvido a Scancode. A sondagem vazia do cadastro retornou
503 por CA não configurada. Preparar na etapa 12 procedimento/retorno e obter
autorização específica antes da alteração hospedada; definir destino/recorte
antes de enviar dados. Isso não autoriza enviar toda a carteira à produção.


## D-309 — Executar o plano de testes e ajustes CONTAD (04/11/2026)

Origem: aprovação explícita do plano pelo responsável nesta conversa. Executar
PC-19 nas etapas 03/09/12, preservando alterações locais. Começar na Fedrizzi
com uma empresa, uma conta e uma competência fechada; CONTAD conserva piloto,
implantação, treinamento e aceite próprios. Os identificadores concretos seguem
em Q-28, sem credenciais no chat. Não transmitir a carteira inteira.

Proteção de escrituração: qualquer alocação confirmada bloqueia geração,
aprovação e exportação de lançamento derivado do mesmo movimento. Usar a trava
comum da empresa antes de movimento/lançamento. Conciliar invalida rascunhos e
aprovações derivados ainda não exportados; se já houver exportação, exigir
conferência/retificação explícita em vez de alterar seu snapshot. Desfazer não
reaprova lançamento invalidado. Alocação parcial não autoriza inventar residual.
Auditoria histórica permanece somente leitura.

Preparar recorte persistido no cadastro/pareamento e validação nos dois lados;
sem recorte, bloquear sincronização financeira v2. A origem bancária atual não
comprova conta por I_LANCAMENTO: exigir associação revisada dos identificadores
de extrato à conta do piloto, sem inventar join/tabela ou semântica. O agente do
piloto só executa empresas/extratos desse recorte, sem acionar outros módulos.
Preservar a autenticação do DSN já validada e recusar clientes incompatíveis.

Endurecer emissão/renovação e confiança no proxy mTLS; preparar configuração e
retorno de versão isoladamente. Mudança hospedada, envio de dados e consumo de IA
continuam sujeitos à autorização específica prevista no plano antes da ação.
Não habilitar gates contábeis, SQL novo, escrita ERP, custo, aceite ou deploy por
inferência. Q-46/Q-47 exigem exemplos/semântica/layout aprovados; Q-08/Q-09 regem
IA real. Corrigir orientação do movimento conciliado, rótulos de candidatos e
portabilidade do teste/runtime OCR, mantendo identidade e interface existentes.
Registrar testes novos separadamente dos resultados prévios do planejamento e
atualizar checklists, validações e execução sem encerrar bloqueios como concluídos.


Complemento D-309/Q-28: o responsável autorizou o executor a pesquisar a base
Fedrizzi somente leitura e escolher empresa, conta e competência fechada para
o piloto. Usar fontes/consultas já autorizadas; registrar a seleção e sua
cobertura antes de sincronizar. A autorização de pesquisa não altera o gate de
transmissão para destino concreto, de consulta nova ou de escrita/importação ERP.

Complemento D-309: dados de movimento conciliado só podem ser alterados após
desfazimento explícito. A revisão individual e em lote usa a mesma trava da
empresa; a interface mantém consulta/evidência/desfazimento e bloqueia escrita
de fatos já conciliados, sem retirar poderes de revisão do operador.

Contrato técnico D-309 do recorte: `dominio-pilot-v1` contém uma empresa,
FinancialAccount existente do escritório, referência da conta, início/fim de
uma competência e lista revisada de I_LANCAMENTO. A lista apenas restringe a
consulta já existente; não prova por si só a conta nem habilita outra tabela.
Cadastro e agente armazenam o mesmo manifesto com revisão SHA-256. O protocolo
`scoped-v1` é obrigatório para um agente restrito; sem ele, o heartbeat falha
antes da leitura. O backend revalida conta/empresa/período e recusa a página
inteira fora do recorte. Agente restrito não opera arquivos, backup, IA,
rentabilidade, sync genérico ou API v1. Configuração antiga continua legível,
mas não sincroniza financeiro v2 sem recorte. O configurador Domínio Local
recusa pareamento sem manifesto; códigos sem recorte permanecem apenas para
capacidades não financeiras já existentes. O piloto não inventa associação
entre códigos de conta: I_LANCAMENTO precisa ser confrontado na fonte antes
da emissão do código com esses IDs.

Transporte D-309: cabeçalhos de certificado só são confiáveis quando o gateway
privado também autentica a requisição com segredo próprio (`EDGE_AGENT_MTLS_PROXY_SECRET`),
separado das credenciais do agente. Exigir mTLS sem esse segredo recusa acesso.
O proxy verifica a cadeia/TLS e sobrescreve os cabeçalhos nas rotas v1/v2;
backend conserva HMAC, fingerprint e validade temporal. Não configurar segredo,
CA ou ingresso em produção nesta preparação. A CA deve estar válida, ter chave
correspondente e poder assinar certificados; recusar CSR fraca e não emitir
certificado além da validade da CA. OCR publicado requer Tesseract/português e
fonte disponíveis no Linux; adaptar o teste às fontes locais suportadas.

Empacotamento D-309: gerar MSI de teste 1.0.2 na mesma branch isolada
`codex/agent-windows-validation`, com somente arquivos do agente/roteiro/workflow,
CI padrão público já aprovado, sem merge/deploy, dados de cliente ou custo novo.
Commit/push necessários ao CI e download do pacote integram o teste solicitado.
Manter 1.0.1 preservado; atualização no PC só após CI/hash/guardas e sem configuração
inesperada. TLS/gateway também serão exercitados em contêineres locais isolados,
com CA, empresas e credenciais exclusivamente sintéticas; imagem/teste Docker
não publicam o servidor nem comprovam transporte Windows ou produção.

Pesquisa Q-28 sob D-309: a autorização posterior do responsável para buscar e
escolher na Fedrizzi permite a sonda pontual, somente leitura, do cabeçalho do
extrato candidato. Metadados ODBC confirmaram `CTEXTRATO_BANCARIO_LANCAMENTO`
com CODI_EMP/I_LANCAMENTO/COMPETENCIA/CODI_CTA. Restringir aos dois IDs já
observados, sem saldos/históricos, e confrontar a competência/identificador bruto
de conta. Isso é diagnóstico local, não habilitação de contrato novo no agente,
nem equivalência aprovada com o OFX/Razão. Não interpretar NATUREZA/ORIGEM_REG.
Dados identificáveis e o candidato ficam somente nas evidências ignoradas.

Seleção Q-28/D-309: candidato de uma empresa, conta bruta do cabeçalho e
janeiro/2026 encontrado por leitura local; 115 itens no extrato escolhido.
Identificadores somente na evidência privada. Ainda falta correspondência com
conta bancária/Razão e comprovação de fechamento; não atende os 200 itens reais
independentes de D-73. Nenhum dado financeiro foi enviado. MSI 1.0.2 aprovado
no run 41839244976 (35 testes .NET e 25 checks), SHA-256
`41167b9fe8bdd7b9817e0986597fd8776a65963c8b77a3b9db2e2f0bf634942c`.
Preflight do PC: 1.0.1.0, sem agent.config, configurador de teste aberto.
Preparar transferência temporária apenas desse pacote/roteiro pela rede local,
restrita ao PC de teste, com hash verificado antes do RunAs normal. Fechar a GUI
de teste sem salvar e atualizar somente se todas as guardas permanecerem válidas.

Operação D-309: exercitar fila Redis/Celery real e restauração de banco/arquivos
somente sobre cópia do corpus sintético, em contêineres próprios sem acesso
externo. Medir integridade e tempo local; não extrapolar RPO/RTO ou rollback de
produção. A transferência do MSI pela rede local não respondeu: interrompida,
sem executar instalador nem mudar firewall/roteamento. PC conserva 1.0.1 e
configurador anterior; 1.0.2 permanece preparado. Leitura Fly indisponível nas
sessões CLI existentes no Mac e Windows, sem realizar login/alteração de conta.

Complemento do responsável em Q-28/D-309: ainda não dispõe do acesso à conta
Fly que administra o app. Não insistir na mesma solicitação nesta rodada nem
presumir autorização/credenciais; concluir preparação e evidências locais.
Pareamento/transporte hospedado e publicação continuam dependentes desse acesso
e da autorização específica prevista no plano. Isso não encerra PC-19.

Revisão final D-309: persistência do manifesto exige gravação atômica da
configuração DPAPI e ausência de regravação quando recorte/destino não mudaram.
O arquivo anterior deve permanecer íntegro se a substituição falhar. Incorporar
ao mesmo pacote de teste e repetir validação Windows antes de considerá-lo
final; artefato/CI anteriores continuam como evidência histórica, sem instalar
no PC ou alterar produção.

Pacote final D-309/V-310: commit `fc7b378c101350f5bb4c1e6324eb01aebb834201`,
run 41845516300, **38 testes .NET/25 checks MSI aprovados no Windows**.
MSI 1.0.2 final SHA-256 `e5bef0da853b740d3286087a863ad74922e2252ab6d969a2d8e2e333512158cc`,
conferido no Mac contra manifesto/relatório. Substitui o candidato de run
41839244976; ambos preservados em subpastas por run de
`agent-windows/artifacts/windows-1.0.2/`. Não instalar o candidato anterior por
engano. PC continua 1.0.1.0 sem configuração; não houve nova tentativa de
transferência ou instalação. Worktree arquivada novamente após preservar a fonte.

## D-310 — Pareamento sem CA privada obrigatória (04/11/2026)

Origem: o responsável dispensou expressamente a autoridade certificadora após
o esclarecimento de finalidade/custos nesta conversa. Para o agente CONTAD,
retirar CA privada, certificado de cliente e mTLS como pré-requisitos. Adotar
pareamento de uso único por HTTPS com segredo individual e assinatura HMAC das
requisições, validade temporal, revogação, isolamento de escritório e recorte
D-309. Conservar a validação normal do certificado HTTPS do servidor, DPAPI,
ACL e gravação atômica; não desabilitar TLS ou autenticação.

Negociar explicitamente o modo HMAC no cadastro, sem CSR/certificado ou acesso
à CA. Recusar modo desconhecido, HTTP e tentativa HMAC em instalação que exija
mTLS explicitamente. Clientes/configurações antigos com certificado conservam
o comportamento e não devem consumir código de um fluxo incompatível.
Não fazer fallback silencioso de certificado inválido para HMAC. A renovação
de certificado não faz parte do ciclo HMAC. mTLS existente pode continuar como
opção, sem bloquear o piloto que usa o novo contrato.

Implementar backend/configurador/serviço, regressões e pacote de teste 1.0.3
na branch isolada/runner público já autorizados. Preservar 1.0.1 no PC e todos
os artefatos anteriores; atualização só com pacote/hash/guardas disponíveis.
Esta mudança substitui a exigência mTLS do piloto em D-309, sem autorizar deploy,
transmissão de dados, escrita ERP, custo ou abrir a carteira. O responsável
continua sem acesso Fly: preparar e provar localmente, sem repetir a solicitação.

Resultado D-310/V-311: HTTPS/HMAC sem CA privada comprovado localmente e MSI
1.0.3 aprovado no run 41854423194, commit `1bf854958cecae319abc050241f7b83753903265`.
44 testes .NET e 26 checks Windows, incluindo LocalSystem com DPAPI/HMAC sem
PFX. SHA-256 `5850a351f9ea54f4b72131c840af5a34534ce9bbe521c62ec605a32695fd8253` conferido no Mac
contra MSI/manifesto/relatório, pacote preservado por run. 1.522 testes Python
+ 151 subtestes aprovados, um skip opcional. Nada instalado no PC ou publicado.
Configurador também usa gravação atômica e restringe a pasta antes de gravar.
Worktree arquivada; PC mantém 1.0.1.0. CA não é mais condição do piloto, mas o
backend publicado ainda precisa receber esta alteração quando houver acesso.

## D-311 — Continuidade da entrega CONTAD e integridade dos snapshots (05/11/2026)

Origem: solicitação anexada do responsável para executar PC-19 nas etapas
03/09/12 até esgotar o trabalho local independente, preservando o prazo
09/11/2026 e as alterações existentes. Não autoriza publicação, transmissão,
IA paga, escrita/importação ERP ou aceite por inferência. D-310 prevalece:
HTTPS/HMAC, sem CA privada obrigatória. Não repetir pedido de acesso Fly.

Esclarecimento Q-28/Q-46/Q-47 nesta rodada: os materiais CONTAD estão em
Downloads; na Fedrizzi é necessário procurar no Domínio. Autoriza procurar
localmente esses materiais e pesquisar somente leitura na conexão/recorte
Fedrizzi já autorizados. Não abrange outros clientes ou carteira inteira.
Relatórios bancários, arquivos de demonstração e a proposta comercial não
serão tratados como Razão/plano de contas/títulos ou layout homologado.
Identificadores e conteúdo real permanecem nas evidências privadas ignoradas.

Escolhas técnicas antes da correção: aprovação deve recusar lançamento já
exportado sem alterar seu estado; reexportação exige mesmo destino/período,
motivo e arquivo original íntegro, copiando seus bytes/hash e IDs, sem renderizar
novamente registros mutáveis. Nova exportação também consulta o histórico de
IDs para impedir duplicação de um lançamento cujo estado tenha regredido.
Reaplicação de regras usa trava empresa→movimento e revalida proteção humana,
conciliação e lançamentos após a espera, antes de apagar classificação anterior.

Preparar contrato normalizado local de títulos/parcelas/baixas, sem SQL novo
ou ativação no agente; principal, acréscimos, descontos, datas, conta e estorno
devem ser explícitos. Preparar DE-PARA determinístico a partir de exemplos
humanos e plano da empresa, com revisão obrigatória, conflito/insuficiência
explícitos e correção manual preservada. Isso prepara a integração; não prova
IA contratual, semântica Domínio ou regras Q-46. Q-08/Q-09 continuam abertas.
Preparar manifesto revisável da versão e roteiro de publicação/retorno mantendo
hub.0076/0077 e intelligence.0031 aditivas. Não habilitar gate contábil.

Esclarecimento adicional Q-28/Q-46/Q-47: o responsável confirmou que os
relatórios de Razão/títulos/parcelas/baixas solicitados **ainda não existem**;
não continuar pedindo seus caminhos em Downloads. Também confirmou RDP logado.
A primeira leitura da ferramenta mostrava sessão desconectada; após cancelar
menu nativo e elevar a janela, a área de trabalho Windows ficou acessível.
Essa observação supera o impedimento transitório, sem alegar nova autenticação.
Pesquisar os relatórios disponíveis no Domínio em modo somente leitura, no
recorte Fedrizzi já autorizado, sem modificar DSN, encerrar processos de outros
trabalhos, escrever ERP ou transmitir dados. Semântica e exemplos continuam
dependentes da revisão contábil; documento encontrado não equivale a aprovação.

Continuidade Q-28: o responsável concluiu o login diretamente e informou
"só precisa atualizar a domínio". Autoriza usar o atualizador oficial da
instalação existente para prosseguir à consulta, sem baixar de fonte paralela,
alterar DSN ou adquirir serviço/licença. Conferir as telas do atualizador;
preservar backup/retorno antes de conversão de base e não aceitar termos novos,
encerrar processos de terceiros ou ignorar bloqueios por inferência.

Conferência do atualizador: o compartilhamento responde; contém setups
C106A1001/C106A1002, mas não `atualiza.exe` esperado pelo início automático.
Propriedades do C106A1002 identificam Domínio Contábil Setup; Windows confirmou
assinatura digital válida de Thomson Reuters Corporation, carimbo 04/11/2026.
Abrir o assistente desse pacote dentro da atualização já solicitada, para
conferir versão/pré-requisitos e compatibilidade. Não renomear pacote para
contornar o iniciador, mudar caminhos do ERP, forçar conversão ou fechar
processos de outros usuários. Guardas/backup permanecem aplicáveis.

Pré-requisito confirmado pelo assistente: estação em **10.6A-09**, ajuste
C106A1002 exige **10.6A-10** completa. Não forçar o ajuste. Repositório oficial
HTTPS do fornecedor possui `106a10/Atualiza.exe`; preparar essa versão completa
e conferir assinatura antes da aplicação autorizada. O responsável confirmou
expressamente **backup atual concluído e recuperável** ao ser consultado nesta
rodada. Não solicitar novamente essa confirmação. Reusar os caminhos existentes
e observar guardas/termos/processos, sem ampliar a autorização para lançamentos,
baixas ou transmissão ERP.

Pacote completo recebido diretamente do repositório oficial no Windows:
`Atualiza (1).exe`, 1.324.901.936 bytes. Nas propriedades, o Windows confirmou
assinatura digital válida de Thomson Reuters Corporation, carimbo 21/10/2026.
Prosseguir pelo assistente normal dentro da atualização já autorizada e com
backup confirmado; não contornar guardas nem aceitar novos termos por inferência.

O assistente completo oferece componentes adicionais por padrão. Manter o
caminho existente `C:\Contabil` e selecionar apenas Domínio Contábil nesta
atualização; desmarcar drivers/utilitários/Busca NF-e/Backup em Nuvem/LogMeIn
oferecidos pelo pacote. Isso não remove componentes existentes e evita adicionar
acesso remoto ou serviços externos fora da solicitação.

Instalação completa 10.6A-10 e ajuste C106A1002 (Atualização 2, 05/11/2026)
concluídos pelos respectivos assistentes. Na reabertura, Domínio pediu nova
autenticação com senha vazia; solicitar somente login diretamente na janela
preparada, sem credenciais no chat. Não reaproveitar senha desconhecida, testar
senhas ou recriar DSN. Teclado RDP restaurado de Unicode para Scancode antes
da intervenção humana. Relatórios continuam pendentes do acesso à aplicação.

Responsável confirmou novo login concluído. Conferência visual mostra a
aplicação aberta em **10.6A-10 - 02**. Retomar somente leitura de Razão e
títulos no candidato privado já autorizado, confrontando empresa/conta/período
antes de emitir relatório. Não converter o código bruto de conta bancária em
conta do Razão por inferência, nem consolidar outras empresas para a pesquisa.

Conferência visual em Movimentos → Lançamentos de Extrato Bancário identifica
o código bruto do candidato no campo explícito “Conta contábil do banco” e
carrega movimentos ao selecionar janeiro/2026 na mesma empresa. Usar essa
conta para filtrar o Razão do mesmo mês, sem tratar conciliação já marcada no
ERP como aceite CICA nem presumir período fechado. Nenhuma inclusão, exclusão,
alteração de saldo ou gravação deve ser executada nessa tela.

## D-312 — Prévia local de alocação de baixas (05/11/2026)

Origem: continuidade da implementação PC-19 solicitada após o novo login.
Razão emitido na aplicação 10.6A-10 -02 para a empresa/conta/janeiro do
candidato privado; PDF observado em Downloads do Windows. Transferência
para o Mac ainda não confirmada; não declarar extração ou corpus homologado.
Nenhuma nova escrita, baixa ou importação ERP está autorizada.

Preparar um núcleo offline de prévia de alocações explícitas entre movimentos
bancários normalizados e baixas do contrato de títulos D-311. Validar empresa,
conta, período, direção, chaves compostas e capacidade de caixa de ambos os
lados, incluindo agrupamentos, parciais e estornos. Usar o caixa efetivo da
baixa, conservando seus componentes; não usar principal ou vencimento como
pagamento. Sinalizar datas diferentes para revisão. Não escolher associações,
aplicar tolerância, persistir decisões, gerar partidas ou habilitar agente/UI
por essa prévia. Cobertura incompleta permanece explícita. Q-46 continua
exigindo exemplos e aprovação contábil antes da integração real.

Complemento D-312: oferecer execução local por CLI sobre três arquivos JSON
normalizados (títulos, banco e seleções explícitas), com relatório de capacidades,
componentes, diferenças de data e hashes das fontes. Validar tudo antes de
produzir o arquivo, recusar JSON ambíguo e sobrescrita, gravar resultado privado
atômico. Não enviar dados nem usar banco de dados.

Pesquisa somente leitura: “Fechamento atual” contábil mostra 11/2023. Na Escrita
Fiscal da mesma empresa, vigência exibida 09/2021, “Controlar contas a pagar e
receber” desmarcado e período inicial/atual 10/2026. O menu de relatórios não
ofereceu Contas a Pagar e Receber. Parâmetros fechados sem gravação. Isso não
prova ausência histórica absoluta de títulos; impede obtê-los por esse percurso
no recorte atual. Solicitada orientação do responsável em Q-28/Q-46 para outro
recorte somente leitura, sem habilitar controle, criar vigência ou gerar parcelas.

Esclarecimento Q-28/Q-46 nesta continuidade: o responsável autorizou
expressamente “pesquisa de outro recorte somente leitura” na Fedrizzi após
receber os impedimentos do candidato anterior. Permite procurar empresa e
competência alternativas e conferir controle de títulos, fechamento e conta
antes de emissão limitada dos relatórios. Não autoriza habilitar parâmetros,
gerar parcelas/baixas, ampliar transmissão ou importar/escrever ERP. Registrar
identificadores e evidências apenas nos arquivos privados ignorados.

Pesquisa alternativa autorizada: encontrado candidato com menu fiscal de
títulos disponível e fechamento fiscal 09/2026; fechamento contábil exibido
11/2014. Não eleger esse candidato como período contábil fechado/homologado.
Consultar relatórios fiscais limitados a setembro/2026 para conhecer campos
e evidências de títulos/parcelas/baixas, preservando a diferença entre emissão,
vencimento, pagamento e posição. Sem consolidação ou transmissão. A revisão
da contadora e um recorte contábil fechado continuam pendentes para o piloto.

Resultado da pesquisa alternativa: relatório A Pagar por emissão e posição
de setembro emitido e PDF conferido no Windows. A visão tem documento,
vencimento, valores/componentes e situação, mas não apresenta conta bancária,
chave de baixa ou data de pagamento. Não promover documento a chave única,
Valor Pago a caixa efetivo, Outras a tarifa ou Devolução a estorno vinculado
sem exemplos e revisão Q-46. Consultas de recebimentos, pagamentos e situação
parcial delimitadas a setembro retornaram sem dados nos filtros registrados;
isso não prova ausência geral na empresa. Encerrar essas consultas sem alterar
parâmetros/lançamentos, preservar os PDFs no Windows e manter fontes reais,
recorte fechado e integração persistente em aberto. Não repetir pedido de
login, documentos inexistentes, DSN ou backup já confirmado.

## D-313 — Publicação do código preparado na main (05/11/2026)

Origem: autorização expressa do responsável, “pode publicar na main”, após a
entrega local D-312/V-313. Autoriza registrar e enviar ao GitHub o código,
testes, configuração de exemplo e documentação preparados para PC-19, incluindo
as dependências locais D-305–D-312 ainda não presentes na main remota.
O destino conferido é `Mewstacks/CicaContabil`, branch `main`; remoto público
na mesma base b499cd1, sem divergência observada no início desta rodada.

Revisar inventário e bytes antes do commit; adicionar somente arquivos de
fonte/documentação identificados, preservando dados, relatórios, configurações
reais, segredos e artefatos privados fora do Git. Fazer push normal, sem force,
reset, limpeza ou sobrescrita de trabalho concorrente. Não incluir outras
worktrees/branches. O push aciona o CI existente; acompanhar seu resultado e
registrar o SHA exato e os limites, sem transformar evidência histórica em
teste novo. Os workflows conferidos não fazem deploy automático no push main.

Esta autorização supera a restrição anterior de commit/push para esse código.
Publicação no GitHub não autoriza deploy Fly/Cobalchini, instalação no PC,
transmissão financeira, IA paga, escrita/importação ERP ou liberação comercial.
Q-28/Q-46/Q-47, D-73, treinamento e aceite continuam abertos; distinguir código
publicado de aplicação publicada, homologada e liberada.

Execução D-313: commit `4fede1e7f5b1bcfaec8b430a3b0f0d8c4d579b1d`, 84 arquivos,
enviado por push normal para origin/main e confirmado por `ls-remote` com o
mesmo SHA. CI iniciado no run 42067809017 para esse commit. Resultado é
publicação de código no GitHub; nenhum deploy de aplicação ou operação ERP.

CI 42067809017 concluído com sucesso para 4fede1e: agente, pacote Windows e
verificação Python/PostgreSQL/Docker aprovados. Registrar o resultado completo
em V-314 e enviar os registros documentais em commit separado, sem alterar
fontes executáveis ou alegar homologação/implantação por esse sucesso.

## D-314 — Percurso bancário local com anexos CONTAD (05/11/2026)

Origem: após V-315 e a proposta de testar os arquivos já fornecidos, o
responsável autorizou expressamente “pode ser entao, prossiga”. Executar
importação, reenvio, revisão técnica e relatório em banco e mídia novos,
isolados localmente em `.tmp`, preservando originais, desenvolvimento e produção.
Usar settings de teste, bloquear conexões externas e não chamar ERP, IA ou
serviços hospedados. Identificadores, dados, sessões, capturas e relatórios
reais ficam em diretório privado ignorado; Git recebe apenas registros anônimos
ou correção de código/testes sintéticos que se mostre necessária.

OFX será o cenário principal; leitura persistida do PDF será verificada em
cenário separado. São representações dos mesmos 163 movimentos, não 326 itens
independentes. Não importar ambos como se fossem fatos bancários distintos na
mesma conta, nem presumir deduplicação entre formatos sem identidade comum.
Conferir reenvio idêntico/renomeado, sobreposição OFX, escopo de conta/empresa,
retomada, revisão manual preservada, relatório e permissões. A prova sequencial
local não substitui as provas de concorrência PostgreSQL existentes.

Revisão técnica pode salvar os fatos originais, exercitar revisão obsoleta e
ignorar/restaurar somente na cópia isolada, com motivo explícito e trilha.
Não inventar plano de contas, classificação aprovada, Razão, título ou baixa.
Manter gate de exportação contábil desligado e evidenciar pendências reais no
relatório. Sem deploy, transmissão financeira, importação ERP ou aceite CONTAD.

Falha reproduzida no percurso D-314: ignorar manualmente por HTTP deixa
`edited_by` preenchido, mas pode manter `classification_source=none/rule`.
A reaplicação considerava esse movimento elegível e removia o ignorar. Tratar
qualquer movimento com editor humano registrado como protegido na aplicação
e reaplicação, inclusive na revalidação depois da trava. Preservar também o
retorno humano à revisão; não reescrever retrospectivamente a classificação
dos dados. Cobrir estados históricos sem marcador manual e a corrida PostgreSQL
com decisão surgida após a seleção inicial. Não alterar telas ou regras contábeis.

Outro resultado D-314: o aviso de movimentos protegidos na reaplicação é
registrado em `errors`, embora a execução preserve corretamente as escolhas.
O relatório tratava esse aviso como erro de extração e bloqueava o download.
Permitir conferência somente quando a única ocorrência for o aviso conhecido
`protected_movements` da etapa `rules_reapplied`, com contagem consistente;
conservar aviso no relatório. Erro real, mistura, contagem inconsistente,
estado falho/cancelado, arquivo alterado e processamento incompleto continuam
recusados. Cobrir as fronteiras em dados sintéticos antes de repetir o piloto.

Publicação corretiva D-314 segue a autorização de Git D-313 para o código
PC-19 e seus registros: enviar apenas os dois módulos corrigidos, regressões
sintéticas e documentação anônima após a validação local. Preservar o material
real e a evidência em `.tmp`; nenhum deploy ou dado financeiro acompanha o push.

Execução Git D-314: correções/testes/registros publicados por push normal no
commit `700b496fc6b3ae0e521a11ca21ed6b65efbe7246`, 15 arquivos, SHA remoto
conferido. CI 42079806454 iniciado; validação local V-316 concluída, resultado
remoto separado. Nenhum arquivo privado ou imagem de cliente incluído.


## D-315 — Continuidade independente e retorno da revisão (05/11/2026)

Origem: após perguntar sobre AnyDesk, o responsável solicitou prosseguir nos
pontos que não exigem sua interferência. Manter PC-19/etapas 03/09/12 e avançar
em código, verificação local, CI e candidata revisável. A sessão CONTAD ainda
não foi disponibilizada; não iniciar conexão, alterar ERP, instalar/parear,
publicar aplicação, enviar dados ou usar IA paga por essa solicitação.

Corrigir o limite de navegação observado em V-316: todas as respostas de ação
no detalhe do movimento preservam `return_to` usando `detail_redirect`, já
existente. O retorno continua validado pela tag `back_url` contra a rota da
Conciliação, com rejeição de host/caminho arbitrários. Manter empresa, arquivo,
busca, filtros e página da fila na URL ao salvar, ignorar/restaurar ou receber
recusa operacional. Não alterar regras, permissões, fatos contábeis, histórico,
apresentação ou schema. A ausência de origem conserva o retorno padrão.

Aplicar UI/UX Pro Max (navegação previsível/deep link), Web Design Guidelines e
referência de filtros de produto; Watermelon não está exposto nesta sessão.
Conferir a jornada em navegador/Playwright com dados exclusivamente sintéticos,
sem modificar a evidência real V-316. Acompanhar o CI da implementação 700b496
separadamente dos novos testes e preparar nova candidata quando a correção
estiver validada. Publicação de fonte/testes/registros anônimos na main segue
D-313; sem deploy, homologação ou aceite presumidos.

Execução Git D-315: correção/testes/registros enviados por push normal à main
no commit `ed01dd51293be441ef7011763799ae557608cd5f`, 12 arquivos revisados. SHA remoto
idêntico; 809 hashes de fonte do commit iguais ao ZIP da candidata. CI
42082634894 iniciado e ainda em execução na conferência final; não declarar
aprovado por sucesso do push. Registros de confirmação seguem separados.

A sessão RDP já existente foi consultada somente para conferir disponibilidade:
aviso 0x5 informa desconexão porque outra conexão assumiu o PC. Não reconectar
ou interromper essa conexão por inferência; nenhuma janela ERP ou novo relatório
foi acessado nesta observação. AnyDesk da CONTAD não foi disponibilizado.

## D-318 — A espécie da NFS-e importada pertence ao conjunto de dados do Domínio (15/10/2026)

Origem: investigação pedida pelo proprietário a partir de telas do cliente, para entender de onde vem
a espécie das notas de serviço importadas e por que ela não podia ser mudada pela CICA.

- A rota real de importação em uso é o **Importador por conjunto de dados**
  (`Utilitários > Importação > Importador > Importar`), com o conjunto
  `PORTAL NACIONAL TOMADOS - SEM ITENS - SEM ARGUMENTOS V4 (NFS-e Receita Tomados - SI)`, tipo XML.
  Não é a tela `Configuração de Importação > NFS-e Arquivo XML - Padrão Nacional`. O campo Espécie do
  quadro "Dados NFS-e" daquela tela não governa esta rota e não deve ser usado como explicação.
- A espécie é gravada pelo próprio conjunto, na coluna `codi_esp` da tabela `efentradas`
  (identificação "Grava Nota"), com `origem_coluna = F` e `valor_fixo = 1`. Valor fixo: não vem do
  XML, não vem de argumento e não vem de tela.
- O padrão nacional da NFS-e não possui campo de espécie. A CICA continua escrevendo **apenas**
  `infNFSe/valores/acum` no XML derivado (D-274) e **não** passa a escrever espécie, modelo ou série.
  Nenhum campo novo entra no contrato de exportação por causa desta investigação.
- O valor correto informado pelo responsável para a base atual é **39**. Esse número é **por cliente
  e por base**: não pode ser embutido como padrão em código, leiaute, documentação ou conjunto gerado
  pela CICA, nem presumido para outro escritório.
- Alterar a espécie é mudança no conjunto de dados, que é artefato do Domínio. O caminho suportado é
  chamado ao suporte, que cria e versiona esses conjuntos; a edição local do arquivo exportado é
  decisão do escritório, assumida por ele, e não vira procedimento da CICA. A CICA não gera, não
  versiona e não distribui conjunto de dados.
- Qualquer conjunto novo precisa continuar lendo `infNFSe/valores/acum`. Perder essa leitura quebra a
  chegada do acumulador classificado ao Domínio.

## D-319 — Carteira de origem backup: ativação manual e corte pelo backup novo (05/11/2026)

Origem: pedido explícito do proprietário nesta conversa, com a escolha de conflito respondida por
ele ("backup prevalece"). Escritórios cuja carteira vem de backup do Domínio (`DataSource` de tipo
`dominio_web_backup` com capacidade `companies`) não têm agente sincronizando sozinho, então o
cadastro fica parado entre uma importação e outra. Até aqui não existia nenhuma ação de ativar ou
desativar empresa na interface: `ClientCompany.active` só era escrito pela importação e pelo
`full_snapshot` do agente, que nunca roda com `True` nos produtores atuais.

Fica autorizado:

- Uma página própria de Configurações, listando código do Domínio, nome, CNPJ e situação de cada
  empresa da carteira, com ativar e desativar por empresa. Ela aparece somente para escritório de
  origem backup, sem conector Domínio ativo e sem vínculo de controle central — nos demais a origem
  continua mandando e a página não é oferecida.
- Mutação pela mesma fronteira das demais alterações de cadastro (`_can_manage_companies`): dono
  ou administrador do escritório, ou sessão de suporte autorizada a alterar e com a carteira
  inteira; nunca na demonstração, que é compartilhada. Cada empresa alterada gera evento de
  auditoria. Quem enxerga só parte da carteira não vê nem altera empresa fora dela.
- No encerramento de um backup novo sem erro de linha, as empresas daquela fonte que não vieram na
  fotografia passam a inativas. É desativação, não exclusão: histórico de NFS-e, DTE, guias e
  acumuladores continua acessível pela ficha, conforme D-207 e D-209.

Limites: o backup prevalece. A desativação manual vale até a próxima importação, que reescreve
`active` a partir de `stat_emp` — é a escolha do proprietário e precisa estar dita na tela, porque
uma empresa ainda marcada `A` no Domínio volta a ativa sozinha. O corte por ausência não roda em
lote com erro de linha nem em lote interrompido, para que uma importação parcial não esvazie a
carteira. Esta decisão não cria exclusão de empresa, não altera o caminho do agente
(`WHERE stat_emp = 'A'`, sem desativar ausências), não mexe no contrato `companies.v1` da
Rentabilidade, não autoriza custo, deploy, envio de mensagem ou acesso externo, e não declara
homologação de nada.

Complemento de execução (10/11/2026): a entrada passa do rodapé interno da página de Integrações
para o próprio menu Configurações da barra de navegação, logo abaixo de "Integrações". O
proprietário abriu esse menu procurando a função e não a encontrou, porque ela estava um nível
abaixo. A condição de exibição não muda; a verificação de origem de backup vira
`backup_managed_source` em `apps.hub.services`, para navegação e view compartilharem a mesma regra.
Como a navegação roda em toda página, a consulta mais seletiva vem primeiro: escritório sem fonte
de backup custa uma consulta e para ali.

Complemento de execução (10/11/2026, parte 2): as duas varreduras de recuperação no topo de
`dispatch_active_nfse_syncs` passam a exigir `company__active=True`. Elas gravavam em empresa
inativa o estado `retry` com a mensagem "A coleta foi retomada automaticamente após uma
interrupção" — descrição de um trabalho que o filtro de elegibilidade nunca deixaria acontecer.
A empresa que voltar a ativa é varrida normalmente na execução seguinte, então nada fica preso.

## D-320 — Executar implantação do conciliador CONTAD e prévia privada (06/11/2026)

Origem: plano discutido e aprovado pelo responsável nesta conversa, seguido de
“Sim, implemente o plano” e “Inicie o desenvolvimento”. Executar PC-19 nas
etapas 03/09/12, preservando alterações locais e os gates ainda abertos.
Sessão AnyDesk acompanhada: avisar o responsável antes de entrar; ele abrirá
a sessão. Recorte e autorização de leitura/envio CONTAD serão registrados em
Q-28 antes do pareamento; a autorização Fedrizzi não os substitui.

Escolhas explícitas: partir da candidata validada, manter o app existente no
Fly da Mewstack e preparar **somente o arquivo**, sem importação efetiva no
Domínio nesta entrega. A saída será uma prévia privada dentro do CICA,
identificada como não homologada. Manter Q-47 e
RECONCILIATION_DOMINIO_EXPORT_HOMOLOGATED=false; não registrar exportação,
importação ou escrituração por gerar uma prévia. Publicação da candidata
revisada faz parte do plano aprovado, com backup/retorno e verificações antes;
custos e IA real continuam sujeitos às regras específicas Q-08/Q-09.

Implementação da prévia: registro próprio imutável, separado de
AccountingExport, com fotografia de lançamentos/partidas, recorte, versão,
autor, arquivo e SHA-256. Habilitação por lista explícita de UUIDs de
escritórios, vazia por padrão; não adivinhar o tenant CONTAD nem habilitar
globalmente. Criação por POST/CSRF e papel operacional existente; consulta e
download limitados à carteira autorizada e arquivo íntegro. Não exportar
fonte de Razão, fato já conciliado/exportado, lançamento inválido ou obsoleto;
geração não muda estados/aprovações. Preservar fotografias e sinalizar
desatualização quando fatos/decisões mudarem; exigir nova geração para o
resultado atual. Os adaptadores do Domínio dependem de campos/chaves e
exemplos revisados Q-28/Q-46, sem SQL novo por inferência.

Acesso Fly reconferido: conta pedro@mewstack.com.br, app cica-contabil na
organização mewstack-629; web/worker ativos. Supera o impedimento de acesso
descrito no planejamento anterior, sem alegar deploy novo. Colisão de IDs
D-316/D-317 e V-318/V-319 entre documentos locais e main remota apresentada
ao responsável; preservar ambos os históricos enquanto aguarda escolha de
renumeração. D-320 fica reservado a esta autorização e não reutiliza os IDs.

Continuidade D-320 (06/11/2026): responsável confirmou que entrou no AnyDesk
da cliente e que o Domínio está aberto, autorizando prosseguir na sessão
acompanhada. Iniciar levantamento somente leitura da instalação e das fontes;
registrar recorte/autorização de envio antes de parear, sem importação ERP.
Para a colisão documental, escolheu **manter IDs locais e renumerar os
registros remotos**, preservando integralmente ambos os históricos. Reservar
D-318/D-319 e V-320/V-321 aos dois assuntos remotos; D-320 permanece nesta
implantação, cuja evidência própria será V-322. Atualizar referências remotas
por origem do trecho, sem substituir números globalmente nos registros locais.

Continuidade operacional D-320: a leitura nativa da janela AnyDesk expirou
repetidamente, inclusive após novo primeiro plano, nova instância solicitada
pelo responsável e reinício do controle. A imagem fornecida confirma Domínio
Escrita Fiscal aberto, não uma consulta executada pelo agente. O responsável
priorizou testar no PC da cliente nesta manhã e escolheu **executar os testes
com instruções**, em vez de AppleScript/System Events. Não executar esse
controle alternativo. Primeiro diagnóstico guiado somente leitura: arquitetura,
presença/estado do serviço, driver SQL Anywhere x64 e contagem de DSNs de
sistema x64; sem nomes, credenciais ou conteúdo financeiro no resultado.
Resultados humanos serão identificados como informados, sem alegar verificação
automatizada ou homologação por essa informação.

Diagnóstico guiado informado pelo responsável no PC CONTAD: Windows x64 e
PowerShell x64; CicaAgent ausente; drivers SQL Anywhere 16 e 17 x64 presentes;
zero DSNs de sistema x64, três DSNs de usuário x64 e um DSN de sistema x86.
Conferir o driver/configuração da conexão existente antes de criar o DSN de
sistema x64. Não copiar segredos do registro, testar senhas ou alterar o DSN
original. Credencial de integração somente leitura será preenchida diretamente
pelo responsável no PC; disponibilidade ainda não confirmada. Esses resultados
são relatos do operador, não teste ODBC ou instalação concluídos.

Complemento informado no PC CONTAD: o DSN de sistema x86 existente usa
**SQL Anywhere 17**. Usar a versão 17 x64 já instalada para preparar a conexão
do serviço, preservando o DSN original. A resposta não confirmou ainda a
disponibilidade da credencial somente leitura; não presumir esse acesso.

O responsável confirmou em seguida que **não possui a credencial de
integração somente leitura**. Teste ODBC e configuração dessa conexão aguardam
o técnico/administrador Domínio. Prosseguir com instalação e diagnóstico local
do MSI 1.0.3 conferido, mantendo o serviço sem configuração/pareamento/envio;
não tentar senha, extrair segredo de DSN existente ou usar usuário da aplicação
como substituto por inferência.

Transferência assistida: cópia do MSI criada em Downloads/CICA-Agent-1.0.3
no Mac após reconferir SHA-256. O operador transferiu a pasta inteira para
Downloads no Windows e informou Get-FileHash com o SHA-256 **idêntico** ao
pacote 1.0.3 de V-311. A conferência do operador comprova os bytes recebidos;
instalação e estado do serviço ainda aguardam resultado próprio.

Instalação guiada no PC CONTAD: após conferir o hash, o responsável executou
o MSI e informou `Get-Service CicaAgent` com **Running / Automatic**. Registrar
como execução informada pelo operador; conferir versão/estado seguro a seguir.
Não houve configuração ODBC, código de pareamento, salvamento, leitura ou envio
comprovados. Ausência da credencial somente leitura permanece no próximo passo.

Conferência guiada final da instalação: ProductVersion informado
`1.0.3+1bf854958cecae319abc050241f7b83753903265`, correspondente à candidata
Windows validada. A pasta protegida negou leitura no PowerShell sem elevação;
não alterar ACL. No PowerShell administrativo, o operador informou
`state=awaiting_configuration`. Serviço instalado e em espera; não é conexão
ODBC, pareamento, sincronização ou homologação do conciliador.

Preflight hospedado somente leitura: ambos os aliases de produção respondem
no Neon, com hub.0075/intelligence.0030 aplicadas; exportação Domínio false,
mTLS false e prévia ainda sem lista habilitada. Busca de nome CONTAD não
encontrou escritório; não criar ou atribuir outro escritório por inferência.
A API de storage não informou versionamento habilitado e o ambiente não tem
credencial da API Neon. Isso não prova ausência de backup externo, mas não
confirma recuperação de banco/objetos para o deploy. Preparar candidata com
hub.0076/0077/0078 e intelligence.0031 preservadas; não publicar sem cumprir
o gate de backup/retorno definido acima.

O responsável não sabe se há recuperação configurada nem qual o cadastro
CONTAD existente; considera que talvez seja necessário criar. Consultar
metadados dos escritórios antes de propor novo cadastro. A resposta não
define identidade, acesso de usuário ou condição comercial/teste parceiro,
nem dispensa backup/retorno. Nenhum desses valores será inventado.

Inventário somente leitura encontrou Bianchi & Rizzotto e Cobalchini
Contabilidade como escritórios ativos não demo. O responsável confirmou
que CONTAD é **outro escritório e precisa de cadastro próprio**; não associar
seus dados a nenhum dos dois existentes. Identidade do acesso e ativação
continuam a exigir os dados reais; não atribuir condição de parceiro interno
ou valor comercial por inferência. Bancos de produção medidos em PostgreSQL
18.6, 589.570.048 e 8.175.616 bytes; storage Tigris. A regressão local PostgreSQL
17 não constitui prova de restauração do PostgreSQL 18/Neon/Tigris.

Identidade do novo escritório confirmada pelo responsável: CONTAD, com e-mail
de login fornecido nesta conversa e guardado em evidência privada, fora do Git.
Provisionar o cadastro próprio pelo estado **activation_pending**, com auditoria,
sem ativação comercial, contrato novo, módulo habilitado, associação a outro
escritório, convite enviado ou senha criada. Preparar o vínculo de acesso, sem
alegar que já pode entrar. A lista da prévia permanece vazia até a liberação
concreta; pareamento continua condicionado a recorte/autorização e backend.

Execução do cadastro próprio: CONTAD provisionado com auditoria no UUID
ae13d06f-6461-43a8-a9cc-3e0e0eafde50, slug contad, activation_pending,
zero membros; sem demo/parceiro interno, contrato, convite ou senha criados.
E-mail indicado não entrou nos arquivos versionados. Painel Neon aberto para
verificar recuperação, mas solicitou login; autenticação direta solicitada ao
responsável, sem credencial no chat. Não há acesso autenticado Neon confirmado
ainda. Regressão final local 1.715 testes/163 subtestes aprovada após correção
de auditoria; um skip opcional. V-322 conserva contexto e limites.

Publicação da fonte D-320: incluir a implementação/testes, sua continuidade
canônica e a renumeração dos registros remotos. As entregas documentais locais
anteriores D-316/V-318 (comparação) e D-317/V-319 (parada do legado), seus
apêndices e arquivo próprio permanecem preservados no workspace; não incluí-las
na publicação funcional por inferência. Manter o índice separado desse conteúdo
preexistente, sem reescrever ou descartar o arquivo de trabalho. Como produção
foi identificada em PostgreSQL 18.6, conferir adicionalmente migrações e testes
focados em PostgreSQL 18 descartável antes do eventual deploy, sem dados reais.

Conferência final da candidata: 42 testes focados/migrações aprovados também
em PostgreSQL 18.6 sintético, mesma versão observada no Neon; 21,62 s. Não
executou restore de produção. Código da candidata final com 816 hashes iguais
ao ZIP/workspace, SHA-256 ced90f343ddbb08c82c7950cc7125a68d712e086708d9f317f06c203834a3eaa.

Fonte D-320 publicada por push normal à main em
f86ae4d7630bc707be2f407a1a9c12c5582110b9, SHA remoto idêntico e 816 hashes
da candidata iguais aos blobs do commit. CI 42231907397 em execução; agente
e build/manifesto Windows aprovados na observação, verify ainda pendente.
As entregas documentais locais anteriores continuam fora do commit, preservadas.

Acesso Neon resolvido durante a continuidade: o responsável autenticou pelo
painel. A organização pessoal estava vazia; seletor já disponibilizava
germano@mewstack.com.br e projeto CICA raspy-river-46466568, branch production
br-odd-tree-b6vhgfnv. Ambos os aliases hospedados conferidos no mesmo endpoint
do painel, LSN 0/BE42A1F8 em 06/11/2026 14:16:49 UTC. Backup & Restore informa
**janela de seis horas**, sem snapshots ou agenda. Essa janela existente não
define RPO/retencão de negócio nem prova restore. Não criou snapshot, branch,
chave API, agenda ou alteração de retenção; storage ainda requer recuperação
confirmada. Qualquer nova retenção/backup com custo exige aprovação específica.

Preparação de recuperação D-320: Tigris cica-contabil-media é privado, tem
53 objetos/2.901.052 bytes e snapshots desativados. Inventário/rotina de cópia
privada e pareamento com snapshot Neon preparados, quatro verificações
sintéticas, sem executar backup real. Proposta pontual de sete dias, snapshot
Neon/cópia Tigris e ensaio de restauração isolado, estimativa abaixo de
US$ 0,10 e teto US$ 1,00, detalhada no roteiro de release. **Custo ainda não
aprovado**; não criar snapshot/cópias/branch/expiração antes da resposta.

**Aprovação específica recebida em 06/11/2026:** responsável respondeu
“Sim, autorizo até US$ 1,00” para snapshot Neon, cópia privada Tigris, retenção
de sete dias e ensaio de restauração antes do deploy D-320. Executar somente
esse escopo pontual e respeitar o teto; não criar agenda recorrente ou alterar
retenção global por inferência. Preservar produção no ensaio, registrar IDs,
expiração, contagens/hashes e resultado antes de publicar a aplicação.

Snapshot manual criado no painel às 14:29:44 UTC, ainda com expiração never;
console não oferece edição desse campo. Ensaio Multi-step restore criou
br-soft-pond-b6b07dau, endpoint ep-broad-recipe-b6bd0c92 (0,25–1 CU), mantendo
production/br-odd-tree-b6vhgfnv e conexões originais. Tigris: 53 cópias verificadas,
2.901.052 bytes, prefixo privado 59523a7687024acabb6638ca8cc7f0b7 e expiração
de sete dias confirmada; manifesto preparado a1f5ec6feecd17559b637c72be1885b14b0a487ccfaeecdbe1cacf17901fb213.
Retenção do snapshot ainda precisa ajuste antes de alegar backup finalizado.

Responsável autorizou explicitamente credencial temporária **somente para o
projeto CICA**, para fixar expiração e concluir o ensaio, com revogação ao
terminar. Usar CLI oficial Neon com profile novo e chave project-scoped;
não criar chave de organização/conta nem imprimir segredo. Autorização direta
no navegador; configuração privada fora do Git, sem instalar MCP/skills ou
trocar configuração existente. Teto de US$ 1,00 permanece.

A implementação do CLI 8.23.3 foi inspecionada antes do login: --mint inicia
OAuth com escopos de conta antes de restringir a chave. Para respeitar a
autorização somente CICA, criar a chave project-scoped diretamente no painel
autenticado e importar no profile privado por stdin, sem iniciar OAuth amplo.
Não imprimir token nem mudar permissões/credenciais de outros projetos.

Gate pontual de backup/retorno cumprido antes do deploy: snapshot
snap-hidden-tree-b6xt5ssj, 648.298.496 bytes, expira em 13/11/2026 14:29:44 UTC.
Branch isolada br-soft-pond-b6b07dau restaurada e conferida a partir do Fly,
sem dump/dados financeiros no Mac nem troca de conexão da aplicação. Ambos os
aliases PostgreSQL 18.6: esquemas/migrações e contagens de todas as tabelas iguais
à produção na observação; hashes de sete tabelas críticas do default e quatro
do knowledge iguais. Cinquenta e três referências de arquivo cobertas; 53
objetos/2.901.052 bytes recuperados em temporário no Fly e hashes iguais;
temporário limpo. Manifesto Tigris final pareado com o snapshot, SHA-256
9cb388132280969bf4e43ef03cd8c60a82684f3a8782b1df613c5577d9453443;
inventário original permaneceu igual. Compute do ensaio suspenso/idle às
14:43 UTC, em menos de 30 minutos; branch também expira em 13/11 14:29:44 UTC.
Chave project-scoped criada diretamente no painel, usada por profile privado,
revogada ao terminar; HTTP 401 verificado e cópias locais do token removidas.
Retenção global de seis horas/agenda e produção preservadas. Isso cumpre o
backup pontual D-320, sem concluir recuperação recorrente/RPO ou D-73.

Publicar agora a candidata exata de f86ae4d/CI 42231907397 aprovado, usando
contexto extraído do ZIP com 816 hashes conferidos e build Docker local,
sem novo builder/recurso recorrente. Configuração vigente e candidata têm
as mesmas variáveis; acrescentar somente a prévia privada no UUID CONTAD
ae13d06f-6461-43a8-a9cc-3e0e0eafde50 e explicitar exportação Domínio false.
Esta lista não ativa contrato/módulo/usuário do escritório, ainda pendentes.
Preservar reserva parada 287e35db920e48, tamanho das máquinas e endpoints
Neon originais; aplicar migrações aditivas de ambos os aliases. Em falha,
retornar imagem da release 71 preservando migrações/arquivos/evidências;
não restaurar snapshot sobre produção por inferência.

Deploy D-320 concluído em 06/11/2026, release Fly **72**, criada às 14:49:20 UTC;
imagem registry.fly.io/cica-contabil:contad-f86ae4d-20261106, digest
sha256:3f5f91ec176db121531a1e26176a1054f8001088fb273eea88e99b11ede832eb.
Release command e canário passaram; web/worker originais ativos com a mesma
imagem/512 MB e reserva parada com a imagem anterior preservada. Os 645 arquivos
de fonte presentes no runtime foram conferidos em ambas as máquinas contra o
ZIP aprovado, hash agregado f00613a9dca60643a99f49efb16e8c784ecb78a18115c028141190ae88974f8d.
Ambos os aliases no endpoint Neon original com hub.0078/intelligence.0031;
health nos dois domínios 200, banco/cache ok, worker ready e check Fly passing.
Requisição de agente com identidade/assinatura inválidas recusada 401;
prévia e download anônimos redirecionaram ao login, sem arquivo exposto.
Lista da prévia contém só CONTAD, exportação permanece false, mTLS false.
CONTAD continua activation_pending/zero membros/zero prévias; não afirmar login,
pareamento, envio, leitura do Razão/títulos ou importação/homologação por esse deploy.

Publicar a continuidade operacional D-320 em commit só documental, preservando
fora do índice os registros locais preexistentes D-316/D-317 e V-318/V-319.
Código implantado continua f86ae4d/CI aprovado; não repetir toda a regressão por
atualização documental. Conferir diff/escopo/hashes e marcar o commit documental
com skip ci, sem alterar workflows ou dispensar checks de uma mudança funcional.

Continuidade D-320 (06/11/2026): responsável informou agora que possui a
credencial EXTERNO do Domínio da cliente. Supera a indisponibilidade antes
relatada; não pedir novamente criação de usuário nem solicitar senha no chat.
Retomar configuração guiada do novo DSN de Sistema x64/SQL Anywhere 17,
preservando o DSN x86 e demais conexões. Disponibilidade informada não prova
credencial válida, tipo Externo/permissões, conexão ou acesso LocalSystem.
Senha digitada somente no PC; nenhum salvamento/pareamento/envio antes do
recorte/autorização Q-28 e acesso/ativação. Primeiro passo: abrir administrador
ODBC x64 e a configuração do driver 17; não adivinhar servidor/banco/porta.

Continuidade guiada D-320: operador informou que abriu a tela de configuração
do SQL Anywhere 17. Preparar o novo DSN como CICA_CONTAD, sem sobrescrever
conexão preexistente. Antes de preencher servidor/banco/host ou testar, conferir
os parâmetros reais na conexão x86 já usada pelo Domínio, apenas pela interface
ODBC e fechando com Cancelar. Ler somente nomes técnicos necessários, sem
copiar/extrair credenciais ou enviar conexão completa. Abertura da tela não
comprova DSN salvo ou conexão válida; salvar configuração do agente e parear
ainda dependem do recorte/autorização e acesso/ativação registrados em Q-28.

Continuidade guiada D-320: operador confirmou Server name **srvContabil**
na conexão existente da cliente. Usar esse valor real no novo DSN CICA_CONTAD;
selecionar autenticação Database e conexão a banco já em execução, com usuário
EXTERNO e senha digitada localmente. Executar apenas Testar conexão e aguardar
resultado antes de gravar o DSN; não inventar host, porta ou nome do banco nem
alterar a conexão original. Este teste não pareia o agente nem envia dados ao CICA.

Continuidade D-320: operador informou **successful** no Test Connection do
novo DSN x64 CICA_CONTAD/SQL Anywhere 17, servidor srvContabil e credencial
EXTERNO preenchida localmente. Registrar sucesso informado do ODBC interativo;
não equivale a prova de permissões somente leitura, configurador, serviço
LocalSystem, pareamento ou sincronização. Prosseguir salvando somente o novo
DSN, retirando a senha antes de OK; no configurador usar credenciais explícitas,
desmarcando Usar autenticação já configurada no DSN. Não alterar o DSN original.
Teste do configurador fica restrito à consulta fixa local de diagnóstico, sem
salvar configuração do agente ou Conectar à CICA antes de recorte/ativação Q-28.

Continuidade D-320: imagem fornecida pelo operador mostra Domínio Local,
CICA_CONTAD no seletor de DSNs e SQL Anywhere 17; o seletor enumera apenas
DSNs de sistema x64. A imagem ainda mostrava autenticação pelo DSN marcada,
orientada troca para EXTERNO explícito. Operador agora informou clicar em
Testar sem perceber resultado. Não classificar como sucesso ou falha ODBC.
Código do configurador da versão instalada conferido (sem diff desse arquivo
entre 1bf8549 e HEAD): resultado/erro aparece no label abaixo dos botões, sem
modal, com Aguarde durante execução. Orientar rolagem ao fim/maximização e
leitura dessa mensagem antes de repetir teste, trocar parâmetros ou parear.

Continuidade D-320: operador informou **conexão confirmada** no configurador
instalado, depois da orientação de EXTERNO explícito. Registrar como sucesso
informado de conexão/consulta mínima local; não equivale ao serviço LocalSystem,
pareamento, transmissão ou homologação. Não repetir teste já aprovado sem motivo.
Próximo passo é preparar pareamento restrito: confirmar situação do CONTAD no
backend por consulta somente leitura e obter o recorte já exigido por Q-28
(empresa/código Domínio, conta e competência anterior completa; extratos/IDs
revisados antes de emitir manifesto). Endereço HTTPS do app já conhecido:
https://cicacontabil.com.br/. Não emitir código genérico sem recorte nem ativar
contrato/módulo/usuário por inferência; acesso/ativação e provas reais seguem abertos.

Recorte Q-28/D-320 informado pelo responsável: **URIA COMPONENTES E ACESSORIOS
PARA MODA LTDA**, competência **09/2026**; arquivos correspondentes já estão em
Downloads. Localizar e analisar somente esses arquivos para conferir conta e
código Domínio, preservando originais; nenhuma senha ou dado financeiro em logs
versionados. Identidade bancária/código/IDs ainda dependem das fontes e revisão;
não adivinhar ou emitir manifesto de carteira inteira. Essa consulta local não
equivale a sincronização/ativação ou importação no ERP. Usar evidências locais
anteriores se os hashes dos originais ainda coincidirem, evitando retrabalho.

Continuidade Q-28/D-320: diferença URIA/SURIA apresentada ao responsável, que
confirmou tratar-se de **SURIA COMPONENTES E ACESSORIOS PARA MODA LTDA**, como
consta no extrato. Competência 09/2026 mantida. Responsável não sabe o código
Domínio: orientar consulta somente leitura em Controle > Empresas, localizar
SURIA e informar Código, sem editar/gravar cadastro. Não reabrir identidade,
período ou pedir novamente arquivos bancários já disponíveis.
PDF/OFX Sicredi de Downloads têm os mesmos hashes do piloto V-316 e período
09/2026; a conta no OFX é um identificador longo terminado nos dígitos da conta
do PDF, mas essa relação ainda exige conferência. Aproveitar os 42 checks/163
eventos históricos sem
alegar nova execução. Conta completa e manifesto de preparação ficam privados
fora do Git; não usar FITIDs bancários como IDs internos do Domínio. O plano de
contas inspecionado pertence a outra empresa e foi excluído deste recorte,
sem presumir contas/DE-PARA compartilhados. Código Domínio, referência real da
conta e IDs revisados ainda faltam ao manifesto; nenhum código genérico emitido.
Preflight Fly somente leitura confirmou CONTAD activation_pending, zero membros,
empresas, contas financeiras, contratos, enrollments e agentes. Não houve
ativação, upload financeiro, cadastro de empresa/conta ou alteração de produção.

Continuidade Q-28/D-320: responsável informou **212** como código Domínio da
SURIA COMPONENTES E ACESSORIOS PARA MODA LTDA; competência 09/2026 mantida.
Registrar como identificação informada pelo operador, sem alegar consulta SQL
ou vínculo remoto já executado. Não pedir novamente esse código. Próxima
consulta guiada: na empresa 212, abrir Movimentos > Lançamentos de Extrato
Bancário e consultar Conta contábil do Banco para 09/2026, apenas identificando
a conta Sicredi existente. Não incluir/gravar/importar lançamentos. Referência
real da conta, relação com o extrato bancário e IDs internos revisados continuam
pendentes; não emitir código de pareamento genérico nem deduzir esses campos
do código da empresa ou dos FITIDs do OFX.

Continuidade guiada Q-28/D-320: primeira captura mostrava Escrita Fiscal;
operador em seguida abriu Lançamentos de Extrato Bancário, conforme nova
captura. Campo da conta vazio e competência 11/2026: grade vazia nesse estado
não comprova ausência de extrato em 09/2026. Prosseguir somente com consulta,
mantendo SURIA/212, mudando filtro para 09/2026 e usando F2 no campo da conta
para localizar as contas Sicredi existentes. Se houver mais de uma, revisar a
lista antes de escolher; não presumir vínculo nem cadastrar conta/lançamento.
Atalho de consulta conferido na documentação oficial Domínio, solução 6705.

Continuidade Q-28/D-320: nova captura do operador mostra BANCO SICREDI e
competência 09/2026 em Lançamentos de Extrato Bancário, com movimentos de origem
Importação e linhas visíveis marcadas como conciliadas. Registrar somente esse
trecho observado; não declarar toda a competência conciliada nem ausência de
pendências. Código da conta destacado na imagem não foi lido com segurança:
pedir transcrição apenas desse número antes de fixar a referência. Nome da
conta não prova relação com o identificador bancário dos arquivos nem fornece
IDs internos de extrato. Não gravar/reimportar/desconciliar para testar o agente;
nenhum pareamento genérico ou transmissão liberados por essa captura.

Continuidade Q-28/D-320: operador transcreveu **8** como código da conta
contábil BANCO SICREDI da consulta de SURIA/212, competência 09/2026. Registrar
como ledger_code do recorte; não pedir novamente nem usar esse código como
agência/conta bancária ou I_LANCAMENTO. A referência financeira/relação com os
arquivos e os IDs internos revisados seguem pendentes, assim como acesso/ativação.
Próxima consulta guiada do levantamento já autorizado: emitir localmente o
Razão somente da conta 8, de 01/09/2026 a 30/09/2026, sem consolidar outras
empresas, para obter a fonte contábil independente. Caminho e filtro conferidos
na documentação oficial Domínio (1817/3132). Emitir relatório não altera
lançamentos; não importar, regravar, desconciliar ou habilitar SQL novo. Não
declarar o Razão obtido antes do arquivo/resultado real nem parear sem manifesto.

Continuidade Q-28/D-320: responsável informou ter transferido o Razão solicitado
para Downloads do Mac. Localizar o PDF e conferir titular, conta 8 e período
01–30/09/2026 antes de utilizá-lo. Se corresponder ao recorte, preservar original,
registrar hash e conferir páginas, integridade dos saldos e cobertura local
contra as fontes bancárias já autorizadas. Evidência financeira e derivados
ficam privados/ignorados; não inferir partidas ausentes, conciliação, vínculo
de extrato, IDs internos ou ativação. Nenhuma autorização adicional de SQL,
escrita ERP, envio remoto, IA paga ou homologação decorre dessa transferência.

Resultado Q-28/D-320: Razão.pdf recebido em Downloads, quatro páginas da SURIA,
conta 8 — BANCO SICREDI, 01–30/09/2026, SHA-256
af1ca6b11f558765531bb8009538ce585bbe781629732b281d355427273889d9.
Inspeção visual das quatro páginas e extração numérica local conferiram 163
linhas, números de lançamento distintos, todos os saldos sucessivos e os totais
impressos. As 163 datas/valores assinados formam o mesmo multiconjunto das fontes
bancárias V-316, cujos hashes foram reconferidos. Duas chaves data/valor têm
repetição (quatro linhas); não transformar igualdade em alocação automática.
Relatório de uma conta não fornece todas as partidas; seis linhas não mostram
contrapartida nesse campo. Não preencher contas faltantes nem usar numeração
do Razão como ID de extrato. Não soma 326 eventos nem cumpre os 200 de D-73.

Conflito real Q-28 no mesmo recorte: saldos inicial/final do PDF bancário e
do Razão coincidem, mas divergem dos saldos visíveis na captura da janela de
extrato do Domínio. Valores e diagnóstico ficam privados, fora do Git. Confirmar
a empresa ativa dessa janela e origem da diferença antes de fechar recorte ou
parear; não corrigir saldos nem invalidar a escrituração por inferência.
Associação da conta bancária segue para confirmação humana, IDs revisados e
acesso/ativação continuam pendentes. Nenhum arquivo financeiro enviado, SQL
novo, configuração de serviço ou alteração ERP nesta conferência local.

Continuidade Q-28/D-320: responsável confirmou que a janela de Lançamentos de
Extrato Bancário também estava na **SURIA — 212**. Não repetir a pergunta de
empresa ativa. Informou **não saber confirmar** o vínculo da conta contábil 8
com a conta bancária dos arquivos; manter vínculo pendente, sem concluir que
seja outra conta. A diferença de saldos na mesma empresa permanece real e sem
causa comprovada. Prosseguir com pesquisa documental e consulta guiada somente
leitura dos parâmetros existentes, sem corrigir saldo, reimportar ou parear.
Não transformar essa resposta em autorização de SQL novo, envio ou ativação.

Preparação Q-28/D-320 após as respostas: documentação oficial (1878/238) descreve
saldo informado na rotina e escolha explícita da conta contábil na importação;
não explica a causa da diferença observada nem comprova a associação bancária.
Preparar, sem executar, diagnóstico pontual revisável no PowerShell x64:
metadados de somente duas tabelas já observadas na Fedrizzi e SELECT fixo do
cabeçalho por empresa 212/conta contábil 8/09-2026; no máximo 20 candidatos,
com contagem de itens por cada ID retornado, sempre no mesmo mês/empresa.
Não ler históricos, valores, outras empresas ou toda a carteira; senha EXTERNO
digitada apenas no PC, sem arquivo/registro/rede adicional. A consulta é proposta
para esta instalação CONTAD, ainda não validada nela; não presumir o schema.
Nenhum ID retornado será automaticamente homologado ou usado em pareamento.
D-309 veda SQL novo por inferência: obter autorização específica antes da
execução dessa sonda, preservando o bloqueio de escrita/pareamento e divergência.

**Autorização específica recebida em Q-28/D-320:** responsável respondeu
“Sim, autorizo essa consulta” para a sonda preparada de metadados, identificadores
de extrato e contagens, somente leitura no PC da cliente, limitada à empresa
212/conta contábil 8/setembro-2026, sem históricos/valores, alterações ERP ou
envio ao CICA. Prosseguir com a execução manual guiada desse roteiro; não
repetir autorização. Conferir nomes exatos dos objetos nos metadados antes
dos dois SELECTs fixos e parâmetros; saída contém apenas candidatos para revisão.
A aprovação não resolve vínculo bancário/diferença de saldos nem autoriza
consulta do Razão por SQL, ampliação de recorte, pareamento ou transmissão.

Continuidade operacional Q-28/D-320: operador recebeu arquivo não encontrado
no Get-FileHash de Downloads do Windows; a execução do roteiro não começou.
Isso não comprova ausência em outras pastas nem falha ODBC/schema. Original do
Mac reconferido com o mesmo SHA-256 aprovado. Orientar localização somente do
roteiro nas subpastas de Downloads do Windows, verificando o hash antes de
executá-lo; se não localizado, transferir o arquivo do Mac. Preservar autorização
e escopo existentes, sem pedir nova senha/autorização ou mudar o script.

Resultado informado Q-28/D-320: operador executou o roteiro autorizado e
retornou JSON com um cabeçalho candidato, empresa 212/conta contábil 8,
competência 01/09/2026 e 163 itens no período. Identificador do cabeçalho e
retorno integral guardados somente na preparação privada. Dados conferem com
o recorte proposto e contagem dos PDFs; não pedir novamente esse identificador
nem repetir a sonda sem motivo. O sucesso é informado pelo operador, não
observação automatizada ou prova de LocalSystem. Não houve senha recebida.
Revisão técnica do candidato é consistente, mas scope_reviewed permanece false:
contadora ainda precisa confirmar a correspondência bancária e esclarecer a
divergência de saldos. Não promover candidato a manifesto aprovado, configurar
serviço, parear, enviar dados ou ativar acesso/contrato por esse retorno.

Continuidade Q-28/D-320: responsável perguntou se pode verificar vínculo e
diferença no próprio Domínio. Pode levantar evidências por consulta da conta 8
existente em Arquivos > Contas Contábeis (solução oficial 43), sem editar/gravar.
Não prometer agência/conta nesse cadastro: a documentação confirma identificação
contábil, não vínculo bancário obrigatório. Se houver identificação bancária
explícita, confrontá-la; somente descrição BANCO SICREDI não fecha o vínculo.
A solução 1878 trata o saldo inicial como valor informado na rotina de extrato,
sem demonstrar nesta instalação sua origem ou espelhamento automático do Razão.
Não inventar tela de log/auditoria nem concluir causa pelo campo. Se o histórico
do preenchimento/importação não estiver disponível, origem ainda exige quem
operou ou responsável contábil. Prosseguir com consulta guiada do cadastro,
preservando revisão final, recorte/pareamento e proibição de ajuste/importação.

Continuidade Q-28/D-320: captura recebida do cadastro mostra código 8,
BANCO SICREDI, tipo Analítica e situação Ativa, com classificação contábil
compatível com o Razão. Não aparecem agência ou número da conta bancária na
tela enviada. Registrar limite dessa evidência, sem concluir que inexista
identificação em todo o sistema ou que a descrição genérica prove o vínculo.
Não pedir repetição dessa captura nem abrir abas fiscais sem finalidade para
esses pontos. Orientar saída sem gravar e conferência do arquivo original
usado na importação/quem a realizou para vínculo e origem do saldo; não
presumir a existência de um histórico de importação acessível nessa instalação.

Continuidade documental D-320: responsável pediu resumo simples do trabalho
CONTAD e prompt para outra sessão do Codex continuar. Entregar resumo local em
docs/contad-continuidade-2026-11-06.md e prompt privado em Downloads, com caminhos
das evidências e próximo passo real. Não abrir/criar outra sessão, executar
novas consultas ou publicar alteração por esse pedido. Separar o que foi
implantado, o que foi informado pelo operador e o que segue pendente. Identificador
de extrato, conta bancária, valores e login continuam fora do Git; incluir somente
no prompt/evidências privados o necessário à continuidade, sem senhas/tokens.
Preservar alterações locais anteriores, IDs canônicos e autorizações já dadas;
resumo não cria plano concorrente, aprovação de recorte ou conclusão de etapa.

Retomada D-320 (06/11/2026): responsável solicitou nesta conversa “sim,
continue o trabalho com base nesses dois arquivos”, referindo-se ao resumo e
ao prompt de continuidade. Prosseguir em PC-19/etapas 03/09/12 a partir das
evidências locais existentes, sem reinstalar ou repetir a sonda concluída.
Conferir integridade das fontes e o percurso de acesso já implementado enquanto
aguarda a informação de quem importou o extrato sobre arquivo e saldo inicial,
no mesmo Q-28. A retomada não aprova vínculo/recorte, condição de ativação,
convite, pareamento, envio de dados, SQL adicional, custo ou novo deploy.

Esclarecimento humano na retomada D-320/Q-28 (06/11/2026): responsável afirmou
“a empresa esta fechada e ela passou arquivos para teste. ponto final. utilize
isso como evidencia”. Tratar a declaração de empresa fechada e o fornecimento
dos PDF/OFX/Razão como evidência autorizada do corpus de teste local. Não exigir
origem do saldo da janela Domínio ou identificação de quem importou para
prosseguir nesses testes, nem repetir essa pergunta. A divergência observada
fica como limite da evidência anterior, sem causa presumida e sem bloquear
testes locais. Aproveitar resultados já verificados e avançar no confronto
independente com o Razão fornecido; não contar replay como novos eventos ou
inventar contrapartidas. Não interpretar “fechada” como baixa cadastral/legal,
aprovação de partidas ausentes, autorização de escrita/importação ERP,
pareamento/transmissão, ativação comercial, IA paga ou homologação integral.

Implementação local da retomada D-320: tornar repetível o confronto já feito
com os arquivos, por leitor do layout textual de Razão Domínio observado e
CLI privada de conferência OFX/PDF bancário/Razão. Ler identidade/período/conta,
colunas explícitas de débito/crédito/saldo, páginas e totais; rejeitar documento
incompleto/inconsistente. Preservar hash e localização das linhas e multiplicidade
de datas/valores; coincidência é candidato, com ambiguidades expostas e nenhuma
conciliação automática. É evidência do efeito da conta no Razão, sem fabricar
partidas completas ou cadastrar contas. Saída local restrita, sem banco de
aplicação, alteração de interface, rede, provedor, ERP ou habilitação de gates.

Resultado local da retomada D-320/V-323: leitor/CLI implementados e exercitados
com os arquivos fornecidos; 163 coincidências por data/valor, 159 candidatos
únicos, dois grupos ambíguos e saldos dos PDFs iguais. 139 testes aprovados,
cinco skips antigos de concorrência PostgreSQL; Ruff global/MyPy dos dois
módulos/Django aprovados. Execução real final sem conexões de rede/banco,
fontes preservadas e relatório 0600; nenhuma confirmação automática ou escrita
ERP. Não reabrir a origem do saldo da captura como condição do corpus local.

## D-321 — Publicar a retomada e concluir pendências CONTAD (06/11/2026)

Origem: responsável solicitou “faça o deploy e termine as pendencias” após a
entrega D-320/V-323. Publicar a versão revisada no app Fly existente e avançar
nas pendências PC-19/etapas 03/09/12, preservando arquivos/dados e alterações
locais anteriores. A autorização de publicação não precisa ser repetida.
Usar o corpus fornecido já aceito como evidência, sem reabrir a origem do saldo.
Conferir versão/CI/artefato, recuperação existente e pós-deploy; não ampliar
recursos/recorrência ou consumir IA paga por inferência. Manter saída privada
não homologada e exportação Domínio false. Não inventar títulos/contrapartidas,
condição comercial/papel ou aceite humano para marcar pendência concluída.
Levantar primeiro o estado atual e preparar ações concretas; solicitar somente
informação/autorização específica que realmente faltar, enquanto avança nas
frentes independentes. Não enviar convite/mensagem sem instrução explícita,
nem modificar o Domínio ou executar consulta SQL adicional não autorizada.

Escolha específica D-321 (06/11/2026): diante da proposta de somente
Conciliação, responsável já indicada como Proprietária e contrato existente de
R$ 200/mês sem iniciar cobrança automática, o responsável escolheu **“Ativar,
sem enviar convite”**. Ativar esse escopo no escritório próprio CONTAD; não
enviar convite/recuperação/mensagem, gerar cobrança ou definir senha por essa
ação. Reutilizar usuário existente quando a identidade confirmada já tiver
conta; verificar o fluxo seguro antes de criar conta sem acesso utilizável.
O responsável confirmou também que o PC CONTAD está disponível para passos
guiados do agente. Não retomar controle alternativo AnyDesk nem reinstalar.

Preparação do deploy D-321: expor a mesma conferência local por comando Django
administrativo incluído na imagem, sem novo endpoint/tela, importação ou envio
de arquivos da cliente por inferência. Reutilizar gravação privada/atômica no
módulo da aplicação para que a CLI não dependa de `scripts` ausente no runtime;
incluir a CLI no manifesto de fonte. Validar comando, CLI e a versão exata
antes de publicar. A saída permanece conferência, não partidas contábeis.

Conferência de acesso D-321: o login indicado ainda não possui conta no CICA.
Ativar escritório/contrato individual/módulo sem criar usuário com senha
improvisada ou conta inutilizável, e sem emitir convite; o vínculo Proprietária
fica aprovado para o fluxo seguro posterior. Contrato sem plano de catálogo,
mensalidade travada em R$ 200 e somente Conciliação, preserva a exclusão do
fechamento automático de faturas já implementada. Dois testes isolados aprovaram
acesso ao módulo, recusa de IA, nenhuma fatura/convite/credencial, reutilização
de usuário quando existente e repetição da ativação sem duplicar contrato.

Execução de ativação D-321: escritório CONTAD em **active**, somente
Conciliação habilitada e contrato individual ativo R$ 200/mês, preço travado,
sem plano de catálogo, Asaas, fatura, convite ou senha criados. Auditoria
persistida com referência D-321; responsável ainda sem conta/membro, conforme
escolha de não enviar convite. Não declarar login disponível por essa ativação.
Fonte 651368c publicada na main, candidata de 820 hashes iguais ao commit,
CI 42282953292 em execução. Imagem local linux/amd64 aprovada em teste sem
rede/banco, 647 arquivos de runtime iguais à candidata; deploy ainda pendente.

**Autorização específica recebida Q-28/D-321 (06/11/2026):** responsável escolheu
“Autorizar somente esse recorte” para o agente ler/enviar ao CONTAD os dados da
SURIA, Domínio 212, conta contábil 8 — Sicredi dos arquivos fornecidos,
setembro/2026, somente extrato 55 já identificado pela sonda. Essa aprovação
fecha o recorte operacional do piloto a partir das evidências existentes;
não exigir origem do saldo da captura. Registrar empresa/conta financeira com
identidade extraída dos arquivos aceitos e emitir manifesto `dominio-pilot-v1`
limitado a esses campos/ID; não habilitar carteira inteira ou SQL adicional.
Preparar código temporário de uso único para o operador no PC, sem convite,
senha no chat ou conteúdo financeiro versionado. Preservar fonte bancária e
Razão como fatos distintos; autorização de sincronizar extrato não é escrita
ERP, importação/geração de partidas ausentes, IA paga ou homologação integral.

Execução do recorte Q-28/D-321: empresa e conta financeira registradas no
CONTAD a partir dos arquivos aceitos, manifesto validado para 212/8/09-2026/
extrato 55 e código de uso único emitido por 60 minutos. Código guardado só
em arquivo privado para o operador; não incluído nos registros ou Git.
Três testes isolados de ativação/recorte aprovados; não emitido código genérico.
No primeiro snapshot remoto posterior, código ainda não utilizado e zero
agentes/linhas financeiras: a orientação ao PC não comprova pareamento.

Gate de deploy D-321 cumprido: CI 42282953292 concluído com sucesso para
651368c101bec5b8b0bb9a75b4fb1268029dd220, agente/pacote Windows, testes SQLite/
PostgreSQL e três imagens aprovados. Publicar a imagem já conferida
sha256:20f01b3888c8fa02395a876e6b4597fbf49db7a29a0919e288d3a9b78979717a,
usando configuração hospedada preservada, --ha=false e excluindo a reserva
287e35db920e48. Não ampliar recursos ou alterar banco/retencão/portas/gates;
em falha retornar à imagem release 72, preservando dados/migrações e a
ativação explicitamente autorizada. Conferir runtime, migrações, health e
proteção de acesso após a atualização, antes de afirmar deploy concluído.

Resultado de deploy D-321: release Fly **73** concluída, fonte 651368c,
web/worker com os 647 arquivos/hashes esperados, migrações/endpoint Neon
preservados e health 200/banco/cache ok. Duas máquinas originais/512 MB,
ambiente/serviços e reserva parada conferidos; nenhuma alteração recorrente.
Prévia/download anônimos 302, agente inválido 401, exportação false.

Correção operacional do pareamento D-321: captura do operador mostrou erro
“Não foi possível restringir a pasta de configuração”. Código foi consumido e
agente criado, mas sem heartbeat, conector ou linha financeira; fonte do
configurador confirma falha de icacls antes da gravação DPAPI. Orientar abertura
elevada do configurador, preservando MSI/DSN. Revogar somente essa credencial
órfã sem uso e emitir novo código temporário para o mesmo manifesto aprovado,
sem apagar histórico ou ampliar o recorte; guardar substituto no arquivo
privado já indicado, sem conteúdo de segredo nos registros. Não declarar
serviço configurado ou leitura real até a prova posterior no PC/backend.


Recuperação do pareamento D-321 executada: credencial órfã revogada, código
substituto emitido com manifesto idêntico e arquivo privado substituído 0600.
Operador informou “Recorte configurado” após abertura elevada; novo agente
com heartbeat e **163 movimentos** recebidos no backend. Primeiro estado
informado por PowerShell: Running/LocalSystem/ready, observado 20:13:55 UTC.
Orientado reinício somente do serviço para provar reabertura da configuração e
repetição sem duplicação; sem reiniciar PC/ERP ou alterar rede/credenciais.
Registrar o resultado efetivo antes de marcar essa prova concluída. Credencial
revogada fica no histórico, não reutilizada; código temporário consumido não
representa login pessoal ou convite.

Higiene do DSN dedicado D-321: operador retornou true para presença de campo
PWD/Password/Senha no CICA_CONTAD x64. Isso prova nome de campo, não valor
preenchido. Como a captura/serviço comprovaram credencial EXTERNO explícita na
configuração protegida e autenticação herdada do DSN desmarcada, orientar
remoção somente desses campos do novo CICA_CONTAD x64, sem ler/exportar valores,
alterar usuário/servidor/driver ou tocar o DSN original x86. Reiniciar somente
CicaAgent e conferir ausência dos campos, estado e nova sincronização; não
marcar ausência comprovada antes do resultado. Essa correção segue o requisito
já aberto da etapa 03, sem extração, troca ou revogação da senha do ERP.


Conclusão da prova guiada D-321: após reinício, operador informou
Running/Auto/LocalSystem/ready (20:15:14 UTC). Após remoção só dos campos de
senha no CICA_CONTAD x64 e outro reinício, informou CampoDeSenhaNoDsn=false,
Running/ready (20:17:39 UTC). Configuração protegida reabriu e ciclo concluiu;
nenhuma leitura de segredo do registro ou alteração do DSN original.
Conferência backend anterior: 163 itens/espelho, zero duplicações/fora de recorte,
conector healthy. Multiconjunto data/módulo do valor igual ao corpus aceito;
no recorte observado, C corresponde às 108 saídas e D às 55 entradas,
reproduzindo também as datas/valores assinados dos arquivos. Preservar sinais
originais e direção do Domínio, sem aplicar essa observação como regra geral
para partidas contábeis. 151 vínculos de extrato preexistentes não são prova
de Razão independente ou aceite do conciliador.

Finalização documental D-321: atualizar plano/checklists, V-324, execução e
continuidade com resultados efetivos; publicar somente esses registros de
operação na main com [skip ci], mantendo o código implantado 651368c e as
alterações locais anteriores fora do índice. Não fazer novo deploy por textos,
criar usuário/convite/fatura ou encerrar gates de fontes/títulos/DE-PARA/ERP,
D-73, recuperação recorrente, treinamento e aceite por essa documentação.

**Autorização posterior de acesso pessoal D-321 (06/11/2026):** após perguntar
pela conta da Grazi, o responsável solicitou configurá-la com o e-mail já
fornecido e uma senha simples. Essa instrução autoriza agora criar usuário
ativo e senha inicial, validada pela política vigente, e vinculá-lo como
Proprietária somente à CONTAD, conforme papel já aprovado. Usar nome Grazi e
identidade do arquivo privado existente, sem repetir pergunta de e-mail.
Não atribuir staff/superusuário/acesso de plataforma, criar outro escritório,
enviar convite/e-mail ou mudar contrato/módulos/cobrança/agente. Gerar senha
inicial com caracteres fáceis de digitar e aleatoriedade, sem enfraquecer os
validadores; entregar e-mail/senha em arquivo local 0600, sem Git/logs ou senha
literal em argumentos de processo. Se surgir conta existente inesperada,
preservar credencial/vínculos e revisar antes de sobrescrever. Testar o roteiro
isolado e conferir login HTTPS real, escritório/empresa e permissão de importar,
sem anexar dados ou aprovar conciliações na sessão de verificação. Essa entrega
não exige mudança de código/interface, deploy ou envio de mensagem à Grazi.

Execução de acesso D-321: primeiro roteiro passou em quatro testes isolados,
mas o processo administrativo no web foi encerrado por falta de memória ao
tratar Argon2. Leitura posterior confirmou zero conta/vínculo/auditoria parcial;
site/health/agente continuaram respondendo. Preparar/validar a senha e o hash
Argon2 no Mac, sem carregar essa operação extra no web; transmitir somente hash
à transação na máquina worker existente, preservando algoritmo/parâmetros,
recursos e política. Revalidar roteiro com Argon2 real antes da nova execução;
conferir a senha pelo login HTTPS normal, sem hash ou segredo no registro Git.

Resultado do acesso D-321: roteiro final com Argon2 real aprovado em quatro
testes isolados. Usuário Grazi criado ativo, senha inicial validada e hash
Argon2, vínculo único Proprietária da CONTAD, sem staff/superusuário/grupo ou
permissão de plataforma. Contrato/módulos/agente/dados mantidos. Login HTTPS
real aprovado, sessão entrou diretamente na CONTAD, Conciliação 200 com SURIA,
origem extrato bancário e Nova importação/campo de arquivo disponíveis. Nenhum
arquivo enviado/decisão contábil tomada; sessão de verificação encerrada e
retorno anônimo ao login conferido. Credencial entregue só em arquivo privado
0600; convite/e-mail/fatura continuam zero. A pendência de criação do acesso
pessoal está concluída, substituindo o estado anterior sem usuário. Atualizar
continuidade/checklists/validações e publicar só documentação com [skip ci],
preservando os trabalhos locais anteriores; não há código/deploy novo.

## D-323 — Executar a finalização CONTAD para toda a carteira (06/11/2026)

Origem: pedido humano `/goal Implemente o desenvolvimento final do projeto
CONTAD com base no prompt anexado`. O anexo é especificação da entrega, lido
como tal; não substitui autorizações humanas para custo, egressão ou escrita
ERP. Executar PC-19/etapas 03/09/12, incluindo implementação, testes e publicação
no ambiente existente, preservando alterações locais anteriores. D-322 deixa
de ser somente um objetivo futuro nesta execução; o piloto existente continua
intacto até evolução compatível e validada do agente/servidor.

**Q-28 respondido nesta sessão:** histórico financeiro inicial de **setembro de
2026 em diante**, cadastros/contas integrais. Operador **disponível mais tarde**
para consulta guiada e atualização do Windows. Não escolher histórico anterior,
repetir credenciais/DSN ou inferir acesso remoto alternativo. Preparar consulta
limitada de metadados das fontes pertinentes e inventário agregado sem valores
financeiros; obter o resultado real antes de habilitar SQL financeiro novo.

Sequência única: (1) inventário de metadados e protocolo de carteira isolado por
escritório, compatível com piloto, (2) cadastros/contas/referências e cobertura
paginada auditada, (3) fontes independentes de Razão/títulos após confronto
semântico real, (4) testes/CI/publicação/upgrade, (5) provas operacionais,
recuperação, treinamento e aceite D-73. Frentes independentes podem avançar
enquanto o operador não estiver disponível. Semântica de situação desconhecida
não ativa/desativa cadastro por inferência; páginas incompletas não removem
empresas. Paginação exige confirmação transacional e retomada explícita;
replay não conta como nova amostra real. Q-46/Q-47 e Q-08/Q-09 permanecem com os
mesmos IDs e gates. Nenhum requisito é concluído por esta decisão.

Continuidade técnica D-323: regressão PostgreSQL em tmpfs concluída com
1.788 testes/163 subtestes aprovados e um skip de navegador opcional. Docker
local conserva apenas 150 MiB livres; não apagar imagens, volumes ou caches de
outros projetos nem ampliar recursos globais para publicar. Como Dockerfile,
dependências/lock e assets permanecem idênticos à fonte implantada 651368c,
preparar a candidata sobre a imagem imutável da release 73, acrescentando somente
os arquivos Python alterados/aditivos do commit e conservando usuário/configuração/
camadas anteriores. Conferir o conjunto completo de hashes runtime e a cadeia
de camadas/configuração antes do deploy, além do CI que constrói o Dockerfile
completo. Essa escolha é empacotamento desta entrega, não mudança de arquitetura
ou dependências. Não há deploy até os gates da versão exata passarem. Retorno
permanece a imagem original da release 73, com migrações aditivas preservadas.

Gate de publicação D-323: CI 42294764025 aprovado para e9311eb, testes/agente,
MSI 1.0.4 e três imagens Docker aprovados. Candidata: 825 blobs iguais ao commit,
ZIP edb6538c07e21dd3dee332ae0305b448b966dd9295950b8cbc50b48a0fc7afef.
Imagem candidata imutável sha256:080f24c0b055a0f4d8e8271a6cdd7112b035309bc5824feeddc4b4157920951e,
651 hashes runtime conferidos offline com rede/banco bloqueados, configuração
runtime e camadas da release 73 preservadas. Config Fly atual igual à da 73;
backup original/53 objetos/retencão de sete dias conferidos por metadados.
Publicar no app existente com --ha=false, --update-only e reserva 287e35db920e48
excluída, sem ampliar memória ou alterar bancos/retencão/manifesto do agente.
Aplicar migrações aditivas; retorno na imagem original 73, sem apagar esquema
ou dados. Conferir runtime dos dois processos, migrações, saúde, acesso e
fingerprints do recorte antes de declarar publicação concluída. Publicar backend
não habilita carteira nova, contas, Razão/títulos, IA ou exportação ERP.

Resultado D-323/V-327: backend release 74/fonte e9311eb/CI 42294764025 aprovado,
651 hashes e migrações conferidos nos dois processos/aliases, recursos originais
e reserva preservados, doze fingerprints CONTAD iguais antes/depois, login
Grazi conferido sem upload/decisão. Windows descartável aprovou MSI 1.0.4/52
testes/26 checks; pacote preparado, sem upgrade no PC. Operador respondeu que
continua indisponível. Inventário, novas fontes financeiras e coleta da carteira
não executados. Último heartbeat real anterior ao deploy; não inferir causa ou
prova de sincronização nova. Guia de treinamento preparado, sem execução/aceite.
Manter PC-19 e gates abertos; próximo insumo Q-28 é o resultado real do inventário.

Continuidade independente D-323 (07/11/2026): revisão da carga encontrou uma
lacuna de retomada na recepção já publicada: diferença de cobertura no fim da
leitura devolve 409, mas conserva o scan aberto; se a contagem voltar ao valor
original, a próxima tentativa pode insistir no mesmo cursor inválido. Corrigir
o servidor para abandonar atomicamente somente a leitura aberta inconsistente,
preservar páginas/cadastros anteriores e iniciar outra leitura na próxima
abertura, mesmo com contagem igual. Conservar recibos de cargas concluídas e
não abandonar por requisição atrasada ou cursor alheio. Persistir código/horário
de erro sem nomes, documentos ou texto de origem e disponibilizar diagnóstico
administrativo somente leitura por escritório/agente. Compatível com MSI 1.0.4;
sem alteração de UI, SQL ERP ou manifesto real. Exercitar falha/repetição e
concorrência PostgreSQL, atualizar registros e publicar a correção depois do
CI da versão exata. Inventário e demais gates reais continuam pendentes.

Empacotamento da correção D-323/V-328 (07/11): candidata sobre a imagem
imutável da release 74, acrescentando somente os arquivos Python alterados/
aditivos de c8b0c50. Dockerfile, dependências/lock, assets, agente e manifesto
real continuam iguais; conferir camadas/configuração e todos os hashes runtime
antes do deploy. Backup original/53 objetos/retencão reconferidos após timeout;
processo anterior já ausente, sem leitura duplicada presumida como prova.
Retorno de aplicação na imagem original 74, mantendo intelligence.0034 aditiva.
Sem novo recurso, retenção, chave, cópia ou restore. Gates da versão exata e
verificação pós-deploy continuam obrigatórios; nada disso habilita fonte ERP.

Gate de publicação da correção D-323/V-328: CI 42355490505 aprovado para
c8b0c50; PostgreSQL local 1.801/163 com um skip e CI 1.800/163 com dois skips.
828 blobs da candidata iguais ao commit; imagem imutável
sha256:61e035af2a18ff57b122cd1b1f5b13c7b5dee79f70a7bd8b87d16f581ed5af80,
653 hashes runtime/offline iguais, base/configuração 74 preservadas. Migração
aditiva intelligence.0034; comando somente leitura presente na imagem.
Configuração live difere do arquivo anterior somente em deploy.strategy,
canary → rolling, resultante do deploy rolling da 74 já registrado; ambiente,
serviços e recursos iguais. Release corrente 74 conferida. Publicar no mesmo
app com --ha=false/--update-only, reserva excluída, sem mudar manifesto, agente,
memória, bancos ou retenção. Retorno na imagem 74 conservando a migração aditiva.
Conferir ambos os processos/aliases, integridade e acesso depois da publicação.

Resultado da correção D-323/V-328: release 75/fonte c8b0c50/CI 42355490505
aprovado, 653 hashes e migrações conferidos em web/worker/dois aliases,
diagnóstico somente leitura executado, doze fingerprints CONTAD e acesso Grazi
preservados, recursos originais mantidos. Falha transitória do túnel SSH contornada
pela API autenticada Fly Machines exec com credenciais existentes, sem mudar
acesso ou infraestrutura. Comando/deploy não criou scan ou fonte nova. Último
relato de operador indisponível e inventário não recebido; manter Q-28 e demais
gates abertos, sem afirmar conclusão contratual ou recuperação real da carteira.

## D-324 — Novo agente oficial CONTAD no Windows Server (09/11/2026)

Origem humana: adaptar o plano anexado para instalar novamente o agente em
outro computador, agora Windows Server, torná-lo o agente oficial, melhorar o
plano e começar o desenvolvimento. O responsável informou que o acesso já foi
disponibilizado por **AnyDesk**. Essa decisão substitui o destino PC antigo das
instruções D-321/D-323, sem reabrir a intenção de carteira completa nem o início
financeiro em 01/09/2026. Versão/arquitetura/ODBC e identidade da nova máquina
ainda precisam ser observados; configuração válida no PC antigo não os comprova.

O anexo é base de especificação, não autorização independente para executar seus
imperativos de deploy, custos, egressão ou importação ERP. Nesta rodada iniciar
implementação local e preparar instalação/corte com evidência. Preservar runtime,
dados, decisões humanas, contrato, credenciais pessoais e trabalhos locais.
Usar PC-19 e etapas 03/09/12; atualizar o prompt canônico existente, sem criar
plano concorrente. D-323/V-328 é a última evidência publicada: release 75,
MSI 1.0.4 preparado, PC antigo 1.0.3/piloto, inventário real ainda não recebido.

Escolha técnica antes do comportamento dependente: substituição em **duas
fases**. Código temporário próprio referencia explicitamente o agente anterior
do mesmo escritório e herda exatamente seu manifesto validado. Novo equipamento
recebe novo UUID/segredo HMAC, sem copiar DPAPI, configuração ou senha do PC.
Pareamento cria candidato pendente; permite apenas heartbeat/configuração e
impede coleta até ativação. Cliente deve declarar suporte a esse protocolo.
Depois de comprovar instalação/LocalSystem/ACL/DPAPI/ODBC/reinício no Server,
ativação administrativa exige os dois IDs, revisão idêntica e heartbeat recente
(cinco minutos, limite técnico desta operação). Em uma transação, torna o novo
agente oficial e revoga apenas o anterior, com auditoria. Um único oficial por
escritório; solicitações concorrentes de ingestão são serializadas com o corte.
Não promover automaticamente pelo mero consumo do código ou heartbeat.

Falha antes do corte mantém o anterior ativo; candidato pode ser revogado.
Falha posterior não reativa credencial revogada: retorno exige outra
substituição explícita. Scans e dados anteriores permanecem como histórico;
o novo agente recomeça sua leitura paginada, com identidades idempotentes no
escritório. Troca de máquina não amplia fontes/manifesto: carteira completa
segue após inventário real/situações e contratos Q-28/Q-46, em passo separado.
Q-47, IA Q-08/Q-09, custos, D-73, recuperação, treinamento e aceite permanecem.

Inspeção desta sessão: AnyDesk consta aberto no Mac, mas a ferramenta nativa
retornou timeout (-10005) ao obter a janela por nome e bundle ID; não foi
possível observar/controlar o Server. Isso é limite da ferramenta, não prova de
indisponibilidade do acesso humano. Nenhuma ação remota foi executada.

Revisão de compatibilidade D-324: a [política oficial Microsoft](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core),
consultada em 09/11/2026, informa fim do suporte .NET 8 em **10/11/2026** e
.NET 10 LTS em 14/11/2028. D-289 fixa .NET 8, portanto não trocar o alvo por
inferência nesta implementação. Recomendada revisão explícita de D-289 para
preparar .NET 10 antes da operação oficial duradoura, sujeita à versão do Server
real e às provas de pacote/ODBC/DPAPI. Consulta encaminhada ao responsável;
desenvolvimento independente do corte segue na base atual até a resposta.

Resposta humana sobre a revisão D-289/D-324: **“Verifique se o windows server
(provavelmente antigo) suporta isso”**. Verificar o sistema real antes de
alterar o alvo; isso não é aprovação incondicional de .NET 10. Nova tentativa
de observar AnyDesk por caminho completo também retornou timeout -10005.
Solicitado somente o texto do `winver`, sem senha ou mudança no servidor.
A [matriz oficial .NET 10](https://github.com/dotnet/core/blob/main/release-notes/10.0/supported-os.md)
consultada lista Windows Server 2016/2019/2022/2025 x64 e 2012/2012 R2 sob ESU.
Essas condições documentais não comprovam edição, patches, ESU, driver ou
instalação reais da CONTAD; mantida a base .NET 8 enquanto a versão é desconhecida.

Resultado local D-324/V-329: plano/prompt adaptados, candidato/coleta bloqueada e
corte oficial atômico implementados; PostgreSQL 1.837 testes/163 subtestes,
um skip, SQLite focado 30/seis skips concorrentes e .NET 59/um skip Windows.
Três builds Release sem erros/avisos; Ruff/MyPy/Django/migrações aprovados.
Dez arquivos com alterações anteriores conferidos como preservados. Nenhuma
mudança do alvo .NET 8, CI remoto, MSI 1.0.5, publicação ou instalação/corte reais.
Texto do winver ainda aguardado para verificar suporte do Server. Próxima ação
externa: observar a edição/versão antes da decisão de runtime e preparar a
publicação/pacote exatos; demais gates do projeto permanecem abertos.

Continuidade D-324 — roteiro ao operador (10/11/2026): responsável pediu passo
a passo para instalação e testes dentro do Windows Server. Entrega documental
do procedimento existente, com preparação executável agora e instalação/
pareamento condicionados à versão real compatível, MSI 1.0.5 validado e backend
de substituição publicado. Não tratar o MSI 1.0.4 disponível como portador de
staged-v1 nem supor publicação desde V-329. Não há novo deploy, acesso remoto
ou decisão de runtime nesta orientação. Testar conexão no configurador comprova
ODBC sob o operador; awaiting_activation comprova comunicação/configuração
do serviço, mas o candidato não executa leitura ERP. Não declarar ODBC sob
LocalSystem, ingestão ou carteira completa por esses dois resultados isolados.
O aceite da troca continua exigindo as verificações operacionais e do backend.

Evidência humana Q-28/D-324 (10/11/2026): captura de winver fornecida pelo
responsável identifica **Windows Server 2022 Standard, versão 21H2, compilação
20348.5761**. A identificação não está mais pendente; não repetir pedido de
ano/edição/build. A matriz oficial Microsoft .NET 10 consultada inclui Server
2022 x64: a versão do sistema é compatível em nível de plataforma. A imagem
não comprova arquitetura do processo PowerShell, privilégios, DSN/driver,
conexão LocalSystem, pacote ou funcionamento do agente. Não equivale a execução
remota ou aprovação de mudança do alvo fixado em D-289; próxima verificação
guiada é PowerShell x64 e presença de instalação/configuração CICA no Server.

Continuidade visual Q-28/D-324 (10/11/2026): segunda captura mostra janela
PowerShell identificada como Administrador, Is64BitProcess=True, consulta de
serviço sem listagem e Test-Path da configuração retornando False. ODBC 64 bits,
aba DSN de Sistema, lista Contabil/32 bits/SQL Anywhere 17 (selecionado),
Contabil/64 bits/SQL Anywhere 16, e-Robo/64 bits/SQL Anywhere 16 e
e-Robo 17/64 bits/SQL Anywhere 17. Não inferir que os DSNs apontam ao mesmo
banco ou escolher driver 17 apenas pela versão. Próximo passo guiado: selecionar
Contabil de 64 bits e inspecionar somente identificação do servidor/banco,
sem salvar/alterar o DSN original e sem exibir/extrair senha. CICA_CONTAD não
aparece na lista observada. Isso não é teste ODBC ou instalação concluída.

Continuidade Q-28/D-324 (10/11/2026): captura da configuração inspecionada mostra
Authentication=Database, User ID/Password vazios, Action=Connect to a running
database on another computer, Host/Port vazios, Server name=SrvContabil e
Database name=Contabil. Os nomes/valores estão recebidos; não repetir a pergunta
ou inferir IP/porta/localhost. Orientação seguinte prepara novo DSN de sistema
CICA_CONTAD em x64/SQL Anywhere 16 com esses parâmetros observados, sem alterar
Contabil original e sem salvar usuário/senha no DSN. Isso é configuração inicial,
não clone de Network/Advanced (ainda não inspecionados) nem conexão aprovada;
teste autenticado explícito somente no Windows continua pendente. Não selecionar
SQL Anywhere 17 por existência de outra conexão e não instalar o agente por
essa evidência. Dados do recorte e gates anteriores preservados.

Falha guiada Q-28/D-324 (10/11/2026): captura do teste mostra “Login mode
'Integrated' not permitted by login_mode setting”. É recusa de modo de login,
não prova de senha errada ou incompatibilidade de driver. Não mudar login_mode
do banco nem trocar 16/17 por essa mensagem. Próximo ajuste somente no DSN
dedicado: conferir Authentication=Database e fornecer EXTERNO/senha localmente
apenas para Test Connection. SAP documenta que esse botão exige usuário/senha
na aba Login. Os campos vazios eram para a configuração salva; depois do teste,
limpar User ID/Password antes de salvar, sem captura/chat de credenciais.
Estado atual da aba Login/DSN usado no teste não está visível na captura do
erro: não inferir parâmetro salvo, criação concluída ou resultado do reteste.

Resultado informado Q-28/D-324 (10/11/2026): após orientação de conferir
Authentication=Database e EXTERNO/senha apenas no teste local, responsável
respondeu **“sucesso”**. Registrar teste ODBC interativo bem-sucedido informado
pelo operador; a falha de login integrado não é mais o resultado atual.
Não repetir o teste sem motivo nem inferir parâmetros persistidos, ausência
de senha no DSN, execução LocalSystem ou instalação do agente. Próximo passo
local é limpar User ID/Password e salvar somente CICA_CONTAD, mantendo
Authentication=Database e dados de conexão. Não alterar o DSN original.
Pacote 1.0.5/backend de substituição e demais gates permanecem pendentes.

Confirmação humana Q-28/D-324 (10/11/2026): após instrução de limpar User ID/
Password e salvar CICA_CONTAD mantendo Database, responsável respondeu “foi”.
Registrar limpeza/salvamento informados; não repetir essa tarefa ou exigir
nova senha. Resultado não é leitura do registro, prova LocalSystem ou instalação.
Próxima dependência é o pacote/backend oficial, ainda não entregues.

Preparação independente D-324 antes da revisão D-289: verificar compilação e
testes do alvo .NET 10 em cópia temporária isolada de fontes/contratos, sem
mudar o alvo do projeto corrente, instalar no cliente ou publicar. Essa prova
completa a avaliação solicitada pelo responsável após confirmar Server 2022;
não aprova por si a migração ou homologa runtime/ODBC Windows. Solicitar revisão
expressa de D-289 para incorporar .NET 10 ao pacote oficial; custos, CI/publicação
e demais gates não são inferidos da confirmação de salvamento do DSN.

## D-325 — Agente oficial em .NET 10 LTS (10/11/2026)

Responsável aprovou expressamente a opção “Atualizar para .NET 10 LTS
(recomendado)” após confirmação do Windows Server 2022 Standard. Esta decisão
substitui o alvo .NET 8 de D-289 para as novas compilações do agente oficial
preparado em D-324. Migrar serviço, configurador, ponte ODBC, contratos e testes
para .NET 10, ajustar dependências Microsoft e CI, preservando versão candidata
1.0.5, distribuição autocontida, serviço/configurador x64 e ponte x86. Usar
patches estáveis disponíveis e verificar testes, compilação e publicação local.

A compatibilidade de plataforma Server 2022 x64 está confirmada na matriz
Microsoft; não equivale a homologação de ODBC sob LocalSystem ou do MSI. A
aprovação do runtime não autoriza deploy, publicação de release, custos ou
ativação/revogação de agentes. Permanecem os gates de D-324/Q-28, com DSN
CICA_CONTAD salvo e teste ODBC interativo informados pelo operador.

## D-326 — Branch técnica e CI Windows do agente oficial (10/11/2026)

Responsável respondeu **“Autorizar branch e CI Windows”** à proposta concreta
de enviar somente as alterações do agente oficial/substituição e gerar/testar
MSI 1.0.5 em Windows descartável. Autorizados branch técnica no GitHub e CI
Windows dessa fonte, incluindo migração .NET 10 LTS de D-325. Não inclui deploy
em produção, publicação de release, instalação na cliente, corte de agentes,
mensagens a terceiros ou contratação de recursos. Preservar e excluir do commit
os trabalhos locais anteriores D-316/D-317/etapa 00/comparação Pandolfo. Conferir
privacidade/capacidade do runner antes de disparar; não recorrer a runner pago
especial ou self-hosted/cliente para contornar indisponibilidade. Artefatos,
fonte, hashes e resultado devem ser registrados com seus limites.

Refinamento técnico D-325/D-326: primeiro CI Windows 42862054949/fonte 67d5f82
aprovou 62 testes e 26 verificações do MSI. SDK emitiu NU1510 porque WinForms
.NET 10 já fornece ProtectedData. Remover apenas essa referência redundante
do configurador, preservando a dependência explícita do serviço e a proteção
DPAPI, e repetir CI/pacote na fonte final. Não suprimir o aviso ou entregar
artefato de fonte anterior como se cobrisse a correção. ICE61/AllowSameVersionUpgrades
é aviso preexistente do instalador e não muda nesta migração; registrar seu limite.

## D-327 — Liberar backend e pareamento do agente no Server (10/11/2026)

Origem humana: após entrega do MSI e explicação de que faltavam backend e código,
responsável pediu “faça os processos necessarios para que eu possa colocar o
agente no servidor e executa-lo”. Autoriza os passos operacionais necessários
para publicar/conferir o backend de substituição e entregar novo código de
pareamento junto do pacote/roteiro, depois do CI da fonte exata e dos gates de
recuperação, integridade, migrações e saúde. Esta solicitação amplia D-326 quanto
ao backend; não repetir a pergunta de autorização de deploy desses componentes.

Usar aplicação/infraestrutura existentes, preservar recursos, dados, contrato,
usuários e manifesto piloto. Migração aditiva intelligence.0035, sem ampliar
coleta, alterar ERP, contratar recursos ou executar IA. Preparar retorno da
aplicação para a imagem corrente conservando o schema aditivo. Código temporário
vinculado ao anterior ativo, manifesto idêntico, somente em arquivo privado;
não expor segredo em chat/log/Git/ZIP público. Gerar ao fim, com validade até
60 minutos, sem revogar o anterior. Testes administrativos não devem consumir
o código real nem inventar fingerprint/candidato no lugar do Windows.

O usuário instalará no Windows Server 2022 já identificado, seguindo o roteiro.
O corte oficial continua condicionado às provas reais de instalação, ODBC,
LocalSystem/ACL/DPAPI/reinício e candidato correto com heartbeat recente em
D-324. Não ativar ou revogar automaticamente pelo deploy ou pela emissão do
código. Esta liberação não homologa fontes/carteira completa, rede real,
recuperação, treinamento ou aceite contratual.

Preflight D-327: encontrada release **76** já publicada externamente em
10/11/2026, imagem imutável sha256:cea886a12c52b05d565e8eb71d7a2c57bd316f516e358fb68af63d41ffa0c45d.
Ainda usa intelligence.0034 e não contém prepare_agent_replacement/activate_official_agent.
Os 653 arquivos rastreados de runtime são semanticamente idênticos à release
75 após normalizar CRLF; cinco arquivos egg-info adicionais são metadados gerados.
Não tratar a 75 como corrente nem sobrescrever a publicação externa por inferência.
Preservar imagem/configuração 76 como base e retorno, acrescentando somente os
oito arquivos Python alterados/aditivos da candidata 03ed5b0; conferir hashes
brutos completos e camadas/configuração antes do deploy. CI 42865006431 valida
a fonte candidata exata. Sem mudança de dependências/lock, assets ou infraestrutura.

Continuidade do preflight D-327: a configuração 76 usa um worker Gunicorn,
canary e auto_stop_machines=true; os dois controles de prévia/exportação não
estão no env. Configuração efetiva observada: exportação não homologada/false,
prévia sem escritórios habilitados. Para liberar somente o agente, preservar
esse estado efetivo atual, assim como um worker e recursos 512 MB. Não reabrir
prévia ou habilitar exportação por causa do pareamento. Deploy rolling limitado
às duas Machines ativas, --ha=false/--update-only e reserva excluída; registrar
somente a mudança de estratégia resultante. Backup original/53 objetos/retencão
conferidos novamente; snapshot válido até 13/11, sem novo recurso ou restore.

Continuidade Q-28/D-327 (10/11/2026): captura do configurador no Server mostra
nome SVAPL02, HTTPS correto, Domínio Local/DSN CICA_CONTAD, SQL Anywhere 16 x64,
autenticação do DSN desmarcada, usuário EXTERNO e senha mascarada. Mensagem
“Conexão confirmada. O Domínio está pronto para sincronizar.” comprova teste
interativo do configurador, sem demonstrar LocalSystem, pareamento ou instalação
do serviço. Campo de código está vazio. Não repetir ODBC sem motivo ou solicitar
senha. Às 15:59 de Brasília, código anterior já expirou às 15:48:07: verificar
uso/candidatos no backend e, se expirado sem uso e sem candidato pendente, emitir
outro código de uso único por 60 minutos sob a autorização D-327, em novo
arquivo privado; preservar anterior/agentes/manifesto. Nenhum corte por imagem.

## D-328 — Um worker Gunicorn na web até caber na memória (10/11/2026)

Origem: 502 relatado pelo proprietário ao enviar a senha em `cicacontabil.com.br/entrar/`, e escolha
dele entre as saídas apresentadas. Os logs da release 75 mostram o kernel matando o worker web por
falta de memória três vezes em 86 segundos (`Out of memory: Killed process ... (gunicorn)`, RSS de
~216 MB em cada), com o proxy do Fly devolvendo `connection closed before message completed`. A
máquina web tem 512 MB e rodava `--workers 2`: dois workers mais o mestre não cabem.

Fica autorizado reduzir o processo web para `--workers 1` no `fly.toml` e publicar essa release.
Um worker de ~216 MB mais o mestre cabem nos 512 MB. A troca é de concorrência: sendo uvicorn/ASGI,
pedidos de I/O continuam intercalando no mesmo worker, mas trabalho preso em CPU passa a serializar.

Limites: isto é contenção, não conserto. A causa de ~216 MB por worker continua aberta — a imagem
carrega `reportlab` no nível do módulo em `nfse_reports.py`, além de `pdfminer`, `pypdfium2` e
`boto3`; tornar esses imports preguiçosos é trabalho separado e não foi feito aqui. Não foi alterada
a memória da máquina, o que teria custo e não foi autorizado. Não foi tocado o processo `worker`,
nem código de aplicação, nem dado de cliente.

Reconciliação em D-329: este registro aparecia como D-324 na main. O ID D-324
do agente Windows Server (09/11) permanece canônico; ambos os comportamentos
são preservados. Referências históricas ao D-324 de OOM correspondem a D-328.

## D-329 — Consolidar registros e integrar o agente na main (10/11/2026)

Responsável aprovou expressamente “Consolidar e integrar (recomendado)” após
explicação dos IDs duplicados e das publicações 78/79 que retiraram o recurso
do agente. Autoriza consolidar registros, integrar a implementação do agente
à versão atual do projeto/main, preservar as outras correções, validar a fonte
consolidada e publicar o backend necessário ao pareamento no escopo D-327.
Usar PR/merge após o CI exato, sem incorporar trabalhos locais anteriores
D-316/D-317/etapa 00/comparação Pandolfo ou remover mudanças de outra frente.

D-324 do agente (09/11) e V-329 da implementação permanecem canônicos; o D-324
de OOM da main passa a **D-328**, e seu V-329 passa a **V-341**, com referências
históricas explícitas. Não são decisões incompatíveis de comportamento.
Comparação de aplicação entre as frentes não encontrou arquivos sobrepostos.
Preservar worker web único, menu Empresas atendidas e restrições de recuperação
NFS-e da main 77e0ca7. Migração e MSI do agente permanecem os mesmos; sem custo,
coleta ampliada, nova interface, revogação ou corte presumidos. Somente depois
do backend consolidado conferir código antigo e renovar por até 60 minutos.

Execução D-329 concluída em V-342: PR 3/main 272f977, CI exato aprovado,
backend consolidado release 80 e código renovado após conferir anterior
expirado sem uso/zero candidato. Preservados MSI, correções, dados e recursos.
Provas Windows, corte oficial e demais gates seguem pendentes.

## D-330 — Prova ODBC LocalSystem antes do corte oficial (10/11/2026)

Continuidade de D-324/D-327 e evidência V-343: novo candidato já pareado,
serviço Running/Auto/LocalSystem e awaiting_activation após reinício. O estado
pendente não consulta o ERP; não eliminar o gate ODBC nem ativar para testá-lo.
Preparar teste pontual por tarefa Windows temporária sob SYSTEM, PowerShell
64 bits já disponível, usando o mesmo DSN CICA_CONTAD e autenticação explícita.
Senha digitada localmente em Read-Host -AsSecureString, nunca argumento/log/chat.
Transporte apenas para essa tarefa por arquivo novo DPAPI LocalMachine em pasta
ACL exclusiva Administradores/SYSTEM. Não ler/decifrar agent.config, senhas de
DSN/registro ou credenciais HMAC. Executar somente SELECT TOP 1 codi_emp FROM
bethadba.geempre (mesma consulta do configurador), descartar o conteúdo e emitir
somente resultado, SID/arquitetura/versão/ACL e SQLState/código numérico em falha.

Remover tarefa e arquivos temporários/credenciais ao terminar; não modificar
serviço/agente, DSN, ERP, firewall ou recursos, nem reiniciar o Server. Arquivo
final contém apenas diagnóstico seguro. Validar parser e tarefa SYSTEM/ACL/
redação/limpeza em Windows 2022 descartável com DSN inexistente e senha sintética,
sem simular uma conexão ERP real. D-326 cobre branch/CI público padrão; D-329
cobre integração da ferramenta do agente. MSI/backend continuam os mesmos.
Entregar script/hash e comando pontual ao operador. Corte depende do resultado
real, versão instalada, ACL/DPAPI e candidato recente; não há promoção por esta
preparação ou pela captura. Sem nova pergunta ou autorização de custo inferida.

Execução D-330 em V-344: ferramenta e tarefa SYSTEM aprovadas no Windows 2022
isolado, fonte 05fc97d/CI 42890385615/PR 4 integrado, sem alteração de MSI/backend.
Relatório real do SVAPL02 continua necessário antes do corte. Código já consumido;
não emitir outro ou repetir pareamento. Dados anteriores preservados.

Continuidade de D-324/D-330 — corte após provas reais (10/11/2026): responsável
forneceu relatório b0401de2 do SVAPL02, consulta ODBC mínima concluída sob SYSTEM
S-1-5-18/x64, configuração com ACL privada, versão 1.0.5, awaiting_activation
com horário recente e tarefa/arquivos removidos. Somado ao reinício/serviço da
captura V-343, satisfaz a prova prévia do Server em V-345. Executar a ativação
administrativa já solicitada: reconferir candidato 0086bcf7-45a3-486b-b3ff-8b8f5e456385,
anterior 3cf6e4fb-c268-49e8-8905-be3afe7fa2e6, manifesto/revisão idênticos,
identidade diferente e heartbeat de cinco minutos, preservar dados e recursos.
Corte somente pelo comando transacional activate_official_agent, no backend,
sem tocar DSN/ERP ou reinstalar. Conferir auditoria/único oficial, recusa da
credencial antiga e primeiro ciclo real do mesmo piloto. Ausência de ready
observável no backend exige retorno seguro do Windows; não inventar o estado.
Não ampliar coleta/fontes ou reativar automaticamente credencial revogada.

Resultado D-324/D-330 em V-346: corte transacional às 17:08:35 Brasília,
SVAPL02 único ativo/oficial e anterior revogado/auditado; antigo HTTP 401, novo
200/coleta habilitada. ODBC SYSTEM/ACL/DPAPI e primeiro ready/recepção reais
comprovados, dados preservados. Segundo reinício pós-corte solicitado; primeira
colagem falhou antes da ação, comando corrigido, retorno ainda não recebido.
Não registrar essa prova como concluída. Demais fontes/gates permanecem abertos.

Fechamento D-324/D-330 em V-347: retorno real do operador confirma reinício
pós-corte, Running/Auto/LocalSystem/ready/1.0.5 às 20:23:26 UTC; backend confirma
novos ciclos/heartbeat e conector healthy, único oficial e anterior revogado.
Prova pendente em V-346 encerrada; instalação/troca concluídas, mesmo piloto e
dados preservados. Não repetir instalação/pareamento/teste por rotina. Demais
fontes/carteira/gates contratuais preservados, sem nova ampliação de escopo.

## D-331 — Retomar finalização após o agente oficial (10/11/2026)

Origem humana: “continue o desenvolvimento do projeto visando a finalização”.
Continuidade D-301/D-323, PC-19/03/09/12; V-347 encerrou a instalação/corte.
Próxima dependência é o inventário real de metadados/situações Q-28, já previsto
em D-323. Não repetir instalação/pareamento ou ampliar manifesto pelo simples
reinício. Preservar SVAPL02, piloto/dados/contrato e alterações locais anteriores.

Preparar/testar execução do inventário no Windows 2022 descartável, sem ERP
real ou senha da cliente no CI. Metadados/contagens agrupadas no Server continuam
somente leitura e dependem do retorno real; credencial digitada localmente.
A propriedade OdbcConnection.ConnectionTimeout é gravável: hipótese inicial de
falha foi descartada após documentação/código Microsoft, sem alteração por ela.
AnyDesk novamente retornou timeout -10005; não presumir Server indisponível.

Implementar administração da transição piloto → carteira companies, reutilizando
protocolo existente: prévia sem escrita por padrão, inventário identificado por
SHA-256, mapa de situações revisado com responsável/referência, cobertura integral
dos códigos observados e aplicação explícita vinculada ao agente oficial e à
revisão anterior esperada. Travar organização/agente na ordem existente para
serializar com revogação/substituição/ingestão; rejeitar candidato, agente antigo,
manifesto inválido, heartbeat ausente/antigo, substituição em aberto e evidência
incompatível. Preservar segredo/UUID/cadastros/movimentos/decisões/recibos;
registrar mudança auditável sem senhas/dados cadastrais. Não exigir pareamento
ou MSI novo para o cliente 1.0.5 já compatível. Somente companies nesta fase;
não fingir leitura de contas/Razão/títulos ou manter banco piloto coletando
quando o manifesto trocar de modo. Explicitar essa limitação na prévia.

Testar recusa, replay, concorrência PostgreSQL e isolamento com dados sintéticos.
Código/publicação seguem autorizações D-304/D-323/D-329 no ambiente existente,
sujeitas ao CI exato/recuperação/integridade; nenhuma aplicação operacional da
carteira até inventário e revisão reais. Histórico financeiro desde 01/09/2026
preservado; fontes novas só após confronto real Q-28/Q-46. Q-47, IA/custos/
egressão Q-08/Q-09, D-73, recuperação, treinamento e aceite continuam próprios.

Refinamento técnico D-331: inventário deve ser completo, emitido nas últimas
24 horas sem horário futuro; limite local 12 MiB, 1.500 objetos/50.000 colunas/
20 situações/um milhão de empresas. JSON ambíguo/repetido ou metadados sem
GEEMPRE/colunas exigidas são recusados. Revisão separada vincula hashes, UUIDs
de escritório/agente, versão compatível e usuário dono/administrador ativo,
com referência explícita; não aprovar o mapa por códigos sintéticos A/I.
O comando desta fase admite apenas piloto → companies, não atualização genérica
de fontes; retry idêntico usa a auditoria original, sem repetir mudança.

Empacotamento D-331: dois módulos Python novos, sem dependências/migrações,
assets, mudança no MSI ou alteração do caminho de coleta atual. Para publicação
autorizada D-323, usar imagem imutável corrente como base, copiar só os dois
fontes, conferir integralmente hashes/runtime/camadas/configuração e CI exato
antes de publicar. Reconferir release/configuração, backup original/53 objetos/
retenção e integridade; preservar dois processos ativos de 512 MB e reserva
parada. Retorno é a imagem anterior, sem alteração de schema. Publicar o comando
não o executa: nenhum manifesto/mapa/cadastro novo será aplicado sem inventário
e revisão reais. Não criar novo backup/recurso/chave por rotina.

Retorno real Q-28/D-331: operador executou a sonda no SVAPL02 e recebeu
MethodInvocationException, sem inventário concluído. Não atribuir causa ao
DSN/timeout/driver ou repetir instalação. Acrescentar diagnóstico estruturado
somente com etapa constante, índice do objeto, tipos de exceção, SQLStates
validados e códigos nativos numéricos; nunca mensagem ODBC, senha ou connection
string. Validar essas recusas no Windows descartável antes de novo envio.
Sem contornar a falha com SQL financeiro ou apresentar resultado parcial como
completo. A carteira permanece piloto até resultado real e revisão.

Diagnóstico real Q-28 recebido: reading_tables/índice 0, MethodInvocationException
com ArgumentException, sem SQLState/nativo, após conexão abrir. Causa identificada
no script: GetSchema Tables usa quatro restrições, mas OdbcMetaDataFactory do
.NET Framework aceita três (código Microsoft, GetTablesCollection). Corrigir
para catálogo/schema/tabela; Columns mantém quatro. Incluir Views em chamada
própria (mesmas três restrições) para não omitir objetos pertinentes, conservando
filtro local/limites. Teste sintético anterior não validava esse contrato; CI
deve ler limites da metadata XML embutida no System.Data real do Windows,
verificar contagens e rejeitar a chamada antiga, sem depender de ERP. Retorno
real do script corrigido continua necessário; não inferir sucesso por CI.
Fonte: https://github.com/microsoft/referencesource/blob/main/System.Data/System/Data/Odbc/odbcmetadatafactory.cs#L860

Resultado D-331/V-349 (11/11/2026): operador informou inventário concluído,
601 objetos/5.674 colunas/502 empresas e SHA 4b7be104…652e3c69. Não repetir a
sonda; receber JSON completo antes de revisar/aplicar situações e fontes.
CI final aprovado, PR 5/main 5cfa462 integrado e backend release 81 verificado,
mesmo oficial/piloto/dados/recursos/configuração, novo ciclo real saudável.
Comando preparado/publicado; nenhum manifesto ampliado/scan real. Semântica,
fontes financeiras, critérios/aceite continuam nos mesmos gates.

## D-332 — Inventário recebido e coleta somente de empresas ativas (11/11/2026)

Origem humana: após receber o arquivo, responsável esclareceu “todas as empresas
ativas da dominio devem ser buscadas”. Prioriza somente ativas na nova coleta,
preservando empresas/históricos já existentes; não apagar nem reativar por ausência.
Substitui a intenção anterior de coletar cadastro completo nesta primeira carga.
Inventário original de 2.851.946 bytes recebido e SHA-256 4b7be104…652e3c69
conferido; 601 objetos/5.674 colunas/502 empresas, A=146/I=346/M=10. Resposta
não confirmou a legenda de M. Não registrar M como ativa ou inativa por inferência.

A implementação publicada de carteira lê todas as situações antes da transmissão.
Para cumprir o novo recorte na origem, preparar modo explícito active_only no
manifesto dominio-portfolio-v2 e protocolo scoped-v3, com códigos ativos revisados
e filtros parametrizados idênticos na contagem/paginação ODBC. Preservar v1 e o
piloto; v2 exige agente compatível e recusa cliente antigo antes da coleta.
Atualizar componente Windows/pacote para 1.0.6, necessário para filtrar na origem,
sem novo pareamento/identidade ou mudança de DSN/credenciais/contrato. CI público
Windows/upgrade e backend seguem autorizações existentes D-304/D-323/D-329.
Não confundir atualização funcional com repetição da instalação/corte já provados.

O critério A é o filtro de ativas já usado pelos conectores/piloto existentes;
não expandir automaticamente para M. Semântica e inclusão das empresas sem
movimento continuam a conferir na origem, sem declarar carteira completa antes
da cobertura real do recorte. Revisão da seleção não equivale a autorizar fonte
financeira nova. CTCONTAS, CTCONTACAIXA_CONTA_BANCARIA, CTLANCTO/CTCLANCTO e
CTCCUSTO existem com tipos observados; são candidatos, sem PK/FK/semântica provadas.

Separar validação estrutural do inventário da aprovação de mapa; não fabricar
revisor/assinatura humana para analisar metadados. Preservar artefato original
privado e hashes; nenhum inventário bruto/nome/documento/valor em Git. Preparar
e testar mudanças antes de aplicação operacional; sem código/M flags sintéticos
no ambiente real. AnyDesk voltou a permitir observar SVAPL02, mas mostrou limite
de licença de quatro minutos e entrada remota ainda não operável de modo confiável
(windowNotFoundAtPosition/sem efeito de teclas observado). Não contratar plano,
contornar limitações, ler segredos ou afirmar consulta ERP pela imagem do desktop.

Refinamento D-332: validar upgrade 1.0.5 → 1.0.6 em Windows descartável com
MSI baseline construído da fonte pública exata 53b834b, configuração sintética
DPAPI/ACL e rede/ERP não usados. Conferir binário/serviço/bytes protegidos e
retomada após upgrade; não executar o ensaio CI na cliente. Entregar atualização
pontual com manifesto/hash e diagnóstico seguro, preservando identidade/configuração
e evitando novo pareamento. Protocolo v3 só depois do cliente compatível; revisão
real do mapa permanece necessária. O modo antigo/piloto permanece disponível.

Continuidade D-332: responsável não sabe conferir o total na seleção do Domínio.
Não insistir em decodificar a base pela cliente. Primeiro recorte técnico usa
STAT_EMP=A, filtro de ativas já existente nos conectores/piloto; 146 cadastros no
inventário. M=10 permanece não classificado e fora desta primeira seleção, sem
gravar M como inativa nem declarar todas as situações resolvidas. Preservar
I=346/históricos já existentes; ausência no recorte não desativa dados.

Para não fabricar revisão/identidade da Grazi, permitir revisão técnica restrita
a esse seletor existente somente em comando administrativo com flags explícitas
--active-only/--existing-active-selector, revisão contad-active-selection-review-v1,
reviewer_id=null, mapa exatamente A=true e referência D-332. Mantém SHA/UUIDs/
heartbeat/CAS/cliente1.0.6/auditoria/--apply. Evento com actor=None e origem
existing_active_selector; não atribuir aprovação humana de M ou revisão à conta
da Grazi. Outros mapas mantêm requisito de dono/administrador e revisão integral.
A exceção técnica aplica a instrução humana de buscar ativas usando o critério
existente, sem criar acesso, segredo ou autorização financeira. Não habilitar M
por essa exceção. A ampliação financeira continua após semântica/confronto reais.

Resultado D-332/V-350: CI exato11147d4 aprovado, Windows2022/upgrade1.0.6
aprovados, PR6/main7a02775 integrado e backend release82 conferido/preservado.
Pacote entregue; versão1.0.6 real e coleta A ainda pendentes. Não aplicar antes
do retorno do operador; não reinterpretar M, reabrir instalação ou atribuir
aprovação da Grazi. Próxima fonte depende das relações/semântica reais.

Continuidade operacional D-332 (11/11, antes da aplicação): operador devolveu
upgrade real1.0.5→1.0.6 no SVAPL02, MSI14473e84…, bytes protegidos preservados,
Running/Auto/LocalSystem, ready/fresh às17:10:36 UTC, exit0/sem reboot. Conferir
mesmo oficial/heartbeat recente e backend82 antes de avançar. Sob autorização
D-332 já registrada, preparar revisão técnica A=true/ator nulo, validar prévia
e aplicar uma única vez com revisão piloto esperada; acompanhar scan real.
O inventário original de metadados pode ser colocado temporariamente apenas
no backend CICA da operação, via SFTP/0600 em diretório0700, hash conferido e
removido após o comando; não publicar JSON bruto ou atribuir aprovação humana.
Preservar identidades, histórico financeiro e M não classificado. Não executar
novo pareamento, reinstalação, corte ou envio de lote artificial.

Diagnóstico D-332/Q-28 antes da correção de formatos: aplicação única do seletor A
concluída, revisão ebd69a73…, auditoria técnica sem ator humano. Agente1.0.6 abriu
scan com contagem146, mas enviou zero cadastros. Operador confirmou às17:18:30 UTC
configuration_error/Identificação de empresa fora do contrato. Não atribuir a CPF,
CEI ou cadastro inválido por inferência: a causa conhecida é quantidade de dígitos
fora do contrato14, após aceitar caracteres de identificação. Preservar carga
incompleta/cursor e históricos; não pular linhas, zerar documentos ou fabricar CNPJ.
Preparar sonda pontual somente de agregados no recorte A: TIPOI_EMP (nome real
tipoi_emp), comprimento original e sem pontuação e COUNT(*), sem selecionar
nomes, códigos de empresas ou documentos. Validar coluna/limites/parametrização,
redação de falha e execução PowerShell5.1 em Windows descartável antes da entrega.
Credencial só no próprio Windows como na sonda anterior; não ler registro ou
descriptografar agent.config. Resultado não classifica TIPOI_EMP/CPF/CEI sozinho.
Não repetir inventário completo ou instalar MSI diferente antes de conhecer os
formatos reais; autorização de branch/CI Windows permanece a existente.

## D-333 — Inscrição de origem preservada sem classificação presumida (11/11/2026)

Q-28/D-332: sonda real concluída às17:27:45 UTC. Recorte A tem146 cadastros:
tipo1/vazio1, tipo1/11 dígitos12, tipo1/14 dígitos130, tipo2/14 dígitos1 e
tipo3/14 dígitos2. Não interpretar11 dígitos como CPF nem completar zeros ou
formatar14 como CNPJ: TIPOI_EMP ainda não tem legenda conferida. O fabricante
admite inscrições distintas, mas isso não aprova o mapa numérico desta base.

Para cumprir a coleta autorizada de todas as ativas sem perder identificação,
acrescentar campos de espelho dominio_registration_raw (texto original até14,
retirado apenas preenchimento CHAR) e dominio_registration_type_code (nulo ou
0..255, sem legenda inferida). Chave continua escritório+CODI_EMP. Não substituir
CNPJ/commercial_root existentes nem derivá-los desses códigos; novos registros
ficam com inscrição de origem preservada e CNPJ não classificado. Sem mudança de
UI, módulos, regras comerciais, fonte financeira, terceiros ou IA. A interpretação
fiscal permanece pendente; espelho literal não homologa inscrição ou documento.

Agente1.0.7 usa contrato de linha explícito em scoped-v4 no mesmo recorte A e
mesma revisão. Backend mantém v3/CNPJ anterior e piloto; v4 transmite campos
registration_raw/registration_type_code sem rebatizá-los como CNPJ/CPF. Validar
campos exatos/tipos/limites/status/ordem e atomicidade antes de qualquer escrita.
Migração aditiva com defaults de banco permite imagem anterior continuar a operar.
Não refazer manifesto, pareamento, scans ou corte; retomar scan real de146/cursor0.
Validar upgrade1.0.6→1.0.7 com DPAPI/ACL/retomada em Windows descartável antes
de entregá-lo, publicar backend compatível sob D-323/D-329 e conferir dados/saúde.
Somente depois do cliente real, verificar cobertura146/releitura sem duplicação.

Referências: https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=5997
(mais de uma forma de inscrição, sem mapa TIPOI_EMP); funções usadas pela sonda:
https://help.sap.com/docs/SAP_SQL_Anywhere/7eca48cee41b418bbd54feff83d57803/3eddbe4a50c3446f8c294eb6e6088153.html
e https://help.sap.com/docs/SAP_SQL_Anywhere/7eca48cee41b418bbd54feff83d57803/9fba5996582a45c789310438147d164f.html.

Refinamento D-333 antes do contrato dependente: a inscrição é texto literal
até14 caracteres, sem controles; não impor apenas dígitos ou inferir tipo fiscal.
Preservar letras, separadores e zeros; remover somente padding de espaço CHAR.
Isto não valida CNPJ/CPF ou aprova legenda TIPOI_EMP. V3 mantém contrato anterior;
v4 não deve provocar outra atualização por uma classe textual não interpretada.

## D-334 — Download direto e execução remota da atualização (11/11/2026)

Origem humana: responsável pediu outra forma de atualizar sem ele precisar
transferir arquivos. Preferir execução pelo acesso remoto já autorizado e download
HTTPS no próprio servidor. AnyDesk reconectado uma vez pela opção oficial e
aceito pelo responsável; entrada continua falhando com windowNotFoundAtPosition/
noWindowsAvailable. Não afirmar comando executado nem repetir reconexões para
contornar limite de licença; sem assinatura/plano, WinRM, portas ou credenciais novas.

Disponibilizar os artefatos genéricos já testados1.0.7 no repositório público oficial
existente, tag agent-v1.0.7 vinculada à fonte ffe2be3. Somente MSI, hash, manifesto
e atualizador genérico da fonte validada; sem ZIP da cliente, inventário, nomes,
documentos, credenciais ou relatórios reais. Link fixo por versão, download
HTTPS e hashes conhecidos antes de executar. Não instalar via IEX ou desabilitar
TLS/antivírus. Recurso de distribuição do repositório existente, sem novo serviço,
LFS, custo contratado ou permissão de dados. Releases não limitam tamanho total/
banda e cada arquivo deve ter menos de2GiB (documentação GitHub conferida).

Preparar um bootstrap que baixa/valida os arquivos e executa somente a atualização
1.0.6→1.0.7 já aprovada, mantendo UUID/DSN/configuração. Sem tarefa agendada,
execução arbitrária, credencial de administração nova ou atualização silenciosa
de versões futuras. A1.0.6 atual não implementa auto-instalação; não usar jobs de
arquivos/backup como atalho para executar software. Automação permanente exigirá
contrato próprio de atualização/validação e não está sendo declarada pronta.
Fonte: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases

Refinamento D-334: pacote ZIP genérico contém exclusivamente MSI, hash,
release.json e atualizador já testado. Verificar SHA do ZIP antes de extrair
e SHA do MSI antes de instalar; não incluir relatório/README personalizado ou
configuração da cliente. Receita de download não registra tarefa permanente.

Resultado D-333/D-334/V-352: fonte ffe2be3/CI43071093213 e Windows74/upgrade
aprovados, PR7/main1a0f30b integrado e backend83/665 hashes/migração0080 conferidos.
Download oficial direto publicado/verificado; operador atualizou SVAPL02 para1.0.7
ready/bytes preservados sem reboot. Mesmo scan retomado,146/146,145 criações/uma
atualização/zero ignorados; releituras sem duplicatas ou mudanças de valores/IDs.
Financeiro/SURIA/CNPJ/recursos/identidades preservados. Fechar primeira carga A,
sem repetir instalação/corte/manifesto/sondas; M/fontes/aceite continuam pendentes.
Download direto não equivale a auto-instalação de versões futuras.

## D-335 — Chaves e relações das fontes contábeis (11/11/2026)

Continuidade solicitada pelo responsável após V-352. Preservar o oficial SVAPL02
1.0.7, escopo A e carga146 concluída; não repetir MSI, corte, manifesto ou inventário
de601 objetos. Próxima dependência técnica de Q-28/Q-46: comprovar chaves compostas
e relações antes de consultar contas/Razão, inclusive possível plano compartilhado.

Preparar complemento somente leitura dos catálogos SYS.SYSTAB/SYSUSER/SYSIDX/
SYSIDXCOL/SYSFKEY/SYSTABCOL, com projeção explícita de nomes/IDs/tipos de índices,
ordem de colunas e pares FK. Seleção fixa dos objetos já observados GEEMPRE,
CTCONTAS, CTCONTACAIXA, CTCONTACAIXA_CONTA_BANCARIA, CTLANCTO, CTCLANCTO,
CTCCUSTO, EFCLIENTES e EFFORNECE; incluir relações declaradas de entrada/saída
desses objetos, sem pesquisar valores de negócio. Não selecionar SYSUSER.password,
comentários, defaults, documentos, nomes de empresas ou valores financeiros.

Limitar linhas/tempo/tamanho, parâmetros ODBC e consulta fixa; falhar sem resultado
parcial quando exceder limites ou faltar contrato. Credencial EXTERNO somente na
janela Windows, sem registro/configuração DPAPI ou upload automático. Relatório
local com ACL privada e diagnóstico técnico sem mensagem do driver. Testar Windows
PowerShell5.1 em Server2022 descartável, recusas/limites/redação incluídos.
Distribuir script genérico por HTTPS/hash no repositório oficial existente sob
D-326/D-334, sem dados da cliente, custo/serviço novo ou instalação permanente.

Preparar análise local verificável do relatório e do inventário recebido: relacionar
colunas por IDs e preservar a ordem de chaves compostas; relações ausentes não
comprovam ausência de vínculo e nomes semelhantes não autorizam JOIN. Chave
declarada não comprova semântica financeira nem situação M. Nenhum novo dataset,
SQL de valores financeiros, escrita ERP, revisão humana ou aceite é habilitado.
Referências primárias SAP: SYSFKEY, SYSIDXCOL e SYSIDX (SQL Anywhere Server),
https://help.sap.com/docs/SAP_SQL_Anywhere/93079d4ba8e44920ae63ffb4def91f5b/3be8a8d96c5f1014bb2cb502516a5227.html
https://help.sap.com/docs/SAP_SQL_Anywhere/93079d4ba8e44920ae63ffb4def91f5b/3be8e1416c5f1014aa0185d6ff33803a.html
https://help.sap.com/docs/SAP_SQL_Anywhere/e38b2f6217f24bdb90a3ff8ae57b1dd5/3be8d99a6c5f10149158a1c4b55629f2.html

Refinamento D-335 após execução do operador: responsável informou que o JSON
foi gerado, está aberto no AnyDesk e excede o tamanho prático para colar no chat.
CUA vê AnyDesk em execução, mas vinculação por nome/ID e observação pela sessão
anterior falharam com timeoutReached; não afirmar leitura ou recuperação do arquivo.
Reutilizar relacoes.json já salvo, sem nova consulta/credencial. Preparar cópia
compactada GZip/Base64 do relatório limitado e reconhecido para retorno textual
a este chat, mantendo arquivo original e SHA; sem upload para serviço terceiro
ou acesso remoto permanente. Se a ponte de clipboard falhar, não repetir o ERP.

Resultado D-335/V-354: retorno textual GZip/Base64 recebido do responsável.
Descompactação limitada a2MiB e SHA-256 conferido:05f69122586c843fd05de04de8635f09f890b013e889f894713a3e51734e8479.
JSON real de1.950.830 bytes, observado2026-11-11T18:58:45.4260428Z, completed=true:
nove tabelas,51 colunas de índices e1.839 colunas de1.496 relações declaradas.
Análise local confrontada com o inventário original concluída, sem inconsistências.
CTCLANCTO(codi_emp,nume_ccu) referencia CTLANCTO(codi_emp,nume_lan);
CTCONTACAIXA_CONTA_BANCARIA(CODI_EMP,I_CONTA_CAIXA) referencia
CTCONTACAIXA(codi_emp,codi_cta). Não usar CTCLANCTO.nume_lan por semelhança de nome.

PKs confirmadas: CTCONTAS/CTCONTACAIXA(codi_emp,codi_cta),
CTLANCTO(codi_emp,nume_lan), CTCLANCTO(codi_emp,nume_ccu,cdeb_ccu,ccre_ccu),
CTCCUSTO(codi_emp,codi_ccu), EFCLIENTES(codi_emp,codi_cli),
EFFORNECE(codi_emp,codi_for), GEEMPRE(codi_emp) e relação bancária
(CODI_EMP,I_CONTA_CAIXA,I_SEQUENCIAL_CONTA_BANCARIA).
Não há FK declarada no complemento entre CTLANCTO/CTCONTACAIXA e CTCONTAS;
ausência não comprova inexistência do vínculo. Plano/sinais/partidas/títulos ainda
exigem prova própria; não ativar financeiro, inferir M ou declarar revisão humana.
Metadados/relatório completo preservados apenas em área local privada, fora do Git.

## D-336 — Conferência agregada do vínculo contábil no piloto (11/11/2026)

V-354 confirmou PKs e relações reais, mas CTLANCTO/CTCONTACAIXA→CTCONTAS não
têm FK declarada. O mesmo inventário contém CTPARMTO.codi_pad/comp_pad/I_PLANOCONTAS,
e o catálogo recebido declara CTPARMTO.codi_pad→GEEMPRE.codi_emp. Tratar como
referência candidata; não inferir origem do plano pelos nomes. GEEMPRE.ucta_emp/
ucxa_emp são tinyint, não prova de código da empresa de origem.

Próximo preparo técnico, sob o recorte já autorizado D-320/D-321/D-323/Q-28:
sonda somente leitura da empresa212, conta8, setembro2026, sem nome, documento,
histórico ou valor financeiro. Consultas fixas/parametrizadas de configuração
contábil bruta e contagens por CODI_EMP_PLANO/formato débito/crédito; confrontar
existência de contas pelo plano informado na linha e pela própria empresa.
Comparar contagens base e após JOIN para recusar multiplicação de linhas.
Agrupar apenas tipos/situações brutos e quantidades das contas dos candidatos
observados. Não consultar empresas/carteira financeira inteiras nesta sonda.

Validar colunas contra contrato observado, limites de grupos/tempo/contagens,
redação de credenciais e tamanho pequeno do retorno em Windows5.1/Server2022.
Sem SQL livre, upload, escrita ERP, leitura/decriptação de configuração do agente,
novo MSI, alteração do escopo A ou dataset financeiro habilitado. Credencial
somente na janela Windows; download direto HTTPS/hash de código genérico validado.
Retornar JSON compacto de agregados, evitando novo relatório extenso ao operador.

A prova empírica de correspondência não aprova automaticamente semântica de
partidas/sinais, tipos/situações, títulos/baixas, M, DE-PARA ou importação Q-47.
Não transformar contagens em lançamentos ou amostra D-73. Fonte primária do
fornecedor confirma possibilidade de plano compartilhado e empresa de origem,
sem documentar o mapa físico destes campos:
https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=1814

Resultado D-336/V-356: perfil real concluído às19:27:45.8738075 UTC. Empresa212/
setembro2026:1.405 registros,838 com ambos os lados,282 só débito,285 só crédito,
nenhum sem lado e163 envolvendo a conta8. JOIN preservou1.405;1.120 débitos e
1.123 créditos encontraram contas tanto em CODI_EMP_PLANO=212 quanto na própria
empresa212. CTPARMTO.codi_pad nulo/comp_pad=N/I_PLANOCONTAS=1 ficam brutos.
4.093 contas:3.981 A/A,8 A/I e104 S/A, sem interpretar letras ou aprovar mapa.
Não representar os567 registros unilaterais como lançamentos completos isolados.

## D-337 — Partidas completas e conferência de lotes do piloto (11/11/2026)

Prosseguir no mesmo Q-28/Q-46. Documentação primária do Domínio descreve
lançamentos com vários débitos/créditos e consulta de lotes com diferença; o
catálogo real comprova CTLANCTO(codi_emp,codi_lote)→CTLANCTOLOTE. Isso fundamenta
conferir o lote como candidato a agrupamento, sem presumir que basta somar um
período/batch para fabricar lançamento.

Preparar consulta fixa somente de agregados dos lotes que envolvem a conta8 da
empresa212 em setembro2026. Conferir todas as partidas desses lotes: contagens,
existência de cabeçalho, período completo, datas/planos/filiais, quantidades de
efeitos na conta e equilíbrio débito/crédito por lote. Usar valor numérico apenas
no cálculo interno da comparação, sem retornar montantes, nomes/documentos ou
históricos. Partidas fora do período devem ser contadas e bloquear a interpretação
como snapshot completo do período; não selecionar seus montantes para a comparação.
Retorno pequeno, limites/timeout e credencial local, download HTTPS/hash validado
no Windows antes de execução. Sem repetir inventário ou perfil anterior.

Preparar também normalizador local de snapshot de partidas explicitamente
identificadas, com escopo/total esperado, IDs de linha estáveis, valores positivos
em centavos exatos, todos os lados preservados e equilíbrio por grupo. Recusar
conjunto incompleto, mistura de empresa/plano/filial/data, inferência de contrapartida
ou descarte de linhas. Manter contrato ledger-csv-v1 e seu limite atual de um
efeito bancário por lançamento; múltiplos efeitos não serão repartidos artificialmente.
Não aprovar tipo/situação de conta ou habilitar agente/dataset/exportação por isso.
A fonte real e o aceite Q-46/Q-47/D-73 permanecem condicionados às provas próprias.
Referências:
https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=4495
https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=6973

Refinamento D-337 antes do normalizador: contexto explícito deve fornecer plano,
contas, filiais brutas permitidas, código de lado ausente (que não pode existir
no plano), direção bancária e contagem esperada de linhas de cada lote. Não
inferir essas escolhas pela letra/tamanho/classificação. Preservar texto/documento
por partida e recusar variações incompatíveis com o contrato atual, sem concatenar,
truncar ou inventar histórico comum. Saída é candidata local para revisão, sem
importação persistida ou autorização de coleta/exportação.

Resultado D-337/V-358:163 lotes/177 registros da conta8, todos completos no período,
equilibrados, com uma data/plano/filial e um efeito bancário por lote; filial bruta212.
Nenhum cabeçalho ausente ou valor não positivo. Grupos C/V/X continuam sem legenda.
Isto sustenta o candidato estrutural; não aprova textos/semântica financeira.
V-359 prepara normalizador local/43 testes; sem snapshot real normalizado, agente
novo, persistência ou coleta financeira habilitada.

Fechamento V-359: CI integral43091250239/2d40869 aprovado e PR9 integrado na
main094a93d. Apenas preparação local/código e provas agregadas; oficial1.0.7,
backend83, manifesto A, financeiro e recursos de produção não alterados.

## D-338 — Concluir integração nativa do Razão e sua prova real (11/11/2026)

Origem humana: após V-359, responsável instruiu “conclua”. Prosseguir da preparação
local para coleta nativa, recepção privada, normalização/persistência independente
em rascunho e conferência real do piloto. Reutilizar oficial SVAPL02, autenticação,
DSN e configuração; sem novo pareamento/corte ou interpretação de M/tipos de conta.

Implementar contrato dedicado dominio-ledger-snapshot-v1 e jobs de escopo imutável
por escritório/agente oficial/conta/empresa/plano/filial/competência, separados do
manifesto A de empresas. Código SQL fixo e incorporado, compartilhado por hash
com o backend; nenhum SQL recebido da nuvem. Primeira prova: empresa212, plano212,
filial212, conta8, setembro2026 (163 lotes/177 registros em V-358); conta é a
Sicredi já selecionada em D-320/D-321, débito como entrada bancária explicitamente
nessa conta. Confirmar ausência de conta0 na origem antes de tratar0 como lado ausente.
Competências seguintes somente no histórico já autorizado desde09/2026, mesma
conta/empresa e escopo validado, sem presumir outras contas ou fontes de títulos.

Snapshot inclui todas as linhas dos lotes selecionados, contagem individual por
lote e catálogo de contas referenciadas com tipo/situação literais. Obter duas
leituras completas idênticas antes de transmitir, com limites/timeout/bytes; não
truncar, misturar páginas, consultar períodos anteriores ou bloquear o ERP com
opções/transações persistentes. Credenciais usadas só pelo serviço nativo normal;
sem utilitário de decriptação/registro ou senha no chat. MSI1.0.8 testado em Windows
e atualização1.0.7→1.0.8 preservando bytes DPAPI, identidade e DSN; distribuir por
HTTPS/hash no canal oficial existente, sem transferência manual de arquivos.

Recepção autenticada pelo canal existente, vínculo com job/revisão/contrato/bytes,
limites, idempotência, isolamento e revogação. Manter arquivo fonte JSON privado
e rastro das partidas; contas brutas não viram LedgerAccount ativo/classificado
por inferência. Não substituir os163 espelhos bancários existentes por Razão.
Importar apenas grupos completos, equilibrados e com um efeito da conta; conflitos
de conteúdo ficam para revisão, sem sobrescrever lançamentos ou criar duplicatas.

O contrato nativo preserva histórico/documento por partida, inclusive diferenças
e ausência; não forçar uniformidade, concatenar, truncar ou inventar descrição.
Cabeçalho e efeito bancário usam o texto literal da própria partida do banco;
null permanece no JSON original e ausência textual é representada por campo vazio.
Ampliar campos textuais de500 para1000, conforme VARCHAR1000 já observado, sem
perda ou alteração dos valores existentes. CSV manual ledger-csv-v1 mantém suas
regras; normalizador nativo é contrato próprio. Escrita ERP, baixa, classificação,
DE-PARA, aprovação/exportação e aceite humano não são autorizados por essa leitura.

Publicação/CI/integração seguem D-323/D-326/D-327/D-329 na infraestrutura existente,
com provas de integridade/recuperação e sem escala/custos/serviços novos. Após
upgrade, concluir coleta e conferência no backend, sem repetir os perfis já feitos.
D-73 exige revisão humana de200 itens e prova no destino para exportação; “conclua”
não é essa revisão nem dispensa Q-46/Q-47. Não declarar homologação que não ocorreu.


## D-339 — Handoff consolidado e publicação documental (12/11/2026)

Origem humana: responsável pediu prompt para outra sessão continuar, commit/push
e documentação da entrega. Consolidar o estado posterior a D-338/V-360/V-361
num prompt curto e atual, ligado ao plano e aos IDs existentes. Priorizar a prova
real1.0.8/backend84, separar coleta inicial de carteira/aceite completos e evitar
repetição de instalação, corte, inventário ou perguntas já respondidas.

Código e provas da integração já publicados em PR10/main0f08388e e documentação
3b8903a. Criar/atualizar somente documentos próprios desta entrega, com cópia do
prompt nos Downloads. Registrar limites de títulos/baixas, layout/importação,
M, recuperação e aceite humano sem inventar conclusão ou criar plano concorrente.

Commit/push desta documentação autorizados; usar checkout isolado e atualizado
porque o diretório principal está na main local antiga com alterações anteriores
e cópias de código já publicado. Preservar esse trabalho; não incluir diferenças
alheias/sem validação no commit, nem resetar, descartar ou commitar tudo por atalho.
Dados/relatórios financeiros, credenciais e recibos privados continuam fora do Git.
Esta entrega não cria sessão nova, altera aplicação, publica novo deploy, executa
ERP/IA ou amplia permissões/custos. Autorizações anteriores mantêm seu escopo;
o prompt de continuidade não substitui Q-46/Q-47/D-73 nem aprova escrita no ERP.

## D-340 — Continuar a bateria de testes CONTAD (12/11/2026)

Origem humana: responsável pediu continuar a bateria de testes com o prompt de
D-339. Executar regressão local na referência disponível da main e acrescentar
cenários sintéticos para falha transitória do agente, revisão por falha de contrato
e rollback após gravação do snapshot, com reenvio do mesmo job. Usar ambiente
descartável e os recibos existentes de V-361 como referência documental.
Preservar alterações locais e manter Q-28/Q-46/Q-47 e o aceite D-73 abertos.

## D-341 — Recorte de evidência estrutural para Q-28/Q-46 (12/11/2026)

Origem humana: continuar testes e desenvolvimento com o prompt D-339.
Acrescentar ao analisador offline um recorte explícito dos metadados já
recebidos, separando tabela inventariada, chave observada na seleção original
e referência de catálogo fora dessa seleção. Preservar pares e ordem das FKs.
A seleção é local e não amplia o catálogo recebido, executa SQL ou autoriza
coleta. Guardar o recorte real em área privada. Usar somente fixtures sintéticas
e a suíte existente no CI padrão para a regressão PostgreSQL, se disponível.

## D-342 — Autorizar PR público e CI PostgreSQL da CONTAD (12/11/2026)

O responsável autorizou expressamente o envio dos quatro arquivos de código e
testes de D-340/D-341 ao repositório público Mewstacks/CicaContabil, em branch
técnica com PR em rascunho, para executar a regressão PostgreSQL no CI padrão.
Usar somente código genérico e fixtures sintéticas. Preservar os arquivos
privados, o checkout local e os critérios de homologação Q-28/Q-46/Q-47/D-73.

Enquanto o CI roda, executar um ensaio descartável de backup e restauração
dos dois aliases SQLite e da fonte privada, reutilizando o corpus sintético
de retomada. Conferir o recibo e o replay no ambiente restaurado. A prova local
não substitui o ensaio operacional da infraestrutura nem aprova D-73.

## D-343 — Verificar pendências de conclusão e confirmar correção NFS-e (12/11/2026)

Origem humana: pedido para verificar o que falta para finalizar o projeto.
Esta entrega reconcilia os registros e inspeciona o código local, separando
o contrato CONTAD da suíte completa. Atualizar a lista de pendências e os
checklists existentes, sem iniciar implementação funcional, deploy, coleta,
consumo externo, envio de mensagens ou aceite. Preservar o checkout e as
alterações anteriores; usar os mesmos pacotes PC e IDs Q.

Ao esclarecer a divergência entre D-295 e D-318/V-320, o responsável respondeu
**“Ainda está pendente”** para o teste/conclusão da correção da espécie no
conjunto de importação NFS-e do Domínio. Registrar essa correção específica
como pendente de Q-39/PC-03, sem revogar a importação aceita em D-295 nem
exigir sua repetição genérica. O valor e o conjunto continuam próprios da
base em D-318; não alterar XML, conjunto de dados ou padrão do produto por
esta confirmação. Q-47 continua sendo o aceite distinto da saída contábil.

## D-344 — Iniciar desenvolvimento de conclusão com meta para hoje (12/11/2026)

Origem humana: “inicie o desenvolvimento agora entao, com o bjetivo de acabar
hoje”. Retoma implementação e validação dos pacotes existentes, priorizando
o contrato CONTAD, sem limitar a entrega a outro levantamento documental.
Responsável confirmou que pode acompanhar hoje os testes no Domínio de
títulos/baixas e importação contábil (Q-46/Q-47). Não repetir credenciais,
instalação, inventários ou a intenção da carteira completa desde09/2026.

Primeiro avanço independente: persistir o contrato normalizado de títulos e
as alocações explicitamente revisadas, com fonte privada imutável, identidade
por empresa/conta, idempotência, limites de capacidade, desfazimento auditável
e isolamento. Usar o contrato/aritmética já existentes; não inferir SQL,
vínculo título/parcela/baixa, tolerância, classificação contábil ou baixa ERP.
Metadados e exemplos reais continuam necessários para habilitar a fonte Q-46.

Trabalhar em checkout isolado atualizado, preservando o diretório principal
e demais frentes. A meta de hoje orienta prioridade, sem dispensar revisão
humana, leiaute/importação Q-47, métricas D-73, treinamento e aceite. Custos,
egressão de IA e operações externas mantêm os escopos das autorizações
existentes. Não alterar dados financeiros ou habilitar exportação por pressa.

## D-345 — Executor identifica a fonte fiscal dos títulos (12/11/2026)

Responsável informou não conhecer o módulo/menu dos títulos e determinou que
o executor identifique o caminho. Não repetir essa pergunta nem transferir a
descoberta técnica ao usuário. A documentação oficial da Escrita indica
controle de parcelas de notas e consultas em Relatórios > Contas a Pagar e
Receber, com baixas em Movimentos > Baixas > Entradas/Saídas/Serviços.
Referências: soluções Domínio224 e175; pesquisa não comprova configuração
ou movimento da CONTAD nem autoriza alterar parâmetros ou executar baixas.

O inventário recebido selecionava CT* e apenas nomes EF contendo PARC/PAGA/
RECE/BAIX/CLIENTE/FORNE/BANCO/CONTA. Portanto, ele não abrangia famílias de
nomes abreviados como as referências reais `efentradaspag_lancto`,
`efsaidaspag_lancto` e `efservicospag_lancto` encontradas no catálogo. Preparar
um complemento fixo exclusivamente de metadados das famílias fiscais
entradas/saídas/serviços, parcelas/pagamentos e vínculos, sem repetir o
inventário integral, selecionar valores de negócio, ler configuração
protegida, executar SQL arbitrário ou presumir semântica pelo nome da tabela.
Q-46 conserva amostras e conferência real antes de habilitar o adaptador.

## D-346 — Publicar títulos e complemento fiscal no CI padrão (12/11/2026)

Após a proposta concreta da implementação/testes de títulos e do complemento
de metadados fiscais, o responsável escolheu **“Autorizar branch pública e CI
padrão”**. Autoriza enviar esses arquivos genéricos, fixtures sintéticas e
documentação técnica ao repositório público existente, em branch técnica com
PR em rascunho, para validar PostgreSQL e Windows no CI padrão. Essa ampliação
é distinta dos quatro arquivos cobertos em D-342; não pedir a mesma autorização
novamente durante esta entrega.

Não enviar dados financeiros, credenciais, originais ou recibos privados.
Depois do CI exato e hash, disponibilizar o comando HTTPS do complemento
somente de metadados para a execução acompanhada no Windows. Não presume
merge/deploy, instalação de agente novo, coleta de valores ou escrita no ERP;
essas operações conservam seus próprios escopos e evidências.

## D-347 — Executar o complemento fiscal validado, sem liberar aplicação (12/11/2026)

Continuidade operacional autorizada em D-346: o CI43265387462 da fonte
fdbda60 aprovou a etapa específica de catálogo fiscal no Windows, com os
dez cenários positivos/negativos e saída correta. O arquivo do complemento
permanece idêntico por hash ao já exercitado, sem alteração no agente ou SQL
de negócio. Entregar seu comando HTTPS fixado por commit/SHA para a execução
local acompanhada enquanto a regressão/Docker do backend continuam no CI.
Essa prova específica basta para o diagnóstico independente de metadados;
não equivale a aprovar o CI inteiro, merge, deploy ou fonte financeira Q-46.

O controle AnyDesk falhou nesta sessão por nome e por bundle ID confirmado
na lista de aplicativos. Por isso o responsável executa o comando local e
retorna somente o JSON de catálogo; o executor identifica as tabelas e
interpreta o resultado, sem pedir ao usuário os nomes técnicos ou senhas.


## D-348 — Conferir cobertura fiscal e vínculos do piloto sem montantes (12/11/2026)

V-368 recebeu as chaves próprias e FKs do fluxo fiscal. Prosseguir na descoberta
Q-46 já atribuída ao executor, sob a consulta agregada D-323 e o recorte
212/conta8/setembro2026 de D-320/D-321/D-336, sem perguntar nomes técnicos ao
responsável. Preparar perfil fixo de contagens de parcelas com vencimento no
período, pagamentos no período e seus vínculos contábeis. Preservar códigos
brutos de tipo/origem/grupo, a chave completa de pagamento e a distinção
fili_lan→empresa fiscal versus codi_emp→empresa contábil.

Retornar apenas quantidades e códigos técnicos: ausência de parcela/nota,
sinal/nulidade dos campos monetários (comparação interna, sem devolver montante),
existência de vínculo contábil e com a conta8, e vínculo fora da competência ou
com outra empresa contábil. Não consultar participantes/documentos/históricos,
não produzir amostra financeira nem inferir principal, juros/desconto/retenção,
estorno ou conta pela coincidência de valor. Dois perfis completos idênticos,
limites de grupos/linhas/tempo/bytes e falha explícita sem truncamento.

Validar consultas em corpus sintético com casos adversariais de chaves/empresa,
e o executor PowerShell no Windows do CI padrão já autorizado em D-346.
Disponibilizar comando somente após prova exata e hash HTTPS. Não habilitar
adaptador, instalar agente, alterar DSN/parâmetros, gravar ERP ou declarar
homologação pelo perfil; exemplos semânticos e Q-47/D-73 mantêm provas próprias.


## V-370 — Componentes fiscais localizados em fontes oficiais (12/11/2026)

D-349: leitura estática dos conjuntos oficiais ligados às soluções
[Entradas6168](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=6168)
e [Saídas6169](https://suporte.dominioatendimento.com/central/faces/solucao.html?codigo=6169).
Downloads HTTPS concluídos sem contornar TLS; nenhuma macro, fórmula ou código
do fornecedor executado, nenhum conjunto importado no ERP.

Entradas:XML149966 bytes/SHAa8ac0ef1c27310e4e1f3c3ca7371eb316f8d9e573daeb417abdbe1ee81930c62.
Saídas:XML89664 bytes/SHA366c0508e9f48dbdb2fff5d0a7b1312e58b001b8b14ce1d91d3cb5010805400c,
extraído apenas esse membro do ZIP oficial. Definições relacionam explicitamente
coluna tipo_* fixa ao campo vpag_* de cada componente. Código9 é CRF em Entradas
e IRRF em Saídas; não existe legenda universal. Número de pagamento é dependente
entre normal e componentes. Nenhuma prova correspondente para Serviços ou códigos
não presentes; não inferir. Material e recorte factual privado em .tmp.

Isto é referência do fornecedor, ainda sem confronto com movimento real,
semântica de principal/líquido, retenção/estorno ou homologação da CONTAD.
Continua necessária a prova da fonte antes de coletar/normalizar valores Q-46.


## D-350 — Conferir títulos por lote e contas contábeis sem presumir associação (12/11/2026)

V-371 recebeu perfil real completo, duas leituras idênticas, com pagamentos
nas famílias Entradas/Saídas e nenhuma ligação direta à conta8. Isso não prova
inexistência de relação com o banco: no Razão multipartida, outra linha do
mesmo lote pode conter o efeito bancário. O executor continua a descoberta
Q-46 sob as contagens D-323/D-348 e o mesmo piloto212/8/setembro2026.

Preparar consulta fixa limitada para pagamento → vínculo → lançamento → lote
→ possíveis linhas bancárias. Preservar chaves completas, empresa contábil e
fiscal, plano da conta8 e multiplicidades. Apenas contagens/códigos técnicos:
referência direta versus mesmo lote, vários lotes/efeitos bancários, ausência
de lançamento/cabeçalho/lote, período externo e contas reduzidas brutas das
linhas vinculadas. Datas fora do período só para contagens internas de lotes
selecionados, sem montantes ou documentos; não ampliar recorte financeiro.
Não somar valor da baixa repetido pelo JOIN ou associar só por lote/data/valor.

A relação de lote é candidata estrutural, não confirmação de capacidade,
quitação, saldo ou conciliação. Fonte deve ter duas leituras idênticas,
limites/timeout e diagnóstico sem segredos. Exercitar SQL em dados sintéticos
adversariais e executor Windows no CI público D-346; somente após prova exata
e hash disponibilizar comando acompanhado. Sem novo agente, DSN, escrita ERP,
montantes, classificação ou exportação. Não repetir catálogo/perfil já recebidos.


Refinamento D-350 antes da correção: retorno real do complemento54ba2fb não
concluiu, em reading_saidas_account_shapes, RuntimeException sem SQLState.
Não atribuir automaticamente a causa a ODBC ou ao limite128, nem usar resultados
parciais não retornados. Acrescentar códigos estáticos por regra de recusa,
sem publicar mensagem do driver ou valor de coluna. A hipótese de mais formas
de contas é compatível com o recorte, mas ainda não está comprovada.

Ampliar somente o limite de agrupamentos de contas para1024, sempre TOP1025
para detectar excesso e sem truncamento. Preservar recorte/timeout/um milhão
de linhas e limite256 da cobertura. Transporte opcional gzip/base64/hash com
até4MiB descompactados, já usado no catálogo, evita texto grande no chat;
provar conjunto acima de128 e transporte no Windows antes do novo comando.
Não ampliar empresas, datas, colunas ou valores financeiros consultados.


## D-351 — Consultar referências já retidas e preservar ausência de vínculo bancário (12/11/2026)

V-374 concluiu o perfil revisado, com contagens coerentes com V-371 e nenhum
vínculo direto ou no lote à conta8/plano212. Não forçar associação dos títulos
a esse banco por nome, data, montante ou coincidência de código. Manter os
componentes sem confirmação bancária até prova própria; ausência nesse recorte
não é prova de inexistência de títulos/pagamentos em outras contas.

Antes de pedir outro comando ao operador, consultar os metadados/contas do
snapshot nativo já recebido e validado em D-338/V-361, mesmo piloto212/8/setembro,
com o seu hash e vínculo ao job. Leitura limitada ao catálogo retido no backend
CICA existente, em transação READ ONLY, sem nova consulta ao ERP, scan/carteira,
replay de importação, escrita ou segredo. Retornar apenas códigos/nomes/tipos
brutos de contas pertinentes, preservados privadamente; não emitir valores,
documentos/históricos ou classificar LedgerAccount por inferência.

A leitura serve à descoberta Q-28/Q-46 já autorizada em D-323, não é merge,
deploy, ampliação de fontes, custo/serviço novo ou homologação financeira.
Se as referências não estiverem no catálogo retido, registrar a falta e
preparar a menor evidência técnica ainda necessária, sem reaproveitar plano
de outra empresa/escritório ou repetir V-368/V-371/V-374.


## D-352 — Preparar captura fiscal privada para revisão, sem normalizar caixa (12/11/2026)

Continuidade de implementação D-344, após estrutura/contagens V-368/V-371/V-374.
Preparar contrato, consultas fixas e recepção privada da fotografia fiscal de
parcelas/pagamentos do piloto, reutilizando autenticação e protocolo de jobs
do agente oficial, com identidade/hashes/duas leituras completas. Não resolver
a lacuna de títulos só com diagnósticos; permitir revisão dos fatos originais
antes de traduzir valores em títulos normalizados/alocações.

Manter campos monetários como decimais literais de origem, chaves completas e
códigos brutos. Tipo1 não vira principal nem caixa por inferência; retenção,
zero, exclusão e estorno não são descartados/convertidos. Contas4/9 são nomes
brutos do catálogo retido; não aprovam natureza, trânsito ou vínculo bancário.
Recepção resulta somente em fonte privada aguardando revisão sem lançar,
conciliar, baixar ERP, aprovar LedgerAccount ou habilitar exportação.

Primeiro recorte é empresa212, setembro2026, com parcelas vencendo no período
ou referenciadas por pagamentos do período; pagamentos somente do período.
Não declarar cobertura vitalícia, saldo inicial/final, carteira inteira ou
vínculo dos títulos à conta8. A conta8 é contexto de comparação já existente.
Usar contagens de pagamentos e parcelas por vencimento já verificadas como
guardas; controlar também a união de parcelas sem truncamento. Fonte valida
chaves/pais/contagens, isolamento/revogação e replay, com limites de bytes/linhas.

Desenvolvimento/fixtures genéricas e CI seguem a branch/PR em rascunho D-346.
Não coletar valores, enfileirar job real, instalar novo agente ou implantar por
essa preparação: apresentar a candidata exata e seus testes antes da etapa
operacional que coleta a fonte para confronto semântico Q-46. Autorizações
de dados/publicação mantêm seus limites; nenhuma amostra ou aceite é presumido.


Refinamento técnico D-352: preparar candidata1.0.9/.NET10 e ensaio Windows de
upgrade1.0.8→1.0.9 preservando bytes DPAPI, identidade, DSN e serviço SYSTEM.
Oficial real continua1.0.8; pacote/CI não são instalação. Fonte bruta limitada
4.000.000 bytes, dentro do limite HTTP existente, e50.000 linhas por consulta,
sem truncamento. Filas não são criadas por padrão: comando administrativo mostra
prévia, requer referência e confirmação explícita de captura; papel/carteira/
contrato atuais são revalidados também na recepção. SQL e esquema incorporados
por hash no binário; nenhum SQL ou credencial é recebido da nuvem.


Refinamento D-352 após CI43284808251: Windows recusou seis testes na
conferência dos hashes das novas consultas, antes de qualquer ODBC. O checkout
Windows converteu LF para CRLF; contracts/titles ainda não tinha a regra EOL
explícita já existente para contracts/ledger. Fixar LF nessa família e nos
novos scripts de upgrade, sem mudar consulta, hash esperado ou reduzir a
conferência. Repetir CI Windows/pacote/upgrade exatos antes de disponibilizar
a candidata. Run anterior não é aprovado para distribuição.


Fechamento técnico D-352: fonte84a3190/CI43285420180 integral aprovada. A
árvore do merge de teste de5b160 é idêntica à fonte84a3190; MSI e recibos do
upgrade estão vinculados a esse merge. Preparados pacote genérico e imagem
local sobre a release84, sem alterar configuração/recursos ou coletar valores.
Próximo passo Q-46 é a captura original privada, que deixa de ser o diagnóstico
sem montantes até aqui executado. A fila também exige solicitante auditável;
a prévia encontrou somente a Proprietária já cadastrada. Confirmar essa
coleta/atribuição antes de enfileirar, sem atribuir o pedido a outra pessoa
apenas por seu cadastro estar ativo. A candidata e seus testes estão prontos
para essa confirmação; não reabrir a autorização de branch/CI de D-346.


## D-353 — Autorizar candidata1.0.9 e captura original pela Grazi (12/11/2026)

Após receber candidata/pacote/proposta concretos e CI43285420180 integral
aprovado, o responsável respondeu **“Autorizar operação e solicitação pela
Grazi”**. Autoriza publicação/upgrade na infraestrutura existente e uma captura
privada dos valores originais de parcelas, pagamentos e vínculos da empresa212,
setembro2026, registrando Grazi como solicitante autorizada. A fonte permanece
aguardando conferência semântica Q-46; não é normalização, vínculo bancário,
lançamento, baixa ERP, importação Q-47 ou aceite D-73.

Usar a fonte84a3190, árvore idêntica ao merge de teste de5b160, pacote/MSI
conferidos em V-376 e imagem714 arquivos sobre a release84, preservando
configuração/recursos/contratos/identidade/DSN. Publicar backend compatível,
verificar saúde/migrações/integridade/gates e distribuir pacote genérico por
HTTPS/hash no canal oficial existente. Nenhum recurso, custo ou serviço novo.

Acompanhar upgrade1.0.8→1.0.9 do oficial SVAPL02 sem novo pareamento. Conferir
bytes DPAPI/identidade/versão/ciclo saudável antes de enfileirar a captura;
revalidar papel/acesso/contrato atuais da Grazi. Escopo preparado mantém
empresa212/setembro e conta8 apenas como comparação. Duas leituras completas
idênticas, guarda de contagens e fonte privada/hash são obrigatórios. Não
publicar valores/originais/recibos privados no Git ou CI, nem enviá-los à IA.


Continuidade D-353/V-377: pacote1.0.9 e backend85 publicados e verificados;
prévia com a Grazi aprovada sem job. Atualização local do oficial ainda aguarda
JSON do operador após novo timeout AnyDesk. A autorização de coleta/atribuição
permanece válida; não perguntar de novo. Confirmar1.0.9 saudável e identidade
antes de enfileirar o escopo preparado, mantendo todos os gates semânticos.


Continuidade D-353 após retorno do operador (12/11/2026): JSON seguro confirma
SVAPL02/1.0.9, MSI exato de V-376, configuração protegida preservada, serviço
Running/Auto/LocalSystem, ready/fresh_status e sem reboot pendente, observado
às22:26:41.9101639UTC. A versão de origem deste comando já era1.0.9.0; o
retorno comprova o estado atual e a preservação nesta execução, sem afirmar
que ela realizou a primeira transição de1.0.8. Não reinstalar nem repetir
pareamento/DSN. Conferir oficial/heartbeat/contrato/acesso atuais no backend e
enfileirar o escopo privado já autorizado pela Grazi. Sem novo consentimento
ou normalização financeira por esse recebimento.


## D-354 — Preparar recorte técnico privado de exemplos Q-46 (12/11/2026)

V-378 recebeu a fonte fiscal original; continuar a conferência já autorizada
em D-353, preparando até oito exemplos distintos a partir do arquivo retido,
sem nova consulta ao ERP ou coleta de campos. Usar critérios estruturais e
comparações literais somente para localizar casos; soma do tipo1 menor/igual
a vlor não prova saldo, baixa parcial/total ou caixa. Ausências no recorte
não viram títulos abertos, exclusões ou estornos por inferência.

Produzir recorte técnico JSON legível, com a parcela, todos os seus componentes
e vínculos do recorte, hash/proveniência/limites e perguntas objetivas de Q-46.
Permanece privado na CICA, como documento comprobatório pelo armazenamento e
download autenticado existentes, com acesso atual da Grazi, idempotência e
auditoria. Original imutável; nenhum aceite é registrado por gerar o recorte.
Não criar outro renderizador PDF/XLSX, interface, serviço ou custo; decisões
D-109/D-110 e o serviço de relatórios continuam preservados.

Validação determinística com dados sintéticos antes da criação do recorte;
saída técnica do executor contém só contagens/hashes/identidade do artefato.
Não imprimir montantes, identificadores fiscais ou conteúdo do recorte no
chat/IA/Git/CI. Entregar apenas link autenticado para a conferência humana e
pedir respostas por caso/campo, mantendo os valores na CICA. Não repetir a
descoberta técnica ou pedir nomes de tabelas/menus ao responsável (D-345).


Continuidade D-354/V-378/V-379: captura real original concluída e sete exemplos
privados preparados. Pergunta Q-46 atual pede somente confrontar C01/retenções
e C02/juros no Domínio e informar caso/campo/resultado sem montantes. Não
repetir upgrade, coleta, autorização ou descoberta técnica. A resposta não
é presumida e não altera o arquivo original/resultado imutável do job, nem
libera escrituração/exportação ou aceite D-73 por inferência.


## D-355 — Adiar conferência no Domínio e continuar frentes independentes (12/11/2026)

Origem humana: responsável informou **“nao tenho acesso a dominio agora, é
possivel adiar essa parte?”**. Adiar somente o confronto humano de C01/C02
de Q-46, sem data presumida, lembrete automático ou pausa do projeto inteiro.
Não repetir essa solicitação enquanto o responsável não tiver acesso.
Captura/exemplos V-378/V-379 permanecem preservados; juros, retenções, saldo,
vínculo bancário e aceite não foram confirmados. Manter a tradução financeira
e os gates Q-46/Q-47/D-73 pendentes. Não renovar consulta/captura/upgrade.

Continuar implementação D-344 pelo tratamento técnico de mudanças entre
fontes fiscais retidas: comparação determinística de duas fotografias do
mesmo escritório/empresa/conta de comparação/período, com chaves completas,
hashes/contrato e autorização atual. Identificar registros novos, ausentes
ou com campos literais alterados; ausência no recorte não significa exclusão
na origem ou estorno. Comparação não classifica valores nem cria/desfaz
títulos, alocações, lançamentos ou decisões humanas.

Implementar módulo/comando administrativo usando a autorização operacional
de títulos existente, com resumo de contagens/hashes e detalhes técnicos
sem montantes ou identificadores fiscais em stdout. Provar mudanças, replay,
contaminação de escopo e integridade com fixtures sintéticas. Código/CI seguem
D-346; publicação compatível na infraestrutura existente segue D-323/D-353,
sem novos serviços/custos, fontes, identidade, DSN, coleta ERP ou alteração
de interface. As consultas e downloads existentes conservam suas regras.

## D-364 — Priorizar a operação da cliente na carteira e no relatório (16/11/2026)

Origem: responsável instruiu continuar a implementação, principalmente nos
pontos que ajudam o uso da cliente. Retoma D-360/D-363 e Q-28/etapas09/11/12.
Implementar em checkout isolado da release92 uma carteira de conciliação
por empresa, conta e competência, incluindo empresas sem contas/fontes.
Usar dados já persistidos, distinguir ausência, processamento e arquivos
disponíveis; contagens não aprovam cobertura, banco ou conciliação.
Acesso deve respeitar empresa E módulo, inclusive relatórios e conferência;
suporte mantém o escopo explícito já autorizado. Não criar contas por inferência.

Preservar a competência entre carteira, conferência, revisão e relatório,
com filtros inválidos explícitos sem ampliar o recorte. Oferecer relatório
legível/imprimível, valores em reais, identificação da empresa/conta, histórico
e pendências de banco e Razão. Manter CSV técnico compatível, saldos ausentes
como desconhecidos e avisos de cobertura/aceite. Leitura não confirma nada.
Orientar a cliente aos cadastros/importação existentes com contexto preenchido;
nenhuma coleta real, arquivo ou decisão humana será criado pelo executor.

Aplicar UI/UX Pro Max local, diretrizes web atuais, consulta Watermelon e
pesquisa oficial de produto, preservando tokens/fontes/componentes CICA.
Validar desktop/mobile/paisagem, temas, teclado, erro/vazio, permissões e
percurso com Playwright e dados sintéticos. Pesquisa não autoriza instalar
dependências, comprar serviços ou copiar interfaces incompatíveis com Django.
D-323/D-346 autorizam CI e publicação compatível após árvore exata aprovada,
mesmas máquinas/capacidade, legado excluído, integridade das fontes/decisões
conferida. Sem MSI, nova IA, nova fonte financeira, agenda paga, backup pago,
mensagens ou importação Domínio. Q-46/D-73 e Q-47/C01/C02 adiados preservados.

## D-365 — Cadastrar contas comprovadas e organizar vínculos pendentes CONTAD (16/11/2026)

Origem: responsável instruiu avançar no cadastro das contas das demais
empresas usando dados já disponíveis, finalizar o possível e separar os
vínculos que precisam de validação da cliente, com prioridade à conclusão.
Retoma Q-28/PC-19 e etapas09/12, sobre a release93; supera a limitação anterior
de não iniciar cadastros, sem transformar dados ausentes em fatos.

Cruzar fontes privadas retidas e cadastros atuais, conferir hashes/empresa/
plano/conta e revisões já registradas. Criar somente os campos comprovados,
com origem e idempotência; manter candidatos ou cadastros incompletos em
revisão explícita, sem habilitar coleta/importação ou simular conta bancária.
Conta operacional exige referência bancária própria e vínculo comprovado.
Código contábil, configuração de conciliação, nome ou flags A/A não substituem
banco/agência/conta, natureza, direção ou aprovação humana ausentes. Preservar
piloto, contas existentes, documentos, decisões e todos os dados anteriores.

A separação deve ficar acionável no fluxo existente: dados conhecidos
preenchidos, pendências por empresa/conta e validação da cliente limitada ao
que realmente falta; não criar ficha ou perguntas concorrentes. Reaproveitar
os casos C01–C43 e a matriz146 existentes. Não atribuir revisão/aceite à
cliente nem usar sua identidade como autora de execução técnica delegada.
Sem novas consultasERP, valores, IA, custos, MSI, mensagens ou importação
Domínio. Q-46/D-73 e Q-47/C01/C02 adiados mantêm seus critérios próprios.

Se houver lacuna de persistência/interface para candidatos, implementar
a menor extensão em checkout isolado da árvore publicada, com controle de
acesso empresa E módulo, proveniência e proteção contra ativação incompleta.
Aplicar requisitos UI/UX e QA se houver interface. CI e publicação compatível
seguem D-323/D-346, após árvore exata aprovada, mesmas máquinas/capacidade e
legado excluído. Operação de cadastro deverá ter prévia concreta, validação
de escopo, recibo e comparação dos grupos de dados antes/depois; apenas os
novos cadastros/evidências autorizados podem mudar. Atualizar os registros
canônicos e checklists com o resultado real, sem declarar sistema concluído
enquanto houver dependência operacional efetiva.

Refinamento D-365 após confronto das fontes:43 triplas empresa/plano/conta
comprovadas em11 empresas, sem banco/referência/direção/nomes ou revisão
preenchidos;0 novas contas bancárias completas disponíveis. A ordem C01–C43
da ficha coincide com a ordenação numérica e será preservada. Persistir em
ReconciliationAccountCandidate, separado dos cadastros operacionais, pois
FinancialAccount inativa só admite uma referência vazia por empresa e sua
ativação atual não representa revisão. Importar só pré-cadastros comprovados,
sem nome bancário fictício, LedgerAccount ativo ou escopo de coleta.

Cliente terá lista/detalhe no CICA, com dados de origem e faltantes. Vincular
exige conta/banco/referência/direção e evidência, além de confirmar associação,
plano e atividade para lançamentos; criação operacional ocorre somente pela
ação humana explícita. Conflitos com cadastros existentes não serão
sobrescritos. Descartar como não bancária exige motivo e preserva auditoria.
Direção e revisão não substituem contagens mensais/escopos de coleta.

UI/UX Pro Max aplicado a labels, erros, foco, legibilidade e retorno, mantendo
identidade CICA; a sugestão genérica de landing/gradiente/fonte foi descartada.
Watermelon Form e diretrizes Vercel consultados; referência oficial QuickBooks
orienta organização de cadastro/conta sem copiar dados, flags ou semântica
para CONTAD. Xero não acessível nesta consulta. Não instalar bibliotecas novas.

Complemento operacional D-365: a decisão humana “Não utilizar esta conta”
aceita motivo explícito (por exemplo, vínculo incorreto ou conta encerrada),
sem rotular automaticamente a candidata como não bancária. A interface mantém
empresa/plano/código como identificadores literais, sem separador de milhares.
A migração0083 é aditiva. Antes da publicação, ensaiar sua execução padrão
Django sobre a imagem93 com módulo temporário de migrações e os dois aliases;
produção só após CI integral, plano restrito à0083 e endpoints conferidos.
Pode executar a migração validada na máquina web existente, sem substituir
fontes do runtime nem criar recursos, aplicando URLs diretas como config.release.
O roteador mantém tabelas hub somente no default, com recorder em ambos aliases.


## D-366 — Fechar bloqueios técnicos do uso da conciliação (16/11/2026)

Origem: após a distinção entre etapa publicada e sistema incompleto, o
responsável instruiu finalizar imediatamente. Retoma D-356/D-365 e PC-19,
etapas09/11/12. Finalizar os bloqueios de software comprovados no percurso
realista de uma empresa nova, com dados sintéticos, e publicar a correção
compatível conforme D-323/D-346. Não substituir essa execução por novo plano
ou considerar preenchimento de rascunhos como operação financeira concluída.
Preservar a release94 e todos os dados/decisões, fontes e alterações locais.

Auditoria reproduziu: (1) cadastro manual permite vínculo incompleto, marca
base pronta e não oferece edição; (2) revisão de candidata vinculada ou
rejeitada não tem correção humana com histórico; (3) Importar Razão aceita
arquivo genérico que cria movimentos comuns mas não o Razão independente,
e não apresenta modelo nem contas faltantes; (4) lease20min + varredura15min
permite retomada após20–35min, incompatível com o objetivo D-73 de15min.

Implementar edição auditada de cadastros e correção explícita de revisão,
com motivo, nova prova e preservação da revisão anterior. Identidade/vínculo
já usados por fontes, lançamentos ou coleta não serão trocados silenciosamente;
revalidar escopo, estado e concorrência. Não apagar histórico ou registros
financeiros para permitir uma correção. Prontidão deve exigir cadastro
completo e ações devem conservar a empresa/conta selecionadas.

Separar no envio o propósito Razão independente do formato genérico existente:
modelo e instrução acessíveis, validação prévia, identificação das contas do
plano faltantes, nenhuma promoção de PDF/CSV genérico a partidas completas.
Preservar contratos existentes, valores/direções explícitos e atomicidade.
Não inventar nomes, contrapartidas, banco ou fontes. As134 empresas podem
cadastrar manualmente dados comprovados; isso não cria seus dados ausentes.

Corrigir recuperação de processamento ativo respeitando o hard limit atual,
concorrência, tokens e retomada sem duplicação. Preservar D-210: não aumentar
varreduras ociosas ou alterar globalmente a agenda para manter Neon acordado.
Ensaio de queda deve distinguir mecanismo técnico de RPO/restore reais.

Aplicar UI/UX Pro Max, Watermelon/diretrizes/pesquisa já consultadas e QA
Playwright com casos sintéticos, sem disputar o navegador em uso. Código e
CI em checkout isolado, dados reais fora do Git; publicação somente após
árvore exata aprovada, mesmas máquinas/capacidade e legado intacto/parado.
Dados adicionais serão buscados somente nas fontes já disponíveis/autorizadas.
Não há liberação de novas consultasERP/valores, IA/custos/recursos, mensagens,
exportação Domínio ou aceite humano por esta ordem. Q-28/Q-46/D-73 e os
adiados Q-47/C01/C02 mantêm evidência própria; qualquer bloqueio restante
deve ser concreto, separado do trabalho técnico efetivamente finalizado.


Refinamento D-366: preservar cada revisão anterior de candidata em campo
aditivo review_history; correção/reabertura exige motivo, revisão concorrente
válida e nova evidência antes de ativar. Identidade já utilizada fica protegida.
Retomada ativa: hard limit300s/soft270s, lease360s e watchdog por token antes
do processamento; falha de publicação não inicia escrita. Startup/reentrega
rearmam recuperação e CAS protege conclusão/leases novas. Agenda ociosa15min
preservada. Janela aproximada de seis minutos depende de worker, Redis, banco
e capacidade da fila disponíveis; não comprova recuperação operacional/RPO.

Complemento D-366: histórico privado JSON também em FinancialAccount, na
mesma migração0084, para preservar nome/identidade anteriores, autor e motivo.
AuditEvent mantém apenas campos alterados, hashes e contagem; não contornar
a política que exclui nomes dos metadados gerais de auditoria.

Compatibilidade da0084: manter db_default=[] nos dois históricos JSON, além
do default da aplicação, para que INSERT do runtime94 continue válido entre
migração aditiva e atualização das máquinas. Ensaiar escrita pelo modelo antigo.

Complemento D-366: preservar ativação/desativação de conta vinculada por meio
da edição auditada (motivo, token e histórico), mantendo nome/identidade/plano
somente leitura nessa tela. A revisão bancária/evidência permanece intacta;
identidade segue corrigível exclusivamente no vínculo ainda sem uso.


## D-367 — Títulos e baixas utilizáveis pela cliente (16/11/2026)

Origem: o responsável instruiu concluir tudo que depende do desenvolvimento,
começando por títulos/baixas e separando somente dados ou validações realmente
dependentes da cliente. Backup não é prioridade desta rodada e não bloqueará
o avanço do uso. Retoma D-323/D-346/D-356 após a publicação95/D-366.

Auditar e concluir o percurso pela interface sobre os contratos/serviços já
existentes: consultar fontes retidas, revisar explicitamente sua tradução,
importar títulos revisados, conferir baixas e suas alocações, desfazer decisões
e consultar histórico/relatório conforme o escopo comprovado. Escolhas de
semântica, componentes, saldo/cobertura, vínculo bancário e evidência permanecem
humanas; nenhum código bruto, igualdade de valor ou ausência vira aprovação.
Não exigir da cliente edição de JSON/CLI se uma interface puder concluir a
operação com os mesmos controles. Preservar segregação por empresa/escritório,
acesso vigente, concorrência, integridade e idempotência.

Implementar em checkout isolado a partir da versão95 e validar com dados
sintéticos, testes adequados e Playwright. Aplicar UI/UX Pro Max, Watermelon,
pesquisa de produto e diretrizes de interface, mantendo o padrão CICA. Dados
financeiros reais e recibos privados ficam fora do Git, CI e conteúdo enviado
a modelos. Publicação compatível nas mesmas máquinas/capacidade após CI da
árvore exata conforme autorização D-323/D-346; legado permanece parado.

Q-28/Q-46 mantêm apenas comprovações reais ainda necessárias. Q-47/C01/C02
continuam adiados, sem nova pergunta por rotina. Não autoriza terceira chamada
IA, novos custos/recursos, nova captura financeira ERP por inferência, mensagens
ou aceite humano. Atualizar controles existentes com o que foi realmente
entregue e pendências concretas; não declarar a carteira inteira concluída por
haver código pronto.

Refinamento D-367: a revisão guiada da captura retida será feita por parcela,
com publicação cumulativa e explícita. Cada publicação preserva as demais
parcelas da fotografia vigente íntegra e substitui somente a parcela revisada,
com vínculo imutável à fotografia anterior e à captura/evidência atual. Token
de revisão vincula ator, conta, fonte e revisão vigente; mudanças concorrentes
exigem nova leitura. Fonte anterior à posição vigente não a substitui. Nenhuma
ausência é interpretada como exclusão; a cobertura continua incompleta e os
saldos desconhecidos. Correção incompatível com alocações confirmadas exige
desfazimento humano prévio. Catálogo/prévia mostram capacidade global já
utilizada, não somente a capacidade do pedido atual. A interface confirma
alocações de baixas existentes; não executa pagamentos nem grava no ERP.

Complemento D-367: disponibilizar também a revisão das sugestões DE-PARA já
respondidas e retidas. A tela usa exclusivamente review-packet/review, com
contas ativas/analíticas conferidas, histórico explícito, token concorrente e
criação de rascunhos idempotentes. A ativação continua humana na configuração
existente. Fonte nativa sem plano aprovado aponta para o cadastro/revisão do
plano; não cria contas nem assume permissões de lançamento. Esta tela não
prepara ou gera chamadas externas e mantém a política IA desligada. Consulta
de títulos normalizados/histórico permite auditor com acesso vigente à mesma
empresa e módulo; escrita continua restrita aos papéis operacionais atuais.

Refinamento de integridade D-367: o ensaio A→A'→A demonstrou que a
deduplicação devolve a fotografia antiga sem torná-la vigente. Corrigir o
problema técnico nesta rodada com seleção vigente explícita e auditada na
conta (FK opcional/aditiva, preservando INSERT do runtime anterior). Unificar
a seleção vigente nos serviços, catálogo e tradução. Importação inédita segue
a posição vigente; reenvio não reativa silenciosamente uma fotografia antiga.
A restauração de fotografia idêntica anterior só ocorre após prévia humana
explícita, token vigente, mesmo escopo e posição compatível, mantendo todas
as fotografias/decisões imutáveis e bloqueando alterações de baixas alocadas.
Não alterar a data da fonte nem apagar dados para contornar a deduplicação.
Ensaiar migração/compatibilidade e aplicar a mesma validação das duas bases
e máquinas já autorizadas antes da publicação.

Complemento D-367: a ativação de regra existente deve revalidar sob trava da
empresa o acesso e as contas contábeis ativas/analíticas referenciadas. Gravação
da ativação e auditoria serão atômicas; mudança posterior ao rascunho exige
correção humana. A desativação permanece disponível. Não transformar sugestão
em regra ativa automaticamente nem usar plano bruto como aprovação.

## D-368 — Coleta do Razão pela cliente na tela (16/11/2026)

Origem: pedido explícito para implementar e publicar o percurso em que a
cliente anexa extrato, escolhe empresa, conta e período e busca o Razão direto
do Domínio, sem intervenção técnica. Corrige a lacuna identificada após
V-406; retoma etapas 03/09/11/12 e D-323/D-363.

Implementar solicitação autenticada, acompanhamento e retomada pela interface,
com integração ao upload e à conferência. Reutilizar o agente oficial e a
leitura das fontes já comprovadas, sem escrita ERP, novo pareamento ou envio
de SQL arbitrário. A cliente não deve precisar de comandos, arquivos JSON,
contagens técnicas prévias ou acionamento por desenvolvedor. Empresa, conta
e período selecionados delimitam a coleta; vínculos ainda não comprovados
continuam exigindo revisão explícita, com orientação acionável na tela.

Preservar isolamento por escritório/empresa/módulo, autoria, integridade,
limites, consistência de leitura, reenvio, histórico e decisões existentes.
Não copiar contagens de um período para outro, inferir banco/plano/filial ou
transformar igualdade de valores em aprovação contábil. Inspecionar contrato
e agente antes de fixar a estratégia de contagem/atualização; registrar o
refinamento nesta decisão antes de executar seu comportamento dependente.

Desenvolver em checkout isolado da release 96, preservar alterações locais,
validar com dados sintéticos e Playwright e publicar após CI da árvore exata
no ambiente/capacidade existentes. O pedido autoriza a publicação do fluxo
de coleta solicitado; não autoriza custos novos, IA extra, mensagens, escrita
contábil no ERP ou homologação humana. Fontes privadas ficam fora do Git/CI.
Backup permanece fora da prioridade; Q-47/C01/C02 continuam adiados.


Refinamento D-368 — contagem pela fonte e atualização compatível.
O agente 1.0.10 exige expected_* antes da coleta e não consegue executar a
jornada autônoma. Evoluir para protocolo/capability v2, mantendo os bytes das
três consultas SQL já validadas e o protocolo v1 para trabalhos antigos. A
solicitação v2 contém apenas vínculo revisado, competência mensal e UUID da
coleta; não recebe contagens humanas. O agente calcula contagens a partir de
duas leituras completas idênticas, e o backend as reconfere independentemente,
incluindo soma dos lotes, catálogo, limites, partidas e balanceamento. Agente
antigo não recebe trabalho v2; atualização compatível preserva identidade,
DPAPI e DSN e será publicada no canal existente após CI/hash. O pedido atual
de implementar/publicar a jornada cobre essa evolução necessária do agente.

Reenvio do mesmo UUID é idempotente; nova atualização explícita cria outra
coleta e preserva as fontes anteriores. Novos lotes podem ser acrescentados;
lotes alterados ou ausentes no recorte anteriormente importado exigem revisão,
sem exclusão ou sobrescrita de confirmações. A tela deve distinguir fila,
leitura, ausência de lançamentos, dados recebidos e revisão pendente; nenhuma
pendência vira sucesso. O período será a competência mensal já suportada,
desde setembro/2026, sem ampliar a leitura por uma data inválida.


Refinamento D-368 — vínculo e acompanhamento. Guardar vínculo próprio de
coleta, auditado e separado das contagens, com plano, filial e direção
explicitamente revisados. Manter o código reduzido numérico do Domínio
coerente com FinancialAccount.ledger_code; não converter classificação ou
código livre silenciosamente. Reutilizar escopo importado anterior somente
após comprovar integridade/mesma conta e preservar a proveniência, inclusive
a autoria ausente no legado; pedido novo tem sua própria autoria. Registrar
UUID do pedido, revisão do vínculo, fonte bancária opcional, entrega real
ao agente e capability observada com defaults aditivos compatíveis. Estado
de leitura não será inferido apenas por heartbeat.


Refinamento D-368 — prova da atualização: o estado local fresco
source_review_required não será apagado nem tratado como falha do instalador
quando versão, serviço LocalSystem e bytes DPAPI estiverem corretos. O recibo
de atualização o distinguirá de ready; verificação no backend e revisão da
fonte continuam necessárias. Falha de configuração/transporte ou reboot
pendente não será marcada como ciclo concluído.


Refinamento D-368 — canal de atualização: após conferir o MSI 1.0.11 do CI
exato e publicá-lo na release oficial agent-v1.0.11, configurar somente
EDGE_AGENT_LATEST_VERSION e EDGE_AGENT_INSTALLER_URL no ambiente existente
para que console e heartbeat apontem o pacote efetivamente publicado. Não
alterar capacidade, políticas de IA, pareamento, DSN ou demais configurações.
A nova versão instalada e a capability real devem ser observadas antes de
declarar a coleta autônoma operacional no servidor da cliente.

Refinamento D-368 — cadastro mínimo: um vínculo humano novo exige código do banco, referência bancária e código reduzido numérico coerente, além da revisão explícita do plano/filial/direção. Não exigir novo LedgerAccount para reutilizar o escopo nativo comprovado: o catálogo da própria coleta verifica a conta analítica. O legado importado íntegro mantém sua proveniência e não recebe um revisor fictício.

Refinamento D-368 — acesso em16/11/2026: o responsável informou que hoje não tem acesso ao SVAPL02 e pediu a lista das pendências reais para uso da cliente. Prosseguir com publicação do backend/pacote autorizados e registrar a atualização do agente como pendência técnica de acesso; não afirmar instalação nem autonomia real antes da prova. Não repetir pedido de acesso hoje. Separar dados/validações humanas, uso assistido já realizado e critérios de contrato adiados. Backup permanece fora da prioridade de uso.


## D-369 — Coleta de títulos e baixas da carteira pela tela (16/11/2026)

Origem: pedido explícito para implementar e publicar a coleta de títulos e baixas de todas as empresas e períodos pela interface, concluindo o trabalho possível sem acesso ao servidor. Amplia D-367/D-368 nas etapas03/09/11/12 e Q-28/Q-46. Publicação de backend e pacote compatível no ambiente/capacidade existentes está autorizada, após validação da árvore exata. Acesso ao SVAPL02 permanece indisponível hoje; não pedir novamente nem afirmar instalação/prova ERP real.

Remover a dependência do piloto e de contagens/comandos humanos. Expor seleção de empresas autorizadas e competências, acompanhamento, retomada e acesso às fontes recebidas/revisão existente. A coleta fiscal pertence à empresa; conta bancária não deve ser inferida a partir de título, baixa ou igualdade de valor. Inspecionar os consumidores atuais antes de fixar representação da coleta e integração à revisão por conta. Contagens vêm da própria fonte, com dupla leitura consistente e conferência independente; preservar SQL fixo comprovado, protocolo legado, integridade, limites, isolamento/autoria, idempotência, fontes e decisões imutáveis. Registrar refinamentos antes da execução dependente.

“Títulos/baixas recebidos” não significa saldo completo, semântica aprovada, quitação, vínculo bancário ou lançamento no ERP. Não ativar regras/IA nem alterar confirmações existentes automaticamente. Dados privados ficam fora do Git/CI. Nenhuma consulta financeira nova no ERP sem a atualização/prova futura do agente. O pacote deverá reunir as funções de Razão e títulos para uma atualização posterior única, preservando DPAPI/DSN/identidade. Q-47/C01/C02 e demais validações humanas mantêm os adiamentos próprios; backup não é prioridade.

Refinamento D-369 — contrato, carteira e revisão. Adotar envelope dominio-title-snapshot-v2 com capture_id, company_code e início/fim exclusivo mensal; manter bytes SQL/manifestv1 e compatibilidade do legado. V2 elimina comparison_bank_account_code e expected_counts. Controle da fonte e duas leituras completas iguais calculam contagens; servidor reconfere chaves, linhas, cobertura e limites. Capability company_scope+automatic_counts é autenticada e explícita; agente antigo não recebev2. Competências válidas0001-01 a9998-12, sem corte do piloto; DATE do SQL Anywhere documenta0001–9999, e fim exclusivo permanece representável em Python/.NET.

Captura bruta por empresa não exige conta bancária. Acrescentar company opcional à captura legada, permitir financial_account nula parav2 e preservar a relação dos jobs antigos; fonte nova tem empresa e nenhuma conta inferida. Acrescentar request_key/batch_key/claimed_at e capability/observação do agente com migrações aditivas/defaults compatíveis. Prévia explícita do lote empresa×competência, limite2000 pedidos por confirmação, sem corte silencioso;146empresas×12meses cabem. Nonce idempotente e chave derivada por empresa/mês, revisão de acesso/código da empresa na confirmação e entrega/recepção. Lote alterado não reutiliza nonce; atualização nova cria fonte própria e preserva história. Verificar custo do lote grande em PostgreSQL, evitando consultas repetidas desnecessárias.

Abrir fonte por empresa/competência funciona sem conta. Revisão/normalização financeira exige seleção explícita de uma conta da mesma empresa e validação humana por parcela/componente. Adaptar leitores/comparador/tradução parav1/v2 sem alterar originais. Impedir capacidade duplicada da mesma baixa nativa entre contas por empresa+identidade da origem, com trava/rechecagem na confirmação; não deduzir associação bancária. Manter saldos/cobertura desconhecidos e fonte recebida separada de revisão financeira concluída.

Pacote1.0.12 reúne Razão e títulos; testar upgrade direto de1.0.10 e de1.0.11 preservando DPAPI/DSN/identidade. Publicar artefato exato aprovado e atualizar somente os dois parâmetros já existentes do canal de atualização. Instalação e prova real no SVAPL02 continuam pendências técnicas de acesso, não dependência de aprovação contábil da cliente.

Refinamento D-369 — compatibilidade e capacidade bancária. A inspeção do runtime97 mostrou que tornar financial_account nula na tabela legada quebraria seu consumidor em rollback. Substituir essa proposta por nova CompanyTitleCollection com company obrigatório e protocolo v2; manter NativeTitleCollection e jobs v1 intactos. Capability nova continua aditiva no agente. Intake/histórico/leitores novos atendem as duas tabelas com identidade inequívoca, acesso atual e mesma preservação das fontes.

A mesma baixa pode envolver contas diferentes; não impor vínculo exclusivo por parcela como atalho. Implementar proveniência nativa durável por empresa+referências de origem da baixa, vinculada às interpretações normalizadas, e capacidade global nas alocações entre contas. Mesma interpretação/mesmas referências compartilham capacidade; conjuntos sobrepostos ou interpretação conflitante com alocações existentes exigem revisão/desfazimento humano, sem inventar rateio de componentes. Prévia, confirmação e relatório devem refletir a capacidade já consumida, sob trava de empresa, preservando IDs/contratos e alocações legados. Validar capacidade/corrida entre contas e isolamento entre empresas.


**D-369 — integridade da interpretação no mesmo lote:** a revisão final reproduziu duas interpretações parciais conflitantes do mesmo evento fiscal entrando juntas antes de existir alocação ativa. A regra de não inventar divisão de componentes também vale dentro da própria revisão/lote: cada evento nativo (família/parcela/data/número) deve conservar seu grupo completo, e snapshots conflitantes são recusados. Isso não impede alocar parcialmente o caixa de um evento íntegro entre contas distintas; a capacidade total compartilhada permanece a mesma. Correção e regressão precedem o congelamento/publicação.


## D-370 — Análise de prontidão para testes da cliente em 17/11/2026

Origem: pedido de análise completa do projeto e verificação da possibilidade de
entrega hoje para testes. Escopo desta rodada: auditoria documental e técnica,
inspeção da fonte correspondente à release98, testes locais sintéticos e
consolidação do parecer nos registros existentes. Distinguir início de testes
do piloto, autonomia de novas coletas, conclusão do contrato CONTAD (D-301/302)
e conclusão da suíte; manter os IDs Q/PC existentes.

Preservar o checkout principal com suas alterações anteriores e os demais
worktrees. Leituras operacionais já autorizadas em D-323/D-346 podem subsidiar
a análise; não ampliar consultas financeiras ERP, criar pedidos, decisões ou
dados em produção. Esta análise não solicita nova instalação, publicação,
mensagem, consumo IA ou aceite contábil. Evidência de16/11 será identificada
como histórica se não houver nova observação. A indisponibilidade de acesso
informada em16/11 não será afirmada como fato novo de17/11. Q-47/C01/C02
continuam adiados; backup permanece fora da prioridade do início dos testes,
sem encerrar o critério de recuperação de D-73.


## D-371 — Corrigir, validar e publicar para testes da cliente (17/11/2026)

Origem: após V-409, o responsável instruiu corrigir todos os defeitos possíveis,
validar e publicar a correção para testes hoje. Autoriza implementação e
publicação das correções do percurso CONTAD nas etapas 03/09/11/12, em checkout
isolado da release 98/main correspondente, preservando alterações anteriores.
Corrigir o histórico do Razão e investigar os percursos relacionados; ampliar
somente defeitos concretos reproduzidos, sem substituir revisão contábil ou
homologação por implementação. Registrar refinamentos antes do comportamento
novo dependente, incluindo eventual melhoria da cadência do agente.

Validar regressões pertinentes, concorrência, isolamento, idempotência e QA
Playwright com dados sintéticos; aplicar padrões UI/UX existentes e diretrizes
de interface, sem redesenhar o produto. Congelar fonte exata, publicar código/CI
e só então backend e eventual pacote compatível no ambiente e capacidade já
existentes. Preservar configurações, segredos, dados, fontes, decisões e legado
parado; verificar hashes, saúde, compatibilidade e dados antes/depois. O pedido
atual fornece autorização de publicação, sem nova confirmação por rotina.

A atualização do agente real mantém identidade/DSN/DPAPI e exige prova própria;
acesso Windows ainda não observado nesta rodada. Não afirmar instalação ou
coleta real sem evidência. Não iniciar novas consultas financeiras ERP, revisar
contas/fontes em nome da cliente, ativar regras/IA, mudar preços/recursos, enviar
mensagens ou efetuar importação contábil por inferência. Q-47/C01/C02 continuam
adiados e backup fora da prioridade do início dos testes. Q-28/Q-46/D-73 mantêm
suas evidências humanas/operacionais; nenhum bloqueio documentado vira aceite.


Refinamento D-371 — histórico e consulta de estado. Filtrar solicitações do
Razão pela competência no banco antes de paginar 20 por página, sem descartar
histórico. Paginar separadamente os extratos recebidos da mesma conta (o corte
atual de 20 também impede descobrir fontes anteriores), com links nativos,
totais e estado na URL. Preservar empresa/conta/competência/fonte e as páginas
independentes no retorno e retomada; página inválida não amplia a consulta.
O polling usa somente o contexto necessário ao pedido consultado, sem carregar
20 históricos para obter a revisão do vínculo. Isolamento e revisão corrente
continuam obrigatórios. Não inferir período/conteúdo de fonte bancária.

Refinamento D-371 — cadência ativa do agente. Publicar pacote compatível
1.0.13, preservando SQL, contratos, escopos, identidade, DSN e DPAPI. Distinguir
job realmente recebido/processado de revisão pendente sem novo trabalho.
Drenar sequencialmente pares Razão→títulos enquanto houver pedidos existentes.
Renovar o controle autenticado e reavaliar configuração/collectionEnabled/
revogação antes de cada par; verificar cancelamento antes de cada job.
Sincronizar novamente a carteira ao atingir quatro pares ou 30 segundos,
com o orçamento verificado ao terminar cada par, sem interromper uma leitura
válida nem suprimir títulos quando o Razão ultrapassar esse tempo.
Após bloco com trabalho, o próximo ciclo pode ser imediato. Ociosidade mantém
um minuto e falha conserva o backoff; revisão pendente sem job não gera loop
ativo. Sem paralelismo ODBC ou criação automática de pedidos. Validar limites,
justiça entre tipos, falha, cancelamento e revogação com transporte sintético.
Testar instalação limpa e upgrades diretos das versões 1.0.10/11/12, mantendo
os atualizadores e recibos históricos intactos. O pacote não comprova instalação
real e não autoriza consulta financeira nova por si.


Refinamento D-371 — falha no acompanhamento do Razão. O polling atual pode
manter estado antigo sem avisar quando HTTP/JSON falha. Corrigir com timeout de
10 segundos, aviso acessível de falha/pausa e ação explícita “Atualizar situação”,
preservando os dados e ações anteriores. Manter intervalo de 10 segundos e
limite de 60 rodadas, sem requisições concorrentes duplicadas ou retomada de
coleta por GET; comprovar erro503/timeout, recuperação e teclado no navegador.


Refinamento D-371 — diagnóstico da fila ativa e atualização. A continuação
imediata pode tornar o estado saudável breve demais para o atualizador observar.
Acrescentar ao diagnóstico local o último ciclo concluído e seu horário,
preservados apenas durante synchronizing do mesmo processo/controle válido;
limpar em erro, espera de ativação ou configuração ausente/inválida. O
atualizador 1.0.13 só aceita synchronizing quando houver prova de ciclo saudável
posterior ao início da atualização, com versão/configuração/serviço esperados;
prova antiga ou erro nunca satisfaz a conclusão. Preservar source_review_required
e backend_verification_required; isso não comprova nova coleta ou revisão
contábil. Validar positivo, prova antiga, erro e reinício em cenários sintéticos.


Refinamento D-371 — retomada após timeout do agente. A exceção de timeout do
HttpClient pode ser TaskCanceledException sem cancelamento do serviço; o filtro
atual deixa escapar toda OperationCanceledException. Tratar timeout sem token
de parada como falha transitória com o backoff existente e diagnóstico limpo;
propagar cancelamento real do serviço imediatamente. Testar ambos os casos com
transporte/controle sintéticos, sem ampliar tentativas ou consultas reais.
A revisão também confirmou perda da seleção do extrato ao salvar o vínculo;
preservar bank_source já validado no formulário/retorno, sob o mesmo escopo.


<!-- D371-V410-PUBLISHED-2026-11-17 -->
**Fechamento D-371/V-410 —17/11/2026:**

**17/11/2026 — D-371/V-410: correções publicadas para testes, release99.**
[PR28](https://github.com/Mewstacks/CicaContabil/pull/28), main`b237e924` e [CI44086070065](https://github.com/Mewstacks/CicaContabil/actions/runs/44086070065) aprovados; head`1c9935745b45855c8c13e63e38d038a52a3beafa`, árvore exata`36f15b49e60a4c9a3b6208405d484019a1c5be19`. Backend797 arquivos/SHA`55585d53bb9812094edebc098201ae093928d5af0e674798b9cdfaaaf59645d0`, saúde/worker/assets e15 grupos de dados preservados conferidos. Agente1.0.13 [publicado](https://github.com/Mewstacks/CicaContabil/releases/tag/agent-v1.0.13), com instalação limpa e upgrades 1.0.10/11/12 aprovados no Windows sintético.

CI integral: 3072 SQLite/54 skips, 3124 PostgreSQL/2 skips; 181/181 subtestes, respectivamente; 179 testes Windows aprovados.

**SVAPL02 atualizado em17/11/2026:** recibo do atualizador fornecido pelo responsável confirma1.0.10→1.0.13 às10:17BRT, MSIexit0, configuração protegida preservada, serviço Running/Auto/LocalSystem e ciclo recente, sem reinício pendente. Conferência independente no backend autenticado às10:17/10:19BRT confirma o mesmo agente oficial, Razão/títulos online, automatic_counts=true em ambos, portfolio_scope=true no Razão e company_scope=true nos títulos. Instalação/conexão/capacidades estão comprovadas; a primeira nova coleta financeira pela tela continua sem prova. source_review_required corresponde ao título legado já capturado aguardando revisão; fonte e decisões anteriores permanecem preservadas.

Publicação técnica para testes; não é homologação contábil, aceite contratual ou conclusão da suíte. Fontes/vínculos/semântica/plano/regras e Q-28/Q-46/D-73 mantêm provas próprias. Q-47/C01/C02 continuam adiados; backup fora da prioridade do início dos testes. Não reabrir pareamento, carga inicial, fontes recebidas ou primeiro treinamento. Nenhuma nova consulta financeira ERP, revisão contábil em nome da cliente, chamada IA, mensagem ou alteração comercial foi executada nesta publicação.


## D-372 — Preparar demais empresas no Domínio e comprovar coleta real (17/11/2026)

Origem: responsável instruiu “Prepare as demais empresas, buscando as contas
e os vínculos no Domínio, e valide uma coleta real com comparação do extrato
para a cliente testar hoje.” Autoriza agora consultas reais de leitura à origem
para completar cadastros/vínculos e uma nova coleta financeira com comparação.
Retoma Q-28/PC-19 e etapas03/09/12; supera, neste escopo, a vedação a novas
consultas ERP da entrega D-371. A instalação1.0.13 já está comprovada.

Reutilizar os146 cadastros,43 candidatas e fontes privadas existentes. Buscar
nomes/classificações e referências bancárias reais nas relações comprovadas
do catálogo, preservando cardinalidade, ausência e origem. Não inferir banco,
conta, direção ou relação caixa→contábil por igualdade de código/nome. Preparar
campos comprovados; habilitar coleta somente com vínculo efetivo e escopo
válido. Registrar execução técnica delegada como tal, sem atribuir ao cliente
uma revisão humana inexistente. Não repetir sondas que já estão completas.

Para a primeira prova real, usar a conta piloto212/8 e setembro2026, que já
possuem vínculo e extrato retidos compatíveis. Solicitar novo Razão pelo fluxo
publicado, conferir recepção/contagens e comparar ao extrato preservando fontes,
decisões humanas e idempotência. A prova de uma conta não comprova toda a carteira.
Demais contas serão preparadas conforme evidência obtida, mantendo lacunas
acionáveis no mesmo Q-28. Não executar aceite contábil em nome da cliente.

Manter dados privados, consultas limitadas e somente leitura no ERP. Preservar
alterações locais, agente/pareamento/credenciais, recursos existentes e legado
parado. Sem IA, custos novos, mensagens, importação no Domínio ou exportação
contábil. Q-47/C01/C02 adiados mantêm critérios próprios. Registrar prévia,
autoria técnica, provas antes/depois, contagens efetivas e limites; atualizar
validações/checklists ao concluir. Se a automação AnyDesk continuar indisponível,
preparar primeiro script concreto e validado para execução local assistida.


Refinamento D-372 — execução pela tela autorizada: após a prévia e identificação
do acesso disponível, o responsável instruiu “Faz tu pela tela, esta autorizado”.
Autoriza o executor a acionar Buscar Razão na sessão CICA disponível com a
conta212/8,setembro2026 e extrato já conferidos. A execução ocorre por delegação
explícita nesta conversa; não é declaração de revisão contábil da cliente.
A limitação anterior de D-365 não impede esse pedido expressamente autorizado
agora. Não alterar identidade, permissões, vínculos ou decisões de conciliação.


Complemento D-372 — catálogo retido também comprova CTPARMTO_CONTAS_ICEBERG
(CODI_EMP,CODI_CTA,CODI_FIL,I_BANCO,DATA_INICIO_INTEGRACAO). Incluir somente
esses campos cadastrais literais na leitura limitada às mesmas146 empresas;
excluir SALDO_INICIAL. Persistir lista separada de configurações de integração,
sem presumir proprietário do plano, significado de I_BANCO ou relação ao
catálogo Banco Central: FKs deste objeto não vieram no perfil de relações.
Ausência, zeros, data e multiplicidade terão prova própria. Não usar a nova
configuração como aprovação automática de conta/vínculo.


Refinamento D-372 — complemento real executado pelo responsável: recibo do
SVAPL02 informa146 empresas,43 contas com catálogo,120 contas de caixa e zero
referências bancárias/configurações Iceberg, duas leituras iguais; JSON privado
29.061 bytes/SHA369308d2b1fc3bbf125598d4d08c31bde33c94a22c656ab1b9a95278d41eaaa9.
Validar o arquivo recebido antes da aplicação. Preparar nomes/classificações e
dados literais comprovados por chave exata empresa/plano/conta nas43 candidatas.

A persistência atual não tem rascunho técnico: evidence integra o replay da
fonte e review_data representa revisão humana. Criar complemento imutável
separado, associado à candidata e único por candidata/hash da nova fonte,
com proveniência, referência técnica e auditoria actor=None. Não alterar
SOURCE_FIELDS, estado, reviewed_by/at, review_data/history, conta financeira ou
vínculo de coleta. Importação terá prévia, aplicação atômica/idempotente e
conferência antes/depois. Divergência de escopo/candidatas impede aplicação.

Na ficha existente, mostrar os dados consultados e preencher inicialmente
somente o nome literal comprovado quando a candidata estiver pendente e o
formulário ainda não tiver sido enviado. Preservar valores enviados/revisados,
permissões empresa E módulo, flags e confirmações exigidas. Ausência de vínculo
bancário permanece explícita; nomes/códigos não fornecem associação ou direção.
Sem nova etapa concorrente. Aplicar UI/UX/QA, migração aditiva e CI integral;
publicar pelo processo D-323/D-346 nas máquinas/capacidade atuais. Autoriza-se
somente esta preparação adicional de fatos, sem aprovação contábil automática.

<!-- D372-V411-PUBLISHED-2026-11-17 -->
Execução D-372 concluída no recorte técnico comprovado em V-411: release 100,
migração aditiva 0087 e 43 complementos imutáveis publicados, replay zero, auditoria
actor=None, nenhuma revisão humana ou conta operacional criada. Piloto real
SURIA/8/setembro comparado em 163/163 movimentos, diferença líquida zero.
A disponibilidade permanece parcial: 145 empresas sem conta operacional; nomes e
classificações não substituem vínculo bancário. A consulta retornou zero referências.
Manter Q-28/PC-19 e revisões pendentes; não anunciar “qualquer empresa pronta”.
Canal preexistente 1.0.13 restaurado após deploy e configuração final conferida;
próximos deploys devem preservar os overrides existentes verificados na prévia.

## D-373 — Descoberta completa de planos e contas das 146 empresas (17/11/2026)

Origem: responsável instruiu “Então complete a descoberta automática dos planos e
contas das 146 empresas, prepare os vínculos em lote, valide e publique para a
cliente testar hoje. Deixe para ela confirmar só o que realmente precisar de
conferência.” Retoma Q-28/PC-19 e etapas03/09/12 após a entrega parcial D-372.

Autoriza ampliar a leitura real, somente consulta no Domínio, além de
CTCONCILIACAO_CONTA: descobrir os planos efetivamente utilizados e contas do
catálogo completo no escopo das mesmas146 empresas, com relações verificadas
no catálogo retido. Preparar em lote fatos e vínculos comprovados pela origem,
sem fazer a cliente redigitar fatos já disponíveis. Ausência naquela configuração
não é ausência de conta no plano; piloto212/8 é prova dessa diferença.

Classificar com evidência os vínculos resolvidos e as ambiguidades reais; mostrar
a confirmação apenas do que a origem não comprova. Não inventar banco, agência,
conta, natureza, direção ou correspondência caixa→contábil por nome/código igual.
Não rotular execução automática como revisão/aceite humano. Preservar fontes,
revisões,43 candidatas/complementos e o piloto operacional existentes; importação
com prévia atômica, escopo/hash e replay idempotente. Cobertura declarada por
empresa, inclusive ausência de parâmetros/plano e multiplicidade de filiais.

Implementar e validar o fluxo completo, com testes SQLite/PostgreSQL/Windows
pertinentes, revisão independente, UI/UX/Playwright e verificação de produção.
Publicação já autorizada nas máquinas/capacidade existentes, preservando canal
1.0.13 ou publicando atualização de agente apenas se tecnicamente necessária e
validada. Nenhum custo novo, IA, mensagem externa, alteração comercial, escrita
ERP, exportação contábil ou confirmação de conciliação em nome da cliente.
Reutilizar acessos/fontes disponíveis. Se AnyDesk continuar sem controle, preparar
primeiro comando único concreto, testado e com hash para execução local assistida.
Não declarar carteira pronta sem descoberta recebida, vínculos preparados e
validação real. Registrar lacunas efetivas no mesmo Q-28, sem perguntas repetidas.

Refinamento D-373 — contrato de descoberta aprovado antes da implementação:
leitor independente `inspect-contad-chart-discovery.ps1`, sem novo MSI, com
duas leituras completas, escopo/hash exatos, limites e arquivo privado. Além dos
parâmetros cadastrais das146 empresas, consultar somente códigos empresa/plano/
filial e contagens agregadas de CTLANCTO no intervalo 01/09/2026 a 01/12/2026
(exclusivo). Nenhum valor, histórico ou movimento individual selecionado. Essa
janela evidencia utilização; não prova semântica atual de parâmetros nem exclui
planos fora do período. Catálogo CTCONTAS completo, sem filtro por nome/tipo ou
configuração de conciliação, para proprietários próprios, CODI_PAD, utilizados
e explicitamente configurados; incluir referências de proprietários fora do
escopo146 sem ampliar empresas atendidas. CTPLANOCONTAS, CTNATUREZA_CONTA e
metadados limitados mantêm fatos literais, sem inferência de natureza/precedência.

Persistência aditiva separada: lote imutável por escritório/hash, catálogo
deduplicado por lote/plano/conta e cobertura por lote/empresa. Preparar vínculos
e campos a partir desses fatos, com proveniência; não multiplicar o catálogo
por todas as empresas nem alterar fontes/revisões das43 candidatas antigas.
Prévia/aplicação/replay atômicos, recusando escopo divergente e truncamento.
Página de cobertura e busca por empresa/plano/conta deve permitir chegar ao
vínculo a partir do catálogo completo. Campos comprovados são apresentados
preenchidos; formulário pede somente evidência/associação/semântica ainda
não comprovadas. Qualquer confirmação real registra o usuário da sessão e
os campos efetivamente confirmados, distinguindo-os dos fatos técnicos da fonte.

Complemento D-373 — catálogo retido comprova FK composta de
CTCONTAS_EQUIVALENTES(CODI_EMP_PLANO,CODI_CTA) para CTCONTAS. Incluir códigos
empresa/plano/conta literais em array separado e seus proprietários no catálogo
completo; a referência não declara banco físico nem plano atualmente ativo.

Precisão D-373 — o agregado de utilização preserva também ano/mês de competência
(sem datas individuais), pois o Razão é solicitado por mês. Vínculo observado
em uma competência não se transforma automaticamente em vínculo para qualquer
período. Guardar multiplicidade e filiais por competência; a interface preserva
o mês e solicita confirmação somente quando a fonte não comprovar aquele escopo.

Refinamento D-373 após leitura real — o diagnóstico TEXT_CONTRACT ocorreu na
leitura de CTCONTAS, sem subcausa conhecida. Preservar literalmente textos Unicode
bem formados, inclusive controles, formatos e espaços; não aplicar trim, substituir,
truncar ou inferir semântica. O arquivo JSON privado pode preservar U+0000 escapado;
se presente na fonte recebida, a persistência exigirá representação reversível
explícita antes de importar, pois JSONB não aceita esse caractere. Manter limites
em unidades UTF-16 e bloquear tipo diferente de string ou surrogate isolado.
Diagnósticos expõem somente campo, tipo, tamanho, limite e códigos/categorias de
caracteres não imprimíveis, sem texto, nomes ou identificadores da linha. Revalidar
no Windows antes de novo comando; falha anterior não comprova catálogo recebido.

Precisão D-373 — referência configurada/equivalente não comprova plano no mês;
somente uso observado na competência ou revisão humana íntegra daquele mês
pode dispensar a confirmação. Filial observada zero permanece impedimento explícito
para o agente atual, sem substituir por filial inventada. Uma candidata previamente
descartada não pode ser reativada pela ficha do catálogo: apresentar a decisão
existente e encaminhar sua reconsideração ao fluxo já previsto. Revisões dinâmicas
incluem a revisão da candidata para detectar alteração entre leitura e envio.


Refinamento D-373 de capacidade após segunda consulta real — v2 do comando
superou TEXT_CONTRACT e parou em ROW_LIMIT na leitura de CTCONTAS: catálogo real
ultrapassa100mil contas. Ensaio sintético confirmou OOM ao aplicar100mil com o
aplicativo ativo em512MiB; transação desfeita, nenhum dado real alterado. Não
resolver aumentando apenas limite ou memória/VM. Ampliar o formato do leitor para
pacote privado ZIP com manifest.json e tabelas grandes JSONL, escritas/lidas em
fluxo; duas consultas completas continuam comparadas por conteúdo exato/hash.
CTCONTAS e CTPLANOCONTAS até1milhão de linhas cada, naturezas até100mil;
limites explícitos por arquivo e pacote, sem truncamento. Metadados pequenos e
relações preservados; consultas ainda somente leitura no mesmo escopo146.

O backend valida e prepara em lotes de tamanho limitado, incluindo replay e
checksums calculados em fluxo, sem materializar catálogo completo em RAM.
Além das três estruturas previstas, admite estrutura imutável de blocos para
modelos/regras de origem, com bytes comprimidos, contagem e hashes reversíveis;
catálogo pesquisável permanece uma linha por conta. Migração0088 ainda não
publicada pode ser ajustada e deve ser novamente ensaiada nas duas aliases.
Não publicar/importar antes de ensaio representativo com arquivo real e app
ativo na capacidade512MiB, preservando margem e todas as revisões. Novo leitor
passaWindows antes de comando assistido. Não há novaVM/custo nem alteraçãoERP.


Precisão D-373 de memória — a produção usa DB_PGBOUNCER=true por padrão e
DISABLE_SERVER_SIDE_CURSORS, portanto QuerySet.iterator sozinho não limita a
memória do driver. Scans de integridade/replay do catálogo e blocos devem usar
páginas limitadas por chave ordenada, preservando hash/ordem, sem OFFSET crescente
ou alteração global do pool. Ensaios512MiB precisam reproduzir cursores de servidor
desabilitados; não inferir capacidade de testes PostgreSQL com outro modo.


Refinamento D-373 de concorrência da origem — terceira tentativa real completou
as duas leituras e retornou SOURCE_CHANGED; o recibo não identifica a seção que
mudou, portanto não afirmar que houve alteração cadastral ou somente lançamentos.
Adicionar diagnóstico seguro por seção (nomes das seções, contagens e hashes,
sem valores/identificadores de linha). Manter recusa para qualquer diferença em
cadastros, catálogos, metadados ou conjunto de chaves empresa/plano/filial/mês.

A contagem agregada de lançamentos serve apenas como evidência de uso positivo;
não define identidade do vínculo nem valor financeiro. Autoriza-se versão3 do
manifesto que aceite diferença EXCLUSIVAMENTE nessas contagens quando os mesmos
conjuntos de chaves, todos positivos, e todo conteúdo cadastral forem idênticos.
Preservar as contagens das duas leituras e seus intervalos UTC, usando a segunda
no snapshot final. `two_reads_identical` será verdadeiro somente quando também
as contagens forem iguais; distinguir explicitamente identidade cadastral,
identidade das chaves observadas e igualdade das contagens. Backend reconfere
cada condição, flags e cronologia, sem aceitar simples declaração do leitor.
Nenhuma transação/lock que bloqueie a operação no Domínio, mudança de configuração
ERP, valor financeiro ou aprovação humana adicional. Leitor/contrato passam
novamente pelos testes Windows/integração antes do próximo comando assistido.

Precisão da verificação v3: a igualdade cadastral entre as duas passagens é
calculada e atestada pelo leitor pinado; o pacote retém um catálogo e não duas
cópias cadastrais. O backend confere os hashes dos arquivos e recalcula os fatos
comparáveis fornecidos (dois arrays de uso, chaves, contagens, flags e cronologia),
sem declarar que reconstruiu a primeira cópia cadastral. Esse limite de evidência
não é substituído por presunção sobre a causa de SOURCE_CHANGED.


## D-375 — Executar a entrega completa CONTAD até 18h de 18/11/2026

Origem: plano discutido e integralmente aprovado pelo responsável nesta conversa,
seguido de “PLEASE IMPLEMENT THIS PLAN”. Escopo: CONTAD inteira (D-301/D-302),
etapas03/09/11/12 e PC-09/19/22/30; não ampliar para a suíte. Acesso remoto ao
SVAPL02 e participação da cliente estão disponíveis hoje. A restrição de acesso
de D-373/D-374 pertencia a17/11 e não impede a execução autorizada em18/11.

Retomar Q-47 e os casos C01/retenções e C02/juros com fontes/evidências reais,
superando seus adiamentos anteriores. O responsável escolheu a base REAL para
importação contábil, condicionada a aprovação específica do lote concreto de
lançamentos novos ainda não escriturados e do procedimento de recuperação.
Preparar arquivo/prévia/hash antes de pedir essa aprovação. Não reutilizar o
Razão já escriturado nem presumir autorização de escrita direta no ERP.

Autoriza desenvolvimento, testes, publicação e coletas reais no escopo CONTAD,
146 empresas desde09/2026, com novembro parcial e vínculos/fontes comprovados.
Transferir o ZIP já gerado (4.810.865bytes/SHA7bbbd36bc5c78fffced81b8e79835701ea08c9f1d91477a023951cdb0565cf35),
sem repetir descoberta concluída. Preservar o gate real512MiB de D-373,
importação atômica/idempotente, fontes, revisões e configurações anteriores.
Manter agente1.0.13 salvo defeito reproduzido que exija atualização validada.

Implementar homologação da saída por escritório/destino/versão de adaptador e
recibo imutável por arquivo/hash com resultados por item, autoria e evidência.
Parcial/rejeitado/incerto não satisfaz confirmação integral. Não liberar flag
global nem reimportar cegamente. Ajustar layout somente após conferir o
importador real. Revisão de títulos, vínculos e DE-PARA cabe à cliente.

Antes de ativar vínculos D-373, preparar e testar contingência release100 com
0088 e guardas mensais compatíveis na solicitação/execução dos jobs. Preservar
as decisões e tabelas; release100 original não é rollback seguro após ativação.
Publicar árvore exata aprovada, nas máquinas existentes, conferindo aliases,
runtime/assets/saúde, canal1.0.13 e15 grupos protegidos antes/depois.

O responsável determinou “nao precisa mexer em infraestrutura agora”. Não
alterar capacidade, retenção ou rotina de backup; verificar/provar o possível
nos recursos existentes. RPO permanece sem valor aprovado; restore até4h e
retomada até15min de D-73 não são declarados concluídos sem evidência.
Nenhuma nova IA, custo, mensagem externa ou alteração comercial autorizada.

Preservar checkout canônico e worktrees existentes, desenvolver em fonte isolada,
aplicar UI/UX/Watermelon/pesquisa/diretrizes/Playwright nas interfaces afetadas e
atualizar registros/checklists a cada entrega. Meta18h não dispensa D-73,
evidências humanas nem gates. Pendência terá ação/responsável, não falso aceite.

Refinamento D-375/Q-47 antes da implementação: homologação imutável por
escritório/destino/versão, com evidência privada e autoria humana comprovada.
Recibo imutável por exportação/hash/chave de requisição, resultado por partida
(aceita/rejeitada/incerta), evidência e referência ERP dos itens aceitos.
Somente todos aceitos e efetivamente conferidos permitem confirmação integral.
Resultado parcial/incerto conserva o arquivo original e estado não confirmado,
com situação explícita no recibo/interface; não autoriza reexportação corretiva
automática. Repetição idêntica não duplica; mesma chave com conteúdo diferente
é conflito. Correção/reenvio exige prova dos itens não importados e trilha de
origem, nunca reimportação cega do lote. A flag global não libera outros tenants.

Refinamento técnico D-375 de capacidade: harness privado separado preserva os
helpers/pins D-374 e executa duas sessões GET autenticadas concorrentes durante
prévia/aplicação/replay/integridade, sem POST. Gate de laboratório: zero OOM,
erro HTTP ou timeout; memória anon+kernel+shmem até448MiB no limite512MiB,
preservando ao menos64MiB; GETp95 até5s e máximo30s. Esses limites são critérios
técnicos do ensaio emulado, não SLA nem estimativa das146 empresas. Não impor
5min ao catálogo integral como se fosse uma empresa; watchdog15min por fase
interrompe travamento e conserva os recibos. Fingerprints/replay continuam
obrigatórios. Falha exige diagnóstico/ajuste no mesmo limite, não aumento de VM.

Refinamento D-375 de vínculo descoberto: inspeção reproduziu caminho de edição
genérica que pode substituir proveniência discovered_account_review por
human_review sem competência, eliminando a guarda mensal. Recusar essa edição
genérica para vínculos descobertos na candidata e na contingência, encaminhando
na candidata ao fluxo próprio de revisão com competência/proveniência. Na
contingência esse fluxo de alteração não existe: manter consulta/coleta válida,
informar indisponibilidade de edição e preservar vínculos legados. Testar que
nenhuma submissão genérica remove fatos, revisão ou proteção mensal.

Execução delimitada D-375/títulos: primeira prova pela sessão CONTAD legítima
é empresa Domínio30, setembro2026, sem conta operacional; prévia de uma busca
mostra agente conectado e mesmo recorte. Solicitação técnica delegada pelo
responsável nesta conversa, não revisão financeira da Grazi. Conferir recepção
e hashes antes de ampliar a lote pequeno; nenhum título será aprovado ou
normalizado por essa solicitação. Fonte/decisões anteriores permanecem intactas.

Continuação D-375/títulos após captura bem-sucedida daempresa30: ampliar somente
para empresa25/setembro eoutubro2026, duas buscas pela mesma interface/prévia,
também sem conta operacional. Manter autoria técnica delegada e revisão humana
pendente; conferir cada job/fonte independente antes de ampliar novamente.

Precisão do ensaio D-375: comprovar concorrência pela interseção temporal real
das duas sessões GET e da operação, com intervalos monotonic, não por flag.
Fase menor que1s sem interseção observada será declarada sem prova completa
de concorrência, sem repetir escrita apenas para prolongá-la. Fase de1s oumais
sem interseção reprova; ao menos uma fase deve comprovar as duas sessões.
Relatório distingue aprovação de capacidade e prova de cada fase, sem ocultar
esse limite. Demais gates de memória, integridade, latência e fonte permanecem.

Verificação D-375 de duplicidade: repetir tecnicamente apenas o lote já capturado
6fad2950-4a96-417e-8f7e-7fa80dfa308b (empresa25, setembro/outubro), com a mesma
chave/revisão e solicitante original. Exigir retorno dos dois jobs existentes,
created=false e fingerprints de jobs/fontes/auditoria idênticos dentro da
transação; qualquer divergência reverte a operação. Essa prova não fará nova
coleta ERP nem atribuirá revisão contábil ao solicitante.

Precisão D-375 para a candidata final: o ensaio pinado em02c13b0 comprova a
descoberta original, não a memória da árvore que acrescenta Q-47/0089. Após
concluir o ensaio real, medir também navegação/replay/integridade da imagem
final no laboratório512MiB, com0089 aplicada somente no laboratório; preservar
os pins e recibos originais. Na publicação/importação, conferir separadamente
as novas tabelas de homologação/recibo além dos15 grupos anteriores. Nenhum
resultado de capacidade/CI da fonte anterior será atribuído à árvore nova.

Atualização humana D-375,18/11: responsável informou que o ZIP já foi copiado
paraDownloads e SVAPL02 está em primeiro plano. Informou também que Grazi
não pode conferir agora e determinou “confira tu” para C01/C02. O executor
fará o confronto técnico dos casos com a fonte/ERP e registrará achados e
limites com autoria técnica verdadeira, sem atribuir decisão à Grazi. A
delegação não constitui aprovação de loteERP ainda não preparado nem aceite
da cliente; esses requisitos permanecem explícitos. Mudança semântica deverá
se apoiar em evidência observada, conservando incerteza onde não houver prova.

Refinamento técnico D-375 após ensaio real reprovado (18/11, executor Claude Code):
a rodada1 de capacidade (imagem amd64 emulada por qemu num host arm64, cliente
HTTP do harness dentro do mesmo cgroup) concluiu a prévia sem OOM, mas na
aplicação o worker web recebeu SIGKILL por memória (oom_kill=1, pico anon
507MiB), com dois GETs em timeout no mesmo instante; transação revertida e
banco isolado sem linhas da organização real. O p95 já excedia5s na prévia,
antes de qualquer escrita. A rodada1 permanece REPROVADA e preservada.
Rodada2 com proveniência própria: mesma fonte pinada02c13b0, ZIP, helpers,
limites512MiB/1CPU/sem swap e gates sem relaxamento; cliente permanece no
cgroup. Únicas mudanças: imagem linux/arm64 nativa construída da mesma árvore
(mesmo conjunto de pacotes e Python) e cópia própria do banco isolado sem os
artefatos sintéticos da rodada1. Resultado nativo não é SLA de produção; falha
na rodada2 exige correção de código no mesmo limite, nunca aumento de VM.

Execução D-375 da publicação (18/11, autorizada pelo responsável nesta sessão com
“Sim, publicar tudo”; executor Claude Code). Desvios de procedimento decididos
durante a execução, registrados logo após, sem alterar escopo nem gates:
1) Migrações 0088/0089 aplicadas pelo release_command padrão do fly.toml
   (migrate nos dois aliases antes de trocar máquinas; deploy aborta se falhar),
   no lugar de runner avulso; ambas só criam estruturas novas.
2) Imagem de produção reconstruída com o mesmo runtime (mapa e504e6c9…), um único
   COPY e media types OCI: o push Docker v2 rebatizava as camadas zstd da base100
   como tipo inválido e o Fly não conseguia baixar (duas tentativas abortadas sem
   tocar máquinas). Usada a configuração de deploy das releases 99/100, que
   preserva EDGE_AGENT_LATEST_VERSION=1.0.13 ausente do fly.toml do repositório.
3) Repetição com locks substituída por revalidação somente leitura pela API pública
   (apply=False, mesmo manifesto): o replay REPEATABLE READ colide com as gravações
   periódicas do agente oficial (SerializationFailure), sem efeito parcial. A
   primeira aplicação falhou pelo mesmo motivo e foi revertida; a segunda concluiu.

Refinamento D-375 de usabilidade (18/11 ~14h, pedido do responsável “deixe as
telas o mais simples possível”, executor Claude Code): na conferência extrato×Razão,
o operador pode confirmar em um clique os movimentos sem alocação cuja data,
direção, valor integral e conta coincidem com um único registro livre do Razão.
Dias/valores ambíguos, parciais e registros já usados continuam na revisão
individual. Cada par usa o serviço de confirmação existente (travas, evidência
“Confirmação em lote pelo operador”, autoria da sessão, auditoria por movimento e
evento do lote); a contagem exibida precisa coincidir no envio, senão nada é
gravado; cada confirmação continua desfazível na ficha. Sem confirmação automática,
sem exportação e sem efeito no ERP; consistente com D-309 (revisão individual e
em lote sob a mesma trava). Carteira reduzida a quatro atalhos (Extrato e Razão,
Contas do Domínio, Títulos e baixas, Visão geral), datas da conferência em
dd/mm/aaaa e dica para vincular conta quando ela não aparece na seleção.

## D-376 — Concluir em19/11 as frentes CONTAD que não dependem da cliente

Origem: pergunta do responsável em19/11/2026, “tu consegue finalizar hoje, todas
as partes que tu pode fazer?”, executor Claude Code. Escopo: somente pendências
técnicas de D-375/V-415 sem autoria da cliente, acesso a desktop ou login humano.

Executar: correção do deadlock entre confirmação de Razão e exportação Domínio
(instabilidade preexistente registrada em V-415), em fonte isolada a partir da main
publicada, com testes PostgreSQL repetidos antes/depois, CI e registro. Publicação
segue a mesma via de D-375 (imagem OCI, configuração das releases99/100, conferência
antes/depois); merge/deploy só com execução autorizada na sessão.

Não executar por inferência: layout Q-47 (exige observar o importador no SVAPL02),
C01/C02, vínculos bancários, DE-PARA, amostra D-73 e aceite (autoria da cliente),
restauração/PITR Neon (exige login do responsável; acesso local às credenciais Neon
foi recusado pela permissão da sessão), novo replay com locks da descoberta em
produção (a importação já está registrada e idempotente; o conflito vem do helper
privado em REPEATABLE READ, não do produto). Sem custo, infraestrutura, IA ou
mensagem externa. Pendências continuam com ação/responsável, sem falso aceite.

## D-377 — Pré-preencher o vínculo bancário pelo OFX da própria conta (19/11/2026)

Origem: prompt de finalização de19/11 (pendência4A), recebido pela sessão do
responsável e executado por Claude Code em fonte isolada
`codex/contad-conclusao-20261119` a partir da main d29f5d7. Avaliação técnica:
a importação OFX só aceita uma conta vinculada cuja referência seja exatamente
`BANKID:BRANCHID:ACCTID` do arquivo (`validate_ofx_account`). O vínculo manual
pede “agência e conta como aparecem no extrato”; uma digitação natural
(“0101 12345-6”) seria gravada e o primeiro OFX dessa conta seria recusado.

Decisão: na ficha “Conferir vínculo” da conta descoberta, quem pode gerenciar a
conciliação pode anexar o OFX/QFX daquela conta para ler BANKID, BRANCHID e
ACCTID e pré-preencher somente código do banco e referência (no formato exigido
pela importação). Leitura limitada a MAX_BYTES, mesmo analisador da importação,
sem gravar arquivo, movimentos, auditoria ou vínculo, e sem registrar os valores
em log. A tela mostra o que foi lido e de qual arquivo; lado no Razão, filial,
confirmações e o envio continuam escolhas explícitas da pessoa. Nunca vincular
sozinho, nunca derivar banco/agência/conta de nome ou código contábil (D-365).
Arquivo sem banco/conta únicos ou fora do OFX é recusado sem preencher nada.
Ajuda do campo passa a avisar o formato exigido para OFX. Interface: mesma
identidade/componentes da ficha (D-365), foco/erros acessíveis e QA em navegador
desktop/celular, teclado, 200% e temas; ui-ux-pro-max/Watermelon só se
disponíveis nesta sessão, com o limite registrado. Sem migração, custo, IA,
mensagem ou mudança de infraestrutura. Merge/deploy só com autorização explícita
do responsável na sessão.

## D-378 — Seleção reprodutível da amostra D-73 para fatos adicionais (19/11/2026)

Origem: mesma tarefa (pendência4E). A medição D-73 existente congela previsões,
registra revisão imutável do proprietário e mede fatos/precisão/tempo
(`reconciliation_acceptance prepare/review/report`), mas a escolha dos
`movement_ids` era manual. Os163 fatos SURIA já congelados não somam200; os
demais virão de contas vinculadas pela cliente.

Decisão: acrescentar ao comando a ação `select`, somente leitura: população =
movimentos de extrato bancário (origem bank_statement) da conta indicada,
opcionalmente limitada por competências AAAA-MM e excluindo ids/fact_keys já
congelados em amostras anteriores; ordem determinística por SHA-256 de
`semente:movement_id`; grava em arquivo privado (0600) apenas `{"movement_ids"}`
consumível por `prepare`, e imprime manifesto com semente, critérios, tamanho
e impressão digital da população. Mesma conta, população e semente ⇒ mesma
seleção. A seleção não congela previsão, não revisa, não aprova e não conta
como amostra D-73 até `prepare` + revisão do proprietário. Testes sintéticos
não contam como amostra. Precisão de classificação automática só existe para
movimentos classificados por regra; enquanto não houver regra DE-PARA ativa
na CONTAD (D-367/V-415), o relatório mostrará zero automáticos e esse critério
continua não medido, sem ser declarado cumprido.

## D-379 — Dispensar RPO e prova formal de restauração; prioridade é funcionar (19/11/2026)

Origem: resposta do responsável à pergunta de RPO em19/11/2026: “nao precisa
disso, so tem que fazer funcionar”. Executor Claude Code.

Decisão: a definição de RPO e a prova de restauração em até4h deixam de ser
critério para a conclusão CONTAD; o item F das pendências é retirado. Isso não
altera backup, retenção, PITR ou infraestrutura existentes (D-375) e não declara
restauração comprovada. A prioridade passa a ser o funcionamento operacional do
percurso da cliente (vínculo → extrato → Razão → conferência → relatório, títulos
e exportação para o Domínio). Os demais itens de D-73 e Q-47 não foram dispensados
por esta resposta; qualquer outra dispensa exige palavra do responsável.

## D-380 — Fazer a exportação para o Domínio funcionar (19/11/2026)

Origem: responsável, 19/11/2026, “só tem que fazer funcionar” e “Sim, fazer” à
proposta de implementar a exportação pelo leiaute oficial. Executor Claude Code.
Retoma Q-47; supera, nesta parte, a condição de D-375 de só ajustar o leiaute após
observar o importador, porque o leiaute passa a vir da especificação oficial do
próprio Domínio e a liberação continua dependendo da importação real de teste.

Fonte oficial: conjunto de dados “Leiaute Domínio Sistemas” (código19, Lançamentos
Contábeis em Lote), XML publicado pela Domínio na solução7584 para o Importador
(Utilitários → Importação → Importador, Tipo TXT) — a mesma tela observada no
SVAPL02 em18/11. Tamanho fixo, sem separador: 01 Cabeçalho (código e CNPJ da
empresa, datas inicial/final, “N”, tipo de nota05, “00000”, sistema1, “17”),
02 Lote (sequencial, tipo, data, usuário), 03 Partidas (sequencial, débito,
crédito, valor13,2 sem separador, código de histórico, complemento512, filial),
99 Finalizador.

Decisões:
1. Novo adaptador `dominio-lote19-v1` substitui o modelo CSV pendente como destino
   Domínio. Cada lançamento vira um lote tipo X (um débito/um crédito); partidas
   compostas só quando débitos e créditos formam pares de mesmo valor (um lote X
   por par); outras composições são recusadas com mensagem, sem tipos D/C/V até
   prova de importação. Contas pelo código reduzido; valor em centavos com 15
   dígitos; histórico sem quebras/controles, até512, Windows-1252 com substituição
   do que não for representável; CRLF; registros completados até o tamanho oficial;
   filial = código Domínio da empresa; CNPJ do cabeçalho só quando a inscrição
   literal tiver14 dígitos, senão em branco (sem inferir). Arquivo .txt.
2. Contas de contrapartida: além de LedgerAccount ativa, aceitar o código que existe
   no plano Domínio da própria empresa (última descoberta consistente, planos
   vinculados à empresa), recusando conta marcada como sintética (S) ou inativa (I) na
   origem. Vale
   para edição do movimento, regras e validação do lançamento. A escolha da conta e
   a aprovação do lançamento continuam humanas; o Domínio valida de novo ao importar.
3. Liberar a prévia privada para a CONTAD (`RECONCILIATION_DOMINIO_PREVIEW_ORGANIZATION_IDS`
   com o UUID do escritório) para gerar o arquivo de teste sem registrar exportação.
4. A exportação definitiva continua exigindo a homologação registrada pelo próprio
   escritório (owner/admin) após importar o arquivo de teste no Domínio e conferir.
   Nada é escrito direto no ERP; a CICA só gera o arquivo. Razão já escriturado
   nunca é exportado. Sem custo, infraestrutura, IA ou mensagens externas.

## D-381 — Descobrir a filial das contas bancárias nas matrizes com filiais (19/11/2026)

Origem: responsável, 19/11/2026. Sobre os vínculos bancários (Q-28), respondeu
“TODAS empresas, em setembro/2026”, pediu “DESCUBRA” a filial das contas e,
diante da proposta de uma consulta somente leitura no Domínio, “Sim, consulta”.
Executor Claude Code.

Fatos de partida: o perfil de cobertura de 13/11 (V-397) e o catálogo real de 17/11
(SHA `7bbbd36b…cf35`) agregam lançamentos só por empresa/plano/filial/mês, não por
conta. Em setembro/2026 seis matrizes têm mais de uma filial: 25 (1002), 42 (355),
129 (359), 147 (220), 280 (191, 192, 333, 362) e 293 (471, 472, 487, 491). As doze
filiais são empresas ativas da carteira, sem lançamento próprio no período.

Decisões:
1. Novo leitor `inspect-contad-branch-accounts.ps1`, mesmo padrão dos leitores
   anteriores: DSN `CICA_CONTAD`, credencial digitada localmente, SELECTs fixos,
   duas leituras idênticas, limites de tempo/linhas/saída, JSON seguro na saída.
2. Escopo fixo: empresas 25, 42, 129, 147, 280 e 293; lançamentos de setembro e
   outubro/2026. Retorna somente códigos e contagens por empresa, plano, filial,
   conta e lado (débito/crédito). Sem valores, históricos, nomes ou documentos.
3. A identificação das contas de banco é feita no Mac, cruzando os códigos com o
   catálogo real já retido (nome e classificação). O resultado é uma sugestão de
   filial por conta para a tela de vínculo, não um vínculo aprovado: banco,
   agência/conta continuam vindo do OFX e a confirmação continua humana.
4. Execução no SVAPL02 pelo responsável, pois esta sessão não controla o desktop.
   Nada é escrito no ERP ou na produção; sem custo, IA ou mensagens externas.

## D-382 — DE-PARA adiado na comunicação de 19/11 (19/11/2026)

Origem: responsável, 19/11/2026, “esquece essas duas contas agora”, sobre a aprovação
das duas contas exigidas pelas sugestões DE-PARA retidas. A pendência D da lista de
19/11 sai da comunicação à cliente e fica adiada, sem ativar regra nem aprovar conta.
Na mesma mensagem o responsável pediu “de como certo a importação” (Q-47): isso
conflita com D-380 item 4 (exportação definitiva só após homologação registrada pelo
escritório depois de importar o arquivo de teste) e aguarda esclarecimento antes de
qualquer registro de homologação em produção.

## D-383 — Entrega da CONTAD hoje, com pendências não bloqueantes (19/11/2026)

Origem: responsável, 19/11/2026: “eu PRECISO entregar isso hoje, não tem saída […]
mesmo que não esteja tudo perfeito – por exemplo (2 contas do de x para) – não precisa
travar por conta disso”.

1. A CONTAD é entregue hoje para uso, na release v107, com comunicado de entrega
   (`docs/pt-BR/contad-entrega-2026-11-19.md`) que separa o que funciona das
   pendências de implantação.
2. Não bloqueiam a entrega: aprovação das duas contas do DE-PARA (D-382), teste
   único de importação no Domínio (Q-47/D-380), filial das contas nas seis matrizes
   (D-381), conferência C01/C02, amostra D-73 e treinamento. Seguem como
   pendências de implantação com responsável.
3. Esta entrega não registra homologação da exportação, não ativa regra DE-PARA,
   não aprova vínculo e não declara aceite em nome da cliente. A D-73 continua como
   critério de aceite, não de entrega.

## D-384 — Sugerir a conta contábil do banco a partir do OFX (19/11/2026)

Origem: responsável, 19/11/2026, “Sim, começa”, à proposta de a CICA sugerir qual conta
contábil corresponde ao banco do extrato, para acelerar os vínculos das 132 empresas
dentro da entrega D-383. Executor Claude Code.

1. Em *Contas do Domínio → empresa*, a pessoa anexa o OFX. A CICA lê banco/agência/conta
   (mesmo leitor da D-377) e ordena as contas analíticas dos planos da empresa: grupo
   bancário do plano (sintética com “banc” no nome, exceto aplicações/investimentos/
   empréstimos/financiamentos), nome compatível com o banco do código BANKID e dígitos
   da conta presentes no nome. Mostra até cinco sugestões com o motivo de cada uma.
2. Ao abrir a sugestão, a ficha da conta já vem com banco e agência/conta do OFX (guardados
   só na sessão do servidor, por 30 minutos, sem gravar o arquivo) e com o lado
   “Débito” pré-selecionado para conta do ativo (classificação iniciada por 1), como
   sugestão editável.
3. Continua humano: escolha da conta, lado, filial e as quatro confirmações. Nada é
   vinculado sozinho; esta decisão supera, só como sugestão exibida, a vedação anterior
   de usar nome/classificação para indicar a conta bancária (D-372).

## D-385 — Conta do banco escolhida e vinculada na própria importação (19/11/2026)

Origem: responsável, 19/11/2026, “precisa ser algo prático” e “aparecer a conta logo ali,
sem isso”, sobre o “Empresa sem conta cadastrada” em *Importar arquivos*. Executor Claude Code.

1. A lista *Conta financeira* passa a trazer também as contas analíticas do grupo bancário
   do plano Domínio de cada empresa ainda não vinculadas (“vincula pelo OFX”).
2. Ao importar com uma dessas contas e um OFX, a CICA cria o vínculo sozinha com banco e
   agência/conta do OFX, lado “Débito” para conta do ativo, filial da própria empresa
   (ou a única observada) e competência do extrato, e importa como extrato bancário.
   Sem OFX, nada é vinculado. Supera, para este caminho, a exigência de confirmação
   humana campo a campo de D-377/D-384; a conferência dos movimentos segue humana.

## D-386 — Importar o extrato vira um percurso único até a conferência (19/11/2026)

Origem: responsável, 19/11/2026: “a cliente precisa anexar o arquivo e isso se tornar um
processo corrido, onde as coisas aconteçam em ordem, e não eu precisar ficar abrindo telas
separadas”. Executor Claude Code.

1. Após importar um OFX com conta vinculada (inclusive a vinculada pela D-385), a CICA pede
   sozinha o Razão do Domínio da competência do extrato, se ainda não houver pedido ativo
   para essa conta e mês, e leva a pessoa à tela *Extrato e Razão* daquela conta e mês.
2. Essa tela acompanha o pedido e abre a conferência assim que o Razão chega (ou já existe).
3. Movimentos já confirmados contra o Razão saem da lista *Movimentos*; ela mostra só o que
   falta. A confirmação das coincidências continua sendo um clique da pessoa.

## D-387 — Apagar todo o piloto SURIA em produção para refazer do zero (19/11/2026)

Origem: responsável, 19/11/2026, “cancela aquela importação já feita com o arquivo da SURIA
em produção, quero fazer do zero” e, ao ser informado de que 159 confirmações da Grazi
(158 de hoje) e a amostra D-73 seriam perdidas, escolheu “Tudo da SURIA”. Executor Claude Code.

Apagar da empresa Domínio 212: extrato OFX e seus movimentos, confirmações, fila OFX×Domínio,
vínculo da conta Sicredi, os três Razões coletados, títulos e as duas sugestões DE-PARA.
Preservar o catálogo de planos (descoberta) e a trilha de auditoria. Antes, cópia privada
dos registros apagados e ensaio em transação revertida; nenhum dado de outra empresa.

## D-388 — Coincidências exatas confirmadas pela própria CICA (19/11/2026)

Origem: responsável, 19/11/2026, “sim, faz confirmar sozinha e publica”, após explicação de
que as coincidências são pares únicos com mesma data, valor, direção e conta. Executor
Claude Code. Quando o Razão chega, quando o extrato termina de processar ou quando o extrato
é importado com Razão já existente, a CICA confirma os pares exatos únicos do mês, com nota
“Confirmação automática (D-388)” e autoria de quem pediu o Razão. Ambíguos e sem par seguem
para revisão humana; cada confirmação pode ser desfeita na ficha do movimento. Supera, para
esses pares, o clique de confirmação da D-386.

## D-389 — Saldos do banco no relatório a partir do saldo final do OFX (20/11/2026)

Origem: responsável, 20/11/2026, “faz os itens 5 e 6 da CICA” (item 5: saldos do relatório
a partir do OFX, pendente em V-427). Executor Claude Code.

Hoje o relatório de conferência só mostra saldo inicial/final do banco quando o extrato é
PDF Sicredi; para OFX aparece “Não informado”, embora o arquivo traga o saldo do banco.

Decisão: para extrato OFX, o relatório usa o saldo informado pelo próprio arquivo
(`LEDGERBAL`: `BALAMT` em `DTASOF`) e os movimentos do mesmo arquivo:
1. Saldo final do período = saldo do OFX − movimentos do arquivo com data posterior ao fim
   do período; saldo inicial = saldo do OFX − movimentos do arquivo a partir do início.
2. Só calcula quando o arquivo comprova a cobertura: exatamente um `LEDGERBAL` com valor e
   data válidos; `DTSTART` e `DTEND` presentes; data do saldo entre o último movimento do
   arquivo e `DTEND`; início do período não anterior a `DTSTART` e fim não posterior à data
   do saldo. Fora disso, continua “Não informado” — nunca zero nem estimativa.
3. O relatório avisa que os saldos do banco foram calculados pelo saldo final do OFX. Saldo
   do Razão, regras de conferência, contrato do CSV e PDF não mudam. Sem migração, custo,
   IA ou mensagem externa; merge/deploy só com autorização na sessão.

## D-390 — Precisão D-73 das confirmações automáticas D-388 pela revisão da proprietária (20/11/2026)

Origem: responsável, 20/11/2026, “Medir confirmações D-388”, após ser informado de que a
amostra existente (`reconciliation_acceptance`, D-378) mede só a classificação contábil por
regra — inexistente na CONTAD enquanto o DE-PARA está adiado (D-382) — e de que os 163
movimentos da SURIA não têm conta prevista. Executor Claude Code. Retoma o item 9 das
pendências de 20/11: as confirmações automáticas D-388 passam a ser a decisão automática
medida pelo critério de precisão da D-73.

1. População: alocações `MovementReconciliation` com `evidence.automatic = true` (D-388),
   confirmadas ou desfeitas, dos movimentos de um extrato bancário (o arquivo inteiro).
2. Revisão: na conferência do extrato, a proprietária do escritório confere as confirmações
   automáticas, desfaz as incorretas na ficha do movimento (já existente) e registra
   “Revisão das confirmações automáticas” com a declaração de que conferiu todas. O registro
   congela, por alocação, o estado no momento (mantida = acerto; desfeita = erro), com autoria
   de quem clicou. Só o papel proprietário registra; demais perfis veem a contagem. Registro
   repetido com o mesmo estado não duplica; um novo registro substitui o anterior daquele
   extrato.
3. Medição: relatório somente leitura por escritório (comando `auto_confirmation_acceptance`)
   com a última revisão de cada extrato: revisadas, mantidas, desfeitas,
   precisão. Critério D-73 desta parte: pelo menos 200 confirmações revisadas e mantidas ×100
   ≥ revisadas ×95 (aritmética inteira). Confirmação não revisada não conta.
4. Não muda: a confirmação automática, o desfazer, a amostra de classificação D-378 e os
   demais critérios D-73. Nada é revisado, aceito ou registrado em nome da cliente pela CICA.
   Sem migração (registro em auditoria), custo, IA ou mensagem externa. Interface na mesma
   identidade da conferência, com QA em navegador; merge/deploy só com autorização.

## D-391 — DE-PARA pelo Razão do Domínio, com IA como segunda opinião (21/11/2026)

Origem: responsável, 21/11/2026, “Pelo razão e por IA, com o objetivo de ser extremamente
preciso”, retomando o DE-PARA adiado em D-382. Executor Claude Code. Situação em produção
(somente leitura): zero lotes e zero regras DE-PARA (as duas sugestões foram apagadas com o
piloto SURIA, D-387); IA desligada na plataforma (sem chave/modelo) e na CONTAD (aprovação de
envio de dados da proprietária revogada em 13/11). Medição nos 159 pares confirmados da SURIA
(set/2026): 153 lançamentos com uma única contrapartida, 10 contas; padrões unânimes de
histórico cobrem 119–122 movimentos com 119/121 e 122/122 acertos no teste deixa-um-fora.

1. Fonte da verdade: a contrapartida que a própria CONTAD escriturou no Razão, nos movimentos já
   conferidos (confirmados) da conta. Só lançamentos com uma única contrapartida entram; lote
   composto fica fora. Nada é inferido do extrato (D-305).
2. Regra sugerida só com evidência: pelo menos 2 ocorrências, todas com o mesmo débito e
   crédito, e o padrão aplicado a todo o histórico da conta não pode casar nenhum movimento com
   outra contrapartida. Níveis do mais específico ao mais geral: histórico exato; palavras sem
   números; duas primeiras palavras (este só com 5+ ocorrências). Sempre com direção e conta
   bancária. Contas aceitas pelo plano Domínio da empresa (D-380 item 2 passa a valer também
   para DE-PARA e para a ativação de regras).
3. As sugestões nascem como regras em rascunho, criadas pelo processo técnico da CICA com a
   evidência registrada em auditoria; ficam na revisão DE-PARA com padrão, contas, quantidade e
   resultado do teste. Ativar ou descartar é decisão da proprietária/gestão do escritório, regra
   a regra. Regra ativa classifica com revisão obrigatória (`require_review`).
4. Precisão medida fora da amostra: comando que aplica as regras a uma competência cujo Razão
   chegou depois e compara com a contrapartida escriturada (acertos, erros, cobertura).
5. IA (segunda opinião) fica para quando houver: chave e limites de custo configurados pelo
   responsável e nova aprovação de envio de dados pela proprietária da CONTAD. Até lá, nenhuma
   chamada paga. Quando habilitada, a IA será primeiro medida às cegas contra o Razão e só
   sugere para padrões sem histórico, marcada como “IA — sem histórico”.
6. Sem migração prevista; merge/deploy só com autorização.

## D-392 — Sugestões DE-PARA pelo Razão geradas sozinhas para todas as contas (22/11/2026)

Origem: responsável, 22/11/2026, “faz as sugestões aparecerem sozinhas, para todas empresas, e
não somente para a SURIA”. Executor Claude Code. Complementa D-391.

1. Sempre que pares extrato × Razão forem confirmados numa conta bancária — confirmação
   automática D-388, “Confirmar coincidências” ou confirmação individual na ficha do movimento —,
   a CICA recalcula, depois de gravada a confirmação, as sugestões DE-PARA daquela conta com as
   mesmas regras de evidência da D-391 e cria em rascunho as que forem novas. Vale para qualquer
   empresa e conta; não há lista fixa.
2. Rascunho que deixou de ter evidência (passou a divergir, ou casaria movimento lançado em outra
   conta) é retirado automaticamente (fica “Descartada”, com motivo em auditoria). Regra ativa ou
   descartada por pessoa não é alterada pela rotina.
3. A rotina nunca ativa regra, nunca reclassifica movimento e nunca interrompe a confirmação: uma
   falha é registrada e a confirmação permanece.
4. Para as contas que já têm pares confirmados antes desta mudança, rodar uma vez o comando para
   todas as contas ativas do escritório. Sem migração, custo ou IA; merge/deploy só com
   autorização explícita na sessão.

## D-393 — CONTAD em uso direto, sem etapas de revisão da cliente (23/11/2026)

Origem: responsável, 23/11/2026, sobre a lista de pendências (envio ao Domínio, 14 regras
DE-PARA em rascunho, 159 confirmações sem revisão, C01/C02, empresas 55/252/264 sem conta de
banco no plano, 14 empresas sem plano, IA, aceite formal e treinamento): “finalize tu o sistema,
onde tu decidirá as questões, a cliente precisa ver os dados, independente de certo ou não, então
ela não quer revisar nada, apenas usar, estando certo ou não”. Executor Claude Code, que decide
cada item abaixo por delegação expressa. Resolve o conflito deixado aberto em D-382 (“de como
certo a importação”) a favor do uso direto. Supera, só para o escritório habilitado, D-380 item 4,
D-391 item 3, D-392 item 3 e a revisão da proprietária como condição (D-390/D-73).

Habilitação por escritório: lista explícita de UUIDs `CICA_DIRECT_USE_ORGANIZATION_IDS`
(vazia por padrão; demo e escritório inativo nunca entram), no mesmo padrão da prévia D-380.
Nenhum outro escritório muda de comportamento.

1. **Envio ao Domínio:** a exportação definitiva (.txt `dominio-lote19-v1`) fica liberada sem
   registro de homologação. Não se cria homologação falsa: o recibo de importação continua
   exigindo homologação real e as exportações ficam “prontas”, não “confirmadas”. Continua valendo
   tudo o que evita lançamento em dobro: Razão já escriturado nunca é exportado, movimento já
   conferido com o Razão não gera lançamento, nada é exportado duas vezes, hash/reexportação
   preservados. A CICA só gera o arquivo; a importação no Domínio é feita pela própria CONTAD.
2. **Regras DE-PARA pelo Razão:** as sugestões que passam nos critérios de evidência D-391 nascem
   e ficam **ativas**, sem revisão obrigatória (as 14 da SURIA são ativadas pela mesma rotina).
   Continuam as validações de ativação (contas analíticas ativas do plano Domínio, condições,
   conflito com regra ativa); a que falhar fica em rascunho. Regra ativada pela rotina que perder
   a evidência é retirada pela própria rotina; regra mexida por pessoa nunca é alterada.
3. **Lançamentos:** movimento classificado por regra ativa sem revisão, sem confirmação com o Razão
   e sem nenhum registro do Razão na mesma conta com mesma data, direção e valor, numa competência
   cujo Razão já chegou, gera e aprova o lançamento sozinho (autoria técnica, evento D-393). Antes
   de o Razão chegar nada é lançado, para não duplicar o que a CONTAD já escriturou. Casos
   ambíguos (há registro parecido no Razão) não são lançados.
4. **159 confirmações automáticas (D-388):** valem como estão. A revisão da proprietária deixa de ser
   pedida e de aparecer como pendência; o registro de revisão continua disponível, opcional.
5. **C01/C02 (retenções e juros nos títulos):** a fonte de títulos e baixas recebida aparece com os
   valores do Domínio como vieram, sem aviso de conferência pendente. Nada é somado ou recalculado.
   A visão estruturada (títulos × banco) depende de interpretar cada parcela; não se grava revisão
   com autoria de pessoa que não revisou. A interpretação automática pela leitura técnica de V-415
   (tipo1 já inclui juros; tipo9 = retenção) fica como trabalho seguinte, com prova própria.
6. **Empresas 55, 252 e 264 (sem conta de banco no plano) e as 14 sem plano de contas:** a cliente
   vê o extrato importado; sem conta contábil não há Razão a comparar nem lançamento a exportar.
   Não se inventa conta no plano do Domínio. Detalhe do comportamento registrado em V-440.
7. **IA como segunda opinião:** continua desligada. Exige chave e limite de custo, que não são
   autorizados por inferência (regra global de custos), e o sistema funciona sem ela.
8. **Aceite formal:** o critério de 200 revisões com 95% (D-73) deixa de ser condição de uso da
   CONTAD; a entrega é o uso direto. Não se registra aceite nem revisão em nome da cliente.
9. **Treinamento:** substituído por um guia curto de uso direto (`docs/pt-BR/contad-uso-direto.md`).
   Reunião continua opcional.

Sem migração, custo, IA ou mensagem externa. Merge, deploy, habilitação do UUID em produção e a
execução da rotina sobre os dados reais dependem de autorização explícita do responsável na sessão.

## D-394 — Interpretação automática dos títulos e baixas (C01/C02) no uso direto (23/11/2026)

Origem: responsável, 23/11/2026, “faz a interpretação automática dos títulos C01/C02”, depois de
D-393 deixar a visão estruturada de títulos dependente de interpretação por parcela. Executor
Claude Code. Vale só para escritório em uso direto (D-393); os demais continuam com a revisão
humana por parcela. Supera, nesse escopo, D-375 (“revisão de títulos cabe à cliente”) e a nota de
V-415 de que a leitura técnica C01/C02 era só orientação.

Regra de interpretação (tipos oficiais do Domínio, soluções 6168/6169, V-370/V-415):
1. Natureza: Entradas = a pagar (saída do banco); Saídas = a receber (entrada no banco). Serviços
   ficam sem interpretação automática: não há prova dos códigos nem da natureza (V-370).
2. Principal da parcela: `vlor_*` (valor líquido, C01: vbru − retenções = vlor); `vbru_*` só se
   `vlor_*` estiver vazio ou zerado.
3. Cada baixa = linhas de pagamento da parcela com a mesma data e o mesmo número de pagamento.
   Tipo 1 = valor pago/recebido = **caixa**; tipo 2 = juros; tipo 3 = multa; tipo 4 = desconto;
   principal da baixa = caixa − juros − multa + desconto (C02: tipo 1 já inclui os juros; somar
   duplicaria). Tipos 6, 7, 8, 9 e 10 (Entradas) / 6, 7, 8 e 9 (Saídas) são retenções: entram na
   proveniência da baixa, não no caixa.
4. Fica sem interpretação automática (continua só como fonte recebida) a parcela com tipo fora da
   lista, valor negativo (estorno não comprovado), baixa sem tipo 1, principal negativo, soma das
   baixas acima do principal, ou que já tenha vínculo confirmado com o banco diferente do novo.
5. Conta: os títulos ficam na conta bancária ativa da empresa (a com vínculo ao Razão; havendo
   mais de uma, a mais antiga). Empresa sem conta recebe a interpretação quando ganhar uma.
6. Autoria: usuário técnico sem acesso “CICA — interpretação automática”, nunca uma pessoa. As
   fotografias seguem acumulando por competência, sem substituir competência mais recente.
7. Gatilho: chegada de cada captura de títulos (tarefa assíncrona), criação de conta bancária e
   comando `titulos_auto` para o que já foi capturado. O vínculo baixa × extrato continua sendo
   a conferência existente. Sem migração, custo, IA ou mensagem externa.

## D-395 — DE-PARA com IA (Haiku 5.5) no uso direto da CONTAD (23/11/2026)

Origem: responsável, 23/11/2026, “pode fazer o DExPARA com IA, utilizando o modelo mais barato -
pode gerar a chave do claude”, e respostas na mesma sessão: **“Grazi já autorizou”** o envio dos
dados da CONTAD à Anthropic (renova a aprovação revogada em 13/11 exigida por D-391 item 5, por
informação do responsável; não foi coletada na tela pela proprietária), teto **US$ 1/dia e US$ 5/mês**,
e regra da IA **ativa sozinha só se acertar ≥90%** contra o Razão. Executor Claude Code. Completa
D-391 item 5 e D-393.

1. Chave: reaproveitar a chave `CICA-CONTAD-DEPARA-2026-11-13` já criada pelo titular (V-390,
   válida até 13/12/2026), instalada como segredo `CICA_CLAUDE_API_KEY` no Fly sem passar o valor
   pela conversa. Não se cria outra chave. A presença da chave não liga o Copiloto (continua exigindo
   a configuração e a aprovação próprias dele).
2. Modelo: `claude-haiku-5-5` (US$ 0,10/M entrada, US$ 0,50/M saída), esforço baixo, saída em JSON
   com esquema que só aceita códigos da lista enviada. Chamada HTTP no mesmo padrão do gateway
   existente (o SDK não é dependência do projeto).
3. Escritórios: lista explícita `CICA_DEPARA_AI_ORGANIZATION_IDS` (só a CONTAD), além do uso direto.
   Teto global desta finalidade: 100 centavos/dia e 500/mês, reservados antes de cada chamada em
   `EgressAudit` (finalidade `depara_auto`, só hash do conteúdo); estourado o teto, a IA para.
4. Dados enviados: histórico do movimento (mascarado para CPF/CNPJ, e-mail e segredos, até 120
   caracteres) e direção; contas candidatas = contrapartidas que a própria empresa usa no Razão
   (código, nome e classificação, até 80). Sem valores, datas, nome da empresa ou dados bancários.
5. Medição às cegas: os padrões já conferidos com o Razão vão sem a resposta; acerto = mesma
   contrapartida escriturada. Com pelo menos 10 padrões e acerto ≥90%, as sugestões da IA nascem
   **ativas** (sem revisão, geram lançamento pela D-393); senão ficam em rascunho “IA — sem histórico”.
6. A IA só é consultada para padrões de movimentos sem regra, fora do Razão, cada padrão uma vez.
   Regra da IA que o Razão contradizer é retirada sozinha; a do Razão prevalece. Regra mexida por
   pessoa nunca é alterada. Conta sem código contábil (extrato sem Razão) não usa IA.

## D-396 — Correções dos defeitos graves da revisão de 23/11/2026

Origem: revisão completa da CONTAD (sessão separada, relatório
`docs/planejamento/revisao-contad-2026-11-23.md`, itens 4.1, 4.3, 4.4 e 6c/§5) e responsável,
23/11/2026, “Sim, corrigir”, para os cinco defeitos graves que não dependem de decisão nova. Executor
Claude Code. O risco de lançamento em dobro (item 4.2, correção nº 4) fica fora: exige decisão própria.

1. **Razão a partir do 2º mês (D-386/D-385):** ao importar OFX numa conta cujo vínculo veio da própria
   importação (evidência D-385) ou de escritório em uso direto, a CICA confirma sozinha cada mês coberto
   pelo arquivo (setembro/2026 em diante), com o mesmo procedimento e os mesmos dados do vínculo
   original (filial e lado do banco já vinculados), e pede o Razão de cada um desses meses. Conta com
   vínculo revisado por pessoa fora do uso direto continua exigindo a confirmação mensal humana.
2. **Desfazer que vale (D-388):** a confirmação automática nunca refaz um par que alguém desfez; o
   botão “Confirmar coincidências” continua podendo confirmar de novo por decisão da pessoa.
3. **Confirmação automática tolerante (D-388):** cada par é confirmado isoladamente; o que falhar (por
   exemplo, movimento já exportado) é pulado e registrado em log, sem anular os demais.
4. **Regra retirada (D-392/D-395):** quando a rotina retira uma regra (sem evidência ou contradita pelo
   Razão), os lançamentos aprovados por ela e ainda não exportados são invalidados e o movimento volta
   a “sem classificação”; o exportado é preservado. O lançamento automático (D-393) também passa a exigir
   que a regra do movimento esteja ativa.
5. **Títulos com nota e parcela (D-394):** o evento da interpretação automática grava a proveniência
   como a revisão humana, para a tela, o relatório e o CSV mostrarem “Entradas · título/nota” e o número
   da parcela; sem fonte legível, a parcela mostra só o código curto, sem “Parcela” repetido.
Sem migração, custo, IA ou mensagem externa; publicação só com autorização.
## D-397 — Proteção contra lançamento em dobro e demais correções da revisão de 23/11/2026

Origem: revisão completa da CONTAD (`docs/planejamento/revisao-contad-2026-11-23.md`) e responsável,
23/11/2026, nesta sessão: “Sim, corrige tudo”, depois de lhe ser apresentada a recomendação de combinar
releitura do Razão antes de exportar com janela de datas no “parecido”, e “Divide como proposto” para
deixar com a D-396 (outra sessão) os itens 4.1, 4.3, 4.4 e os rótulos de títulos. Executor Claude Code,
com a delegação de decisão da D-393 (“finalize tu o sistema, onde tu decidirá as questões”). Vale só para
escritório em uso direto (D-393), salvo onde dito. Precisa, sem revogar, D-393 itens 1 e 3, D-394 e D-395.

1. **“Parecido com o Razão” por janela de datas (D-393 item 3):** um movimento do extrato não gera
   lançamento automático se houver registro do Razão da mesma conta, mesma direção e mesmo valor com data
   até **5 dias corridos** antes ou depois, desde que esse registro não esteja confirmado com outro
   movimento. Vale também para a escolha dos movimentos que a IA consulta (D-395). O tamanho da
   janela (5 dias) foi proposto pelo executor e confirmado pelo responsável nesta sessão (“Sim, 5
   dias”, 23/11/2026).
2. **Razão relido antes de exportar:** o lançamento automático (D-393) só entra no arquivo do Domínio
   quando existir, para a conta e o mês dele, um Razão recebido **depois** da aprovação do lançamento. Os
   demais ficam aguardando, com aviso e atalho para atualizar o Razão daquele mês. Na geração do arquivo, o
   lançamento automático que passou a ter registro parecido (item 1) ou conferência com o Razão é
   invalidado e não exportado. Lançamento aprovado por pessoa não muda.
3. **Histórico com o documento:** o histórico do lançamento automático é o da regra seguido do histórico
   do extrato (por exemplo “LIQUIDACAO BOLETO · LIQUIDACAO BOLETO 777”), limitado a 500 caracteres, para a
   CONTAD reconhecer o documento no Domínio.
4. **OFX de outra empresa (todos os escritórios):** importar com vínculo automático um OFX cuja conta
   bancária já está cadastrada em outra empresa do escritório é recusado com o nome dessa empresa; nada é
   vinculado nem importado. Leitura do OFX respeita `CHARSET:1252` (e tenta UTF-8, depois Windows-1252),
   como já faz o CSV.
5. **IA e rotina fora do clique:** a rotina D-393/D-395 disparada por confirmação ou chegada do Razão roda
   em tarefa de fundo; só uma rodada por conta por vez (sem pagar duas vezes pela mesma pergunta). Se a
   medição às cegas mais recente ficar abaixo de 90%, as regras da IA ativadas pela rotina voltam a
   rascunho e seus lançamentos aprovados e não exportados são invalidados.
6. **Títulos (D-394):** parcela com `vlor_*` negativo ou malformado fica sem interpretação (não usa
   `vbru_*`); a lista de buscas só diz “interpretados automaticamente” quando houve fotografia, e diz que
   falta conta bancária quando for o caso; criar conta bancária por qualquer caminho (descoberta, ficha ou
   configuração) dispara a interpretação. Fica registrado o que o código já fazia: sem conta vinculada ao
   Razão, usa a conta bancária ativa mais antiga (inclusive a lida do OFX sem Razão).
7. **Opção “Conta do extrato, lida do OFX (sem Razão)”:** só para empresa sem conta de banco no plano do
   Domínio (ou sem plano) e sem conta financeira ativa vinculada ao Razão, como diz D-393 item 6.
8. **Telas no uso direto:** estados reais no lugar de “Aguardando revisão”/“conferência humana”/“A conferir”
   (lançado pela CICA, exportado, parecido com o Razão, sem regra, conferido com o Razão); contagens de
   lançados e de prontos para exportar; atalhos sem saída (fila “Conferir OFX”, registro de resultado de
   importação sem homologação) ocultos; textos sem jargão nem IDs de decisão. Outros escritórios mantêm as
   telas atuais.
9. **Comandos:** escritório inválido gera erro claro; `titulos_auto` ignora empresa inativa;
   `record_dominio_homologation --apply` recusa escritório em uso direto sem `--allow-direct-use`;
   `uso_direto` informa se a IA está ligada e os tetos antes de aplicar.

Sem migração, custo novo, IA ou mensagem externa; merge/deploy só com autorização explícita.

## D-398 — Telas mais simples para a cliente em uso direto (23/11/2026)

Origem: responsável, 23/11/2026, nesta sessão, depois de entrar na CICA no navegador do app: “pode ver as
telas e revise todas, deixando o sistema o mais intuitivo e simples possível, onde a cliente com
clareza pode ver cada uma das funcionalidades”. Executor Claude Code, com a delegação da D-393. Revisão
feita em produção (v122) só por navegação. Vale apenas para escritório em uso direto; os demais
mantêm as telas atuais. Nenhuma regra contábil muda; só apresentação e atalhos.

1. **Caminho principal em evidência:** a Conciliação passa a se chamar “Conciliação bancária” e mostra
   três passos (Importar extrato → Ver resultado → Enviar ao Domínio). Os atalhos secundários (buscar
   títulos, regras DE-PARA, contas do Domínio, referências, Extrato e Razão) ficam em “Mais opções”.
   O início (“Meu trabalho”) ganha um atalho para a Conciliação bancária.
2. **Importação só do extrato:** o painel pede empresa, conta e arquivo; tipo de importação, origem,
   lote físico e o caminho do Razão em CSV deixam de aparecer (o Razão vem do agente do Domínio).
3. **Resultado do extrato:** título “Resultado do extrato”; os quadros do resultado filtram a lista;
   confirmações automáticas, revisão opcional e CSV técnico ficam em “Mais opções”. Movimento que
   está no Razão com o mesmo valor e data em mais de um lançamento aparece como “No Razão · valor
   repetido” (a CICA não escolhe qual é qual e nada lança), separado do “parecido” por data próxima.
4. **Carteira:** empresa sem conta mostra “Sem extrato importado” e o botão “Importar extrato”, que
   abre a importação já com a empresa escolhida.
5. **Títulos e DE-PARA:** havendo uma única conta com títulos, ela abre direto; DE-PARA sem “Revisar”
   nem “lotes”.

## D-399 — Textos coerentes no resultado e no movimento antes da reunião com a CONTAD (23/11/2026)

Origem: responsável, 23/11/2026, nesta sessão: “faça uma analise breve do sistema, e curtos testes em
producao do sistema da CONTAD, amanha terei uma reuniao com ela para mostrar o sistema, e em seguida, ela
começar a usar […] ajuste cada ponto se necessário”. Executor Claude Code, com a delegação da D-393 e no
mesmo escopo da D-398 (só apresentação, só escritório em uso direto; nenhuma regra contábil muda).

1. **Resultado do extrato:** linha conferida mostra o registro do Razão e “Conferido: mesma data, valor e
   direção no Razão.”; deixa de dizer “não confirmado sozinho por haver mais de uma possibilidade” ao lado
   de “Conferido com o Razão” (aparecia nas 159 linhas conferidas da SURIA). O quadro diz “N não
   conferidos” e o filtro “Não conferidos”, em vez de “fora do Razão” (os 4 da SURIA estão no Razão, com
   valor repetido).
2. **Movimento do extrato:** a página passa a se chamar “Movimento do extrato” e mostra “O que a CICA fez”
   (a mesma situação do resultado) com a orientação seguinte, em vez de “Completar os dados obrigatórios —
   falta informar conta de débito, conta de crédito”, que convidava a lançar à mão um movimento já
   escriturado no Razão (risco de lançamento em dobro). A classificação manual continua disponível.
3. **Extrato e Razão:** extrato importado aparece como “Importado · Ver resultado”, não “Aguardando revisão”.
4. **Como usar (Conciliação):** cita “Importar extrato” e “Ver resultado”, nomes atuais dos botões (D-398).

Fica para o responsável, por contrariar a D-398 item 3 registrada hoje: conferir sozinho grupos de
“valor repetido” (mesma data, valor e direção, mesmo número de movimentos e de registros do Razão), por
exemplo pelo histórico igual. Sem migração, custo, IA ou mensagem; publicação só com autorização.

## D-400 — Conferência automática de valores repetidos no uso direto (23/11/2026)

Origem: responsável, 23/11/2026, nesta sessão, depois de lhe ser apresentado o caso da SURIA (dois PIX de
R$ 912,00 e dois de R$ 200,00 no mesmo dia, cada par com dois registros iguais no Razão): “pode fazer a
conferência automática dos 4 de valor repetido”. Executor Claude Code. Vale só para escritório em uso
direto (D-393). Supera, nesse escopo, D-398 item 3 (“a CICA não escolhe qual é qual e nada lança”) e
amplia a confirmação automática D-388/D-396.

1. **Quando:** na mesma conta e no mesmo mês, um grupo de movimentos do extrato ainda sem alocação com a
   mesma data, direção e valor, e o grupo de registros livres do Razão compatíveis com a mesma data,
   direção e valor, têm **o mesmo tamanho (dois ou mais)**. Qualquer pareamento dá o mesmo resultado na
   conciliação; o grupo inteiro é conferido.
2. **Como parear:** primeiro movimento e registro com o mesmo histórico (comparado sem acentos, caixa ou
   espaços repetidos), quando esse histórico é único em cada lado; o restante, na ordem do extrato e do
   Razão. A nota da confirmação diz que foi por valor repetido.
3. **Quando não:** grupo com quantidades diferentes (“Valor repetido · um pode faltar no Razão”) continua
   sem conferência e sem lançamento; grupo em que alguém desfez uma confirmação nunca é refeito (D-396);
   escritório fora do uso direto continua só com os pares únicos.
4. **Dados atuais:** os 4 movimentos da SURIA são conferidos por um comando próprio com prévia
   (`conferir_repetidos`), executado após a publicação, como pedido na mesma mensagem; as próximas
   importações e Razões usam a regra sozinhas.

Sem migração, custo, IA ou mensagem externa.

## D-401 — Resultado do extrato que diz onde a cliente está e o que fazer (24/11/2026)

Origem: responsável, 24/11/2026, nesta sessão, ao importar de novo o OFX da SURIA e cair no resultado
163/163: “mas eu nao deveria poder baixar um arquivo nessa tela? se esta finalizado” e “acho que poderia ser
mais explicativa e intuitiva essa tela, nao da pra saber muito onde estou”. Executor Claude Code, com a
delegação da D-393, no escopo da D-398/D-399 (só apresentação, só uso direto; nenhuma regra contábil muda).

1. **Onde estou:** caminho no topo (Conciliação bancária › empresa · conta › mês) e uma frase dizendo o que
   a tela mostra.
2. **Situação do mês com a ação certa**, uma só por vez, nesta ordem:
   - Razão do mês ainda não chegou → “Aguardando o Razão do Domínio”, ação **Atualizar Razão**;
   - há lançamentos da CICA não enviados → “N prontos para enviar ao Domínio”, ação **Enviar ao Domínio**;
   - há movimentos sem lançamento → “N movimentos sem lançamento”, ação **Ver esses movimentos**;
   - extrato sem Razão (conta sem código no Domínio) → “Só consulta”;
   - senão → “Mês conciliado: nada a enviar ao Domínio”, ação **Baixar relatório (PDF)**.
3. **Os 3 passos** (Importar extrato → Conferir com o Razão → Enviar ao Domínio) aparecem nesta tela com a
   situação de cada um, para a cliente ver em qual está.
4. O botão “Ver relatório” passa a se chamar **“Relatório (imprimir ou PDF)”**. O arquivo do Domínio só
   existe quando a CICA lança algo que falta no Razão; a tela diz isso em vez de deixar a dúvida.

Sem migração, custo, IA ou mensagem; publicação pedida pelo responsável antes da reunião.

## D-402 — Apagar de novo a SURIA em produção para a conciliação começar do zero (24/11/2026)

Origem: responsável, 24/11/2026, antes da reunião com a cliente: “quero começar a conciliação da SURIA do
zero, e não eu anexar ela no sistema e ele já dar como concluído”. Ao ser informado de que o mês fica 163/163
porque o Razão de 09/2026 já está na CICA e as confirmações automáticas (D-388/D-400) rodam na importação,
escolheu “Apagar dados da SURIA” (não desligar a conferência automática) e “Só o plano de contas” como o que
preservar. Executor Claude Code. Repete o critério da D-387 sobre os dados atuais.

Apagar da empresa Domínio 212: extrato OFX e seus 163 movimentos, as 163 confirmações automáticas, fila
OFX×Domínio, vínculo e mapeamento da conta Sicredi, as duas coletas de Razão (registros e lançamentos lidos),
as 14 regras DE-PARA e a atividade de conferência. Preservar a empresa, o plano de contas (conta 8 —
BANCO SICREDI e o catálogo da descoberta) e a trilha de auditoria. Antes, ensaio em transação revertida e
cópia privada dos registros apagados; nenhum dado de outra empresa.

Efeito esperado: ao anexar o OFX, a conta é vinculada de novo (D-385), a CICA pede sozinha o Razão de 09/2026
(D-386) e o mês mostra “Aguardando o Razão do Domínio” (D-401) até o agente da CONTAD entregá-lo; só então as
confirmações automáticas rodam. Regras D-386/D-388/D-393/D-400 não mudam.
Sem migração, custo, IA ou mensagem externa.

## D-403 — Indicação de “buscando o Razão” na tela Extrato e Razão (24/11/2026)

Origem: responsável, 24/11/2026, na reunião com a CONTAD, depois de importar o OFX da SURIA do zero (D-402):
“senti falta na tela anterior de uma barrinha de loading, por exemplo, para entender que o Razão está sendo
buscado”; aprovou a proposta com “Sim, faz agora”. Executor Claude Code. Só apresentação e proteção contra
pedido em dobro; nenhuma regra contábil muda. Vale para todos os escritórios.

1. Enquanto houver pedido do Razão em andamento para a conta e o mês (na fila, entregue ao agente ou em nova
   tentativa automática), a seção *Extrato e Razão* mostra “Buscando o Razão de MM/AAAA no Domínio”, barra
   de progresso contínua (sem porcentagem, que o agente não informa), a situação atual do pedido e o aviso
   de que a tela se atualiza sozinha quando o Razão chegar. A tela segue o pedido sem recarregar; quando ele
   termina, abre a conferência (D-386) ou recarrega para mostrar o resultado ou o problema.
2. Agente sem conexão recente, desatualizado ou não confirmado: a barra fica parada e o texto diz o motivo;
   o pedido continua na fila. Depois de 10 minutos de acompanhamento automático, a barra também para e a tela
   orienta usar “Atualizar situação”. Com movimento reduzido, a barra não anima.
3. “Buscar Razão” fica desativado nesse período, com a explicação na tela; o servidor também recusa um novo
   pedido do mesmo mês e conta enquanto houver um em andamento, sem criar outro. Pedido com falha ou em
   revisão não bloqueia (continua valendo “Tentar novamente”).

Sem migração, custo, IA ou mensagem externa. Merge e publicação dependem de autorização do responsável na sessão.

## D-409 — PC-33, Fase 1: conciliação multifontes CONTAD em modo simulação (24/11/2026)

Origem: responsável, 24/11/2026, “pode iniciar o desenvolvimento”, depois de aprovar o plano
[`docs/planejamento/contad-multifontes-2026-11-24.md`](docs/planejamento/contad-multifontes-2026-11-24.md)
(PC-33, Q-50 a Q-66, V-465), que nasceu da reunião com a CONTAD de 24/11/2026. Executor Claude Code.
Vale só para o desenvolvimento descrito abaixo; não registra estimativa, preço ou prazo comercial.

1. A Fase 1 roda em **modo simulação**: lê as fontes, decompõe movimentos, casa recebimentos e pagamentos com
   títulos, calcula a posição de títulos e gera relatório. Não cria lançamento, regra, conciliação nem
   exportação, não grava no banco e não muda o uso direto (D-393) nem dados de produção. Tornar as sinalizações
   bloqueantes no uso real (risco de conflito com a D-393) exige decisão própria.
2. Fontes da Fase 1: extrato Sicredi (leitor existente), francesinha Sicredi em PDF, posição de contas a
   receber e a pagar do Domínio em `.xls` e planilha de caixa do cliente em `.xlsx`. Por linha de comando, com
   arquivos locais; sem tela e sem migração nesta fase (telas seguem o protocolo de UI do AGENTS.md depois).
3. Regras explícitas da cliente aplicadas: decompor a cobrança do extrato pela data de lançamento em c/c da
   francesinha; baixar o valor nominal e separar juros e multa; com vários títulos de valor exato, baixar o de
   vencimento mais antigo; pagamento de fornecedor por documento citado no caixa, um por documento; sem
   documento, título aberto de valor exato; tudo o que não fecha vira **sinalização com motivo**.
4. Sem presumir respostas abertas: tolerância de valor zero (Q-58); o “Seu Nº” da francesinha não é usado
   como número da nota (Q-52) — a nota vem do caixa do cliente ou do casamento pagador + valor; juros ficam
   “a classificar”, sem conta (Q-53); diferença no “Total Geral” dos `.xls` vira aviso (Q-59); nenhuma conta
   contábil é atribuída (Q-50).
5. Nova dependência `xlrd` (somente leitura de `.xls` BIFF). Arquivos reais da cliente nunca entram no
   repositório; os testes usam réplicas sintéticas dos layouts.
6. Fora desta decisão: período configurável do agente (C-01), aplicação/resgate, documentos escaneados,
   marketplace com comissão, empréstimo e cartão.

Sem custo, IA, deploy ou mensagem externa. Commit, merge e publicação dependem de autorização na sessão.

## D-410 — PC-33: comparação da simulação com o Razão de outubro; agente sem mudança (24/11/2026)

Origem: responsável, 24/11/2026, “Agente e Razão de outubro”, ao escolher o próximo passo do PC-33.
Executor Claude Code. Complementa a D-409 e continua em modo simulação.

1. **Correção do plano (C-01):** a leitura do código mostrou que o agente no modo automático
   (`dominio-ledger-snapshot-v2`, títulos automáticos) já aceita qualquer mês cheio a partir de 09/2026
   (`NativeLedgerPlan.cs`, `NativeTitlePlan.cs`); só o piloto antigo (empresa 212, setembro) é fixo. O servidor
   também aceita (`ledger_requests._month`), e o bloqueio do 2º mês foi corrigido pela D-396. Não há versão nova
   do agente nesta etapa; o Razão de outubro é pedido pela tela, como os demais.
2. O comando `simular_multifontes` passa a aceitar o Razão da conta bancária, em PDF do Domínio (leitor
   existente `ledger_evidence`) ou no contrato `ledger-csv-v1`, e compara cada movimento do extrato com os
   lançamentos do Razão: mesmo desdobramento, mesmo valor com desdobramento diferente, ausente no Razão ou só no
   Razão. Datas até 5 dias de distância são aceitas, como na D-397.
3. O relatório lista as contas de contrapartida usadas pela contadora para cada tipo de parte (recebimento,
   pagamento, juros, natureza do caixa) como **evidência** para Q-50 e Q-53. Nada vira regra ou conta
   automaticamente.
4. Nenhum dado é lido de produção por este comando: o Razão é um arquivo informado por quem executa.

Sem migração, custo, IA, deploy ou mensagem externa.

## D-411 — PC-33, Fase 2 em simulação: aplicação financeira e natureza divergente (24/11/2026)

Origem: responsável, 24/11/2026, “continue o desenvolvimento com base no plano”. Executor Claude Code.
Continua em modo simulação (D-409): nada é gravado, lançado ou exportado.

1. **Aplicação (R-15):** leitor do “Extrato de Aplicação — Depósito a Prazo” do Sicredi em PDF texto, com a
   cadeia de saldos conferida (saldo anterior + aplicações − resgates + rendimentos − encargos de IRRF/IOF =
   saldo atual) e a linha repetida na virada de página descartada. No extrato bancário, as aplicações e os
   resgates do dia (podem vir em várias linhas) são casados por soma exata com a aplicação ou o resgate do
   mesmo dia no extrato da aplicação e ficam como transferência entre banco e aplicação. Rendimentos e IRRF
   não passam pelo banco: são listados “a lançar na conta da aplicação”, sem conta atribuída (Q-54).
2. **Natureza divergente (R-12):** quando o mesmo CPF/CNPJ do extrato tem uma natureza habitual no caixa do
   cliente (ao menos 2 ocorrências no mês) e outro movimento dele traz natureza diferente, o movimento é
   sinalizado (“natureza diferente do habitual”), não identificado.
3. A situação “baixa automática” passa a se chamar “automático (títulos ou aplicação)”, porque inclui as
   transferências de aplicação comprovadas pelos dois extratos.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-412 — PC-33: documentos escaneados na simulação (R-10, R-11) (24/11/2026)

Origem: responsável, 24/11/2026, “Documentos escaneados”, ao escolher o próximo item do plano. Executor
Claude Code. Continua em modo simulação (D-409); OCR somente local (Tesseract `por`, já usado pelo sistema),
sem IA nem serviço externo.

1. O comando `simular_multifontes` aceita PDFs escaneados (`--documentos`, pode repetir). Cada página passa
   por OCR local; o boleto é identificado pela linha digitável, cujos dígitos verificadores são conferidos —
   valor e vencimento vêm dela, não do texto livre. Recibos, DANFE e CT-e têm valor, CNPJ e número lidos do
   texto, com a confiança do OCR registrada; leitura abaixo de 90 fica “leitura incerta”.
2. Cada documento de pagamento (boleto, recibo, fatura) é procurado no extrato e nas abas do caixa sem
   extrato: mesmo valor, data entre 15 dias antes e 5 dias depois do vencimento, e, quando houver, mesmo
   CNPJ. Documento sem pagamento vira sinalização “pode ter sido pago em dinheiro ou ser ressarcimento”
   (R-11).
3. R-10: um pagamento do extrato sem linha no caixa do cliente, mas com documento casado, usa o número do
   documento e o nome do beneficiário para baixar o título aberto, pelas mesmas regras da D-409.
4. O CNPJ da própria empresa (`--cnpj`) é ignorado na leitura do beneficiário. Arquivos escaneados da
   cliente não entram no repositório; os testes usam documentos sintéticos.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-413 — PC-33: tela “Fechamento do mês (simulação)” (24/11/2026)

Origem: responsável, 24/11/2026, “Tela de fechamento”, ao escolher o próximo item do plano. Executor Claude
Code. Leva para a tela a simulação das D-409 a D-412, sem mudar sua natureza.

1. Nova página `app/conciliacao/fechamento/`, a partir da Conciliação bancária, para quem pode operar a
   conciliação no escritório (mesma regra das demais telas; perfil de consulta e demonstração não enviam).
2. A pessoa escolhe a empresa e envia as fontes do mês: extrato Sicredi (obrigatório), francesinha, posição a
   receber e a pagar do mês anterior, caixa do cliente (aba do banco e abas sem extrato), extrato da aplicação,
   posição do mês para comparação e Razão da conta (PDF ou CSV). A simulação roda na própria requisição e o
   resultado aparece na mesma página: situação dos movimentos, sinalizações com motivo, aplicação, posição de
   títulos e comparação com o Razão. Um segundo botão devolve os mesmos relatórios em `.zip`.
3. **Nada é guardado:** os arquivos são lidos em memória (ou no arquivo temporário do próprio upload) e
   descartados ao fim da requisição; não há modelo, migração, lançamento, regra nem exportação. A resposta é
   privada (`no-store`). O CNPJ das posições precisa ser o da empresa escolhida, quando ela tiver CNPJ.
4. Documentos escaneados ficam fora da tela nesta etapa: o OCR leva cerca de 1 s por página e a requisição
   web tem limite de 30 s. Continuam pelo comando `simular_multifontes --documentos`; levar para a tela exige
   processamento em fila (decisão própria).
5. Protocolo de UI do AGENTS.md: diretrizes do ui-ux-pro-max consultadas (rótulos, retorno ao enviar, tabela
   em cartões no celular, indicação de espera); Watermelon e web-design-guidelines não estão disponíveis nesta
   sessão (mesmo limite registrado em V-441 e seguintes); verificação no navegador em 1366/375 px, claro e
   escuro, com dados sintéticos.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-414 — PC-33: leitura de guias, valor por extenso e linha digitável tolerante (25/11/2026)

Origem: responsável, 25/11/2026, “continue o desenvolvimento do plano levando em conta o que já foi feito”.
Executor Claude Code. Fecha as lacunas registradas na V-469 sem mudar a natureza da D-412: modo simulação,
OCR somente local, sem IA nem serviço externo.

1. **Guias e contas de consumo (linha de 48 dígitos, começa por 8):** a linha é aceita só com os quatro
   dígitos de bloco e o dígito geral conferidos (módulo 10 ou 11, conforme o identificador de valor). O valor
   vem da linha quando ela traz valor efetivo; o vencimento continua vindo do texto. O documento passa a ser
   do tipo “guia” e é procurado no extrato e no caixa como os demais documentos de pagamento.
2. **Linha digitável do boleto tolerante a separadores lidos errado** (dois-pontos, barra, falta de espaço
   entre campos). A segurança continua nos dígitos verificadores e na regra de confiança mínima da D-412.
3. **Valor por extenso** (“a quantia de seiscentos e cinquenta reais”): lido com tolerância a erros de
   grafia do OCR. Quando confirma o valor em algarismos, a leitura deixa de ser incerta; quando diverge, vale
   o algarismo e o documento recebe a observação “valor por extenso diferente; confirmar”. O extenso nunca
   substitui um valor em algarismos sozinho.
4. **Soma confere:** valor do documento igual à soma de outros dois valores da mesma página (ex.: parcelas
   de um recibo de ressarcimento) conta como leitura confirmada. O rótulo “Total a pagar” passa a ser lido.
5. Sem mudança nas regras de casamento (D-412 itens 2 e 3) nem no limite de tempo da tela (D-413 item 4).

Sem custo, IA, migração, deploy ou mensagem externa.

## D-415 — PC-33: transferências entre contas da própria empresa na simulação (25/11/2026)

Origem: responsável, 25/11/2026, “continue o desenvolvimento do plano levando em conta o que já foi feito”
(N-05 do plano, transferências Sicredi ↔ Caixa ↔ CEF). Executor Claude Code. Continua em modo simulação
(D-409): nada é gravado, lançado ou exportado.

1. Um movimento de uma conta da empresa (extrato ou aba do caixa sem extrato) forma par com o movimento de
   **valor igual e sinal oposto** em **outra** conta da empresa, com até 3 dias de distância, quando os dois
   lados trazem indício de transferência (TED, transferência, saque, depósito, “recebido de”, o CNPJ da
   própria empresa ou o nome de uma conta da empresa) e ao menos um deles cita a outra conta pelo nome da
   aba. Movimentos que já baixaram títulos ou casaram com a aplicação não entram.
2. Cada movimento forma no máximo um par. Havendo mais de um par possível, nenhum é formado e o caso vira
   aviso no relatório; não há escolha por proximidade de data entre candidatos empatados.
3. O par fica como “automático” (transferência entre contas), sem conta contábil atribuída: como lançar a
   transferência e se o caixa físico e a CEF entram no escopo continuam em aberto (Q-57). O rótulo da
   situação passa a ser “Automático (títulos, aplicação ou transferência)”.
4. O relatório lista os pares e os avisos. Na tela de fechamento, muda o rótulo da situação e entra a
   contagem “Transferências entre contas” junto às demais partes; os números dos cartões ficam alinhados
   mesmo com rótulos de alturas diferentes.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-416 — PC-33 (C-05): extrato da mesma conta importado em dois arquivos não gera movimento em dobro (25/11/2026)

Origem: responsável, 25/11/2026, “continue o desenvolvimento do plano”; correção C-05 do plano multifontes
(hipótese da revisão de 23/11, item 1a), confirmada por leitura de código: o reenvio só é barrado pelo hash do
arquivo e pelo FITID do OFX, então um PDF e um OFX (ou dois PDFs de períodos sobrepostos) da mesma conta
geram o mesmo movimento duas vezes, e no uso direto (D-393) cada cópia pode virar lançamento. Executor
Claude Code. As demais correções do plano já estão no `main`: C-02 e C-06 (D-396), C-04 e C-07 (D-397),
C-08 (D-397 a D-399), C-03 em parte (D-396 item 5, rótulo pela nota quando há fonte legível).

1. Ao processar um extrato bancário com conta financeira, cada movimento lido é comparado com os movimentos
   **da mesma conta vindos de outros arquivos**, não ignorados, com a **mesma data e o mesmo valor com
   sinal**. A comparação conta repetições: se o arquivo novo tem k movimentos com essa data e valor e os
   outros arquivos já têm m, os min(k, m) primeiros do arquivo novo são repetição.
2. A repetição é gravada como movimento **ignorado**, com o motivo e o arquivo de onde já tinha vindo. Assim
   fica fora do lançamento automático, da conciliação automática, da IA e da exportação, como qualquer
   ignorado; a pessoa pode restaurá-lo no próprio movimento se não for repetição. O histórico não entra na
   comparação, porque OFX e PDF descrevem o mesmo movimento de formas diferentes.
3. Vale para todos os escritórios (só afeta cópias exatas da mesma conta). O processamento conta essas
   repetições entre os ignorados; no movimento e no resultado do uso direto, a situação aparece como
   “Repetido de outro extrato · não lançado”, com o nome do arquivo de origem.
4. Sem efeito retroativo: movimentos já gravados não mudam.

Sem migração, custo, IA ou mensagem externa; publicação só com autorização.

## D-417 — PC-33: posição de títulos por NF em planilha e detalhe de cada movimento na tela (25/11/2026)

Origem: responsável, 25/11/2026, “faça o 1 e o 2”, ao escolher, entre os itens que não dependem de
resposta externa, a posição de títulos exportável (R-07) e o detalhe de cada movimento (seção 6, item 3 do
plano). Executor Claude Code. Continua em modo simulação (D-409): nada é gravado, lançado ou exportado.

1. **Posição de títulos em `.xlsx` (R-07):** a simulação passa a gerar `posicao-titulos.xlsx`, com uma aba
   “A receber” e outra “A pagar”, uma linha por NF e parcela: código e nome do cliente ou fornecedor, NF,
   parcela (n/m), emissão, vencimento, valor da parcela, saldo na abertura, baixado no mês, saldo final,
   situação (em aberto, baixado, baixa parcial), data e conta de cada baixa e, quando houver a posição do
   Domínio do mês, o resultado da comparação. Uma aba “Resumo” traz os totais e avisa que é simulação. Os
   valores ficam como números e as datas como datas, para filtrar e somar. Vai no `.zip` da tela e na pasta
   do comando; o `posicao.csv` continua igual.
2. **Detalhe de cada movimento na tela de fechamento:** nova seção “Movimentos do mês”, com todos os
   movimentos (extrato e abas do caixa) e, em cada um, como foi explicado: títulos baixados, juros, natureza
   pelo caixa, aplicação, transferência, documento escaneado, linhas do caixa e títulos da francesinha usados
   e os motivos da sinalização. Filtro por situação. Só leitura: escolher título, definir conta ou “aplicar
   sempre” continuam dependendo da decisão sobre lançamento real.
3. Protocolo de UI do AGENTS.md na mudança de tela.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-418 — PC-33: empréstimo e fatura do cartão identificam o pagamento na simulação (25/11/2026)

Origem: responsável, 25/11/2026, “faça o 3 e o 4”, ao escolher ler o cronograma do empréstimo e a fatura do
cartão (F4 e F5 do plano) só para identificar o pagamento. Executor Claude Code. Continua em modo simulação
(D-409): nada é gravado, lançado ou exportado.

1. **Empréstimo Sicredi (“Consulta de Empréstimos — Parcelas do Título”, PDF texto):** lê número do título,
   data de liberação e cada parcela (número, situação, vencimento, pagamento e valor). A débito do extrato de
   **mesmo valor** de uma parcela liquidada, com data até 3 dias da data de pagamento, fica identificado como
   “Empréstimo nº · parcela n/total”. Juros e principal **não** são separados: o cronograma só traz o total
   (Q-55). O relatório lista as parcelas pagas no mês sem débito no extrato e o saldo das parcelas a vencer.
2. **Fatura do cartão Sicredi (PDF texto):** lê cartão (final), vencimento, total da fatura e as transações.
   O débito do extrato com o total da fatura, até 3 dias do vencimento, fica identificado como “Fatura do
   cartão final … (venc. …)”. As despesas da fatura são listadas no relatório; lançar o total ou cada despesa
   continua em aberto (Q-56).
3. Os dois documentos só **identificam**: o movimento fica “identificado”, nunca “automático”, e nenhuma
   conta é atribuída. Se o caixa do cliente já descreveu o movimento, a descrição do caixa é mantida ao lado.
4. Comando (`--emprestimo`, `--fatura-cartao`, podem repetir) e tela de fechamento (dois campos opcionais).
   O empréstimo da CEF fica como está, sem cronograma.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-419 — Resultado do extrato: indicador sem estourar no celular e ignorados fora dos “não conferidos” (25/11/2026)

Origem: responsável, 25/11/2026, “faça o 3 e o 4”, para dois problemas vistos na V-473 na tela “Resultado do
extrato”. Executor Claude Code, com a delegação da D-393 (apresentação no uso direto, como D-398/D-399).

1. Em 375 px, “Não comparável” passava da largura do cartão “Diferença nas variações”: texto no lugar de
   número passa a usar tamanho menor e quebra normal.
2. No uso direto, o cartão “Movimentos conferidos” passa a dizer “N não conferidos · M ignorados”: os
   movimentos ignorados (inclusive os repetidos de outro extrato, D-416) saem da contagem de não conferidos.
   A **variação do extrato não muda**: ela compara o arquivo inteiro com o Razão do período, e os movimentos
   ignorados também são movimentos do banco nesse período (a observação da V-473 sobre a variação não
   procede). O relatório da conferência (`reconciliation-conference-v1`) e o CSV continuam iguais.

Sem migração, custo, IA ou mensagem externa; publicação só com autorização.

## D-420 — PC-33: respostas propostas com evidência e padrões provisórios na simulação (25/11/2026)

Origem: responsável, 25/11/2026, “sim, comece pelo grupo 2”, depois de lhe ser proposto pesquisar nos arquivos
da própria cliente as perguntas Q-50 a Q-66 que têm evidência, ligar as respostas como padrões provisórios só
na simulação e reescrever as perguntas como “confirma que é assim?”. Executor Claude Code. **Não responde as
perguntas**: a contadora confirma. Continua em modo simulação (D-409).

Evidências (V-477): Razão de setembro/2026 da conta Sicredi (163 lançamentos, importado pelo agente; backup
de 24/11), plano de contas da SURIA (empresa 212, 4.134 contas, descoberta D-373), posições CR/CP de 09 e
10/2026, francesinha e caixa de outubro.

1. **Contas sugeridas (Q-50, Q-53, Q-54, Q-56, Q-57, Q-66):** a simulação passa a mostrar, para cada parte, a
   conta que a contadora usou em setembro para o mesmo tipo de movimento, procurada **pelo nome** no plano da
   empresa, marcada “sugerida — a confirmar”. Nunca vira lançamento. Prática observada em setembro: cobrança e
   PIX recebidos contra COBRANÇA; pagamentos (boleto, PIX, folha e fatura do cartão) contra PAGAMENTO DE
   FORNECEDORES; aplicação e resgate contra APLICAÇÃO SICREDINVEST AUTOMATICO; tarifas contra DESPESAS
   BANCÁRIAS; saque e transferência contra CAIXA e CAIXA ECONOMICA FEDERAL; guias contra FGTS, SIMPLES e ICMS
   DIFERENCIAL; consignado contra EMPRESTIMOS CONSIGNADOS; PIX aos sócios contra EMPRÉSTIMO AO SÓCIO / A SÓCIA
   (meio a meio); parcela do empréstimo dividida entre o contrato (principal) e JUROS PASSIVOS. Para a baixa
   do título (R-07), a conta analítica do cliente ou fornecedor é procurada pelo nome (149 de 151 clientes e
   15 de 17 fornecedores das posições têm conta com o mesmo nome); juros recebidos em JUROS ATIVOS;
   rendimento e IRRF da aplicação em RECEITA DE APLICAÇÕES FINANCEIRAS e IRRF S/ APLICAÇÃO FINANCEIRA (o
   plano também tem contas de provisão; a confirmar). Sem a conta no plano, não há sugestão.
2. **“Seu Nº” da francesinha (Q-52):** o formato `*1NNNNNNPP` traz a NF (6 dígitos) e a parcela (2 dígitos):
   51 de 51 NFs decodificadas de outubro existem no caixa. Passa a ser usado como referência da NF quando o
   caixa não traz a nota. A parcela não é usada, porque a posição do Domínio numera só as parcelas em aberto.
   O formato `XX0000nnnn` é uma numeração sequencial sem relação com a NF (36 de 36) e não é usado.
3. **Tolerância de valor (Q-58):** fica em zero. Em outubro nenhuma sinalização foi causada por centavos; o
   único caso de 1 centavo (parcelas de 3.317,47 e 3.317,46) só decide qual parcela baixar.
4. **“Total Geral” dos `.xls` (Q-59):** a diferença é sempre um título sem saldo que o relatório não detalha
   (CP 09: NF de 793,40 paga, ausente das linhas; CR 10: NF com valor zero na linha e 9.110,46 no total); o
   saldo fecha. O aviso passa a dizer isso; o leitor continua usando as linhas.
5. **Conflitos levados à contadora, sem escolher:** PIX ao marketplace foi lançado em setembro como pagamento
   de fornecedor, não como propaganda (R-12, Q-51); PIX de “distribuição de lucros” no caixa foi lançado como
   empréstimo aos sócios; folha e fatura do cartão foram para PAGAMENTO DE FORNECEDORES.
6. A mensagem à CONTAD é reescrita com as evidências, pedindo confirmação. Envio continua dependendo de
   autorização do responsável.

Sem custo, IA, migração, deploy ou mensagem externa.

## D-421 — PC-33: desenho do lançamento real multifontes e do lote 19 com várias partidas (25/11/2026)

Origem: responsável, 25/11/2026, “Sim, grupo 1”, depois de lhe ser proposto decidir, com a delegação da D-393,
como funcionará o lançamento real quando as contas forem confirmadas e como fica o lote 19 com várias partidas.
Executor Claude Code. Resolve o conflito com a D-393 apontado no plano (risco 12.1-2) **pelo desenho**, sem
revogá-la. Nada é lançado nesta decisão: o lançamento real continua bloqueado pelas confirmações abaixo.

1. **Divisão sem lançamento em dobro:** o lançamento do **banco** (banco × conta da regra) continua sendo do uso
   direto (D-393), com as regras aprendidas do Razão — que em setembro já levam cobrança a COBRANÇA e pagamentos a
   PAGAMENTO DE FORNECEDORES. O multifontes gera **só o que ninguém gera hoje**: os lançamentos de **baixa** que a
   CONTAD fazia no Domínio (R-07), um por título: COBRANÇA × conta do cliente pelo valor nominal; COBRANÇA × juros
   pela diferença; conta do fornecedor × PAGAMENTO DE FORNECEDORES. Data = data do movimento do banco; histórico
   com a NF e a parcela (“Baixa NF 29740 parc. 3 — francesinha 26/000001-1”), como pede R-08.
2. **O que nunca gera baixa:** movimento sinalizado; título “identificado” sem estar na posição de abertura;
   natureza pelo caixa (já é do lançamento do banco); aplicação, transferência, empréstimo e cartão (lançamento
   do banco pela regra; divisão de juros do empréstimo só com a fonte da Q-55).
3. **Condições para lançar de verdade** (todas): contas confirmadas pela contadora (Q-50 e Q-53, hoje só
   propostas na D-420); o mês com Razão recebido (mesma regra da D-393 item 3); a baixa ainda não feita no
   Domínio para aquele título (a posição do mês, quando houver, não pode já trazê-lo baixado — senão é
   sinalizado como possível baixa em dobro); e a gravação das fontes do mês, que hoje não existe (D-413: nada é
   guardado) e exige decisão própria sobre guarda de arquivos.
4. **Lote 19 com várias partidas:** continua só o tipo “X” (um débito, um crédito), o único da especificação já
   usada e ainda sem importação real (V-428). Um lançamento com um lado único e vários do outro (ex.: parcela do
   empréstimo = principal + juros contra o banco) vira **um par X por partida**, com a mesma conta do lado único;
   os totais e as contas não mudam, só o Razão mostra uma linha por par. Composições com vários débitos e vários
   créditos continuam recusadas. Os tipos “D”, “C” e “V” do leiaute só depois da importação real de teste.
5. **Prévia agora:** a simulação passa a listar os lançamentos de baixa que **seriam** gerados
   (`lancamentos-previstos.csv`, com as contas sugeridas da D-420), sem arquivo `.txt`: um lote de baixas de
   outubro importado na empresa real duplicaria as baixas que a CONTAD já fez à mão. Título ausente da posição
   do Domínio do mês (o relatório não detalha quitados, Q-59) ou com saldo menor conta como já baixado lá; os
   juros acompanham o título da mesma cobrança.
6. **Conta do cliente/fornecedor pelo código (refina a D-420 item 1):** o código do cliente ou fornecedor na
   posição CR/CP do Domínio é o próprio código da conta analítica (147 de 151 clientes e 17 de 19
   fornecedores de setembro). A sugestão usa o código primeiro e o nome só quando o código não é conta do
   grupo; nome repetido sem código vira “escolher”, nunca soma de contas.
7. **Documentos escaneados na tela:** não decidido aqui. A análise com opções, números e recomendação está em
   `docs/planejamento/analise-documentos-escaneados-na-tela-2026-11-25.md`; a escolha envolve guarda de
   dados pessoais e possível custo, que são do responsável.

Sem migração, custo, IA, deploy ou mensagem externa.

## D-422 — PC-33: medição do OCR na máquina web de produção (25/11/2026)

Origem: responsável, 25/11/2026, “pode medir o OCR em produção”, autorizando o passo 1 da análise de documentos
escaneados (D-421 item 7). Executor Claude Code.

1. **Escopo autorizado:** uma página **sintética** (boleto e DANFE fictícios, no formato dos scans reais: A4,
   JPEG colorido 2448×3456 a 300 dpi), enviada por `fly ssh sftp` para `/tmp` da máquina `web` e medida com o
   mesmo caminho de `ocr_pdf_pages` (pypdfium2 `scale=3`, Tesseract `por`, psm 4 e psm 6). Nenhum dado da
   cliente saiu da máquina local; nenhum deploy, mudança de configuração, escala de máquina ou custo. Os
   arquivos de teste foram apagados ao terminar.
2. **Não decide a opção** para os scans na tela: o resultado (V-479) e a análise atualizada voltam ao
   responsável, porque as opções restantes envolvem custo de máquina ou mudança de onde o OCR roda.

## D-423 — PC-33: validação local do OCR no navegador (opção D) (25/11/2026)

Origem: responsável, 25/11/2026, “Sim, validar a D”, sobre o passo 2 da análise de documentos escaneados
(D-422). Executor Claude Code.

1. **Escopo autorizado:** instalar `tesseract.js` 7.0.0 (Apache-2.0, npm, `--ignore-scripts`) numa pasta
   temporária fora do repositório e ler os scans de outubro **na máquina local**, com o mesmo modelo `por` do
   Tesseract nativo, comparando com a simulação nativa. Uma página fictícia foi lida também num navegador
   (Chromium do app), servida por um servidor local temporário. Nenhum dado da cliente saiu da máquina; nada
   entra no repositório nem em produção; sem custo.
2. **Não implementa nem escolhe a opção:** o resultado (V-480) volta ao responsável. Se a D for escolhida, a
   implementação exige decisão própria (bibliotecas servidas pelo CICA, leitura do PDF no navegador e tela).



## D-424 — Fechamento por recibo como módulo global (26/11/2026)

Origem: dono, 26/11/2026 (via sessão de migração): o fechamento por recibo do HubFedrizzi é função GLOBAL,
ofertada a todos os escritórios, não só Fedrizzi. Executor Claude Code.

1. **Módulo `closing`** ("Fechamento por Recibo"), `ProductModule.Code.CLOSING`: desligado por padrão e fora
   do autosserviço (`NOT_SELF_SERVICE_MODULE_CODES`, como Contraprova). Liga por console da plataforma ou
   `provision_office` (Fedrizzi). Migrações aditivas: `hub.0093`, `hub.0094` e `closing.0001`.
2. **Baixa só sem dúvida:** valor dentro da tolerância do layout (padrão R$ 0,99), valor zerado (se o layout
   permitir) ou layout só de leitura baixam o item do checklist (`OperationalActivity`). Divergência e falta de
   referência esperam uma pessoa, que aceita (motivo obrigatório, evidência humana) ou rejeita. Mais de uma guia
   candidata não é adivinhada.
3. **Referência da conferência:** `hub.FiscalGuide` (Integra da plataforma) ou outro documento lido
   (EFD x guia de ICMS, ISS x DMS). Serpro próprio, Drive fiscal, fila Redis, pasta única de entrada, envio ao
   cliente e e-mail de divergência do legado ficam fora desta versão.
4. **Layouts** entram como rascunho (`import_closing_layouts`) e só leem depois de ativados com amostra que lê
   todos os campos. Dados históricos (recibos já lidos) são da conversão do importador legado.
5. **Sem deploy e sem custo** nesta decisão. Ligar o módulo em produção exige o OK do dono.


## D-430 — Blocos RPA do HubFedrizzi como módulos por escritório (26/11/2026)

Origem: dono, 26/11/2026 (sessão de migração): folha, planilha da folha, FGTS Digital, DET, FAP e
Admissões são funções SÓ da Fedrizzi, por flag de escritório. Executor Claude Code.

1. **Fila RPA genérica** (`apps.rpa`) com reserva por token rotativo, heartbeat, fases sem volta
   (`incerto`, nunca repete sozinho), grupo exclusivo do desktop, artefatos com hash e segredo
   barrado na carga/resultado. Rotas `/api/agent/v2/rpa/`, atrás de `RPA_AGENT_ENABLED` (desligado).
2. **Cinco módulos** (`folha`, `fgts`, `det`, `fap`, `admissions`), desligados por padrão, fora do
   autosserviço; `provision_office` os liga. Migrações aditivas (`hub.0095/0096` + uma por app).
3. **Travas do legado mantidas** e movidas para o servidor: lista autorizada por escritório,
   confirmação do cálculo, conferência de valor feita pelo servidor, três travas de emissão do FGTS,
   PDF do FAP validado pelo servidor, DET só lista de não lidas, admissão com revisão humana.
4. **Fora desta decisão:** motor pywinauto/Playwright (executor externo do agente), validação em
   Domínio/portal reais (V-490), integração com `closing`/`delivery`/pastas (outras sessões).
5. Sem deploy e sem custo. Ligar qualquer módulo em produção exige OK do dono.

## D-431 — PC-33: contagem das fontes da SURIA que existem no Domínio da CONTAD (30/11/2026)

Origem: responsável, 30/11/2026, “pode consultar a tabela de extratos da SURIA pelo agente e consulte sobre
todos arquivos, pensando que o diferencial do sistema é o agente no servidor, então quanto mais puxar de lá,
melhor”, e depois “Sim, preparar o script”. Executor Claude Code. Objetivo: saber, antes de pedir arquivos à
cliente (mensagem do PC-33), quais fontes do fechamento multifontes já estão no Domínio da CONTAD.

1. **Por que script e não agente:** o agente 1.0.13 da CONTAD roda em modo carteira e só executa leituras fixas
   (Razão, títulos/baixas e descoberta de planos); a leitura de `CTEXTRATO_BANCARIO_LANCAMENTO_ITEM` só existe no
   modo antigo de empresa única e nunca rodou na CONTAD. Não há acesso remoto ao SVAPL02 (D-373) nem conector MCP
   instalado lá. Segue o padrão dos inventários anteriores (D-323, `inspect-contad-*.ps1`): o responsável roda
   no SVAPL02, com a credencial EXTERNO digitada na janela, e devolve o JSON.
2. **O que o script lê:** só metadados (tabelas, views e colunas do esquema `bethadba`) e **contagens de linhas**
   da empresa informada, no total e por mês de 09/2026 a 11/2026 nas colunas de data. Nunca seleciona valores,
   nomes, históricos, documentos ou saldos; nunca escreve no Domínio; não lê a configuração do agente nem o DSN;
   não envia nada pela rede. Tabela sem coluna de código de empresa não é contada (contaria outras empresas).
3. **Escopo fixo:** a empresa da SURIA, conferida pelo SHA-256 do código digitado (o código não fica no script,
   que é público). Janela 01/09/2026 a 01/12/2026. Famílias de tabelas por nome: extrato bancário e integração
   bancária do Domínio (`CTEXTRATO*`, `*ICEBERG*`, conciliação), cobrança/boletos/retorno, títulos e baixas
   (`efentradas*`/`efsaidas*`/`efservicos*`), guias e impostos, folha (`FO*`), aplicação/empréstimo/cartão/contas
   financeiras, documentos anexados e caixa.
4. **Limites:** até 2.500 objetos selecionados, até 4 colunas de data por tabela, 120 s por consulta e 30 min no
   total. Erro numa tabela (por exemplo, sem permissão) fica registrado só com o SQLState e a leitura continua;
   estouro de tempo grava o relatório como incompleto. Mensagens do driver nunca são exibidas.
5. **O resultado é diagnóstico:** contagem não prova semântica nem que a fonte substitui o arquivo da cliente.
   Cada fonte encontrada vira, se fizer sentido, contrato próprio do agente com decisão própria. Até lá a
   mensagem à cliente só pede o que comprovadamente não está no Domínio (pedido do responsável, 30/11).

Sem custo, IA, deploy, migração ou mensagem externa. Execução no SVAPL02 depende do responsável.

## D-432 — PC-33: extrato e posição de títulos lidos do Domínio pelo agente 1.0.14 (30/11/2026)

Origem: responsável, 30/11/2026, “Sim, seguir o plano”, sobre a proposta feita depois do resultado da D-431
(V-491: extrato importado da SURIA no Domínio com 163/166 itens em 09/10, posição de títulos e guias presentes;
francesinha, aplicação, empréstimo bancário, cartão e documentos ausentes). Executor Claude Code. Objetivo: o
agente trazer do Domínio o que hoje a cliente envia como arquivo, começando pelo extrato e pela posição.

1. **Nova família de coleta “fontes do fechamento”** (`dominio-sources-snapshot-v1`, contrato em
   `contracts/sources/`), separada do Razão e dos títulos, com o mesmo rigor: manifesto com SHA-256 de cada
   consulta, escopo com revisão (hash canônico), duas leituras idênticas antes de enviar, limite de linhas e
   bytes, valores validados por tipo, falha só com código (`source_changed`, `source_contract`,
   `source_unavailable`). Só leitura; nada é gravado no Domínio. Fila própria (`api/agent/v2/sources/*`), só para
   agente oficial em carteira ativa; roda isolada depois do Razão e dos títulos, sem atrasar os dois.
2. **Extrato importado** (`kind=statement`), por empresa e competência: cabeçalhos de
   `CTEXTRATO_BANCARIO_LANCAMENTO` cuja `COMPETENCIA` cai no mês (empresa, extrato, competência, conta, saldo
   inicial, natureza e origem brutas) e seus itens de `_ITEM` (data, histórico, documento, valor, tipo D/C,
   origem, versão) com a quantidade de vínculos em `_ITEM_LANCTO`. Natureza/origem não são interpretadas.
3. **Posição de títulos numa data** (`kind=title_position`), a receber (`efsaidas*`) e a pagar (`efentradas*`):
   parcelas de notas com data de saída/entrada anterior ao corte cujo pagamento em dinheiro (tipo 1) até o corte
   é menor que o valor da parcela — **superconjunto** das abertas —, todas as baixas dessas parcelas até o corte,
   o cabeçalho da nota (número, série, datas, cliente/fornecedor, situação e cancelamento) e o cadastro da parte
   (código, nome e CPF/CNPJ). O saldo é calculado no CICA pela regra da D-394; a consulta não decide o que está
   aberto. Serviços ficam de fora, como na D-394.
4. **Dados pessoais:** nomes e CPF/CNPJ de clientes e fornecedores e o histórico do extrato (que traz CPF/CNPJ de
   PIX) são os mesmos que a cliente já envia nos `.xls` e no extrato; ficam no arquivo privado da coleta
   (`ReconciliationSourceFile`), com o mesmo acesso das demais fontes da conciliação. Folha e guias ficam fora
   desta decisão.
5. **Uso no CICA:** só no Fechamento do mês (simulação, D-409/D-413), com o botão “Buscar do Domínio” por
   empresa e mês, que pede o extrato do mês e as posições de abertura (fim do mês anterior) e de referência (fim
   do mês). Uma vez recebidos, substituem o upload do extrato e dos `.xls`. O uso direto (D-393) não muda.
6. **Prova antes de valer:** o extrato de 10/2026 do Domínio tem de bater item a item com o PDF do Sicredi já
   recebido, e as posições de 30/09 e 31/10 com os `.xls` 09 e 10 (231/82 parcelas, saldos 244.631,35 e
   70.103,88 em setembro). Divergência vira registro em VALIDACOES, não ajuste silencioso.
7. **Publicação:** agente 1.0.14 com CI, MSI e atualização a partir do 1.0.13; servidor antes do agente.
   Merge, deploy, release do agente e instalação no SVAPL02 dependem de autorização do responsável.

Sem custo, IA ou mensagem externa. Migração aditiva (nova tabela de coletas).

## D-433 — PC-33: baixa tipo 5 quita o principal na posição de títulos lida do Domínio (30/11/2026)

Origem: prova da D-432 item 6 (V-492), autorizada pelo responsável em 30/11/2026 (“pode tu fazer esse processo
pela tela”, “Sim, pode baixar”, “Sim, pode rodar”). Executor Claude Code.

1. **Fato:** com a regra da D-394 (principal = tipo 1 − tipo 2 − tipo 3 + tipo 4), a posição da SURIA lida do
   Domínio trouxe 404 parcelas a receber e 104 a pagar a mais que os `.xls` do próprio Domínio (todas antigas,
   2006–2025, situação da nota 0). Todas têm baixa tipo 5, que fica fora da lista da D-394. Somando o tipo 5 ao
   principal, as quatro posições (receber/pagar em 30/09 e 31/10) batem parcela a parcela com os `.xls`:
   231/82 e 229/88 parcelas, mesmos saldos (244.631,35/70.103,88 e 282.869,56/68.055,28), nenhuma sobra.
2. **Regra:** no saldo da posição de títulos do Fechamento do mês (D-432), principal = tipo 1 − tipo 2 −
   tipo 3 + tipo 4 + tipo 5. O nome do tipo 5 no Domínio (provavelmente “Devolução”, coluna seguinte a
   Desconto no relatório) não foi confirmado; a regra vale pelo efeito provado no saldo, não pelo nome.
3. **Escopo:** só a posição de títulos da D-432. A interpretação automática das baixas no uso direto (D-394)
   não muda: parcela com tipo 5 continua sem interpretação automática (D-394 item 4) até decisão própria.
   A consulta do agente já traz o tipo 5; não há versão nova do agente.

## D-434 — PC-33: documentos escaneados lidos no navegador do Fechamento do mês (opção D) (30/11/2026)

Origem: responsável, 30/11/2026, escolha “D: OCR no navegador” entre as opções da análise de documentos
escaneados (passo 8 da seção 27 do plano multifontes; medições D-422/V-479 e D-423/V-480). Executor Claude
Code. Leva para a tela a leitura dos escaneados que hoje só existe no comando (D-412), sem mudar a regra da
D-413 de não guardar nada.

1. **Onde roda o OCR:** no navegador de quem usa a tela. O PDF escolhido não é enviado ao servidor: o navegador
   converte cada página em imagem com `pdf.js` (`pdfjs-dist` 4.10.38, Apache-2.0) na mesma escala do comando
   (3×, como o `pypdfium2`) e lê com `tesseract.js` 7.0.0 e `tesseract.js-core` 7.0.0 (Apache-2.0), com o mesmo
   modelo `por` da validação (tesseract-lang 4.1.0, SHA-256 `c4932b93…7deb`), psm 4 em todas as páginas.
2. **O que vai ao servidor:** o resultado do OCR de cada página em TSV (palavras, posição e confiança), dentro
   da própria requisição da simulação, nunca a imagem nem o PDF. O servidor interpreta com o mesmo código do
   comando (`_tsv_text`, `extract_document`, boleto repetido e fatura de várias páginas), que foi o caminho
   validado na V-480; reescrever a interpretação em JavaScript duplicaria as regras e poderia divergir. O texto
   lido tem os mesmos dados pessoais que os demais arquivos da simulação e segue a D-413: lido em memória e
   descartado ao responder.
3. **Segunda leitura (psm 6):** como no comando, só nas páginas cujo valor não foi lido. O navegador envia o
   TSV da primeira leitura a um endereço próprio, que responde só os números das páginas a reler, sem guardar
   nada; o navegador relê essas páginas e junta as duas leituras ao enviar a simulação.
4. **Bibliotecas servidas pelo CICA**, em `static/hub/vendor/` com as licenças, sem CDN. A CSP da página não
   muda: os workers são do próprio domínio (sem `blob:`), `pdf.js` roda sem `eval`, e a compilação do WASM fica
   dentro do worker. O navegador pode guardar em cache o modelo `por` (não é dado da cliente).
5. **Limites:** até 5 PDFs por simulação, 300 páginas e 100 MiB por PDF (os do comando); TSV de até 256 KiB por
   página e 8 MiB no total; acima disso a tela recusa com mensagem. Página sem texto é ignorada, como no comando.
6. **Mantém-se:** o comando `simular_multifontes --documentos` continua (opção A), e a tela segue em modo
   simulação. Lançamento real, guarda de arquivos e máquina própria para OCR continuam fora (D-421, opção C).
7. **Prova antes de publicar:** com os scans de outubro da SURIA, localmente e sem enviar dados da cliente para
   fora da máquina, a tela tem de ler os mesmos documentos da V-480 (46 a 47 pagamentos com valor) e a
   simulação dar os mesmos 184 movimentos. Publicação depende de autorização do responsável.

Sem custo, IA, migração ou mensagem externa.

## D-435 — PC-33: teste local do PDFium no navegador para os escaneados (01/12/2026)

Origem: responsável, 01/12/2026, “Testar PDFium no navegador”, depois da V-495 (com o pdf.js a tela liga 43 de
47 documentos; com as imagens do pypdfium2 o tesseract.js bate com o nativo em 13 de 14 páginas divergentes).
Executor Claude Code. Só teste; não muda a D-434.

1. **Escopo autorizado:** baixar `@embedpdf/pdfium` 2.15.1 (MIT; PDFium compilado para WebAssembly, licença do
   PDFium BSD-3-Clause) com `npm pack --ignore-scripts` numa pasta temporária fora do repositório, conferir a
   integridade e usá-lo no navegador, num servidor local descartável, para desenhar as páginas dos scans de
   outubro com a mesma chamada do pypdfium2 (`FPDF_RenderPageBitmap`, escala 3, fundo branco, anotações) e
   ler com o tesseract.js da D-434.
2. **Critério:** nas 14 páginas divergentes, ficar perto do pypdfium2 (13 de 14); em outubro inteiro, 46 a 47
   pagamentos ligados e os mesmos 184 movimentos (D-434 item 7). Medir também o tempo.
3. **Não decide a troca:** o resultado volta ao responsável. Substituir o pdf.js pelo PDFium na tela (mais
   ~4,6 MB servidos pelo CICA) exige decisão própria. Nada vai ao repositório nem a produção; os dados da
   cliente ficam na máquina local e as cópias temporárias são apagadas ao fim.

Sem custo, IA, deploy ou mensagem externa.

## D-436 — PC-33: PDFium no lugar do pdf.js para os escaneados da tela (01/12/2026)

Origem: responsável, 01/12/2026, “Sim, trocar”, depois da V-496 (com o PDFium a tela liga 46 de 47
documentos de outubro e dá os mesmos 184 movimentos do comando; com o pdf.js, 43). Executor Claude Code.
Altera só o item 1 da D-434 (como a página vira imagem); o resto da D-434 continua valendo.

1. **Desenho da página:** `@embedpdf/pdfium` 2.15.1 (MIT; PDFium BSD-3-Clause) num worker do próprio CICA, com
   a mesma chamada do comando (`FPDF_RenderPageBitmap`, bitmap BGR, fundo branco, `FPDF_ANNOT`, escala 3,
   tamanho arredondado para cima) e cinza pela fórmula do Pillow. O pdf.js sai do código e dos estáticos.
2. **CSP sem mudança:** o WASM do PDFium só compila dentro do worker, como o do tesseract.js; a página continua
   com `script-src 'self'`.
3. **Estáticos:** `pdfium.wasm` (4,6 MB) e `index.browser.js` (0,3 MB) em `static/hub/vendor/pdfium/` com as
   duas licenças; o `sourceMappingURL` é removido, como nos demais.
4. **Prova antes de publicar:** a tela, com o código novo, tem de repetir a V-496 com os scans de outubro (46 a
   47 pagamentos ligados, 184 movimentos). Publicação depende de autorização do responsável.

Sem custo, IA, migração ou mensagem externa.

## D-437 — PC-33: o sistema decide pelo histórico da cliente; a CONTAD só responde o que não está nos dados (01/12/2026)

Origem: responsável, 01/12/2026, sobre a mensagem com 18 perguntas: “a cliente não queria que a IA tivesse esse
feeling para analisar os dados e tomar decisões? preciso que tu procure na Domínio essas coisas, e diminuir
isso”. Executor Claude Code. Muda a D-420 item 1, 5 e 6 (“a confirmar pela contadora”) e o tratamento de
Q-50 a Q-59, Q-61, Q-63, Q-64, Q-66 e Q-67.

1. **Regra:** onde o histórico da própria empresa no Domínio mostra como a CONTAD lança (contas, desdobramento,
   padrão do histórico), o sistema segue esse padrão sem perguntar. Onde o histórico não decide (padrão
   misturado, conta ausente, caso novo), o movimento vai para a lista de pendências com o motivo e a sugestão;
   a decisão da contadora na tela vira regra da empresa (R-06). Não há pergunta prévia sobre conta ou padrão.
2. **Decididas assim, sem pergunta:** contas de passagem e baixa por cliente/fornecedor (Q-50); juros, multa e
   desconto (Q-53); aplicação, rendimento e IRRF (Q-54); empréstimo (Q-55); cartão (Q-56); caixa e Caixa
   Econômica (Q-57); folha, guias e sócios (Q-66); marketplace (Q-51) — pelo padrão do histórico, com conflitos
   resolvidos pelo uso mais recente e frequente e marcados na pendência quando não houver maioria clara.
   “Seu Nº” (Q-52) e tolerância zero (Q-58) seguem a D-420 como decisão do sistema. Q-59 deixa de bloquear: o
   `.xls` não é mais fonte (D-432). Baixa tipo 5 (Q-67) segue a D-433; o nome é buscado no Domínio (D-438).
   Q-64 (produto de referência) sai da lista. Q-61 fica decidida: a posição oficial é a do CICA; a do Domínio
   serve para conferir.
3. **Continua com a CONTAD (não está nos dados):** critério de aceite e quem valida (Q-60); quem importa o
   arquivo no Domínio e quando (Q-62); como e até quando chegam os arquivos do mês, inclusive o formato do
   extrato da Caixa Econômica (Q-65 com Q-63).
4. **Limites que não mudam:** tudo segue em simulação até a decisão do lançamento real (D-421, conflito com a
   D-393); nada é lançado no Domínio sem a importação de teste (Q-62). A evidência de setembro (D-420) vale até
   a busca no histórico (D-438) ampliar ou corrigir; o que mudar fica registrado em VALIDACOES.

Sem custo, IA paga, deploy ou mensagem externa.

## D-438 — PC-33: busca no Domínio do padrão de lançamentos da SURIA em 13 meses (01/12/2026)

Origem: a mesma instrução da D-437 (“procure na Domínio essas coisas”). Executor Claude Code. Segue o modelo da
D-431: não há acesso remoto ao SVAPL02 (D-373) nem consulta livre pelo agente; o responsável roda um script no
servidor, com a credencial EXTERNO digitada na janela, e devolve o JSON.

1. **Escopo:** só a empresa da SURIA (mesmo SHA-256 do código da D-431) e só leitura. Lançamentos contábeis
   (`CTLANCTO`) de 01/10/2025 a 01/11/2026 (13 meses, antes do CICA), agregados no próprio servidor: por par de
   contas débito/crédito e modelo de histórico (maiúsculas, dígitos trocados por `#`, até 3 palavras) —
   quantidade, soma, meses e lotes; por formato de lote (contas de cada lado) — quantidade e modelo. Nome e
   classificação das contas que aparecem (o plano já está no CICA pela D-373). Tabelas de domínio pequenas cujo
   nome indica tipo de baixa ou de pagamento, sem coluna de empresa, até 30 linhas (para o nome do tipo 5).
2. **Não sai do servidor:** linha a linha de lançamento, valor individual, número de documento, histórico
   inteiro. Nada é gravado no Domínio; nada é enviado pela rede; mensagens do driver nunca são exibidas.
3. **Limites:** até 200.000 linhas lidas, 3.000 pares e 1.500 formatos de lote no relatório (os mais
   frequentes), 120 s por consulta e 30 min no total; estouro vira relatório incompleto, nunca parcial como
   completo.
4. **Uso:** o JSON fica fora do repositório. A análise atualiza as regras da simulação (D-420/D-437) e é
   registrada em VALIDACOES; regra que mudar a simulação entra com teste. Teste de CI Windows sintético, como
   na D-431.

Sem custo, IA, deploy ou mensagem externa. Execução no SVAPL02 depende do responsável.

## D-439 — PC-33: baixa de título emitido no próprio mês pela nota citada (01/12/2026)

Origem: comparação de outubro com o Razão da CONTAD (V-500) e pedido do responsável (“Sim, implemente”).
Executor Claude Code. Complementa a D-409 (passo 3 e 4 do motor) e segue a regra da D-437 (o sistema faz o que o
histórico da empresa mostra).

1. **Problema:** a posição de abertura (`.xls` ou agente, D-432) só tem títulos abertos na data de corte. Nota
   emitida e paga no mesmo mês não aparece nela nem na posição do fim do mês; a simulação só a identificava
   (“citado no caixa, fora da posição de abertura”). Em outubro, a contadora baixou essas notas na conta do
   cliente/fornecedor pelo valor pago: os 12 títulos da francesinha (10.718,04) e 23 de 31 pagamentos têm partida
   igual no Razão; nos outros 8 o banco foi lançado contra a conta de passagem, como nos demais pagamentos.
2. **Regra:** quando o movimento cita **um único** documento (NF, CT-e ou fatura) que não está na posição de
   abertura, não há título do mesmo nome e valor (a dica de número digitado errado continua antes) e o nome da
   parte é conhecido, a simulação registra a **baixa do título emitido no mês**: recebimento ou pagamento pelo
   valor nominal (juros da francesinha ficam como hoje, Q-53), com o número do documento e o nome. O nome vem do
   pagador da francesinha, do nome após o CPF/CNPJ no extrato ou, nas abas sem extrato, do histórico do caixa sem
   verbos e números de documento. Sem nome, ou com vários documentos citados (valor de cada um desconhecido), fica
   como hoje (identificado, sem baixa).
3. **Efeito:** o movimento passa a “automático”. Na prévia de lançamentos (D-421) a baixa usa a conta de passagem
   e a conta da parte pelo nome no plano (igual ou, se única, a do nome truncado do extrato); não se aplica a
   marca “o Domínio já registra baixa”, porque a posição do Domínio não detalha título quitado (Q-59). Esses
   títulos não entram na posição de abertura nem no saldo final.
4. **Limites:** a existência do título no Domínio não é conferida (o agente lê só títulos abertos); a fonte
   definitiva seria uma consulta de títulos emitidos no mês no agente, que exige versão nova e instalação no
   SVAPL02 — fora desta decisão. Retenções no pagamento (V-500) continuam fora. Tudo segue em simulação.

Sem custo, IA, deploy ou mensagem externa.

## D-440 — PC-33: retenção na nota paga separada na prévia de lançamentos (01/12/2026)

Origem: V-500 (pagamento de 759,22; a contadora debitou o fornecedor pelo bruto 796,84 e creditou 37,62 em
contribuições federais a recolher) e instrução do responsável de seguir sem pausas. Executor Claude Code.
Complementa a D-421 (prévia das baixas) e a D-432 (posição de títulos pelo agente).

1. **Fonte:** a posição lida pelo agente já traz, por parcela, o valor bruto (`vbru`) e o líquido (`vlor`); o saldo
   continua pelo líquido. O `.xls` do Domínio não traz o bruto; com ele nada muda.
2. **Regra:** quando a simulação quita a parcela a pagar inteira (baixa igual ao saldo de abertura, sem pagamento
   anterior) e o bruto é maior que o líquido, a prévia acrescenta à baixa um lançamento da **retenção na nota**:
   débito na conta do fornecedor, crédito na conta do tributo **a definir** (a nota não diz qual tributo; a conta
   sai do histórico da empresa — D-437/D-438 — ou da decisão da contadora na tela). Se o Domínio já registra a
   baixa da parcela, a retenção segue a mesma marca “não lançar”.
3. **Não muda:** o movimento do banco, o status do movimento, a posição e o saldo final (a retenção não é dinheiro
   do extrato). Parcela com pagamento parcial ou mais de uma baixa fica fora desta regra.

Sem custo, IA, deploy de dados novos ou mensagem externa. Conferência com a captura real de outubro em produção
não foi feita pelo executor (leitura de dados da cliente em produção recusada pela permissão automática).

## D-441 — PC-33: acesso SSH do CICA ao SVAPL02 pelo Cloudflare Tunnel com WARP (02/12/2026)

Origem: responsável, 02/12/2026: “liberar o servidor da CONTAD por ssh para ti executar as coisas lá de dentro”,
com as escolhas feitas na conversa: Cloudflare Tunnel, usuário administrador, credencial do Domínio salva uma
vez por ele e **autorização da CONTAD já dada** (informada pelo responsável). Como o DNS do `cicacontabil.com.br`
está na HostGator, o responsável escolheu o modo rede privada (WARP no Mac), sem domínio novo. Executor Claude
Code. Substitui, daqui em diante, o “não há acesso remoto ao SVAPL02” da D-373/D-431 e o uso do AnyDesk
acompanhado como único caminho (D-324); não reabre nenhuma outra decisão.

1. **Caminho:** `cloudflared` 2026.11.2 (MSI oficial, SHA-256 conferido) como serviço no SVAPL02, túnel da conta
   Cloudflare Zero Trust do responsável, rota privada só para o IP do SVAPL02 (`/32`). O Mac entra pelo app
   Cloudflare WARP, em túnel dividido que inclui só esse `/32`. Nenhuma porta aberta no roteador da CONTAD.
2. **No Windows:** OpenSSH Server do próprio Windows Server 2022; usuário local `cica-ssh`, membro de
   Administradores, senha aleatória descartada (entra só por chave); `sshd` só aceita chave e só esse usuário,
   escuta em `127.0.0.1` e no IP do servidor; a regra de firewall da porta 22 aceita só o próprio servidor (de
   onde o `cloudflared` conecta). Shell padrão: Windows PowerShell. Não mexe no agente CICA, no Domínio, em
   outros usuários nem em chaves de outros administradores (só acrescenta a do CICA).
3. **Chave:** par Ed25519 dedicado no Mac do responsável (`~/.ssh/cica_svapl02`), sem frase, para uso não
   interativo; a chave do servidor fica fixada em `~/.ssh/known_hosts_cica` com conferência estrita.
4. **Credencial do Domínio (EXTERNO):** o responsável a digita uma vez no SVAPL02; o script testa a conexão pelo
   DSN de sistema e guarda usuário e senha cifrados com DPAPI de máquina, num arquivo só de Administradores e
   SYSTEM. O DPAPI do usuário não serve porque a sessão SSH por chave não tem a senha do usuário. O executor
   nunca vê nem digita a senha; os scripts a leem desse arquivo e nunca a imprimem.
5. **O que o executor faz por SSH:** leituras do Domínio pelos scripts `inspect-contad-*` (só leitura, como hoje),
   logs e arquivos do agente, diagnóstico do serviço. Instalar ou atualizar o agente, reiniciar serviços e mudar
   configuração do servidor continuam exigindo pedido do responsável em cada caso, mesmo com usuário admin.
   Nada é escrito no Domínio. Cada execução fica registrada em VALIDACOES.
6. **Tokens e contas:** a organização Zero Trust, o túnel, a rota, as regras de entrada do WARP e o token do túnel
   são criados e digitados pelo responsável; o executor não entra no painel da Cloudflare nem vê o token.
7. **Retirada:** desligar o serviço `cloudflared` ou apagar o túnel no painel corta o acesso na hora; o script
   imprime os comandos para remover usuário, chave e regra.
8. **Complemento de 02/12/2026, depois da instalação:**
   - **Controlador de domínio:** o SVAPL02 é o controlador principal do domínio `contad.local` (DomainRole 5).
     Por isso o `cica-ssh` não é usuário local, e sim **usuário do domínio** (`contad\cica-ssh`), no grupo
     Administradores do domínio. Na prática, a conta pode administrar a rede inteira da CONTAD, não só o
     SVAPL02.
   - **Escolha do responsável:** foi avisado disso e respondeu “Manter administrador”. A alternativa recusada era
     tirar a conta do grupo e liberar só a leitura da credencial.
   - **O que limita o risco:** a senha da conta é aleatória e foi descartada, e o SSH só aceita a chave do item 3.
     O item 5 continua valendo: nenhuma mudança no servidor, no domínio ou em contas sem pedido do responsável em
     cada caso.
   - **Nome no `sshd`:** o `AllowUsers` lista `cica-ssh` e `contad\cica-ssh`, porque o `sshd` confere o nome com o
     prefixo do domínio.
   - **Painel da Cloudflare (corrige o item 6):** a pedido do responsável (“faz tu pelo chrome”), o executor
     configurou pelo Chrome o perfil do WARP, a regra de entrada e o login por código. O token do túnel continuou
     só com o responsável.

Sem custo (plano gratuito do Zero Trust), sem deploy e sem mensagem externa. Não verificado até a instalação:
versão real do OpenSSH disponível no SVAPL02 (WSUS pode bloquear o recurso do Windows) e se o DSN `CICA_CONTAD`
é de sistema.

## D-442 — PC-33: contas sugeridas corrigidas pela conferência de outubro com o plano completo (03/12/2026)

Origem: V-506 (outubro da SURIA com o plano completo da empresa 212, conferido com o Razão da CONTAD) e pedido do
responsável (“Sim, corrija”). Executor Claude Code. Complementa a D-420 (contas sugeridas), a D-438 (padrões de 13
meses) e a D-439 (títulos emitidos no mês). Só muda a **sugestão** de conta e a prévia; movimento, status, posição e
saldo não mudam, e nada vira lançamento.

1. **Contas com movimento nos 13 meses (D-438):** o comando aceita `--padroes padroes.json` (relatório do
   `inspect-contad-ledger-patterns.ps1`, mesma empresa do plano). Quando o nome do cliente/fornecedor acha mais de
   uma conta, ficam só as que tiveram movimento na janela; se sobrar uma, ela é a sugestão; se sobrarem várias, a
   prévia mostra “escolher”. Sem o arquivo (ou sem nenhuma usada), vale a regra anterior: só nome único.
   - Vale para os títulos do mês (D-439) e, quando o código da posição não acha a conta e o nome exato também não,
     para os títulos da posição.
2. **Nome abreviado no caixa ou no extrato:** depois do nome igual e do nome truncado (D-439), o nome também acha a
   conta quando cada termo, na ordem, é início do termo da conta ou o contrário (“J. SILVEIRA” × “JOAO SILVEIRA”,
   “IND DE PECAS” × “INDUSTRIA DE PECAS”), com ao menos um termo igual que não seja sufixo societário ou preposição.
   Continua exigindo conta única (depois do item 1).
3. **Saque em dinheiro:** movimento do extrato com “SAQUE” vai contra **CAIXA**, qualquer que seja a natureza que o
   caixa do cliente dá (ex.: “distribuição de lucros”): a natureza vale para a saída do caixa, não para o banco.
   Prática de 13 meses: 20 saques em 9 meses contra CAIXA.
4. **Guia federal da folha:** “RECEITA FEDERAL” e “DARF” na natureza do caixa entram na regra da guia da folha
   (INSS, contribuições federais e IRF a recolher, divisão pela guia). A regra do SIMPLES continua antes. Prática:
   o lote 8 → 74/82/85 em 12 dos 13 meses; o PIX de 2.187,83 de outubro foi esse lote.
5. **Recebimento sem cliente no plano:** recebimento de título emitido no mês (D-439) cujo pagador não acha conta
   de cliente (itens 1 e 2) sugere **ADIANTAMENTO DE CLIENTES** na baixa, com a nota “pagamento antes da nota ou
   por terceiro; a contadora compensa com o cliente depois”. Prática: 9 → 71 em 7 dos 13 meses e 71 → cliente
   depois; em outubro, 22.731,00 pagos por terceiro antes da nota.

Sem custo, IA, deploy ou mensagem externa. A tela do Fechamento do mês não recebe o arquivo de padrões nesta
decisão (não há padrões guardados no servidor); lá valem os itens 2 a 5.

## D-443 — PC-33: lançamento real em duas fases — paralelo em empresa de teste agora, sistema primeiro depois (03/12/2026)

Origem: responsável, 03/12/2026, “B agora, C depois”, sobre as opções de
`docs/planejamento/analise-lancamento-real-2026-12-03.md` (passo 6 da §27). Executor Claude Code. Resolve o conflito
D-393 × D-421 em duas fases. Nada é lançado na empresa real nesta decisão.

1. **Fase B (agora): arquivo do mês para uma empresa de teste do Domínio.** A simulação gera, além da prévia, um
   arquivo lote 19 (`dominio-lote19-v1`, só pares tipo X, D-421 item 4) com o mês inteiro como o CICA lançaria:
   - **lançamento do banco** de cada movimento não sinalizado cuja conta do lado do banco é uma só em todas as
     partes (contas sugeridas, D-420/D-438/D-442), contra a conta do próprio banco ou da aba do caixa;
   - **baixas** da prévia (D-421) com débito e crédito únicos — inclusive as que o Domínio já registra na empresa
     real, porque o destino é a empresa de teste e a comparação é com o Razão real;
   - **outra ponta** das naturezas com conta de passagem (folha, pró-labore, cartão; D-438) quando única;
   - **transferência** entre contas da empresa só pelo lado que paga, para não sair duas vezes.
   Fica **fora do arquivo**, num CSV com o motivo: movimento sinalizado; movimento com alguma parte sem conta ou com
   mais de uma (o banco não fica pela metade); baixa sem conta ou “escolher”; retenção (D-440) e divisão do empréstimo
   (Q-55), que não têm conta única.
2. **Destino só de teste:** o código da empresa de teste é informado a cada geração e **nunca pode ser o da empresa
   do plano** (a empresa real); o cabeçalho sai sem CNPJ. A trava “Razão recebido” da D-393 não se aplica, porque o
   arquivo não vai para a empresa real. A conta do banco do extrato é informada pelo código (sem adivinhar pelo nome).
   A empresa de teste precisa usar o mesmo plano de contas da real; quem importa e quando é a Q-62.
3. **Onde roda:** comando `simular_multifontes` (`--empresa-teste`, `--conta-banco`), com os arquivos do mês. A tela
   do Fechamento do mês não ganha a opção nesta decisão (mudança de interface com protocolo próprio). Regras DE-PARA
   do uso direto não entram no comando (ele não lê o banco de dados); o lado do banco vem das contas sugeridas.
4. **Conferência:** antes da importação, os pares do arquivo são conferidos com o Razão real do mês pelos scripts
   locais; depois dela, o Razão da empresa de teste com o da real. O resultado dá o número do aceite (Q-60).
5. **Fase C (depois, decisão própria quando for a hora):** sistema primeiro na empresa real a partir de uma
   competência combinada com a CONTAD, com a precedência do lado do banco (regra DE-PARA ativa, depois conta sugerida
   única, senão contadora), a leitura do Razão na hora de gerar no lugar de “Razão recebido”, a carteira própria de
   títulos (R-07) e a guarda das fontes do mês (LGPD, Q-65). Nada disso é feito agora.

Sem custo, IA, deploy ou mensagem externa. A mensagem à CONTAD passa a pedir a empresa de teste (Q-62); o envio é do
responsável.

## D-444 — PC-33: buscar de novo as fontes do Domínio (extrato vazio e posição desatualizada) (03/12/2026)

Origem: V-510 (o extrato de 11/2026 veio vazio porque a CONTAD ainda não o importou no Domínio, e o pedido reaproveita
qualquer coleta já recebida) e pedido do responsável (“Sim, corrija”). Executor Claude Code. Ajusta a D-432 (“pedir
de novo reaproveita o que já chegou”).

1. **Extrato vazio não é reaproveitado:** coleta de extrato recebida sem nenhum extrato no Domínio (resumo com 0
   extratos) não serve ao fechamento. Um novo pedido do mês, pelo botão ou pelo executor, cria outra coleta. Posição
   de títulos vazia continua valendo: empresa sem título é um estado possível.
2. **Buscar de novo:** `request_month_sources(..., refresh=True)` cria coletas novas para as fontes já recebidas do
   mês e reaproveita só as que ainda aguardam o agente. Serve à posição de fechamento depois que a CONTAD faz as
   baixas do mês, e ao extrato reimportado. Nesta decisão, só o executor usa, com autorização do responsável a cada
   vez. O botão na tela fica para uma mudança de interface com o protocolo próprio.
3. **Sem mudança na escolha da coleta:** o fechamento usa a coleta mais recente de cada fonte. Enquanto a nova aguarda
   o agente, a tela mostra “aguardando agente”, como no primeiro pedido. Fora do expediente (`OFFHOURS_GATE_ENABLED`),
   a espera vai até o agente voltar.

Sem custo, IA, deploy ou mensagem externa. As coletas antigas continuam guardadas, como histórico.

## D-445 — PC-33: decisões do responsável delegadas ao executor para concluir a CONTAD (03/12/2026)

Origem: responsável, 03/12/2026, “o que depende de mim, tu deve decidir e desenvolver tudo”, depois da lista do que
faltava. Executor Claude Code, que decide cada item abaixo por delegação expressa, no mesmo padrão da D-393. Ficam
fora da delegação o que o AGENTS.md e as regras globais não permitem por inferência: enviar mensagem a terceiros,
valores comerciais e ações em contas do responsável que exigem o login dele.

1. **Mensagem à CONTAD:** o texto final é do executor (inclui a data de corte e a guarda, itens 3 e 4). O **envio
   continua com o responsável**: o executor não tem canal com a CONTAD, e o AGENTS.md proíbe envio por inferência.
2. **Estimativa para a cliente (R-25):** o executor estima o esforço em horas por frente, em
   `docs/planejamento/estimativa-contad-2026-12-03.md`. O preço (valor da hora, condições) é valor comercial e fica com
   o responsável.
3. **Data de corte da fase C (D-443):**
   - a fase C começa na **primeira competência ainda não lançada pela CONTAD depois de um mês B aprovado** pelo
     critério da Q-60. Proposta: **dezembro/2026** (lançado em janeiro/2027), se novembro passar;
   - o corte vale para a empresa inteira (conta Sicredi, caixa em dinheiro e CEF), porque o fechamento cobre as três;
   - a data é uma configuração por empresa, **vazia até a CONTAD concordar**. Sem data, nada é lançado na empresa
     real; a fase C fica pronta e desligada.
4. **Guarda das fontes do mês (Q-65, LGPD):**
   - **o que se guarda:** os arquivos que o CICA recebe para o fechamento (francesinha, caixa, aplicação, empréstimo,
     cartão, extrato CEF) e o resultado da leitura dos escaneados (valores e textos lidos). O **PDF escaneado não é
     guardado**: continua lido no navegador (D-434);
   - **onde:** no armazenamento privado já usado em produção (o mesmo bucket das coletas do agente). Não há serviço
     nem custo novo;
   - **prazo:** até o fim do 5º ano depois do exercício da competência (prazo de decadência e prescrição tributária,
     CTN arts. 173 e 174). Depois, apagados por rotina;
   - **acesso:** só quem tem acesso à empresa no escritório; download e exclusão ficam na auditoria;
   - a CONTAD pode pedir um prazo menor; a mensagem pergunta.
5. **Retenção na nota (refina a D-440) — prática do Razão de outubro e de 13 meses:**
   - o IRRF (1,5% do bruto) é lançado na **entrada da nota** (lote `VLR REF IRRF`, 13 meses);
   - PIS/COFINS/CSLL (4,65%) são lançados na **baixa**, contra CONTRIBUIÇÕES FEDERAIS A RECOLHER (`VLR REF CRF`).
     Na NF de outubro: bruto 808,97, líquido 759,22, IRRF 12,13 na entrada e 37,62 na baixa;
   - regra: na quitação inteira com bruto maior que o líquido, se o retido for 6,15% do bruto (até 1 centavo), a baixa
     leva só os 4,65% para CONTRIBUIÇÕES FEDERAIS A RECOLHER. Se for 4,65%, leva tudo. Se for 1,5%, não leva nada
     (já está na entrada). Outra composição continua “a definir”.
6. **Empréstimo (Q-55, pelo histórico, D-437):** a parcela paga vai inteira para a conta do contrato no **passivo
   circulante** (a de menor classificação entre as contas do contrato), sem separar juros. Em 13 meses e em outubro foi
   assim (8 → 117).
7. **Token do túnel SSH:** decidido **trocar**. A troca exige o painel Cloudflare com o login do responsável (código
   por e-mail), por isso a execução fica com ele. O executor prepara os passos e, depois, faz a parte do SVAPL02 pelo
   SSH.
8. **Ordem de desenvolvimento:**
   1. retenção e empréstimo;
   2. estimativa e mensagem;
   3. na tela do Fechamento do mês, o arquivo para a empresa de teste e “Buscar de novo”;
   4. fase C (guarda das fontes, carteira própria, lançamento real com precedência e trava), desligada até a data de
      corte.
   Mudanças de interface seguem o protocolo do AGENTS.md no que esta sessão permite (navegador embutido para conferir
   telas; as skills ui-ux-pro-max e Watermelon não estão disponíveis aqui, e isso fica registrado).

Sem custo novo, IA, mensagem externa nem lançamento na empresa real.

## D-446 — PC-33: ampliar a carteira já, só com o que está no Domínio, sem pedir nada à CONTAD (03/12/2026)

Origem: responsável, 03/12/2026, “amplie para novas empresas já. não vamos solicitar mais coisas à CONTAD”.
Executor Claude Code. Muda a D-443, a D-445 e a mensagem da CONTAD.

1. **Nada é pedido à CONTAD:**
   - a mensagem revista (`docs/pt-BR/contad-mensagem-multifontes-2026-11-24.md`) não será enviada;
   - Q-60, Q-62 e Q-65 ficam sem resposta e não bloqueiam o que segue.
2. **Fontes:** só o que o CICA lê sozinho no Domínio. Pelo agente 1.0.14: extrato importado, posição de títulos e
   Razão (D-432). Pelo SSH: inventários de contagem e o histórico de 13 meses (`inspect-contad-*`, D-441 item 5).
   Francesinha, caixa do cliente, aplicação, empréstimo, cartão e escaneados deixam de existir para as empresas
   novas. Por isso, os recebimentos por cobrança só se identificam pelo extrato e pelo título de mesmo valor: na
   SURIA, só com o Domínio, outubro teve 15,7% automático (V-492).
3. **Vínculo da conta bancária pelo próprio Domínio** (substitui o OFX da D-385 para estas empresas): a conta
   contábil (`CODI_CTA`) do extrato importado no Domínio é a conta do banco no Razão. Quando a empresa tem **uma
   só** conta com extrato importado no período, o CICA cria o vínculo da conta bancária com esse código, com a
   evidência “extrato importado no Domínio (D-446)”. Cada extrato do Domínio já declara a sua conta contábil;
   por isso, empresa com mais de uma conta com extrato ganha um vínculo por conta, também sem palpite, e o fechamento
   do mês escolhe a conta pelo código (a conversão do extrato passa a filtrar pela conta pedida).
4. **Ordem:**
   1. inventário por SSH: empresas e contas com extrato importado por mês em 2026, só contagens e códigos;
   2. vínculo das contas;
   3. pedidos de coleta ao agente (extrato e posições de outubro e novembro) para as empresas com extrato. O agente
      leva cerca de um minuto por coleta, dentro do expediente;
   4. histórico de 13 meses por SSH e simulação de cada empresa pelo comando (`--fontes-dominio`), com o plano da
      descoberta D-373;
   5. o resultado de cada empresa fica disponível na tela do Fechamento do mês.
5. **Validação sem a CONTAD:** o Razão que ela já lança, lido pelo agente, é o gabarito, como na V-500. Cada
   empresa é medida pela comparação automática com o Razão; o aceite humano (Q-60) deixa de ser condição.
6. **Fases B e C:**
   - a **fase B** (empresa de teste) depende de a CONTAD importar o arquivo, por isso fica parada; o arquivo
     continua disponível;
   - a **fase C** continua desligada: lançar na empresa real exige que a contadora pare de lançar à mão as mesmas
     contas, e isso é combinação com ela. Ligar a data de corte é decisão do responsável e dele com a CONTAD.
7. **Escrita em produção autorizada por esta instrução:** criar vínculos de conta bancária (item 3) e pedidos de
   coleta ao agente (item 4.3). Nada é escrito no Domínio; nenhum lançamento é gerado.

Sem custo novo, IA nem mensagem externa.

## D-447 — PC-33: o extrato importado no Domínio entra no uso direto como extrato da conta (03/12/2026)

Origem: V-516 (sem caixa e francesinha, o fechamento com várias fontes quase não automatiza as empresas novas) e
pedido do responsável (“Sim, ligue”). Executor Claude Code. Complementa a D-393 (uso direto), a D-432 (coleta do
extrato pelo agente) e a D-446 (vínculo pela conta do extrato).

1. **Entrada:** a coleta do extrato do mês (D-432) vira o extrato bancário da conta vinculada (D-446) no uso direto,
   como um OFX gerado pelo CICA. A identidade é a da conta (`dominio-extrato:<empresa>:<conta>`, como banco,
   agência e conta), e cada item vira uma transação com FITID `dominio:<extrato>:<item>`. É um arquivo por conta e
   mês; pedir de novo o mesmo conteúdo reaproveita a importação. O PDF ou OFX da cliente continua aceito como antes.
2. **Processamento:** o mesmo de qualquer extrato no uso direto, sem caminho especial:
   - conferência automática com o Razão lido pelo agente;
   - regras DE-PARA aprendidas do Razão, com a segunda opinião da IA no teto de US$ 1 por dia (D-395);
   - títulos e baixas do Domínio (D-394);
   - lançamento automático do que falta no Razão, com as travas da D-397 (D-393).
3. **Trava própria:** item que o Domínio já liga a um lançamento (`linked_postings` > 0 na coleta) leva `:lancado`
   no FITID e nunca gera lançamento automático, mesmo que a conferência com o Razão não o ache.
4. **Gatilho:** o comando `ampliar_carteira_dominio --importar-extrato` importa as coletas de extrato já recebidas
   das contas vinculadas e roda o uso direto da conta. Importar sozinho a cada coleta nova fica para depois.
5. **Escopo:** as contas vinculadas pela D-446. Nada é escrito no Domínio.

Sem custo novo além do teto da D-395 e sem mensagem externa.

## D-448 — PC-33: ciclo mensal automático do extrato do Domínio nas contas vinculadas (03/12/2026)

Origem: V-517 (o uso direto pelo extrato do Domínio só rodava por comando) e pedido do responsável (“Sim, comece”:
importação automática e novembro). Executor Claude Code, dentro da delegação da D-445. Completa o item 4 da D-447.

1. **Contas:** as vinculadas pelo extrato do Domínio (`dominio-extrato:<empresa>:<conta>`, D-446) que estejam ativas,
   em escritório com uso direto ligado (D-393). As contas vinculadas por OFX seguem como estão.
2. **Janela:** a competência anterior ao mês corrente, todo dia útil. Até o dia 15, também a competência
   retrasada, porque o Domínio ainda recebe lançamentos do mês anterior. Exemplo: em 3 de dezembro, novembro e
   outubro; em 16 de dezembro, só novembro.
3. **Passos por conta e competência, cada um só quando falta:**
   - confirmar o vínculo do mês pelo extrato (D-446), em nome de quem revisou o vínculo da conta;
   - pedir o extrato do mês. Só o extrato é pedido de novo, no máximo uma vez a cada 20 horas, e as posições de
     títulos não são repetidas;
   - pedir o Razão do mês, no máximo uma vez por dia, enquanto o mês estiver na janela;
   - importar no uso direto **só os itens novos** do extrato, identificados pelo par extrato/item do Domínio,
     ignorando o sufixo `:lancado`. Um item já importado nunca entra de novo.
4. **Depois de importar:** o processamento de sempre (D-447): conferência com o Razão, regras, segunda opinião
   da IA no teto da D-395, retirada do lançamento que o Razão passou a cobrir (D-397) e lançamento do que falta.
   O Razão pedido de novo também confere os itens importados antes.
5. **Execução:** tarefa do Celery a cada 2 horas, das 8h às 18h, de segunda a sábado (horário de Brasília), dentro
   do expediente do agente. Cada conta roda em uma mensagem própria, para que a falha de uma não pare as outras.
   Nenhum processo extra roda no worker de 512 MB (V-517).
6. **Escopo:** nada é escrito no Domínio, nada é pedido à CONTAD (D-446), sem custo novo além do teto da D-395 e
   sem mensagem externa.

## D-449 — PC-33: worker com 1 GB antes da primeira importação real de novembro (04/12/2026)

Origem: leitura em produção de 04/12/2026, autorizada pelo responsável no chat (“Sim, pode ler”), e escolha do
responsável (“Worker com 1 GB”) depois do custo apresentado. Executor Claude Code. Complementa a D-448 item 5 e a
V-517.

1. **Motivo (medido na v164, worker parado):** a máquina do worker tem 472 MB úteis, sem swap, e só 56 MB livres. Os
   três processos do Celery (principal, beat e o processo da tarefa, `--concurrency=1`) ocupam de 150 a 185 MB cada.
   Na V-517, só a conversão do extrato de uma conta chegou perto de 85 MB, e o comando em lote parou a máquina por
   cerca de 1h50. O ciclo da D-448 ainda não fez nenhuma importação com itens novos: a primeira será a de novembro,
   em até 11 contas no mesmo dia, e com 56 MB livres a tarefa tende a ser encerrada por falta de memória e repetida
   a cada 2 horas sem avançar.
2. **Mudança:** o processo `worker` passa de 512 MB para **1 GB** (`shared-cpu-1x`), no `fly.toml` do repositório
   (para que nenhum deploy volte a 512 MB) e na máquina em produção. A máquina web continua com 512 MB. A concorrência
   continua 1.
3. **Custo:** cerca de **US$ 3 por mês** a mais (a Fly cobra cerca de US$ 6 por GB adicional por mês, pela página de
   preços de 2026; o valor da região de São Paulo pode variar um pouco). A máquina reserva parada não cobra memória.
   Autorizado pelo responsável na escolha acima.
4. **Fora desta decisão:** colocar a SURIA no ciclo (a conta dela foi vinculada pelo OFX e fica fora pela D-448
   item 1) exige decisão própria.

Sem IA, mensagem externa nem lançamento.

## D-450 — PC-33: conta vinculada pelo OFX passa a receber o extrato do Domínio a partir de uma competência (04/12/2026)

Origem: V-519 (a conta da SURIA, vinculada pelo OFX, ficou fora do ciclo da D-448 e o uso direto dela parou em
setembro) e pedido do responsável (“Sim, coloque”). Executor Claude Code, dentro da delegação da D-445. Muda a D-448
item 1 só para as contas ligadas por esta decisão.

1. **Ligação por conta, com competência inicial:** a conta guarda “extrato pelo Domínio desde AAAA-MM”. Vazio por
   padrão: nenhuma conta por OFX muda sozinha. Liga-se por comando (`usar_extrato_dominio`), em nome de quem
   autoriza, com registro no histórico da conta e na auditoria. A identificação da conta (a do OFX) não muda.
2. **Daí em diante, o extrato do Domínio é a única fonte do banco nessa conta:**
   - o ciclo da D-448 passa a incluir a conta, só nas competências a partir da inicial;
   - o OFX gerado pelo CICA usa a identificação do OFX da conta e os itens do extrato do Domínio da conta contábil
     dela, com as mesmas regras da D-447 (FITID `dominio:<extrato>:<item>`, `:lancado`) e da D-448 (só itens novos);
   - **trava contra duplicidade:** OFX do banco (FITID que não é do Domínio) com movimento na competência inicial ou
     depois é recusado nessa conta, com a explicação. Os códigos dos dois arquivos são diferentes, então a trava de
     sobreposição por FITID não pegaria a duplicidade;
   - o comando recusa ligar se a conta já tem movimento de OFX do banco na competência inicial ou depois.
3. **SURIA:** conta 8 da empresa 212, desde **2026-10**. Setembro continua com o OFX já importado; outubro (166
   itens no Domínio, todos já no Razão pela V-500) e novembro entram pelo ciclo.
4. **Limites conhecidos:** a interpretação de títulos do uso direto continua sem a baixa tipo 5 (D-394, Q-67); o
   lançamento automático segue só para o que falta no Razão, com as travas da D-397. O Fechamento do mês não muda.

Sem custo novo além do teto da D-395, sem mensagem externa e nada escrito no Domínio.

## D-451 — PC-33: conferência por grupo do mesmo dia e releitura do Razão enquanto houver item em aberto (04/12/2026)

Origem: investigação dos 170 movimentos em aberto de outubro nas 12 contas do ciclo (V-521) e pedido do responsável
(“Sim, implemente”). Executor Claude Code, dentro da delegação da D-445. Complementa a D-388 (par exato), a D-400
(valor repetido) e a D-448 (janela do ciclo). Vale só para escritório em uso direto (D-393).

1. **Conferência por grupo do mesmo dia**, depois do par exato e do valor repetido:
   - para cada conta, dia e direção, juntam-se **todos** os movimentos do extrato ainda sem conferência e **todos**
     os registros do Razão daquela conta ainda livres;
   - confirma-se o grupo só quando: as somas são iguais ao centavo; um dos lados tem **um único** item e o outro
     tem dois ou mais (banco 1 × Razão N, ou banco N × Razão 1); cada par é compatível pela regra de sempre (mesma
     conta, data e direção); nenhum item do dia está conferido em parte; e ninguém desfez uma conferência de
     qualquer item do grupo (D-396);
   - cada movimento recebe a alocação do seu valor (ou de cada registro, no caso 1 × N), com a nota “grupo do mesmo
     dia (D-451)”. O grupo é confirmado inteiro ou nada;
   - vários contra vários no mesmo dia e datas diferentes (por exemplo, Razão no sábado e banco na segunda) ficam
     para a pessoa;
   - casos medidos em outubro: recebimentos de cobrança somados num lançamento por dia, folha paga num débito e
     lançada por funcionário, boleto pago lançado como principal e juros.
2. **Releitura do Razão enquanto houver item em aberto:** depois que a competência sai da janela da D-448, o ciclo
   continua pedindo o Razão dela (no máximo uma vez por dia) enquanto a conta tiver movimento do mês sem conferência,
   **até o último dia do segundo mês seguinte** (outubro: até 31/12). Nada mais é pedido ou importado nessa
   extensão; o Razão recebido confere o que passou a estar lá. Motivo: em outubro, a contadora ainda não tinha
   lançado as saídas de uma das empresas, e a janela do dia 15 deixaria esses itens abertos para sempre.

Nada é escrito no Domínio, nenhum lançamento novo, sem custo nem mensagem externa.

## D-452 — PC-33: concluir sem a CONTAD — sem data de corte, aceite pela comparação com o Razão (04/12/2026)

Origem: responsável, 04/12/2026, “Seguir sem a CONTAD”, em resposta à pergunta se o executor preparava a conversa
sobre a data de corte. Executor Claude Code. Confirma a D-446 e fecha o que ela deixou em aberto nas fases B e C.

1. **Nenhum pedido nem conversa com a CONTAD** (mensagem, OFX, empresa de teste, data de corte, respostas Q-60,
   Q-62 e Q-65).
2. **Fases B e C (D-443/D-445) ficam desligadas sem prazo:** sem data de corte em `CICA_MONTH_CLOSE_CUTOVER`, nada é
   lançado na empresa real pelo Fechamento do mês. O código fica como está.
3. **O que o CICA entrega:** o uso direto (D-393) nas contas do ciclo (D-448/D-450): extrato do Domínio conferido
   com o Razão, regras DE-PARA do histórico, conferência por grupo (D-451), sinalização do que não fecha e
   lançamentos aprovados do que falta no Razão, prontos no arquivo do Domínio (lote 19). **Esse arquivo só chega ao
   Domínio se alguém do escritório o importar**; o CICA não escreve no Domínio.
4. **Aceite sem a CONTAD (D-446 item 5):** o Razão que a contadora já lança, lido pelo agente, é o gabarito. Cada
   mês é medido por conta: linhas conferidas sozinhas, itens em aberto e lançamentos do CICA que o Razão depois
   cobriu (retirados pela D-397) ou não. A primeira medição completa é novembro, quando o extrato estiver no
   Domínio.
5. **Carteira:** limitada às empresas com extrato importado no Domínio (13 em 2026, 10 com outubro, V-515). As
   demais dependem de OFX e ficam fora.

Sem custo, mensagem externa ou escrita no Domínio.

## D-453 — PC-33: empresas novas entram sozinhas no ciclo quando o Domínio tiver extrato importado (04/12/2026)

Origem: passo 3 da §29 do plano da reunião (D-452) e pedido do responsável (“Sim, siga”). Executor Claude Code,
dentro da delegação da D-445. Complementa a D-446 (vínculo pelo extrato do Domínio), que dependia de um inventário
por SSH rodado pelo executor, e a D-448 (ciclo).

1. **Candidatas:** empresas ativas do escritório em uso direto (D-393), com código no Domínio, sem conta no ciclo
   (D-446/D-450) e sem conta vinculada ao Razão. A conta vinculada pelo OFX continua dependendo da D-450. Em
   04/12: 137 de 146, todas com plano da descoberta (D-373).
2. **Pedido ao agente:** só o extrato da competência anterior, **uma vez por empresa e competência**, a partir do
   **dia 16** (quando o Domínio já recebeu as importações do mês anterior, como na D-448 item 2). No máximo **20
   empresas por passagem**, a cada 2 horas das 8h às 18h, de segunda a sábado, para não atrasar o ciclo das contas
   já vinculadas (o agente leva cerca de um minuto por coleta). Coleta vazia não é pedida de novo; a competência
   seguinte é pedida no mês seguinte.
3. **Vínculo:** coleta recebida da competência com itens → cada conta contábil com ao menos um item é vinculada pelo
   caminho da D-446 (`dominio-extrato:<empresa>:<conta>`, evidência “extrato importado no Domínio”), naquela
   competência. Conta fora do plano ou que precise de revisão fica de fora, registrada no log; nada é vinculado por
   palpite.
4. **Depois:** o ciclo da D-448 assume a conta na passagem seguinte (Razão, importação, conferência, regras).
5. **Autoria:** quem revisou por último um vínculo de conta do ciclo no escritório (hoje, o responsável). Escritório
   sem nenhum vínculo revisado fica fora.
6. **Comando** `descobrir_extratos_dominio --competencia AAAA-MM [--limite N]` para rodar uma passagem fora da agenda.

Nada é escrito no Domínio, nada é pedido à CONTAD (D-452), sem custo nem mensagem externa.

## D-454 — PC-33: não lançar o que o Razão do mesmo dia já cobre por uma soma de lançamentos (04/12/2026)

Origem: conferência das telas em produção na sessão do responsável (V-524) e pedido do responsável (“Sim,
corrija”). Executor Claude Code. Corrige uma brecha da proteção contra lançamento em dobro (D-397 item 1), que só
via um registro do Razão de mesmo valor.

1. **Fato:** os 2 lançamentos da CICA prontos para o Domínio estavam no Razão de forma desdobrada — um débito de
   folha (R$ 59.744,00) lançado por funcionário e um boleto (R$ 1.650,24) lançado como principal e juros, no mesmo
   dia. A conferência por grupo (D-451) não os pegou porque havia vários contra vários naquele dia; a variação do
   mês do banco e do Razão era igual nas duas contas.
2. **Regra:** um movimento do extrato é tratado como **já coberto pelo Razão** (como o “parecido” da D-397) quando
   alguns registros do Razão da mesma conta, **mesmo dia e mesma direção**, ainda livres (sem conferência),
   **somam exatamente** o valor dele. Coberto: não é lançado; se já foi lançado pela CICA e não enviado, é
   retirado (D-397 item 2); não vai para a IA (D-395).
3. **Limite de custo:** acima de R$ 1.000.000,00 por movimento, a busca exata dá lugar a uma regra mais
   conservadora (registros livres do dia que somam pelo menos o valor), que também bloqueia o lançamento.
4. **Na tela:** o movimento aparece como “No Razão em vários lançamentos · não lançado”.
5. **Efeito esperado:** a CICA lança menos sozinha nas contas em que o escritório desdobra lançamentos; nenhum
   lançamento novo, nenhuma conferência criada por esta regra (só deixa de lançar).

Nada é escrito no Domínio, sem custo nem mensagem externa.

## D-455 — PC-33: textos da conciliação no uso direto na linguagem da cliente (04/12/2026)

Origem: conferência das telas em produção (V-524) e pedido do responsável (“Sim, corrija”). Executor Claude Code.
Complementa a D-397 item 8 e a D-398 (telas sem jargão nem IDs de decisão). Só apresentação; nenhuma regra contábil
muda.

1. **Passo 1 do início (uso direto):** “Extrato — chega sozinho do Domínio; OFX só para conta fora dele”, no lugar
   de “OFX do banco, por empresa e conta”.
2. **Lista de movimentos:** conferido em uso direto passa a dizer “Conferido com lançamento(s) do Razão do mesmo
   dia”, que vale para par, valor repetido e grupo (D-451); deixa de afirmar “mesmo valor”.
3. **Notas das conferências automáticas:** exibidas sem o código da decisão (“(D-388)”, “(D-400)”, “(D-451)”). O
   texto guardado na evidência não muda.
4. **Nomes do extrato do Domínio:** `dominio-extrato-<empresa>-<conta>-AAAA-MM[-n].ofx` aparece como “Extrato do
   Domínio · outubro/2026” (com “parte n” quando houver); a localização `dominio:<extrato>:<item>` aparece como
   “Extrato do Domínio · item N”. O arquivo guardado e o download não mudam.
5. **Autoria:** decisão com evidência automática aparece como “CICA (automático)” no histórico, em vez do nome de
   quem pediu o Razão. O registro guardado não muda.
6. **Cabeçalho estreito:** conferido em 320 e 375 px (celulares): o nome do escritório não fica sob o ícone de
   busca e não há rolagem lateral. A sobreposição só ocorre em 268 px (largura do painel do app, menor que qualquer
   celular); o CSS não muda.

As skills ui-ux-pro-max, Watermelon e web-design-guidelines e o Playwright não estão disponíveis nesta sessão; a
conferência é feita no navegador do app com a sessão do responsável.

## D-456 — PC-33: extrato enviado à mão (OFX ou PDF) com o Razão relido sozinho (06/12/2026)

Origem: responsável, 06/12/2026, “Sim, melhore”, sobre a pergunta se a cliente pode anexar extrato e Razão quando não
der para puxar do Domínio. Executor Claude Code, dentro da delegação da D-445. Complementa a D-386/D-396 (Razão pedido
no envio do OFX), a D-448 (ciclo) e a D-451 (releitura com item em aberto). Não muda a D-452: nada é pedido à CONTAD;
é a cliente que escolhe enviar o arquivo.

1. **Fato (código da v169):**
   - o Razão o agente já lê de qualquer empresa da carteira; o que falta fora das 9 empresas é o lado do banco;
   - o OFX enviado pela tela já entra no uso direto e pede o Razão dos meses dele **uma vez**, no envio. Depois disso,
     ninguém pede de novo: o item que a contadora lança mais tarde fica em aberto até alguém clicar “Atualizar Razão”;
   - o PDF do extrato entra no uso direto, mas **nunca pede o Razão**;
   - o PDF de banco fora do layout Sicredi validado (`sicredi-text-v1`) é lido linha a linha por data e valor, sem
     conferência de saldo, e pode trocar a direção (bancos que marcam a saída com “D”) ou trazer linhas de saldo;
   - a duplicidade entre arquivos da mesma conta já é barrada pela D-416 (mesma data e valor de outro arquivo fica
     “Repetido de outro extrato”), inclusive contra o extrato do Domínio.
2. **Razão relido sozinho nas contas com extrato enviado à mão:** conta ativa, de escritório em uso direto, com conta
   contábil e vínculo ao Razão, fora do ciclo do Domínio (D-446/D-450). A cada passagem do ciclo (a cada 2 horas, das
   8h às 18h, de segunda a sábado), pede o Razão, no máximo uma vez por dia por competência, dos meses em que a conta
   tem movimento do extrato:
   - competências da janela da D-448 (a anterior; até o dia 15, também a retrasada);
   - competências com item em aberto, até o último dia do segundo mês seguinte (D-451);
   - competência com movimento cujo Razão nunca foi pedido (por exemplo, extrato em PDF), uma vez.
   Só pede meses liberados no vínculo da conta; o mês não liberado fica registrado como “vínculo do mês pendente”, sem
   palpite. Nada de extrato é pedido nem importado por este caminho. O Razão que chega segue o processamento de
   sempre (conferência, regras, IA no teto da D-395, retirada da D-397 e lançamento do que falta).
3. **PDF sem leitura validada não lança sozinho:** movimento de extrato em PDF que não seja do layout validado é
   conferido com o Razão como os demais (a conferência exige mesma direção e valor), mas não gera lançamento
   automático nem vai para a IA. Na tela: “PDF sem leitura validada · não lançado”. OFX, extrato do Domínio e PDF do
   Sicredi seguem como estão.
4. **Aviso no envio do PDF:** em escritório de uso direto, ao enviar extrato que não seja OFX numa conta com vínculo
   ao Razão, a tela informa que o Razão dos meses do extrato é buscado sozinho na próxima passagem do ciclo.
5. **Fora desta decisão:** Razão enviado no formato do relatório do Domínio (PDF ou Excel) — o envio manual continua
   só no CSV de 9 colunas, porque o agente já traz o Razão; confirmar sozinho o mês do vínculo a partir de um PDF;
   leitura validada de PDF de outros bancos; Open Finance.

Sem custo novo além do teto da D-395, sem mensagem externa e nada escrito no Domínio.

## D-457 — PC-33: apagar de novo a SURIA em produção (07/12/2026)

Origem: responsável, 07/12/2026, “apaga os dados da suria em producao”. Ao ser informado de que a exclusão é
permanente e de que o ciclo do extrato do Domínio (D-448/D-450) traria outubro de volta, escolheu “Tudo da
conciliação” e “Pode voltar sozinha”. Executor Claude Code. Repete o critério da D-387 e da D-402 sobre os dados
atuais.

1. **Apagar da empresa Domínio 212, escritório CONTAD:**
   - os extratos e seus movimentos: setembro pelo OFX e outubro pelo extrato do Domínio (D-450);
   - as conferências e decisões dos movimentos;
   - os lançamentos da CICA;
   - as regras DE-PARA da conta;
   - os Razões coletados e os registros lidos;
   - as coletas do Domínio (extrato e posições de títulos, D-432);
   - a fila antiga OFX×Domínio;
   - o vínculo e o mapeamento da conta Sicredi, e a própria conta financeira.
2. **Preservar:** a empresa, o plano de contas e o catálogo da descoberta (D-373) e a trilha de auditoria. Nenhum
   dado de outra empresa é tocado.
3. **Antes de apagar:**
   - ensaio numa transação revertida, com travas: nada de outra empresa, do plano, da descoberta ou da auditoria;
   - cópia privada dos registros apagados em Downloads.
4. **Depois:**
   - sem conta, a SURIA sai do ciclo da D-448;
   - a descoberta da D-453 pode vinculá-la de novo a partir de 16/12, quando o Domínio tiver o extrato de novembro.
     Nenhum código muda;
   - até lá, a SURIA fica vazia na conciliação, e o Fechamento do mês precisa de “Buscar do Domínio” de novo.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-458 — PC-33: enviar todos os arquivos do fechamento do mês de uma vez (07/12/2026)

Origem: responsável, 07/12/2026: “nao da para anexar todos de uma vez e o sistema entender o que é cada um?”.
Diante da proposta (um campo único, reconhecimento pelo conteúdo, lista para conferir e corrigir antes de simular),
respondeu “Sim, faz”. Executor Claude Code. Complementa a D-413 (tela do fechamento) e preserva a D-434.

1. **Campo novo no topo do Fechamento do mês:** “Todos os arquivos do mês”, com vários arquivos de uma vez.
   É opcional; os campos de cada fonte continuam e quem preferir usa só eles.
2. **Reconhecimento pelo conteúdo, nunca pelo nome do arquivo:**
   - PDF com texto: pelas mesmas marcas que os leitores já exigem (francesinha, extrato de aplicação, parcelas
     do empréstimo, fatura do cartão), pelo cabeçalho do extrato Sicredi e pelo cabeçalho do Razão do Domínio;
   - PDF sem texto nas primeiras páginas: escaneado, lido neste navegador como hoje;
   - `.xls`: posição de contas a receber ou a pagar, pelo título do relatório. A emissão até o fim da competência
     é a abertura (mês anterior); depois dela, a referência do próprio mês. Sem competência, entre dois relatórios
     do mesmo tipo o mais antigo é a abertura;
   - `.xlsx`: caixa do cliente; `.csv`: Razão.
3. **Privacidade (D-434 mantida):** o texto dos PDFs é lido no navegador pelo PDFium já servido pela CICA. Ao
   servidor vão só o texto das primeiras páginas dos PDFs com texto e os `.xls`, para reconhecer o tipo. Nada é
   guardado nessa etapa, e o PDF escaneado nunca sai do computador.
4. **Conferência antes de simular:** a tela lista cada arquivo com o que entendeu e permite trocar o destino ou
   marcar “Não usar”. Arquivo não reconhecido fica marcado e não vai para campo nenhum. Dois arquivos para a mesma
   fonte: o segundo fica como “Não usar”, avisado. Os arquivos vão para os campos de sempre, e a simulação segue
   igual.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-459 — PC-33: recolher os campos de cada arquivo do fechamento do mês (07/12/2026)

Origem: responsável, 07/12/2026, ao ver a tela da D-458: “por que aparece ainda individualmente para anexar os
arquivos?”. Diante da proposta de recolher os campos numa seção fechada, respondeu “Sim, esconde”. Executor Claude
Code. Muda o item 1 da D-458.

1. Os campos de arquivo (banco, títulos do Domínio, caixa e Razão) ficam em “Anexar um por um”, fechada por padrão.
   A seleção de uma vez continua a preenchê-los, e eles seguem com a simulação mesmo fechados.
2. A seção abre sozinha quando algum campo de arquivo tem erro, ou quando o navegador não consegue distribuir os
   arquivos.
3. Ficam à vista: as abas do caixa (não são arquivo) e os documentos escaneados, que mostram o andamento da leitura
   local.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-460 — PC-33: aceitar o Razão completo no fechamento do mês e ler só a conta do banco (07/12/2026)

Origem: responsável, 07/12/2026. Diante do achado da V-529 (a tela recusa o Razão com todas as contas, como sai do
Domínio), respondeu “Sim, faz” à proposta de aceitar o Razão completo e usar só a conta do banco. Executor Claude
Code.

1. **Razão de uma conta:** lido como hoje. Se a conta contábil do banco do extrato estiver informada ou vinculada e
   for outra, a tela recusa e diz de qual conta é o arquivo.
2. **Razão com várias contas** (o PDF tem linhas “Conta:” no corpo das folhas):
   - a CICA usa só o trecho da conta do banco, da linha “Conta:” dela até o “Total da conta:”;
   - o código vem do campo “Conta contábil do banco do extrato”; em branco, da conta vinculada à empresa (como na
     D-450);
   - sem código, a tela pede para informar a conta;
   - se a conta não estiver no arquivo, ou aparecer em dois trechos separados, a tela recusa e diz o motivo.
3. **Mesmas travas do leitor atual:** empresa, CNPJ e período iguais em todas as folhas; saldo anterior uma vez, no
   começo do trecho; total uma vez, no fim; saldos em sequência; totais iguais à soma das linhas.
4. O arquivo enviado não é guardado; o comando `simular_multifontes` e o comparador continuam com o Razão de uma
   conta.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-461 — PC-33: a tela de fechamento deixa de se chamar “simulação” (07/12/2026)

Origem: responsável, 07/12/2026, “ta mas deixa normal”, sobre o nome “Fechamento do mês (simulação)”. Diante da
pergunta se era só o nome ou lançar de verdade, escolheu “Só tirar ‘(simulação)’”. Executor Claude Code.

1. O menu e o título passam a dizer **“Fechamento do mês”**. Os botões passam a **“Conferir o mês”**, **“Conferir e
   baixar relatórios (.zip)”** e, com data de corte, **“Conferir e lançar na empresa real”**. O aviso do topo perde o
   prefixo “Simulação:”, mas continua dizendo que nada é lançado nem guardado.
2. **O comportamento não muda:** a D-452 segue valendo. Sem data de corte, nada é lançado na empresa real; os
   arquivos são descartados ao terminar. Nomes internos (comando `simular_multifontes`, relatórios do .zip) ficam.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-462 — PC-33: outros arquivos do mês como passo da linha do tempo da empresa (07/12/2026)

Origem: responsável, 07/12/2026: “a importação dos outros arquivos precisa ser uma linha do tempo, como os outros, e
não precisar abrir uma outra aba para fazer isso, precisa ser um processo contínuo”. Diante das perguntas, escolheu
“Só mostrar” e “Guardar só o resumo”. Executor Claude Code.

1. **Linha do tempo:** o resultado do mês de cada empresa (Conciliação → Por empresa → resultado) passa de três para
   quatro passos: **1. Extrato importado · 2. Conferência com o Razão · 3. Outros arquivos do mês · 4. Envio ao
   Domínio**. O resumo da Conciliação bancária mostra os mesmos quatro.
2. **Passo 3 na mesma página:** um bloco “Outros arquivos do mês” logo abaixo da conferência, com o envio de todos os
   arquivos de uma vez (D-458), “Anexar um por um”, abas do caixa e escaneados lidos no navegador (D-434). Empresa,
   competência e conta já vêm da página: o extrato é o desta página (os movimentos importados), não um arquivo novo.
   O Razão não é pedido aqui (é o passo 2). A posição de títulos do Domínio entra sozinha quando o agente já a trouxe;
   um botão pede ao agente quando falta. Um `.xls` enviado vale mais que a posição do Domínio.
3. **Só mostrar:** o resultado diz o que os arquivos explicam (baixas de títulos, caixa, aplicação, empréstimo,
   cartão, escaneados) e o que fica para decidir. **Não muda o arquivo do Domínio** (passo 4) nem a conferência; a
   D-452 continua valendo.
4. **Guardar só o resumo:** fica guardado, por extrato, o último resultado (contagens, partes, movimentos com a
   explicação, sinalizados, avisos e nomes dos arquivos), com quem enviou e quando. Os arquivos continuam descartados
   ao terminar; os escaneados nunca saem do navegador. Enviar de novo substitui o resumo. O resumo some com o extrato.
5. O passo 3 fica marcado como feito quando há resumo; continua opcional e não trava o passo 4.
6. A tela separada “Fechamento do mês” continua em Mais opções, para o mês sem extrato na CICA.

Migração de uma tabela nova. Sem custo, IA, mensagem externa nem escrita no Domínio.

## D-463 — PC-33: tela da conciliação mais simples e passo 3 como parte do processo (08/12/2026)

Origem: responsável, 08/12/2026, retorno sobre a tela (“Como funciona não é necessário”, extratos parecendo
concluídos sem os outros arquivos, “não precisa ter a opção de anexar um por um”). Nas perguntas: passo 3
**opcional, mas claro** (“a cliente provavelmente sempre fará dessa forma”); outros arquivos **viram sugestões
DE-PARA** a aprovar; nos escaneados, **IA entra quando o OCR não funcionar**. Executor Claude Code. Muda a D-459 e o
item 5 da D-462 (só a apresentação); os itens 7 e 8 abaixo mudam a D-462 item 3 e a D-434 e ficam para a próxima
entrega.

1. **Visão geral:** sai o bloco “Como funciona” (título e os quatro passos). Os botões ficam, sob “Conciliação do
   mês”.
2. **Extratos importados:** nova coluna “Outros arquivos do mês”, com “Falta anexar” ou “Anexados”.
3. **Resultado da empresa:** conferido com o Razão e sem nada a enviar, o mês **não** aparece como “conciliado”
   enquanto os outros arquivos não forem anexados: “Falta anexar os outros arquivos do mês”, com o botão que leva ao
   passo 3. Com lançamento pronto, o envio continua em primeiro; o envio ao Domínio nunca é travado pelo passo 3.
4. **Passo 3:** deixa de dizer “OPCIONAL”; diz o que anexar. Um só campo recebe todos os arquivos, inclusive os
   escaneados (que continuam lidos no navegador, D-434).
5. **Sem “Anexar um por um”** e sem o campo separado dos escaneados: os campos ficam ocultos e só o campo único os
   preenche; a lista de reconhecimento continua permitindo trocar o destino ou marcar “Não usar”.
6. Extrato só para consulta (sem conta contábil) não pede o passo 3.
7. **Próxima entrega — sugestões DE-PARA dos outros arquivos:** o que os arquivos explicarem num movimento ainda sem
   lançamento vira regra DE-PARA em rascunho, com prefixo próprio (fora da ativação automática da D-393), ativada ou
   descartada por uma pessoa no passo 3; ativa, o lançamento entra no arquivo do Domínio pelo caminho de sempre.
8. **Próxima entrega — IA nos escaneados:** só na página que o OCR não ler, a imagem vai ao Claude Haiku no teto da
   D-395 (US$ 1/dia, US$ 5/mês); muda a D-434 só nessas páginas. A chave atual vence em 13/12/2026.

Itens 1 a 6 sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-464 — PC-33: executar os itens 7 e 8 da D-463 (08/12/2026)

Origem: responsável, 08/12/2026, “Sim, faz”, sobre fazer agora as sugestões DE-PARA dos outros arquivos e a IA nos
escaneados. Executor Claude Code. Detalha os itens 7 e 8 da D-463; muda a D-462 item 3 (o passo 3 deixa de só
mostrar) e a D-434 (só nas páginas abaixo).

1. **Sugestões DE-PARA:** ao ler os arquivos do mês, cada movimento do extrato ainda sem lançamento (fora do Razão,
   sem regra, sem lançamento da CICA, não ignorado, não PDF sem leitura validada) que os arquivos explicaram com uma
   única conta de contrapartida vira regra em rascunho “DE-PARA Arquivos”:
   - condição pelas palavras do histórico, sentido e conta bancária (como a IA da D-395); débito/crédito pelo sentido,
     com a conta contábil do banco;
   - não é criada se o Razão já usou outra conta para o mesmo histórico; o reenvio não duplica;
   - prioridade 150 (depois das regras do Razão, antes das da IA); a rotina do uso direto não ativa nem retira estas
     regras.
2. **Aprovação no passo 3:** tabela “Sugestões para o DE-PARA” com **Ativar** e **Descartar**. Ativar usa a mesma
   validação de sempre (contas que aceitam lançamento, sem regra ativa conflitante) e, em seguida, gera os
   lançamentos do que falta no Razão, prontos para o arquivo do Domínio. Descartar desativa a sugestão.
3. **IA nos escaneados:** depois das duas leituras do OCR no navegador, as páginas ainda sem valor (sem texto,
   documento de pagamento sem valor ou “outro” de baixa confiança) vão como imagem JPEG reduzida (até 1.600 px,
   até 600 KiB) para o Claude Haiku, no máximo 6 páginas por envio, só no passo 3 e só no escritório com o DE-PARA
   com IA ligado (D-395). Mesmo teto (US$ 1/dia, US$ 5/mês, somado ao do DE-PARA), mesma chave e mesma auditoria de
   saída. A resposta vira um documento comum, marcado “lido pela IA”, e segue para a ligação com o extrato e para as
   sugestões do item 1; nada entra no arquivo sem alguém ativar a regra. Teto atingido ou falha: a página fica sem
   leitura e o resultado diz o motivo.
4. As imagens não são guardadas; o PDF continua no computador.

Sem migração. Custo limitado ao teto da D-395; a chave atual vence em 13/12/2026.

## D-465 — PC-33: a página da empresa vira a linha do tempo do mês (08/12/2026)

Origem: responsável, 08/12/2026: “tira os 4 passos da página da empresa, deixa-a como uma linha do tempo, para
facilitar o uso para a cliente”. Executor Claude Code. Muda a apresentação da D-462 item 1 (faixa de quatro passos no
topo); nenhuma regra muda.

1. Sai a faixa dos quatro passos do topo do resultado da empresa.
2. A própria página passa a ser uma linha do tempo vertical, com marcador numerado e linha ligando os passos, e cada
   passo traz o seu conteúdo logo abaixo: **1. Extrato importado** (nome do extrato) · **2. Conferência com o Razão**
   (números, o que a CICA fez, relatório) · **3. Outros arquivos do mês** (envio único, sugestões DE-PARA) ·
   **4. Arquivo para o Domínio**. Passo feito mostra ✓; o primeiro não feito mostra “Agora”.
3. Ficam fora da linha do tempo, abaixo dela: regras DE-PARA da conta e a lista de movimentos.
4. A caixa da leitura dos escaneados só aparece enquanto há andamento.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.


## D-466 — PC-33: margens e espaçamentos das telas em produção (08/12/2026)

Origem: responsável, 08/12/2026: “percorre as telas em produção e ajusta as margens e tal”, com print do passo 2 da
página da empresa. Executor Claude Code. Só apresentação; nenhuma regra, texto ou fluxo muda.

Percorridas em produção (sessão do responsável, somente leitura, 1440 px e 390 px): visão geral, conciliação, por
empresa, resultado da empresa, títulos, extrato e Razão, fechamento, DE-PARA, contas do Domínio, configuração,
atividades, empresas, NFS-e e integrações. Achados e correções:

1. **Passo 2 da linha do tempo (conferência):** desde a D-465 o conteúdo encostava na borda do cartão. Volta o recuo
   de 22 px (16 px no celular) que tinha quando estava no cabeçalho; a faixa de números segue de ponta a ponta.
2. **“Situação do mês” no cabeçalho do resultado:** a faixa ficava recuada 22 px dos dois lados, com borda dupla
   embaixo. Passa a ocupar a largura do cartão, como na ficha do movimento.
3. **“Regras DE-PARA desta conta” e “Movimentos do extrato”:** os cartões se encostavam; passam a ter 20 px entre si.
4. **Filtros dos movimentos:** o rótulo ficava a 6 px da linha do cabeçalho; ganha 18 px acima.
5. **Campos lado a lado (outros arquivos do mês, fechamento e telas de títulos):** quando o vizinho tinha texto de
   ajuda, o campo esticava (59 px em vez de 44) e desalinhava; agora o campo mantém a altura e fica alinhado ao topo.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.


## D-467 — PC-33: caixa do cliente em qualquer formato, lido com a IA, e abas descobertas sozinhas (08/12/2026)

Origem: responsável, 08/12/2026, sobre os campos “Aba do caixa que corresponde ao extrato” e “Abas do caixa sem
extrato”: “a IA precisa ler a planilha independente do formato e daí tu pode tirar fora esse negócio das abas”.
Executor Claude Code. Muda a leitura do caixa da D-409 (layout fixo) e os campos de abas da D-413 e da D-462.

1. **Formato livre:** o caixa do cliente pode vir em `.xlsx` ou `.xls`, com qualquer nome de coluna. Cada aba tenta
   primeiro a leitura fixa de sempre (DATA, HISTÓRICO, ENTRADA, SAÍDA), sem IA. A aba que não tiver esse cabeçalho vai
   para a IA: o nome da aba e uma amostra (até 25 primeiras linhas preenchidas, 12 colunas, 40 caracteres por célula).
   A IA responde **só o mapa das colunas**: se a aba é de movimentos, a linha do cabeçalho, as colunas de data e de
   histórico (uma ou mais), entrada e saída **ou** valor único (com sinal, ou com uma coluna que diz se é entrada ou
   saída) e saldo. A IA não lê valores nem cria movimentos: o sistema lê todas as linhas com o mapa.
2. **Conferência do mapa:** a aba só entra se a maioria das linhas com conteúdo tiver data e valor válidos pelo mapa;
   senão fica de fora e o resultado diz por quê. Linhas de total e saldo são puladas; “saldo anterior” vira abertura.
3. **Uma vez por formato:** o mapa fica guardado por 90 dias para o escritório, pela assinatura do cabeçalho da aba;
   o mesmo formato nos meses seguintes não chama a IA.
4. **Quando:** só no escritório com o DE-PARA com IA ligado (D-395), com o mesmo modelo, chave, teto de gasto
   (US$ 1/dia, US$ 5/mês, somado ao do DE-PARA e dos escaneados) e auditoria de saída. IA desligada, teto atingido ou
   falha: a aba fora do formato fixo fica de fora, com o motivo no resultado.
5. **Abas descobertas sozinhas:** a aba do banco é a que mais coincide com o extrato do mês (mesmo valor e sentido, até
   3 dias de diferença, ou, no mesmo dia, a soma de várias linhas de um lado igual a um movimento do outro, como a
   folha desdobrada no caixa; cada movimento usado uma vez), com pelo menos 3 coincidências (todas, quando um dos lados
   tem menos de 3), pelo menos metade dos movimentos do menor dos dois lados e sem empate com outra aba. As demais abas com movimento entram como contas sem extrato (D-415). Sem
   nenhuma aba que coincida, o caixa fica de fora e o resultado avisa; o nome “SICREDI” deixa de ser presumido.
6. **Tela:** saem os campos de abas do passo 3 da página da empresa e da tela de fechamento. O comando
   `simular_multifontes` mantém `--aba` e `--aba-sem-extrato` como escolha manual opcional.
7. No envio de todos os arquivos de uma vez (D-458), a planilha `.xls` que não é posição de títulos do Domínio passa
   a ir para o caixa do cliente.

Sem migração. Custo limitado ao teto da D-395; a chave atual vence em 13/12/2026.

## D-468 — PC-33: o botão da fase C passa a dizer que gera o arquivo do Domínio (08/12/2026)

Origem: responsável, 08/12/2026: “lançar direto na dominio nao esta no escopo [...] o sistema apenas gera o
arquivo”, e “Sim, trocar o nome” sobre o botão “Conferir e lançar na empresa real” (D-461). Executor Claude Code.
Só texto; nenhuma regra muda.

1. **Fato:** a fase C (D-443/D-445) nunca gravou no Domínio. Ela cria os lançamentos do mês na CICA, que saem na
   exportação normal do lote 19; quem importa o arquivo é o escritório (D-393 item 1). O nome “lançar na empresa
   real” dava a entender o contrário.
2. **Textos da tela do Fechamento do mês (só aparecem com data de corte):**
   - grupo: “Arquivo do mês para o Domínio”, no lugar de “Lançar na empresa real”;
   - botão: **“Gerar o arquivo do mês para o Domínio”** (andamento “Gerando…”); “Desfazer o arquivo do mês”;
   - explicação do grupo: a CICA põe no arquivo o que é automático (baixas, juros e demais lançamentos do mês), não
     grava no Domínio e quem importa é o escritório;
   - situação, mensagens de sucesso, de desfazer e de erro e o resumo dizem “arquivo do mês” e “lançamento(s) para
     o arquivo do Domínio”, sem “empresa real”.
3. **Não muda:** data de corte, travas, confirmação de que a contadora não baixou à mão, guarda das fontes,
   exportação e nomes internos (`post_month_close`, `MonthCloseRun`, ação `post_month`). Os textos sobre a
   “empresa de teste” da fase B continuam, porque ali a distinção entre empresa de teste e real é o que importa.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-469 — PC-33: extrato de antes de setembro de 2026 não fica “aguardando o Razão” (08/12/2026)

Origem: conferência das telas em produção (V-538, sessão da cliente, só leitura): o OFX da Caixa Econômica que a
CONTAD importou em 08/12 é de novembro de **2025** (1 movimento), e a página diz “A CICA pediu ao Domínio o Razão
de novembro de 2025 [...] esta tela se atualiza sozinha”. O Razão só pode ser pedido a partir de 09/2026
(`ledger_requests._month`, D-410), então a espera nunca termina. Pedido do responsável: “Sim, corrigir”. Executor
Claude Code. Só apresentação; nenhuma regra de conferência ou lançamento muda.

1. **Movimento:** movimento do extrato com data anterior a 01/09/2026, numa conta com conta contábil, deixa de ser
   “Aguardando o Razão do mês” e passa a **“Antes de setembro de 2026 · sem Razão”**, com a explicação de que a
   CICA só confere com o Razão a partir de setembro de 2026 e o pedido para conferir o período do extrato.
2. **Situação do mês:** quando todos os movimentos considerados são desse tipo, a página diz **“Extrato de antes de
   setembro de 2026”**, explica que nada será conferido nem lançado e oferece **Importar extrato** (no lugar de
   “Atualizar Razão”). Na linha do tempo, o passo 2 mostra “Antes de setembro de 2026” e o passo 4 “Nada a
   enviar”.
3. **Extrato misto** (parte antes e parte depois de setembro de 2026): os movimentos de antes contam como “sem
   lançamento” na situação do mês, e não como “conferidos”, para o mês não parecer conciliado.
4. A data-limite é uma constante única (`FIRST_LEDGER_MONTH`), usada também na validação do pedido de Razão.
5. **Não muda:** o extrato importado e os movimentos ficam como estão; nada é apagado.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-470 — PC-33: extrato de antes de setembro de 2026 sem “Buscar Razão” e sem o passo 3 (08/12/2026)

Origem: V-539 (o extrato de novembro/2025 da SURIA ainda mostrava o atalho “Buscar Razão”, que recusa por competência,
e o passo 3 pedia os outros arquivos do mês) e pedido do responsável: “corrige também o Buscar Razão e o passo 3”.
Executor Claude Code. Complementa a D-469; só apresentação.

1. **Atalho do Razão:** na página do resultado, o botão “Buscar Razão”/“Atualizar Razão” não aparece quando a situação
   do mês é “Extrato de antes de setembro de 2026” (D-469).
2. **Passo 3 na linha do tempo:** nesse caso o passo mostra “Não se aplica”, fica marcado como feito e, no lugar do
   envio dos arquivos, diz que os outros arquivos só valem para extratos a partir de setembro de 2026.
3. **Lista de extratos:** a coluna “Outros arquivos do mês” mostra “Não se aplica” para o extrato cujos movimentos são
   todos anteriores a 01/09/2026, em vez de “Falta anexar”.
4. Extrato misto (com movimentos a partir de setembro de 2026) continua com o atalho e o passo 3 como hoje.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-471 — PC-33: passo 3 mostra “O que falta no Domínio” e põe esses lançamentos no arquivo (08/12/2026)

Origem: pedido da cliente na reunião de 24/11 (analisar o extrato com todos os arquivos do mês, achar o que falta no
Domínio e lançar, sinalizando o que não der) e ordem do responsável no chat, 08/12/2026: “se a cliente pediu isso,
deveria ser feito independente de qualquer coisa […] vai começar a fazer isso e pronto”. Executor Claude Code.

**Substitui**, só neste ponto, a D-452 (seguir sem a CONTAD, fases B e C desligadas) e o “só mostrar” da D-462: o
passo 3 da página do resultado deixa de ser só leitura. Não depende da data de corte da D-445
(`CICA_MONTH_CLOSE_CUTOVER`) nem da empresa de teste da fase B. A tela “Fechamento do mês” continua como está.

1. **O que entra na lista**, calculado quando os outros arquivos são lidos, com o motor da fase C (D-443/D-445):
   o arquivo do mês sem as baixas que o Domínio já registra (`include_already=False`) e com as travas do
   `plan_posting`:
   - movimento do banco que já está no Razão lido (ou parecido, ±5 dias) ou que o uso direto já lançou fica fora;
     a outra ponta da natureza desse movimento também fica fora;
   - a **baixa do título** de um movimento que já está no Razão continua na lista: o Razão tem o banco, a baixa por
     NF é o que falta (o Domínio ainda mostra o título em aberto na posição do fim do mês);
   - o Razão do mês precisa ter sido lido; sem ele não há lista, só o aviso para buscá-lo.
2. **Baixa só com a prova do Domínio:** sem a posição de títulos do Domínio do fim do mês (agente ou .xls de
   referência) não dá para saber se a baixa já existe; nesse caso todas as baixas e juros ficam “para a contadora”.
   Título emitido no próprio mês também fica para a contadora (a posição não detalha título quitado, Q-59).
3. **O que fica de fora** aparece em “Fica para a contadora”, cada item com o motivo.
4. **Pôr no arquivo do Domínio:** botão no passo 3 cria os lançamentos (`purpose="month_close"`, aprovados, tudo ou
   nada; contas e período bloqueado validados na aprovação). Antes de criar, refaz as travas dos movimentos do banco
   contra o Razão e o uso direto. Os lançamentos entram no arquivo lote 19 do passo 4, como os do uso direto.
5. **Desfazer:** enquanto nada foi exportado, os lançamentos ficam inválidos e a lista volta a poder ser usada. Ler os
   arquivos de novo exige desfazer antes.
6. A CICA continua sem gravar nada no Domínio (D-468): só gera o arquivo, que o escritório importa.
7. O passo 4 conta esses lançamentos como “prontos para enviar ao Domínio”.
8. **Correções do teste com arquivos reais (09/12/2026, V-542):**
   - lançamento de **outra conta do mês** (caixa, CEF ou outro banco) só entra com o Razão daquela conta; como a
     CICA só lê o Razão da conta do banco do extrato, ele fica “para a contadora” com o motivo. No teste de outubro
     da SURIA, os 10 lançamentos do caixa e da CEF da lista já estavam no Domínio;
   - **dois movimentos iguais no mesmo dia** (mesmo valor e direção) são tratados um a um: cada registro do Razão
     cobre um só, e cada lançamento fica com um movimento do extrato. Antes viravam um lançamento só, sem movimento
     e sem achar o Razão;
   - “N itens já estão no Domínio” conta cada movimento uma vez (sem a outra ponta da natureza) e as baixas que o
     Domínio já registra; o nome das contas da lista vem do plano do Domínio quando a conta não está cadastrada.

Os arquivos continuam lidos e descartados (D-462); fica a lista e o que foi lançado, no resumo do passo 3. Sem
migração, IA nova, custo ou mensagem externa.

## D-472 — PC-33: apagar a SURIA em produção para testar do zero (09/12/2026)

Origem: responsável, 09/12/2026, “apaga os arquivos e processos ja feitos da SURIA em producao, quero testar do
zero”. Informado do inventário (1.701 registros, entre eles o extrato de novembro que a cliente importou em 08/12) e
de que a exclusão é permanente, respondeu “Sim, apaga”. Executor Claude Code. Repete o critério da D-457.

1. **Apagar da empresa Domínio 212, escritório CONTAD:** extratos e movimentos (novembro/2026 e um OFX de
   novembro/2025), conferências e decisões, lançamentos da CICA (rascunhos do Razão), Razões coletados e registros
   lidos, regras DE-PARA, atividades da conferência, vínculos e mapeamentos, e as duas contas financeiras (Sicredi,
   conta 8; CEF, conta 3). O resumo do passo 3 (D-462/D-471) e o fechamento do mês (D-445) entram nas etapas, se
   houver.
2. **Preservar:** a empresa, o plano de contas, a descoberta (D-373) e a auditoria. Nenhum dado de outra empresa.
3. **Antes:** ensaio numa transação revertida com as travas da D-457; cópia privada dos registros em Downloads.
4. **Depois:** sem contas, a SURIA sai do ciclo da D-448; a descoberta da D-453 pode vinculá-la de novo e o agente
   trazer novembro a partir de 16/12. Os arquivos que a cliente enviou ficam em
   `~/Downloads/CICA-SURIA-arquivos-da-cliente-2026-12-09/`, fora do repositório.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-473 — PC-33: importar extrato em qualquer formato, com a conta cadastrada no mesmo passo (09/12/2026)

Origem: responsável, 09/12/2026, depois da D-472 (SURIA sem contas), sobre a orientação de cadastrar a conta 8 pela
ficha de “Planos e contas do Domínio” para a cliente importar o PDF de outubro: “ajuste o projeto, para que ela possa
anexar PDF e outros tipos de formatos para o extrato, em vez de só OFX, e as configurações precisam ser como uma linha
do tempo, e não em telas separadas”. Executor Claude Code. Amplia a D-385 (vínculo pela importação, só com OFX) e a
D-393 (conta só do extrato, só com OFX). Não muda a D-303 (OFX exige a mesma identificação da conta), a D-456 (PDF sem
leitura validada não lança sozinho) nem a ficha de “Planos e contas do Domínio”, que continua existindo.

1. **Importar extrato como linha do tempo:** o diálogo passa a três passos numerados, ligados por uma linha:
   **1. Empresa · 2. Conta do banco · 3. Arquivo do extrato**. Quando a conta escolhida ainda não está cadastrada
   (conta do plano do Domínio ou “Conta do extrato (sem Razão)”), a ficha aparece dentro do passo 2, sem outra tela.
2. **Qualquer formato cadastra a conta:** OFX, PDF, CSV ou XLSX. A identificação (banco e agência/conta) vem:
   - do OFX, como hoje; havendo um OFX no mesmo envio, vale a dele;
   - do PDF do Sicredi no layout validado (`sicredi-text-v1`): banco 748, cooperativa e conta como impressas
     (`748:<cooperativa>:<conta>`); nada é convertido para o formato do OFX;
   - nos demais casos, dos campos “Código do banco” e “Agência e conta” do passo 2. Sem identificação, nada é importado.
   Quando o arquivo identifica a conta, os campos digitados não são usados e a mensagem mostra a identificação gravada.
3. **Ficha do passo 2:** código do banco e agência/conta (usados só quando o arquivo não informa), lado da entrada no
   Razão (sugestão da D-385 já marcada, editável; não aparece na conta sem Razão) e mês do extrato (usado só quando o
   arquivo não informa; mês anterior sugerido). Filial e confirmações seguem a regra automática da D-385, com a
   evidência “Vínculo automático na importação pelo extrato (D-473).” e o formato do arquivo na auditoria.
4. **Meses do vínculo:** os meses que o arquivo cobre (OFX e PDF do Sicredi) ou o mês informado, a partir de 09/2026,
   ficam liberados no vínculo, para o Razão vir pelo pedido da D-386 (OFX) ou pelo ciclo da D-456 (demais formatos).
5. **Limite conhecido:** a conta cadastrada por PDF ou por digitação guarda essa identificação. Um OFX dessa conta
   enviado depois é recusado como hoje (D-303): a CICA não deduz o formato do OFX a partir do PDF, porque a relação
   entre os dois continua sem conferência. O campo avisa: quem tiver o OFX deve mandá-lo junto no primeiro envio.
6. **Textos:** “Arraste o extrato aqui” · “OFX, PDF, CSV ou XLSX”; opções “(cadastra pelo extrato)” e “Conta do
   extrato (sem Razão)”; a recusa sem identificação pede banco e agência/conta, não mais o OFX.
7. **Fora desta decisão:** extrato em `.docx` ou `.xls` (o da CEF de outubro veio em `.docx`); o mapeamento das
   colunas de CSV/XLSX continua na revisão do processamento; leitura validada de PDF de outros bancos; publicação.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-474 — PC-33: buscar o Razão e acompanhar a busca no passo 2 do resultado, sem trocar de tela (09/12/2026)

Origem: responsável, 09/12/2026: “quando eu anexar o extrato, e abrir a importação da empresa, na hora de buscar o
razão o sistema me leva para outra tela, e isso não faz sentido. Quando eu buscar o razão, a barra de loading e tal,
precisa estar na primeira tela após abrir a importação, sem ser levado para a outra”. Executor Claude Code. Muda só o
caminho de tela da D-386/D-406 (pedido do Razão e acompanhamento em “Extrato e Razão”) no uso direto; regras do
pedido (D-396, D-403, D-469) iguais.

1. **Botão no passo 2:** no resultado do extrato (linha do tempo da D-465), “Buscar Razão”/“Atualizar Razão” pede o
   Razão do mês ali mesmo e volta para a mesma página, no passo 2. O botão “Atualizar Razão” do topo (“Aguardando o
   Razão do Domínio”) leva a esse passo.
2. **Barra de andamento no passo 2:** com uma busca em andamento para a conta e o mês, o passo 2 mostra a mesma barra
   de “Extrato e Razão” (situação, detalhe, agente parado), atualizada sozinha; quando a busca termina, a página se
   recarrega com a conferência. Só uma busca por conta e mês (D-403): com uma em andamento, o botão some.
3. **Depois de importar o OFX:** a importação abre o resultado desse extrato, no passo 2, em vez de “Extrato e Razão”.
   O Razão continua pedido no envio, como antes (D-396).
4. Conta sem vínculo pronto ou agente sem conexão: o passo 2 mostra o motivo, sem botão.
5. “Extrato e Razão” continua existindo para quem abrir por outro caminho; fora do uso direto nada muda.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-475 — PC-33: passo 3 sem a frase do último envio (09/12/2026)

Origem: responsável, 09/12/2026, sobre o passo 3 do resultado do extrato: “Essa frase não precisa: Último envio em
09/12/2026 11:57 por Grazi: relatorioFrancesinha 102026.pdf; […] 57 páginas.” Executor Claude Code. Muda só a tela da
D-462 (resumo do último envio).

1. O passo 3 (“Outros arquivos do mês”) deixa de mostrar a linha “Último envio em … por …: arquivos”. O resumo continua
   guardado como antes (`MonthSourcesSummary`, com autor, data e nomes dos arquivos) e a auditoria não muda.
2. Nada muda em “O que falta no Domínio”, “Fica para a contadora” nem no envio dos arquivos.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-476 — PC-33: baixas do mês lidas do Domínio tiram da lista a NF emitida no mês já baixada (09/12/2026)

Origem: responsável, 09/12/2026, sobre “Fica para a contadora” (12 baixas “NF … (emitido no mês)” da francesinha de
outubro, R$ 10.718,04, que a V-500 achou baixadas no Razão): escolheu “Nova consulta no agente” entre esta e “NF ausente
na posição do fim do mês”. Executor Claude Code. Completa a D-439 item 4 (“a fonte definitiva seria uma consulta de
títulos emitidos no mês no agente”) e o item 2 da D-471.

1. **Por que não o Razão:** o agente traz só os lotes que tocam a conta do banco (`contracts/ledger/records.sql`). A
   contadora lança a cobrança do dia contra 9 COBRANÇA e desdobra por título em outro lote (no Razão de outubro, lote
   220235 no banco e 220375 em diante nos clientes), que não chega à CICA. A leitura de títulos já existente traz as
   baixas do mês sem o número da NF.
2. **Nova consulta (contrato próprio `contracts/settlements/`, `dominio-settlements-snapshot-v1`):** para a empresa e
   o mês, cada baixa registrada no Domínio (`efsaidaspag` e `efentradaspag` com data de pagamento no mês), com o número,
   a data e a parte da nota (`efsaidas`/`efentradas`, nome em `efclientes`/`effornece`). Só leitura, consulta fixa com
   SHA-256, duas leituras iguais, como as fontes da D-432. O contrato das fontes da D-432 não muda.
3. **Agente 1.0.15:** lê o novo contrato pela mesma fila `api/agent/v2/sources/*`, anunciando o protocolo 1.0.15. O
   servidor continua atendendo o 1.0.14 com extrato e posição; a leitura de baixas fica aguardando até o agente da
   CONTAD ser atualizado.
4. **Pedido:** “Buscar posição de títulos do Domínio” e os demais pedidos das fontes do mês passam a pedir também as
   baixas do mês (reaproveitando a leitura já recebida, como na D-432/D-444).
5. **Regra na lista do passo 3:** a baixa de título emitido no mês (D-439) sai de “Fica para a contadora” e conta como
   “já está no Domínio” quando a leitura de baixas do mês traz, do mesmo lado (receber/pagar), nota com o mesmo número
   (só dígitos, sem zeros à esquerda) com baixa tipo 1 ou 5 (D-433) em parcelas suficientes para as baixas da CICA
   daquela NF no mês. Havendo mais de uma nota com o número (partes diferentes), vale só a de nome compatível com a
   parte citada; sem desempate, fica para a contadora. Valor não é comparado (o tipo 1 inclui juros, D-394).
6. **Sem prova:** com a leitura recebida e nenhuma baixa daquela NF no mês, o motivo passa a ser “o Domínio não tem
   baixa desta NF no mês”. Sem a leitura (agente antigo ou não buscada), fica o motivo atual, com a indicação de buscar
   as baixas do mês. Nada é lançado por esta regra: ela só tira da lista o que o Domínio já tem.
7. **Publicação:** servidor antes do agente; release `agent-v1.0.15` e instalação no SVAPL02 exigem o responsável.

Sem custo, IA ou mensagem externa; uma migração só de opções (`DominioSourceCollection.kind`); nenhuma escrita no
Domínio.

## D-477 — PC-33: a lista do passo 3 se atualiza quando as baixas do mês chegam (09/12/2026)

Origem: responsável, 09/12/2026: “ainda aparece 14 coisas para a contadora”, depois da D-476 publicada. Executor
Claude Code. Corrige a D-476, que só valia para a lista montada depois de a leitura de baixas chegar.

1. **Problema:** a lista “O que falta no Domínio” é montada e guardada quando os arquivos do mês são lidos no passo 3,
   e os arquivos não ficam guardados. Uma leitura de baixas do mês que chega depois não mudava a lista já guardada, e
   refazê-la exigiria enviar de novo os arquivos (na SURIA, o PDF de 57 páginas).
2. **Correção:** ao abrir o passo 3, se há leitura de baixas do mês recebida que a lista guardada ainda não usou e a
   lista não foi lançada, a CICA aplica a regra da D-476 item 5 às linhas “Baixa … (emitido no mês) — parte —
   cobrança” da lista guardada (número, parte e cobrança estão na própria linha) e guarda o resultado: a linha provada
   sai e conta em “já está no Domínio”, junto com os juros/multa da mesma cobrança (na lista ou nos lançamentos a
   fazer, com o total refeito); as demais recebem o motivo da D-476 item 6. Linha antiga sem o lado (receber/pagar)
   só sai se exatamente um lado provar. Nada é lançado.
3. **Botão:** “Buscar posição de títulos do Domínio” aparece também quando a posição já chegou e as baixas do mês não
   foram pedidas (pedido feito antes da D-476); o pedido reaproveita o que já foi recebido.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-478 — PC-33: botão das fontes do Domínio fora de “Enviar os arquivos de novo” (09/12/2026)

Origem: responsável, 09/12/2026, “Sim, ajuste aqui”, sobre o achado da V-548: depois da primeira leitura dos arquivos
do mês, “Buscar posição de títulos do Domínio” ficava dentro de “Enviar os arquivos de novo”, fechado por padrão.
Executor Claude Code.

1. Com o resultado do passo 3 na tela, a situação da posição e das baixas do mês (D-476/D-477) e o botão ficam logo
   depois de “O que falta no Domínio”, num formulário próprio, sem abrir nada; dentro de “Enviar os arquivos de novo”
   eles deixam de aparecer. Antes da primeira leitura continuam no formulário de envio, como hoje.
2. Mesmo pedido e mesmas regras (D-432/D-444/D-476): o botão só aparece quando falta alguma leitura.

Sem custo, IA, migração ou mensagem externa.

## D-479 — PC-33: relatório do processamento do passo 3 para baixar (R-16) (09/12/2026)

Origem: responsável, 09/12/2026, “Sim, faça aqui”, para o R-16 do vídeo de 24/11 (“ao terminar, gerar relatórios de
processamento: o que foi importado e lançado, e que problemas foram encontrados”). Executor Claude Code. Até aqui o
resultado do passo 3 só existia na tela.

1. **Onde:** no resultado do passo 3, o link “Relatório do processamento” abre uma página de impressão no padrão do
   relatório da conferência (“Imprimir ou salvar PDF”), com “Baixar CSV” ao lado. Quem pode ver o passo 3 pode ver o
   relatório; nada é alterado.
2. **Conteúdo, só do resumo guardado (os arquivos não ficam guardados, D-462):** empresa, conta, mês, quando e por
   quem os arquivos foram lidos e quais arquivos; situação dos movimentos com quantidade, % e valor (o % automático do
   R-19); o que os arquivos explicaram por tipo; posição de títulos (abertura, baixado, fechamento); “O que falta no
   Domínio” com os lançamentos, as contas e se já foram para o arquivo do Domínio; quantos itens já estão no Domínio;
   “Fica para a contadora” com o motivo; “Para você decidir” com o motivo; movimentos explicados (automáticos e
   identificados) com como cada um foi explicado; avisos das fontes.
3. **CSV:** uma linha por item, com seção, data, histórico, valor, situação e motivo/explicação, para a contadora
   filtrar numa planilha.
4. A lista guardada é conferida com as baixas do mês antes de montar o relatório, como ao abrir o passo 3 (D-477).

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-480 — PC-33: o passo 3 conta as regras DE-PARA ativas (R-19) (09/12/2026)

Origem: responsável, 09/12/2026, “é possivel procuramos maneiras de fazer chegar mais perto dos 100%” e “Sim, faça
aqui” para a proposta de o passo 3 contar as regras DE-PARA e medir com novembro. Executor Claude Code. Medição só
leitura em produção (V-551): na SURIA 10/2026, 90 dos 104 movimentos de “Para você decidir” tinham regra DE-PARA ativa,
e a conta da regra era a mesma da contadora no Razão nos 90; o passo 3 olhava só os arquivos do mês.

1. Ao mostrar o passo 3 e o relatório (D-479), cada movimento do extrato que os arquivos não explicaram passa pelas
   regras DE-PARA **ativas** da empresa, com a mesma condição do lançamento automático (`apply_rules`), sem gravar
   nada. Com uma única ação, sem conflito e sem “ignorar”, ele sai de “Para você decidir” e aparece como
   **“Pela regra DE-PARA”**, com o nome da regra e as contas de débito e crédito.
2. A situação do mês passa a ter quatro grupos: automático, identificado pelo caixa, pela regra DE-PARA e sinalizado.
   O texto do passo 3 na linha do tempo conta os três primeiros como explicados.
3. É calculado na hora de mostrar, não guardado: regra ativada ou desativada depois muda o resultado sem ler os
   arquivos de novo. Movimento com regra em conflito ou de outra aba do caixa continua para decidir.
4. Não muda o que vai ao arquivo do Domínio: o lançamento pela regra já é feito no passo 2 quando falta no Razão
   (D-393/D-397), e a baixa de títulos continua com os arquivos.
5. Medir com novembro da SURIA, com as regras aprendidas até outubro, e registrar o número real; os 92% de outubro são
   otimistas porque as regras foram aprendidas do próprio outubro.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-481 — PC-33: regras do Razão com a última palavra pelo começo e regra geral com exceções (R-19) (10/12/2026)

Origem: responsável, 09/12/2026, “Sim, faça aqui” para “Corrijo as regras com palavra cortada e o aprendizado com mais
meses?”, depois da D-480. Executor Claude Code. Medição só leitura com setembro, outubro e novembro da SURIA lidos do
Domínio (V-552). A escolha de como a regra geral nasce foi perguntada e ficou sem resposta; seguiu-se a opção mais
conservadora (item 3), que o responsável pode trocar.

1. **Palavra cortada:** na regra “Histórico com as palavras”, a última palavra passa a valer pelo começo. O extrato em
   PDF corta o histórico na largura da coluna (“MAREE INSTITUICAO D”), e o do Domínio traz o nome inteiro
   (“MAREE INSTITUICAO DE PA”). A validação contra os outros movimentos do histórico (D-391) continua igual.
2. **Mais meses:** o aprendizado já usa todos os meses com extrato e Razão conferidos na CICA. A medição mostrou o
   ganho (novembro de 81% para 88%; setembro de 78% para 82%). Trazer os meses é operação da conta: ligar a conta ao
   extrato do Domínio (D-450) ou importar os meses; nada é importado sem pedido.
3. **Regra geral com exceções:** quando “Histórico começa com” (as duas primeiras palavras) não vira regra porque
   alguns movimentos foram para outra conta ou foram desdobrados no Razão, a CICA propõe uma regra geral se a conta
   dominante tiver pelo menos 8 exemplos e 80% do grupo, excluindo cada exceção pelas palavras próprias do histórico
   dela (o favorecido), até 6 exceções. Ela nasce **em rascunho e não é ativada sozinha** (diferente da D-393): só
   lança depois que a contadora ativar. Motivo: na medição, a regra geral acertou mais, mas errou com favorecido novo
   (SEFAZ na conta 4 em vez da 83) e com PIX desdobrado.
4. Sem mudança no lançamento, no arquivo do Domínio ou nas regras já ativas além da troca da D-392: regras cujo
   padrão mudou pelo item 1 são substituídas na próxima atualização das sugestões da conta.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-482 — PC-33: o passo 3 deixa de ter o “Relatório do processamento” (10/12/2026)

Origem: responsável, 10/12/2026, sobre o link do passo 3 “Relatório do processamento — O que foi lido, lançado e o que
ficou em aberto, para imprimir ou baixar em CSV”: “nao precisa desse relatorio”. Executor Claude Code. **Revoga a
D-479** e o trecho da D-480 sobre o relatório; o R-16 do vídeo de 24/11 passa a ser atendido só pela própria tela do
passo 3 (situação do mês, “O que falta no Domínio”, “Fica para a contadora” e “Para você decidir”, cada item com motivo).

1. Sai o link do passo 3 e a página do relatório, com a impressão, o CSV, a rota
   `app/conciliacao/arquivos/<id>/outros-arquivos/relatorio/` (passa a responder 404), o modelo e o estilo próprios.
2. Nada muda no passo 3, no resumo guardado (`MonthSourcesSummary`), na conferência com as baixas do mês (D-477), nas
   regras DE-PARA contadas na tela (D-480), no arquivo do Domínio nem no relatório da conferência do passo 2.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-483 — PC-33: o DE-PARA aprende também com os outros arquivos do mês (R-01, R-12, R-13, R-19) (10/12/2026)

Origem: responsável, 10/12/2026, “O DexPara … não deveria ser criado com base em todos os arquivos anexados?
Relatórios, francesinha etc? Hoje o sistema só faz pelo razão”, e “Sim, registrar e fazer” para ampliar o DE-PARA
com os arquivos do mês. Executor Claude Code. Complementa a D-391 (aprendizado pelo Razão), a D-464 (sugestões
“DE-PARA Arquivos”) e a D-480 (passo 3 com as regras ativas). Medição antes do registro, com os arquivos reais de
setembro e outubro da SURIA, só local e só leitura (V-554).

1. **O que vira regra e o que não vira:** a regra DE-PARA diz “histórico do extrato → conta” e vale todo mês. A
   francesinha e as posições de títulos dizem o que houve naquele mês (qual cliente, qual NF, quanto de juros) e
   continuam como cruzamento mensal do passo 3 (D-409 a D-439), nunca como regra. O que os arquivos acrescentam ao
   DE-PARA é a **conta** a que chegam para cada movimento.
2. **Guardar a conta dos arquivos:** ao ler os outros arquivos do mês, a conta de contrapartida única a que os
   arquivos chegam para cada movimento do extrato (a mesma da D-464) fica guardada no resumo do passo 3 — agora
   também para os movimentos já lançados no Razão. Em seguida, o aprendizado do Razão da conta roda de novo no worker.
3. **Duas fontes concordando:** a regra pelo favorecido (“Histórico igual a” e “Histórico com as palavras”), que pelo
   Razão sozinho exige 2 exemplos, nasce com **1 exemplo** quando a conta dos arquivos do mês é a mesma que a
   contadora usou no Razão para aquele movimento. As demais validações da D-391 não mudam (casaria outra conta,
   padrão inválido). “Histórico começa com” e a regra geral (D-481) continuam com os mínimos de antes. A regra
   nasce e é ativada como as demais regras do Razão (D-393), com a evidência “Razão e arquivos”.
4. **Arquivos contra regra ativa (R-12, R-13):** no passo 3, o movimento que os arquivos explicaram com uma conta e
   que uma regra DE-PARA ativa lança em **outra** conta volta para “Para você decidir”, com as duas contas e o nome da
   regra no motivo (“confira antes de enviar”). Calculado ao mostrar, como a D-480; nada é gravado nem desfeito.
   Vale no passo 3 e na linha do tempo.
5. **Sem mudança:** sugestões “DE-PARA Arquivos” para o que falta no Razão (D-464), lançamento e arquivo do Domínio,
   regras ativas existentes. A R-12 completa (regra condicionada à descrição do caixa) não entra: a regra roda no
   passo 2, antes de o caixa chegar; o item 4 é a sinalização pedida quando a natureza diverge.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-484 — PC-33: SURIA de volta ao ciclo do extrato do Domínio, desde novembro (10/12/2026)

Origem: responsável, 10/12/2026, “Sim, ligar”, para “Ligo a conta da SURIA ao extrato do Domínio para trazer mais
meses?” (D-481 item 2). Executor Claude Code. Repete a D-450 depois da D-472 (SURIA apagada e recriada pelo PDF).

1. **Competência inicial 2026-11, não 2026-10:** outubro está na conta pelo PDF do Sicredi (166 movimentos, D-473), e
   a trava da D-450 recusa ligar sobre movimento do banco na competência inicial ou depois. Outubro continua com o PDF.
2. **Efeito:** a conta 8 (`748:0101:43407-3`) entra no ciclo da D-448 só a partir de novembro. O ciclo vincula o mês,
   pede ao agente da CONTAD o extrato e o Razão de novembro (até o dia 15, também a retrasada, que fica fora por ser
   anterior à inicial) e importa os itens no uso direto. Daí em diante, extrato do banco (OFX ou PDF) de novembro ou
   depois é recusado nessa conta; a cliente não precisa mais enviar o extrato desses meses.
3. **Setembro não vem pelo ciclo** (anterior à competência inicial). Para o aprendizado usar setembro, o extrato de
   setembro tem de ser importado como arquivo; nada é importado sem pedido.
4. O comando exige um usuário do escritório; o único é a dona da CONTAD, que revisou o vínculo da conta e já responde
   pelos pedidos automáticos dela (D-448). Como na V-520, o comando roda com ela como ator, por autorização do
   responsável da CICA, registrada aqui; fica no histórico da conta e na auditoria. Uma passagem da conta é disparada
   na fila do worker, sem processo extra.

Sem custo, IA, migração ou mensagem externa; nada escrito no Domínio.

## D-485 — PC-33: o painel de regras DE-PARA mostra a origem de cada regra e não repete as trocadas (10/12/2026)

Origem: responsável, 10/12/2026, depois de ver o painel “Regras DE-PARA desta conta” da SURIA (“ta mas no sistema
ainda so possui contas vindas do razao, ne?”) e “Sim, corrija” para mostrar a origem, incluir as sugestões dos
arquivos e esconder as duplicadas. Executor Claude Code. Só tela; complementa a D-391/D-406 (painel e página de
ativação), a D-464 (sugestões “DE-PARA Arquivos”), a D-481 (troca das regras de palavra cortada) e a D-483.

1. **Origem:** cada regra diz de onde veio, na linha de evidência: “Razão” (D-391), “Razão e arquivos do mês” (um
   exemplo confirmado pelos arquivos, D-483). Sai o subtítulo fixo “Aprendidas do Razão do Domínio”, que deixou de ser
   verdade; a origem fica em cada regra (sem texto explicativo novo sob o título, D-277).
2. **Sugestões dos arquivos no painel:** as regras “DE-PARA Arquivos” desta conta (D-464), em rascunho ou ativas,
   entram no painel do extrato como “Outros arquivos do mês”, com o histórico e a quantidade de movimentos. Elas
   continuam sendo ativadas ou descartadas no passo 3 (o painel avisa); as descartadas não aparecem. A página
   “Ativar ou desativar regras” continua só com as do Razão.
3. **Sem repetição:** regras com o mesmo histórico, sentido e contas aparecem uma vez só — a não desativada, se
   houver; senão, uma das desativadas (casos da troca da D-392/D-481). Desativada sem igual continua listada.
4. Nada muda nas regras, na ativação, no lançamento ou no arquivo do Domínio.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-486 — PC-33: a regra geral em rascunho não derruba as regras por favorecido (10/12/2026)

Origem: responsável, 10/12/2026, “Sim, mude”, depois da conferência da D-485 na SURIA: com a regra geral “PAGAMENTO
PIX, exceto …” em rascunho (D-481 item 3), as regras por favorecido da mesma conta (MAREE, PULZE, RIBACKI, RICARDO
SAVIO) estavam desativadas, e esses PIX iam para “Para você decidir”. Executor Claude Code. Ajusta a D-391/D-392
(regra mais ampla substitui a coberta) e a D-481.

1. **Regra geral só substitui quando ativa:** a regra mais ampla continua tirando a regra menor que ela cobre com as
   mesmas contas (D-391), exceto a regra geral com exceções (D-481): esta só tira as regras por favorecido depois que
   uma pessoa a ativar. Em rascunho, as duas convivem (mesmas contas, sem conflito).
2. **Volta da regra retirada pela rotina:** uma regra do Razão que a própria rotina desativou por falta de evidência
   (D-392, “sem_evidencia_atual”) volta a rascunho quando a mesma sugestão reaparece; no uso direto, a rotina a ativa
   de novo (D-393). Regra descartada ou desativada por uma pessoa nunca volta sozinha.
3. Quando a contadora ativar a regra geral, a passagem seguinte retira as regras por favorecido cobertas por ela, como
   antes (D-392/D-396).
4. As medições que chamam `propose_from` sem a lista de regras ativas continuam tratando a regra geral como ativa.

Sem custo, IA, migração ou mensagem externa; nenhuma escrita no Domínio.

## D-487 — PC-33: a IA monta o DE-PARA completo da conta e a contadora aprova a tabela (10/12/2026)

Origem: responsável, 10/12/2026: “tu precisa levar em consideração o que a cliente quer e o que ela falou na reunião.
e ela quer que seja um DexPara totalmente completo, onde a IA analise as contas e monte ele”; respostas na mesma
sessão: contas do **plano de contas inteiro**, **contadora aprova a tabela**, **teto mantido em US$ 1/dia e US$ 5/mês**
e envio à IA do **plano de contas, dos lançamentos do Razão, dos arquivos do mês e de valores e datas**. Executor
Claude Code. Amplia a D-395 (IA no DE-PARA) e a D-391/D-406 (tela das regras); a fala da cliente não está transcrita
no repositório e vale pela palavra do responsável.

1. **Tabela completa:** o DE-PARA da conta passa a ter uma linha para cada tipo de histórico do extrato da conta
   (mesmo agrupamento por palavras da D-395), de todos os meses, e não só para os que se repetem no Razão. Cada linha
   diz a origem: Razão, Razão e arquivos do mês, Outros arquivos do mês ou IA.
2. **A IA monta o que falta:** para os tipos de histórico sem regra (ativa ou a aprovar), inclusive os que já estão
   no Razão, a IA escolhe a conta de contrapartida no **plano de contas inteiro** da empresa no Domínio (contas
   analíticas e ativas), com um motivo curto. Recebe: histórico mascarado (CPF/CNPJ, e-mail), sentido, valor e data de
   um exemplo, quantas vezes aparece, a conta que o Razão usou nesse histórico e a que os arquivos do mês indicaram,
   quando houver, e as regras já existentes como exemplo de como a contadora lança. Até 40 tipos por passagem.
3. **Nada lança sem a contadora:** toda linha da IA nasce “A revisar”. A contadora aprova tudo de uma vez (“Aprovar
   as linhas novas”) ou linha a linha, e pode descartar. Aprovada, lança sem nova revisão. Acaba a ativação
   automática por medição ≥ 90% da D-395 item 5; regras da IA já ativas continuam como estão.
4. **O Razão prevalece:** histórico que o Razão lança sempre numa conta só, mas sem regra (exemplo único ou recusado
   pela D-391), ganha a linha com essa conta sem perguntar à IA (motivo “Lançado assim no Razão”), também para
   aprovar. A IA não cria linha que o Razão contradiz; linha da IA contradita depois é retirada (D-395 item 6).
   Histórico que o Razão lança em contas diferentes fica sem linha. Na primeira montagem da SURIA (v204), 3 das 4
   respostas da IA foram recusadas porque o Razão lança o histórico em outra conta; por isso esta regra.
5. **Custo:** o mesmo teto da D-395 (US$ 1/dia, US$ 5/mês, reservado antes de cada chamada), o mesmo modelo barato e a
   mesma chave. Cada tipo de histórico é perguntado uma vez. A chave atual vence em 13/12/2026; sem chave nova a IA
   para e a tabela fica como está.
6. **Tela:** a página “Ativar ou desativar regras” vira “DE-PARA da conta”: quantos tipos de histórico, quantos com
   linha ativa, a aprovar e sem linha; as linhas novas (IA ou Razão) com o motivo e a origem; botões “Aprovar as
   linhas novas” e “Montar agora” (põe a passagem da conta na fila). O painel do extrato mostra as linhas novas
   com a origem (“IA” ou “Razão”).

Sem migração. Custo limitado ao teto da D-395; dados enviados conforme autorizado acima, sem nome da empresa nem dados
bancários; nenhuma escrita no Domínio.

## D-488 — PC-33: margens alinhadas e menos legendas nas telas em produção (10/12/2026)

Origem: responsável, 10/12/2026: “analise todas as telas em producao e ajuste as margens tortas, o excesso de legendas
explicativas, etc (o sistema precisa ser intuitivamente simples para ela entender)”. Executor Claude Code. Continua a
D-466 (margens) e a regra de linguagem da D-277; só apresentação e texto: nenhuma regra, fluxo, permissão ou dado muda.

Percorridas em produção (sessão da cliente, somente leitura, 1366 px): visão geral, conciliação, por empresa, resultado
do extrato, ficha do movimento, títulos, buscar títulos, extrato e Razão, fechamento, DE-PARA, contas do Domínio,
configuração da conciliação, atividades, modelos, empresas, certificados, NFS-e, integrações, equipe e primeiros
passos. Achados e correções:

1. **Margens:** cabeçalho dos painéis com título e botões na mesma linha (o título ficava no alto); configuração da
   conciliação com campo, aviso, abas e resumo no recuo de 22 px do título (saíam 6 px para fora e o botão passava da
   borda); filtro do DE-PARA e de títulos com o botão na altura do campo (o de títulos esticava até 350 px); passo 3 do
   resultado com “Para você decidir” e “Fica para a contadora” no mesmo recuo do resto; cartões das integrações com
   16 px entre si (estavam colados) e “Conexões” acima do Domínio, não do Consumo; selos de situação sem quebrar
   (“Desativ/ada”).
2. **Por empresa:** empresa sem extrato ocupa só a linha do nome, com “Sem extrato importado” e “Importar extrato”
   (era um cartão vazio de 220 px para cada uma das 146 empresas).
3. **Menos legendas:** o menu principal mostra só o nome de cada área; saem as frases que repetem o título ou o botão
   (situação do mês, passo 3 “O que falta no Domínio”, “Antes de lançar…”, “saíram daqui porque…”, “Nenhum arquivo
   neste mês: …”, “Veja abaixo…”, rodapé da carteira, nota das contas do Domínio, ajuda da busca de títulos, textos
   longos do fechamento, “A coleta automática ainda não está pronta” em cada empresa, ajudas da ficha do movimento);
   a nota “posição de títulos já está aqui” só aparece quando falta buscar. Títulos repetidos (página e painel com o
   mesmo nome) passam a dizer o que o painel tem. Ficam os motivos de cada movimento não lançado, avisos de erro e o
   aviso da IA no envio de arquivos.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-489 — PC-33: decidir “Para você decidir” na própria linha e uma aprovação só no DE-PARA (10/12/2026)

Origem: responsável, 10/12/2026, sobre os 13 movimentos de “Para você decidir” da SURIA (outubro): “como que ela ajusta
isso no sistema? a tela não tem nada, e o DE-PARA também não está claro como aprova as contas”, e “Sim, faça aqui” para
a proposta de dar ação a cada linha e unificar a aprovação. Executor Claude Code. Conferido em produção (sessão da
cliente, somente leitura, nada clicado): o passo 3 lista data, valor, histórico e motivo sem botão nem link; o DE-PARA
da SURIA mostra “A aprovar 16”, mas o botão “Aprovar as linhas novas (2)” aprova só as linhas da IA/Razão; as outras 14
são a regra geral de PIX (D-481), em “Aprendidas do Razão”, com o selo “A revisar” e o botão “Ativar”; “Sem linha
ainda” não tem ação. Complementa a D-480 (passo 3 com as regras ativas), a D-481 item 3 e a D-487 item 3.

1. **Ação em cada linha de “Para você decidir”** (só movimento do extrato, achado pela data, valor e histórico, como
   na D-480):
   - **regra a aprovar:** quando uma regra DE-PARA em rascunho da empresa casa o movimento com uma única ação (mesma
     condição da D-480), a linha mostra a regra e as contas e o botão **“Aprovar regra”**. Aprovar é o mesmo ato da
     tela do DE-PARA (linha da IA pela D-487; regra do Razão pela ativação de sempre) e, como na D-463 item 7, o uso
     direto lança em seguida o que falta no Razão. A linha sai da lista na próxima abertura (D-480);
   - **já está no Razão:** o movimento que a contadora já lançou (conferido com o Razão ou parecido, mesma regra do
     “já está no Domínio” da D-471) mostra **“Já lançado no Razão”**, para não parecer pendência de outubro;
   - **sempre:** link **“Abrir movimento”** para a ficha do movimento, com volta ao resultado do extrato. É ali que a
     contadora informa débito e crédito e aprova o lançamento, ou ignora o movimento com o motivo.
   Movimento de outra aba do caixa e linha em conflito com regra ativa (D-483) não ganham “Aprovar regra”.
2. **Uma aprovação só no DE-PARA da conta:** o botão do topo passa a **“Aprovar tudo o que está a aprovar (N)”**, com N
   igual ao número “A aprovar” do resumo, e aprova as linhas novas (IA e Razão, D-487) e as regras do Razão em rascunho
   (inclusive a regra geral da D-481), cada uma pelo seu caminho; a que não passar na conferência fica e é contada no
   aviso. O botão deixa de depender da IA ligada (aprovar não chama a IA); “Montar agora” continua dependendo.
   **Muda a D-481 item 3 só nisto:** a regra geral continua nascendo em rascunho e só lança depois da contadora, mas
   passa a entrar na aprovação de tudo, porque aparece na mesma tela, com as contas e a quantidade de movimentos.
3. **Mesmas palavras:** em “Aprendidas do Razão”, rascunho passa a “A aprovar” com o botão “Aprovar”; regra descartada
   mostra “Reativar”. “Ativa”/“Desativar” não mudam.
4. **“Sem linha ainda”** ganha uma frase: são históricos que a contadora lança em contas diferentes conforme o caso, por
   isso não viram regra; cada movimento é decidido no passo 3 do mês, em “Abrir movimento”.
5. Não muda: o que vai ao arquivo do Domínio, as regras de criação de sugestões, a contagem da D-480, “Fica para a
   contadora”, os nomes dos grupos do passo 3 e as permissões (só quem pode alterar a conciliação vê os botões).

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-490 — PC-33: movimento já lançado no Razão sai de “Para você decidir” (10/12/2026)

Origem: responsável, 10/12/2026, vendo em produção (v207) PIX de outubro da SURIA com o selo “Já lançado no Razão” e o
botão “Aprovar regra”: “se já estão lançadas no Razão, por que o sistema ainda assim pede aprovação?” e “se o lançamento
já está no Razão, não precisa ser validado pela cliente de novo”. Executor Claude Code. Muda a D-489 item 1 (selo “Já
lançado no Razão” na linha) e complementa a D-480 (contagem do passo 3 na hora de mostrar).

1. No passo 3, movimento do extrato de “Para você decidir” que já está no Razão sai da lista e vai para um grupo novo,
   **“Já no Razão”**, contado entre os explicados (situação do passo, filtros e lista de movimentos), sem gravar nada.
2. “Já está no Razão”: par confirmado com um registro do Razão, ou registro livre do Razão da mesma direção e valor a
   até os dias da trava contra lançamento em dobro (D-397/D-454). Cada registro livre explica **um** movimento só: dois
   PIX iguais no mesmo dia com um lançamento no Razão deixam um para decidir.
3. A ordem: conflito com os arquivos (D-483), depois Razão, depois regras ativas (D-480). Linha em conflito que já está
   no Razão também sai: a contadora já decidiu ao lançar.
4. Nada de “Aprovar regra” para esses movimentos: a regra para os próximos meses fica no DE-PARA da conta (D-489
   item 2). Em “Para você decidir” ficam só os movimentos que não estão nos arquivos nem no Razão.
5. Não muda: “O que falta no Domínio”, o arquivo do Domínio, as regras, a ficha do movimento.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-491 — PC-33: conta Sicredi da SURIA com a identificação do OFX do banco (10/12/2026)

Origem: responsável, 10/12/2026, “Sim, ajustar”, depois de a cliente importar um OFX do Sicredi da SURIA e receber “A
conta informada pelo OFX não corresponde à conta financeira selecionada”, sem outra conta Sicredi para escolher.
Executor Claude Code. Corrige o dado criado pela D-473 (conta cadastrada pelo PDF de outubro em 09/12).

1. **Causa:** a conta 8 (`BANCO SICREDI`) nasceu do PDF com a identificação `748:0101:43407-3`; o OFX do banco traz
   `748:1010000000434073` (a mesma identificação que a SURIA teve até a D-472, conforme os backups locais). A
   conferência da conta do OFX (`validate_ofx_account`) compara o texto exato e recusa.
2. **Ajuste só de dado, em produção, numa transação:** a identificação passa para `748:1010000000434073` na conta e
   em todos os registros da SURIA que guardam a antiga: 316 lançamentos do Razão (`AccountingEntry`), 149
   identidades dos movimentos de novembro vindos do Domínio (`OfxTransactionIdentity`) e a própria conta. O vínculo
   revisado da conta com o Razão (`ReconciliationLedgerMapping`) guarda a identificação num hash; ele é recalculado
   com as funções do próprio sistema (`_identity`, `_stored_revision`), sem trocar quem revisou nem quando. Ensaio em
   transação desfeita antes de cada passo. Nenhum outro dado nem outra empresa.
3. **Efeito:** o OFX do Sicredi da SURIA passa a ser aceito na conta 8 para meses **antes de novembro/2026**; de
   novembro em diante continua recusado, porque vem do extrato do Domínio (D-484), e a mensagem passa a ser a dessa
   trava. O próximo extrato do Domínio é montado com a identificação nova (`ofx_identity`).
4. Não resolve o caso geral (conta criada por PDF com formato diferente do OFX do mesmo banco); fica para decisão
   posterior, se o responsável pedir.

Sem código, migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-492 — PC-33: francesinha com tarifas e custas é lida, e os débitos ficam fora dos títulos (10/12/2026)

Origem: responsável, 10/12/2026, “Sim, corrigir”, depois de a cliente não conseguir ler os outros arquivos de novembro
da SURIA no passo 3 (a francesinha `relatorioFrancesinha (11).pdf`, enviada pela CONTAD no WhatsApp). Executor Claude
Code. Corrige o leitor da francesinha da D-409.

1. **Causa:** o leitor fazia em toda linha a conta “nominal − abatimento − desconto + juros + multa = valor do
   movimento”, que só vale para crédito (liquidação). A francesinha de novembro tem 86 créditos e 25 débitos (19
   tarifas de entrada/liquidação, 3 custas e 3 tarifas de protesto), e o arquivo inteiro era recusado com “valores do
   título 26/204051-9 não fecham”. A de outubro não tinha débito; a de agosto (27 tarifas) também seria recusada.
2. **Títulos são só os créditos:** as linhas “Crédito” continuam com a mesma conferência linha a linha e com os totais
   de créditos, juros, multa, desconto e abatimento do cabeçalho. Só elas entram na decomposição da cobrança, nas
   baixas e no passo 3, como hoje.
3. **Débitos à parte:** as linhas “Débito” (tarifas e custas que o banco cobra sobre o título) não são conferidas pela
   conta do título e ficam guardadas separadas; a quantidade e a soma delas precisam bater com o “Total de Débitos” do
   cabeçalho. Francesinha com débito e sem esse total é recusada. A “Quantidade de Títulos” do cabeçalho é a soma
   de créditos e débitos (conferido nas francesinhas reais de agosto, outubro e novembro).
4. **Período:** a regra de cada linha não muda (data do movimento ou do lançamento em conta dentro do período), agora
   aplicada também aos débitos.
5. **Não muda:** o que os débitos significam na contabilidade. Eles continuam como movimentos do extrato (tarifa,
   custas), conferidos pelo Razão e pelas regras DE-PARA; nada novo vai ao arquivo do Domínio por esta decisão.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-493 — PC-33: a ordem do mês passa a ser extratos → documentos → arquivo completo → conferência (10/12/2026)

Origem: reunião de 10/12/2026 com a CONTAD (Grazi), fechando novembro da SURIA; responsável aprovou o plano
“Fases 1 a 4 agora” na mesma data. Executor Claude Code. Revisa a D-437, a D-471 e a D-490.

1. **Pedido da contadora:** “em tese eu não tenho ele no Domínio; quero que o sistema prepare o arquivo que vai
   importar”. O Razão é a conferência depois da importação, não o ponto de partida. Mesmo com tudo já lançado, ela
   quer o arquivo completo para decidir se importa.
2. **Nova ordem do mês:** (1) importar todos os extratos da empresa no mês, de uma vez; (2) anexar todos os documentos
   (francesinha, planilha, scans, fatura, posição de títulos); (3) o sistema cruza todos os extratos com todos os
   documentos e monta o arquivo com **todos** os movimentos das contas do mês; o que não tem evidência vai para
   “Para você decidir”; (4) depois da importação no Domínio, “Buscar Razão” confere extrato × Razão.
3. **O Razão deixa de filtrar a geração:** movimento que já existe no Razão continua no arquivo, marcado “já no
   Domínio”; a contadora pode deixar esses de fora antes de baixar. Revê a D-471 (que só punha “o que falta”) e a
   D-490 (que tirava da lista o já lançado).
4. **Sem “nada a importar” falso:** o passo mostra a cobertura (“X de Y movimentos com contrapartida”) e lista os que
   faltam; não declara o mês fechado enquanto houver movimento sem contrapartida.
5. **Fase 5 fica pendente** (posição de títulos gerada pelo sistema e conciliação de clientes e fornecedores), em
   `docs/planejamento/duvidas-abertas.md`.

Sem custo, IA nova, mensagem externa nem escrita no Domínio.

**Execução em 10/12/2026 (parcial):** o arquivo do mês sai sem o Razão (`plan_posting(require_ledger=False)` no passo
3, aviso “Arquivo montado sem o Razão do mês”); o passo mostra a cobertura “X de Y itens com contrapartida” e o mês
fica no estado “N itens ficam para a contadora” em vez de “nada a enviar”; o passo 1 lista todos os extratos da
empresa no mês (`month_statements.py`); um envio aceita vários OFX e cada um vai para a conta cadastrada que ele
identifica. **Não entregue:** item 3 (manter no arquivo, marcado “já no Domínio”, o que o Razão já tem — continua de
fora quando o Razão existe, pela trava contra lançamento em dobro da D-416/D-397) e o cruzamento numa única rodada com
os extratos de todas as contas (o passo 3 continua por extrato; as outras contas entram pelas abas da planilha, D-467).

**Execução em 10/12/2026 (complemento, pedido do responsável “faz os itens que ficaram pendentes”):**
- **Item 3:** o passo 3 mostra “Já no Domínio (N)” com os lançamentos que o Razão já tem (data, histórico, débito,
  crédito). A caixa “Levar também os N já no Domínio” vem marcada, como diz o item 3; desmarcada, ficam de fora. Só
  não entra o que a própria CICA já lançou. A trava da exportação (D-397) só retira lançamentos automáticos do uso
  direto, então não tira esses.
- **Cruzamento:** o passo 3 de um extrato cruza na mesma rodada os extratos importados das outras contas da empresa no
  mês (títulos, documentos e transferências). A aba da planilha de cada conta explica o extrato dela, em vez de virar
  conta sem extrato. Para nada ir ao arquivo duas vezes, o movimento de outra conta com extrato entra pelo passo 3 do
  extrato daquela conta. Esta página mostra quantos são e com quais extratos cruzou. As contas sem extrato importado
  continuam entrando pelas abas (D-467).

## D-494 — PC-33: o extrato enviado pela cliente sempre é aceito e prevalece sobre o extrato do Domínio (10/12/2026)

Origem: responsável, 10/12/2026, “Arquivo do banco manda”, depois de a contadora não conseguir importar o OFX de
novembro da SURIA e de ver o mês marcado como “extrato do Domínio”. Executor Claude Code. Revê a D-450 e a D-484.

1. **Fim da recusa:** `refuse_bank_ofx_after_dominio_start` deixa de recusar OFX/PDF do banco a partir da
   competência inicial do ciclo do Domínio.
2. **O arquivo do banco prevalece:** ao importar um extrato do banco numa conta do ciclo, os movimentos vindos do
   extrato do Domínio no período do arquivo ficam ignorados (`IGNORED`, com o motivo “substituído pelo extrato do
   banco”), sem apagar; os que já têm lançamento aprovado ou exportado não são tocados e impedem a importação, com
   mensagem.
3. **O ciclo não duplica:** o ciclo da D-448 não importa movimentos do extrato do Domínio num mês em que a conta já
   tem extrato do banco; o Razão continua vindo pelo ciclo, para a conferência.
4. Empresas sem arquivo do banco continuam com o extrato do Domínio como hoje.
5. **SURIA:** novembro passa a vir dos arquivos da cliente; os 149 movimentos de novembro vindos do Domínio ficam
   ignorados pela regra do item 2 ao importar o OFX do Sicredi.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-495 — PC-33: a aba CAIXA da planilha da cliente é o extrato da conta Caixa (10/12/2026)

Origem: responsável, 10/12/2026, “Sim, como conta Caixa”. Executor Claude Code.

1. A aba de caixa em espécie da planilha da cliente (na SURIA, `CAIXA`: saldo anterior, entradas, saídas) entra como
   extrato da conta Caixa da empresa, com a conferência do saldo linha a linha que a planilha traz.
2. Os saques do banco casam com as entradas do Caixa como transferência entre contas próprias (D-415); os pagamentos
   em dinheiro entram no arquivo com as mesmas evidências e regras dos bancos.
3. As abas de banco (SICREDI, CEF) seguem como documento auxiliar do extrato da conta correspondente, não como extrato.

Sem custo, IA nova, mensagem externa nem escrita no Domínio.

**Execução em 10/12/2026 (parcial):** planilha XLSX enviada como extrato de uma conta cujo nome é “Caixa” (nunca a
Caixa Econômica) lê a aba `CAIXA` no formato DATA/HISTÓRICO/ENTRADA/SAÍDA (`planilha-caixa-aba-v1`); as abas de banco
não viram extrato. No arquivo real de novembro da SURIA: 14 lançamentos. **Não entregue:** conferência do saldo
linha a linha e o casamento automático saque do banco × entrada do Caixa entre dois extratos importados (item 2).

**Execução em 10/12/2026 (complemento):** a linha da aba CAIXA cujo saldo difere do saldo anterior mais entradas menos
saídas vira alerta do processamento (`balance_mismatch`); os movimentos entram assim mesmo. O saque do banco casa com a
entrada do Caixa pelo cruzamento da D-493: a conta com aba usa o nome da aba (“SICREDI”), que a planilha cita no
histórico (“RECEBIDO SICREDI”). Na SURIA, a conta “Caixa” foi criada ligada à conta contábil 1 (“CAIXA”), sem vínculo
com o Razão (V-568).

## D-496 — PC-33: arquivo do Domínio no leiaute de lote com separador, igual ao modelo da CONTAD (10/12/2026)

Origem: reunião de 10/12/2026; a contadora enviou por e-mail o modelo `Tarifas_EXTRATTA_11.2026.txt` (“modelo arquivo
domínio”, “layout Domínio Sistemas em lote”) e disse que o leiaute gerado era diferente do que ela importa. Executor
Claude Code. Revê a D-380 como padrão.

1. **Novo adaptador `dominio-lote-separador-v1`, padrão na tela de geração** (o seletor “Leiaute” abre nele; chamadas
   internas sem leiaute, como homologação e prévia, continuam no lote 19 para não mudar versões já registradas): `|0000|<CNPJ>|` no início; para cada par
   débito/crédito, `|6000|X||||` e `|6100|dd/mm/aaaa|<débito>|<crédito>|<valor com vírgula>||<histórico>||||`; texto
   ASCII sem acento, sem `|`; fim de linha CRLF. Pares compostos seguem a regra da D-421 (um par X por partida).
2. O leiaute 19 de largura fixa (D-380) continua como opção na geração do arquivo; reexportação mantém os bytes
   originais.
3. Centro de custo (registro 6110) só depois de a contadora enviar o leiaute oficial que ela usa; até lá, não é
   emitido.
4. O uso direto (D-393) aceita as duas versões do adaptador.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-497 — PC-33: extrato da CEF pelo PDF do app e conta cadastrada pelo OFX; responde a Q-63 (10/12/2026)

Origem: reunião de 10/12/2026: o PDF da CEF ficou “Aguardando revisão” sem leitura, o OFX da CEF entrou com data fora
do mês, e a contadora teve de procurar banco e agência no Bloco de Notas para cadastrar a conta. Executor Claude Code.

1. **Q-63 respondida pelos arquivos:** a CEF chega como PDF “Extrato por Período” do app e como OFX.
2. **Leitor `caixa-app-periodo-v1`:** dias por extenso (“18 de Novembro de 2026, Quarta-feira”), lançamentos com valor
   assinado, “Saldo do dia” e “Saldo Anterior”; a cadeia de saldos tem de fechar, senão o arquivo é recusado.
3. **OFX fora do mês:** extrato cujo movimento cai fora da competência escolhida é recusado com a data encontrada, em
   vez de entrar em outro mês.
4. **Cadastro pela leitura do OFX:** banco, agência e conta vêm da `BANKACCTFROM` do próprio arquivo.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

**Execução em 10/12/2026:** o item 3 ficou assim: o OFX cujo movimento cai fora do período que o próprio arquivo declara
(`DTSTART`/`DTEND`, 3 dias de folga) é recusado no envio com as duas datas (`ofx_period_mismatch`); a conta existente
não tem competência escolhida no envio, então não há outra referência segura. Os OFX reais do Sicredi de setembro e
novembro passam. O item 4 já existia pela D-473 e foi mantido; a CEF por PDF não traz agência e conta, então o
cadastro dela segue digitado.

## D-498 — PC-33: o que faltava das fases 1 a 4 do plano de 10/12 (11/12/2026)

Origem: responsável, 11/12/2026, “Sim, faz” para os itens das fases 1 a 4 que dependiam só da execução. Executor Claude
Code. Completa a D-493, a D-495 e a D-497; não muda a D-462 nem a D-434.

1. **Quadro “Extratos importados no mês”:** cada extrato mostra o saldo inicial e final do mês quando o próprio arquivo
   informa (OFX pelo saldo final e pelos movimentos do arquivo, D-389; PDF do Sicredi, da CEF e da aplicação pelo
   saldo de cada linha; aba de caixa pelo saldo anterior) e diz se os movimentos do mês fecham essa diferença.
2. **Ações no quadro:**
   - “Retirar do mês” ignora os movimentos do extrato no mês, com o estado anterior guardado; nada é apagado. É recusado
     se algum já tem lançamento da CICA. Os itens do extrato do Domínio que ele tinha substituído (D-494) voltam.
   - “Voltar ao mês” desfaz. É recusado se outro extrato do banco da mesma conta já cobre aqueles dias. Os itens do
     Domínio desses dias saem de novo.
   - “Substituir” retira e abre o envio na mesma empresa e conta.
   - “Ver” é o link do arquivo.
3. **Conta nova pelo OFX na tela:** ao escolher um OFX no passo 3 do envio, o passo 2 é preenchido com banco, agência e
   conta (`BANKACCTFROM`) e mês (`DTSTART`) lidos no navegador, com o aviso “Não precisa digitar”. O servidor continua
   usando a identificação do próprio arquivo (D-473).
4. **Aplicação como extrato:** o “Extrato de Aplicação” do Sicredi (leitor da D-411, cadeia de saldos conferida)
   enviado como extrato de uma conta vira os movimentos dela:
   - aplicação e rendimento entram positivos; resgate, IRRF e IOF entram negativos;
   - a cadeia que não fecha recusa o arquivo;
   - as transferências com a conta corrente se casam pelo cruzamento da D-493.
5. **Anexos do passo 3 ao recarregar:**
   - a lista de arquivos escolhidos fica guardada **neste navegador** (IndexedDB), por página e competência, por até
     3 dias, e volta ao abrir a página;
   - cada arquivo tem “Tirar”, e a lista tem “Limpar a lista”;
   - os escaneados são lidos de novo no computador.
   O plano dizia “estado no servidor”. Não foi feito assim porque guardar os arquivos no servidor antes da leitura
   contraria a D-462 (os arquivos são lidos e descartados) e a D-434 (o escaneado não sai do computador). Guardar no
   servidor exige nova decisão.
6. **Busca da posição de títulos em segundo plano:** o botão pede ao agente sem recarregar a página, então os anexos
   ficam onde estão. A página consulta a cada 20 s, por até 20 min, e avisa quando a posição chega.

Sem migração, custo, IA nova, mensagem externa nem escrita no Domínio.

## D-499 — PC-33: centro de custo no arquivo do Domínio pelo registro 6110 do leiaute oficial; fecha a D-496 item 3 (11/12/2026)

Origem: o responsável enviou em 11/12/2026 o leiaute oficial de importação do Domínio (Central de Soluções,
solução 672). Executor Claude Code.

1. **O leiaute confirma o que já é gerado:**
   - **6000:** identificador, tipo (X, D, C ou V), código do lançamento padrão, localizador e RTT do FCONT.
   - **6100 (filho do 6000):** identificador, data, conta a débito, conta a crédito, valor, código do histórico,
     descrição do histórico, usuário, filial e SCP.
   Os campos que o arquivo deixa vazios ficam como estão:
   - código do histórico: o histórico vai por extenso;
   - usuário: vazio usa quem importa;
   - filial: a CICA ainda não guarda a filial do lançamento;
   - SCP.
2. **6110 (filho do 6100):** identificador, centro de custo a débito, centro de custo a crédito e valor do rateio, com
   duas casas decimais. O par que tem centro de custo ganha, logo depois do 6100:
   `|6110|<c.c. débito>|<c.c. crédito>|<valor>|`
   O rateio é o valor inteiro do par, com vírgula.
3. **De onde vem o centro de custo:** do lançamento da CICA, que o recebe do movimento (regra ou revisão). Na CICA o
   lançamento põe o mesmo centro de custo nos dois lados. No arquivo:
   - o lado da conta do banco do movimento fica vazio, e só a contrapartida o leva;
   - um código que não é número recusa o arquivo, com mensagem.
   Sem centro de custo, o arquivo sai igual byte a byte ao de antes, e a versão do adaptador continua
   `dominio-lote-separador-v1`.
4. O leiaute 19 (largura fixa, D-380) continua sem centro de custo.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-500 — PC-33: posição de títulos gerada pela CICA mês a mês e conciliação de clientes e fornecedores; fecha a P-493 (11/12/2026)

Origem: responsável, 11/12/2026: "faz a fase 5" (fase 5 do plano de 10/12, deixada como P-493). Escolhas do
responsável nesta data:
- as notas do mês vêm do Domínio, lidas pelo agente;
- a conciliação compara título a título com a posição do Domínio.

Executor Claude Code.

1. **Notas emitidas no mês, lidas pelo agente.** Contrato novo `contracts/notes/` (`dominio-notes-snapshot-v1`,
   tipo `issued_notes`), ao lado dos contratos das D-432 e D-476, que não mudam. Ele traz, de saídas e de
   entradas, cada parcela de nota com data de saída ou de entrada no mês:
   - nota, parcela, vencimento, valor líquido e valor bruto;
   - número, datas, cliente ou fornecedor, documento do cliente ou fornecedor e situação.
   O agente 1.0.16 anuncia essa leitura na mesma fila. O 1.0.15 continua recebendo extrato, posição e baixas, e o
   1.0.14 só extrato e posição. A instalação no SVAPL02 depende de autorização à parte.
2. **Posição gerada pela CICA:** abertura + notas do mês − baixas que a CICA identificou nos extratos e documentos
   do mês = posição final.
   - **Abertura:**
     - é a posição final que a CICA guardou no mês anterior;
     - sem ela, é a posição do Domínio do início do mês, só no primeiro mês;
     - o passo 3 diz qual das duas foi usada.
   - **Notas do mês:** entram como títulos em aberto e podem ser baixados no próprio mês pelo cruzamento de
     sempre. Uma nota já presente na abertura não entra de novo.
   - **Sem a leitura das notas:** o passo 3 avisa que os títulos emitidos no mês não estão na posição. A regra da
     D-439/D-476 para as notas do mês continua valendo.
   - **Gravação:** a cada leitura dos outros arquivos do mês (passo 3), a CICA grava a posição final da empresa no
     mês e substitui a anterior do mesmo mês. A gravação diz de onde veio a abertura. Nada vai para o Domínio por
     esta regra.
3. **Conciliação de clientes e fornecedores no fim do mês.** A posição gerada é comparada título a título com a
   posição do Domínio do fim do mês, pela parte, NF, vencimento e valor da parcela, com o comparador já existente.
   - **O quadro do passo 3 mostra:**
     - totais a receber e a pagar dos dois lados;
     - por cliente e fornecedor, o saldo de cada lado e a diferença;
     - os títulos divergentes: baixado só num lado, saldo diferente, ou título só no Domínio.
   - **Sem a posição do Domínio do fim do mês:** o quadro mostra só a posição gerada e pede a busca.
4. **Fora desta decisão:**
   - baixa automática de título no Domínio;
   - usar a conciliação para mudar o arquivo do mês;
   - títulos de notas sem parcela (à vista), que o Domínio também não põe na posição;
   - filtrar notas canceladas pela situação: o valor fica guardado, mas sem significado confirmado.

Sem custo, IA nova nem mensagem externa.

## D-501 — PC-33: anexos do passo 3 continuam só no navegador; fecha a D-498 item 5 (11/12/2026)

Origem: responsável, 11/12/2026: "pode tu decidir ambas as coisas para mim", sobre os dois itens em aberto:
- guardar no servidor os anexos do passo 3;
- o aviso de versão do agente.

Executor Claude Code, que decidiu assim.

1. **Os anexos do passo 3 não são guardados no servidor.** Continuam como na D-498 item 5: a lista fica no navegador
   de quem anexou (IndexedDB, por 3 dias) e volta ao recarregar a página.
2. **Por quê:**
   - O problema da reunião de 10/12, de tudo sumir ao recarregar, já foi resolvido pela lista guardada no
     navegador.
   - Guardar no servidor desfaria a regra das D-413, D-434 e D-462: arquivos lidos em memória e descartados, e
     escaneados que nunca saem do navegador. Esses arquivos têm dados pessoais (CPF dos sócios, recibos, guias), e
     guardá-los exigiria prazo de retenção, descarte e acesso por perfil, tudo sem pedido da CONTAD.
   - Sobra uma limitação: a lista não passa para outro computador nem para outra pessoa. Isso só muda com um pedido
     novo da CONTAD.
3. **O aviso de versão do agente** passa a ser 1.0.16 (`EDGE_AGENT_LATEST_VERSION`), porque o SVAPL02 já tem essa
   versão (V-571).

Sem código, custo, IA nem mensagem externa.

## D-502 — PC-33: ajustes de tela do passo 3 depois da revisão em produção (12/12/2026)

Origem: responsável, 12/12/2026: "Corrige e publica", sobre os problemas da V-574. Executor Claude Code.

1. **"Já no Domínio" continua como está.** A V-574 apontou o rótulo como enganoso, mas o Razão de novembro do Sicredi já
   tem 150 registros no CICA, e só é marcado o que bate com ele. A V-574 foi corrigida.
2. **OFX com saldo zero:** quando o OFX traz `LEDGERBAL` igual a 0,00, o quadro "Extratos importados no mês" mostra "O
   arquivo não informa o saldo" em vez de "R$ 0,00 → R$ 0,00". O Sicredi exporta assim.
3. **Origem da planilha:** extrato vindo de planilha (`.xlsx`/`.xls`) aparece como "Planilha da cliente", e não como
   "Arquivo do banco".
4. **Tabela de extratos:** nome da conta e período não quebram no meio da palavra.
5. **Botão "Baixar arquivo do Domínio":** fica dentro da caixa em telas médias (até 1024 px), indo para baixo do texto.
6. **Clientes e fornecedores:**
   - ordenados pela maior diferença, também nos resumos já gravados;
   - o passo 3 ganha atalhos para "O que falta no Domínio", "Clientes e fornecedores" e "Para você decidir", porque no
     celular a posição fica muito abaixo.
7. **Valor negativo:** aparece como "-R$ 73.470,45".

Sem mudança de regra contábil, custo, IA ou mensagem externa.

## D-503 — PC-33: apagar a SURIA em produção para importar tudo do zero (13/12/2026)

Origem: responsável, 13/12/2026, “apague as coisas sobre a SURIA no projeto, irei importar tudo do zero”. Informado do
levantamento somente leitura e de que a exclusão é permanente, escolheu “Sim, apaga”, com o critério da D-472.
Executor Claude Code. Repete a D-457 e a D-472 sobre os dados atuais.

1. **Apagar da empresa Domínio 212, escritório CONTAD:** os 15 arquivos (extratos de outubro e novembro do Sicredi,
   CEF, Caixa e aplicação, e os Razões coletados), os 521 movimentos, conferências e decisões, os 458 lançamentos da
   CICA (rascunhos do Razão, aprovados e os do fechamento), a exportação de outubro para o Domínio, as 30 regras
   DE-PARA, os 2 resumos do passo 3, a posição de títulos do mês (D-500), as atividades da conferência, as coletas do
   Domínio e do Razão, os vínculos e mapeamentos e as 4 contas financeiras.
2. **Preservar:** a empresa, o plano de contas, a descoberta (D-373) e a auditoria. Nenhum dado de outra empresa.
3. **Antes:** ensaio numa transação revertida com as travas da D-457; cópia privada dos registros em Downloads.
4. **Depois:** sem contas, a SURIA sai do ciclo do extrato do Domínio (D-484); a cliente importa os arquivos de novo
   pela tela. O que já foi importado no próprio Domínio a partir da exportação de outubro continua lá.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-504 — PC-33: conta do plano cadastrada pelo extrato sem pedir banco e agência (13/12/2026)

Origem: responsável, 13/12/2026, depois da D-503: “como que vou cadastrar as contas... O sistema nao consegue puxar as
informações necessárias? E é tão necessário assim pedir Agência e tal?”. Diante da proposta (chave montada pela
empresa e pela conta do plano quando o arquivo não informa a conta; OFX posterior aceito em vez de recusado),
respondeu “Sim, mude”. Executor Claude Code. Revê a D-473 itens 2, 3 e 5; não muda a D-303 para contas identificadas
pelo arquivo nem a D-397.

1. **Conta do plano do Domínio sem identificação no arquivo** (PDF da CEF, PDF da aplicação, planilha do Caixa, CSV e
   XLSX): a CICA não pede banco nem agência. A conta é cadastrada com a chave `plano:<empresa>:<conta contábil>`
   (na SURIA, por exemplo, `plano:212:3`). OFX e PDF do Sicredi continuam dando a identificação lida do arquivo.
2. **Passo 2:** na conta do plano, os campos “Código do banco” e “Agência e conta” deixam de aparecer; ficam o mês do
   extrato (quando o arquivo não informa) e o lado da entrada no Razão. Na “Conta do extrato (sem Razão)” (D-393) os
   campos continuam, porque não há conta do plano para montar a chave.
3. **OFX depois:** na conta com chave `plano:`, o primeiro OFX enviado é aceito e a identificação dele fica guardada
   na conta, num campo próprio; a chave da conta não muda, então Razão, regras DE-PARA, títulos e vínculo continuam
   iguais. Daí em diante, só OFX com essa mesma identificação entra na conta (D-303). O OFX é recusado se essa
   identificação já for de outra conta do escritório (D-397).
4. **Limite aceito:** sem a conta impressa no arquivo, a CICA não confere se o extrato é daquela conta; vale a conta
   escolhida no passo 2.

Migração só para o campo novo da conta. Sem custo, IA, mensagem externa nem escrita no Domínio.

## D-505 — PC-33: vários extratos num envio; a CICA identifica a conta de cada arquivo e pergunta só o que não sabe (14/12/2026)

Origem: responsável, 14/12/2026: “o ideal seria que eu primeiro anexasse os arquivos, ai o sistema analisa qual conta
usar e caso o sistema não consiga tomar essa decisão, depois eu escolho as contas”. Entre as opções apresentadas
(A: a CICA preenche e a pessoa confirma o lote numa tabela; B: importar direto quando o casamento for único), escolheu
“A, pode implementar”. Executor Claude Code. Revê a D-384 item 3 só neste ponto: a CICA passa a **preencher** a conta,
mas nada é importado nem cadastrado sem a confirmação do lote pela pessoa. Mantém a D-303, a D-397 e a D-504.

1. **Ordem da janela no uso direto:** (1) empresa; (2) todos os extratos do mês, de uma vez; (3) “Conta de cada
   arquivo”: a CICA lê os arquivos e mostra uma tabela com arquivo, o que foi reconhecido, a conta, o mês e o motivo.
2. **O que a CICA reconhece sozinha** (sem IA, pelos leitores que já existem):
   - OFX e PDF do Sicredi: banco e conta lidos do arquivo. Vai para a conta cadastrada com essa identificação; senão,
     para a única conta do plano (grupo de bancos) cujo nome corresponde ao banco; senão, para a única conta `plano:`
     já cadastrada desse banco ainda sem OFX (D-504 item 3).
   - PDF da CEF (leitor da D-497): a única conta da empresa ou do plano com o nome da Caixa Econômica.
   - Extrato de Aplicação do Sicredi (D-498 item 4): a única conta cadastrada ou do plano com “aplicação” ou
     “invest” no nome.
   - Planilha com aba CAIXA (D-495): a conta “Caixa” da empresa ou do plano (nunca a Caixa Econômica; com “CAIXA” e
     “CAIXA - FILIAL”, vale o nome exatamente igual à aba).
   - O mês vem do período do arquivo.
3. **O que fica para a pessoa:** arquivo que não identifica a conta (CSV, XLSX e PDF de outro layout), mais de uma
   conta possível, ou mês que o arquivo não informa. A linha aparece destacada e a importação só sai com a escolha.
   A pessoa pode trocar qualquer conta preenchida.
4. **Contas novas na própria tabela:** as contas de banco do plano (D-385/D-504) e, além delas, as contas de caixa e
   de aplicação do plano do Domínio (ativo, analíticas). Estas são cadastradas com a chave `plano:<empresa>:<conta>`,
   sem vínculo com o Razão, como a conta Caixa e a aplicação criadas na SURIA em 10 e 11/12 (V-568, V-569). Sem isso,
   depois da D-503 a cliente não teria como cadastrar essas contas pela tela.
5. **Um botão “Importar todos”:** o servidor lê os arquivos de novo e confere cada escolha (conta da empresa, opção
   oferecida, mês). Se algum arquivo tiver problema (OFX fora do período, conta de outra empresa, escolha faltando),
   **nada** é importado nem cadastrado e a tabela volta com o motivo na linha.
6. **Fora do uso direto** a janela continua como hoje (uma conta por envio).

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-506 — PC-33: a importação é uma só por empresa e mês, com um arquivo do Domínio (14/12/2026)

Origem: pedido do responsável no chat em 14/12/2026 (“precisa ser tudo uma coisa, a importação precisa ser dividida
por empresa e período”), com a opção “Sim, com arquivo único”. Executor Claude Code. Completa a D-493 item 2 e a
D-505; vale só no uso direto (D-393). Fora dele, nada muda.

1. **Importações por empresa e mês:** a aba Importações mostra uma linha por empresa e mês, com os extratos de
   todas as contas e o que foi lido do Domínio. Os arquivos ficam dentro dela, cada um com a sua conta e as mesmas
   ações de antes. Um extrato que cobre dois meses aparece nos dois. O arquivo ainda sem movimentos (esperando
   leitura ou mapeamento) fica em “Aguardando leitura”, no topo.
2. **Página do mês da empresa:** extratos do mês → documentos do mês → pôr no arquivo → arquivo do Domínio, numa
   página só. A página de cada extrato continua existindo, para conferir e decidir item a item.
3. **Documentos uma vez para o mês:** a pessoa anexa os documentos uma vez e a CICA lê com cada extrato do mês, na
   mesma regra da D-493 (cada movimento entra pelo extrato da sua conta, sem ir duas vezes ao arquivo). A página que
   precisar de IA (D-463 item 8) é lida uma só vez no envio, mesmo com vários extratos.
4. **Pôr no arquivo de uma vez:** um botão põe no arquivo o que falta de todos os extratos do mês, tudo ou nada; a
   caixa “Levar também os já no Domínio” vale para todos (D-493 item 3). Desfazer também é do mês inteiro.
5. **Um arquivo do Domínio por empresa e mês:** o passo 4 gera o arquivo do período do mês com os lançamentos
   aprovados de todas as contas da empresa (o `create_export` já é por empresa e período), com as travas da D-397.
6. Depois de “Importar todos” (D-505), quando o lote é de uma empresa e um mês, a CICA abre a página desse mês.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-507 — PC-33: a página do mês sem a tabela “Cada conta do mês” (14/12/2026)

Origem: pedido do responsável no chat em 14/12/2026 (“pode tirar essa tela, nao parece ser nada importante”), sobre a
tabela do passo 2 da página do mês (D-506 item 2). Executor Claude Code. Vale só no uso direto (D-393).

1. **Sem a tabela:** o passo 2 (“Documentos do mês”) deixa de mostrar a tabela “Cada conta do mês” (conta, resultado
   com os documentos, falta no Domínio, “Abrir o extrato”) e o texto de rodapé dela. Antes da leitura, ela repetia
   “Documentos do mês ainda não lidos” em todas as contas. As contas e os extratos continuam no passo 1, e a página
   de cada extrato continua acessível por ali.
2. **Aviso continua visível:** quando a leitura de uma conta tem aviso, o passo 2 mostra só esse aviso, com o nome
   da conta, para o texto do passo 3 (“resolva no passo 2”) continuar fazendo sentido.
3. Os totais dos passos 2, 3 e 4 (lidos, falta no Domínio, no arquivo) não mudam.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-508 — PC-33: página do mês mostra que a leitura acabou, e os passos 3 e 4 com margem (14/12/2026)

Origem: relato do responsável no chat em 14/12/2026: depois de “Ler os arquivos do mês” aparece “Leitura concluída”,
mas o botão continua, e não dá para saber se acabou; e o passo “Pôr no arquivo do Domínio” está com as margens
desajustadas. Executor Claude Code. Completa a D-506 item 2 e a D-507; vale só no uso direto (D-393).

1. **Leitura dos escaneados no computador:** o aviso que aparece ao escolher os arquivos deixa de dizer “Leitura
   concluída”. Ele diz que os escaneados foram lidos neste computador e que falta enviar, com o nome do botão.
2. **Depois da leitura do mês:** o passo 2 mostra “Leitura concluída com os N extratos” (ou “com X de N”), aponta para
   o passo 3, e o envio dos arquivos fica fechado em “Enviar os arquivos de novo”, como na página de cada extrato.
3. **Margens:** o conteúdo dos passos 3 e 4 e o aviso de leitura do passo 2 (D-507) ganham o mesmo recuo interno das
   outras caixas da página.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-509 — PC-33: “Levar também os já no Domínio” leva inclusive o que já está conciliado com o Razão (14/12/2026)

Origem: erro relatado pelo responsável no chat em 14/12/2026 ao pôr o mês no arquivo (“O movimento já possui
conciliação; não pode gerar nova escrituração”, boleto QUALITYINFO no BANCO SICREDI), e a escolha dele “Levar mesmo
assim”. Executor Claude Code. Resolve o conflito entre a D-493 item 3 (o arquivo leva também o que o Razão já tem,
quando a caixa está marcada) e a trava contra lançamento em dobro da D-397/D-416. Vale só no uso direto (D-393).

1. **Exceção só pela escolha:** o lançamento criado pela caixa “Levar também os já no Domínio” (passo 3 do extrato ou
   “Pôr tudo no arquivo” do mês) fica marcado como “já no Domínio” e passa pela trava mesmo com o movimento conciliado
   com o Razão. As outras verificações (revisão do movimento, partidas, contas, período bloqueado) continuam.
2. **Fora disso, nada muda:** sem a caixa, ou fora do pôr no arquivo do mês, movimento conciliado continua recusado.
   Continua de fora o que a própria CICA já lançou.
3. **Cuidado com dobra:** a mensagem do pôr no arquivo continua dizendo quantos já estão no Domínio, para conferir
   antes de importar.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-510 — PC-33: “Documentos do mês” mostra o nome dos arquivos anexados (15/12/2026)

Origem: pedido do responsável no chat em 15/12/2026 (“nesta parte, dos documentos do mês, também é necessário que
apareça o nome dos arquivos que foram anexados”). Executor Claude Code. Completa a D-508 item 2; vale só no uso direto
(D-393).

1. **Lista no passo 2:** junto de “Leitura concluída”, a página do mês mostra “Arquivos anexados” com o nome de cada
   arquivo e o que ele é (francesinha, caixa do cliente, títulos…). O mesmo arquivo lido com vários extratos aparece
   uma vez só.
2. **Escaneados com nome:** a leitura passa a guardar o nome de cada PDF escaneado e o número de páginas, no lugar de
   só o total de páginas. Os arquivos continuam sem ser guardados (D-462) e o PDF escaneado continua sem sair do
   computador (D-434); fica só o nome, como já acontecia com os outros arquivos.
3. **Leituras antigas:** nos meses lidos antes desta mudança, os escaneados aparecem só com o total de páginas, porque
   o nome não foi guardado. Ao enviar de novo, o nome aparece.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-511 — PC-33: o arquivo do mês leva só o que ainda não existe no Domínio, e dá para descartar um arquivo gerado (15/12/2026)

Origem: o arquivo de novembro/2026 da SURIA saiu com 3 lançamentos, todos já no Domínio. Pergunta do executor no chat
em 15/12/2026 (“só o que falta ou sempre completo?”) e resposta do responsável: “pode ser só o que ainda não existe na
Domínio”. Executor Claude Code. **Revisa a D-493 item 3** (a caixa vinha marcada); vale só no uso direto (D-393).

1. **Só o que falta:** a caixa “Levar também os já no Domínio” passa a vir desmarcada, na página do mês e no passo 3 do
   extrato. Sem marcar, o arquivo leva só o que o Razão não tem.
2. **Marcada, leva todos:** quem marcar recebe também os movimentos conciliados com o Razão que os documentos não
   explicaram, com as contas do próprio lançamento do Razão. Transferência entre duas contas que têm o Razão do mês
   entra uma vez, pela conta que paga. O que está no Razão sem ligação com um lançamento é contado na tela, não levado.
3. **O que ficou fora, à vista:** o passo 3 do mês mostra, por conta, quantos itens ficaram sem contrapartida para a
   contadora decidir. Dois movimentos iguais no mesmo dia, já no Razão, deixam de aparecer como pendentes.
4. **Descartar arquivo:** um arquivo gerado e ainda não importado pode ser descartado. Os lançamentos voltam a
   “aprovado” e dá para “Desfazer o mês” e ler os documentos de novo. Não descarta arquivo com importação confirmada,
   com conferência registrada ou com cópia. A tela pede confirmação de que ele não foi importado no Domínio. O arquivo
   e o registro continuam guardados para auditoria, sem download.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

## D-512 — PC-33: o arquivo do Domínio sai sozinho depois da leitura, e o Razão vai para o fim do mês (15/12/2026)

Origem: pedido do responsável no chat em 15/12/2026, sobre a página do extrato: “ficou confusa essa tela agora”, “a
conferência do razão não precisa estar já de início no processo, pensando que a cliente quer o arquivo inteiro” e “o
sistema só precisa gerar direto o arquivo, analisando se o lançamento já está na Domínio, e se não está já coloca
direto, sem pedir para a cliente mandar para o arquivo”. Executor Claude Code. Revisa a D-471 (botão “Pôr no
arquivo”), a D-506 itens 2 e 4 e a D-465 (ordem dos passos na página do extrato). Vale só no uso direto (D-393).

1. **Sem “Pôr no arquivo”:** depois de “Ler os arquivos do mês” (na página do mês ou na do extrato), a CICA confere
   cada lançamento com o que o Domínio já tem, põe no arquivo o que falta de todas as contas lidas e gera o arquivo do
   mês. A pessoa só baixa.
2. **Só o que não está no Domínio** (mantém a D-511): o que já está no Razão fica de fora, conferido de novo na hora
   de gerar. O que não tem contrapartida certa continua fora do arquivo e aparece na própria página do mês, com o
   motivo; a CICA não inventa conta.
3. **O Razão é usado por trás:** se o pedido do Razão de uma conta do mês ainda não voltou do agente, a CICA espera e
   gera quando ele chegar, sem novo clique. A página oferece “Gerar sem esperar”. Conta sem Razão para consultar não
   trava o arquivo (D-493 item 1), e a página diz quais contas não foram conferidas.
4. **Um arquivo por mês enquanto ninguém baixou:** se algo muda depois (regra aprovada, documento novo, Razão novo) e o
   arquivo ainda não foi baixado, a CICA troca o arquivo por um completo. Depois de baixado ele pode já ter sido
   importado: a CICA não troca; gera outro só com o que surgiu depois. Para refazer um arquivo baixado e não
   importado, a pessoa usa “Descartar” (D-511 item 4).
5. **Ordem na página do extrato e do mês:** extratos → documentos → arquivo do Domínio → conferência com o Razão. A
   conferência é o último passo, recolhida, para depois da importação. As regras DE-PARA da conta também ficam
   recolhidas.
6. **Opções à parte:** leiaute 19 e “levar também o que já está no Domínio” (D-509) ficam em “Outras opções”,
   recolhidas.
7. **Meses lidos antes desta mudança:** nada é gerado sozinho; a página mostra um botão só, “Gerar o arquivo do mês”.
8. **Na tela:** o que os documentos explicaram fica recolhido no passo 2; o passo 3 só fica feito depois que alguém
   baixa o arquivo, e o arquivo já baixado aparece como “Já baixado”. Depois de “Descartar”, a CICA não gera sozinha:
   espera a pessoa clicar ou enviar os documentos de novo.

Sem custo novo, sem mensagem externa e sem escrita no Domínio.

**Complemento da D-512 (15/12/2026):** o responsável informou que o arquivo de 3 lançamentos da SURIA não foi importado. Ao
conferir o descarte, apareceu um defeito: os lançamentos “já no Domínio” levados por escolha voltavam no arquivo
seguinte sem ninguém pedir. A escolha vale só para o arquivo em que foi feita: ao descartar, ou ao gerar de novo com a
caixa desmarcada, esses lançamentos saem. Enquanto o arquivo não é baixado e a CICA só o atualiza, a escolha continua.

## D-513 — PC-33: o que já está no Domínio em qualquer conta sai de “Para você decidir”, e Caixa e Aplicação passam a ter o Razão (15/12/2026)

Origem: responsável, 15/12/2026, na tela da SURIA: “existem 201 lançamentos para serem decididos? e por que eles não
vão direto”. A leitura da produção mostrou 146 movimentos do Sicredi e 3 da Caixa Econômica já lançados no Domínio, 39
da Aplicação e 13 do Caixa sem Razão para conferir. Diante das duas correções propostas (tirar da lista o que já está
no Domínio em qualquer conta, inclusive aplicações, resgates e transferências; ligar a Aplicação e o Caixa ao Razão),
respondeu “Pode corrigir”. Executor Claude Code. Estende a D-490 a todas as contas e revê a D-505 item 4 (“sem vínculo
com o Razão”).

1. **Lista conferida conta por conta:** cada linha de “Para você decidir” é conferida com o Razão da conta dela, não só
   com o da conta do extrato aberto. O mesmo vale para a regra DE-PARA que a cobre e para o link da ficha.
2. **Outra ponta do lançamento:** enquanto o Razão do mês de uma conta não chegou, a CICA usa os lançamentos do Razão das
   outras contas da empresa que têm essa conta na contrapartida (aplicação, resgate, saque, transferência). Valem as
   travas que já existem: mesma direção e valor até 5 dias, ou soma exata do dia. Quando o Razão da própria conta chega,
   só ele vale, para um lançamento não contar duas vezes. Isso também impede lançar de novo o que veio pela outra conta.
3. **Caixa e Aplicação com Razão:** as contas com chave `plano:` passam a ser ligadas ao Razão no cadastro pelo extrato.
   As que já existem sem vínculo são ligadas na busca automática (a cada 2 horas), em nome de quem enviou o extrato
   ou, na falta, de quem revisou outro vínculo da empresa, sempre com o acesso dessa pessoa conferido. Os meses novos do
   extrato também são confirmados ali. Se a conta contábil não for única no plano da empresa, ou o vínculo falhar, a
   importação continua e a conta fica como está.
4. **Transferência sai por um lado só:** movimento de Caixa ou Aplicação cuja contrapartida é outra conta de banco da
   empresa não gera lançamento pela regra; quem lança é o extrato do banco.
5. **Aprendizado:** com o Razão, essas contas seguem a D-391/D-393 (regra aprendida com o que o escritório já lançou e
   lançamento direto do que tiver regra). O que não tem regra nem Razão continua para decidir; a CICA não inventa conta.

Sem migração, sem mensagem externa e sem escrita no Domínio. O complemento de DE-PARA por IA (D-487) não muda: já vale
para contas com conta contábil, com o limite de gasto existente.

## D-514 — PC-33: “Para você decidir” recolhido e agrupado, com a tela do passo 2 menor (15/12/2026)

Origem: responsável, 15/12/2026, com a lista de 30 movimentos da SURIA na tela: “não é necessário que apareça todos esses
lanctos na tela, a tela precisa ser mais simples e menor”. Executor Claude Code. Muda só a apresentação da D-489 e da
D-490; o que entra na lista, as regras e o arquivo do Domínio não mudam. Vale só no uso direto (D-393).

1. **Recolhido:** “Para você decidir (N)” vem fechado, numa linha, com quantos já estão no Razão, quantos as regras
   resolveram e quantas regras esperam aprovação. Abre com um clique ou pelo link do passo 3.
2. **Agrupado:** movimentos da mesma conta, com o mesmo histórico, sentido, motivo e regra, viram uma linha só, com a
   quantidade, o período e o total. A lista de cada grupo abre dentro dele, com o link de cada movimento. A regra em
   rascunho é aprovada uma vez por grupo. O que tem regra para aprovar vem primeiro.
3. **Motivo só quando diz algo:** “sem caixa do cliente e sem título de valor exato” e “sem linha correspondente no
   caixa do cliente” deixam de se repetir em cada linha; uma frase no topo vale para todos. Os outros motivos (duas
   contas em conflito, por exemplo) continuam no grupo.
4. **Posição de títulos:** o aviso fica numa frase, com o mesmo botão.
5. **“Ficaram de fora”:** as listas do passo 3, na página do extrato e na do mês, também vêm recolhidas, com a quantidade.

Sem migração, custo, IA, mensagem externa nem escrita no Domínio.

## D-515 — PC-33: reconhece no Razão o pagamento pela nota e o rendimento lançado uma vez no mês, e avisa quando a IA para (15/12/2026)

Origem: responsável, 15/12/2026: “do que se trata esses lanctos a decidir ainda da SURIA, e por que eles ainda existe e a IA
não pode sugerir?”. A leitura da produção mostrou que os 21 movimentos que sobraram já têm lançamento no Domínio em outro
formato: um pagamento de nota lançado 8 dias depois do extrato, e os 20 rendimentos e IRRF da Aplicação num lançamento só,
em 30/11, com valor líquido menor (R$ 65,77 no Domínio e R$ 118,10 no extrato). A IA está sem responder desde 14/12 porque
a chave é recusada. Diante das três correções propostas, respondeu “Pode fazer”. Executor Claude Code. Completa a D-397,
a D-490 e a D-513; vale só no uso direto (D-393).

1. **Pela nota:** movimento e registro livre do Razão da mesma conta, com o mesmo sentido, o mesmo valor e o mesmo número de
   nota no histórico, contam como o mesmo lançamento com até 15 dias de diferença (sem a nota, continuam 5). Se houver outro
   movimento em aberto com a mesma nota e o mesmo valor nesse intervalo (parcelas iguais), a CICA não decide e a linha
   continua para a pessoa.
2. **Rendimento do mês:** na conta de aplicação, os rendimentos, o IRRF e o IOF do extrato que não têm lançamento próprio são
   somados e comparados com os lançamentos de rendimento do Razão do mesmo mês. Se o líquido for igual, saem de “Para você
   decidir”. Se for diferente, viram uma linha só, com os dois valores e a diferença; a CICA não diz a causa nem lança a
   diferença.
3. **Sem lançar em dobro:** nos dois casos a CICA não lança o movimento por regra nem o põe no arquivo, mesmo com a
   diferença em aberto, e a linha do rendimento não oferece “Aprovar regra”.
4. **IA parada:** quando a última chamada foi recusada (chave vencida ou inválida, por exemplo), o passo dos documentos e a
   página “DE-PARA da conta” dizem desde quando e por quê. O aviso sai sozinho na primeira resposta boa. Falha passageira
   (rede, excesso de chamadas) não gera aviso.

Sem migração, custo novo, mensagem externa nem escrita no Domínio. A chave nova é criada e instalada pelo responsável.

## D-516 — PC-33: “Ficaram de fora” deixa ajustar e resolver cada lançamento na própria tabela (15/12/2026)

Origem: responsável, 15/12/2026: “não dá pra ajustar os lançamentos por aquela tela por quê? só aparece uma lista com avisos,
mas na tabela precisa ter a possibilidade de ajustar ali mesmo”. Executor Claude Code. Completa a D-471, a D-512 e a D-515;
vale só no uso direto (D-393).

1. **Na tabela:** cada linha mostra débito e crédito. A conta que a CICA já sabe vem preenchida (na baixa, a conta de
   passagem e a do fornecedor ou cliente; no movimento do extrato, a do próprio banco, que não muda). A pessoa escolhe ou
   corrige a outra pelo código ou pelo nome do plano. Data, histórico e valor são os do documento e não mudam.
2. **“Lançar”:** cria o lançamento aprovado do mês, que entra no próximo arquivo do Domínio. **“Não lançar”:** tira da lista o
   que já está no Domínio ou não precisa de lançamento. “Lançar os preenchidos” faz de uma vez as linhas com as duas contas.
   Os resolvidos ficam num quadro próprio, com quem decidiu, e podem ser desfeitos.
3. **A CICA não sabe se a baixa já existe** quando falta a posição de títulos: ela avisa e pede confirmação, mas quem decide
   é a pessoa. Movimento do extrato que o Razão já tem, ou que já foi lançado, continua barrado.
4. **Rendimento do mês (D-515 item 2):** aparece em uma linha também aqui. A pessoa pode lançar só a diferença; a CICA
   sugere a conta de receita usada no lançamento do Razão e não lança nada sozinha.
5. **Sem dobrar:** a leitura de cada extrato traz as mesmas baixas; cada uma aparece só na conta que pagou ou recebeu, e some
   das outras depois de resolvida. O que a pessoa resolveu sai de “Para você decidir” e continua resolvido quando os documentos são lidos de
   novo. Se a leitura nova trouxer o mesmo lançamento, vale a decisão da pessoa; se mostrar que ele já está no Domínio, o
   lançamento ainda sem arquivo é retirado. Desfazer descarta o arquivo que ninguém baixou; o já baixado não muda.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-517 — PC-33: a regra do DE-PARA reconhece histórico com sublinhado (15/12/2026)

Origem: com a IA de volta, a conta Sicredi da SURIA continuou com 9 históricos “sem linha”, embora as linhas existissem. O
Sicredi escreve `PIX_DEB`; a CICA monta a regra com as palavras separadas (“PIX”, “DEB”), mas, ao comparar, o sublinhado
contava como letra e a regra não reconhecia o próprio movimento, nem depois de aprovada. Responsável, 15/12/2026: “Corrige e
publica”. Executor Claude Code. Corrige a D-391, a D-464, a D-481 e a D-487.

1. Na comparação do histórico por expressão regular, o sublinhado vale como espaço. Uma regra que traz o próprio sublinhado
   na expressão continua comparada com o texto original.
2. A correção fica na comparação, e não em cada regra: as linhas já criadas passam a funcionar sem serem reescritas, e
   continuam esperando a aprovação da contadora.
3. O histórico guardado e mostrado não muda.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-518 — PC-33: “Ficaram de fora” diz do que se trata (15/12/2026)

Origem: responsável, 15/12/2026, sobre a linha “Diferença de rendimentos” da SURIA: “está meio nebulosa ainda, o título ‘De
fora desta conta’ está ruim, não dá para entender do que se trata”. Executor Claude Code. Altera só textos e apresentação da
D-515 e da D-516; as regras não mudam.

1. **Título:** “Falta decidir: não entraram no arquivo do Domínio (N)”, com uma frase que diz por que as linhas estão ali e o
   que fazem “Lançar” e “Não lançar”. O mesmo termo vale na página do mês e nos avisos.
2. **Rendimento da aplicação:** a linha diz que o rendimento do mês no extrato não é igual ao do Domínio e mostra a conta:
   rendimentos e impostos do extrato, o que o Domínio já tem (quantidade e data) e a diferença, dizendo de que lado ela está.
3. **Limite explicado:** a CICA continua sem dizer a causa. A linha avisa que “Lançar” inclui só a diferença líquida, já sem
   os impostos, e que “Não lançar” deixa o Domínio como está.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-519 — PC-33: sem as legendas explicativas do que não entrou no arquivo (15/12/2026)

Origem: responsável, 15/12/2026: “tira essas lagendas inuteis do projeto da CONTAD”, com os três textos. Executor Claude Code.
Revê os itens 1 e 3 da D-518 (a frase de abertura e o aviso da linha do rendimento) e o aviso de cruzamento da D-493. Altera só textos.

1. Sai a frase de abertura da tabela (“A CICA não tem certeza desta linha…”).
2. Sai o aviso da linha do rendimento (“A CICA não sabe o motivo…”). O título da linha e a conta (extrato, Domínio e
   diferença) continuam.
3. Sai o aviso “Cruzado com os extratos de…” do passo 3. O cruzamento com as outras contas não muda.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-520 — PC-33: DE-PARA completo da empresa na competência (15/12/2026)

Origem: responsável, 15/12/2026, depois de ver que o DE-PARA da SURIA em novembro tinha 10 contas e o Razão 16: “O sistema
precisa fazer um DExPARA completo daquela empresa para aquela competencia”. Executor Claude Code. Amplia a D-487, que é por
conta bancária e por regra; não muda o que lança sozinho.

1. **Página “DE-PARA do mês”:** uma por empresa e competência, aberta pela página do mês e pelo resultado do extrato. Traz
   todas as contas com extrato ou Razão no mês e **todos** os movimentos, agrupados por histórico, sentido e contas.
2. **De onde vem a conta, nesta ordem:** o lançamento do Razão; o lançamento aprovado na CICA; a regra ativa; a conta
   indicada pelos documentos do mês; a linha a aprovar. Sem nenhuma, a linha aparece como “Sem conta”. O Razão vem primeiro
   porque é o que a contadora decidiu.
3. **Lançamento dividido:** a linha mostra todas as contas, com o valor de cada uma. O mesmo histórico lançado em contas
   diferentes vira uma linha para cada destino. Regra por histórico não consegue dizer isso; a página, sim.
4. **Razão sem movimento no extrato:** entra como “Só no Razão”, para a competência ficar inteira. Se as contas e o total do
   mês são iguais aos do extrato (resgate lançado em outra quantidade, por exemplo), fica uma linha só, “No Razão”.
5. **Linha da IA contradita por lançamento dividido:** passa a ser retirada, como já era no lançamento de uma conta só
   (D-487 item 4); não é criada de novo nem perguntada à IA, e não pode ser aprovada antes da retirada. Regra que a
   contadora aprovou não é tocada.
6. **Limite:** lançamentos do Domínio que não passam por banco, caixa ou aplicação (provisões, notas) não entram.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-521 — PC-33: um DE-PARA só na página do extrato, o do mês (15/12/2026)

Origem: responsável, 15/12/2026, com a imagem do painel “Regras DE-PARA desta conta (4)” da aplicação da SURIA: “isso aqui eu
nao entendo o por que existe”; e “Sim, trocar” para a proposta. Executor Claude Code. Revê o painel da D-406 e da D-485.

1. **Sai o painel** “Regras DE-PARA desta conta” da página do extrato. No topo da página fica o botão **“DE-PARA do mês”**,
   que abre a tabela da empresa (D-520).
2. As regras continuam iguais. Aprovar ou desativar uma regra continua em “Regras da conta”, aberta pelo DE-PARA do mês; a
   sugestão dos documentos continua no passo 2 e aparece no DE-PARA do mês quando vale para um movimento.
3. **Ordem:** no DE-PARA do mês, a conta com mais movimentos vem primeiro.
4. Mês sem movimento abre a página vazia, com o aviso, no lugar do erro de página não encontrada.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-522 — PC-33: “Para você decidir” com os lançamentos montados e ajustáveis, inclusive os rendimentos (16/12/2026)

Origem: responsável, 16/12/2026, com os 20 rendimentos da SURIA na tela: “verifique se a IA não consegue sugerir uma conta direto
para isso” e “ficou escondido, a cliente não consegue ajustá-los diretamente pela mesma tela […] eles já devem estar montados,
com as contas sugeridas e a cliente ajustar pela mesma tela”. Executor Claude Code. Revê a D-514 (itens 1 e 2), a D-515 (item 2,
só a apresentação), a D-516 (item 4) e o lugar da lista na página do extrato; vale só no uso direto (D-393).

1. **Uma lista só, aberta:** na página do extrato, “Para você decidir” passa a ser a tabela da D-516 (data, histórico, débito,
   crédito, valor, “Lançar” e “Não lançar”), no passo 2 e já aberta. O passo 3 só aponta para ela. Na página do mês a tabela
   continua no passo 3, também aberta. O grupo por histórico fica só para o que a tabela não alcança: movimento de outra conta
   e conflito entre documento e regra.
2. **Conta já sugerida,** nesta ordem: o lançamento do Razão do mês (rendimentos); a regra ativa; a conta indicada pelos
   documentos; a linha em rascunho da IA ou do aprendizado do Razão. Conta que não aceita lançamento e linha que o Razão
   contradiz não são sugeridas. A linha diz de onde veio a sugestão. “Aprovar regra” continua, na primeira linha que a usa.
3. **Rendimentos do mês:** um lançamento por movimento, com a conta de receita, a de IRRF ou a de IOF que o próprio Domínio usou
   no mês, separadas pelo nome da conta. A IA entra quando o Razão não mostra a conta.
4. **Contra lançamento em dobro:** o Domínio já tem parte desse valor. A pessoa escolhe entre lançar só a diferença (D-516),
   lançar os movimentos ou não lançar nada. Lançar movimento pede confirmação e avisa que o lançamento que já está no Domínio
   precisa ser excluído lá antes da importação. As escolhas se excluem: com a diferença lançada, os movimentos saem da lista;
   com um movimento resolvido, a diferença deixa de ser oferecida. A CICA continua sem lançar nada sozinha.
5. **Repetir a conta:** ao trocar a conta de uma linha, dá para levar a mesma conta às outras de mesmo histórico, sem gravar.
6. **Já lançado por regra:** movimento que uma regra aprovada já lançou sai da tabela.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-523 — PC-33: rendimento que o Domínio já tem não é sugerido; só o que falta, com receita e imposto separados (16/12/2026)

Origem: responsável, 16/12/2026, depois de ver os 20 rendimentos da SURIA e saber que parte do valor já estava no Domínio: “o
sistema precisa ver se os lançamentos já estão no Domínio e nem sugerir estes, apenas o que não está; o que normalmente vai
acontecer, pois a cliente vai sempre fazer do zero no sistema”. Executor Claude Code. Substitui os itens 3 e 4 da D-522 e a
diferença líquida da D-516 (item 4); vale só no uso direto (D-393).

1. **Mês feito do zero:** sem rendimento no Razão, cada rendimento e imposto do extrato aparece como um lançamento, com a conta
   sugerida e “Aprovar regra”. Nada muda nesse caminho.
2. **Domínio com parte do rendimento:** os movimentos deixam de ser oferecidos um a um. A CICA compara rendimentos e impostos do
   extrato com as contas do lançamento do Razão e mostra **só o que falta**: um lançamento, com uma linha de rendimento e uma de
   imposto, cada uma com a conta que o Domínio usou (na falta dela, a da regra ou da IA). As contas são ajustáveis; os valores, não.
3. **Um lançamento só:** as duas linhas são lançadas ou dispensadas juntas e entram no arquivo como dois pares.
4. **Limite:** o Domínio guarda um total; a CICA não diz quais dias faltam. Se as contas do Razão não permitem separar receita e
   imposto, aparece só a diferença líquida. Se o Domínio tem mais que o extrato, a linha diz isso e é um acerto.
5. Movimento já resolvido um a um na v237 continua valendo e é descontado do que falta.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-524 — PC-33: “Para você decidir” reúne todas as contas do mês numa lista só (16/12/2026)

Origem: responsável, 16/12/2026, com a página da aplicação da SURIA dizendo “BANCO SICREDI: 3 para decidir · Abrir”: “por que não
está tudo junto, por que isso está separado e os do Sicredi em uma tela separada?”; e “Sim, juntar” para a proposta. Executor
Claude Code. Revê o item 1 da D-522 só no que mostra das outras contas; vale só no uso direto (D-393).

1. **Uma lista só:** na página de qualquer extrato do mês, “Para você decidir” traz os itens de todas as contas da empresa na
   competência, separados pelo nome da conta, com a do extrato aberto primeiro. Sai o link “Abrir” para a outra conta.
2. **Mesmas ações:** cada item tem as contas sugeridas, o ajuste, “Lançar”, “Não lançar” e “Desfazer”, e a pessoa continua na
   página em que estava. Cada conta segue com a própria conferência contra o Razão dela.
3. **Contagem:** o número do título, a situação no topo e o aviso do passo 3 somam o mês inteiro.
4. “Lançar os preenchidos” continua por conta. O arquivo do Domínio já era um só para o mês.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-525 — PC-33: sai “O que os documentos explicaram” da página do extrato, com o conteúdo (16/12/2026)

Origem: responsável, 16/12/2026: “não precisa da aba ‘O que os documentos explicaram’ e o conteúdo dentro dela”. Executor Claude
Code. Revê o item 8 da D-512 e, só na tela, a D-417 (movimentos) e a D-500 (clientes e fornecedores).

1. Saem da página do extrato: os cartões e os totais por tipo, “Clientes e fornecedores no fim do mês”, a lista de movimentos com
   a explicação e os avisos das fontes.
2. **O cálculo não muda:** a leitura dos documentos, as contas sugeridas, “N de M explicados” no passo 2 e a posição de títulos
   que abre o mês seguinte (D-500) continuam iguais e guardados. Só deixam de aparecer ali.
3. A página de simulação continua com a própria lista de movimentos.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-526 — PC-33: a página do extrato mostra os arquivos usados em “Documentos do mês” (16/12/2026)

Origem: responsável, 16/12/2026, com o passo 2 da SURIA colado no chat: “aqui nos documentos do mês, é necessário que apareça quais
arquivos foram utilizados”. Executor Claude Code. Leva a D-510 para a página do extrato e revê a D-475, que tinha tirado os nomes
dali; vale só no uso direto (D-393).

1. **Arquivos anexados:** o passo 2 do extrato mostra, sempre à vista e antes da lista, o nome de cada arquivo lido no mês e o que
   ele é, igual à página do mês. O mesmo arquivo lido com vários extratos aparece uma vez. Data e autor do envio continuam fora.
2. **Leituras antigas:** valem os limites da D-510; escaneado lido antes dela aparece só com o total de páginas.
3. **Contagem do passo:** “N para decidir”, ao lado de “N de M explicados”, passa a ser o mesmo número de “Para você decidir”. Na
   SURIA dizia 20 com 4 na lista, porque contava movimentos que o Domínio já tem em parte (D-523). A mensagem que aparece depois
   do envio deixa de trazer esse número.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-527 — PC-33: DE-PARA do mês em PDF, e o passo 3 sem o aviso “Falta decidir” (16/12/2026)

Origem: responsável, 16/12/2026, com a frase “Falta decidir 4 itens: não entraram no arquivo. Decidir no passo 2”: “não precisa
dessa frase de aviso. e faça com que seja possível salvar em PDF o DExPARA”. Executor Claude Code. Completa a D-520 e revê o
aviso da D-522 (item 1) e da D-524 (item 3); vale só no uso direto (D-393).

1. **Sai o aviso** do passo 3 da página do extrato. A lista continua no passo 2, com o número no título, e a situação do mês no
   topo continua dizendo quantos itens faltam.
2. **Salvar em PDF:** a página “DE-PARA do mês” ganha o botão, que baixa um arquivo com o mesmo conteúdo da tela: empresa,
   competência, totais e, por conta, histórico, sentido, débito, crédito, valor e situação. Quem pode ver a página pode baixar.
3. O PDF é gerado na hora, pela biblioteca que a CICA já usa, e não fica guardado. Mês sem movimento não tem o botão.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-528 — PC-33: a conciliação por empresa é a tela principal, com um botão só por empresa e competência (16/12/2026)

Origem: responsável, 16/12/2026, com a imagem de “Conciliação por empresa” da SURIA: “deveria ser a principal, pois imagino que a
cliente sempre fará a conciliação pensando na empresa e na competência num geral. Então, não deve ter essa separação (Abrir
conciliação, uma em cada arquivo — precisa ser apenas um na empresa para a respectiva competência mesmo)”. Executor Claude Code.
Completa a D-506; vale só no uso direto (D-393). Fora dele, nada muda.

1. **Um botão por empresa:** “Abrir conciliação”, no título da empresa, abre a página do mês (D-506), com todas as contas. Saem os
   botões de cada conta (“Abrir conferência”, “Títulos e baixas”, “Enviar extrato”, “Buscar Razão”), a coluna “Próximo passo”,
   “Ver empresa” e o filtro por conta. A tabela das contas fica, só para consulta, com o nome dos arquivos sem link.
2. **Empresa sem extrato na competência:** no lugar do botão aparece “Importar extrato”, já com a empresa escolhida. Conta com
   problema de cadastro continua com o aviso e o link “Conferir configuração”.
3. **Tela principal:** “Conciliação bancária”, no menu e na página inicial, abre a conciliação por empresa. A tela anterior
   (importações, movimentos e exportações) continua em “Visão geral”.
4. **Ordem:** as empresas com extrato na competência vêm primeiro; depois, por nome.
5. **Voltar:** a página do mês volta à conciliação por empresa, na mesma competência; a página do extrato volta ao mês.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-529 — PC-33: o arquivo com lançamentos que já estão no Domínio avisa para não importar (16/12/2026)

Origem: responsável, 16/12/2026, com o arquivo de 3 lançamentos da SURIA (“por que o arquivo devolvido é tão pequeno?”) e “Sim,
avisar” para a proposta. O arquivo é o de 15/12 (D-511), com 3 de 3 já no Domínio, e a tela o oferecia como pronto. Executor Claude
Code. Completa a D-509 e a D-512; vale só no uso direto (D-393).

1. **Aviso no passo do arquivo:** o arquivo que leva lançamentos já existentes no Domínio mostra quantos são e diz para não
   importar, porque entrariam em dobro; orienta a descartar, se ainda não foi importado. “Baixar arquivo” continua, sem destaque.
2. **Em todo lugar em que o arquivo aparece:** página do mês, página do extrato (título, passo e botão principal deixam de dizer
   “pronto”, “baixe e importe”) e aba Exportações, onde o aviso considera só os levados por escolha (D-509).
3. **Como a CICA sabe:** pela marca “já no Domínio” posta ao gerar e, nos outros lançamentos, pela conferência com o Razão de agora.
4. **Arquivo importado do jeito normal:** baixado e, depois, com os lançamentos conferíveis no Razão, mostra “Já no Domínio · não
   importe de novo”, sem alerta, e o passo continua feito.
5. **Limite:** lançamento sem movimento do extrato ligado (diferença de rendimento, baixa de título) não é conferido. Nada é
   bloqueado nem descartado sozinho.

Sem migração, custo novo, mensagem externa nem escrita no Domínio.

## D-530 — PC-33: a posição de títulos do Domínio é buscada sozinha (16/12/2026)

Origem: responsável, 16/12/2026: “por que isso não é feito automático?” e “Sim, automático” para a proposta. Executor Claude Code.
Vale no uso direto (D-393). Muda a D-448 item 3 (“as posições de títulos não são repetidas”) e, para as posições, a D-444 item 3.

1. **Busca sozinha:** quando entra extrato de um mês já encerrado, a CICA pede ao agente a posição de títulos, as baixas e as notas
   do mês (D-432, D-476, D-500). Extrato de mês em andamento espera o mês terminar. A passagem de cada 2 horas (D-448) pede o que faltar.
2. **Atualização:** no máximo uma vez a cada 20 horas, enquanto o mês estiver na janela da D-448 ou com item em aberto (D-451). Fora
   disso, uma vez por mês, depois que ele termina. Pedido que não deu certo é tentado de novo, com o mesmo intervalo de 20 horas.
3. **Enquanto a nova não chega, vale a última recebida.** Antes, o pedido novo deixava o mês sem posição até o agente responder.
4. **Tela:** sai o botão “Buscar posição de títulos do Domínio”. Fica a situação, com a data e a hora da posição, e “Atualizar” (ou
   “Buscar agora”, se nenhuma chegou).
5. **Documentos lidos antes da posição:** a tela avisa para enviar de novo. A CICA não guarda os arquivos (D-462) e não relê sozinha.
6. **Autoria:** o pedido sai em nome de quem enviou um extrato do mês ou, sem ele, de quem revisou o vínculo da conta, se ainda tiver
   acesso à empresa. Sem ninguém assim, nada é pedido e o botão continua disponível.

Só leitura no Domínio. Sem migração, IA, custo novo ou mensagem externa.

### D-530 — correção no mesmo dia: “Atualizar” não chegava ao servidor (16/12/2026)

Origem: responsável, 16/12/2026, com a mensagem “Não deu para pedir a posição (o servidor não respondeu)”. O pedido ia para um endereço
errado, defeito da tela desde a D-498. Corrigido sem mudar a regra. Quem vê a página sem vínculo com o escritório (acesso de suporte)
não vê “Atualizar”, porque o pedido ao agente exige usuário do escritório; para essa pessoa, vale a busca sozinha.

## D-531 — PC-33: o agente lê a fila das fontes em sequência e o pedido de quem está esperando passa na frente (16/12/2026)

Origem: responsável, 16/12/2026: “por que tá demorando tanto?” e “Sim, preparar” para a proposta. Executor Claude Code. Completa a D-530.
Na primeira busca automática, 41 leituras levaram um minuto cada, quase tudo espera entre ciclos do agente.

1. **Leitura em sequência (agente 1.0.17):** com fila, o agente lê um pedido atrás do outro por até 30 segundos, volta ao ciclo de
   controle (autorização e configuração) e continua, sem o minuto de espera, até a fila acabar. Sempre uma leitura por vez.
2. **Falha interrompe a sequência:** leitura recusada, Domínio indisponível ou erro de comunicação param a sequência e voltam à espera
   de um minuto, para que uma queda não marque a fila inteira como não lida.
3. **Contratos iguais:** as consultas ao Domínio e o protocolo anunciado (1.0.16) não mudam. O servidor atende as duas versões.
4. **Prioridade:** a passagem automática de cada 2 horas marca os pedidos dela como de fundo, e eles saem depois dos demais. Pedido pelo
   “Atualizar”, por extrato que acabou de entrar ou por outra tela vai na frente; se já estava na fila de fundo, é promovido.
5. **Publicação e instalação:** servidor, release do agente e instalação no SVAPL02 dependem de autorização do responsável.

Migração aditiva (um campo com valor padrão no banco). Sem custo, IA ou mensagem externa, e nada é escrito no Domínio.
