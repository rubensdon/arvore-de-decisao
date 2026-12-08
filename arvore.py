import matplotlib.pyplot as plt
import pandas as pd
from sklearn import tree
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             precision_score, recall_score, f1_score)


dados = pd.read_csv("01_saude_dengue.csv", sep=",")


print("Distribuição de classes:")
print(dados["aumento_semana_seguinte"].value_counts(normalize=True))

treino = dados[dados["ano"] <= 2023]
validacao = dados[dados["ano"] == 2024]   # NOVO
teste = dados[dados["ano"] == 2025]

colunas_remover = ["codigo_municipio", "municipio", "semana_inicio", "ano", "aumento_semana_seguinte"]
X_treino = treino.drop(columns=colunas_remover)
y_treino = treino["aumento_semana_seguinte"]


X_val = validacao.drop(columns=colunas_remover)
y_val = validacao["aumento_semana_seguinte"]


X_teste = teste.drop(columns=colunas_remover)
y_teste = teste["aumento_semana_seguinte"]
resultados = []

for profundidade in [3, 4, 6, 8, None]:
    for folha in [1, 20, 100]:
        for peso in [None, "balanced"]:
            modelo = tree.DecisionTreeClassifier(max_depth=profundidade,
                                                 min_samples_leaf=folha,
                                                 class_weight=peso,
                                                 random_state=42)
            modelo.fit(X_treino, y_treino)
            prev = modelo.predict(X_val)

            resultados.append({
                "profundidade": profundidade,
                "folha_min": folha,
                "peso": peso,
                "precisao": precision_score(y_val, prev, zero_division=0),
                "recall": recall_score(y_val, prev, zero_division=0),
                "f1": f1_score(y_val, prev, zero_division=0),
                "acuracia": accuracy_score(y_val, prev),
            })

# transforma a lista em tabela e ordena do maior F1 pro menor
tabela = pd.DataFrame(resultados).sort_values("f1", ascending=False)
print(tabela.to_string(index=False))

# salva pra usar no relatório
tabela.to_csv("comparacao_configuracoes.csv", index=False)


# ===================== PASSO 4: MODELO FINAL =====================

# a) junta treino + validação (2019 a 2024)
X_final = pd.concat([X_treino, X_val])
y_final = pd.concat([y_treino, y_val])

# configuração vencedora do passo 3
modelo_final = tree.DecisionTreeClassifier(max_depth=6, min_samples_leaf=100,
                                           class_weight="balanced", random_state=42)
modelo_final.fit(X_final, y_final)

# b) avaliação no TESTE (2025) - feita uma única vez
previsoes = modelo_final.predict(X_teste)
print("\n===== RESULTADO FINAL NO TESTE (2025) =====")
print(f"Acurácia: {accuracy_score(y_teste, previsoes):.2%}")
print("Matriz de confusão:\n", confusion_matrix(y_teste, previsoes))
print("\nRelatório:\n", classification_report(y_teste, previsoes, digits=4))

# c) regras da árvore
regras = tree.export_text(modelo_final, feature_names=list(X_final.columns))
with open("regras_arvore.txt", "w", encoding="utf-8") as f:
    f.write(regras)   # todas as regras vão pro arquivo

print("\n===== REGRAS (3 primeiros níveis) =====")
print(tree.export_text(modelo_final, feature_names=list(X_final.columns), max_depth=2))

print("\n===== IMPORTÂNCIA DOS ATRIBUTOS =====")
importancias = pd.Series(modelo_final.feature_importances_, index=X_final.columns)
print(importancias.sort_values(ascending=False))

# desenho da árvore (só os 3 primeiros níveis, senão fica ilegível)
plt.figure(figsize=(20, 9))
tree.plot_tree(modelo_final, max_depth=2, filled=True, feature_names=X_final.columns,
               class_names=["Nao (0)", "Sim (1)"], rounded=True, fontsize=9)
plt.savefig("arvore_decisao.png", dpi=150)
plt.show()


# ===================== PASSO 5: FALSOS NEGATIVOS =====================

# coloca a previsão do modelo como uma coluna nova na tabela do teste
analise = teste.copy()
analise["previsto"] = previsoes

# FN: era aumento (real = 1) e o modelo disse que não (previsto = 0)
fn = analise[(analise["aumento_semana_seguinte"] == 1) & (analise["previsto"] == 0)]
# VP: era aumento e o modelo acertou
vp = analise[(analise["aumento_semana_seguinte"] == 1) & (analise["previsto"] == 1)]

print(f"\n===== FALSOS NEGATIVOS: {len(fn)} aumentos não detectados =====")

colunas = ["notificacoes_semana_atual", "notificacoes_ultimas_4_semanas", "semana_ano"]
print("\nMediana: falsos negativos x verdadeiros positivos")
print(pd.DataFrame({"FN": fn[colunas].median(), "VP": vp[colunas].median()}))

print(f"\nFN com zero notificações na semana atual: {(fn['notificacoes_semana_atual'] == 0).mean():.1%}")
print(f"VP com zero notificações na semana atual: {(vp['notificacoes_semana_atual'] == 0).mean():.1%}")

print(f"\nMunicípios diferentes com FN: {fn['municipio'].nunique()}")
print("Municípios com mais FN:")
print(fn["municipio"].value_counts().head(5))

# salva a lista completa pra consulta
fn.to_csv("falsos_negativos_2025.csv", index=False)