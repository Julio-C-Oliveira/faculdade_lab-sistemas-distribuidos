# Planejamento — rede maior para um cenário fiel de Aprendizado Federado

> **Status (2026-11-18):** o `.pkt` atual foi ampliado para 107 dispositivos com 6 clientes federados em estrela
> (item F2 deste plano), mais Administração, Engenharia e malha OSPF de 9 roteadores. Hierarquia (SBC-Regional),
> VLANs, WAN desigual e ACLs (F3/F4) continuam **não implementados**. Ver `cenario_final.md`.

Plano escrito sobre a versão de 2 setores (2 clientes, 3 roteadores), preservada em `v1_2setores/`.
Aqui o objetivo deixa de ser "mostrar que os pesos convergem" e passa a ser **reproduzir
as propriedades que fazem o FL ser difícil**: muitos clientes, rodadas sincronizadas,
links desiguais, falhas e agregação hierárquica. **Decisão do grupo: os dados são IID**
(todos os sites com o mesmo perfil); não há treinamento não-IID.

## 1. O que o projeto atual não reproduz

| Propriedade real do FL | Hoje | Consequência |
|---|---|---|
| Muitos clientes (cross-silo: 5–20) | 2 | A média de 2 vetores não mostra nada de interessante |
| Dados reproduzíveis | potenciômetros girados à mão | Convergência não é repetível |
| Rodadas sincronizadas com número de rodada | o Central recalcula a cada mensagem | Não há "rodada", só média contínua |
| FedAvg ponderado por nº de amostras | média simples | Cliente com 10 amostras pesa igual a um com 10 000 |
| Métrica de qualidade (perda/acurácia) | só "risco %" | Não dá para provar que o global é melhor que o local |
| Heterogeneidade de rede (latência, banda) | links iguais | Não há stragglers |
| Falhas (queda de cliente, partição, cliente malicioso) | só timeout de 10 s | Pouco a observar na apresentação |
| Hierarquia (borda → região → nuvem) | plana | Não representa fábricas com várias plantas |

## 2. Topologia proposta (hierárquica, 2 regiões × 3 sites)

```
                         [ Server-Web ] (site HTTP)   [ PC-Monitor ] [ PC-Operador ]
                                      \                    |
 [ SBC-Central ]  ───────────────  [ Switch-Cloud ] ──── [ Router-Cloud ]  10.0.0.0/24
   (agregador global + painel)                               /          \
                                          172.16.1.0/30     /            \   172.16.2.0/30
                                       (Gigabit, rápido)   /              \ (serial 64 kbps, lento)
                                             [ Router-Reg1 ] ─────────── [ Router-Reg2 ]
                                                    │      172.16.3.0/30 (backup)    │
                                            [ Switch-Reg1 ]                    [ Switch-Reg2 ]
                                  trunk 802.1Q, VLANs 10/20/30/99     trunk 802.1Q, VLANs 10/20/30/99
                                    │   │   │    └ SBC-Regional-1        │  │  │  └ SBC-Regional-2
                                 Site 1.1 1.2 1.3                       Site 2.1 2.2 2.3
                         (cada site: SBC-Edge + MCU + Sirene + 2 potenciômetros)
```

- **6 clientes federados** (SBC-Edge), **2 agregadores regionais** (SBC-Regional), **1 global**.
- Cada site é uma **VLAN** (router-on-a-stick, igual ao cenário 1 do curso). Isso dá
  isolamento OT por site sem multiplicar roteadores.
- **WAN desigual**: Reg1 liga em Gigabit; Reg2 liga em serial de 64 kbps (`clock rate 64000`).
  O cliente da Região 2 vira *straggler* naturalmente.
- **Enlace de backup Reg1–Reg2** com OSPF: cortar um uplink não derruba a região.

### Contagem

| Item | Qtd |
|---|---|
| Roteadores (Cloud + 2 regionais) | 3 |
| Switches 2960 | 3 |
| SBC (6 edge + 2 regionais + 1 central) | 9 |
| MCU | 6 |
| Sirenes / potenciômetros | 6 / 12 |
| Server-Web (hospeda o site), PC-Monitor, PC-Operador | 3 |
| **Total** | **≈ 45** |

Se o simulador ficar pesado, reduzir para 1 região com 3 sites (≈ 22 dispositivos)
e manter o resto do plano.

## 3. Endereçamento

| Segmento | Rede | Gateway | Dispositivos |
|---|---|---|---|
| Cloud | 10.0.0.0/24 | 10.0.0.1 | SBC-Central .10, PC-Monitor .20, PC-Operador .21, Server-Web .30 (site na porta 80) |
| Reg1 · VLAN 99 (agregação) | 10.1.99.0/24 | .1 | SBC-Regional-1 .10 |
| Reg1 · Site 1.1 (VLAN 10) | 10.1.10.0/24 | .1 | SBC-Edge .2, MCU .10 |
| Reg1 · Site 1.2 (VLAN 20) | 10.1.20.0/24 | .1 | SBC-Edge .2, MCU .10 |
| Reg1 · Site 1.3 (VLAN 30) | 10.1.30.0/24 | .1 | SBC-Edge .2, MCU .10 |
| Reg2 · VLAN 99 / 10 / 20 / 30 | 10.2.99.0, 10.2.10.0, 10.2.20.0, 10.2.30.0 /24 | .1 | idem Reg1 |
| WAN Reg1–Cloud | 172.16.1.0/30 | | Gigabit |
| WAN Reg2–Cloud | 172.16.2.0/30 | | Serial 64 kbps |
| WAN Reg1–Reg2 (backup) | 172.16.3.0/30 | | Gigabit |

## 4. Protocolo de FL (o que muda no código)

Mensagens TCP, texto, uma linha (o PT Python não tem numpy nem JSON pesado):

```
UPDATE;<cliente>;<rodada>;<n_amostras>;<w1>;<w2>;<b>;<perda>;<acc_local>
GLOBAL;<rodada>;<w1>;<w2>;<b>
```

1. **Rodada sincronizada.** O agregador abre a rodada *r*, aceita `UPDATE` com `rodada == r`
   até atingir o **quórum** (ex.: 4 de 6) **ou** o timeout *T* (ex.: 20 s). Depois fecha,
   agrega e incrementa *r*. Atualizações de rodada antiga são descartadas (ou descontadas).
2. **FedAvg ponderado:** `w = Σ n_k·w_k / Σ n_k`.
3. **Hierarquia:** o SBC-Regional faz FedAvg dos seus 3 clientes e envia ao Central
   um `UPDATE` com `n = Σ n_k`. O Central faz FedAvg entre regiões.
4. **Seleção de clientes:** fração *C* (ex.: 4 de 6 por rodada, rodízio) para mostrar que
   o modelo converge mesmo sem todos.
5. **Épocas locais *E***: parâmetro no cliente (1, 3, 5) para mostrar o efeito do *client drift*.
6. **Dados sintéticos determinísticos no MCU** (gerador pseudo-aleatório com *seed* por site),
   com o potenciômetro funcionando como **"botão de estresse"** (soma um desvio).
   Assim o experimento é repetível e a plateia ainda consegue interagir.
7. **Dados IID:** todos os sites usam o mesmo perfil de temperatura e vibração (mesma *seed*
   base, *seeds* individuais só para não gerarem amostras idênticas).
8. **Conjunto de teste global** embutido no Central (amostras fixas de todos os perfis) →
   acurácia/perda do modelo global por rodada, e do modelo **local** de cada cliente
   para comparação.

### Site (Server-Web) e painel

O **Server-Web** (Server-PT, 10.0.0.30) hospeda o site: página estática com a arquitetura
e um `<iframe>` apontando para o painel ao vivo do SBC-Central. O Server-PT só serve
arquivos estáticos e o Python do SBC não tem FTP nem POST para ele, então **os dados
continuam sendo gerados no SBC-Central (porta 80)**; o site é a vitrine. O PC-Monitor
abre `http://10.0.0.30`.

### Painel (sem JavaScript, `<meta refresh>`)

- Rodada atual, quórum, tempo restante.
- Tabela por cliente: estado (ONLINE/OFFLINE/ATRASADO), nº de amostras, perda local,
  acurácia local, rodada do último `UPDATE`.
- Tabela por região (agregados regionais).
- **Histórico das últimas 10 rodadas**: acurácia global × acurácia local média,
  com barras feitas com `<div style="width:N%">`.
- Marca "FEDERADO vs LOCAL-ONLY" (flag no cliente) para o experimento E2.

## 5. Rede: itens de fidelidade

| Item | Como | Para que serve |
|---|---|---|
| VLANs + trunk | Cenário 1 como base | Isolamento por site |
| ACL no Router-Cloud e regionais | permitir TCP 5000 só Regional→Central e Edge→Regional; TCP 80 só do PC-Monitor/Operador ao Central; negar o resto | Mostrar que o plano de controle do FL é segmentado |
| OSPF com backup | 3 links WAN | Falha de um uplink sem perder a região |
| Link lento (serial 64 kbps) | `clock rate 64000` em Reg2 | Straggler real |
| NTP no Server-Web | `ntp server` nos roteadores | Timestamps coerentes nos logs |
| DHCP só para PCs de operação | roteador | Realismo; SBC/MCU ficam estáticos |

## 6. Experimentos (o que será mostrado/medido)

| # | Experimento | Variável | Métrica | Resultado esperado |
|---|---|---|---|---|
| E1 | Base IID | todos os sites com o mesmo perfil | rodadas até acc ≥ 90 % | FL ≈ centralizado |
| E2 | **FedAvg vs local-only** | poucas amostras por cliente | acc no teste global | Federado converge mais rápido e com menos variância |
| E3 | Escala | 2 → 4 → 6 clientes | rodadas p/ convergir, tempo de rodada | Mais clientes = mais robusto, rodada mais lenta |
| E4 | Straggler | link de 64 kbps na Reg2 | tempo da rodada com/sem quórum | Quórum evita travar na região lenta |
| E5 | Queda de cliente | desligar 1 SBC-Edge | acc, estado no painel | Sistema segue com *n−1* |
| E6 | Partição | cortar uplink Reg1 | OSPF usa o backup; ou região fica OFFLINE | Mostra failover × partição real |
| E7 | Cliente defeituoso | 1 site envia pesos absurdos | acc global antes/depois da mediana | FedAvg se degrada; **mediana por coordenada** resiste |
| E8 | Épocas locais | *E* = 1, 3, 5 | acc por rodada | Efeito do número de épocas na convergência |

E7 é opcional (agregador robusto). E1–E6 já tornam o projeto bem mais convincente.

## 7. Fases e ordem de execução

| Fase | Entrega | Mexe em | Risco |
|---|---|---|---|
| F1 ✅ | Protocolo de FL fiel (rodadas, ponderado, perda/acc, histórico, dados sintéticos) **na topologia atual de 2 sites** | Só os scripts | Baixo — valida os scripts antes de escalar |
| F2 ✅ | 4–6 clientes em estrela, direto ao Central (feito: 6 setores, quórum 4, malha OSPF de 9 roteadores, redes de TI) — **ainda não medido no simulador** | Gerador + endereçamento | Médio — carga do simulador |
| F3 | Hierarquia (SBC-Regional), VLANs e router-on-a-stick | Gerador (nova rotina de VLANs/subinterfaces) | Médio |
| F4 | WAN desigual, backup OSPF, ACLs, NTP | Config de roteadores | Médio |
| F5 | Rodar E1–E8, prints e relatório (LaTeX, como nos cenários 1–3) | Documentação | Baixo |

O gerador (`ferramentas/gerar_projeto_final.py`) passa a receber parâmetros
(`--regioes 2 --sites 3 --hierarquico`) para produzir as variantes sem montar à mão.

## 8. Limites e riscos (do próprio Packet Tracer)

- **Os scripts atuais ainda não foram executados no simulador.** F1 existe justamente para
  validar `TCPClient`/`TCPServer`/`HTTPServer` e `uptime()` antes de crescer.
- PT Python é um subconjunto: sem numpy, bibliotecas padrão limitadas. O modelo precisa ser
  regressão logística com poucos pesos (2 *features* + viés), como hoje.
- O painel não tem JavaScript: só HTML estático com `<meta refresh>`.
- ~45 dispositivos com 6 SBC + 6 MCU rodando Python podem deixar o simulador lento;
  é preciso medir na F2 e, se preciso, cortar para 1 região.
- O histórico de rodadas vive na memória do script do SBC-Central; se o SBC for reiniciado, zera.
- A serial de 64 kbps só gera atraso perceptível em modo de simulação com pacotes grandes;
  se não aparecer, simular o atraso no próprio cliente (`delay`) e documentar.
- Qualquer comportamento do SBC/MCU que eu afirmei aqui sem ter rodado (ex.: número de
  conexões TCP simultâneas, tempo de execução do `HTTPServer`) deve ser tratado como hipótese.

## 9. Decisões que o grupo precisa tomar

> Estado atual: item 1 resolvido na prática com **6 clientes em estrela** (sem regiões); item 2 ficou como estrela
> (sem SBC-Regional); itens 3 e 4 seguem em aberto.

1. **Escala final:** 2 regiões × 3 sites (≈ 45 dispositivos) ou 1 região × 3 sites (≈ 22)?
2. **Hierarquia:** vale o SBC-Regional (mais fiel, mais complexo) ou estrela com 6 clientes?
3. **E7 (agregador robusto):** entra ou fica como extensão?
4. **Quem apresenta o quê:** F1 e o painel pesam mais na nota? Priorizar nessa ordem.

Recomendação: **começar pela F1** (só scripts, sem tocar na topologia), depois F2 com 6 clientes
em estrela, e só então decidir se a hierarquia e as VLANs cabem no prazo.
