# A12 — Movimento pendular (deslocamento casa-trabalho)

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 16/11/2026 (relatório: "Data da investigação: 16/11/2026"; arquivos de 12:44 a 12:58) |
| Origem | Worktree `mobilidade`, branch `poc-dados/mobilidade`, criada a partir de `main`. **Nunca recebeu commit e não existe no remoto.** Entrou no git na `registro-docker`, vindo de `organizacao/exploratorio/mobilidade/`. |
| Pergunta | Que bases dão valores para `φ` (fração do tempo no lugar de atividade), para `d` (distância até a residência) e para a escolha do lugar de atividade nos municípios do estudo? |
| Fontes e ferramentas | IBGE Censo 2022 (livro "Deslocamentos" de 2025, em PDF; tabelas SIDRA 10329 e 10331 via API); PDAD 2021 (IPEDF/Codeplan); Pesquisa OD do Metrô SP de 2023 e OD de SJC de 2011 (só portais); Python `urllib` |
| Scripts | [`sidra/consultar_sidra.py`](sidra/consultar_sidra.py): grava os JSON e o `resumo.csv` na própria pasta. O original ficava em `mobilidade/raw/sidra/`. |
| Relatório | [`RESULTADOS-mobilidade.md`](RESULTADOS-mobilidade.md) |

## Resultado (citações do relatório)

- **O que o Censo 2022 dá, para os três municípios:** a fração de ocupados que trabalha **em casa**, **no próprio
  município** ou **em outro município**, a frequência de retorno e a distribuição do **tempo** de deslocamento.
- **O que o Censo não dá:** fluxo dentro do município, de um bairro para outro.
- **Quem trabalha no próprio domicílio:** 15,9% em SJC, 11,2% em Ouro Preto e 13,2% em Resende. Para essas pessoas, `φ = 0` no trabalho.
- **Quem trabalha em outro município:** de 5,9% a 10,8%.
- **Pesquisa origem-destino:** só SJC tem uma própria (2011; a nova está em coleta em 2026). Os dados não foram baixados.

## Status: mantido, com pendências

A análise é a mais recente da PoC e não foi revalidada. As pendências do §7 do relatório continuam em aberto:

- tabela de município de residência × município de trabalho;
- tabela de deslocamento para estudo;
- dados da OD 2011 de SJC;
- denominador da PDAD;
- decisão sobre a exposição fora do município e a hipótese de conversão de tempo em distância.

**Atenção:** os municípios analisados (SJC, Ouro Preto, Resende) são os da investigação de setembro, e os três saíram
da lista de candidatos na revalidação ("SJC, Ouro Preto, Resende e Recife saíram", A11 §5). Por isso a mesma consulta
ao SIDRA precisa ser refeita para o município que for escolhido [INFERIDO: o relatório de mobilidade é de 16/11, mas
não comenta essa mudança].

## Dados brutos (fora do git)

`~/Downloads/POC-dados/POC-dados/mobilidade/raw/fontes/` (PDFs do IBGE e da PDAD, cerca de 24 MB)
