"""decisoes.py — Python para IA e Automação.

Fundamento 2 — Decidir e repetir: if, for e while.
"""

# Mostra três comparações de uma vez
print(5 > 3, 5 == 5, 5 != 3)

# Guarda a idade de uma pessoa
idade = 20

# Guarda se a pessoa tem carteira
tem_carteira = True

# Testa as duas condições juntas
if idade >= 18 and tem_carteira:
    # Roda só se as duas forem verdadeiras
    print("Pode dirigir.")
else:
    # Roda se alguma condição falhar
    print("Não pode dirigir.")

# Guarda uma nota de prova
nota = 7

# Testa a faixa mais alta primeiro
if nota >= 9:
    # Roda para nota nove ou dez
    print("Excelente.")
elif nota >= 6:
    # Roda para nota de seis a oito
    print("Aprovado.")
else:
    # Roda para nota abaixo de seis
    print("Reprovado.")

# Guarda se está chovendo
chovendo = False

# Inverte o valor com not
if not chovendo:
    # Roda quando não está chovendo
    print("Dá para sair sem guarda-chuva.")

# Guarda o dia da semana
dia = "sábado"

# Testa se é sábado ou domingo
if dia == "sábado" or dia == "domingo":
    # Roda se uma das duas valer
    print("É fim de semana.")
