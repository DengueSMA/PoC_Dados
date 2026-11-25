# A04 — Data Commons (timebox de 30 minutos)

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 07–08/09/2026 (mesmo relatório da A03, datado de 08/09 00:10). **O texto não traz data.** |
| Origem | Worktree Windows `POC-dados/geo`, branch `poc-dados/geo`, sem commit |
| Pergunta | O Data Commons (instância padrão ou a brasileira) acrescenta algum dado de dengue ou municipal útil? |
| Fontes e ferramentas | `datacommons-client==2.1.6`, que atualizou `requests` de 2.31.0 para 2.34.2; `datacommons.org`; `brazildatacommons.com.br` |
| Relatório | [`../A03_2026-09-08_geobr-malhas/RESULTADOS-geo.md`](../A03_2026-09-08_geobr-malhas/RESULTADOS-geo.md), **Parte B** (B.1–B.3) |

Esta ficha não tem arquivos próprios: a análise é uma seção do relatório de geo, que está na pasta da A03.

## Resultado (citações do relatório)

- **`datacommons.org`:** `DCAuthenticationError`, porque a instância exige chave de API.
- **`brazildatacommons.com.br`:** `Count_Person` do país trouxe 6 linhas. O município `geoId/br3549904` trouxe **0 linhas**.
- **Conclusão da época:** "nenhum dado utilizável obtido".

## Status: descartado

`docs/RELATORIO.md` (05/10) fez duas correções:

- **§7, identificador do município.** A consulta usava um identificador inadequado. Com `wikidataId/Q191642`, o Brazil
  Data Commons **tem** dados municipais (1.334 variáveis), mas **nenhuma de dengue**.
- **§3.1, população e clima.** A população de 2022 coincide com o Censo, mas vem do Wikidata. A temperatura é mensal (NOAA).

O descarte se mantém. Na revalidação (P15a, A11), o site deu HTTP 522 nas duas tentativas de 02/11/2026; por isso o
item ficou como ❔ (não verificável).
