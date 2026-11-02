# Dicionário de dados: conjunto final do simulador e da pontuação

Gerado por [`scripts/27_sprint_conjunto_final.py`](../scripts/27_sprint_conjunto_final.py) em
[`outputs/sprint/final/`](../outputs/sprint/final). Traz os 5 candidatos, para que a troca de município não
exija nova extração. Todos os arquivos são **agregados**: nenhuma linha corresponde a uma pessoa. Não substitui [`DICIONARIO_DADOS.md`](DICIONARIO_DADOS.md), que descreve o protótipo anterior.

**Convenções**
- UTF-8, separador `,`, ponto decimal `.`; campo vazio = sem dado (≠ 0).
- Booleanos: `True`/`False`.
- Leia códigos IBGE como texto em Java: o setor tem 15 dígitos.
- SE: semana epidemiológica, de domingo a sábado, no formato AAAASS. 2014, 2020 e 2025 têm 53 semanas.

## 1. `casos_clima_semanal.csv`

Uma linha por (`geocode`, `se`): 5 municípios × 627 semanas (SE 201401 a 202553) = 3.135 linhas.

| Coluna | Tipo | Unidade | Descrição | Origem |
|---|---|---|---|---|
| `municipio` | texto | — | Nome do município | — |
| `geocode` | texto(7) | — | Código IBGE | IBGE |
| `se` | inteiro | AAAASS | Semana de início dos sintomas; chave de junção | Calendário |
| `ano_epi` | inteiro | ano | Ano epidemiológico | Derivado |
| `semana_epi` | inteiro | 1–53 | Semana epidemiológica | Derivado |
| `temporada_imdc` | inteiro | ano | Ano final da temporada: a SE 41/2023 pertence à temporada 2024 | Derivado |
| `casos_provaveis` | inteiro | casos/semana | **Série principal.** Prováveis por município de residência; semana sem registro = 0 | SINAN público |
| `treino_t2023` | booleano | — | `se` ≤ 202225 | Protocolo IMDC |
| `alvo_t2023` | booleano | — | SE 41/2022 a SE 40/2023 | Protocolo IMDC |
| `treino_t2024` | booleano | — | `se` ≤ 202325 | Protocolo IMDC |
| `alvo_t2024_principal` | booleano | — | SE 41/2023 a SE 23/2024 | Protocolo IMDC, Fig. S1 |
| `alvo_t2024_extensao` | booleano | — | SE 41/2023 a SE 40/2024 | Decisão do TCC |
| `temp_med_c` | decimal | °C | Temperatura média semanal; ver `fonte_temp` | Sprint ou API |
| `fonte_temp` | texto | — | `era5_sprint`, `era5_sprint_ponderado` ou `api_infodengue` | — |
| `temp_min_c` | decimal | °C | Mínima do ERA5; vazio depois da SE 24/2024 | Sprint |
| `temp_max_c` | decimal | °C | Máxima do ERA5; vazio depois da SE 24/2024 | Sprint |
| `casos_sprint_ref` | inteiro | casos/semana | **Só referência.** `casos` do arquivo do Zenodo; vazio depois da SE 23/2024 | Sprint |
| `regime_sprint` | texto | — | `notificacoes` (até 2019), `casprov` (2020–2023), `retrato_2024` ou `sem_dado` | Teste do script `21` |
| `api_casprov_ref` | inteiro | casos/semana | **Só sensibilidade.** `casprov` atual | API InfoDengue |
| `api_casos_ref` | inteiro | casos/semana | **Só referência.** `casos` atual, com descartados | API InfoDengue |
| `snapshot_sinan` | data | — | Data do snapshot do SINAN: 2026-10-05 | — |
| `snapshot_api` | data | — | Data do snapshot da API: 2026-11-02 | — |

**Regras de uso**
- Calibre e pontue só com `casos_provaveis`.
- **Não use `casos_sprint_ref` antes de 2020:** é outra definição de caso.
- Use `treino_*` e `alvo_*` deste arquivo, não as flags do sprint, cujos treinos vão até a SE 40.
- Entre o fim do treino (SE 25) e o início do alvo (SE 41) há um intervalo proposital: é o horizonte de previsão do protocolo.
- Até a SE 24/2024, `temp_med_c` é ERA5. Depois, é `tempmed` da API, inclusive em 2025.
- `era5_sprint_ponderado` marca semanas que cruzam o ano civil, com duas linhas parciais no arquivo original, combinadas pelos dias em cada ano.

## 2. `setores_censo2022.csv`

Uma linha por setor censitário: 12.318 setores dos 5 candidatos. Fonte: IBGE, `Agregados_por_setores_basico_BR_20260520.zip`. Sem CNEFE.

| Coluna | Tipo | Unidade | Descrição | Variável IBGE |
|---|---|---|---|---|
| `municipio` | texto | — | Nome do município | — |
| `geocode` | texto(7) | — | Código IBGE do município | `CD_MUN` |
| `cd_setor` | texto(15) | — | Código do setor | `CD_SETOR` |
| `pessoas` | inteiro | pessoas | Total de pessoas | `V0001` |
| `domicilios_total` | inteiro | domicílios | Total de domicílios | `V0002` |
| `domicilios_part_ocupados` | inteiro | domicílios | Particulares ocupados | `V0007` |

A malha fica fora do git: `data/raw/ibge/malhas/<UF>_setores_CD2022.gpkg`, ligada por `cd_setor`. Nenhum dos 12.318 setores tem valor vazio nessas três colunas.

**Atenção à junção com a malha:** um mesmo `cd_setor` pode aparecer em mais de uma linha da malha. Em Ouro Preto, o setor `314610705000046` aparece duas vezes (202 linhas para 201 setores). Dissolva a geometria por `cd_setor` antes de juntar, ou a população será contada em dobro. Por isso a população de Ouro Preto aqui é 74.821, e não os 74.847 do relatório anterior.

## 3. `metadados.json`

Registra script gerador, snapshots, DOI e MD5 do sprint, arquivo do Censo e as janelas do protocolo.

## 4. Séries que não entram no conjunto

| Dado | Motivo |
|---|---|
| `precip_*` e `rainy_days` | Problemas de unidade e semana anômala (relatório, seção 3); o modelo atual não usa |
| Umidade | Não está nos requisitos do modelo; disponível em `climate.csv.gz` |
| ENSO, IOD, PDO, Episcanner | Disponíveis no sprint; não são requisito do modelo |
| Casos por bairro | Recife não é o município recomendado; ver `outputs/final/` |
