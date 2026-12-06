# Relatório — Uso de bicicletas compartilhadas em Seul

## Dados

Fonte: Seoul Bike Sharing Demand, UCI Machine Learning Repository, CC BY
4.0. Pacote preparado usado: Seoul bikes, versão 1, Neps Academy (arquivo
111, https://api.neps.academy/files/111). Cobertura: 1º de dezembro de
2017 a 30 de novembro de 2018, em Seul. Detalhes completos em `README.md`.

Duas tabelas são usadas, sempre com a unidade de análise deixada
explícita: `bike_hours.csv` (uma linha = uma data + hora, chave
`date`+`hour`, 8.760 linhas) e `bike_days.csv` (uma linha = um dia, chave
`date`, 365 linhas). A segunda foi calculada a partir da primeira (soma de
locações e média de temperatura por dia); elas nunca são somadas ou
concatenadas como observações independentes.

## Conferência dos dados

Script: `scripts/check_data.py`; log completo em `outputs/data_checks.txt`.

- Todas as colunas esperadas pelo dicionário estão presentes em ambas as
  tabelas, sem colunas extras.
- Nenhum valor ausente em nenhuma coluna de nenhuma das duas tabelas.
- Chaves únicas: `date`+`hour` não tem duplicatas nas 8.760 linhas de
  `bike_hours.csv`; `date` não tem duplicatas nas 365 linhas de
  `bike_days.csv`.
- `hour` está sempre entre 0 e 23; `rental_count` nunca é negativo;
  `season`, `holiday` e `functioning` só assumem os valores documentados;
  `is_operating` sempre concorda com `functioning == "Yes"`; `date` sempre
  interpreta corretamente como AAAA-MM-DD.
- Reconstruir `bike_days.csv` diretamente de `bike_hours.csv` (soma de
  `rental_count`, média de `temperature_c`, por `date`) reproduz os 365
  dias exatamente — diferença máxima zero nas locações e nas temperaturas.
  Isso confirma que as duas tabelas descrevem as mesmas observações em
  resoluções diferentes, não fontes independentes.
- Divisão por funcionamento: 295 das 8.760 horas não estavam operando
  (`is_operating == False`). Em nível diário, 352 dias têm as 24 horas
  operando, 12 dias têm zero horas operando e 1 dia tem 17 horas operando.
  Nenhuma linha foi removida ou inventada nos arquivos originais; a
  exclusão de dias/horas sem operação é feita apenas dentro de cada
  pergunta, e documentada abaixo.

Não foi necessário nenhum tratamento de sujeira: os dados já estavam
consistentes nos pontos verificados.

## Pergunta 1 — Como a distribuição horária das locações muda entre estações?

**Recorte:** tabela `bike_hours.csv`, filtrada a `is_operating == True`
(exclui 295 das 8.760 horas, em que o serviço estava fora do ar e uma
contagem de zero não reflete demanda). Unidade: hora do dia (0–23).
Medida: média de `rental_count` para cada combinação `season` × `hour`,
calculada sobre todas as horas operacionais daquela estação no período de
um ano coberto pelos dados.

**Evidência:** `outputs/q1_hourly_by_season.csv` e
`outputs/q1_hourly_by_season.png`.

![Locações médias por hora e estação](outputs/q1_hourly_by_season.png)

**Interpretação:** em todas as quatro estações, a curva horária tem o
mesmo formato: dois picos, por volta das 8h e das 18h, com um vale nas
primeiras horas da madrugada (4h–5h). Isso é consistente com viagens de
ida e volta ao trabalho/escola. O nível varia muito entre estações: no
verão e no outono, o pico das 18h ultrapassa 1.900 locações médias por
hora; no inverno, o mesmo horário fica pouco acima de 400. A forma da
curva (onde estão os picos) não muda muito entre estações; a altura, sim.

**Limitação:** isso é uma observação sobre médias agregadas por hora e
estação, não uma afirmação sobre o comportamento de usuários individuais
— os dados não identificam pessoas nem viagens específicas.

## Pergunta 2 — A média de locações diárias difere entre Holiday e No Holiday?

**Recorte:** tabela reconstruída a partir de `bike_hours.csv` (soma diária
de `rental_count` e o valor de `holiday`, que é constante dentro de cada
dia), filtrada aos 352 dias com as 24 horas operando. Os 12 dias sem
nenhuma hora operando e o 1 dia com 17 horas operando foram excluídos
porque um dia com pouca ou nenhuma disponibilidade não é comparável a um
dia inteiro de serviço — essa exclusão está documentada e os 13 dias
excluídos são contados no console ao rodar `analysis.py`. Unidade: dia.
Medida: média (e mediana) do total diário de locações, comparada entre os
dois grupos de dias — não a soma, já que os grupos têm tamanhos muito
diferentes (17 dias de feriado contra 335 sem feriado).

**Evidência:** `outputs/q2_holiday_vs_no_holiday.csv` e
`outputs/q2_holiday_vs_no_holiday.png`.

![Locações médias diárias, feriado vs. não feriado](outputs/q2_holiday_vs_no_holiday.png)

| holiday | n | média/dia | mediana/dia | desvio padrão |
| :--- | ---: | ---: | ---: | ---: |
| Holiday | 17 | 12.700 | 7.184 | 10.504 |
| No Holiday | 335 | 17.732 | 19.127 | 9.877 |

**Interpretação:** nos dias com as 24 horas operando, a média diária de
locações é menor nos feriados (≈12.700) do que nos dias sem feriado
(≈17.732), uma diferença de cerca de 5.000 locações por dia, e a mediana
mostra uma diferença ainda maior (7.184 contra 19.127). O desvio padrão é
grande nos dois grupos, e o grupo de feriados tem apenas 17 dias — poucos
pontos para generalizar com confiança sobre "o feriado típico". Ainda
assim, a diferença entre média e mediana dentro do próprio grupo de
feriados sugere que a distribuição desses 17 dias é bem assimétrica (não
que todo feriado tenha pouca locação).

**Limitação:** isso é uma observação sobre os 352 dias completos deste
ano específico em Seul, não uma previsão validada para outros anos, nem
uma afirmação sobre causa: feriados coincidem com outras coisas (estação
do ano, clima, dia da semana) que não foram controladas aqui.

## Pergunta 3 — Que relação aparece entre temperatura e locações diárias?

**Recorte:** tabela `bike_days.csv`, filtrada aos mesmos 352 dias com as
24 horas operando, pela mesma razão da Pergunta 2. Unidade: dia. Medida:
correlação de Pearson entre `mean_temperature_c` e `rental_count`, com
dispersão visual.

**Evidência:** `outputs/q3_temperature_vs_rentals.csv` e
`outputs/q3_temperature_vs_rentals.png`.

![Locações diárias vs. temperatura média diária](outputs/q3_temperature_vs_rentals.png)

Correlação de Pearson: **r ≈ 0,75** (352 dias).

**Interpretação:** existe uma relação positiva razoavelmente forte entre
temperatura média do dia e total de locações: dias mais quentes tendem a
ter mais locações, dias mais frios tendem a ter menos. A reta de
mínimos quadrados (extensão opcional, calculada com `numpy.polyfit`) tem
inclinação de aproximadamente +639 locações por grau Celsius adicional;
ela está no gráfico apenas como uma aproximação visual à nuvem de pontos,
não como um modelo preditivo — não foi feita nenhuma validação fora da
amostra, e o projeto não pretende prever locações futuras.

**Limitação:** uma correlação, sozinha, não mostra que a temperatura
*causa* a variação nas locações. Outros fatores que mudam junto com a
temperatura ao longo do ano (estação, horas de luz do dia, chuva, feriados
escolares) não foram isolados aqui. Também vale a limitação geral do
conjunto de dados: as contagens não identificam usuários distintos, não
mostram quantas bicicletas foram disputadas ao mesmo tempo e não indicam
o tamanho de frota necessário.

## Resumo das observações vs. hipóteses

- **Observação (Pergunta 1):** o formato bimodal (picos por volta das 8h
  e das 18h) aparece nas quatro estações; a altura dos picos varia
  bastante entre elas.
- **Observação (Pergunta 2):** nos 352 dias comparáveis, a média e a
  mediana diárias de locações são menores em feriados do que em dias sem
  feriado.
- **Observação (Pergunta 3):** existe uma correlação positiva
  (r ≈ 0,75) entre temperatura média diária e locações diárias nesse
  período.
- **Hipóteses que ficam em aberto** (não investigadas aqui, e que exigiriam
  dados adicionais): se o formato bimodal reflete majoritariamente
  deslocamento casa-trabalho; se a diferença de locações em feriados se
  deve ao próprio feriado ou a fatores associados (estação, clima, dia da
  semana); se a relação entre temperatura e locações é causal ou mediada
  por outra variável sazonal.
