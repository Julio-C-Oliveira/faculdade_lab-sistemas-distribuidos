# Cenário final — Aprendizado Federado em uma planta industrial

Laboratório de Sistemas Distribuídos · UFPA 2026.4 · Equipe 8
Arquivo da topologia: `projeto_final_equipe8_lab_SD.pkt` (Cisco Packet Tracer 9.0.1).
Gerado por `ferramentas/gerar_projeto_final.py`; os códigos dos dispositivos estão em `scripts/`.
A versão anterior (2 setores, 29 dispositivos) está preservada em `v1_2setores/`.

## 1. O que o cenário simula

Uma fábrica com **seis setores de produção** (Norte, Sul, Leste, Oeste, Nordeste e Sudoeste), uma
**nuvem** (Cloud) e duas **redes de TI** (Administração e Engenharia/Manutenção), ligadas por uma
WAN em malha. Cada setor tem as mesmas três zonas de produção — **Fornalha, Prensa e Resfriamento** —
monitoradas por sensores de temperatura, vibração, pressão e corrente. O objetivo é detectar
**anomalias** (risco de falha) em cada zona.

O ponto central é o **Aprendizado Federado (FedAvg)**, que é um sistema distribuído:

- Cada setor treina um modelo **localmente**, com os dados dele. Os dados brutos **nunca saem do setor**.
- Só os **pesos** do modelo sobem para o SBC-Central, que faz a média (ponderada pelo nº de amostras)
  e devolve o **modelo global**.
- A rede real entre os nós (roteamento, WAN, falhas de enlace) faz parte do experimento: o que
  chega ao Central, e quando, depende dela. Os setores ficam a distâncias diferentes da Cloud
  (de 1 salto WAN, no Norte, a 4 saltos, no Sul), então os updates chegam em tempos diferentes.

Em resumo, o cenário simula **(a)** a coleta de telemetria na borda, **(b)** o treino local e a
resposta imediata (sirene) sem depender da nuvem, **(c)** a agregação global por rodadas e
**(d)** a observação do sistema, em tempo real, por PCs e smartphones, com redes de TI
convivendo com a rede de produção.

### Tamanho

| | Versão anterior | Atual |
|---|---|---|
| Dispositivos | 29 | **107** (3,7×) |
| Cabos | 25 | 95 |
| Roteadores / switches | 3 / 3 | 9 / 9 |
| Clientes federados (SBC-Edge) | 2 | 6 |
| Redes (sub-redes LAN + enlaces WAN) | 3 + 3 | 9 + 11 |

## 2. Topologia

```
   [Oeste]  ───────── [Norte] ───────── [Nordeste]          linha de cima (OT)
      │  \                │                  /  │
      │   [Router-Admin]──[Router-Cloud]──[Router-Eng]
      │      (TI)           (Cloud)           (TI)
      │                                         │
   [Sudoeste] ─────── [ Sul ] ─────── [ Leste ]             linha de baixo (OT)
```

Os roteadores formam uma **malha OSPF (área 0)** de 9 nós e 11 enlaces:

- **Anel dos setores:** Oeste–Norte–Nordeste–Leste–Sul–Sudoeste–Oeste.
- **Cloud:** liga em Norte, Admin e Eng. Não há enlace Cloud–Sul: o Sul chega à Cloud por Leste ou
  Sudoeste (caminhos mais longos, de propósito).
- **TI:** Router-Admin sobe para Oeste e Router-Eng para Nordeste, além do enlace com a Cloud.

Cada setor tem a mesma estrutura:

```
 [Router-X] ── [Switch-X] ──┬── SBC-Edge-X ── Sirene-X (D0)
                            ├── MCU-X ── 4 potenciômetros (A0–A3)
                            ├── PC-IHM-X
                            └── AP-X (Wi-Fi FL-X) ── 2 smartphones
```

Cloud: `Router-Cloud ── Switch-Cloud ──┬── SBC-Central · PC-Monitor · PC-Operador · Server-Web`.

## 3. As redes e as cores

No `.pkt`, cada rede é uma área colorida na área de trabalho lógica, com uma nota explicando o conteúdo.
A área de trabalho lógica tem ~3000 × 3000 unidades; use o zoom.

### Dimensões e posições (layout)

Tudo é definido por constantes no início do plano de `ferramentas/gerar_projeto_final.py` (`BX`, `BY_*`, `RT/RB/RC`, `LOCAL`, ...). Os setores ocupam os 6 "prédios" do `fundo.jpg` (escalado para 3000 × 3000).

| Elemento | Posição (x · y) | Tamanho |
|---|---|---|
| Setores de cima (Oeste, Norte, Nordeste) | x = 300 / 1200 / 2100 · y = 300–1080 | 600 × 780 |
| Setores de baixo (Sudoeste, Sul, Leste) | x = 300 / 1200 / 2100 · y = 1920–2700 | 600 × 780 |
| Cloud · Administração · Engenharia | eixos x = 1500 · 830 · 2170 · y = 1370–1780 | 600 · 640 · 640 × 410 |
| Roteadores dos setores | y = 1160 (cima) · 1840 (baixo) · x = 450 / 1500 / 2550 | bloco lilás 120 × 104 |
| Router-Admin / Cloud / Eng | y = 1295 | idem |

Dentro de cada setor a disposição é a mesma nos seis (dicionário `LOCAL`, medida a partir do switch): Wi-Fi à esquerda (AP e 2 smartphones), PC-IHM no meio, SBC-Edge com a sirene ao lado, e o MCU com os 4 potenciômetros em leque. Os setores de cima crescem para cima a partir do switch; os de baixo, para baixo.

Os cabos WAN verticais ficam em x = 450, 1500 e 2550, fora dos retângulos de TI, então nenhum cabo atravessa um retângulo de rede.

`python3 -I ferramentas/verificar_layout.py <arquivo.pkt> [saida.png]` confere o layout (estimando o tamanho de ícones e rótulos): sobreposição de dispositivos, cabo atravessando ícone, dispositivo fora do retângulo, retângulos sobrepostos e notas sobre dispositivos. Os dois `.pkt` atuais passam sem erro nem aviso (o layout anterior tinha 20 erros e 4 avisos). O layout antigo está em `v2_layout_anterior/`. **Não foi aberto no Packet Tracer**: o tamanho real dos ícones e rótulos é estimado.

| Cor | Rede | Máscara / gateway | Dispositivos |
|---|---|---|---|
| Azul | **Setor Norte** `192.168.10.0` | /24 · gw `.1` | SBC-Edge `.2`, MCU `.10`, PC-IHM `.20`, AP (SSID `FL-NORTE`), 2 smartphones (DHCP `.100`+), sirene, 4 potenciômetros |
| Verde | **Setor Sul** `192.168.20.0` | /24 · gw `.1` | idem (SSID `FL-SUL`) |
| Laranja | **Setor Leste** `192.168.30.0` | /24 · gw `.1` | idem (SSID `FL-LESTE`) |
| Rosa | **Setor Oeste** `192.168.40.0` | /24 · gw `.1` | idem (SSID `FL-OESTE`) |
| Ciano | **Setor Nordeste** `192.168.50.0` | /24 · gw `.1` | idem (SSID `FL-NORDESTE`) |
| Lima | **Setor Sudoeste** `192.168.60.0` | /24 · gw `.1` | idem (SSID `FL-SUDOESTE`) |
| Amarelo | **Cloud** `10.0.0.0` | /24 · gw `10.0.0.1` | SBC-Central `.10`, PC-Monitor `.20`, PC-Operador `.21`, Server-Web `.30` |
| Cinza | **Administração** `192.168.100.0` | /24 · gw `.1` (DHCP `.100`+) | Server-Arquivos `.10`, Printer-Admin `.20`, 4 PCs `.31`–`.34`, 2 laptops `.41`–`.42`, AP (SSID `ADMIN-WIFI`), 2 smartphones |
| Verde-água | **Engenharia/Manutenção** `192.168.110.0` | /24 · gw `.1` | Server-Manutencao `.10`, Printer-Eng `.20`, 4 PCs `.31`–`.34`, 2 laptops `.41`–`.42` |
| Lilás | **WAN** `172.16.0.0` | 11 enlaces /30 | Só roteadores, sem hosts (um bloco lilás por roteador) |

Enlaces WAN (o enlace *i* usa `172.16.0.(4i)/30`; a primeira ponta é `.(4i+1)`, a segunda `.(4i+2)`):

| Sub-rede | Pontas | Sub-rede | Pontas |
|---|---|---|---|
| `172.16.0.0/30` | Oeste · Norte | `172.16.0.24/30` | Norte · Cloud |
| `172.16.0.4/30` | Norte · Nordeste | `172.16.0.28/30` | Cloud · Admin |
| `172.16.0.8/30` | Sudoeste · Sul | `172.16.0.32/30` | Cloud · Eng |
| `172.16.0.12/30` | Sul · Leste | `172.16.0.36/30` | Admin · Oeste |
| `172.16.0.16/30` | Oeste · Sudoeste | `172.16.0.40/30` | Eng · Nordeste |
| `172.16.0.20/30` | Nordeste · Leste | | |

Os roteadores dos setores e o Router-Admin fazem **DHCP** (pool `.100` em diante; `.1`–`.99` ficam
reservados) para os smartphones. Todo o resto (SBC, MCU, PCs, laptops, impressoras, servidores)
usa IP estático. Nas interfaces de LAN o OSPF é *passive*.

## 4. Papel de cada dispositivo

| Dispositivo | O que faz |
|---|---|
| **MCU** (um por setor) | Gera 1 leitura por segundo, alternando as 3 zonas (cada zona a cada ~3 s). Cada leitura tem 4 sensores (0–100) com ruído determinístico (semente própria por setor), e em ~20 % das leituras injeta uma anomalia. Envia por **UDP 5001** ao SBC-Edge, junto com o rótulo (1 = anomalia). |
| **Potenciômetros A0–A3** | "Botões de estresse": somam até +40 à temperatura (A0), vibração (A1), pressão (A2) e corrente (A3). Em zero, o setor opera normalmente. |
| **SBC-Edge** (um por setor) | Guarda as últimas amostras, treina uma rede neural pequena (7 entradas → 6 neurônios tanh → 1 saída, 55 pesos) a cada 12 amostras novas e envia o `UPDATE` ao Central por **TCP 5000**. Aplica o modelo global recebido. **Aciona a sirene (D0)** quando o risco previsto passa de 70 %. |
| **SBC-Central** | Agrega os `UPDATE` com **FedAvg ponderado** por nº de amostras. Fecha a rodada com `QUORUM = 4` updates (de 6 setores) ou após `TIMEOUT_RODADA = 20 s` do primeiro. Descarta updates de rodada antiga. Avalia o modelo global num conjunto de teste fixo (90 amostras) e serve o **painel HTTP (porta 80)**, que se atualiza a cada 3 s. |
| **PC-IHM-X** | Interface do operador de cada setor: abre o painel `http://10.0.0.10` pela WAN. |
| **Server-Web** | Hospeda o site do projeto (redes, arquitetura, zonas e um `iframe` com o painel ao vivo do Central). |
| **PC-Monitor, PC-Operador e smartphones** | Monitoram: abrem `http://10.0.0.10` (painel) ou `http://10.0.0.30` (site). Os smartphones entram pelo Wi-Fi do setor (ou da Administração). |
| **Server-Arquivos, Server-Manutencao** | Servidores de TI com uma página HTTP ilustrativa (porta 80). **Não participam do FedAvg.** |
| **PCs, laptops e impressoras de TI** | Tráfego de fundo e alvos de teste (ping, HTTP) entre TI, OT e Cloud. |

## 5. Fluxo de uma rodada

1. O MCU envia leituras ao SBC-Edge (UDP 5001).
2. O SBC-Edge prevê o risco de cada leitura (sirene se > 70 %) e, com 12 amostras novas, treina localmente.
3. O SBC-Edge envia `UPDATE;setor;rodada_base;n;pesos;perda;acc;riscos` ao Central (TCP 5000), atravessando o roteador do setor e a malha WAN até o Router-Cloud.
4. O Central fecha a rodada (4 updates ou 20 s), calcula a média ponderada e responde `GLOBAL;rodada;pesos`.
5. Os SBC-Edge aplicam o modelo global, e o ciclo recomeça. Um setor que perdeu a rodada (update tardio) recebe o modelo novo na resposta e entra na seguinte.
6. O painel mostra rodada atual, estado de cada setor, perda e acurácia locais, acurácia do modelo global e histórico das últimas 10 rodadas.

### Gráficos do painel

O navegador do Packet Tracer não executa JavaScript nem SVG, então os gráficos são barras
horizontais em HTML puro (tabelas com `bgcolor`), redesenhadas a cada 3 s:

| Gráfico | Onde | O que mostra |
|---|---|---|
| Risco por zona | Tabela "Zonas de cada setor" | Uma barra por setor e zona (18 linhas), **verde** (< 40 %), **laranja** (40–70 %) ou **vermelha** (> 70 %, a mesma regra da sirene). |
| Acurácia local | Tabela "Clientes (SBC-Edge)" | Barra azul com a acurácia do último treino de cada setor. |
| Evolução por rodada | Tabela "Evolução por rodada" | Três barras por rodada: **perda global** (vermelha, escala relativa ao maior valor), **acurácia do modelo global** (azul) e **acurácia local média** (laranja). |

O gráfico de evolução guarda só as últimas 10 rodadas (`HIST_MAX`).

## 6. Como demonstrar

| Ação | O que deve acontecer |
|---|---|
| Iniciar os scripts (Central, depois Edges e MCUs) e abrir o painel no PC-Monitor | Os seis setores passam de `AGUARDANDO` para `ONLINE`, a rodada incrementa e a acurácia do modelo global aparece no histórico. |
| Girar um potenciômetro de um setor | Os valores sobem, o risco da zona aumenta e a **sirene** daquele setor dispara acima de 70 %; o painel mostra `ALERTA`/`CRITICO`. |
| Desconectar o cabo de um setor (por exemplo, Router-Norte ↔ Switch-Norte) | Sem contato por 30 s, o painel marca o setor como `OFFLINE (Timeout)`. Os outros cinco continuam e as rodadas fecham com o quórum de 4. |
| Derrubar 2 ou 3 setores | Com menos de 4 updates, as rodadas passam a fechar por timeout (20 s): mostra o efeito do quórum. |
| Desconectar **um** enlace WAN (por exemplo, Norte ↔ Cloud) | O OSPF recalcula a rota pelo Admin ou pelo Eng e o treino segue, só com mais saltos. |
| Cortar Norte ↔ Cloud **e** Cloud ↔ Admin | A Cloud ainda é alcançada pelo Eng; cortar também Cloud ↔ Eng isola a Cloud (partição total: todos os setores ficam `OFFLINE`). |
| Abrir o site pelo smartphone (Wi-Fi `FL-<SETOR>` ou `ADMIN-WIFI`) | O smartphone recebe IP por DHCP e carrega `http://10.0.0.30` com o painel embutido. |
| `ping` de um PC da Administração até um MCU de setor | Responde pela malha OSPF (não há ACL separando TI e OT; ver limites). |

## 7. Limites e pontos a confirmar

- **Nada disto foi executado no simulador.** O `.pkt` e os scripts foram verificados só por análise estática (ver abaixo); o comportamento descrito (rodadas, sirene, `OFFLINE`, painel, convergência do OSPF, DHCP) é o esperado, não o observado.
- O que foi conferido no arquivo gerado: nomes e IPs únicos, gateways dentro da sub-rede e no mesmo switch/AP do host, portas de cabo válidas e usadas uma vez, configuração dos roteadores coerente com as interfaces, malha WAN conexa (9 de 9 roteadores) e retângulos de rede sem sobreposição.
- **Carga do simulador.** São 13 scripts Python em execução (6 SBC-Edge, 6 MCU e o Central), contra 5 antes. Se o PT ficar lento, reduza a lista `SETORES` em `ferramentas/gerar_projeto_final.py` (e `SETORES`/`QUORUM` no `sbc_central_main.py`) e regenere.
- **Não há ACLs nem segmentação TI/OT.** A malha OSPF deixa qualquer rede falar com qualquer outra, e o tráfego de TI pode atravessar os roteadores de setor. A segmentação está prevista em `planejamento_rede_maior.md`.
- **Não há WAN desigual** (todos os enlaces são Gigabit), nem hierarquia de agregação: o Central agrega direto os 6 clientes. Os "stragglers" vêm só da diferença de saltos.
- O layout foi checado em um desenho gerado do próprio XML, não no Packet Tracer; as notas podem precisar de ajuste fino de posição. O Sul não tem enlace direto com a Cloud (decisão de projeto).
- Os dados são sintéticos e **IID**: os seis setores têm o mesmo perfil de zonas, só com sementes diferentes. O cenário mostra o fluxo do FedAvg, não o efeito de dados heterogêneos.
- O painel não usa JavaScript (o navegador do PT não suporta): a atualização é feita por `<meta refresh>` a cada 3 s. Com 6 setores a página fica mais longa (18 linhas de zona); o `iframe` do site foi aumentado para 520 px.
- O histórico de rodadas fica na memória do SBC-Central; reiniciar o SBC zera tudo.
- Os gráficos de barras foram conferidos num navegador comum (Chrome) na versão de 2 setores; o navegador embutido do PT é mais limitado.
- Server-Arquivos e Server-Manutencao servem páginas ilustrativas; não há serviço real por trás.

## 8. Imagens (ícones e fundo)

As imagens vieram dos JPG de `conversor/` e foram convertidas por `ferramentas/converter_imagens.py`
(`python3 -I ferramentas/converter_imagens.py`), que remove só o fundo ligado à borda, para não apagar
brancos internos. Resultado em `imagens/` (PNG 512 px, e 128 px em `imagens/128/`; `fundo.jpg` não é convertido).

| Arquivo | Uso |
|---|---|
| `sbc.png`, `mcu.png`, `sirene.png`, `potenciometro.png`, `servidor.png`, `ihm.png`, `cloud.png` | Ícones de SBC, MCU, sirene, potenciômetro, servidores, PC-IHM e Router-Cloud |
| `setor_<nome>.png` (6) | Ícone de fábrica na cor de cada setor (para notas/relatório) |
| `fornalha.png`, `prensa.png`, `resfriamento.png` | Ilustrações das zonas (relatório/apresentação) |
| `fundo.jpg` | Planta de fábrica clara, para o fundo da área de trabalho |

- `SBC.jpg` é uma placa Arduino (virou `mcu.png`) e `raspberry.jpg` é o SBC (virou `sbc.png`).
- **`projeto_final_equipe8_lab_SD_imagens.pkt` é experimental e não foi aberto no Packet Tracer.** Ele embute 5 ícones e o fundo (escalado para 3000 × 3000, alinhado aos setores). O formato do banco de imagens vem do `cenario3`, mas o campo que liga a imagem ao dispositivo (`CUSTOM_IMAGE_LOGICAL`) e ao fundo (`CLUSTER_BG_IMAGE`) é um palpite. Se não abrir ou não mostrar as imagens, use o `.pkt` normal e aplique à mão (fundo: menu da área lógica; ícones: Custom Devices Dialog).

### Atualização da seção 8 (versão com imagens)

- No `..._imagens.pkt` **os retângulos coloridos foram removidos** (o fundo já desenha os setores) e as notas continuam, sem o nome da cor. O `.pkt` principal, sem fundo, mantém os retângulos.
- Sirene e potenciômetros são dispositivos IoT: o PT ignora o ícone customizado deles e usa `THING_MODEL/SUBCOMPONENT/IMAGES`. O gerador troca essas imagens por `imagens/thing/` (sirene desligada/ligada e base do potenciômetro; o knob animado fica transparente). **Também não testado no PT.**
- O gerador só aplica um ícone se o PNG existir. Faltam, em `conversor/` (JPG, mesmo estilo): `celular.jpg`, `roteador.jpg`, `switch.jpg`, `pc.jpg`, `laptop.jpg`, `impressora.jpg`, `ap.jpg`. Depois: `python3 -I ferramentas/converter_imagens.py` e `python3 -I ferramentas/gerar_projeto_final.py`.
