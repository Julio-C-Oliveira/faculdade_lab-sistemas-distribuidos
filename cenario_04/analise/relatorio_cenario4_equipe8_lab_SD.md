# Relatório de rede — cenario_04_equipe_08_Lab_SD

Origem: `cenario_04_equipe_08_Lab_SD.xml` · Packet Tracer 9.0.1.0858 · gerado em 25/11/2026 10:30

### Resumo

| Item | Quantidade |
|---|---|
| Versão do Packet Tracer | 9.0.1.0858 |
| Roteador(s) | 3 |
| Switch(s) | 4 |
| PC(s) | 19 |
| Enlaces (cabos) | 24 |
| Sub-redes IPv4 distintas | 7 |
| Interfaces com IP | 14 |

### Dispositivos

| Nome | Tipo | Modelo | Hostname (config) | Nº de série | Interfaces físicas | Gateway padrão | DNS |
|---|---|---|---|---|---|---|---|
| Router1 | Roteador | 1941 | Router_01 | PTT081034D2 | 4 | — | — |
| Router2 | Roteador | 1941 | Router_02 | PTT081099B9 | 4 | — | — |
| Router3 | Roteador | 1941 | Router_03 | PTT0810A5A6 | 4 | — | — |
| Switch_01 | Switch | 2960-24TT | SW01 | PTT08106A1A | 26 | — | — |
| Switch_02 | Switch | 2960-24TT | SW02 | PTT08105EC4 | 26 | — | — |
| Switch_03 | Switch | 2960-24TT | SW03 | PTT08101CFD | 26 | — | — |
| Switch_04 | Switch | 2960-24TT | SW04 | PTT0810A60D | 26 | — | — |
| Access Point0 | Access Point | AccessPoint | — | PTT0810C6FC | 0 | — | — |
| Access Point1 | Access Point | AccessPoint | — | PTT0810AB8F | 0 | — | — |
| DNS-WEB Server_1 | Servidor | Server | DNS-WEB Server_1 | PTT08109FA6 | 1 | 192.168.0.254 | 192.168.0.1 |
| FTP-WEB Server_2 | Servidor | Server | FTP-WEB Server_2 | PTT08109CCA | 1 | 172.16.255.254 | 192.168.0.1 |
| Laptop0 | Laptop | Laptop-PT | Laptop0 | PTT0810B7D1 | 1 | — | — |
| Laptop1 | Laptop | Laptop-PT | Laptop1 | PTT08107674 | 1 | — | — |
| Laptop2 | Laptop | Laptop-PT | Laptop2 | PTT0810BC38 | 1 | — | — |
| Laptop3 | Laptop | Laptop-PT | Laptop3 | PTT081043E9 | 1 | 192.168.0.254 | 192.168.0.1 |
| Laptop4 | Laptop | Laptop-PT | Laptop4 | PTT0810293B | 1 | 172.16.255.254 | 192.168.0.1 |
| NTP-WEB Server_3 | Servidor | Server | NTP-WEB Server_3 | PTT081066EB | 1 | 172.26.255.254 | 192.168.0.1 |
| PC0 | PC | PC-PT | PC0 | PTT0810921B | 1 | 192.168.0.254 | 192.168.0.1 |
| PC1 | PC | PC-PT | PC1 | PTT081000DD | 1 | 192.168.0.254 | 192.168.0.1 |
| PC2 | PC | PC-PT | PC2 | PTT0810C473 | 1 | 172.16.255.254 | 192.168.0.1 |
| PC3 | PC | PC-PT | PC3 | PTT0810D63B | 1 | 172.16.255.254 | 192.168.0.1 |
| PC4 | PC | PC-PT | PC4 | PTT0810F7E8 | 1 | 192.168.10.254 | 192.168.0.1 |
| PC5 | PC | PC-PT | PC5 | PTT08107C4E | 1 | 192.168.10.254 | 192.168.0.1 |
| PC6 | PC | PC-PT | PC6 | PTT08108088 | 1 | 172.26.255.254 | 192.168.0.1 |
| PC7 | PC | PC-PT | PC7 | PTT08108C16 | 1 | 172.26.255.254 | 192.168.0.1 |
| Power Distribution Device0 | Power Distribution Device | 2Power | — | PTT08107F7N | 0 | — | — |
| Tablet PC0 | TabletPC | TabletPC-PT | Tablet PC0 | PTT0810583A | 1 | 192.168.0.254 | 192.168.0.1 |
| Tablet PC1 | TabletPC | TabletPC-PT | Tablet PC1 | PTT08101709 | 1 | 172.16.255.254 | 192.168.0.1 |
| WEB Server_4 | Servidor | Server | WEB Server_4 | PTT0810771B | 1 | 192.168.10.254 | 192.168.0.1 |

### Interfaces de roteadores e SVIs

| Dispositivo | Hostname | Interface | IP | Máscara | Prefixo | Banda | Descrição | Situação | Conectado a |
|---|---|---|---|---|---|---|---|---|---|
| Router1 | Router_01 | GigabitEthernet0/0 | 192.168.0.254 | 255.255.255.0 | /24 | 100 Mb/s | — | conectada | Switch_01 FastEthernet0/1 |
| Router1 | Router_01 | GigabitEthernet0/0/0 | 40.0.0.1 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router2 GigabitEthernet0/0/0 |
| Router1 | Router_01 | GigabitEthernet0/1/0 | 30.0.0.2 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router3 GigabitEthernet0/1/0 |
| Router2 | Router_02 | GigabitEthernet0/0 | 172.16.255.254 | 255.255.0.0 | /16 | 100 Mb/s | — | conectada | Switch_02 FastEthernet0/1 |
| Router2 | Router_02 | GigabitEthernet0/0/0 | 40.0.0.2 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router1 GigabitEthernet0/0/0 |
| Router2 | Router_02 | GigabitEthernet0/1/0 | 20.0.0.1 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router3 GigabitEthernet0/0/0 |
| Router3 | Router_03 | GigabitEthernet0/0 | 192.168.10.254 | 255.255.255.0 | /24 | 100 Mb/s | — | conectada | Switch_04 FastEthernet0/1 |
| Router3 | Router_03 | GigabitEthernet0/0/0 | 20.0.0.2 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router2 GigabitEthernet0/1/0 |
| Router3 | Router_03 | GigabitEthernet0/1 | 172.26.255.254 | 255.255.0.0 | /16 | 100 Mb/s | — | conectada | Switch_03 FastEthernet0/1 |
| Router3 | Router_03 | GigabitEthernet0/1/0 | 30.0.0.1 | 255.0.0.0 | /8 | 1 Gb/s | — | conectada | Router1 GigabitEthernet0/1/0 |
| Switch_01 | SW01 | Vlan1 | 192.168.0.200 | 255.255.255.0 | /24 | 100 Mb/s | — | sem cabo | — |
| Switch_02 | SW02 | Vlan1 | 172.16.255.200 | 255.255.0.0 | /16 | 100 Mb/s | — | sem cabo | — |
| Switch_03 | SW03 | Vlan1 | 172.26.255.200 | 255.255.0.0 | /16 | 100 Mb/s | — | sem cabo | — |
| Switch_04 | SW04 | Vlan1 | 192.168.10.200 | 255.255.255.0 | /24 | 100 Mb/s | — | sem cabo | — |

### Portas de switch

_Modo/VLAN vêm da running-config; porta sem 'switchport' explícito é access na VLAN 1._

| Switch | Porta | Banda | Duplex | Modo | VLAN(s) | Situação | Conectado a |
|---|---|---|---|---|---|---|---|
| Switch_01 | FastEthernet0/1 | 100 Mb/s | full | access | 1 | conectada | Router1 GigabitEthernet0/0 |
| Switch_01 | FastEthernet0/2 | 100 Mb/s | full | access | 1 | conectada | DNS-WEB Server_1 FastEthernet0 |
| Switch_01 | FastEthernet0/3 | 100 Mb/s | full | access | 1 | conectada | PC1 FastEthernet0 |
| Switch_01 | FastEthernet0/4 | 100 Mb/s | full | access | 1 | conectada | PC0 FastEthernet0 |
| Switch_01 | FastEthernet0/5 | 100 Mb/s | half | access | 1 | conectada | Access Point0 Port 0 |
| Switch_01 | FastEthernet0/6 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/7 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/8 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/9 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/10 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/11 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/12 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/13 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/14 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/15 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/16 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/17 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/18 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/19 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/20 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/21 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/22 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/23 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | FastEthernet0/24 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_01 | GigabitEthernet0/1 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_01 | GigabitEthernet0/2 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/1 | 100 Mb/s | full | access | 1 | conectada | Router2 GigabitEthernet0/0 |
| Switch_02 | FastEthernet0/2 | 100 Mb/s | full | access | 1 | conectada | PC2 FastEthernet0 |
| Switch_02 | FastEthernet0/3 | 100 Mb/s | full | access | 1 | conectada | FTP-WEB Server_2 FastEthernet0 |
| Switch_02 | FastEthernet0/4 | 100 Mb/s | full | access | 1 | conectada | PC3 FastEthernet0 |
| Switch_02 | FastEthernet0/5 | 100 Mb/s | half | access | 1 | conectada | Access Point1 Port 0 |
| Switch_02 | FastEthernet0/6 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/7 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/8 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/9 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/10 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/11 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/12 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/13 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/14 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/15 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/16 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/17 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/18 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/19 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/20 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/21 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/22 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/23 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | FastEthernet0/24 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_02 | GigabitEthernet0/1 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_02 | GigabitEthernet0/2 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/1 | 100 Mb/s | full | access | 1 | conectada | Router3 GigabitEthernet0/1 |
| Switch_03 | FastEthernet0/2 | 100 Mb/s | full | access | 1 | conectada | PC6 FastEthernet0 |
| Switch_03 | FastEthernet0/3 | 100 Mb/s | full | access | 1 | conectada | NTP-WEB Server_3 FastEthernet0 |
| Switch_03 | FastEthernet0/4 | 100 Mb/s | full | access | 1 | conectada | PC7 FastEthernet0 |
| Switch_03 | FastEthernet0/5 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/6 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/7 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/8 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/9 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/10 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/11 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/12 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/13 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/14 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/15 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/16 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/17 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/18 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/19 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/20 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/21 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/22 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/23 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | FastEthernet0/24 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_03 | GigabitEthernet0/1 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_03 | GigabitEthernet0/2 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/1 | 100 Mb/s | full | access | 1 | conectada | Router3 GigabitEthernet0/0 |
| Switch_04 | FastEthernet0/2 | 100 Mb/s | full | access | 1 | conectada | PC4 FastEthernet0 |
| Switch_04 | FastEthernet0/3 | 100 Mb/s | full | access | 1 | conectada | WEB Server_4 FastEthernet0 |
| Switch_04 | FastEthernet0/4 | 100 Mb/s | full | access | 1 | conectada | PC5 FastEthernet0 |
| Switch_04 | FastEthernet0/5 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/6 | 100 Mb/s | full | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/7 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/8 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/9 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/10 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/11 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/12 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/13 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/14 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/15 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/16 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/17 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/18 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/19 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/20 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/21 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/22 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/23 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | FastEthernet0/24 | 100 Mb/s | half | access | 1 | sem cabo | — |
| Switch_04 | GigabitEthernet0/1 | 1 Gb/s | half | access | 1 | sem cabo | — |
| Switch_04 | GigabitEthernet0/2 | 1 Gb/s | half | access | 1 | sem cabo | — |

### Hosts

_IP vazio com endereçamento DHCP: a concessão não é salva no .pkt._

| Dispositivo | Tipo | Interface | Endereçamento | Gateway | DNS | Rede | Conectado a |
|---|---|---|---|---|---|---|---|
| DNS-WEB Server_1 | Servidor | FastEthernet0 | 192.168.0.1/24 | 192.168.0.254 | 192.168.0.1 | 192.168.0.0/24 | Switch_01 FastEthernet0/2 |
| FTP-WEB Server_2 | Servidor | FastEthernet0 | 172.16.0.3/16 | 172.16.255.254 | 192.168.0.1 | 172.16.0.0/16 | Switch_02 FastEthernet0/3 |
| Laptop0 | Laptop | FastEthernet0 | DHCP | — | — | — | Switch_01 Console |
| Laptop1 | Laptop | FastEthernet0 | DHCP | — | — | — | Switch_02 Console |
| Laptop2 | Laptop | FastEthernet0 | DHCP | — | — | — | Router1 Console |
| Laptop3 | Laptop | Wireless0 | DHCP | 192.168.0.254 | 192.168.0.1 | 192.168.0.0/24 (inferida) | — |
| Laptop4 | Laptop | Wireless0 | DHCP | 172.16.255.254 | 192.168.0.1 | 172.16.0.0/16 (inferida) | — |
| NTP-WEB Server_3 | Servidor | FastEthernet0 | 172.26.0.3/16 | 172.26.255.254 | 192.168.0.1 | 172.26.0.0/16 | Switch_03 FastEthernet0/3 |
| PC0 | PC | FastEthernet0 | 192.168.0.3/24 | 192.168.0.254 | 192.168.0.1 | 192.168.0.0/24 | Switch_01 FastEthernet0/4 |
| PC1 | PC | FastEthernet0 | 192.168.0.2/24 | 192.168.0.254 | 192.168.0.1 | 192.168.0.0/24 | Switch_01 FastEthernet0/3 |
| PC2 | PC | FastEthernet0 | 172.16.0.1/16 | 172.16.255.254 | 192.168.0.1 | 172.16.0.0/16 | Switch_02 FastEthernet0/2 |
| PC3 | PC | FastEthernet0 | 172.16.0.2/16 | 172.16.255.254 | 192.168.0.1 | 172.16.0.0/16 | Switch_02 FastEthernet0/4 |
| PC4 | PC | FastEthernet0 | 192.168.10.2/24 | 192.168.10.254 | 192.168.0.1 | 192.168.10.0/24 | Switch_04 FastEthernet0/2 |
| PC5 | PC | FastEthernet0 | 192.168.10.1/24 | 192.168.10.254 | 192.168.0.1 | 192.168.10.0/24 | Switch_04 FastEthernet0/4 |
| PC6 | PC | FastEthernet0 | 172.26.0.2/16 | 172.26.255.254 | 192.168.0.1 | 172.26.0.0/16 | Switch_03 FastEthernet0/2 |
| PC7 | PC | FastEthernet0 | 172.26.0.1/16 | 172.26.255.254 | 192.168.0.1 | 172.26.0.0/16 | Switch_03 FastEthernet0/4 |
| Tablet PC0 | TabletPC | Wireless0 | DHCP | 192.168.0.254 | 192.168.0.1 | 192.168.0.0/24 (inferida) | — |
| Tablet PC1 | TabletPC | Wireless0 | DHCP | 172.16.255.254 | 192.168.0.1 | 172.16.0.0/16 (inferida) | — |
| WEB Server_4 | Servidor | FastEthernet0 | 192.168.10.3/24 | 192.168.10.254 | 192.168.0.1 | 192.168.10.0/24 | Switch_04 FastEthernet0/3 |

### Enlaces

| # | Dispositivo A | Porta A | Dispositivo B | Porta B | Cabo |
|---|---|---|---|---|---|
| 1 | Router1 | GigabitEthernet0/0/0 | Router2 | GigabitEthernet0/0/0 | eMultiMode |
| 2 | Router2 | GigabitEthernet0/1/0 | Router3 | GigabitEthernet0/0/0 | eMultiMode |
| 3 | Router3 | GigabitEthernet0/1/0 | Router1 | GigabitEthernet0/1/0 | eMultiMode |
| 4 | Router1 | GigabitEthernet0/0 | Switch_01 | FastEthernet0/1 | Direto |
| 5 | DNS-WEB Server_1 | FastEthernet0 | Switch_01 | FastEthernet0/2 | Direto |
| 6 | PC1 | FastEthernet0 | Switch_01 | FastEthernet0/3 | Direto |
| 7 | PC0 | FastEthernet0 | Switch_01 | FastEthernet0/4 | Direto |
| 8 | Access Point0 | Port 0 | Switch_01 | FastEthernet0/5 | Direto |
| 9 | Laptop0 | FastEthernet0 | Switch_01 | Console | eRollOver |
| 10 | Laptop2 | FastEthernet0 | Router1 | Console | eRollOver |
| 11 | Router2 | GigabitEthernet0/0 | Switch_02 | FastEthernet0/1 | Direto |
| 12 | PC2 | FastEthernet0 | Switch_02 | FastEthernet0/2 | Direto |
| 13 | FTP-WEB Server_2 | FastEthernet0 | Switch_02 | FastEthernet0/3 | Direto |
| 14 | PC3 | FastEthernet0 | Switch_02 | FastEthernet0/4 | Direto |
| 15 | Access Point1 | Port 0 | Switch_02 | FastEthernet0/5 | Direto |
| 16 | Laptop1 | FastEthernet0 | Switch_02 | Console | eRollOver |
| 17 | Router3 | GigabitEthernet0/0 | Switch_04 | FastEthernet0/1 | Direto |
| 18 | PC4 | FastEthernet0 | Switch_04 | FastEthernet0/2 | Direto |
| 19 | WEB Server_4 | FastEthernet0 | Switch_04 | FastEthernet0/3 | Direto |
| 20 | PC5 | FastEthernet0 | Switch_04 | FastEthernet0/4 | Direto |
| 21 | Router3 | GigabitEthernet0/1 | Switch_03 | FastEthernet0/1 | Direto |
| 22 | PC6 | FastEthernet0 | Switch_03 | FastEthernet0/2 | Direto |
| 23 | NTP-WEB Server_3 | FastEthernet0 | Switch_03 | FastEthernet0/3 | Direto |
| 24 | PC7 | FastEthernet0 | Switch_03 | FastEthernet0/4 | Direto |

### Sub-redes

| Rede | Máscara | Faixa de hosts | Interfaces (dispositivo interface – IP) |
|---|---|---|---|
| 20.0.0.0/8 | 255.0.0.0 | 20.0.0.1 – 20.255.255.254 | Router2 Gi0/1/0 – 20.0.0.1; Router3 Gi0/0/0 – 20.0.0.2 |
| 30.0.0.0/8 | 255.0.0.0 | 30.0.0.1 – 30.255.255.254 | Router1 Gi0/1/0 – 30.0.0.2; Router3 Gi0/1/0 – 30.0.0.1 |
| 40.0.0.0/8 | 255.0.0.0 | 40.0.0.1 – 40.255.255.254 | Router1 Gi0/0/0 – 40.0.0.1; Router2 Gi0/0/0 – 40.0.0.2 |
| 172.16.0.0/16 | 255.255.0.0 | 172.16.0.1 – 172.16.255.254 | Router2 Gi0/0 – 172.16.255.254; Switch_02 Vlan1 – 172.16.255.200 |
| 172.26.0.0/16 | 255.255.0.0 | 172.26.0.1 – 172.26.255.254 | Router3 Gi0/1 – 172.26.255.254; Switch_03 Vlan1 – 172.26.255.200 |
| 192.168.0.0/24 | 255.255.255.0 | 192.168.0.1 – 192.168.0.254 | Router1 Gi0/0 – 192.168.0.254; Switch_01 Vlan1 – 192.168.0.200 |
| 192.168.10.0/24 | 255.255.255.0 | 192.168.10.1 – 192.168.10.254 | Router3 Gi0/0 – 192.168.10.254; Switch_04 Vlan1 – 192.168.10.200 |

### VLANs

_Portas em shutdown e trunks não entram na lista de portas access._

| Switch | VLAN | Nome | Portas access |
|---|---|---|---|
| Switch_01 | 1 | default | Fa0/1, Fa0/2, Fa0/3, Fa0/4, Fa0/5, Fa0/6, Fa0/7, Fa0/8, Fa0/9, Fa0/10, Fa0/11, Fa0/12, Fa0/13, Fa0/14, Fa0/15, Fa0/16, Fa0/17, Fa0/18, Fa0/19, Fa0/20, Fa0/21, Fa0/22, Fa0/23, Fa0/24, Gi0/1, Gi0/2 |
| Switch_02 | 1 | default | Fa0/1, Fa0/2, Fa0/3, Fa0/4, Fa0/5, Fa0/6, Fa0/7, Fa0/8, Fa0/9, Fa0/10, Fa0/11, Fa0/12, Fa0/13, Fa0/14, Fa0/15, Fa0/16, Fa0/17, Fa0/18, Fa0/19, Fa0/20, Fa0/21, Fa0/22, Fa0/23, Fa0/24, Gi0/1, Gi0/2 |
| Switch_03 | 1 | default | Fa0/1, Fa0/2, Fa0/3, Fa0/4, Fa0/5, Fa0/6, Fa0/7, Fa0/8, Fa0/9, Fa0/10, Fa0/11, Fa0/12, Fa0/13, Fa0/14, Fa0/15, Fa0/16, Fa0/17, Fa0/18, Fa0/19, Fa0/20, Fa0/21, Fa0/22, Fa0/23, Fa0/24, Gi0/1, Gi0/2 |
| Switch_04 | 1 | default | Fa0/1, Fa0/2, Fa0/3, Fa0/4, Fa0/5, Fa0/6, Fa0/7, Fa0/8, Fa0/9, Fa0/10, Fa0/11, Fa0/12, Fa0/13, Fa0/14, Fa0/15, Fa0/16, Fa0/17, Fa0/18, Fa0/19, Fa0/20, Fa0/21, Fa0/22, Fa0/23, Fa0/24, Gi0/1, Gi0/2 |

### Protocolos de roteamento

| Dispositivo | Protocolo | Router-ID | Redes anunciadas | Interfaces passivas |
|---|---|---|---|---|
| Router1 | ospf 1 | 1.1.1.1 | 192.168.0.0/24 (área 0); 40.0.0.0/8 (área 0); 30.0.0.0/8 (área 0) | Gi0/0 |
| Router2 | ospf 1 | 2.2.2.2 | 172.16.0.0/16 (área 0); 40.0.0.0/8 (área 0); 20.0.0.0/8 (área 0) | Gi0/0 |
| Router3 | ospf 1 | 3.3.3.3 | 192.168.10.0/24 (área 0); 172.26.0.0/16 (área 0); 20.0.0.0/8 (área 0); 30.0.0.0/8 (área 0) | Gi0/0, Gi0/1 |

### Pools DHCP (roteadores)

| Dispositivo | Pool | Rede / máscara | Gateway | DNS | Endereços excluídos |
|---|---|---|---|---|---|
| Router1 | REDE_AMARELA | 192.168.0.0 / 255.255.255.0 | 192.168.0.254 | 192.168.0.1 | 192.168.0.1 – 192.168.0.10; 192.168.0.200; 192.168.0.254 |
| Router2 | REDE_LILAS | 172.16.0.0 / 255.255.0.0 | 172.16.255.254 | 192.168.0.1 | 172.16.0.1 – 172.16.0.10; 172.16.255.200; 172.16.255.254 |
| Router3 | REDE_VERDE | 192.168.10.0 / 255.255.255.0 | 192.168.10.254 | 192.168.0.1 | 192.168.10.1 – 192.168.10.10; 192.168.10.200; 192.168.10.254; 172.26.0.1 – 172.26.0.10; 172.26.255.200; 172.26.255.254 |
| Router3 | REDE_VERMELHA | 172.26.0.0 / 255.255.0.0 | 172.26.255.254 | 192.168.0.1 | 192.168.10.1 – 192.168.10.10; 192.168.10.200; 192.168.10.254; 172.26.0.1 – 172.26.0.10; 172.26.255.200; 172.26.255.254 |
