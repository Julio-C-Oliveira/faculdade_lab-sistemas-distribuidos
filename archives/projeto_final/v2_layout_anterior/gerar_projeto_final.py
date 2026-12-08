#!/usr/bin/env python3
"""Gera topologias/projeto_final/projeto_final_equipe8_lab_SD.pkt  (versao grande: 6 setores).

Usa como molde:
  - modelos/referencia_sbc_mcu.pkt  (salvo no PT 9.0.1 com SBC, MCU, Siren,
    Potentiometer e Switch 2960; tambem fornece o esqueleto do documento);
  - modelos/nm_iot_1cfe.xml         (modulo Ethernet do SBC/MCU, extraido dos
    exemplos do Packet Tracer; o SBC/MCU so vem com Wi-Fi);
  - modelos/access_point_n.xml      (AccessPoint-PT-N);
  - topologias/cenario_01/*.pkt     (Router-PT-Empty, PC-PT, Laptop-PT, Printer-PT, Server-PT);
  - topologias/cenario_03/*.pkt     (SMARTPHONE-PT).

Redes (cada uma vira uma area colorida + uma nota no .pkt):
  - 6 setores de producao (OT), 1 cliente federado cada: Norte, Sul, Leste, Oeste, Nordeste, Sudoeste;
  - Cloud (SBC-Central + painel + site), Administracao e Engenharia/Manutencao (TI);
  - WAN: 9 roteadores em malha OSPF (anel dos setores + Cloud + 2 roteadores de TI).

A versao antiga (2 setores) esta em topologias/projeto_final/v1_2setores/.

Uso:  python3 ferramentas/gerar_projeto_final.py
"""
import copy
import random
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
from pkt_decrypt import decrypt_pkt  # noqa: E402
from pkt_encrypt import encrypt_pkt  # noqa: E402

REF = AQUI / "modelos" / "referencia_sbc_mcu.pkt"
NM_1CFE = AQUI / "modelos" / "nm_iot_1cfe.xml"
AP_N = AQUI / "modelos" / "access_point_n.xml"          # AccessPoint-PT-N (exemplo do PT 8.2.1)
CEN3 = RAIZ / "topologias/cenario_03/cenario3_equipe8_lab_SD.pkt"
CEN1 = RAIZ / "topologias/cenario_01/01_Cenario_Sistema_Distribuido_lab.pkt"
SCRIPTS = RAIZ / "topologias/projeto_final/scripts"
SAIDA = RAIZ / "topologias/projeto_final/projeto_final_equipe8_lab_SD.pkt"

rnd = random.Random(8)  # determinístico


def carregar(pkt):
    return ET.fromstring(decrypt_pkt(Path(pkt).read_bytes()))


def dispositivos(raiz):
    return {d.find("ENGINE/NAME").text: d for d in raiz.iter("DEVICE")}


# ------------------------------------------------------------------ moldes
ref = carregar(REF)
cen1 = carregar(CEN1)
ref_devs = dispositivos(ref)
T_SBC, T_MCU = ref_devs["SBC0"], ref_devs["MCU0"]
T_SIREN, T_POT = ref_devs["IoT0"], ref_devs["IoT2"]
T_SW = ref_devs["Switch2"]
T_PDD = ref_devs["Power Distribution Device0"]


def molde_cen1(tipo):
    return next(d for d in cen1.iter("DEVICE") if d.find("ENGINE/TYPE").text == tipo)


T_ROUTER, T_PC, T_SERVER = molde_cen1("Router"), molde_cen1("Pc"), molde_cen1("Server")
T_LAPTOP, T_PRINTER = molde_cen1("Laptop"), molde_cen1("Printer")
NM = ET.fromstring(NM_1CFE.read_text())
T_AP = ET.fromstring(AP_N.read_text())
cen3 = carregar(CEN3)
T_PHONE = next(d for d in cen3.iter("DEVICE") if d.find("ENGINE/TYPE").attrib.get("model") == "SMARTPHONE-PT")

# --------------------------------------------------------------- utilidades
usados = set()


def uid_ref():
    while True:
        v = rnd.getrandbits(63)
        if v not in usados:
            usados.add(v)
            return "save-ref-id:%d" % v


def uuid_str():
    h = "%032x" % rnd.getrandbits(128)
    return "{%s-%s-%s-%s-%s}" % (h[:8], h[8:12], h[12:16], h[16:20], h[20:])


def mac_novo():
    b = [0x00] + [rnd.randrange(256) for _ in range(5)]
    return b


def mac_txt(b):
    h = "".join("%02X" % x for x in b)
    return "%s.%s.%s" % (h[:4], h[4:8], h[8:])


def link_local(b):
    return "FE80::%X%02X:%02XFF:FE%02X:%02X%02X" % (b[0] ^ 2, b[1], b[2], b[3], b[4], b[5])


def aleatorizar_macs(eng):
    for p in eng.iter("PORT"):
        if p.find("MACADDRESS") is None:
            continue
        b = mac_novo()
        p.find("MACADDRESS").text = mac_txt(b)
        if p.find("BIA") is not None:
            p.find("BIA").text = mac_txt(b)
        for tag in ("IPV6_DEFAULT_LINK_LOCAL", "IPV6_LINK_LOCAL"):
            e = p.find(tag)
            if e is not None and (tag == "IPV6_DEFAULT_LINK_LOCAL" or e.text):
                e.text = link_local(b)
    if eng.find("BUILD_IN_ADDR") is not None:
        eng.find("BUILD_IN_ADDR").text = mac_txt(mac_novo())


def portas_ip(eng):
    """PORTs com campo IP (interfaces de rede)."""
    return [p for p in eng.iter("PORT") if p.find("IP") is not None]


PASTA_CORP = None  # preenchido depois (caminho físico do Corporate Office)
novos_nos = []


def novo_dispositivo(molde, nome, x, y, px, py):
    d = copy.deepcopy(molde)
    eng = d.find("ENGINE")
    eng.find("NAME").text = nome
    ref_id = uid_ref()
    eng.find("SAVE_REF_ID").text = ref_id
    eng.find("SERIALNUMBER").text = "PTT0810%04X" % rnd.randrange(0x10000)
    aleatorizar_macs(eng)
    cs = eng.find("COORD_SETTINGS")
    if cs is not None:
        cs.find("X_COORD").text = str(1200 + x // 4)
        cs.find("Y_COORD").text = str(1200 + y // 4)
    ws = d.find("WORKSPACE")
    lg = ws.find("LOGICAL")
    lg.find("X").text, lg.find("Y").text = str(x), str(y)
    lg.find("MEM_ADDR").text = str(94220000000000 + rnd.getrandbits(32) * 16)
    lg.find("DEV_ADDR").text = str(94220000000000 + rnd.getrandbits(32) * 16)
    nid = uuid_str()
    ws.find("PHYSICAL").text = PASTA_CORP + "," + nid
    cp = ws.find("PHYSICAL_CPUR")
    cp.find("X").text, cp.find("Y").text = str(px), str(py)
    cp.find("X_PN").text, cp.find("Y_PN").text = "%.4f" % (px / 2000), "%.4f" % (py / 2000)
    cp.find("PARENT_PATH").text = PASTA_CORP
    cp.find("CONTAINER_ID").text = PASTA_CORP.split(",")[-1]
    for tag, val in (("ICP_CONTAINER_SCENE_X", "0"), ("ICP_CONTAINER_SCENE_Y", "0")):
        if cp.find(tag) is None:      # moldes de versões antigas (ex.: access point)
            ET.SubElement(cp, tag).text = val
    if cp.find("ORIGINAL_DEVICE_UUID") is None:
        ET.SubElement(cp, "ORIGINAL_DEVICE_UUID")
    cp.find("ORIGINAL_DEVICE_UUID").text = uuid_str()
    novos_nos.append((nome, nid, px, py))
    return d, ref_id


def configurar_ip(eng, porta, ip, mascara, gw):
    porta.find("IP").text = ip
    porta.find("SUBNET").text = mascara
    porta.find("PORT_GATEWAY").text = gw or None
    porta.find("PORT_DHCP_ENABLE").text = "false"
    g = eng.find("GATEWAY")
    if g is not None:
        g.text = gw or None


def instalar_ethernet_iot(d):
    """Coloca o módulo PT-IOT-NM-1CFE no slot de rede vazio do SBC/MCU."""
    eng = d.find("ENGINE")
    slot = next(s for s in eng.find("MODULE").findall("SLOT")
                if s.find("TYPE").text == "ePtIoeNetworkModule" and s.find("MODULE") is None)
    m = copy.deepcopy(NM)
    slot.append(m)
    b = mac_novo()
    p = m.find("PORT")
    p.find("MACADDRESS").text = p.find("BIA").text = mac_txt(b)
    p.find("IPV6_LINK_LOCAL").text = p.find("IPV6_DEFAULT_LINK_LOCAL").text = link_local(b)
    return p


def escrever_codigo(d, nome_pasta, nome_arq, texto):
    """Troca o main.js/main.py de exemplo pelo código do projeto."""
    eng = d.find("ENGINE")
    dev = next(f for f in eng.find("FILE_MANAGER").iter("FILE")
               if f.attrib.get("class") == "CFileSystem" and f.find("NAME").text == "Dev:")
    pasta = next(f for f in dev.find("FILES") if f.attrib.get("class") == "CDirectory")
    pasta.find("NAME").text = nome_pasta
    arq = next(f for f in pasta.find("FILES") if f.attrib.get("class") == "CFile")
    arq.find("NAME").text = nome_arq
    arq.find("FILE_CONTENT/TEXT").text = texto
    # marca o projeto como "em execucao": o PT inicia o programa ao abrir o arquivo
    rodando = eng.find("USER_APPS/RUNNING_APPS")
    for app in list(rodando):
        rodando.remove(app)
    ET.SubElement(rodando, "USER_APP").text = nome_pasta


def definir_config(eng, linhas):
    for tag in ("RUNNINGCONFIG", "STARTUPCONFIG"):
        el = eng.find(tag)
        for c in list(el):
            el.remove(c)
        for l in linhas:
            ET.SubElement(el, "LINE").text = l


def ler(nome):
    return (SCRIPTS / nome).read_text()


# ---------------------------------------------------------- PASTA FÍSICA
corp = next(n for n in ref.find("PHYSICALWORKSPACE").iter("NODE")
            if n.find("NAME") is not None and n.find("NAME").text == "Corporate Office")
PASTA_CORP = T_SBC.find("WORKSPACE/PHYSICAL_CPUR/PARENT_PATH").text
assert PASTA_CORP.endswith(corp.find("UUID_STR").text)

# =========================================================================
# PLANO DA REDE
# =========================================================================
MASC24, MASC30 = "255.255.255.0", "255.255.255.252"

# Geometria da area de trabalho logica. Linha de cima: dispositivos ficam ACIMA do roteador;
# linha de baixo: ABAIXO. A faixa do meio (y ~ 880-1500) guarda Cloud, Administracao e Engenharia.
RT, RB, RC = 700, 1650, 880          # y dos roteadores: setores de cima, de baixo, faixa do meio

# nome, nome da cor, 3o octeto da rede, semente do MCU, x do roteador, linha, cor do retangulo (R, G, B)
SETORES = [
    dict(nome="Oeste", cn="rosa",    rede=40, sem=41, x=60,   linha="cima",  cor=(250, 190, 215)),
    dict(nome="Norte", cn="azul",    rede=10, sem=11, x=940,  linha="cima",  cor=(170, 205, 255)),
    dict(nome="Nordeste", cn="ciano", rede=50, sem=53, x=1780, linha="cima",  cor=(160, 235, 235)),
    dict(nome="Sudoeste", cn="lima", rede=60, sem=67, x=60,   linha="baixo", cor=(215, 235, 150)),
    dict(nome="Sul", cn="verde",      rede=20, sem=23, x=940,  linha="baixo", cor=(175, 235, 175)),
    dict(nome="Leste", cn="laranja",    rede=30, sem=37, x=1780, linha="baixo", cor=(255, 205, 160)),
]
COR_CLOUD, COR_WAN = (255, 235, 150), (215, 190, 250)
COR_ADMIN, COR_ENG = (222, 222, 226), (190, 225, 210)

# enlaces WAN /30 (A, B): o enlace i usa 172.16.0.(4*i)/30, A = .(4i+1), B = .(4i+2)
WAN = [
    ("Router-Oeste", "Router-Norte"), ("Router-Norte", "Router-Nordeste"),     # anel dos setores
    ("Router-Sudoeste", "Router-Sul"), ("Router-Sul", "Router-Leste"),
    ("Router-Oeste", "Router-Sudoeste"), ("Router-Nordeste", "Router-Leste"),
    ("Router-Norte", "Router-Cloud"),                                          # Cloud
    ("Router-Cloud", "Router-Admin"), ("Router-Cloud", "Router-Eng"),
    ("Router-Admin", "Router-Oeste"), ("Router-Eng", "Router-Nordeste"),       # TI <-> anel
]

dispos = {}   # nome -> (elemento, save_ref)
ordem = []
n_fis = 0


def add(molde, nome, x, y):
    global n_fis
    px, py = 60 + (n_fis % 28) * 66, 600 + (n_fis // 28) * 110   # grade na planta fisica
    n_fis += 1
    d, r = novo_dispositivo(molde, nome, x, y, px, py)
    assert nome not in dispos, nome
    dispos[nome] = (d, r)
    ordem.append(d)
    return d


# --- interfaces WAN de cada roteador (Gi0/0 = LAN; Gi1/0, Gi2/0... = WAN, na ordem dos enlaces)
wan_if = {}      # roteador -> [(interface, ip, subrede, peer)]
wan_cabos = []   # (a, if_a, b, if_b)
for i, (a, b) in enumerate(WAN):
    sub = "172.16.0.%d" % (4 * i)
    ia = "GigabitEthernet%d/0" % (len(wan_if.setdefault(a, [])) + 1)
    wan_if[a].append((ia, "172.16.0.%d" % (4 * i + 1), sub, b))
    ib = "GigabitEthernet%d/0" % (len(wan_if.setdefault(b, [])) + 1)
    wan_if[b].append((ib, "172.16.0.%d" % (4 * i + 2), sub, a))
    wan_cabos.append((a, ia, b, ib))

n_roteadores = 0


def novo_router(nome, x, y, lan_ip, lan_rede, dhcp=False):
    """Router-PT-Empty com N modulos Gigabit: Gi0/0 = LAN, Gi1/0.. = enlaces WAN."""
    global n_roteadores
    n_roteadores += 1
    r = add(T_ROUTER, nome, x, y)
    eng = r.find("ENGINE")
    slots = eng.find("MODULE").findall("SLOT")
    base = next(s.find("MODULE") for s in slots if s.find("MODULE") is not None)
    for s in slots:
        if s.find("MODULE") is not None:
            s.remove(s.find("MODULE"))
    wans = wan_if[nome]
    n = 1 + len(wans)
    for i in range(n):
        slots[i].append(copy.deepcopy(base))
    aleatorizar_macs(eng)
    ifaces = [("GigabitEthernet0/0", lan_ip, MASC24)] + [(w[0], w[1], MASC30) for w in wans]
    portas = portas_ip(eng)
    assert len(portas) == n, (nome, len(portas), n)
    cfg = ["!", "version 12.2", "no service timestamps log datetime msec",
           "no service timestamps debug datetime msec", "no service password-encryption",
           "!", "hostname " + nome, "!"]
    if dhcp:   # pool para os smartphones (.100 em diante); .1-.99 ficam fora do pool
        rede = lan_rede.rsplit(".", 1)[0]
        cfg += ["ip dhcp excluded-address %s.1 %s.99" % (rede, rede), "!",
                "ip dhcp pool LAN-" + nome.split("-")[1].upper(),
                " network %s %s" % (lan_rede, MASC24), " default-router %s.1" % rede, "!"]
    cfg += ["no ip cef", "no ipv6 cef", "!"]
    for porta, (nm, ip, masc) in zip(portas, ifaces):
        porta.find("IP").text = ip
        porta.find("SUBNET").text = masc
        cfg += ["interface " + nm, " ip address %s %s" % (ip, masc), " duplex auto", " speed auto", "!"]
    cfg += ["router ospf 1", " router-id 1.1.1.%d" % n_roteadores, " log-adjacency-changes",
            " passive-interface GigabitEthernet0/0",
            " network %s 0.0.0.255 area 0" % lan_rede]
    cfg += [" network %s 0.0.0.3 area 0" % w[2] for w in wans]
    cfg += ["!", "ip classless", "!", "line con 0", "!", "line aux 0", "!", "line vty 0 4", " login", "!", "end"]
    definir_config(eng, cfg)
    return r


def novo_switch(nome, x, y):
    s = add(T_SW, nome, x, y)
    eng = s.find("ENGINE")
    for tag in ("RUNNINGCONFIG", "STARTUPCONFIG"):
        for l in eng.find(tag):
            if l.text and l.text.startswith("hostname "):
                l.text = "hostname " + nome
    return s


def novo_sbc(nome, x, y, ip, gw, nome_pasta, codigo):
    d = add(T_SBC, nome, x, y)
    p = instalar_ethernet_iot(d)
    configurar_ip(d.find("ENGINE"), p, ip, MASC24, gw)
    escrever_codigo(d, nome_pasta, "main.py", codigo)
    return d


def novo_mcu(nome, x, y, ip, gw, codigo):
    d = add(T_MCU, nome, x, y)
    p = instalar_ethernet_iot(d)
    configurar_ip(d.find("ENGINE"), p, ip, MASC24, gw)
    escrever_codigo(d, "Telemetria (Python)", "main.py", codigo)
    return d


def novo_host(molde, nome, x, y, ip, gw):
    """PC, laptop, impressora ou servidor com IP estatico na porta FastEthernet0."""
    d = add(molde, nome, x, y)
    eng = d.find("ENGINE")
    configurar_ip(eng, next(p for p in portas_ip(eng) if p.find("TYPE").text == "eCopperFastEthernet"),
                  ip, MASC24, gw)
    return d


def definir_pagina(srv, html):
    eng = srv.find("ENGINE")
    pagina = next(f for f in eng.find("FILE_MANAGER").iter("FILE")
                  if f.find("NAME") is not None and f.find("NAME").text == "index.html"
                  and f.find("FILE_CONTENT").attrib.get("class") == "CHttpPage")
    pagina.find("FILE_CONTENT/TEXT").text = html
    eng.find("HTTP_SERVER/ENABLED").text = "1"


def novo_ap(nome, ssid, x, y):
    d = add(T_AP, nome, x, y)
    eng = d.find("ENGINE")
    for ant, novo, val in (("TEMPLATE_CREATION_TIME", "IGNORE_TEMPLATE_CREATION_TIME", "0"),
                           ("SAVE_REF_ID", "IGNORED_VERSION", None)):
        if eng.find(novo) is None:
            filhos = list(eng)
            eng.insert(filhos.index(eng.find(ant)) + 1, ET.Element(novo))
            eng.find(novo).text = val
    ws = eng.find("WIRELESS_SERVER")
    ws.find("WIRELESS_COMMON/SSID").text = ssid
    ws.find("WIRELESS_COMMON/ENCRYPT_TYPE").text = "0"
    ws.find("WIRELESS_COMMON/AUTHEN_TYPE").text = "0"
    return d


def novo_smartphone(nome, ssid, x, y):
    d = add(T_PHONE, nome, x, y)
    eng = d.find("ENGINE")
    wc = eng.find("WIRELESS_CLIENT")
    com = wc.find("WIRELESS_COMMON")
    com.find("SSID").text = ssid
    com.find("ENCRYPT_TYPE").text = com.find("AUTHEN_TYPE").text = "0"
    wep = com.find("WEP_PROCESS")
    if wep is not None:
        wep.find("KEY").text = None
        wep.find("ENCRYPTION").text = "0"
    for perfil in list(wc.find("PROFILES")) + list(wc.find("CURRENT_PROFILE")):
        perfil.find("SSID").text = ssid
        perfil.find("AUTHEN_TYPE").text = perfil.find("ENCRYPT_TYPE").text = "0"
        perfil.find("WEP_KEY").text = None
        perfil.find("DHCP_ENABLED").text = "1"      # IP estatico no Wi-Fi do smartphone nao e mantido pelo PT
        for tag in ("IP_ADDRESS", "SUBNET_MASK", "DEFAULT_GATEWAY", "DNS"):
            perfil.find(tag).text = None
    porta = next(p for p in portas_ip(eng) if p.find("TYPE").text == "eHostWirelessN")
    for tag in ("IP", "SUBNET", "PORT_GATEWAY", "PORT_DNS"):
        porta.find(tag).text = None
    porta.find("PORT_DHCP_ENABLE").text = "true"
    porta.find("DHCP_SERVER_IP").text = "0.0.0.0"
    eng.find("GATEWAY").text = None
    return d


# ------------------------------------------------------------------ cabos
links = []
prox_fa = {}    # switch -> proxima FastEthernet0/N livre


def cabo(a, pa, b, pb, tipo="eStraightThrough", custom=False):
    l = ET.Element("LINK")
    ET.SubElement(l, "TYPE").text = "eCustomIOLink" if custom else "eCopper"
    c = ET.SubElement(l, "CABLE")
    ET.SubElement(c, "LENGTH").text = "1" if custom else "50"
    if not custom:
        ET.SubElement(c, "FUNCTIONAL").text = "true"
    ET.SubElement(c, "FROM").text = dispos[a][1]
    ET.SubElement(c, "PORT").text = pa
    ET.SubElement(c, "TO").text = dispos[b][1]
    ET.SubElement(c, "PORT").text = pb
    for t in ("FROM_DEVICE_MEM_ADDR", "TO_DEVICE_MEM_ADDR", "FROM_PORT_MEM_ADDR", "TO_PORT_MEM_ADDR"):
        ET.SubElement(c, t).text = str(2700000000000 + rnd.getrandbits(32) * 8)
    ET.SubElement(c, "GEO_VIEW_COLOR").text = "#000000" if custom else "#6ba72e"
    if not custom:
        ET.SubElement(c, "IS_MANAGED_IN_RACK_VIEW").text = "false"
        ET.SubElement(c, "TYPE").text = tipo
    links.append(l)


def no_switch(host, sw, porta_host="FastEthernet0"):
    """Liga o host na proxima FastEthernet livre do switch."""
    n = prox_fa.get(sw, 1)
    assert n <= 24, sw
    prox_fa[sw] = n + 1
    cabo(host, porta_host, sw, "FastEthernet0/%d" % n)


def uplink(router, sw):
    cabo(router, "GigabitEthernet0/0", sw, "GigabitEthernet0/1")


# =========================================================================
# CONSTRUCAO
# =========================================================================
def pos(xr, ry, linha, dx, d):
    """(x, y) de um dispositivo a dx do eixo do roteador e a d de distancia dele."""
    return xr + dx, (ry - d if linha == "cima" else ry + d)


# --- setores de producao: roteador + switch + SBC-Edge + MCU + IHM + AP + 2 smartphones + sirene + 4 pots
for s in SETORES:
    nome, b, xr, ry, ln = s["nome"], s["rede"], s["x"], (RT if s["linha"] == "cima" else RB), s["linha"]
    gw, edge_ip = "192.168.%d.1" % b, "192.168.%d.2" % b
    s.update(ry=ry, gw=gw)
    P = lambda dx, d: pos(xr, ry, ln, dx, d)          # noqa: E731
    novo_router("Router-" + nome, xr, ry, gw, "192.168.%d.0" % b, dhcp=True)
    novo_switch("Switch-" + nome, *P(0, 110))
    novo_sbc("SBC-Edge-" + nome, *P(0, 220), edge_ip, gw, "Edge (Python)",
             ler("sbc_edge_main.py").replace("{SETOR}", nome.upper()))
    novo_mcu("MCU-" + nome, *P(150, 220), "192.168.%d.10" % b, gw,
             ler("mcu_main.py").replace("{SETOR}", nome).replace("{EDGE_IP}", edge_ip)
                  .replace("{SEMENTE}", str(s["sem"])))
    novo_host(T_PC, "PC-IHM-" + nome, *P(300, 220), "192.168.%d.20" % b, gw)
    add(T_SIREN, "Sirene-" + nome, *P(0, 430))
    for dx, d, pot in ((110, 350, "Temperatura"), (230, 430, "Vibracao"),
                       (350, 350, "Pressao"), (470, 430, "Corrente")):
        add(T_POT, "Pot-%s-%s" % (pot, nome), *P(dx, d))
    ssid = "FL-" + nome.upper()
    novo_ap("AP-" + nome, ssid, *P(620, 220))
    novo_smartphone("Smartphone-%s-1" % nome, ssid, *P(560, 330))
    novo_smartphone("Smartphone-%s-2" % nome, ssid, *P(680, 330))
    # cabos
    sw = "Switch-" + nome
    uplink("Router-" + nome, sw)
    no_switch("SBC-Edge-" + nome, sw)
    no_switch("MCU-" + nome, sw)
    no_switch("AP-" + nome, sw, "Port 0")
    no_switch("PC-IHM-" + nome, sw)
    cabo("SBC-Edge-" + nome, "D0", "Sirene-" + nome, "D0", custom=True)
    for k, pot in enumerate(("Temperatura", "Vibracao", "Pressao", "Corrente")):
        cabo("MCU-" + nome, "A%d" % k, "Pot-%s-%s" % (pot, nome), "A0", custom=True)

# --- Cloud: Router-Cloud + Switch-Cloud + SBC-Central + PC-Monitor + PC-Operador + Server-Web
XC = 940
novo_router("Router-Cloud", XC, RC, "10.0.0.1", "10.0.0.0")
novo_switch("Switch-Cloud", XC, RC + 110)
novo_sbc("SBC-Central", XC, RC + 220, "10.0.0.10", "10.0.0.1", "Central (Python)", ler("sbc_central_main.py"))
novo_host(T_PC, "PC-Monitor", XC + 150, RC + 220, "10.0.0.20", "10.0.0.1")
novo_host(T_PC, "PC-Operador", XC + 300, RC + 220, "10.0.0.21", "10.0.0.1")
srv = novo_host(T_SERVER, "Server-Web", XC + 450, RC + 220, "10.0.0.30", "10.0.0.1")
definir_pagina(srv, ler("site_index.html"))
uplink("Router-Cloud", "Switch-Cloud")
for h in ("SBC-Central", "PC-Monitor", "PC-Operador", "Server-Web"):
    no_switch(h, "Switch-Cloud")


# --- redes de TI: Administracao (com Wi-Fi) e Engenharia/Manutencao
def rede_ti(sufixo, xr, base, ssid, pagina_srv, nome_srv):
    gw = "192.168.%d.1" % base
    novo_router("Router-" + sufixo, xr, RC, gw, "192.168.%d.0" % base, dhcp=bool(ssid))
    sw = "Switch-" + sufixo
    novo_switch(sw, xr, RC + 110)
    uplink("Router-" + sufixo, sw)
    ip = lambda n: "192.168.%d.%d" % (base, n)       # noqa: E731
    for i in range(4):
        n = "PC-%s-%d" % (sufixo, i + 1)
        novo_host(T_PC, n, xr + 130 * i, RC + 220, ip(31 + i), gw)
        no_switch(n, sw)
    for i in range(2):
        n = "Laptop-%s-%d" % (sufixo, i + 1)
        novo_host(T_LAPTOP, n, xr + 130 * i, RC + 330, ip(41 + i), gw)
        no_switch(n, sw)
    novo_host(T_PRINTER, "Printer-" + sufixo, xr + 260, RC + 330, ip(20), gw)
    no_switch("Printer-" + sufixo, sw)
    srv = novo_host(T_SERVER, nome_srv, xr + 390, RC + 330, ip(10), gw)
    definir_pagina(srv, ler(pagina_srv))
    no_switch(nome_srv, sw)
    if ssid:
        novo_ap("AP-" + sufixo, ssid, xr + 590, RC + 220)
        no_switch("AP-" + sufixo, sw, "Port 0")
        novo_smartphone("Smartphone-%s-1" % sufixo, ssid, xr + 530, RC + 330)
        novo_smartphone("Smartphone-%s-2" % sufixo, ssid, xr + 650, RC + 330)


XA, XE = 150, 1920
rede_ti("Admin", XA, 100, "ADMIN-WIFI", "site_admin.html", "Server-Arquivos")
rede_ti("Eng", XE, 110, None, "site_manutencao.html", "Server-Manutencao")

# --- WAN (roteador a roteador: crossover)
for a, ia, b, ib in wan_cabos:
    cabo(a, ia, b, ib, "eCrossOver")

# -------------------------------------------------------------- montagem
net = ref.find("NETWORK")
devs_el = net.find("DEVICES")
for d in list(devs_el):
    devs_el.remove(d)
devs_el.append(copy.deepcopy(T_PDD))           # mantém o item do rack
for d in ordem:
    devs_el.append(d)
links_el = net.find("LINKS")
for l in list(links_el):
    links_el.remove(l)
for l in links:
    links_el.append(l)

# Physical workspace: remove nós dos dispositivos antigos (SBC0, MCU0, IoT*, Switch2)
for pai in ref.find("PHYSICALWORKSPACE").iter("NODE"):
    ch = pai.find("CHILDREN")
    if ch is None:
        continue
    for n in list(ch.findall("NODE")):
        nm = n.find("NAME").text if n.find("NAME") is not None else ""
        if nm in ("SBC0", "MCU0", "IoT0", "IoT1", "IoT2", "Switch2"):
            ch.remove(n)
corp_children = corp.find("CHILDREN")
no_tpl = ET.fromstring("""<NODE><X>0</X><Y>0</Y><TYPE>6</TYPE><NAME translate="true">X</NAME><SX>1</SX><SY>1</SY>
<W>0</W><H>0</H><D>0</D><PATH isanim="false">../art/Background/grid_100x100.png</PATH><CHILDREN />
<MANUAL_SCALING>false</MANUAL_SCALING><SCALED_PIXMAP_WIDTH>0</SCALED_PIXMAP_WIDTH><SCALED_PIXMAP_HEIGHT>0</SCALED_PIXMAP_HEIGHT>
<INIT_WIDTH>0</INIT_WIDTH><INIT_HEIGHT>0</INIT_HEIGHT><INIT_DEPTH>0</INIT_DEPTH><INIT_SX>1</INIT_SX><INIT_SY>1</INIT_SY><INIT_SZ>1</INIT_SZ>
<BG_TILED>false</BG_TILED><CUSTOM_IMAGE_WIDTH>-1</CUSTOM_IMAGE_WIDTH><CUSTOM_IMAGE_HEIGHT>-1</CUSTOM_IMAGE_HEIGHT><SCALE_FACTOR>1</SCALE_FACTOR>
<UUID_STR>x</UUID_STR><SLOT>0</SLOT><SUB_SLOT>0</SUB_SLOT><ICP_CSX>0</ICP_CSX><ICP_CSY>0</ICP_CSY></NODE>""")
for nome, nid, px, py in novos_nos:
    n = copy.deepcopy(no_tpl)
    n.find("X").text, n.find("Y").text = str(px), str(py)
    n.find("NAME").text = nome
    n.find("UUID_STR").text = nid
    corp_children.append(n)

# ---------------------------------------------- áreas coloridas e notas por rede
# Cada rede tem uma cor (retangulo na area de trabalho logica) e uma nota com o conteudo.
# Os roteadores ficam em blocos lilas (a WAN). (R, G, B) em tons pastel, para os rotulos
# dos dispositivos continuarem legiveis.
RETANGULOS = []   # (x1, y1, x2, y2, cor)
NOTAS = []        # (x, y, texto)

for s in SETORES:
    xr, ry = s["x"], s["ry"]
    if s["linha"] == "cima":
        RETANGULOS.append((xr - 80, ry - 665, xr + 755, ry - 78, s["cor"]))
        ny = ry - 640
    else:
        RETANGULOS.append((xr - 80, ry + 78, xr + 755, ry + 685, s["cor"]))
        ny = ry + 510
    b, nome = s["rede"], s["nome"]
    NOTAS.append((xr - 70, ny,
                  "SETOR %s (%s) - 192.168.%d.0/24\n"
                  "Gateway: Router-%s 192.168.%d.1 (DHCP .100+)\n"
                  "Switch-%s: SBC-Edge-%s .2, MCU-%s .10,\n"
                  "PC-IHM-%s .20 (painel do setor)\n"
                  "Wi-Fi FL-%s: AP-%s + 2 smartphones\n"
                  "MCU -> SBC-Edge: telemetria UDP 5001\n"
                  "MCU: potenciometros A0-A3 (temp, vib, pressao,\n"
                  "corrente). SBC-Edge: sirene (D0)\n"
                  "SBC-Edge -> SBC-Central: UPDATE via TCP 5000"
                  % (nome.upper(), s["cn"], b, nome, b, nome, nome, nome,
                     nome, nome.upper(), nome)))

# Cloud
RETANGULOS.append((XC - 60, RC + 78, XC + 560, RC + 540, COR_CLOUD))
NOTAS.append((XC - 70, RC + 400,
              "CLOUD (amarelo) - 10.0.0.0/24\n"
              "Gateway: Router-Cloud 10.0.0.1\n"
              "SBC-Central .10: agregador FedAvg\n"
              "(TCP 5000) + painel HTTP (80)\n"
              "PC-Monitor .20 e PC-Operador .21:\n"
              "navegadores do painel\n"
              "Server-Web .30: site HTTP (80)"))
# Administracao e Engenharia
RETANGULOS.append((XA - 80, RC + 78, XA + 715, RC + 610, COR_ADMIN))
NOTAS.append((XA - 70, RC + 455,
              "ADMINISTRACAO (cinza) - 192.168.100.0/24\n"
              "Gateway: Router-Admin 192.168.100.1 (DHCP .100+)\n"
              "Server-Arquivos .10 (intranet, porta 80),\n"
              "Printer-Admin .20, PC-Admin-1..4 .31-.34,\n"
              "Laptop-Admin-1..2 .41-.42\n"
              "Wi-Fi ADMIN-WIFI: AP-Admin + 2 smartphones\n"
              "Rede de TI: nao participa do FedAvg"))
RETANGULOS.append((XE - 80, RC + 78, XE + 520, RC + 610, COR_ENG))
NOTAS.append((XE - 70, RC + 455,
              "ENGENHARIA/MANUTENCAO (verde-agua) - 192.168.110.0/24\n"
              "Gateway: Router-Eng 192.168.110.1\n"
              "Server-Manutencao .10 (ordens de servico,\n"
              "porta 80), Printer-Eng .20,\n"
              "PC-Eng-1..4 .31-.34, Laptop-Eng-1..2 .41-.42\n"
              "Rede de TI: nao participa do FedAvg"))
# WAN: um bloco lilas por roteador, uma nota e um rotulo por enlace
for nome, (d, _) in dispos.items():
    if nome.startswith("Router-"):
        x, y = int(d.find("WORKSPACE/LOGICAL/X").text), int(d.find("WORKSPACE/LOGICAL/Y").text)
        RETANGULOS.append((x - 75, y - 70, x + 75, y + 75, COR_WAN))
NOTAS.append((1020, 725,
              "WAN (lilas) - OSPF area 0, 9 roteadores, 11 enlaces /30\n"
              "So roteadores, sem hosts. Anel dos setores:\n"
              "Oeste-Norte-Nordeste-Leste-Sul-Sudoeste-Oeste.\n"
              "Cloud: liga em Norte, Admin e Eng (nao ha\n"
              "enlace Cloud-Sul: Sul chega por Leste/Sudoeste).\n"
              "Admin e Eng tambem sobem para Oeste/Nordeste."))
for i, (a, b) in enumerate(WAN):
    da, db = dispos[a][0], dispos[b][0]
    ax, ay = int(da.find("WORKSPACE/LOGICAL/X").text), int(da.find("WORKSPACE/LOGICAL/Y").text)
    bx, by = int(db.find("WORKSPACE/LOGICAL/X").text), int(db.find("WORKSPACE/LOGICAL/Y").text)
    NOTAS.append(((ax + bx) // 2 - 45, (ay + by) // 2 - 26, "172.16.0.%d/30" % (4 * i)))

for el in list(ref.find("RECTANGLES")):
    ref.find("RECTANGLES").remove(el)
for x1, y1, x2, y2, (r_, g_, b_) in RETANGULOS:
    ret = ET.SubElement(ref.find("RECTANGLES"), "RECTANGLE", uuid=uuid_str())
    for tag, val in (("TopLeftX", x1), ("TopLeftY", y1), ("BottomRightX", x2), ("BottomRightY", y2)):
        ET.SubElement(ret, tag).text = str(val)
    cor = ET.SubElement(ret, "Color")
    for tag, val in (("Red", r_), ("Green", g_), ("Blue", b_)):
        ET.SubElement(cor, tag).text = str(val)
    ET.SubElement(ret, "Filled", OUTLINECOLOR="#000000", OUTLINED="false").text = "1"
    ET.SubElement(ret, "RECTCLUSTERID").text = "1-1"
    ET.SubElement(ret, "MEM_ADDR").text = str(94850000000000 + rnd.getrandbits(32) * 16)
notas_el = ref.find("PHYSICALWORKSPACE/NOTES")
for el in list(notas_el):
    notas_el.remove(el)
for i, (x, y, texto) in enumerate(NOTAS):
    nota = ET.SubElement(notas_el, "NOTE", uuid=uuid_str())
    for tag, val in (("X", x), ("Y", y), ("Z", 40000 + i)):
        ET.SubElement(nota, tag).text = str(val)
    ET.SubElement(nota, "TEXT", translate="true").text = texto
    ET.SubElement(nota, "NOTECLUSTERID").text = "1-1"
    ET.SubElement(nota, "MEM_ADDR").text = str(94850000000000 + rnd.getrandbits(32) * 16)

xml = ET.tostring(ref, encoding="utf-8", xml_declaration=True)
SAIDA.write_bytes(encrypt_pkt(xml))
print("OK ->", SAIDA, "(%d dispositivos, %d cabos, %d roteadores)" % (len(ordem), len(links), n_roteadores))

# ------------------------------------------------ variante EXPERIMENTAL com imagens
# Gera projeto_final_equipe8_lab_SD_imagens.pkt: icones personalizados nos dispositivos e
# imagem de fundo. O formato do PIXMAPBANK (caminho + base64) vem do cenario3, mas COMO o
# dispositivo/fundo referencia a imagem nao esta em nenhum .pkt do repositorio: usei
# WORKSPACE/LOGICAL/CUSTOM_IMAGE_LOGICAL e ROOTCLUSTER/CLUSTER_BG_IMAGE com o mesmo caminho do
# PIXMAPBANK. NAO TESTADO no Packet Tracer; por isso o .pkt principal nao e alterado.
IMGS = RAIZ / "topologias/projeto_final/imagens"
ICONE_POR_PREFIXO = [  # ordem importa: o primeiro prefixo que casar vence; so usa se o PNG existir
    ("SBC-", "sbc"), ("MCU-", "mcu"), ("Server-", "servidor"), ("PC-IHM-", "ihm"), ("PC-", "pc"),
    ("Laptop-", "laptop"), ("Printer-", "impressora"), ("Router-Cloud", "cloud"), ("Router-", "roteador"),
    ("Switch-", "switch"), ("Smartphone-", "celular"), ("AP-", "ap")]
if (IMGS / "128").is_dir():
    import base64
    import io
    import re
    from PIL import Image

    banco = ref.find("PIXMAPBANK")
    for el in list(banco):
        banco.remove(el)
    vazio = ET.SubElement(banco, "IMAGE")                      # entrada vazia, como nos outros .pkt
    ET.SubElement(vazio, "IMAGE_PATH")
    ET.SubElement(vazio, "IMAGE_CONTENT")

    def registrar(chave, dados):
        im = ET.SubElement(banco, "IMAGE")
        ET.SubElement(im, "IMAGE_PATH").text = chave
        ET.SubElement(im, "IMAGE_CONTENT").text = base64.b64encode(dados).decode()

    usados_img = set()
    for d in ordem:
        nome = d.find("ENGINE/NAME").text
        for prefixo, arq in ICONE_POR_PREFIXO:
            if nome.startswith(prefixo) and (IMGS / "128" / (arq + ".png")).exists():
                chave = "imagens/%s.png" % arq
                if arq not in usados_img:
                    registrar(chave, (IMGS / "128" / (arq + ".png")).read_bytes())
                    usados_img.add(arq)
                d.find("WORKSPACE/LOGICAL/CUSTOM_IMAGE_LOGICAL").text = chave
                break
    # sirene e potenciometro sao "things": a imagem vem de THING_MODEL/SUBCOMPONENT/IMAGES
    THING = {"imagens/thing/sirene_off.png": "thing/sirene_off.png", "imagens/thing/sirene_on.png": "thing/sirene_on.png",
             "imagens/thing/pot_base.png": "thing/pot_base.png", "imagens/thing/vazio.png": "thing/vazio.png"}
    if (IMGS / "thing").is_dir():
        for chave, arq in THING.items():
            registrar(chave, (IMGS / arq).read_bytes())
        for d in ordem:
            nome = d.find("ENGINE/NAME").text
            for sc in d.iter("SUBCOMPONENT"):
                if sc.find("NAME") is None:
                    continue
                imgs = sc.find("IMAGES")
                if nome.startswith("Sirene-"):
                    novo = ["imagens/thing/sirene_off.png", "imagens/thing/sirene_on.png"]
                elif nome.startswith("Pot-"):
                    novo = ["imagens/thing/pot_base.png"] if sc.find("NAME").text == "lines" else ["imagens/thing/vazio.png"]
                else:
                    continue
                for i, el in enumerate(imgs):
                    el.text = novo[i]
    # o fundo ja traz a planta com os setores: sem retangulos coloridos, so as notas (sem o nome da cor)
    for el in list(ref.find("RECTANGLES")):
        ref.find("RECTANGLES").remove(el)
    for t in ref.iter("TEXT"):
        if t.text:
            t.text = re.sub(r" \((azul|verde|laranja|rosa|ciano|lima|amarelo|cinza|verde-agua|lilas)\)", "", t.text)
    fundo = Image.open(IMGS / "fundo.jpg").convert("RGB").resize((2600, 2600), Image.LANCZOS)
    buf = io.BytesIO()
    fundo.save(buf, "JPEG", quality=82)
    registrar("imagens/fundo.jpg", buf.getvalue())
    next(ref.iter("CLUSTER_BG_IMAGE")).text = "imagens/fundo.jpg"
    SAIDA_IMG = SAIDA.with_name(SAIDA.stem + "_imagens.pkt")
    SAIDA_IMG.write_bytes(encrypt_pkt(ET.tostring(ref, encoding="utf-8", xml_declaration=True)))
    print("OK ->", SAIDA_IMG, "(experimental: %d icones + fundo)" % len(usados_img))
