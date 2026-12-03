# Estimativa de esforço — CONTAD, do estado de 03/12/2026 até a operação (R-25)

> Preparado pelo executor (Claude Code) por delegação do responsável (D-445 item 2). **Só horas de desenvolvimento.**
> Preço, valor da hora e condições são valores comerciais e ficam com o responsável (AGENTS.md). Faixas, não
> compromisso: dependem das respostas da CONTAD (Q-60, Q-62, Q-65) e do que novembro mostrar.

## Ponto de partida

Já em produção (v159): agente 1.0.14 no SVAPL02; extrato e posição de títulos trazidos do Domínio; fechamento com
várias fontes, que em outubro deixou 69,6% dos movimentos automáticos e 96,2% identificados; contas sugeridas pelo
histórico de 13 meses; arquivo lote 19 do mês para uma empresa de teste. Em outubro, 159 de 166 lançamentos do banco
e 129 de 138 baixas do arquivo saíram iguais ao Razão da CONTAD.

## Esforço por frente

| Frente | O que inclui | Horas |
|---|---|---:|
| 1. Novembro em paralelo (fase B) | Buscar o extrato de novo, gerar o arquivo, comparar o Razão da empresa de teste com o real, ajustar regras pelo que divergir | 8 a 12 |
| 2. Tela do Fechamento do mês | Gerar o arquivo da empresa de teste e “Buscar de novo” pela tela, com conferência no navegador | 8 a 12 |
| 3. Guarda das fontes do mês (fase C) | Guardar os arquivos do mês no armazenamento privado, prazo de 5 anos, rotina de exclusão, acesso e auditoria | 10 a 14 |
| 4. Carteira própria de títulos (fase C, R-07) | Posição de fechamento do CICA como abertura do mês seguinte; títulos novos lidos do Domínio; baixa feita à mão no Domínio vira sinalização | 16 a 24 |
| 5. Lançamento real (fase C) | Regra DE-PARA antes da conta sugerida; leitura do Razão na hora de gerar; lançamentos aprovados e arquivo para a empresa real; tela das exceções | 20 a 30 |
| 6. Primeiro mês da fase C | Acompanhar dezembro, corrigir o que aparecer, aceite | 8 a 12 |
| 7. Outras empresas da carteira | Vincular contas pelo OFX, rodar a primeira empresa nova e generalizar o que for próprio da SURIA | 16 a 24, mais ~1 h por empresa |
| **Total até a SURIA operando no sistema (1 a 6)** | | **70 a 104** |

## Depois da implantação

- **Por mês e por empresa em operação:** acompanhamento e ajuste de regras, cerca de 2 a 4 horas nos primeiros meses,
  caindo conforme as decisões da contadora viram regra.
- **Infraestrutura:** sem serviço novo. Usa a máquina e o armazenamento já contratados. A IA para o DE-PARA tem teto de
  US$ 1 por dia (D-395).

## O que não está nas horas

- O tempo da CONTAD: importar o extrato e o arquivo de teste, responder as três perguntas, conferir novembro.
- Mudanças que novembro revelar fora do que já se conhece (por exemplo, um tipo de movimento novo).
- Outras empresas com fontes diferentes das da SURIA (outro banco, outro formato de caixa).
