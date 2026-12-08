# Cenário final — Aprendizado Federado em uma planta industrial

Laboratório de Sistemas Distribuídos · UFPA 2026.4 · Equipe 8
Arquivo da topologia: `projeto_final_equipe8_lab_SD.pkt` (Cisco Packet Tracer 9.0.1).
Gerado por `ferramentas/gerar_projeto_final.py`; os códigos dos dispositivos estão em `scripts/`.

## 1. O que o cenário simula

Uma fábrica com **dois setores** (Norte e Sul) e uma **nuvem** (Cloud). Cada setor tem as mesmas
três zonas de produção — **Fornalha, Prensa e Resfriamento** — monitoradas por sensores de
temperatura, vibração, pressão e corrente. O objetivo é detectar **anomalias** (risco de falha)
em cada zona.

O ponto central é o **Aprendizado Federado (FedAvg)**, que é um sistema distribuído:

- Cada setor treina um modelo **localmente**, com os dados dele. Os dados brutos **nunca saem do setor**.
- Só os **pesos** do modelo sobem para o SBC-Central, que faz a média (ponderada pelo nº de amostras)
  e devolve o **modelo global**.
- A rede real entre os nós (roteamento, WAN, falhas de enlace) faz parte do experimento: o que
  chega ao Central, e quando, depende dela.

Em resumo, o cenário simula **(a)** a coleta de telemetria na borda, **(b)** o treino local e a
resposta imediata (sirene) sem depender da nuvem, **(c)** a agregação global por rodadas e
**(d)** a observação do sistema, em tempo real, por um PC e por smartphones.

## 2. Topologia

```
                         ┌─ WAN (lilás) ─┐
                         [ Router-Cloud ]  10.0.0.1
                        /  172.16.0.6      \  172.16.0.10
           172.16.0.8/30                      172.16.0.4/30
                      /                        \
         [ Router-Norte ]──── 172.16.0.0/30 ────[ Router-Sul ]
              │ 192.168.10.1                        │ 192.168.20.1
       [ Switch-Norte ]                      [ Switch-Sul ]
        │    │    │                           │    │    │
  SBC-Edge  MCU  AP-Norte               SBC-Edge  MCU  AP-Sul
   -Norte  -Norte (Wi-Fi FL-NORTE)       -Sul    -Sul  (Wi-Fi FL-SUL)

          [ Router-Cloud ] ── [ Switch-Cloud ] ──┬── SBC-Central  10.0.0.10
                                                 ├── PC-Monitor   10.0.0.20
                                                 └── Server-Web   10.0.0.30
```

Os três roteadores formam um **triângulo** (OSPF, área 0). Qualquer setor chega à Cloud por dois
caminhos: o direto e o que passa pelo outro setor.

## 3. As redes e as cores

No `.pkt`, cada rede é uma área colorida na área de trabalho lógica, com uma nota explicando o conteúdo.

| Cor | Rede | Máscara / gateway | Dispositivos |
|---|---|---|---|
| Azul | **Setor Norte** `192.168.10.0` | /24 · gw `.1` (Router-Norte) | SBC-Edge-Norte `.2`, MCU-Norte `.10`, AP-Norte (SSID `FL-NORTE`), 2 smartphones (DHCP `.100` em diante), sirene, 4 potenciômetros |
| Verde | **Setor Sul** `192.168.20.0` | /24 · gw `.1` (Router-Sul) | SBC-Edge-Sul `.2`, MCU-Sul `.10`, AP-Sul (SSID `FL-SUL`), 2 smartphones (DHCP `.100` em diante), sirene, 4 potenciômetros |
| Amarelo | **Cloud** `10.0.0.0` | /24 · gw `10.0.0.1` (Router-Cloud) | SBC-Central `.10`, PC-Monitor `.20`, Server-Web `.30` |
| Lilás | **WAN** `172.16.0.0` | 3 enlaces /30 | Só roteadores, sem hosts |

Enlaces WAN:

| Enlace | Sub-rede | Pontas |
|---|---|---|
| Norte ↔ Sul | `172.16.0.0/30` | `.1` Router-Norte · `.2` Router-Sul |
| Sul ↔ Cloud | `172.16.0.4/30` | `.5` Router-Sul · `.6` Router-Cloud |
| Norte ↔ Cloud | `172.16.0.8/30` | `.9` Router-Norte · `.10` Router-Cloud |

Os roteadores Norte e Sul também fazem **DHCP** (pool `.100` em diante; `.1`–`.99` ficam
reservados) para os smartphones. Os SBC e MCU usam IP estático.

## 4. Papel de cada dispositivo

| Dispositivo | O que faz |
|---|---|
| **MCU** (um por setor) | Gera 1 leitura por segundo, alternando as 3 zonas (cada zona a cada ~3 s). Cada leitura tem 4 sensores (0–100) com ruído determinístico, e em ~20 % das leituras injeta uma anomalia. Envia por **UDP 5001** ao SBC-Edge, junto com o rótulo (1 = anomalia). |
| **Potenciômetros A0–A3** | "Botões de estresse": somam até +40 à temperatura (A0), vibração (A1), pressão (A2) e corrente (A3). Em zero, o setor opera normalmente. |
| **SBC-Edge** (um por setor) | Guarda as últimas amostras, treina uma rede neural pequena (7 entradas → 6 neurônios tanh → 1 saída, 55 pesos) a cada 12 amostras novas e envia o `UPDATE` ao Central por **TCP 5000**. Aplica o modelo global recebido. **Aciona a sirene (D0)** quando o risco previsto passa de 70 %. |
| **SBC-Central** | Agrega os `UPDATE` com **FedAvg ponderado** por nº de amostras. Fecha a rodada com `QUORUM = 2` updates ou após `TIMEOUT_RODADA = 20 s` do primeiro. Descarta updates de rodada antiga. Avalia o modelo global num conjunto de teste fixo (90 amostras) e serve o **painel HTTP (porta 80)**, que se atualiza a cada 3 s. |
| **Server-Web** | Hospeda o site do projeto (arquitetura, zonas e um `iframe` com o painel ao vivo do Central). |
| **PC-Monitor e smartphones** | Monitoram: abrem `http://10.0.0.10` (painel) ou `http://10.0.0.30` (site). Os smartphones entram pelo Wi-Fi do setor. |

## 5. Fluxo de uma rodada

1. O MCU envia leituras ao SBC-Edge (UDP 5001).
2. O SBC-Edge prevê o risco de cada leitura (sirene se > 70 %) e, com 12 amostras novas, treina localmente.
3. O SBC-Edge envia `UPDATE;setor;rodada_base;n;pesos;perda;acc;riscos` ao Central (TCP 5000), atravessando o roteador do setor, a WAN e o Router-Cloud.
4. O Central fecha a rodada (2 updates ou 20 s), calcula a média ponderada e responde `GLOBAL;rodada;pesos`.
5. Os SBC-Edge aplicam o modelo global, e o ciclo recomeça.
6. O painel mostra rodada atual, estado de cada setor, perda e acurácia locais, acurácia do modelo global e histórico das últimas 10 rodadas.

### Gráficos do painel

O navegador do Packet Tracer não executa JavaScript nem SVG, então os gráficos são barras
horizontais em HTML puro (tabelas com `bgcolor`), redesenhadas a cada 3 s:

| Gráfico | Onde | O que mostra |
|---|---|---|
| Risco por zona | Tabela "Zonas de cada setor" | Uma barra por setor e zona, **verde** (< 40 %), **laranja** (40–70 %) ou **vermelha** (> 70 %, a mesma regra da sirene). |
| Acurácia local | Tabela "Clientes (SBC-Edge)" | Barra azul com a acurácia do último treino de cada setor. |
| Evolução por rodada | Tabela "Evolução por rodada" | Três barras por rodada: **perda global** (vermelha, escala relativa ao maior valor), **acurácia do modelo global** (azul) e **acurácia local média** (laranja). Dá para ver a convergência e comparar federado × local. |

O gráfico de evolução guarda só as últimas 10 rodadas (`HIST_MAX`).

## 6. Como demonstrar

| Ação | O que deve acontecer |
|---|---|
| Iniciar os scripts (Central, depois Edges e MCUs) e abrir o painel no PC-Monitor | Os setores passam de `AGUARDANDO` para `ONLINE`, a rodada incrementa e a acurácia do modelo global aparece no histórico. |
| Girar um potenciômetro de um setor | Os valores sobem, o risco da zona aumenta e a **sirene** daquele setor dispara acima de 70 %; o painel mostra `ALERTA`/`CRITICO`. |
| Desconectar o cabo de um setor (por exemplo, Router-Norte ↔ Switch-Norte) | Sem contato por 30 s, o painel marca o setor como `OFFLINE (Timeout)`. O outro setor continua, e as rodadas fecham por timeout (partição de rede). |
| Desconectar **um** enlace WAN (por exemplo, Norte ↔ Cloud) | O OSPF deve recalcular a rota pelo outro setor e o treino segue, só com mais saltos. |
| Abrir o site pelo smartphone (Wi-Fi `FL-NORTE` ou `FL-SUL`) | O smartphone recebe IP por DHCP e carrega `http://10.0.0.30` com o painel embutido. |

## 7. Limites e pontos a confirmar

- **Os scripts ainda não foram executados no simulador.** O código foi escrito para o subconjunto de Python do SBC/MCU do Packet Tracer, mas o comportamento descrito acima (rodadas, sirene, `OFFLINE`, painel) é o esperado, não o observado.
- O `.pkt` foi gerado por script e **ainda não foi aberto no Packet Tracer**. As áreas coloridas e as notas podem precisar de ajuste fino de posição.
- Os dados são sintéticos e **IID**: os dois setores têm o mesmo perfil de zonas. O cenário mostra o fluxo do FedAvg, não o efeito de dados heterogêneos.
- O painel não usa JavaScript (o navegador do PT não suporta): a atualização é feita por `<meta refresh>` a cada 3 s.
- Os gráficos de barras foram conferidos num navegador comum (Chrome), com os módulos do PT simulados. O navegador embutido do PT é mais limitado e pode desenhar as barras de forma um pouco diferente.
- O histórico de rodadas fica na memória do SBC-Central; reiniciar o SBC zera tudo.
- A falha de **um** enlace WAN depende da convergência do OSPF, que ainda não foi verificada no simulador.
- Evoluções planejadas (mais clientes, hierarquia, WAN desigual, ACLs) estão em `planejamento_rede_maior.md`.
