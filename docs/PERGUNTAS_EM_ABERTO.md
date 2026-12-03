# Perguntas em aberto (dependem da sua decisão)

1. **Município.** A triagem nacional (relatório, 5.1) mostrou 165 municípios com dados igualmente
   adequados. A escolha depende de fatores secundários:
   - **SJC** (recomendado): série limpa e continuidade com Moreira; 697 mil agentes; sem casos
     abaixo do município.
   - **Brasília**: equivalente em qualidade de dados; tem 33 RAs com população e 5 estações INMET;
     2,8 milhões de agentes; casos por RA só em PDF (ver [`BRASILIA.md`](BRASILIA.md)).
   - **Recife**: única com série semanal por bairro em dados abertos; alerta de concordância (C3),
     LGPD e Zika e chikungunya em 2015–2016.
   - **Rio de Janeiro**: bairro × mês pelo TabNet municipal; 6,2 milhões de habitantes.
   - A validação espacial (casos por bairro ou RA) é objetivo do TCC ou só "desejável"? Qual o
     número máximo de agentes que o simulador JADE aguenta?
2. **Temporada de calibração e validação.**
   - SJC 2015: epidemia limpa, 45% confirmados por laboratório, mas o canal endêmico exige estender a
     extração a 2008–2014.
   - SJC 2024: 98.230 prováveis, quase tudo por critério clínico-epidemiológico, mas já tem 10 anos
     anteriores.
   - Usar uma para calibrar e a outra para validar fora da amostra?
3. **Definição de caso que o SIR deve reproduzir.**
   - Recomendação: **prováveis por SE de início de sintomas**, por residência.
   - Alternativas: confirmados (subestima, sobretudo em epidemias) ou notificados (superestima até 31×
     em anos não epidêmicos).
   - Aplicar fator de subnotificação ou assintomáticos para converter "prováveis" em "infectados"?
4. **Moreira et al. no texto do TCC.** Citar como fonte usada, como trabalho relacionado ou só como
   validação cruzada? A recomendação é a terceira (seção 2.5 do relatório).
5. **Snapshot do SINAN.** Os arquivos "FINAIS" são republicados. Congelar a extração de 05/10/2026
   (md5 em `data/raw/manifest.jsonl`) ou reextrair perto da defesa?
6. **Unidade espacial dos agentes (v2).**
   - Setor censitário: SJC tem 1.554 setores, com média de cerca de 450 moradores.
   - Distrito: 3 em SJC.
   - Grade regular construída a partir dos setores?
   - Se setor, usar a malha completa (o `simplified=False` do geobr estourou memória no relatório
     irmão; aqui ela veio direto do FTP do IBGE e funcionou).
7. **Inicialização na v3.** Distribuir os casos iniciais municipais entre setores proporcionalmente à
   população, uniformemente, ou concentrar em poucos focos?
8. **Clima.** O InfoDengue já entrega temperatura média semanal (com lacunas conhecidas). Basta isso,
   ou o TCC precisa citar estação do INMET? SJC não tem estação automática com nome do município na
   lista consultada (**não verificado** se há estação próxima).
9. **Ética e LGPD.** Mesmo usando só agregados, consultar a orientação sobre necessidade de submissão
   a comitê de ética, sobretudo se Recife for escolhido.
10. **Base dos Dados / BigQuery.** Vale criar conta Google Cloud para testar a tabela
    `br_ms_sinan.microdados_dengue`? Não parece necessário, pois a extração direta já funciona.
11. **Instalação do R.** O R 4.6.1 e o microdatasus foram instalados localmente em `D:\poc-dados-R`
    só para a checagem cruzada. Manter ou remover a pasta?
