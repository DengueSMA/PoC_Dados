# A01 — Viabilidade da API do InfoDengue

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 07–08/09/2026, pela data dos arquivos (respostas da API: 07/09 23:26–23:29; relatório: 08/09 01:10). **O texto não traz data.** |
| Origem | Worktree Windows `POC-dados/infodengue`, branch `poc-dados/infodengue`. **Nunca recebeu commit**: a branch aponta para `b7a1f78`. O relatório entrou no git na branch `registro-docker`, vindo da cópia `organizacao/exploratorio/infodengue/` (16/11), idêntica a `~/Downloads/POC-dados/POC-dados/infodengue/RESULTADOS-infodengue.md`. |
| Pergunta | A API pública do InfoDengue serve como fonte de produção da série semanal dos 3 municípios de Moreira et al. (SJC, Ouro Preto, Resende)? Ela reproduz o dataset publicado? Ela escala para SP e MG? |
| Fontes e ferramentas | API `alertcity` (`https://info.dengue.mat.br`), sem chave; API de localidades do IBGE; Python + `requests` |
| Scripts | [`download_all.py`](download_all.py): laço de download para SP + MG. Original em `infodengue/raw/scale/`; caminhos relativos à própria pasta. O código dos demais itens está no fim do relatório. |
| Relatório | [`RESULTADOS-infodengue.md`](RESULTADOS-infodengue.md) §1–5 |

## Resultado (citações do relatório)

- **Esquema:** SJC com 574 linhas × 29 colunas (2014–2024).
- **Contra Moreira (R1):** Ouro Preto e Resende batem em 574/574 semanas. SJC bate em 572/574 (99,65%); as 2
  diferenças são de exatamente 1 caso (SE 202439 e 202444).
- **Pico de SJC:** 12.123 casos na SE 202414.
- **Escala:** 1.498/1.498 municípios de SP e MG baixados, com 1 nova tentativa (Mogi Guaçu) e sem HTTP 429.
- **Lacuna:** 2 municípios com falha, Cônego Marinho e Ponto Chique, com 452/574 semanas cada, ambos entre a semana 24 de 2021 e a semana 41 de 2023.

## Status: substituído por A10/A11 (InfoDengue só como referência)

- **Casos.** A coluna `casos` é de notificações e **inclui descartados**: SJC 2018 tem 6.022 notificações para 192
  prováveis (`docs/RELATORIO.md` §1 e §2). A recomendação de usar o InfoDengue como fonte principal foi retirada em
  `docs/SPRINT_AUDITORIA.md` §2 ("Correção de uma orientação minha").
- **Temperatura.** A `tempmed` da API muda de nível e erra até 5,33 °C contra o INMET (revalidação P9, A11).
- **Decisão atual:** SINAN e InfoDengue ficam só para conferência
  ([decisão atual](../../4-selecao-organizacao/decisao-atual.md)).

## Dados brutos (fora do git)

`~/Downloads/POC-dados/POC-dados/infodengue/raw/` (cerca de 173 MB): `access_sjc/`, `validation/` e `scale/SP` e `scale/MG`
(1.498 CSVs).
