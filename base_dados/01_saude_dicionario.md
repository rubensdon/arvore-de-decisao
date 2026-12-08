# Projeto 1 — Saúde: aumento de notificações de dengue em Goiás

## Fonte
Arquivo fornecido pelo professor: `dengue-casos-notificados.csv`, portal de dados abertos do Governo de Goiás. São registros de notificações, **não** uma série de incidência validada nem casos necessariamente confirmados.

## Objetivo
Classificar, para cada município e semana, se **na semana seguinte** ocorrerá aumento relevante de notificações de dengue (`aumento_semana_seguinte`, 0/1), utilizando somente informações históricas até a semana corrente.

## Processamento realizado
- Foram lidas 2.534.357 linhas do arquivo original; selecionadas datas de notificação de 2019 a 2025.
- As datas foram agrupadas por semanas de segunda-feira a domingo (semana civil), usando `data_notificacao`, e não o campo `semana_epidemiologica` do arquivo original. Essa escolha deve ser explicitada no relatório.
- Para os 247 códigos de município identificados, semanas sem registros foram preenchidas com zero. **Zero significa ausência de registros no arquivo, não prova de ausência de notificações no mundo real.**
- As quatro primeiras semanas e a última semana de cada série foram excluídas por falta de histórico ou de semana futura observada.
- O rótulo 1 indica que a semana seguinte tem **ao menos três notificações a mais** e **aumento de pelo menos 25%** em relação à semana atual (denominador mínimo de 1); caso contrário, rótulo 0. Esse limiar é uma **decisão didática**, não uma definição oficial de alerta epidemiológico.
- Nenhuma informação da semana futura aparece nas colunas de entrada. Os registros de 2026 foram excluídos para evitar incompletude do ano em curso.

## Dicionário de campos
| Campo | Significado | Uso sugerido |
|---|---|---|
| codigo_municipio | Código IBGE do município | Identificador; evitar usar como variável numérica contínua |
| municipio | Nome do município | Identificação e interpretação |
| semana_inicio | Segunda-feira da semana de referência | Ordenação temporal e separação treino/teste |
| ano | Ano ISO da semana | Contexto temporal; avaliar cuidadosamente |
| semana_ano | Número da semana ISO | Sazonalidade |
| notificacoes_semana_menos_1 a menos_4 | Contagens das quatro semanas anteriores | Preditoras |
| notificacoes_ultimas_4_semanas | Soma da semana atual e das três anteriores | Preditora |
| notificacoes_semana_atual | Contagem da semana de referência | Preditora |
| aumento_semana_seguinte | 1 = aumento relevante na semana posterior; 0 = não | Variável-alvo |

## Tamanho e distribuição
- 88.673 observações (município-semana), 247 municípios.
- Classe 0: 78.530 (88,56%); classe 1: 10.143 (11,44%).

## Orientações aos alunos
1. Treinar uma **árvore de decisão** e comparar configurações de profundidade, tamanho mínimo das folhas e/ou balanceamento de classes.
2. Separar treino e teste **cronologicamente** (por exemplo, treinar até 2023, validar em 2024 e testar em 2025); não embaralhar aleatoriamente semanas, pois isso cria uma avaliação artificialmente otimista.
3. Reportar matriz de confusão, precisão, recall, F1 e distribuição de classes; não se limitar à acurácia.
4. Interpretar regras da árvore e os falsos negativos. Não tratar previsões como diagnóstico ou alerta sanitário oficial.
5. Atenção: observações consecutivas compartilham janelas históricas, e a série pode sofrer atrasos ou mudanças de cobertura de notificação.
