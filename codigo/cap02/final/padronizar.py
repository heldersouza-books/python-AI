# Fonte: capitulos/cap-02.md:86, 100, 114, 130, 166
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Pede o nome da máquina
maquina = input("Máquina: ")

# Pede o nome do usuário
usuario = input("Usuário: ")

# Remove pontas e deixa a máquina em minúsculas
maquina = maquina.strip().lower()

# Troca espaço e sublinhado por hífen
maquina = maquina.replace(" ", "-").replace("_", "-")

# Remove pontas e deixa o usuário em minúsculas
usuario = usuario.strip().lower()

# Troca espaço e sublinhado por ponto
usuario = usuario.replace(" ", ".").replace("_", ".")

# Retira os hífens antes de verificar a máquina
sem_hifen = maquina.replace("-", "")

# Retira os pontos antes de verificar o usuário
sem_ponto = usuario.replace(".", "")

# Verifica a máquina: alfanumérica e ASCII
valido_maquina = sem_hifen.isalnum() and sem_hifen.isascii()

# Verifica o usuário: alfanumérico e ASCII
valido_usuario = sem_ponto.isalnum() and sem_ponto.isascii()

# Pede o nome da máquina
maquina = input("Máquina: ")

# Pede o nome do usuário
usuario = input("Usuário: ")

# Remove pontas e deixa a máquina em minúsculas
maquina = maquina.strip().lower()

# Troca espaço e sublinhado por hífen
maquina = maquina.replace(" ", "-").replace("_", "-")

# Remove pontas e deixa o usuário em minúsculas
usuario = usuario.strip().lower()

# Troca espaço e sublinhado por ponto
usuario = usuario.replace(" ", ".").replace("_", ".")

# Retira os hífens antes de verificar a máquina
sem_hifen = maquina.replace("-", "")

# Retira os pontos antes de verificar o usuário
sem_ponto = usuario.replace(".", "")

# Verifica a máquina: alfanumérica e ASCII
valido_maquina = sem_hifen.isalnum() and sem_hifen.isascii()

# Verifica o usuário: alfanumérico e ASCII
valido_usuario = sem_ponto.isalnum() and sem_ponto.isascii()

# Mostra o nome da máquina
print(f"Máquina: {maquina}")

# Mostra o resultado da máquina
print(f"Máquina válida: {valido_maquina}")

# Mostra o nome do usuário
print(f"Usuário: {usuario}")

# Mostra o resultado do usuário
print(f"Usuário válido: {valido_usuario}")
