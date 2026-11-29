# A14 — Fontes para o fluxo de pessoas dentro de Cascavel

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 28 e 29/11/2026 |
| Origem | Sessão de definição da proposta com a autora (TCC1, `docs/adr/0009` e `0014`) |
| Pergunta | Há dado aberto de quem vai de qual setor para qual setor em Cascavel? Se não, como estimar? |
| Fontes e ferramentas | Busca na web; sites da Transitar, da Prefeitura e do IMDC; apresentação do ITDP (mar. 2026); Plano de Mobilidade de Cascavel (IPC, 2022); CNEFE 2022; PDAD 2024 (IPEDF); POD 2025 do DF; API da Semob-DF |

## Resultado

- **Cascavel não tem dado aberto de fluxo dentro da cidade.**
  - **Sem GTFS** da Transitar.
  - **Transporte coletivo (ITDP, 2026):** 61 linhas, 149 ônibus e 17.327.277 validações por ano, cerca de 47 mil por
    dia para 368 mil habitantes. O ônibus é só uma parte das viagens.
  - **Pesquisa origem-destino:** o *Plano de Mobilidade de Cascavel* (IPC, 2022, feito pela Logit) usa uma
    "pesquisa OD domiciliar", "realizada durante a pandemia", e uma "modelagem da matriz de viagens"; os produtos de
    diagnóstico não estão publicados. Há rascunho de pedido por Lei de Acesso à Informação no TCC1
    (`docs/pedido-lai-dados-mobilidade-cascavel.md`); a autora decidiu não depender dele.
- **CNEFE 2022 (IBGE), aberto:** coordenadas de todos os endereços, com a espécie de cada um (domicílio, ensino, saúde,
  religioso, agropecuário e outras finalidades). Dá a atratividade de cada setor como destino.
- **DF como laboratório do método:** os microdados da PDAD 2024 trazem a RA ou município de residência
  (`localidade`, `setor_distrito`), o local do trabalho principal (`I08`, com `I07` presencial ou remoto, `I09` meio e
  `I10` tempo) e o da escola (`H04_4`, com `H04_3` turno, `H05` meio e `H06` tempo). Isso dá matrizes reais casa →
  trabalho e casa → escola entre cerca de 47 lugares. A POD 2025 do DF tem a matriz, mas não está publicada como dado
  aberto; a API da Semob (DF no Ponto) mostra a oferta de ônibus, e não o fluxo de pessoas.
- **Novo Gama (GO),** uma das 15 cidades do IMDC: na PDAD 2024, só 34,6% dos moradores trabalham no próprio município.
  É uma cidade-dormitório do DF, e por isso ficou como trabalho futuro.

## Status: mantido (melhoria do simulador)

Plano para os pesos da rede de lugares: atratividade pelo CNEFE mais a distância (modelo gravitacional, fonte a
levantar), testada contra a PDAD 2024 antes de ser aplicada em Cascavel; a matriz OD de Cascavel entra se for obtida.
