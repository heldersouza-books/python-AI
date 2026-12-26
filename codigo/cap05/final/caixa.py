# Fonte: capitulos/cap-05.md:194, 210
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Importa a função que calcula a rede
from ferramentas import rede_de

# Mostra a rede do endereço fictício
print("Rede:", rede_de("192.0.2.10/24"))

# Importa as funções do pacote autoops
from autoops.ferramentas import broadcast_de

# Importa a função que testa pertencimento
from autoops.ferramentas import pertence

# Importa a função que calcula a rede
from autoops.ferramentas import rede_de

# Importa a função que monta o rótulo
from autoops.ferramentas import rotulo

# Importa a função que conta endereços
from autoops.ferramentas import total_enderecos

# Importa a função que informa a versão
from autoops.ferramentas import versao_ip

# Endereço fictício de documentação
endereco = "192.0.2.10"

# Endereço com o tamanho da rede
com_prefixo = "192.0.2.10/24"

# Mostra o rótulo da ferramenta
print(rotulo("rede"), endereco)

# Mostra a versão do endereço IP
print("Versão:", versao_ip(endereco))

# Mostra a rede calculada
print("Rede:", rede_de(com_prefixo))

# Mostra o último endereço da rede
print("Broadcast:", broadcast_de(com_prefixo))

# Mostra quantos endereços a rede tem
print("Total:", total_enderecos(com_prefixo))

# Mostra se o endereço pertence à rede
print("Pertence:", pertence(endereco, com_prefixo))
