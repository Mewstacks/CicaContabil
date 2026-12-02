# MCP do Domínio — guia do dono do escritório

Estado em 01/12/2026: núcleo (Fase 1), Fase 1b, análises da carteira e conector pelo CICA implementados; provados contra o banco real de 21 a 24/11; **um cliente real testado** (Claude Code, 24/11). Em finalização pelo plano da D-441: a verificação de 01/12 achou defeitos graves que ainda não estão corrigidos (MCP-1 a MCP-9, entre eles a chave do escritório que não desliga o conector e membro restrito lendo a carteira inteira). **Não ligar o conector em produção antes da F4 e da prova no Windows (F5).** Pendências também na seção [Pendências e limites da prova](#pendências-e-limites-da-prova). Spec: [specs/dominio-mcp.md](specs/dominio-mcp.md). Plano: [specs/dominio-mcp-plano.md](specs/dominio-mcp-plano.md). Decisões: D-317 a D-333 em [`DECISOES-produto-vendavel.md`](../DECISOES-produto-vendavel.md) (numeração própria) e D-441, D-442 em [`DECISOES.md`](../DECISOES.md). Código: [`dominio-mcp/`](../dominio-mcp/README.md).

Este MCP é **separado** do MCP interno do Hub ([intelligence-mcp.md](intelligence-mcp.md)), que continua sem SQL livre e sem endpoint externo.

## O que é

Um servidor MCP que roda **no computador do escritório**, lê o banco do Domínio (SAP SQL Anywhere 17) pelo DSN ODBC e entrega à IA:

| Camada | Ferramentas | De onde vem a resposta |
|---|---|---|
| L0 conhecimento | `mapa_do_banco`, `buscar_esquema`, `descrever_tabela`, `caminho_entre_tabelas`, `valores_do_campo` | Só do pack local (um SQLite gerado do catálogo do banco). Não consulta dado de negócio. |
| L1 rotinas verificadas | `empresas`, `empresa_perfil`, `movimento_fiscal`, `conferir_numeracao`, `analise_da_carteira` | SQL fixo e revisado, em YAML dentro do pacote. |
| L2 consulta estruturada | `consulta_estruturada` | A IA manda JSON (tabela, colunas, filtros, agrupamento, agregação, junção por chave estrangeira); o programa valida e monta o SQL parametrizado. |
| L3 SQL de leitura (só local, desligado por padrão) | `sql_somente_leitura` | Um `SELECT` em gramática mínima, **traduzido** para L2: vale a mesma política de dados. Só existe no perfil `local` com `raw_sql` ligado (abaixo). |

Também expõe os recursos `dominio://mapa` e `dominio://glossario` e os roteiros `conferir_empresa`, `briefing_da_carteira` e `explorar_assunto`.

### Carteira inteira em uma chamada (`analise_da_carteira`)

É a parte que o Domínio não entrega como tela: o contador baixa e importa à mão um relatório `.bgr` para cada uma destas perguntas ([pesquisa](specs/dominio-mcp-carteira.md)). A ferramenta roda oito análises fixas sobre todas as empresas ativas, ordenadas da mais grave para baixo, com paginação por `deslocamento`:

| Análise | Responde | Pede |
|---|---|---|
| `notas_sem_contabilizacao` | quais empresas têm nota sem lançamento contábil: notas distintas lançadas, lançadas em parte e sem lançamento, e o valor das que não têm | `inicio`, `fim` |
| `faturamento_e_limite` | faturamento do mês, acumulado de 12 meses e do ano, e % do limite (R$ 4,8 milhões; R$ 81 mil no MEI), do sublimite e do limite proporcional no ano de início, para as optantes do Simples | `fim` (qualquer dia do mês), `percentual_minimo` opcional |
| `sem_movimento` | empresas sem nota nenhuma na janela e a data do último movimento | `inicio`, `fim`; `so_com_historico=1` esconde as que nunca movimentaram |
| `variacao_faturamento` | queda ou salto contra a média dos 3 meses anteriores (empresa sem histórico não entra) | `mes`; `variacao_minima`, `base_minima`, `meses_minimos` (1 a 3) |
| `cadastro` | regime vigente, CNAE, módulos e pendências (`sem_regime`, `sem_cnae`, `inativa_com_modulo`) | `so_pendencias=1` opcional |
| `lancamentos_contabeis` | empresas com contabilidade sem lançamento na janela | `inicio`, `fim`; `so_zeradas=1` |
| `notas_canceladas` | taxa de notas canceladas, denegadas ou inutilizadas por empresa e segmento (saídas, entradas, serviços) | `inicio`, `fim`; `percentual_minimo`, `documentos_minimos` |
| `numeracao` | lacunas e duplicidades de numeração por empresa e série | `documento` (`saidas` ou `servicos`), `inicio`, `fim` |

O roteiro `briefing_da_carteira` (aparece no Claude como atalho) roda as seis mais úteis para um mês e resume por gravidade. Como tudo é diagnóstico, a IA recebe a instrução de não concluir desenquadramento nem erro sozinha. Cada análise declara o próprio orçamento de custo (medido na janela mais larga, cerca de 4 vezes o custo, com teto duro de 50 mil, que o cliente nunca escolhe); o timeout de 30 s com cancelamento continua valendo. A unidade é a nota (espécie, série e número), não a linha do segmento. Datas fora de 1990 a 2100 são recusadas.

**Privacidade:** `razao_emp` de empresário individual é nome de pessoa e as análises devolvem centenas de empresas por chamada. A política trata a razão social como texto livre desde a ferramenta `empresas`; ela não é mascarada. Se for colar o resultado em outro serviço, decida antes.

- **Nenhum texto SQL de terceiro chega ao banco.** Em L1 o SQL é fixo; em L2 o programa monta o SQL de um JSON validado; em L3 o SQL escrito pela IA é lido por uma gramática mínima e **convertido** em consulta L2, nunca repassado. O que a gramática não reconhece é recusado (`sql_recusado`).
- Toda ferramenta declara `readOnlyHint: true`, `destructiveHint: false`, `openWorldHint: false`. Isso é dica para o cliente, não autorização: a autorização real é a do despacho.
- Todo resultado traz `lido_em`, `tabelas`, `pack`, `truncado` e `consistencia: leitura_nao_confirmada`. A leitura roda sem trava de transação (`isolation_level = 0`), então pode ver dado ainda não confirmado. **Número fiscal é diagnóstico a conferir no Domínio, não apuração.**

## O que precisa

- Windows com o Domínio instalado e um **DSN de sistema ODBC de 64 bits** (padrão `contabil`). A credencial fica embutida no próprio DSN: nunca vai para arquivo de configuração, saída ou log.
- Python 3.12 a 3.14 de 64 bits e [`uv`](https://docs.astral.sh/uv/).
- A pasta `dominio-mcp` deste repositório.

## Primeira vez

Troque `C:\caminho\HubContador` pelo caminho real. `--no-dev` evita instalar as ferramentas de teste.

1. **Conferir o ambiente.** Baixa as dependências na primeira vez e mostra o que falta. Na primeira vez `pack: AUSENTE` é esperado.

   ```powershell
   uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp doctor
   ```

2. **Gerar o pack.** Lê só o catálogo do banco (nomes, tipos, chaves, comentários), em cerca de 33 s no banco real, e publica o pack em `%PROGRAMDATA%\HubContador\dominio-mcp\packs\<dsn>\` (a pasta da máquina desde a D-443; antes era `%LOCALAPPDATA%\dominio-mcp`, e quem tinha pack lá precisa rodar `build-pack` de novo: o `doctor` avisa). O pack nasce verificado. A saída só tem números.

   ```powershell
   uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp build-pack
   ```

3. **Decidir o aceite por tabela (decisão do dono, D-444).** Sem aceite, toda coluna que nenhuma regra classificou fica **bloqueada** (`nao_classificada`). No banco real foram 48.560 colunas, mais 2.379 de 102 views ainda não aprovadas. Nessa situação as quatro rotinas L1 funcionam (o YAML revisado faz o papel de curadoria), mas `consulta_estruturada` não alcança nenhuma coluna de negócio: o pack real sem aceite tem 0 colunas `normal` ([reports/pack-real.md](../dominio-mcp/reports/pack-real.md)).

   O aceite é **por tabela, com lista**. O aceite em massa (`--aceitar`) deixou de existir.
   - `build-pack --propor` grava `aceite.yaml` na pasta de dados, com uma linha por tabela que tem coluna sem regra. Se você já tiver um `aceite.yaml`, a proposta vai para `aceite-proposta.yaml`.
   - Vêm marcadas `aceitar: sim` as tabelas de Escrita fiscal (`ef`), Contabilidade (`ct`), Cadastros gerais (`ge`), Lucro real (`lr`, `la`) e Patrimônio (`pm`, `pa`). Folha, ponto, honorários, usuários, auditoria e o resto vêm com `nao`.
   - Revise, troque o que quiser e aplique com `build-pack --aplicar-aceite`.

   Só as colunas sem regra das tabelas marcadas passam a `normal`. Coluna nova numa tabela já aceita fica bloqueada até o próximo `--aplicar-aceite`.

   **Coluna sensível (segredo, documento, pessoal, texto livre) nunca é liberada por aceite.** Desde a D-444, nome de cliente, fornecedor, sócio e outras contrapartes (`nome_cli`, `nome_for`…) e dado bancário (`agencia`, `conta_corrente`, `pix`) também são reconhecidos pelo nome da coluna, não só pelo comentário. O risco continua: a classificação é heurística sobre nome e comentário, e uma coluna sensível com nome sem pista passaria como `normal`. A revisão independente de 300 colunas que mede esse risco (A7c) ainda não aconteceu ([reports/privacidade.md](../dominio-mcp/reports/privacidade.md)). Só aplique depois de revisar:

   ```powershell
   uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp build-pack --propor
   notepad "$env:PROGRAMDATA\HubContador\dominio-mcp\aceite.yaml"
   uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp build-pack --aplicar-aceite
   ```

4. **Conferir de novo.** Com pack e sem quarentena o `doctor` termina limpo.

5. **Ligar um cliente** (próxima seção). O comando que todos executam é `dominio-mcp serve` (stdio).

## Ligar no cliente

Em todos os casos o cliente inicia o processo `dominio-mcp serve`. O perfil padrão é `remote`, o correto para qualquer processo iniciado por terceiro, túnel ou HTTP. `--profile local` só serve para ligar L3 (abaixo); sem `raw_sql = true` no `config.toml` ele não muda nenhuma ferramenta.

Se o cliente não achar `uv`, ponha o caminho completo no lugar de `uv`: `(Get-Command uv).Source` mostra.

### Claude Desktop

Menu do Claude na barra do sistema, **Settings…**, aba **Developer**, **Edit Config**. O arquivo é `%APPDATA%\Claude\claude_desktop_config.json`. Dentro de `mcpServers`:

```json
{
  "mcpServers": {
    "dominio": {
      "command": "uv",
      "args": [
        "run", "--no-dev",
        "--directory", "C:\\caminho\\HubContador\\dominio-mcp",
        "dominio-mcp", "serve"
      ]
    }
  }
}
```

Salve, **feche o Claude Desktop por completo** e abra de novo. A versão da Microsoft Store guarda a config em `%LOCALAPPDATA%\Claude-Data\claude_<id>\claude_desktop_config.json` (e não em `%APPDATA%`); neste computador o servidor foi gravado ali em 24/11/2026, apontando para o Python do `.venv` (`...\dominio-mcp\.venv\Scripts\python.exe -m dominio_mcp serve`), sem depender do `uv` no PATH do aplicativo. Logs: `%APPDATA%\Claude\logs\mcp.log` (conexão) e `mcp-server-dominio.log` (o stderr do servidor, que mostra a versão do pack e o perfil).

### Claude Code

```powershell
claude mcp add dominio -- uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp serve
claude mcp list
```

O `--` separa as opções do Claude do comando do servidor. Sem `--scope`, o servidor vale só para a pasta atual (escopo `local`); `--scope user` vale para todas. Remover: `claude mcp remove dominio`.

### ChatGPT (túnel seguro, não testado)

O ChatGPT na web não chama um programa do seu computador: precisa do **Secure MCP Tunnel** da OpenAI, em que o `tunnel-client` roda no escritório, só com saída HTTPS (`api.openai.com:443`), e repassa as chamadas ao servidor por stdio. Segundo a página oficial:

- precisa de organização na Plataforma OpenAI, de um `tunnel_id`, de uma chave de API de execução do `tunnel-client` e das permissões de túnel (Read e Manage para criar; Read e Use para rodar). **A página não diz qual plano do ChatGPT permite servidor MCP próprio nem o custo da conta de Plataforma: confirmar antes de prometer ao escritório.**
- o túnel precisa estar associado ao workspace do ChatGPT e o uso de servidor MCP próprio depende das permissões e restrições do workspace.
- comando (stdio), com o `tunnel-client` baixado de `github.com/openai/tunnel-client/releases/latest`:

  ```powershell
  $env:CONTROL_PLANE_API_KEY = "<chave de execução do tunnel-client>"
  tunnel-client init --sample sample_mcp_stdio_local --profile dominio --tunnel-id <tunnel_id> --mcp-command "uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp serve --profile remote"
  tunnel-client doctor --profile dominio --explain
  tunnel-client run --profile dominio
  ```

- no ChatGPT: `chatgpt.com/plugins`, **Add custom MCP server**, conexão **Tunnel**, escolher o túnel.
- limites da página: 600 requisições por minuto por túnel, mensagem de até 10 MiB, prazo de 120 s por requisição. Os limites do `dominio-mcp` (12 KB por resposta, 30 s por consulta) ficam abaixo.

Os passos acima vêm da documentação da OpenAI; **nada disso foi rodado**. O `tunnel-client` com caminho que tem espaço (`--mcp-command`) também não foi testado.

### Claude Desktop pelo pacote `.mcpb` (provado fora do repositório, não instalado no Claude Desktop)

Alternativa ao `uv run`: um arquivo `dominio-mcp-<versão>.mcpb` com as dependências dentro. Montar, da pasta `dominio-mcp`:

```powershell
uv run python scripts/build_mcpb.py
uv run python scripts/prove_mcpb.py
```

O primeiro gera `dist\dominio-mcp-<versão>.mcpb` (≈ 15 MiB, SHA-256 no final da saída); o segundo descompacta numa pasta nova do sistema, cria um venv vazio, sobe o servidor e confere as 11 ferramentas, o glossário empacotado e o `import pyodbc`. Para instalar, abra o arquivo no Claude Desktop e informe o nome do DSN (padrão `contabil`).

- Só Windows 64 bits e **Python 3.12 de 64 bits no `PATH` como `python`** (o pacote leva `pyodbc` e `pydantic-core` compilados para essa versão).
- O pacote usa sempre o perfil `remote`: L3 não existe nele. Rode `uv run dominio-mcp doctor` e `build-pack` uma vez; o pacote lê o mesmo pack da pasta de dados.
- **Falta** o teste manual num perfil Windows limpo com o Claude Desktop instalando o arquivo: só depois dele o `.mcpb` conta como entregue.

### HTTP no próprio computador (`serve --http`)

Para um cliente local que só fala HTTP (por exemplo o `tunnel-client` apontando para `127.0.0.1`):

```powershell
uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp http-token
uv run --no-dev --directory C:\caminho\HubContador\dominio-mcp dominio-mcp serve --http --port 8765
```

O endereço é `http://127.0.0.1:8765/mcp` e o cliente manda `Authorization: Bearer <token>`. O token (256 bits) é criado na primeira vez em `state\http-token`; apagar o arquivo gera outro. O servidor **só escuta em `127.0.0.1` ou `::1`**, recusa `Host` que não seja ele mesmo (`421`), qualquer `Origin` de navegador (`403`), pedido sem token (`401`) e mais de 20 tentativas erradas por minuto (`429`). É sempre perfil `remote`. Não use isto para expor o servidor na rede: para isso existe o túnel ou, na Fase 2, o gateway.

### SQL somente leitura (L3, só no perfil local)

Desligado por padrão. Para ligar: `raw_sql = true` no `config.toml` **e** `serve --profile local` (processo `stdio` iniciado pelo próprio cliente local). A decisão é tomada duas vezes: a ferramenta só é listada nessas condições e é recusada de novo ao ser chamada. Túnel, HTTP e `.mcpb` nunca a têm.

A IA escreve um `SELECT` e o programa o converte em consulta estruturada. Aceita:

```sql
SELECT [DISTINCT] [TOP n] coluna {, coluna} {, SUM|AVG|MIN|MAX|COUNT([DISTINCT] coluna | *) AS apelido}
FROM tabela [apelido]
[JOIN tabela [apelido] ON a.c = b.c {AND ...}]   -- no máximo 2, exatamente a FK declarada
[WHERE coluna (= <> < <= > >=) valor | IN (...) | BETWEEN x AND y | IS [NOT] NULL | LIKE 'x%' | LIKE '%x%' {AND ...}]
[GROUP BY ...] [ORDER BY coluna|apelido [ASC|DESC]] [LIMIT n [OFFSET m]]
```

Recusado: `*`, expressão, função escalar, subconsulta, `WITH`, `UNION`, `OR`, `NOT`, parênteses no filtro, `HAVING`, `LEFT JOIN`, identificador entre aspas, comentário, `;`, qualquer coisa que não seja ASCII fora de texto entre aspas simples. **L3 não abre nada que L2 não abra**: segredo, dado pessoal, documento, tabela grande sem empresa e janela de datas, custo estimado e limite de linhas valem igual. A auditoria guarda a ferramenta e um hash da consulta, nunca o texto SQL nem os valores.

### Claude na web e no celular

Precisam de URL pública com OAuth. Só pelo gateway do CICA, na Fase 2 ([specs/dominio-mcp-fase2.md](specs/dominio-mcp-fase2.md)). O túnel do Claude é Enterprise, por pedido.

### Compatibilidade

Só é declarado como compatível o cliente com linha "testado em <data e versão>". Matriz completa em [reports/clientes.md](../dominio-mcp/reports/clientes.md).

| Cliente | Estado |
|---|---|
| Cliente do SDK `mcp` 2.3.0 e 1.30.0, por stdio | testado em 21/11/2026 |
| Servidor HTTP em loopback, cliente do SDK `mcp` 2.3.0 | testado em 23/11/2026 |
| Pacote `.mcpb`, instalado em pasta nova com venv vazio, cliente do SDK por stdio | testado em 23/11/2026 |
| Claude Desktop (inclusive instalando o `.mcpb`) | configuração gravada em 24/11/2026; não testado pelo app |
| Claude Code 2.1.330 (aba Code do Claude Desktop), modelo e banco reais | testado em 24/11/2026 (inicialização, descoberta, execução; truncamento e reconexão não medidos) |
| ChatGPT (túnel) | não testado |

## Pelo CICA: o escritório liga e configura o próprio conector

> **Repasse no agente .NET (D-442, D-447, 02/12/2026):** o serviço Python não é mais caminho de instalação. O agente CICA (.NET) a partir da **1.0.15**, montado com o repasse, puxa a fila e roda `dominio-mcp relay-job` num processo filho. O agente Python (`agent-enroll`, `agent-run`) só roda com `--diagnostico`.

Três peças: a chave e a tela no **CICA** (Configurações › Conector MCP), o **agente CICA** no computador onde está o ODBC do Domínio e a **IA** do escritório (Claude) apontando para o endereço do conector. Manual de uma página: [dominio-mcp/reports/manual-instalacao-uso.pdf](../dominio-mcp/reports/manual-instalacao-uso.pdf).

- **Tela** (dono ou administrador): ligar e desligar a chave do escritório; ver o agente (Online quando puxou a fila do MCP nos últimos 2 minutos; sincronizar não conta), com o oficial marcado e sem botão de desconectar (ele é gerido em Configurações); a tela não gera mais código de pareamento (o agente oficial é pareado em Configurações); copiar o endereço do conector; ver quem autorizou e revogar (revoga os tokens na hora); últimas consultas. Com `MCP_GATEWAY_ENABLED` desligado a tela mostra "Indisponível" e nada responde.
- **Fila** (`apps/mcpgateway/jobs.py`): a IA chama uma das 11 ferramentas no `/mcp`; o Hub vira um trabalho `{contrato, id, ferramenta, argumentos}` (sem campo de SQL), espera até 40 s e devolve o resultado. Até 5 trabalhos abertos por escritório; parado 60 s na fila ou 120 s em execução expira; argumentos até 16 KB e 8 níveis.
- **Quem vê o quê (D-445, D-446):** com a chave do escritório desligada o conector inteiro para (o `/mcp` responde `access_denied`, nem as 6 ferramentas do CICA respondem, o consentimento não oferece o escritório e o agente não recebe trabalho). As 11 ferramentas do Domínio só aparecem para quem acessa **todas** as empresas ativas do escritório no CICA (num escritório sem empresa cadastrada, só dono e administrador) e só com um agente puxando a fila do MCP nos últimos 2 minutos.
- **Espera e limpeza (D-446):** quem espera olha uma chave de versão no cache e só lê o banco quando a fila muda (ou a cada 3 s). Tarefas agendadas: varredura de expiração a cada minuto; todo dia, argumentos e resultado apagados 24 h depois do fim do trabalho, a linha em 30 dias, `cleartokens` e clientes cadastrados que ninguém usou em 7 dias. Cada passo do trabalho, o cadastro de cliente, a emissão de token e a revogação (com quem perdeu o acesso) viram eventos de auditoria.
- **Repasse no agente .NET (D-447):** um laço próprio do serviço (`McpRelayWorker`), fora do ciclo de sincronização de 1 minuto, faz long-poll em `/api/agent/v2/mcp/claim` (o Hub segura até 10 s), roda `McpRelay\python\python.exe -I -m dominio_mcp relay-job` com o trabalho no stdin (perfil remote fixo, prazo de 35 s, teto de 64 KB na saída) e devolve em `/api/agent/v2/mcp/result`. A nuvem nunca escolhe o programa. Saída fora do contrato, prazo estourado ou processo que não sobe viram recusa local com o `id` do trabalho. A cada hora, sem trabalho na fila, o mesmo laço roda `conferir-pack` (prazo de 10 min). Uma falha do repasse não derruba a sincronização.
- **Quando o agente pede trabalho:** só com o Python embutido instalado, o agente configurado para o Domínio Local com DSN e um pack publicado em `C:\ProgramData\HubContador\dominio-mcp\packs\*\current.json`. O pack só existe depois de o dono rodar `dominio-mcp build-pack` com o aceite por tabela (D-444): é o consentimento local. O `dominio-mcp` usa o próprio DSN de sistema (com a credencial guardada no DSN), não a senha do agente.
- **Assinatura v2 (D-446):** HMAC-SHA256 sobre método, caminho, id do agente, carimbo de tempo, nonce de uso único e hash do corpo (`apps/mcpgateway/signing.py`). O mesmo vetor fixo é testado no Hub, no agente Python de diagnóstico e no .NET (`AgentSignatureV2`). Pedido repetido ou assinado para outro caminho é recusado. Só as duas rotas do MCP usam v2; as demais rotas do agente seguem na v1.
- **Pacote:** `agent-windows/build.ps1 -WithMcpRelay` monta `McpRelay\python` com o Python 3.12.13 gerenciado pelo `uv` (hash conferido pelo próprio `uv`) e as dependências do `uv.lock` com `--require-hashes`, só binários, mais a roda do `dominio-mcp` do mesmo commit. O MSI cria `C:\ProgramData\HubContador\dominio-mcp` com escrita para Usuários, para o serviço (SYSTEM) e o Claude Desktop do dono dividirem trava, quarentena e orçamento. O CI Windows monta esse MSI, roda o runner .NET contra o `dominio-mcp` embutido e testa a atualização de 1.0.14 para 1.0.15.
- **mTLS:** o `fly.toml` declara `EDGE_AGENT_MTLS_REQUIRED="false"` e não há proxy que entregue a identidade TLS ao Hub; o valor efetivo em produção depende dos secrets do Fly e não foi conferido (Q-69).
- **Diagnóstico:** `dominio-mcp agent-enroll --diagnostico` e `agent-run --diagnostico` mantêm o agente Python para teste local (`tests/test_mcp_connector_live.py`). O `desinstalar-servico.ps1` remove o serviço `DominioMcpAgent` de quem instalou a versão antiga.
- **Ferramentas anunciadas**: `src/apps/mcpgateway/dominio_tools.json` é gerado do servidor (`python scripts/export_tools.py`) e um teste do `dominio-mcp` falha se divergir.

Provado: testes do Hub (fila, agente, tela, isolamento entre escritórios, assinatura v2), do agente Python de diagnóstico e do .NET (runner, política de espera, processo filho real, vetor v2), o runner .NET contra o `dominio-mcp` embutido num Python isolado (recusa `pack_ausente` com o `id` certo), e a cadeia inteira com o Domínio real pelo agente Python (`tests/test_mcp_connector_live.py`, 24/11). Não provado: o agente .NET 1.0.15 no Windows real com o Domínio, p95 do repasse, mTLS de ponta a ponta e um cliente real (Claude ou ChatGPT) pelo OAuth. Fica para depois: revogação com bloqueio e a tela para a pessoa ver e revogar os próprios acessos.

## Frescor do pack (D-443)

O pack é uma fotografia do catálogo. Se o banco mudar (atualização do Domínio, coluna nova), as rotinas L1 e a consulta estruturada param com `pack_desatualizado` até um `build-pack` novo.

- **Na chamada:** só uma sonda barata (sete contagens do catálogo, cerca de 30 ms, no máximo uma vez por minuto por processo). A chamada nunca relê o catálogo inteiro.
- **Verificação completa** (o catálogo inteiro, comparado pelos hashes do pack): o `build-pack` já é uma; o `serve` repete em segundo plano na partida e a cada hora, uma consulta do catálogo por vez (quem está usando passa entre elas); e `dominio-mcp conferir-pack` faz sob pedido (sai com código 2 se o pack ficou desatualizado). O repasse pelo agente (`relay-job`) vive um trabalho só e depende do `conferir-pack` agendado.
- **Limite:** uma mudança só de comentário ou de tipo, sem mudar contagem, aparece na próxima verificação completa (até 1 h), não na chamada seguinte.

## Privacidade: o que sai do computador

**Sai** tudo o que uma ferramenta devolve (no máximo 12 KB por chamada): razão social, CNPJ, totais mensais, nomes de tabela e coluna, comentários do dicionário do Domínio. Isso passa a fazer parte da conversa e é processado pelo provedor do cliente (Anthropic ou OpenAI), nas condições do plano e das configurações de dados da conta usada. **Conferir essas condições é decisão do dono**, que também responde pelos dados dos clientes do escritório.

**Não sai:**

- a credencial do DSN (fica no ODBC e nunca é lida pelo programa);
- coluna de segredo (senha, token, certificado): bloqueada sempre, sem opção de liberar, e o comentário dela nem entra no pack;
- dado pessoal enquanto o dono não liberar a categoria (`allow_pii`);
- SQL cru, valor de linha no log de auditoria e texto de erro do driver.

Como cada classe de coluna é tratada:

| Classe | Tratamento |
|---|---|
| `segredo` | Nunca sai. Tabela de credencial inteira bloqueada. |
| `documento` | Só passa, sem máscara, CNPJ válido (numérico ou alfanumérico). CPF preenchido com zeros até 14 posições nunca vale como CNPJ: sai mascarado e não serve de filtro (D-329). Nunca entra em agrupamento, ordenação ou agregação. |
| `pessoal` (cpf, folha, endereco, contato, bancario, nascimento, nome) | Bloqueada até o dono liberar a categoria em `allow_pii`. Liberada, ainda sai mascarada, não serve de filtro e só agrega (soma, média, contagem) em grupos com pelo menos 3 **pessoas distintas** com valor (tabela com `i_empregados`) ou 3 linhas com valor (demais): doze competências de um empregado só não formam um grupo (D-329). Tabela com coluna `i_empregados` só deixa livres as colunas de chave: o texto dela também é `pessoal/folha`. |
| `texto_livre` | **Só se lê**: nenhum filtro (`contém` e `começa com` confirmariam por contagem o que a máscara esconde). Padrões de CPF, e-mail e telefone (inclusive sem pontuação) saem mascarados e a célula é cortada em 200 caracteres. Texto de tabela de auditoria ou log fica bloqueado. A busca por conteúdo em observação e histórico não existe no L2 (D-328). |
| `normal` | Sai como está, dentro dos limites. |
| `nao_classificada` | Bloqueada até o aceite da tabela (`build-pack --propor`, depois `--aplicar-aceite`). |

View do banco só abre depois de aprovada em `views_aprovadas.yaml`; sem aprovação todas as colunas dela ficam bloqueadas.

**Limites declarados:**

- A classificação é uma heurística sobre nome e comentário de coluna. O que ela não reconhece fica fora da promessa de privacidade até a revisão independente (A7c) medir o falso-negativo.
- O corte de 3 pessoas vale **por consulta**. Com `allow_pii` ligado, duas consultas que diferem por uma pessoa (excluir uma matrícula, mudar a janela de datas) deixam calcular o valor dela por subtração. Por isso `allow_pii` vem desligado e só o dono liga; a contenção que existe é a auditoria e o limite de consultas por minuto. Fechar isso de vez exige decisão nova (orçamento de consultas sobre dado pessoal, ou população mínima por filtro) (D-329).

## Limites de uso

Valores padrão e teto duro (a configuração recusa valor acima do teto):

| Limite | Padrão | Teto |
|---|---|---|
| Linhas por resposta | 50 (máximo 500; 2.000 em agregação) | 500 / 2.000 |
| Colunas por consulta | 40 | 40 |
| Tamanho da resposta | 12 KB | 12 KB |
| Tempo por consulta | 30 s (depois cancela) | 30 s |
| Confirmação de cancelamento | 10 s | 60 s |
| Consultas por minuto | 20 | 120 |
| Custo estimado pelo banco (`PLAN`) | 10 (as consultas da carteira declaram o próprio, até 50.000) | 100 |
| Linhas estimadas pelo banco | 1.000.000 | 10.000.000 |

Os limites de custo e frequência são **provisórios**: só serão calibrados depois do ensaio de carga, que precisa de janela autorizada pelo dono e aviso a quem usa o Domínio ([reports/carga.md](../dominio-mcp/reports/carga.md)).

Regras da `consulta_estruturada`:

- tabela grande (mais de 50 mil linhas) com coluna `codi_emp` exige filtro de empresa, e o filtro acompanha as junções;
- período fechado de até 13 meses (396 dias), numa coluna de data de **tabela grande** (a data de cadastro de uma tabela pequena não vale);
- no máximo 2 junções, só por chave estrangeira declarada, até 4 saltos de caminho, e só quando as colunas de chave são `normal` (a igualdade do `ON` também lê a coluna);
- junção que repete linha não soma: duas tabelas filhas do mesmo pai são recusadas, e `sum`, `avg` e `count` de coluna do lado "um" de uma junção também (o total sairia multiplicado); use a coluna da tabela filha, `max`, `min` ou `count_distinct`;
- `distinto`, `agrupar_por` e `ordenar_por` só em coluna que a política deixa agrupar e que não seja texto longo (texto longo vem cortado do servidor em 400 caracteres: só se lê);
- uma consulta por vez em todo o computador (fila de uma): dois clientes abertos dividem a mesma trava e o segundo recebe `ocupado` por alguns segundos.

## Arquivos e configuração

Pasta de dados: `%PROGRAMDATA%\HubContador\dominio-mcp`, a mesma para Claude Desktop, `.mcpb`, linha de comando e repasse (D-443; muda com `DOMINIO_MCP_HOME`). A pasta por usuário de antes (`%LOCALAPPDATA%\dominio-mcp`) deixou de ser lida: o `doctor` avisa se ainda houver `config.toml` ou pack nela. Outros usuários do Windows só conseguem gravar ali depois que o instalador ajustar a permissão (F4 da D-441).

| Caminho | O que é |
|---|---|
| `packs\<dsn>\frescor.json` | Estado do frescor do pack, dividido entre processos: base da sonda, hora da última verificação completa e o motivo, se ficou desatualizado (D-443). |
| `packs\<dsn>\` | O pack atual (SQLite, ≈ 33 MB no banco real). Fica só neste computador. Traz nomes e comentários do dicionário do Domínio: não copie para fora. |
| `audit\audit.jsonl` | Um evento por linha: ferramenta, hash dos argumentos, tabelas, linhas, truncado, latência, custo estimado, versão do pack. Nunca valor de linha. Gira a cada 5 MB, 5 arquivos. |
| `state\` | Trava entre processos, orçamento de frequência e quarentena. |
| `config.toml` | Configuração opcional (abaixo). |

`config.toml` (qualquer chave desconhecida, tipo errado ou limite acima do teto é erro, nunca ignorado em silêncio):

```toml
dsn = "contabil"                 # só o nome do DSN de sistema, nunca usuário nem senha
allow_pii = []                   # cpf, folha, endereco, contato, bancario, nascimento, nome, documento
raw_sql = false                  # só tem efeito no perfil local, e o L3 ainda não existe

[limits]
default_rows = 50
max_rows = 500
executions_per_minute = 20
```

Variáveis de ambiente (vencem o arquivo): `DOMINIO_MCP_DSN`, `DOMINIO_MCP_ALLOW_PII` (separada por vírgula), `DOMINIO_MCP_RAW_SQL`, `DOMINIO_MCP_HOME`, `DOMINIO_MCP_CONFIG`. O perfil só vem de `serve --profile`.

## Manutenção

- **Atualizou o Domínio ou mudou a estrutura do banco:** a ferramenta devolve `pack_desatualizado`. Rode `build-pack`; coluna nova fica bloqueada até novo aceite.
- **Mudou a política ou o overlay** (atualização deste pacote): o `doctor` mostra `DESATUALIZADO`; rode `build-pack`.
- **Pack ausente ou ilegível:** `build-pack`.
- `dominio-mcp doctor` não imprime credencial nem valor de linha. Ele mostra o caminho da pasta de dados, que traz o nome do usuário do Windows: tire antes de colar em chamado.

## Problemas comuns

| O que aparece | Causa | O que fazer |
|---|---|---|
| `pack_ausente` ou `pack_desatualizado` | Sem pack, ou o banco, a política ou o overlay mudaram | `build-pack` (e decidir o aceite de novo, se houver coluna nova) |
| `coluna_bloqueada` ou `tabela_bloqueada` | Classe bloqueada, view não aprovada, sem aceite, ou uso que a classe não permite (filtro em texto livre, `distinto` em documento) | `descrever_tabela` mostra o motivo por coluna; liberar só categoria pessoal ou aceite, por decisão do dono |
| `juncao_bloqueada`, `juncao_multiplicadora`, `agregacao_multiplicada`, `coluna_longa` | Junção por chave que a política não libera, junção que multiplicaria as linhas, agregado do lado "um" da junção, ou texto longo usado para agrupar ou ordenar | Juntar de uma tabela de cada vez; agregar a coluna da tabela filha; só ler o texto longo |
| `sql_recusado` ou `juncao_diferente_da_fk` (L3) | O SQL tem construção fora da gramática, ou o `ON` não é a FK declarada (ou o caminho passa por tabela não juntada) | Reescrever dentro da gramática, ou usar `consulta_estruturada`; `caminho_entre_tabelas` mostra a FK |
| `sem_filtro_de_empresa`, `sem_janela_de_datas`, `janela_de_datas_longa` | Regra de escopo da tabela grande | Filtrar por `codi_emp` e por período de até 13 meses numa data da tabela grande |
| `resposta_grande_demais` | Rede de segurança dos 12 KB (não deveria aparecer) | Pedir menos colunas ou linhas e avisar quem mantém o pacote |
| `custo_estimado_alto` ou `linhas_estimadas_demais` | O banco estimou a consulta acima do orçamento | Estreitar filtro e período |
| `ocupado` | Outra consulta em andamento neste computador | Tentar de novo em alguns segundos |
| `limite_de_frequencia` | Passou de 20 consultas por minuto | Esperar `tente_em_s` |
| `tempo_esgotado` | Passou de 30 s e foi cancelada | Estreitar filtro |
| `execucao_incerta` ou `quarentena` | O cancelamento não foi confirmado pelo servidor; o programa para de executar até confirmar | Conferir no servidor do Domínio que nenhuma consulta antiga segue rodando e rodar `dominio-mcp reset`. Se a pasta de dados estava sem permissão de escrita e a quarentena só ficou em memória, o `reset` não alcança o processo vivo: feche o cliente e abra de novo |
| `pack_ilegivel` | O pack local está corrompido ou é de outro formato | `build-pack` |
| `odbc_indisponivel` | `pyodbc` ou o driver não carregaram (as ferramentas que só leem o pack continuam funcionando) | `doctor`; conferir Python de 64 bits e o DSN de sistema de 64 bits |
| `erro_do_banco` | O banco recusou a consulta (SQLSTATE e código nativo vão no detalhe) | Procurar o código; se for permissão, o usuário do DSN não lê o objeto |
| `ferramenta_desligada` | Dependência da rotina sumiu ou ficou mais restrita no pack novo | A mensagem traz o motivo; `build-pack` e reavaliar |
| `erro_interno` | Falha inesperada do programa | Ver `audit.jsonl` e o stderr do servidor |
| HTTP responde `401`, `421`, `403` ou `429` | Sem token (ou errado), `Host` que não é `127.0.0.1:<porta>`, `Origin` de navegador, ou 20 tentativas erradas em um minuto | `dominio-mcp http-token`; apontar para `http://127.0.0.1:<porta>/mcp`; esperar 60 s |
| `.mcpb` instala mas o servidor não sobe | `python` do `PATH` não é o 3.12 de 64 bits | `python --version`; instalar o 3.12 de 64 bits |
| Cliente não lista a ferramenta | Claude Desktop não foi fechado por completo, ou `uv` fora do PATH | Reabrir por completo; caminho completo do `uv`; ver `mcp-server-dominio.log` |

## Pendências e limites da prova

Provado em 21/11/2026 contra o banco real, somente leitura: pack em cerca de 21 a 33 s (4.964 objetos, 18 ilegíveis), frescor sem falso positivo, cancelamento de consulta em cerca de 2 s com confirmação no servidor, L1 e L2 no banco real, `movimento_fiscal` igual a uma consulta L2 independente, `conferir_numeracao` sem falsa lacuna em faixas sobrepostas (linhas sintéticas no servidor real) e nenhum marcador de segredo em nenhuma saída (teste com valores plantados). Relatórios em [`dominio-mcp/reports/`](../dominio-mcp/reports/progresso.md).

Revisão adversarial do código pelo Codex (somente leitura), em duas rodadas: 18 achados, todos reproduzidos por teste que falhava e corrigidos (D-328). A rodada 2 foi a última prevista; o veredito de uma terceira leitura é do dono decidir pedir. Fica sem prova dinâmica a corrida real entre dois processos no Windows e a recuperação depois da queda do processo.

Ainda **não** provado:

- **Clientes reais** (Claude Desktop, Claude Code, ChatGPT): matriz marcada "pendente de teste real".
- **Recuperação do esquema (A3):** no conjunto cego v2, 91% no top-5 e 50% no top-1; a meta de top-1 é 70%. Falta o lote de perguntas da contadora ([reports/recall.md](../dominio-mcp/reports/recall.md)).
- **Carga no servidor do Domínio (A11, T4.9):** limites provisórios; falta o ensaio em janela autorizada.
- **Revisão independente de 300 colunas (A7c)** e **conferência de `movimento_fiscal` contra o relatório oficial do Domínio:** dependem da contadora.
- **Aceite do catálogo:** decisão do dono, ainda não tomada no banco real.
- **Planos do ChatGPT e custo do túnel:** a página oficial não os fixa.

## O que não existe nesta fase

- SQL que não passe pela gramática de L3 e pela política de L2. L3 nunca chega a túnel, HTTP, `.mcpb` ou gateway.

- Escrita no Domínio (nunca).
- Gateway no CICA, OAuth, repasse pelo agente e API do Serpro (Fase 2, com spec própria e custo a confirmar antes de qualquer chamada paga).

## Fontes

Lidas em 21/11/2026: [Connect to local MCP servers](https://modelcontextprotocol.io/docs/develop/connect-local-servers) (caminho do `claude_desktop_config.json`, formato do JSON, reinício e logs), [Claude Code MCP](https://code.claude.com/docs/en/mcp) (`claude mcp add`, `--`, escopo padrão `local`), [Secure MCP Tunnels](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) (pré-requisitos, `tunnel-client`, limites). As demais referências estão na [spec](specs/dominio-mcp.md) e em [pesquisa/dominio-mcp-pesquisa-externa.md](pesquisa/dominio-mcp-pesquisa-externa.md).
