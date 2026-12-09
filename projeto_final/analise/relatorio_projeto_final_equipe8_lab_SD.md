# Auditoria Integral — Projeto Final (Aprendizado Federado em Planta Industrial)

- **Gerado em:** 2026-12-09 10:44
- **Fonte da Verdade:** `projeto_final/packet_tracer/projeto_final_equipe_08_Lab_SD.pkt` (Packet Tracer `9.0.1.0858`)
- **Dispositivos ativos:** 107 (+1 Power Distribution Device = 108 nós XML)
- **Enlaces totais:** 95

## 1. Resumo da Auditoria Estática

| Verificação | Evidência Extraída | Status |
|---|---|---|
| Unicidade de hostnames | 107 dispositivos ativos (+1 PDD = 108 nós) | **APROVADO** |
| Unicidade de endereços IPv4 estáticos | 69 endereços IPv4 únicos configurados | **APROVADO** |
| Coerência de IP, máscara e gateway | 38 hosts estáticos verificados (SBC, MCU, PC, Laptop, Server, Printer) | **APROVADO** |
| Conectividade da malha OSPF (Área 0) | 9/9 roteadores alcançáveis via 11 enlaces /30 | **APROVADO** |
| Pools DHCP (.100+) e cobertura Wi-Fi | 7 pools DHCP (exclusão .1–.99), 7 APs e 14 smartphones | **APROVADO** |
| Integridade física dos enlaces | 95 enlaces totais (95 funcionais) | **APROVADO** |
| Paridade dos scripts Python embarcados | 1 SBC-Central + 6/6 SBC-Edge + 6/6 MCUs (6 sementes distintas) | **APROVADO** |

## 2. Inventário Completo dos 107 Dispositivos

| # | Nome | Tipo | Modelo | IPv4 | Gateway | DHCP | Coordenadas (X, Y) |
|---|---|---|---|---|---|---|---|
| 1 | `AP-Admin` | AccessPoint | AccessPoint | `—` | `—` | Não | (1090, 1610) |
| 2 | `AP-Leste` | AccessPoint | AccessPoint | `—` | `—` | Não | (2174, 2110) |
| 3 | `AP-Nordeste` | AccessPoint | AccessPoint | `—` | `—` | Não | (2174, 890) |
| 4 | `AP-Norte` | AccessPoint | AccessPoint | `—` | `—` | Não | (1274, 890) |
| 5 | `AP-Oeste` | AccessPoint | AccessPoint | `—` | `—` | Não | (374, 890) |
| 6 | `AP-Sudoeste` | AccessPoint | AccessPoint | `—` | `—` | Não | (374, 2110) |
| 7 | `AP-Sul` | AccessPoint | AccessPoint | `—` | `—` | Não | (1274, 2110) |
| 8 | `Laptop-Admin-1` | Laptop | Laptop-PT | `192.168.100.41/24` | `192.168.100.1` | Não | (570, 1610) |
| 9 | `Laptop-Admin-2` | Laptop | Laptop-PT | `192.168.100.42/24` | `192.168.100.1` | Não | (700, 1610) |
| 10 | `Laptop-Eng-1` | Laptop | Laptop-PT | `192.168.110.41/24` | `192.168.110.1` | Não | (1974, 1610) |
| 11 | `Laptop-Eng-2` | Laptop | Laptop-PT | `192.168.110.42/24` | `192.168.110.1` | Não | (2104, 1610) |
| 12 | `MCU-Leste` | MCU | MCU-PT | `192.168.30.10/24` | `192.168.30.1` | Não | (2430, 2225) |
| 13 | `MCU-Nordeste` | MCU | MCU-PT | `192.168.50.10/24` | `192.168.50.1` | Não | (2430, 775) |
| 14 | `MCU-Norte` | MCU | MCU-PT | `192.168.10.10/24` | `192.168.10.1` | Não | (1530, 775) |
| 15 | `MCU-Oeste` | MCU | MCU-PT | `192.168.40.10/24` | `192.168.40.1` | Não | (630, 775) |
| 16 | `MCU-Sudoeste` | MCU | MCU-PT | `192.168.60.10/24` | `192.168.60.1` | Não | (630, 2225) |
| 17 | `MCU-Sul` | MCU | MCU-PT | `192.168.20.10/24` | `192.168.20.1` | Não | (1530, 2225) |
| 18 | `Pot-Corrente-Leste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2625, 2225) |
| 19 | `Pot-Corrente-Nordeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2625, 775) |
| 20 | `Pot-Corrente-Norte` | MCUComponent | Potentiometer | `—` | `—` | Não | (1725, 775) |
| 21 | `Pot-Corrente-Oeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (825, 775) |
| 22 | `Pot-Corrente-Sudoeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (825, 2225) |
| 23 | `Pot-Corrente-Sul` | MCUComponent | Potentiometer | `—` | `—` | Não | (1725, 2225) |
| 24 | `Pot-Pressao-Leste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2575, 2335) |
| 25 | `Pot-Pressao-Nordeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2575, 665) |
| 26 | `Pot-Pressao-Norte` | MCUComponent | Potentiometer | `—` | `—` | Não | (1675, 665) |
| 27 | `Pot-Pressao-Oeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (775, 665) |
| 28 | `Pot-Pressao-Sudoeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (775, 2335) |
| 29 | `Pot-Pressao-Sul` | MCUComponent | Potentiometer | `—` | `—` | Não | (1675, 2335) |
| 30 | `Pot-Temperatura-Leste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2350, 2335) |
| 31 | `Pot-Temperatura-Nordeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2350, 665) |
| 32 | `Pot-Temperatura-Norte` | MCUComponent | Potentiometer | `—` | `—` | Não | (1450, 665) |
| 33 | `Pot-Temperatura-Oeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (550, 665) |
| 34 | `Pot-Temperatura-Sudoeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (550, 2335) |
| 35 | `Pot-Temperatura-Sul` | MCUComponent | Potentiometer | `—` | `—` | Não | (1450, 2335) |
| 36 | `Pot-Vibracao-Leste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2470, 2400) |
| 37 | `Pot-Vibracao-Nordeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (2470, 600) |
| 38 | `Pot-Vibracao-Norte` | MCUComponent | Potentiometer | `—` | `—` | Não | (1570, 600) |
| 39 | `Pot-Vibracao-Oeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (670, 600) |
| 40 | `Pot-Vibracao-Sudoeste` | MCUComponent | Potentiometer | `—` | `—` | Não | (670, 2400) |
| 41 | `Pot-Vibracao-Sul` | MCUComponent | Potentiometer | `—` | `—` | Não | (1570, 2400) |
| 42 | `Sirene-Leste` | MCUComponent | Siren | `—` | `—` | Sim | (2620, 2110) |
| 43 | `Sirene-Nordeste` | MCUComponent | Siren | `—` | `—` | Sim | (2620, 890) |
| 44 | `Sirene-Norte` | MCUComponent | Siren | `—` | `—` | Sim | (1720, 890) |
| 45 | `Sirene-Oeste` | MCUComponent | Siren | `—` | `—` | Sim | (820, 890) |
| 46 | `Sirene-Sudoeste` | MCUComponent | Siren | `—` | `—` | Sim | (820, 2110) |
| 47 | `Sirene-Sul` | MCUComponent | Siren | `—` | `—` | Sim | (1720, 2110) |
| 48 | `PC-Admin-1` | Pc | PC-PT | `192.168.100.31/24` | `192.168.100.1` | Não | (634, 1410) |
| 49 | `PC-Admin-2` | Pc | PC-PT | `192.168.100.32/24` | `192.168.100.1` | Não | (764, 1410) |
| 50 | `PC-Admin-3` | Pc | PC-PT | `192.168.100.33/24` | `192.168.100.1` | Não | (894, 1410) |
| 51 | `PC-Admin-4` | Pc | PC-PT | `192.168.100.34/24` | `192.168.100.1` | Não | (1024, 1410) |
| 52 | `PC-Eng-1` | Pc | PC-PT | `192.168.110.31/24` | `192.168.110.1` | Não | (1974, 1410) |
| 53 | `PC-Eng-2` | Pc | PC-PT | `192.168.110.32/24` | `192.168.110.1` | Não | (2104, 1410) |
| 54 | `PC-Eng-3` | Pc | PC-PT | `192.168.110.33/24` | `192.168.110.1` | Não | (2234, 1410) |
| 55 | `PC-Eng-4` | Pc | PC-PT | `192.168.110.34/24` | `192.168.110.1` | Não | (2364, 1410) |
| 56 | `PC-IHM-Leste` | Pc | PC-PT | `192.168.30.20/24` | `192.168.30.1` | Não | (2324, 2110) |
| 57 | `PC-IHM-Nordeste` | Pc | PC-PT | `192.168.50.20/24` | `192.168.50.1` | Não | (2324, 890) |
| 58 | `PC-IHM-Norte` | Pc | PC-PT | `192.168.10.20/24` | `192.168.10.1` | Não | (1424, 890) |
| 59 | `PC-IHM-Oeste` | Pc | PC-PT | `192.168.40.20/24` | `192.168.40.1` | Não | (524, 890) |
| 60 | `PC-IHM-Sudoeste` | Pc | PC-PT | `192.168.60.20/24` | `192.168.60.1` | Não | (524, 2110) |
| 61 | `PC-IHM-Sul` | Pc | PC-PT | `192.168.20.20/24` | `192.168.20.1` | Não | (1424, 2110) |
| 62 | `PC-Monitor` | Pc | PC-PT | `10.0.0.20/24` | `10.0.0.1` | Não | (1434, 1560) |
| 63 | `PC-Operador` | Pc | PC-PT | `10.0.0.21/24` | `10.0.0.1` | Não | (1564, 1560) |
| 64 | `Smartphone-Admin-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (959, 1710) |
| 65 | `Smartphone-Admin-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (1089, 1710) |
| 66 | `Smartphone-Leste-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (2174, 2215) |
| 67 | `Smartphone-Leste-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (2174, 2320) |
| 68 | `Smartphone-Nordeste-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (2174, 785) |
| 69 | `Smartphone-Nordeste-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (2174, 680) |
| 70 | `Smartphone-Norte-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (1274, 785) |
| 71 | `Smartphone-Norte-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (1274, 680) |
| 72 | `Smartphone-Oeste-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (374, 785) |
| 73 | `Smartphone-Oeste-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (374, 680) |
| 74 | `Smartphone-Sudoeste-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (374, 2215) |
| 75 | `Smartphone-Sudoeste-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (374, 2320) |
| 76 | `Smartphone-Sul-1` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (1274, 2215) |
| 77 | `Smartphone-Sul-2` | Pda | SMARTPHONE-PT | `—` | `—` | Sim | (1274, 2320) |
| 78 | `Printer-Admin` | Printer | Printer-PT | `192.168.100.20/24` | `192.168.100.1` | Não | (830, 1610) |
| 79 | `Printer-Eng` | Printer | Printer-PT | `192.168.110.20/24` | `192.168.110.1` | Não | (2234, 1610) |
| 80 | `Router-Admin` | Router | Router-PT-Empty | `Gi0/0=192.168.100.1/24, Gi1/0=172.16.0.30/30, Gi2/0=172.16.0.37/30` | `—` | Não | (830, 1295) |
| 81 | `Router-Cloud` | Router | Router-PT-Empty | `Gi0/0=10.0.0.1/24, Gi1/0=172.16.0.26/30, Gi2/0=172.16.0.29/30, Gi3/0=172.16.0.33/30` | `—` | Não | (1500, 1295) |
| 82 | `Router-Eng` | Router | Router-PT-Empty | `Gi0/0=192.168.110.1/24, Gi1/0=172.16.0.34/30, Gi2/0=172.16.0.41/30` | `—` | Não | (2170, 1295) |
| 83 | `Router-Leste` | Router | Router-PT-Empty | `Gi0/0=192.168.30.1/24, Gi1/0=172.16.0.14/30, Gi2/0=172.16.0.22/30` | `—` | Não | (2550, 1840) |
| 84 | `Router-Nordeste` | Router | Router-PT-Empty | `Gi0/0=192.168.50.1/24, Gi1/0=172.16.0.6/30, Gi2/0=172.16.0.21/30, Gi3/0=172.16.0.42/30` | `—` | Não | (2550, 1160) |
| 85 | `Router-Norte` | Router | Router-PT-Empty | `Gi0/0=192.168.10.1/24, Gi1/0=172.16.0.2/30, Gi2/0=172.16.0.5/30, Gi3/0=172.16.0.25/30` | `—` | Não | (1500, 1160) |
| 86 | `Router-Oeste` | Router | Router-PT-Empty | `Gi0/0=192.168.40.1/24, Gi1/0=172.16.0.1/30, Gi2/0=172.16.0.17/30, Gi3/0=172.16.0.38/30` | `—` | Não | (450, 1160) |
| 87 | `Router-Sudoeste` | Router | Router-PT-Empty | `Gi0/0=192.168.60.1/24, Gi1/0=172.16.0.9/30, Gi2/0=172.16.0.18/30` | `—` | Não | (450, 1840) |
| 88 | `Router-Sul` | Router | Router-PT-Empty | `Gi0/0=192.168.20.1/24, Gi1/0=172.16.0.10/30, Gi2/0=172.16.0.13/30` | `—` | Não | (1500, 1840) |
| 89 | `SBC-Central` | SBC | SBC-PT | `10.0.0.10/24` | `10.0.0.1` | Sim | (1305, 1560) |
| 90 | `SBC-Edge-Leste` | SBC | SBC-PT | `192.168.30.2/24` | `192.168.30.1` | Sim | (2490, 2110) |
| 91 | `SBC-Edge-Nordeste` | SBC | SBC-PT | `192.168.50.2/24` | `192.168.50.1` | Sim | (2490, 890) |
| 92 | `SBC-Edge-Norte` | SBC | SBC-PT | `192.168.10.2/24` | `192.168.10.1` | Sim | (1590, 890) |
| 93 | `SBC-Edge-Oeste` | SBC | SBC-PT | `192.168.40.2/24` | `192.168.40.1` | Sim | (690, 890) |
| 94 | `SBC-Edge-Sudoeste` | SBC | SBC-PT | `192.168.60.2/24` | `192.168.60.1` | Sim | (690, 2110) |
| 95 | `SBC-Edge-Sul` | SBC | SBC-PT | `192.168.20.2/24` | `192.168.20.1` | Sim | (1590, 2110) |
| 96 | `Server-Arquivos` | Server | Server-PT | `192.168.100.10/24` | `192.168.100.1` | Não | (960, 1610) |
| 97 | `Server-Manutencao` | Server | Server-PT | `192.168.110.10/24` | `192.168.110.1` | Não | (2364, 1610) |
| 98 | `Server-Web` | Server | Server-PT | `10.0.0.30/24` | `10.0.0.1` | Não | (1694, 1560) |
| 99 | `Switch-Admin` | Switch | 2960-24TT | `—` | `—` | Não | (830, 1510) |
| 100 | `Switch-Cloud` | Switch | 2960-24TT | `—` | `—` | Não | (1500, 1450) |
| 101 | `Switch-Eng` | Switch | 2960-24TT | `—` | `—` | Não | (2170, 1510) |
| 102 | `Switch-Leste` | Switch | 2960-24TT | `—` | `—` | Não | (2400, 1990) |
| 103 | `Switch-Nordeste` | Switch | 2960-24TT | `—` | `—` | Não | (2400, 1010) |
| 104 | `Switch-Norte` | Switch | 2960-24TT | `—` | `—` | Não | (1500, 1010) |
| 105 | `Switch-Oeste` | Switch | 2960-24TT | `—` | `—` | Não | (600, 1010) |
| 106 | `Switch-Sudoeste` | Switch | 2960-24TT | `—` | `—` | Não | (600, 1990) |
| 107 | `Switch-Sul` | Switch | 2960-24TT | `—` | `—` | Não | (1500, 1990) |

## 3. Enlaces WAN (/30) da Malha OSPF

| Sub-rede | Roteador A | Interface A | IP A | Roteador B | Interface B | IP B | Custo |
|---|---|---|---|---|---|---|---|
| `172.16.0.0/30` | `Router-Oeste` | GigabitEthernet1/0 | `172.16.0.1` | `Router-Norte` | GigabitEthernet1/0 | `172.16.0.2` | 1 |
| `172.16.0.4/30` | `Router-Norte` | GigabitEthernet2/0 | `172.16.0.5` | `Router-Nordeste` | GigabitEthernet1/0 | `172.16.0.6` | 1 |
| `172.16.0.8/30` | `Router-Sudoeste` | GigabitEthernet1/0 | `172.16.0.9` | `Router-Sul` | GigabitEthernet1/0 | `172.16.0.10` | 1 |
| `172.16.0.12/30` | `Router-Sul` | GigabitEthernet2/0 | `172.16.0.13` | `Router-Leste` | GigabitEthernet1/0 | `172.16.0.14` | 1 |
| `172.16.0.16/30` | `Router-Oeste` | GigabitEthernet2/0 | `172.16.0.17` | `Router-Sudoeste` | GigabitEthernet2/0 | `172.16.0.18` | 1 |
| `172.16.0.20/30` | `Router-Nordeste` | GigabitEthernet2/0 | `172.16.0.21` | `Router-Leste` | GigabitEthernet2/0 | `172.16.0.22` | 1 |
| `172.16.0.24/30` | `Router-Norte` | GigabitEthernet3/0 | `172.16.0.25` | `Router-Cloud` | GigabitEthernet1/0 | `172.16.0.26` | 1 |
| `172.16.0.28/30` | `Router-Cloud` | GigabitEthernet2/0 | `172.16.0.29` | `Router-Admin` | GigabitEthernet1/0 | `172.16.0.30` | 1 |
| `172.16.0.32/30` | `Router-Cloud` | GigabitEthernet3/0 | `172.16.0.33` | `Router-Eng` | GigabitEthernet1/0 | `172.16.0.34` | 1 |
| `172.16.0.36/30` | `Router-Admin` | GigabitEthernet2/0 | `172.16.0.37` | `Router-Oeste` | GigabitEthernet3/0 | `172.16.0.38` | 1 |
| `172.16.0.40/30` | `Router-Eng` | GigabitEthernet2/0 | `172.16.0.41` | `Router-Nordeste` | GigabitEthernet3/0 | `172.16.0.42` | 1 |

## 4. Mapeamento de Portas dos 9 Switches

### Switch-Admin (2960-24TT) — 10 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `PC-Admin-1` | Pc | `FastEthernet0` |
| `FastEthernet0/2` | `PC-Admin-2` | Pc | `FastEthernet0` |
| `FastEthernet0/3` | `PC-Admin-3` | Pc | `FastEthernet0` |
| `FastEthernet0/4` | `PC-Admin-4` | Pc | `FastEthernet0` |
| `FastEthernet0/5` | `Laptop-Admin-1` | Laptop | `FastEthernet0` |
| `FastEthernet0/6` | `Laptop-Admin-2` | Laptop | `FastEthernet0` |
| `FastEthernet0/7` | `Printer-Admin` | Printer | `FastEthernet0` |
| `FastEthernet0/8` | `Server-Arquivos` | Server | `FastEthernet0` |
| `FastEthernet0/9` | `AP-Admin` | AccessPoint | `Port 0` |
| `GigabitEthernet0/1` | `Router-Admin` | Router | `GigabitEthernet0/0` |

### Switch-Cloud (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Central` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `PC-Monitor` | Pc | `FastEthernet0` |
| `FastEthernet0/3` | `PC-Operador` | Pc | `FastEthernet0` |
| `FastEthernet0/4` | `Server-Web` | Server | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Cloud` | Router | `GigabitEthernet0/0` |

### Switch-Eng (2960-24TT) — 9 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `PC-Eng-1` | Pc | `FastEthernet0` |
| `FastEthernet0/2` | `PC-Eng-2` | Pc | `FastEthernet0` |
| `FastEthernet0/3` | `PC-Eng-3` | Pc | `FastEthernet0` |
| `FastEthernet0/4` | `PC-Eng-4` | Pc | `FastEthernet0` |
| `FastEthernet0/5` | `Laptop-Eng-1` | Laptop | `FastEthernet0` |
| `FastEthernet0/6` | `Laptop-Eng-2` | Laptop | `FastEthernet0` |
| `FastEthernet0/7` | `Printer-Eng` | Printer | `FastEthernet0` |
| `FastEthernet0/8` | `Server-Manutencao` | Server | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Eng` | Router | `GigabitEthernet0/0` |

### Switch-Leste (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Leste` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Leste` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Leste` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Leste` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Leste` | Router | `GigabitEthernet0/0` |

### Switch-Nordeste (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Nordeste` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Nordeste` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Nordeste` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Nordeste` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Nordeste` | Router | `GigabitEthernet0/0` |

### Switch-Norte (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Norte` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Norte` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Norte` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Norte` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Norte` | Router | `GigabitEthernet0/0` |

### Switch-Oeste (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Oeste` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Oeste` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Oeste` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Oeste` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Oeste` | Router | `GigabitEthernet0/0` |

### Switch-Sudoeste (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Sudoeste` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Sudoeste` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Sudoeste` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Sudoeste` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Sudoeste` | Router | `GigabitEthernet0/0` |

### Switch-Sul (2960-24TT) — 5 portas conectadas

| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |
|---|---|---|---|
| `FastEthernet0/1` | `SBC-Edge-Sul` | SBC | `FastEthernet0` |
| `FastEthernet0/2` | `MCU-Sul` | MCU | `FastEthernet0` |
| `FastEthernet0/3` | `AP-Sul` | AccessPoint | `Port 0` |
| `FastEthernet0/4` | `PC-IHM-Sul` | Pc | `FastEthernet0` |
| `GigabitEthernet0/1` | `Router-Sul` | Router | `GigabitEthernet0/0` |

## 5. Todos os 95 Enlaces do XML

| # | Origem | Porta Origem | Destino | Porta Destino | Funcional |
|---|---|---|---|---|---|
| 1 | `Router-Oeste` | `GigabitEthernet0/0` | `Switch-Oeste` | `GigabitEthernet0/1` | Sim |
| 2 | `SBC-Edge-Oeste` | `FastEthernet0` | `Switch-Oeste` | `FastEthernet0/1` | Sim |
| 3 | `MCU-Oeste` | `FastEthernet0` | `Switch-Oeste` | `FastEthernet0/2` | Sim |
| 4 | `AP-Oeste` | `Port 0` | `Switch-Oeste` | `FastEthernet0/3` | Sim |
| 5 | `PC-IHM-Oeste` | `FastEthernet0` | `Switch-Oeste` | `FastEthernet0/4` | Sim |
| 6 | `SBC-Edge-Oeste` | `D0` | `Sirene-Oeste` | `D0` | Sim |
| 7 | `MCU-Oeste` | `A0` | `Pot-Temperatura-Oeste` | `A0` | Sim |
| 8 | `MCU-Oeste` | `A1` | `Pot-Vibracao-Oeste` | `A0` | Sim |
| 9 | `MCU-Oeste` | `A2` | `Pot-Pressao-Oeste` | `A0` | Sim |
| 10 | `MCU-Oeste` | `A3` | `Pot-Corrente-Oeste` | `A0` | Sim |
| 11 | `Router-Norte` | `GigabitEthernet0/0` | `Switch-Norte` | `GigabitEthernet0/1` | Sim |
| 12 | `SBC-Edge-Norte` | `FastEthernet0` | `Switch-Norte` | `FastEthernet0/1` | Sim |
| 13 | `MCU-Norte` | `FastEthernet0` | `Switch-Norte` | `FastEthernet0/2` | Sim |
| 14 | `AP-Norte` | `Port 0` | `Switch-Norte` | `FastEthernet0/3` | Sim |
| 15 | `PC-IHM-Norte` | `FastEthernet0` | `Switch-Norte` | `FastEthernet0/4` | Sim |
| 16 | `SBC-Edge-Norte` | `D0` | `Sirene-Norte` | `D0` | Sim |
| 17 | `MCU-Norte` | `A0` | `Pot-Temperatura-Norte` | `A0` | Sim |
| 18 | `MCU-Norte` | `A1` | `Pot-Vibracao-Norte` | `A0` | Sim |
| 19 | `MCU-Norte` | `A2` | `Pot-Pressao-Norte` | `A0` | Sim |
| 20 | `MCU-Norte` | `A3` | `Pot-Corrente-Norte` | `A0` | Sim |
| 21 | `Router-Nordeste` | `GigabitEthernet0/0` | `Switch-Nordeste` | `GigabitEthernet0/1` | Sim |
| 22 | `SBC-Edge-Nordeste` | `FastEthernet0` | `Switch-Nordeste` | `FastEthernet0/1` | Sim |
| 23 | `MCU-Nordeste` | `FastEthernet0` | `Switch-Nordeste` | `FastEthernet0/2` | Sim |
| 24 | `AP-Nordeste` | `Port 0` | `Switch-Nordeste` | `FastEthernet0/3` | Sim |
| 25 | `PC-IHM-Nordeste` | `FastEthernet0` | `Switch-Nordeste` | `FastEthernet0/4` | Sim |
| 26 | `SBC-Edge-Nordeste` | `D0` | `Sirene-Nordeste` | `D0` | Sim |
| 27 | `MCU-Nordeste` | `A0` | `Pot-Temperatura-Nordeste` | `A0` | Sim |
| 28 | `MCU-Nordeste` | `A1` | `Pot-Vibracao-Nordeste` | `A0` | Sim |
| 29 | `MCU-Nordeste` | `A2` | `Pot-Pressao-Nordeste` | `A0` | Sim |
| 30 | `MCU-Nordeste` | `A3` | `Pot-Corrente-Nordeste` | `A0` | Sim |
| 31 | `Router-Sudoeste` | `GigabitEthernet0/0` | `Switch-Sudoeste` | `GigabitEthernet0/1` | Sim |
| 32 | `SBC-Edge-Sudoeste` | `FastEthernet0` | `Switch-Sudoeste` | `FastEthernet0/1` | Sim |
| 33 | `MCU-Sudoeste` | `FastEthernet0` | `Switch-Sudoeste` | `FastEthernet0/2` | Sim |
| 34 | `AP-Sudoeste` | `Port 0` | `Switch-Sudoeste` | `FastEthernet0/3` | Sim |
| 35 | `PC-IHM-Sudoeste` | `FastEthernet0` | `Switch-Sudoeste` | `FastEthernet0/4` | Sim |
| 36 | `SBC-Edge-Sudoeste` | `D0` | `Sirene-Sudoeste` | `D0` | Sim |
| 37 | `MCU-Sudoeste` | `A0` | `Pot-Temperatura-Sudoeste` | `A0` | Sim |
| 38 | `MCU-Sudoeste` | `A1` | `Pot-Vibracao-Sudoeste` | `A0` | Sim |
| 39 | `MCU-Sudoeste` | `A2` | `Pot-Pressao-Sudoeste` | `A0` | Sim |
| 40 | `MCU-Sudoeste` | `A3` | `Pot-Corrente-Sudoeste` | `A0` | Sim |
| 41 | `Router-Sul` | `GigabitEthernet0/0` | `Switch-Sul` | `GigabitEthernet0/1` | Sim |
| 42 | `SBC-Edge-Sul` | `FastEthernet0` | `Switch-Sul` | `FastEthernet0/1` | Sim |
| 43 | `MCU-Sul` | `FastEthernet0` | `Switch-Sul` | `FastEthernet0/2` | Sim |
| 44 | `AP-Sul` | `Port 0` | `Switch-Sul` | `FastEthernet0/3` | Sim |
| 45 | `PC-IHM-Sul` | `FastEthernet0` | `Switch-Sul` | `FastEthernet0/4` | Sim |
| 46 | `SBC-Edge-Sul` | `D0` | `Sirene-Sul` | `D0` | Sim |
| 47 | `MCU-Sul` | `A0` | `Pot-Temperatura-Sul` | `A0` | Sim |
| 48 | `MCU-Sul` | `A1` | `Pot-Vibracao-Sul` | `A0` | Sim |
| 49 | `MCU-Sul` | `A2` | `Pot-Pressao-Sul` | `A0` | Sim |
| 50 | `MCU-Sul` | `A3` | `Pot-Corrente-Sul` | `A0` | Sim |
| 51 | `Router-Leste` | `GigabitEthernet0/0` | `Switch-Leste` | `GigabitEthernet0/1` | Sim |
| 52 | `SBC-Edge-Leste` | `FastEthernet0` | `Switch-Leste` | `FastEthernet0/1` | Sim |
| 53 | `MCU-Leste` | `FastEthernet0` | `Switch-Leste` | `FastEthernet0/2` | Sim |
| 54 | `AP-Leste` | `Port 0` | `Switch-Leste` | `FastEthernet0/3` | Sim |
| 55 | `PC-IHM-Leste` | `FastEthernet0` | `Switch-Leste` | `FastEthernet0/4` | Sim |
| 56 | `SBC-Edge-Leste` | `D0` | `Sirene-Leste` | `D0` | Sim |
| 57 | `MCU-Leste` | `A0` | `Pot-Temperatura-Leste` | `A0` | Sim |
| 58 | `MCU-Leste` | `A1` | `Pot-Vibracao-Leste` | `A0` | Sim |
| 59 | `MCU-Leste` | `A2` | `Pot-Pressao-Leste` | `A0` | Sim |
| 60 | `MCU-Leste` | `A3` | `Pot-Corrente-Leste` | `A0` | Sim |
| 61 | `Router-Cloud` | `GigabitEthernet0/0` | `Switch-Cloud` | `GigabitEthernet0/1` | Sim |
| 62 | `SBC-Central` | `FastEthernet0` | `Switch-Cloud` | `FastEthernet0/1` | Sim |
| 63 | `PC-Monitor` | `FastEthernet0` | `Switch-Cloud` | `FastEthernet0/2` | Sim |
| 64 | `PC-Operador` | `FastEthernet0` | `Switch-Cloud` | `FastEthernet0/3` | Sim |
| 65 | `Server-Web` | `FastEthernet0` | `Switch-Cloud` | `FastEthernet0/4` | Sim |
| 66 | `Router-Admin` | `GigabitEthernet0/0` | `Switch-Admin` | `GigabitEthernet0/1` | Sim |
| 67 | `PC-Admin-1` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/1` | Sim |
| 68 | `PC-Admin-2` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/2` | Sim |
| 69 | `PC-Admin-3` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/3` | Sim |
| 70 | `PC-Admin-4` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/4` | Sim |
| 71 | `Laptop-Admin-1` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/5` | Sim |
| 72 | `Laptop-Admin-2` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/6` | Sim |
| 73 | `Printer-Admin` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/7` | Sim |
| 74 | `Server-Arquivos` | `FastEthernet0` | `Switch-Admin` | `FastEthernet0/8` | Sim |
| 75 | `AP-Admin` | `Port 0` | `Switch-Admin` | `FastEthernet0/9` | Sim |
| 76 | `Router-Eng` | `GigabitEthernet0/0` | `Switch-Eng` | `GigabitEthernet0/1` | Sim |
| 77 | `PC-Eng-1` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/1` | Sim |
| 78 | `PC-Eng-2` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/2` | Sim |
| 79 | `PC-Eng-3` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/3` | Sim |
| 80 | `PC-Eng-4` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/4` | Sim |
| 81 | `Laptop-Eng-1` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/5` | Sim |
| 82 | `Laptop-Eng-2` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/6` | Sim |
| 83 | `Printer-Eng` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/7` | Sim |
| 84 | `Server-Manutencao` | `FastEthernet0` | `Switch-Eng` | `FastEthernet0/8` | Sim |
| 85 | `Router-Oeste` | `GigabitEthernet1/0` | `Router-Norte` | `GigabitEthernet1/0` | Sim |
| 86 | `Router-Norte` | `GigabitEthernet2/0` | `Router-Nordeste` | `GigabitEthernet1/0` | Sim |
| 87 | `Router-Sudoeste` | `GigabitEthernet1/0` | `Router-Sul` | `GigabitEthernet1/0` | Sim |
| 88 | `Router-Sul` | `GigabitEthernet2/0` | `Router-Leste` | `GigabitEthernet1/0` | Sim |
| 89 | `Router-Oeste` | `GigabitEthernet2/0` | `Router-Sudoeste` | `GigabitEthernet2/0` | Sim |
| 90 | `Router-Nordeste` | `GigabitEthernet2/0` | `Router-Leste` | `GigabitEthernet2/0` | Sim |
| 91 | `Router-Norte` | `GigabitEthernet3/0` | `Router-Cloud` | `GigabitEthernet1/0` | Sim |
| 92 | `Router-Cloud` | `GigabitEthernet2/0` | `Router-Admin` | `GigabitEthernet1/0` | Sim |
| 93 | `Router-Cloud` | `GigabitEthernet3/0` | `Router-Eng` | `GigabitEthernet1/0` | Sim |
| 94 | `Router-Admin` | `GigabitEthernet2/0` | `Router-Oeste` | `GigabitEthernet3/0` | Sim |
| 95 | `Router-Eng` | `GigabitEthernet2/0` | `Router-Nordeste` | `GigabitEthernet3/0` | Sim |

## 6. RIB Completa (Dijkstra + ECMP) dos 9 Roteadores

### Router-Cloud (Router-ID `1.1.1.7`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `C` | `10.0.0.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `172.16.0.0/30` | `110/2` | `172.16.0.25` (Gi1/0) |
| `O` | `172.16.0.4/30` | `110/2` | `172.16.0.25` (Gi1/0) |
| `O` | `172.16.0.8/30` | `110/4` | `172.16.0.25` (Gi1/0); `172.16.0.30` (Gi2/0) |
| `O` | `172.16.0.12/30` | `110/4` | `172.16.0.25` (Gi1/0); `172.16.0.34` (Gi3/0) |
| `O` | `172.16.0.16/30` | `110/3` | `172.16.0.25` (Gi1/0); `172.16.0.30` (Gi2/0) |
| `O` | `172.16.0.20/30` | `110/3` | `172.16.0.25` (Gi1/0); `172.16.0.34` (Gi3/0) |
| `C` | `172.16.0.24/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `C` | `172.16.0.28/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `C` | `172.16.0.32/30` | `0/0` | `diretamente conectada` (Gi3/0) |
| `O` | `172.16.0.36/30` | `110/2` | `172.16.0.30` (Gi2/0) |
| `O` | `172.16.0.40/30` | `110/2` | `172.16.0.34` (Gi3/0) |
| `O` | `192.168.10.0/24` | `110/2` | `172.16.0.25` (Gi1/0) |
| `O` | `192.168.20.0/24` | `110/5` | `172.16.0.25` (Gi1/0); `172.16.0.30` (Gi2/0); `172.16.0.34` (Gi3/0) |
| `O` | `192.168.30.0/24` | `110/4` | `172.16.0.25` (Gi1/0); `172.16.0.34` (Gi3/0) |
| `O` | `192.168.40.0/24` | `110/3` | `172.16.0.25` (Gi1/0); `172.16.0.30` (Gi2/0) |
| `O` | `192.168.50.0/24` | `110/3` | `172.16.0.25` (Gi1/0); `172.16.0.34` (Gi3/0) |
| `O` | `192.168.60.0/24` | `110/4` | `172.16.0.25` (Gi1/0); `172.16.0.30` (Gi2/0) |
| `O` | `192.168.100.0/24` | `110/2` | `172.16.0.30` (Gi2/0) |
| `O` | `192.168.110.0/24` | `110/2` | `172.16.0.34` (Gi3/0) |

### Router-Norte (Router-ID `1.1.1.2`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/2` | `172.16.0.26` (Gi3/0) |
| `C` | `172.16.0.0/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `C` | `172.16.0.4/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.8/30` | `110/3` | `172.16.0.1` (Gi1/0) |
| `O` | `172.16.0.12/30` | `110/3` | `172.16.0.6` (Gi2/0) |
| `O` | `172.16.0.16/30` | `110/2` | `172.16.0.1` (Gi1/0) |
| `O` | `172.16.0.20/30` | `110/2` | `172.16.0.6` (Gi2/0) |
| `C` | `172.16.0.24/30` | `0/0` | `diretamente conectada` (Gi3/0) |
| `O` | `172.16.0.28/30` | `110/2` | `172.16.0.26` (Gi3/0) |
| `O` | `172.16.0.32/30` | `110/2` | `172.16.0.26` (Gi3/0) |
| `O` | `172.16.0.36/30` | `110/2` | `172.16.0.1` (Gi1/0) |
| `O` | `172.16.0.40/30` | `110/2` | `172.16.0.6` (Gi2/0) |
| `C` | `192.168.10.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.20.0/24` | `110/4` | `172.16.0.1` (Gi1/0); `172.16.0.6` (Gi2/0) |
| `O` | `192.168.30.0/24` | `110/3` | `172.16.0.6` (Gi2/0) |
| `O` | `192.168.40.0/24` | `110/2` | `172.16.0.1` (Gi1/0) |
| `O` | `192.168.50.0/24` | `110/2` | `172.16.0.6` (Gi2/0) |
| `O` | `192.168.60.0/24` | `110/3` | `172.16.0.1` (Gi1/0) |
| `O` | `192.168.100.0/24` | `110/3` | `172.16.0.1` (Gi1/0); `172.16.0.26` (Gi3/0) |
| `O` | `192.168.110.0/24` | `110/3` | `172.16.0.6` (Gi2/0); `172.16.0.26` (Gi3/0) |

### Router-Oeste (Router-ID `1.1.1.1`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/3` | `172.16.0.2` (Gi1/0); `172.16.0.37` (Gi3/0) |
| `C` | `172.16.0.0/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.4/30` | `110/2` | `172.16.0.2` (Gi1/0) |
| `O` | `172.16.0.8/30` | `110/2` | `172.16.0.18` (Gi2/0) |
| `O` | `172.16.0.12/30` | `110/3` | `172.16.0.18` (Gi2/0) |
| `C` | `172.16.0.16/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.20/30` | `110/3` | `172.16.0.2` (Gi1/0) |
| `O` | `172.16.0.24/30` | `110/2` | `172.16.0.2` (Gi1/0) |
| `O` | `172.16.0.28/30` | `110/2` | `172.16.0.37` (Gi3/0) |
| `O` | `172.16.0.32/30` | `110/3` | `172.16.0.2` (Gi1/0); `172.16.0.37` (Gi3/0) |
| `C` | `172.16.0.36/30` | `0/0` | `diretamente conectada` (Gi3/0) |
| `O` | `172.16.0.40/30` | `110/3` | `172.16.0.2` (Gi1/0) |
| `O` | `192.168.10.0/24` | `110/2` | `172.16.0.2` (Gi1/0) |
| `O` | `192.168.20.0/24` | `110/3` | `172.16.0.18` (Gi2/0) |
| `O` | `192.168.30.0/24` | `110/4` | `172.16.0.2` (Gi1/0); `172.16.0.18` (Gi2/0) |
| `C` | `192.168.40.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.50.0/24` | `110/3` | `172.16.0.2` (Gi1/0) |
| `O` | `192.168.60.0/24` | `110/2` | `172.16.0.18` (Gi2/0) |
| `O` | `192.168.100.0/24` | `110/2` | `172.16.0.37` (Gi3/0) |
| `O` | `192.168.110.0/24` | `110/4` | `172.16.0.2` (Gi1/0); `172.16.0.37` (Gi3/0) |

### Router-Nordeste (Router-ID `1.1.1.3`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/3` | `172.16.0.5` (Gi1/0); `172.16.0.41` (Gi3/0) |
| `O` | `172.16.0.0/30` | `110/2` | `172.16.0.5` (Gi1/0) |
| `C` | `172.16.0.4/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.8/30` | `110/3` | `172.16.0.22` (Gi2/0) |
| `O` | `172.16.0.12/30` | `110/2` | `172.16.0.22` (Gi2/0) |
| `O` | `172.16.0.16/30` | `110/3` | `172.16.0.5` (Gi1/0) |
| `C` | `172.16.0.20/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.24/30` | `110/2` | `172.16.0.5` (Gi1/0) |
| `O` | `172.16.0.28/30` | `110/3` | `172.16.0.5` (Gi1/0); `172.16.0.41` (Gi3/0) |
| `O` | `172.16.0.32/30` | `110/2` | `172.16.0.41` (Gi3/0) |
| `O` | `172.16.0.36/30` | `110/3` | `172.16.0.5` (Gi1/0) |
| `C` | `172.16.0.40/30` | `0/0` | `diretamente conectada` (Gi3/0) |
| `O` | `192.168.10.0/24` | `110/2` | `172.16.0.5` (Gi1/0) |
| `O` | `192.168.20.0/24` | `110/3` | `172.16.0.22` (Gi2/0) |
| `O` | `192.168.30.0/24` | `110/2` | `172.16.0.22` (Gi2/0) |
| `O` | `192.168.40.0/24` | `110/3` | `172.16.0.5` (Gi1/0) |
| `C` | `192.168.50.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.60.0/24` | `110/4` | `172.16.0.5` (Gi1/0); `172.16.0.22` (Gi2/0) |
| `O` | `192.168.100.0/24` | `110/4` | `172.16.0.5` (Gi1/0); `172.16.0.41` (Gi3/0) |
| `O` | `192.168.110.0/24` | `110/2` | `172.16.0.41` (Gi3/0) |

### Router-Sudoeste (Router-ID `1.1.1.4`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/4` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.0/30` | `110/2` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.4/30` | `110/3` | `172.16.0.17` (Gi2/0) |
| `C` | `172.16.0.8/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.12/30` | `110/2` | `172.16.0.10` (Gi1/0) |
| `C` | `172.16.0.16/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.20/30` | `110/3` | `172.16.0.10` (Gi1/0) |
| `O` | `172.16.0.24/30` | `110/3` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.28/30` | `110/3` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.32/30` | `110/4` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.36/30` | `110/2` | `172.16.0.17` (Gi2/0) |
| `O` | `172.16.0.40/30` | `110/4` | `172.16.0.10` (Gi1/0); `172.16.0.17` (Gi2/0) |
| `O` | `192.168.10.0/24` | `110/3` | `172.16.0.17` (Gi2/0) |
| `O` | `192.168.20.0/24` | `110/2` | `172.16.0.10` (Gi1/0) |
| `O` | `192.168.30.0/24` | `110/3` | `172.16.0.10` (Gi1/0) |
| `O` | `192.168.40.0/24` | `110/2` | `172.16.0.17` (Gi2/0) |
| `O` | `192.168.50.0/24` | `110/4` | `172.16.0.10` (Gi1/0); `172.16.0.17` (Gi2/0) |
| `C` | `192.168.60.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.100.0/24` | `110/3` | `172.16.0.17` (Gi2/0) |
| `O` | `192.168.110.0/24` | `110/5` | `172.16.0.10` (Gi1/0); `172.16.0.17` (Gi2/0) |

### Router-Leste (Router-ID `1.1.1.6`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/4` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.0/30` | `110/3` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.4/30` | `110/2` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.8/30` | `110/2` | `172.16.0.13` (Gi1/0) |
| `C` | `172.16.0.12/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.16/30` | `110/3` | `172.16.0.13` (Gi1/0) |
| `C` | `172.16.0.20/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.24/30` | `110/3` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.28/30` | `110/4` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.32/30` | `110/3` | `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.36/30` | `110/4` | `172.16.0.13` (Gi1/0); `172.16.0.21` (Gi2/0) |
| `O` | `172.16.0.40/30` | `110/2` | `172.16.0.21` (Gi2/0) |
| `O` | `192.168.10.0/24` | `110/3` | `172.16.0.21` (Gi2/0) |
| `O` | `192.168.20.0/24` | `110/2` | `172.16.0.13` (Gi1/0) |
| `C` | `192.168.30.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.40.0/24` | `110/4` | `172.16.0.13` (Gi1/0); `172.16.0.21` (Gi2/0) |
| `O` | `192.168.50.0/24` | `110/2` | `172.16.0.21` (Gi2/0) |
| `O` | `192.168.60.0/24` | `110/3` | `172.16.0.13` (Gi1/0) |
| `O` | `192.168.100.0/24` | `110/5` | `172.16.0.13` (Gi1/0); `172.16.0.21` (Gi2/0) |
| `O` | `192.168.110.0/24` | `110/3` | `172.16.0.21` (Gi2/0) |

### Router-Sul (Router-ID `1.1.1.5`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/5` | `172.16.0.9` (Gi1/0); `172.16.0.14` (Gi2/0) |
| `O` | `172.16.0.0/30` | `110/3` | `172.16.0.9` (Gi1/0) |
| `O` | `172.16.0.4/30` | `110/3` | `172.16.0.14` (Gi2/0) |
| `C` | `172.16.0.8/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `C` | `172.16.0.12/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.16/30` | `110/2` | `172.16.0.9` (Gi1/0) |
| `O` | `172.16.0.20/30` | `110/2` | `172.16.0.14` (Gi2/0) |
| `O` | `172.16.0.24/30` | `110/4` | `172.16.0.9` (Gi1/0); `172.16.0.14` (Gi2/0) |
| `O` | `172.16.0.28/30` | `110/4` | `172.16.0.9` (Gi1/0) |
| `O` | `172.16.0.32/30` | `110/4` | `172.16.0.14` (Gi2/0) |
| `O` | `172.16.0.36/30` | `110/3` | `172.16.0.9` (Gi1/0) |
| `O` | `172.16.0.40/30` | `110/3` | `172.16.0.14` (Gi2/0) |
| `O` | `192.168.10.0/24` | `110/4` | `172.16.0.9` (Gi1/0); `172.16.0.14` (Gi2/0) |
| `C` | `192.168.20.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.30.0/24` | `110/2` | `172.16.0.14` (Gi2/0) |
| `O` | `192.168.40.0/24` | `110/3` | `172.16.0.9` (Gi1/0) |
| `O` | `192.168.50.0/24` | `110/3` | `172.16.0.14` (Gi2/0) |
| `O` | `192.168.60.0/24` | `110/2` | `172.16.0.9` (Gi1/0) |
| `O` | `192.168.100.0/24` | `110/4` | `172.16.0.9` (Gi1/0) |
| `O` | `192.168.110.0/24` | `110/4` | `172.16.0.14` (Gi2/0) |

### Router-Admin (Router-ID `1.1.1.8`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/2` | `172.16.0.29` (Gi1/0) |
| `O` | `172.16.0.0/30` | `110/2` | `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.4/30` | `110/3` | `172.16.0.29` (Gi1/0); `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.8/30` | `110/3` | `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.12/30` | `110/4` | `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.16/30` | `110/2` | `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.20/30` | `110/4` | `172.16.0.29` (Gi1/0); `172.16.0.38` (Gi2/0) |
| `O` | `172.16.0.24/30` | `110/2` | `172.16.0.29` (Gi1/0) |
| `C` | `172.16.0.28/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.32/30` | `110/2` | `172.16.0.29` (Gi1/0) |
| `C` | `172.16.0.36/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `172.16.0.40/30` | `110/3` | `172.16.0.29` (Gi1/0) |
| `O` | `192.168.10.0/24` | `110/3` | `172.16.0.29` (Gi1/0); `172.16.0.38` (Gi2/0) |
| `O` | `192.168.20.0/24` | `110/4` | `172.16.0.38` (Gi2/0) |
| `O` | `192.168.30.0/24` | `110/5` | `172.16.0.29` (Gi1/0); `172.16.0.38` (Gi2/0) |
| `O` | `192.168.40.0/24` | `110/2` | `172.16.0.38` (Gi2/0) |
| `O` | `192.168.50.0/24` | `110/4` | `172.16.0.29` (Gi1/0); `172.16.0.38` (Gi2/0) |
| `O` | `192.168.60.0/24` | `110/3` | `172.16.0.38` (Gi2/0) |
| `C` | `192.168.100.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |
| `O` | `192.168.110.0/24` | `110/3` | `172.16.0.29` (Gi1/0) |

### Router-Eng (Router-ID `1.1.1.9`)

| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |
|---|---|---|---|
| `O` | `10.0.0.0/24` | `110/2` | `172.16.0.33` (Gi1/0) |
| `O` | `172.16.0.0/30` | `110/3` | `172.16.0.33` (Gi1/0); `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.4/30` | `110/2` | `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.8/30` | `110/4` | `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.12/30` | `110/3` | `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.16/30` | `110/4` | `172.16.0.33` (Gi1/0); `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.20/30` | `110/2` | `172.16.0.42` (Gi2/0) |
| `O` | `172.16.0.24/30` | `110/2` | `172.16.0.33` (Gi1/0) |
| `O` | `172.16.0.28/30` | `110/2` | `172.16.0.33` (Gi1/0) |
| `C` | `172.16.0.32/30` | `0/0` | `diretamente conectada` (Gi1/0) |
| `O` | `172.16.0.36/30` | `110/3` | `172.16.0.33` (Gi1/0) |
| `C` | `172.16.0.40/30` | `0/0` | `diretamente conectada` (Gi2/0) |
| `O` | `192.168.10.0/24` | `110/3` | `172.16.0.33` (Gi1/0); `172.16.0.42` (Gi2/0) |
| `O` | `192.168.20.0/24` | `110/4` | `172.16.0.42` (Gi2/0) |
| `O` | `192.168.30.0/24` | `110/3` | `172.16.0.42` (Gi2/0) |
| `O` | `192.168.40.0/24` | `110/4` | `172.16.0.33` (Gi1/0); `172.16.0.42` (Gi2/0) |
| `O` | `192.168.50.0/24` | `110/2` | `172.16.0.42` (Gi2/0) |
| `O` | `192.168.60.0/24` | `110/5` | `172.16.0.33` (Gi1/0); `172.16.0.42` (Gi2/0) |
| `O` | `192.168.100.0/24` | `110/3` | `172.16.0.33` (Gi1/0) |
| `C` | `192.168.110.0/24` | `0/0` | `diretamente conectada` (Gi0/0) |

## 7. Running-Configs Completas dos 9 Roteadores

### Router-Cloud
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Cloud
!
!
!
!
!
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 10.0.0.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.26 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.29 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet3/0
 ip address 172.16.0.33 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.7
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 10.0.0.0 0.0.0.255 area 0
 network 172.16.0.24 0.0.0.3 area 0
 network 172.16.0.28 0.0.0.3 area 0
 network 172.16.0.32 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Norte
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Norte
!
!
!
!
ip dhcp excluded-address 192.168.10.1 192.168.10.99
!
ip dhcp pool LAN-NORTE
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.2 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.5 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet3/0
 ip address 172.16.0.25 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.2
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.10.0 0.0.0.255 area 0
 network 172.16.0.0 0.0.0.3 area 0
 network 172.16.0.4 0.0.0.3 area 0
 network 172.16.0.24 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Oeste
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Oeste
!
!
!
!
ip dhcp excluded-address 192.168.40.1 192.168.40.99
!
ip dhcp pool LAN-OESTE
 network 192.168.40.0 255.255.255.0
 default-router 192.168.40.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.40.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.1 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.17 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet3/0
 ip address 172.16.0.38 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.1
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.40.0 0.0.0.255 area 0
 network 172.16.0.0 0.0.0.3 area 0
 network 172.16.0.16 0.0.0.3 area 0
 network 172.16.0.36 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Nordeste
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Nordeste
!
!
!
!
ip dhcp excluded-address 192.168.50.1 192.168.50.99
!
ip dhcp pool LAN-NORDESTE
 network 192.168.50.0 255.255.255.0
 default-router 192.168.50.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.50.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.6 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.21 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet3/0
 ip address 172.16.0.42 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.3
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.50.0 0.0.0.255 area 0
 network 172.16.0.4 0.0.0.3 area 0
 network 172.16.0.20 0.0.0.3 area 0
 network 172.16.0.40 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Sudoeste
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Sudoeste
!
!
!
!
ip dhcp excluded-address 192.168.60.1 192.168.60.99
!
ip dhcp pool LAN-SUDOESTE
 network 192.168.60.0 255.255.255.0
 default-router 192.168.60.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.60.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.9 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.18 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.4
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.60.0 0.0.0.255 area 0
 network 172.16.0.8 0.0.0.3 area 0
 network 172.16.0.16 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Leste
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Leste
!
!
!
!
ip dhcp excluded-address 192.168.30.1 192.168.30.99
!
ip dhcp pool LAN-LESTE
 network 192.168.30.0 255.255.255.0
 default-router 192.168.30.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.30.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.14 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.22 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.6
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.30.0 0.0.0.255 area 0
 network 172.16.0.12 0.0.0.3 area 0
 network 172.16.0.20 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Sul
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Sul
!
!
!
!
ip dhcp excluded-address 192.168.20.1 192.168.20.99
!
ip dhcp pool LAN-SUL
 network 192.168.20.0 255.255.255.0
 default-router 192.168.20.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.20.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.10 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.13 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.5
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.20.0 0.0.0.255 area 0
 network 172.16.0.8 0.0.0.3 area 0
 network 172.16.0.12 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Admin
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Admin
!
!
!
!
ip dhcp excluded-address 192.168.100.1 192.168.100.99
!
ip dhcp pool LAN-ADMIN
 network 192.168.100.0 255.255.255.0
 default-router 192.168.100.1
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.100.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.30 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.37 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.8
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.100.0 0.0.0.255 area 0
 network 172.16.0.28 0.0.0.3 area 0
 network 172.16.0.36 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```

### Router-Eng
```text
!
version 12.2
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname Router-Eng
!
!
!
!
!
!
!
!
no ip cef
no ipv6 cef
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
!
interface GigabitEthernet0/0
 ip address 192.168.110.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet1/0
 ip address 172.16.0.34 255.255.255.252
 duplex auto
 speed auto
!
interface GigabitEthernet2/0
 ip address 172.16.0.41 255.255.255.252
 duplex auto
 speed auto
!
router ospf 1
 router-id 1.1.1.9
 log-adjacency-changes
 passive-interface GigabitEthernet0/0
 network 192.168.110.0 0.0.0.255 area 0
 network 172.16.0.32 0.0.0.3 area 0
 network 172.16.0.40 0.0.0.3 area 0
!
ip classless
!
ip flow-export version 9
!
!
!
!
!
!
!
!
line con 0
!
line aux 0
!
line vty 0 4
 login
!
!
!
end
```
