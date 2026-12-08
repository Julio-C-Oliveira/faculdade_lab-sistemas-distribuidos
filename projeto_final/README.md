# Projeto Final — Aprendizado Federado em Planta Industrial (Malha OSPF)

## 🎯 Objetivo
Projeto, implementação, auditoria XML e documentação de um sistema distribuído de **Aprendizado Federado (*FedAvg*)** aplicado à detecção de anomalias industriais em **6 setores OT** (Norte, Sul, Leste, Oeste, Nordeste e Sudoeste), integrados a uma **Cloud** central e **2 redes corporativas de TI** (Administração e Engenharia/Manutenção) sobre uma **malha OSPFv2 (Área 0) de 9 roteadores e 11 enlaces WAN `/30`**.

---

## ✉️ Modelo de E-mail para Envio da Atividade

- **Título (Assunto):** `Projeto Final - equipe 08 - Laboratório de Sistemas Distribuidos`
- **Arquivo a anexar (Ficheiro):** `projeto_final_equipe_08_Lab_SD.zip` (em `entregas/`)

```text
Assunto: Projeto Final - equipe 08 - Laboratório de Sistemas Distribuidos
Anexo: projeto_final_equipe_08_Lab_SD.zip

Bom dia professor, segue em anexo o projeto final projeto_final_equipe_08_Lab_SD.zip

Discentes: 
- Júlio Costa Oliveira
- Luiz Gabriel Santos Moreira
```

---

## 📊 Resumo da Topologia e do Sistema Distribuído

- **Dispositivos Ativos**: **107** (+1 *Power Distribution Device* auxiliar = 108 nós no XML)
  - **Roteadores OSPF**: 9 (`Router-Cloud`, 6 setores OT, `Router-Admin`, `Router-Eng`)
  - **Switches 2960**: 9
  - **Single Board Computers (SBC)**: 7 (`1 SBC-Central` + `6 SBC-Edge`)
  - **Microcontroladores (MCU)**: 6 (telemetria sintética determinística 1 Hz em UDP 5001)
  - **Componentes IoT**: 30 (6 Sirenes no pino `D0` + 24 Potenciômetros de estresse `A0–A3`)
  - **Access Points / Smartphones**: 7 APs (`FL-*`, `ADMIN-WIFI`) e 14 smartphones (DHCP `.100+`)
  - **Estações e Servidores**: 16 PCs, 4 Laptops, 3 Servidores HTTP (`Server-Web`, `Server-Arquivos`, `Server-Manutencao`), 2 Impressoras
- **Enlaces**: **95** (todos funcionais) — incluindo **11 enlaces WAN `/30`** GigabitEthernet em malha OSPF Área 0
- **Sub-redes IPv4**: 9 LANs `/24` + 11 WANs `/30` = **20 sub-redes**
- **Camada Distribuída (FedAvg)**:
  - Modelo MLP `7 → 6 (tanh) → 1 (sigmoide)` (**55 pesos**) em Python puro
  - **UDP 5001** (MCU → SBC-Edge, atuação autônoma na sirene se risco `> 70%`)
  - **TCP 5000** (SBC-Edge ↔ SBC-Central, `UPDATE` / `GLOBAL`, `QUORUM = 4/6` ou `TIMEOUT = 20 s`, `OFFLINE` após `30 s`)
  - **HTTP 80** (Painel HTML puro sem JS com `<meta refresh>` a cada `3 s` em `10.0.0.10` + vitrine em `10.0.0.30`)

---

## 🖼️ Como Adicionar Prints do Packet Tracer e Recompilar PDF + ZIP

1. Salve as capturas de tela da execução no Packet Tracer (ex.: `topologia_pt.png`, `painel_fedavg.png`, `portal_server_web.png`, `teste_sirene.png`, `teste_failover_ospf.png`) dentro da pasta:
   ```text
   projeto_final/relatorio/pics/
   ```
2. Execute o motor dedicado do Projeto Final para atualizar automaticamente `sections/tabelas/evidencias.tex`, recompilar o PDF (`pdflatex` + `bibtex` + 2× `pdflatex`) e fechar o novo `.zip`:
   ```bash
   python3 projeto_final/build_projeto_final.py --package
   ```

---

## 📂 Estrutura de Arquivos

- **`build_projeto_final.py`**: Motor dedicado de auditoria XML, geração de `cenario_real.png`, tabelas LaTeX, `evidencias.tex`, compilação PDF e empacotamento `.zip`.
- **`packet_tracer/`**:
  - `projeto_final_equipe_08_Lab_SD.pkt` e `projeto_final_equipe_08_Lab_SD.xml`
- **`scripts/`**:
  - Cópias de referência auditadas (`mcu_main.py`, `sbc_edge_main.py`, `sbc_central_main.py`, `site_index.html`, `site_admin.html`, `site_manutencao.html`).
- **`relatorio/`**:
  - `main.tex`: Documento principal LaTeX (Capa UFPA — Projeto Final).
  - `pics/`: `Logo_UFPA.png`, `cenario_real.png`, ilustrações das zonas (`fornalha.png`, `prensa.png`, `resfriamento.png`) e prints futuros.
  - `sections/`: 5 seções modulares (`introduction.tex`, `network_architecture.tex`, `federated_learning.tex`, `validation.tex`, `conclusion.tex`), `appendix.tex`, `figuras/` (3 diagramas TikZ) e `tabelas/`.
  - `template/sbc.bst`: Estilo bibliográfico da SBC.
- **`apresentacao/`**:
  - `apresentacao.tex`: Slides de defesa em **Cookie Beamer Theme** (LuaLaTeX + Biber, modo claro UFPA `#2563EB`, overlays estratégicos e notas de apresentador).
  - Para recompilar: `cd projeto_final/apresentacao && latexmk apresentacao.tex && cp apresentacao.pdf ../entregas/apresentacao_projeto_final_equipe_08_Lab_SD.pdf`
- **`analise/`**:
  - `relatorio_projeto_final_equipe8_lab_SD.md` e `.html`: Auditoria 100% integral (107 dispositivos, 95 enlaces, portas dos 9 switches, RIB completa e 9 `running-config`).
- **`entregas/`**:
  - `projeto_final_equipe_08_Lab_SD.pdf`: Relatório final compilado (23 páginas).
  - `apresentacao_projeto_final_equipe_08_Lab_SD.pdf`: Apresentação de defesa compilada (18 quadros / 32 páginas com overlays).
  - `projeto_final_equipe_08_Lab_SD.zip`: Pacote oficial de submissão (`PDF do relatório + PKT` na raiz).
