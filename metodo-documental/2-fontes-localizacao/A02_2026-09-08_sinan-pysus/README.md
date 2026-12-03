# A02 — SINAN via PySUS: granularidade espacial, esquema e volume

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 07–08/09/2026, pela data dos arquivos (Parquet: 08/09 00:06; relatório: 08/09 00:10). **O texto não traz data.** |
| Origem | Worktree Windows `POC-dados/sinan`, branch `poc-dados/sinan`. **Nunca recebeu commit** (a branch aponta para `b7a1f78`). O relatório entrou no git na `registro-docker`, vindo de `organizacao/exploratorio/sinan/`. |
| Pergunta | O microdado público do SINAN-Dengue tem bairro, CEP ou endereço? Qual é o volume? O SINAN bate com o InfoDengue? |
| Fontes e ferramentas | PySUS **2.11.2**; download direto do Parquet no object storage do PySUS (contorno de bug) |
| Scripts | Código no fim de [`RESULTADOS-sinan.md`](RESULTADOS-sinan.md). Não há arquivo `.py` separado. |

## Resultado (citações do relatório, "Resumo executivo")

- **Espaço.** Bairro, CEP e endereço **não existem** no esquema: 107 colunas em 2000 e 121 em 2014. O nível mais
  fino é o município (`ID_MN_RESI`/`ID_MUNICIP`), com código IBGE de **6 dígitos**.
- **Bug do PySUS.** `pysus.ftp.sinan('DENG', ano)` **retorna lista vazia** na 2.11.2. Contornado pelo download do
  Parquet.
- **Volume.** Cada ano nacional ocupa de 2,4 MB a 165 MB, com expansão de cerca de 300× em memória no pandas.
- **Comparação com o InfoDengue.** SJC 2014 tem **909** notificações no SINAN (por residência) contra **9.918** no InfoDengue.

## Status: substituído por A06

A investigação de 05/10 (`docs/RELATORIO.md` §3.2 e §7) trocou o PySUS pela extração própria do FTP com
`pyreaddbc` e corrigiu duas leituras deste relatório:

- **909 × 9.918.** A diferença não é falha, e sim de definição: prováveis no SINAN contra notificados com descartados no InfoDengue. Com o arquivo atual, SJC 2014 tem 911 casos por residência.
- **`CLASSI_FIN = 8`.** O código significa "Inconclusivo".
- **O bug persiste.** Ele continua no PySUS 2.11.6, que tem ainda um segundo problema: o download duplicado e não determinístico.

## Dados brutos (fora do git)

`~/Downloads/POC-dados/POC-dados/sinan/raw/` (`DENGBR00.parquet` e `DENGBR14.parquet`, cerca de 15 MB).
