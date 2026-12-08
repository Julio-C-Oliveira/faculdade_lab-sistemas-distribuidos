#!/usr/bin/env python3
"""Gera topologias/projeto_final/projeto_final_equipe8_lab_SD.pkt.

Usa como molde:
  - modelos/referencia_sbc_mcu.pkt  (salvo no PT 9.0.1 com SBC, MCU, Siren,
    Potentiometer e Switch 2960; tambem fornece o esqueleto do documento);
  - modelos/nm_iot_1cfe.xml         (modulo Ethernet do SBC/MCU, extraido dos
    exemplos do Packet Tracer; o SBC/MCU so vem com Wi-Fi);
  - topologias/cenario_01/*.pkt     (Router-PT-Empty e PC-PT).

Uso:  python3 ferramentas/gerar_projeto_final.py
"""
import copy
import random
import re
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
T_ROUTER = next(d for d in cen1.iter("DEVICE") if d.find("ENGINE/TYPE").text == "Router")
T_PC = next(d for d in cen1.iter("DEVICE") if d.find("ENGINE/TYPE").text == "Pc")
T_SERVER = next(d for d in cen1.iter("DEVICE") if d.find("ENGINE/TYPE").text == "Server")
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


# ---------------------------------------------------------- PASTA FÍSICA
corp = next(n for n in ref.find("PHYSICALWORKSPACE").iter("NODE")
            if n.find("NAME") is not None and n.find("NAME").text == "Corporate Office")
PASTA_CORP = T_SBC.find("WORKSPACE/PHYSICAL_CPUR/PARENT_PATH").text
assert PASTA_CORP.endswith(corp.find("UUID_STR").text)

# ------------------------------------------------------------------ plano
MASC24, MASC30 = "255.255.255.0", "255.255.255.252"
dispos = {}   # nome -> (elemento, save_ref)
ordem = []


def add(molde, nome, x, y, px, py):
    d, r = novo_dispositivo(molde, nome, x, y, px, py)
    dispos[nome] = (d, r)
    ordem.append(d)
    return d


# --- roteadores (Router-PT-Empty com 3 módulos Gigabit: Gi0/0, Gi1/0, Gi2/0)
def novo_router(nome, x, y, px, lan_ip, wan, ospf_nets, dhcp=None):
    r = add(T_ROUTER, nome, x, y, px, 600)
    eng = r.find("ENGINE")
    slots = eng.find("MODULE").findall("SLOT")
    base = next(s.find("MODULE") for s in slots if s.find("MODULE") is not None)
    for s in slots:
        s.remove(s.find("MODULE")) if s.find("MODULE") is not None else None
    for i in range(3):
        slots[i].append(copy.deepcopy(base))
    aleatorizar_macs(eng)
    ifaces = {"GigabitEthernet0/0": lan_ip}
    ifaces.update(wan)
    portas = portas_ip(eng)
    nomes = ["GigabitEthernet0/0", "GigabitEthernet1/0", "GigabitEthernet2/0"]
    cfg = ["!", "version 12.2", "no service timestamps log datetime msec",
           "no service timestamps debug datetime msec", "no service password-encryption",
           "!", "hostname " + nome, "!"]
    if dhcp:   # pool para os smartphones (.100 em diante); .1-.99 ficam fora do pool
        rede = dhcp.rsplit(".", 1)[0]
        cfg += ["ip dhcp excluded-address %s.1 %s.99" % (rede, rede), "!",
                "ip dhcp pool LAN-" + nome.split("-")[1].upper(),
                " network %s %s" % (dhcp, MASC24), " default-router %s.1" % rede, "!"]
    cfg += ["no ip cef", "no ipv6 cef", "!"]
    for porta, nm in zip(portas, nomes):
        ip, masc = ifaces[nm]
        porta.find("IP").text = ip
        porta.find("SUBNET").text = masc
        cfg += ["interface " + nm, " ip address %s %s" % (ip, masc), " duplex auto", " speed auto", "!"]
    cfg += ["router ospf 1", " log-adjacency-changes"]
    cfg += [" network %s %s area 0" % n for n in ospf_nets]
    cfg += ["!", "ip classless", "!", "line con 0", "!", "line aux 0", "!", "line vty 0 4", " login", "!", "end"]
    definir_config(eng, cfg)
    return r


novo_router("Router-Norte", 300, 230, 60,
            ("192.168.10.1", MASC24),
            {"GigabitEthernet1/0": ("172.16.0.1", MASC30), "GigabitEthernet2/0": ("172.16.0.9", MASC30)},
            [("192.168.10.0", "0.0.0.255"), ("172.16.0.0", "0.0.0.3"), ("172.16.0.8", "0.0.0.3")],
            dhcp="192.168.10.0")
novo_router("Router-Sul", 1100, 230, 120,
            ("192.168.20.1", MASC24),
            {"GigabitEthernet1/0": ("172.16.0.2", MASC30), "GigabitEthernet2/0": ("172.16.0.5", MASC30)},
            [("192.168.20.0", "0.0.0.255"), ("172.16.0.0", "0.0.0.3"), ("172.16.0.4", "0.0.0.3")],
            dhcp="192.168.20.0")
novo_router("Router-Cloud", 700, 90, 180,
            ("10.0.0.1", MASC24),
            {"GigabitEthernet1/0": ("172.16.0.6", MASC30), "GigabitEthernet2/0": ("172.16.0.10", MASC30)},
            [("10.0.0.0", "0.0.0.255"), ("172.16.0.4", "0.0.0.3"), ("172.16.0.8", "0.0.0.3")])


# --- switches 2960
def novo_switch(nome, x, y, px):
    s = add(T_SW, nome, x, y, px, 700)
    eng = s.find("ENGINE")
    for tag in ("RUNNINGCONFIG", "STARTUPCONFIG"):
        for l in eng.find(tag):
            if l.text and l.text.startswith("hostname "):
                l.text = "hostname " + nome
    return s


novo_switch("Switch-Norte", 300, 380, 240)
novo_switch("Switch-Sul", 1100, 380, 300)
novo_switch("Switch-Cloud", 700, 230, 360)


# --- SBC / MCU / IoT
def novo_sbc(nome, x, y, px, ip, gw, nome_pasta, codigo):
    d = add(T_SBC, nome, x, y, px, 800)
    p = instalar_ethernet_iot(d)
    configurar_ip(d.find("ENGINE"), p, ip, MASC24, gw)
    escrever_codigo(d, nome_pasta, "main.py", codigo)
    return d


def novo_mcu(nome, x, y, px, ip, gw, codigo):
    d = add(T_MCU, nome, x, y, px, 900)
    p = instalar_ethernet_iot(d)
    configurar_ip(d.find("ENGINE"), p, ip, MASC24, gw)
    escrever_codigo(d, "Telemetria (Python)", "main.py", codigo)
    return d


def ler(nome):
    return (SCRIPTS / nome).read_text()


for setor, dx, base in (("Norte", 0, 10), ("Sul", 800, 20)):
    gw = "192.168.%d.1" % base
    edge_ip = "192.168.%d.2" % base
    novo_sbc("SBC-Edge-" + setor, 200 + dx, 540, 420 + (0 if setor == "Norte" else 60), edge_ip, gw,
             "Edge (Python)", ler("sbc_edge_main.py").replace("{SETOR}", setor.upper()))
    novo_mcu("MCU-" + setor, 420 + dx, 540, 480 + (0 if setor == "Norte" else 60), "192.168.%d.10" % base, gw,
             ler("mcu_main.py").replace("{SETOR}", setor).replace("{EDGE_IP}", edge_ip)
                  .replace("{SEMENTE}", "11" if setor == "Norte" else "23"))
    add(T_SIREN, "Sirene-" + setor, 80 + dx, 680, 540 + (0 if setor == "Norte" else 60), 800)
    add(T_POT, "Pot-Temperatura-" + setor, 360 + dx, 680, 600 + (0 if setor == "Norte" else 60), 800)
    add(T_POT, "Pot-Vibracao-" + setor, 500 + dx, 680, 660 + (0 if setor == "Norte" else 60), 800)
    add(T_POT, "Pot-Pressao-" + setor, 640 + dx, 680, 720 + (0 if setor == "Norte" else 60), 800)
    add(T_POT, "Pot-Corrente-" + setor, 780 + dx, 680, 780 + (0 if setor == "Norte" else 60), 800)

novo_sbc("SBC-Central", 600, 380, 720, "10.0.0.10", "10.0.0.1", "Central (Python)", ler("sbc_central_main.py"))

pc = add(T_PC, "PC-Monitor", 800, 380, 780, 800)
eng = pc.find("ENGINE")
configurar_ip(eng, next(p for p in portas_ip(eng) if p.find("TYPE").text == "eCopperFastEthernet"),
              "10.0.0.20", MASC24, "10.0.0.1")

# --- Server-Web: hospeda o site (HTTP porta 80)
srv = add(T_SERVER, "Server-Web", 950, 380, 840, 800)
eng = srv.find("ENGINE")
configurar_ip(eng, next(p for p in portas_ip(eng) if p.find("TYPE").text == "eCopperFastEthernet"),
              "10.0.0.30", MASC24, "10.0.0.1")
pagina = next(f for f in eng.find("FILE_MANAGER").iter("FILE")
              if f.find("NAME") is not None and f.find("NAME").text == "index.html"
              and f.find("FILE_CONTENT").attrib.get("class") == "CHttpPage")
pagina.find("FILE_CONTENT/TEXT").text = ler("site_index.html")
eng.find("HTTP_SERVER/ENABLED").text = "1"

# --- Monitores moveis: 1 access point por setor + 2 smartphones por AP (Wi-Fi aberto)
def novo_ap(nome, ssid, x, y, px):
    d = add(T_AP, nome, x, y, px, 1000)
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


def novo_smartphone(nome, ssid, x, y, px):
    d = add(T_PHONE, nome, x, y, px, 1100)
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


# Posição do AP e dos 2 smartphones de cada setor. No Sul ficam à direita do Switch-Sul:
# à esquerda cairiam em cima do PC-Monitor/Server-Web, dentro da área da rede Cloud.
POS_WIFI = {"Norte": ((100, 400), [(50, 470), (150, 470)]),
            "Sul": ((1350, 390), [(1310, 460), (1420, 460)])}
for setor, dx, base in (("Norte", 0, 10), ("Sul", 800, 20)):
    ssid = "FL-" + setor.upper()
    gw = "192.168.%d.1" % base
    (ap_x, ap_y), fones = POS_WIFI[setor]
    novo_ap("AP-" + setor, ssid, ap_x, ap_y, 900 + (0 if setor == "Norte" else 60))
    for i in (1, 2):
        fx, fy = fones[i - 1]
        novo_smartphone("Smartphone-%s-%d" % (setor, i), ssid, fx, fy,
                        960 + 30 * i + (0 if setor == "Norte" else 120))

# ------------------------------------------------------------------ cabos
links = []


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


for s in ("Norte", "Sul"):
    sw = "Switch-" + s
    cabo("Router-" + s, "GigabitEthernet0/0", sw, "GigabitEthernet0/1")
    cabo("SBC-Edge-" + s, "FastEthernet0", sw, "FastEthernet0/1")
    cabo("MCU-" + s, "FastEthernet0", sw, "FastEthernet0/2")
    cabo("AP-" + s, "Port 0", sw, "FastEthernet0/3")
    cabo("SBC-Edge-" + s, "D0", "Sirene-" + s, "D0", custom=True)
    cabo("MCU-" + s, "A0", "Pot-Temperatura-" + s, "A0", custom=True)
    cabo("MCU-" + s, "A1", "Pot-Vibracao-" + s, "A0", custom=True)
    cabo("MCU-" + s, "A2", "Pot-Pressao-" + s, "A0", custom=True)
    cabo("MCU-" + s, "A3", "Pot-Corrente-" + s, "A0", custom=True)
cabo("Router-Cloud", "GigabitEthernet0/0", "Switch-Cloud", "GigabitEthernet0/1")
cabo("SBC-Central", "FastEthernet0", "Switch-Cloud", "FastEthernet0/1")
cabo("PC-Monitor", "FastEthernet0", "Switch-Cloud", "FastEthernet0/2")
cabo("Server-Web", "FastEthernet0", "Switch-Cloud", "FastEthernet0/3")
# WAN (roteador a roteador: crossover)
cabo("Router-Norte", "GigabitEthernet1/0", "Router-Sul", "GigabitEthernet1/0", "eCrossOver")
cabo("Router-Sul", "GigabitEthernet2/0", "Router-Cloud", "GigabitEthernet1/0", "eCrossOver")
cabo("Router-Norte", "GigabitEthernet2/0", "Router-Cloud", "GigabitEthernet2/0", "eCrossOver")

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
rack_nomes = {"Power Distribution Device0"}
for pai in ref.find("PHYSICALWORKSPACE").iter("NODE"):
    ch = pai.find("CHILDREN")
    if ch is None:
        continue
    for n in list(ch.findall("NODE")):
        nm = n.find("NAME").text if n.find("NAME") is not None else ""
        if nm in ("SBC0", "MCU0", "IoT0", "IoT1", "IoT2", "Switch2"):
            ch.remove(n)
modelo_no = None
corp_children = corp.find("CHILDREN")
# molde de nó vindo do SBC0 original
for n in ET.fromstring(ET.tostring(ref.find("PHYSICALWORKSPACE"))).iter("NODE"):
    pass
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

# Switch-Cloud ficaria sem nó no rack: já tem nó livre como os demais (ok).

# ---------------------------------------------- áreas coloridas e notas por rede
# Retângulos e notas ficam na área de trabalho lógica (mesmas coordenadas dos dispositivos).
# Cada rede tem uma cor; a rede de um setor tem forma de "L" (duas faixas), para não invadir
# a área da Cloud, que fica no meio. Retângulos sem contorno, para as faixas se fundirem.
# (R, G, B) em tons pastel, para os rótulos dos dispositivos continuarem legíveis.
COR_NORTE, COR_SUL = (170, 205, 255), (175, 235, 175)
COR_CLOUD, COR_WAN = (255, 235, 150), (215, 190, 250)
RETANGULOS = [  # (x1, y1, x2, y2, cor)
    (-40, 325, 510, 520, COR_NORTE), (-40, 500, 830, 775, COR_NORTE),      # Setor Norte
    (835, 500, 1660, 775, COR_SUL), (1045, 325, 1490, 520, COR_SUL),       # Setor Sul
    (530, 185, 1020, 460, COR_CLOUD),                                      # Cloud
    (230, 160, 370, 300, COR_WAN), (1030, 160, 1170, 300, COR_WAN),        # WAN: um bloco por roteador
    (630, 20, 770, 150, COR_WAN),
]
NOTAS = [  # (x, y, texto)
    (-40, 785, "SETOR NORTE (azul) - 192.168.10.0/24\n"
               "Gateway: Router-Norte 192.168.10.1 (DHCP .100+)\n"
               "Switch-Norte: SBC-Edge-Norte .2 e MCU-Norte .10\n"
               "Wi-Fi FL-NORTE: AP-Norte + 2 smartphones\n"
               "MCU -> SBC-Edge: telemetria UDP 5001\n"
               "MCU: potenciometros A0-A3 (temp, vib, pressao,\n"
               "corrente). SBC-Edge: sirene (D0)\n"
               "SBC-Edge -> SBC-Central: UPDATE via TCP 5000"),
    (835, 785, "SETOR SUL (verde) - 192.168.20.0/24\n"
               "Gateway: Router-Sul 192.168.20.1 (DHCP .100+)\n"
               "Switch-Sul: SBC-Edge-Sul .2 e MCU-Sul .10\n"
               "Wi-Fi FL-SUL: AP-Sul + 2 smartphones\n"
               "MCU -> SBC-Edge: telemetria UDP 5001\n"
               "MCU: potenciometros A0-A3 (temp, vib, pressao,\n"
               "corrente). SBC-Edge: sirene (D0)\n"
               "SBC-Edge -> SBC-Central: UPDATE via TCP 5000"),
    (830, 10, "CLOUD (amarelo) - 10.0.0.0/24\n"
              "Gateway: Router-Cloud 10.0.0.1\n"
              "SBC-Central .10: agregador FedAvg\n"
              "(TCP 5000) + painel HTTP (80)\n"
              "PC-Monitor .20: navegador do painel\n"
              "Server-Web .30: site HTTP (80)"),
    (380, 5, "WAN (lilas) - OSPF area 0, enlaces /30\n"
             "So roteadores: Router-Norte, Router-Sul,\n"
             "Router-Cloud (triangulo, sem hosts)\n"
             "Norte-Sul: 172.16.0.0/30\n"
             "Sul-Cloud: 172.16.0.4/30\n"
             "Norte-Cloud: 172.16.0.8/30"),
    (400, 212, "172.16.0.0/30"), (455, 152, "172.16.0.8/30"), (850, 153, "172.16.0.4/30"),
]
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
print("OK ->", SAIDA, "(%d dispositivos, %d cabos)" % (len(ordem), len(links)))
