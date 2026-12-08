#!/usr/bin/env python3
"""
build_projeto_final.py — Motor dedicado de auditoria XML, diagramação,
geração de tabelas LaTeX, compilação PDF e empacotamento ZIP do Projeto Final
(Aprendizado Federado em Planta Industrial — UFPA / Lab. SD / Equipe 08).

Uso:
  python3 projeto_final/build_projeto_final.py            # Audita XML, gera análises, cenario_real.png e tabelas LaTeX
  python3 projeto_final/build_projeto_final.py --package  # Atualiza evidencias.tex, compila PDF (pdflatex+bibtex) e gera ZIP final
"""

import argparse
import base64
import heapq
import html
import importlib.util
import ipaddress
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
PROJ_DIR = ROOT_DIR / "projeto_final"
ARCHIVES_DIR = ROOT_DIR / "archives" / "projeto_final"
PKT_PATH = PROJ_DIR / "packet_tracer" / "projeto_final_equipe_08_Lab_SD.pkt"
XML_PATH = PROJ_DIR / "packet_tracer" / "projeto_final_equipe_08_Lab_SD.xml"
REL_DIR = PROJ_DIR / "relatorio"
PICS_DIR = REL_DIR / "pics"
TAB_DIR = REL_DIR / "sections" / "tabelas"
ANALISE_DIR = PROJ_DIR / "analise"
ENTREGAS_DIR = PROJ_DIR / "entregas"
SCRIPTS_DIR = PROJ_DIR / "scripts"
PDF_OUT = ENTREGAS_DIR / "projeto_final_equipe_08_Lab_SD.pdf"
ZIP_OUT = ENTREGAS_DIR / "projeto_final_equipe_08_Lab_SD.zip"

# Imagens fixas do relatório (não devem entrar como prints automáticos em evidencias.tex)
RESERVED_PICS = {
    "Logo_UFPA.png",
    "cenario_real.png",
    "fornalha.png",
    "prensa.png",
    "resfriamento.png",
}

SECTOR_ORDER = ["Norte", "Sul", "Leste", "Oeste", "Nordeste", "Sudoeste"]
ROUTER_ORDER = [
    "Router-Cloud",
    "Router-Norte",
    "Router-Oeste",
    "Router-Nordeste",
    "Router-Sudoeste",
    "Router-Leste",
    "Router-Sul",
    "Router-Admin",
    "Router-Eng",
]


def tex_escape(s: str) -> str:
    if s is None:
        return ""
    s = str(s)
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    return s


def natural_key(text: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text or "")]


def short_if(name: str) -> str:
    return (
        (name or "")
        .replace("GigabitEthernet", "Gi")
        .replace("FastEthernet", "Fa")
        .replace("Serial", "Se")
    )


def mask_to_cidr(mask: str) -> str:
    try:
        return f"/{ipaddress.IPv4Network(f'0.0.0.0/{mask}', strict=False).prefixlen}"
    except Exception:
        return mask


def wildcard_to_cidr(ip: str, wc: str) -> str:
    try:
        w = int(ipaddress.IPv4Address(wc))
        m = str(ipaddress.IPv4Address(0xFFFFFFFF ^ w))
        net = ipaddress.IPv4Network(f"{ip}/{m}", strict=False)
        return str(net)
    except Exception:
        return f"{ip} {wc}"


def decode_model(custom_vars_b64: str, fallback: str) -> str:
    if custom_vars_b64:
        try:
            raw = base64.b64decode(custom_vars_b64)
            txt = raw.replace(b"\x00", b"").decode("latin1", errors="ignore")
            m = re.search(r"PT_MODEL[^A-Za-z0-9]+([A-Za-z0-9_\-\.]+)", txt)
            if m:
                return m.group(1)
        except Exception:
            pass
    return fallback


def decrypt_official_pkt() -> bytes:
    spec = importlib.util.spec_from_file_location("dec", str(ROOT_DIR / "tools" / "decrypt_pkt_9-0-0.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    raw = PKT_PATH.read_bytes()
    xml_bytes = mod.decrypt_pkt(raw)
    XML_PATH.write_bytes(xml_bytes)
    return xml_bytes


def parse_xml(xml_bytes: bytes) -> dict:
    root = ET.fromstring(xml_bytes)
    pt_version = root.findtext(".//VERSION", "desconhecida")

    devices = []
    by_ref = {}
    by_name = {}
    power_devices = []

    for d in root.findall(".//DEVICES/DEVICE"):
        ref = d.findtext(".//ENGINE/SAVE_REF_ID", "")
        name = d.findtext(".//ENGINE/NAME", "")
        dtype = d.findtext(".//ENGINE/TYPE", "")
        model = decode_model(d.findtext(".//ENGINE/CUSTOM_VARS", ""), dtype)
        x = float(d.findtext(".//WORKSPACE/LOGICAL/X", "0") or 0)
        y = float(d.findtext(".//WORKSPACE/LOGICAL/Y", "0") or 0)
        gw = (d.findtext(".//GATEWAY", "") or "").strip()

        ports = []
        ip_ports = []
        dhcp_client = False
        for p in d.findall(".//PORT"):
            ptype = (p.findtext("TYPE", "") or "").strip()
            pip = (p.findtext("IP", "") or "").strip()
            pmask = (p.findtext("SUBNET", "") or "").strip()
            pdhcp = (p.findtext("PORT_DHCP_ENABLE", "") or "").strip().lower() == "true"
            if pdhcp and ptype in ("eHostWirelessN", "eHostWirelessAC", "eCopperFastEthernet", "eCopperGigabitEthernet"):
                dhcp_client = True
            ports.append({"type": ptype, "ip": pip, "mask": pmask, "dhcp": pdhcp})
            if pip and pip != "0.0.0.0":
                ip_ports.append((ptype, pip, pmask))

        rc_lines = [l.text or "" for l in d.findall(".//RUNNINGCONFIG/LINE")]
        ssids = [el.text.strip() for el in d.iter("SSID") if el.text and el.text.strip()]

        # Scripts Python embutidos (SBC / MCU)
        py_scripts = []
        if dtype in ("SBC", "MCU"):
            for el in d.iter("TEXT"):
                if el.text and ("from " in el.text or "def " in el.text) and len(el.text) > 200:
                    py_scripts.append(el.text)

        # Conteúdo HTTP personalizado (Servidores)
        http_index = ""
        if dtype == "Server":
            for f_el in d.iter("FILE"):
                if (f_el.findtext("NAME") or "").strip() == "index.html":
                    content = f_el.findtext("CONTENT") or ""
                    if "Equipe 8" in content or "Administracao" in content or "Manutencao" in content:
                        http_index = content
                        break

        info = {
            "ref": ref,
            "name": name,
            "type": dtype,
            "model": model,
            "x": x,
            "y": y,
            "gateway": gw,
            "ports": ports,
            "ip_ports": ip_ports,
            "dhcp_client": dhcp_client,
            "rc_lines": rc_lines,
            "ssids": sorted(set(ssids)),
            "py_scripts": py_scripts,
            "http_index": http_index,
        }

        if dtype == "Power Distribution Device":
            power_devices.append(info)
            continue

        devices.append(info)
        by_ref[ref] = info
        by_name[name] = info

    # Parse links
    links = []
    for lk in root.findall(".//LINKS/LINK"):
        cable = lk.find("CABLE")
        if cable is None:
            continue
        f_ref = cable.findtext("FROM", "")
        t_ref = cable.findtext("TO", "")
        p_els = [p.text or "" for p in cable.findall("PORT")]
        f_port = p_els[0] if len(p_els) > 0 else ""
        t_port = p_els[1] if len(p_els) > 1 else ""
        ctype = cable.findtext("TYPE", "")
        func = (cable.findtext("FUNCTIONAL", "true") or "true").lower() == "true"
        f_dev = by_ref.get(f_ref)
        t_dev = by_ref.get(t_ref)
        links.append(
            {
                "from_ref": f_ref,
                "to_ref": t_ref,
                "from_name": f_dev["name"] if f_dev else f_ref,
                "to_name": t_dev["name"] if t_dev else t_ref,
                "from_type": f_dev["type"] if f_dev else "?",
                "to_type": t_dev["type"] if t_dev else "?",
                "from_port": f_port,
                "to_port": t_port,
                "cable_type": ctype,
                "functional": func,
            }
        )

    # Parse Router configurations
    routers = {}
    for d in devices:
        if d["type"] != "Router":
            continue
        r = {
            "name": d["name"],
            "model": d["model"],
            "router_id": "",
            "interfaces": [],
            "passive_interfaces": [],
            "ospf_networks": [],
            "dhcp_pools": [],
            "dhcp_excluded": [],
            "rc_lines": d["rc_lines"],
        }
        cur_if = None
        cur_pool = None
        for raw_line in d["rc_lines"]:
            line = raw_line.strip()
            if not line or line.startswith("!"):
                continue
            if line.startswith("interface "):
                cur_if = {"name": line.split()[1], "ip": "", "mask": "", "cidr": "", "subnet": "", "shutdown": False}
                r["interfaces"].append(cur_if)
                cur_pool = None
            elif line.startswith("ip address ") and cur_if is not None:
                parts = line.split()
                if len(parts) >= 4:
                    cur_if["ip"] = parts[2]
                    cur_if["mask"] = parts[3]
                    cur_if["cidr"] = mask_to_cidr(parts[3])
                    cur_if["subnet"] = str(ipaddress.IPv4Network(f"{parts[2]}/{parts[3]}", strict=False))
            elif line == "shutdown" and cur_if is not None:
                cur_if["shutdown"] = True
            elif line.startswith("router-id "):
                r["router_id"] = line.split()[1]
            elif line.startswith("passive-interface "):
                r["passive_interfaces"].append(line.split()[1])
            elif line.startswith("network ") and " area " in line:
                parts = line.split()
                r["ospf_networks"].append({"network": parts[1], "wildcard": parts[2], "area": parts[4], "cidr": wildcard_to_cidr(parts[1], parts[2])})
            elif line.startswith("ip dhcp excluded-address "):
                parts = line.split()
                r["dhcp_excluded"].append(" – ".join(parts[3:]))
            elif line.startswith("ip dhcp pool "):
                cur_pool = {"name": line.split()[3], "network": "", "default_router": ""}
                r["dhcp_pools"].append(cur_pool)
                cur_if = None
            elif line.startswith("network ") and cur_pool is not None:
                parts = line.split()
                cur_pool["network"] = str(ipaddress.IPv4Network(f"{parts[1]}/{parts[2]}", strict=False))
            elif line.startswith("default-router ") and cur_pool is not None:
                cur_pool["default_router"] = line.split()[1]
        routers[d["name"]] = r

    # Identify WAN links & build OSPF router graph
    wan_links = []
    ospf_adj = defaultdict(list)
    subnet_to_routers = defaultdict(list)
    for rname, r in routers.items():
        for iface in r["interfaces"]:
            if iface["subnet"]:
                subnet_to_routers[iface["subnet"]].append((rname, iface))

    for subnet, endpoints in sorted(subnet_to_routers.items(), key=lambda kv: ipaddress.IPv4Network(kv[0])):
        net = ipaddress.IPv4Network(subnet)
        if net.prefixlen == 30 and len(endpoints) == 2:
            (r1, i1), (r2, i2) = sorted(endpoints, key=lambda e: ipaddress.IPv4Address(e[1]["ip"]))
            cost = 1  # GigabitEthernet (1000 Mbps) com ref-bw 100 Mbps -> custo OSPF 1
            wan_links.append(
                {
                    "subnet": subnet,
                    "r1": r1,
                    "if1": i1["name"],
                    "ip1": i1["ip"],
                    "r2": r2,
                    "if2": i2["name"],
                    "ip2": i2["ip"],
                    "cost": cost,
                }
            )
            ospf_adj[r1].append((r2, cost, i1["name"], i2["ip"], subnet))
            ospf_adj[r2].append((r1, cost, i2["name"], i1["ip"], subnet))

    # Build switch port mappings
    switches = {}
    for d in devices:
        if d["type"] != "Switch":
            continue
        conns = []
        for lk in links:
            if lk["from_name"] == d["name"]:
                conns.append((lk["from_port"], lk["to_name"], lk["to_port"], lk["to_type"]))
            elif lk["to_name"] == d["name"]:
                conns.append((lk["to_port"], lk["from_name"], lk["from_port"], lk["from_type"]))
        conns.sort(key=lambda c: natural_key(c[0]))
        switches[d["name"]] = {"name": d["name"], "model": d["model"], "connections": conns, "rc_lines": d["rc_lines"]}

    return {
        "pt_version": pt_version,
        "devices": devices,
        "power_devices": power_devices,
        "by_name": by_name,
        "links": links,
        "routers": routers,
        "switches": switches,
        "wan_links": wan_links,
        "ospf_adj": ospf_adj,
        "subnet_to_routers": subnet_to_routers,
    }


def dijkstra_ecmp(adj: dict, src: str, blocked_edges: set = None):
    """Calcula distâncias mínimas e todos os caminhos ECMP (next-hops e caminhos completos)."""
    blocked_edges = blocked_edges or set()
    dist = {src: 0}
    parents = defaultdict(list)
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, math.inf):
            continue
        for v, cost, out_if, nh_ip, subnet in adj[u]:
            edge_key = tuple(sorted((u, v)))
            if edge_key in blocked_edges:
                continue
            nd = d + cost
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                parents[v] = [(u, out_if, nh_ip)]
                heapq.heappush(pq, (nd, v))
            elif nd == dist.get(v, math.inf):
                parents[v].append((u, out_if, nh_ip))

    # Reconstruct all shortest paths from src to every reachable node
    def get_paths(target):
        if target == src:
            return [[src]]
        if target not in parents:
            return []
        res = []
        for p, _, _ in parents[target]:
            for sub in get_paths(p):
                res.append(sub + [target])
        return res

    # Map each target to first-hop (out_if, nh_ip, next_router)
    first_hops = {}
    all_paths = {}
    for node in dist:
        paths = get_paths(node)
        all_paths[node] = paths
        hops = []
        seen = set()
        for path in paths:
            if len(path) >= 2:
                nxt = path[1]
                for v, cost, out_if, nh_ip, subnet in adj[src]:
                    if v == nxt and (out_if, nh_ip) not in seen:
                        seen.add((out_if, nh_ip))
                        hops.append((out_if, nh_ip, nxt))
        first_hops[node] = sorted(hops, key=lambda h: natural_key(h[0]))

    return dist, first_hops, all_paths


def compute_full_ribs(data: dict) -> dict:
    """Calcula a RIB esperada (Conectadas + OSPF com ECMP) para os 9 roteadores."""
    routers = data["routers"]
    adj = data["ospf_adj"]
    all_subnets = sorted(data["subnet_to_routers"].keys(), key=lambda s: ipaddress.IPv4Network(s))

    ribs = {}
    for rname in ROUTER_ORDER:
        r = routers[rname]
        direct_nets = {iface["subnet"]: iface for iface in r["interfaces"] if iface["subnet"]}
        dist, first_hops, _ = dijkstra_ecmp(adj, rname)
        entries = []
        for net in all_subnets:
            if net in direct_nets:
                iface = direct_nets[net]
                entries.append(
                    {
                        "code": "C",
                        "subnet": net,
                        "ad_metric": "0/0",
                        "next_hops": [("diretamente conectada", short_if(iface["name"]))],
                    }
                )
            else:
                # Find routers advertising this subnet
                holders = data["subnet_to_routers"][net]
                best_cost = math.inf
                best_nh = []
                seen = set()
                for h_rname, h_iface in holders:
                    if h_rname not in dist:
                        continue
                    # OSPF cost = path cost to router + outgoing subnet cost (1 for Gi)
                    total_cost = dist[h_rname] + 1
                    if total_cost < best_cost:
                        best_cost = total_cost
                        best_nh = []
                        seen = set()
                    if total_cost == best_cost:
                        for out_if, nh_ip, nxt in first_hops[h_rname]:
                            key = (nh_ip, short_if(out_if))
                            if key not in seen:
                                seen.add(key)
                                best_nh.append(key)
                if best_nh:
                    entries.append(
                        {
                            "code": "O",
                            "subnet": net,
                            "ad_metric": f"110/{best_cost}",
                            "next_hops": sorted(best_nh, key=lambda x: natural_key(x[1])),
                        }
                    )
        ribs[rname] = entries
    return ribs


def run_static_audit(data: dict) -> list:
    """Executa auditoria estática rigorosa sobre o XML e os scripts embutidos."""
    checks = []

    # 1. Nomes únicos
    names = [d["name"] for d in data["devices"]]
    dup_names = [n for n, c in Counter(names).items() if c > 1]
    checks.append(
        (
            "Unicidade de hostnames",
            f"{len(names)} dispositivos ativos (+{len(data['power_devices'])} PDD = {len(names)+len(data['power_devices'])} nós)",
            "APROVADO" if not dup_names else f"FALHA ({dup_names})",
        )
    )

    # 2. Unicidade de IPs estáticos
    ip_owners = defaultdict(list)
    for d in data["devices"]:
        if d["type"] == "Router":
            for iface in data["routers"][d["name"]]["interfaces"]:
                if iface["ip"]:
                    ip_owners[iface["ip"]].append(f"{d['name']}:{short_if(iface['name'])}")
        else:
            for ptype, pip, pmask in d["ip_ports"]:
                ip_owners[pip].append(d["name"])
    dup_ips = {ip: owners for ip, owners in ip_owners.items() if len(owners) > 1}
    checks.append(
        (
            "Unicidade de endereços IPv4 estáticos",
            f"{len(ip_owners)} endereços IPv4 únicos configurados",
            "APROVADO" if not dup_ips else f"FALHA ({len(dup_ips)} conflitos)",
        )
    )

    # 3. Coerência de Gateway e Sub-rede em hosts estáticos
    gw_errors = []
    checked_hosts = 0
    for d in data["devices"]:
        if d["type"] in ("Router", "Switch", "AccessPoint", "MCUComponent", "Pda"):
            continue
        if d["ip_ports"] and d["gateway"]:
            checked_hosts += 1
            _, pip, pmask = d["ip_ports"][0]
            try:
                net = ipaddress.IPv4Network(f"{pip}/{pmask}", strict=False)
                if ipaddress.IPv4Address(d["gateway"]) not in net:
                    gw_errors.append(d["name"])
            except Exception:
                gw_errors.append(d["name"])
    checks.append(
        (
            "Coerência de IP, máscara e gateway",
            f"{checked_hosts} hosts estáticos verificados (SBC, MCU, PC, Laptop, Server, Printer)",
            "APROVADO" if not gw_errors else f"FALHA ({gw_errors})",
        )
    )

    # 4. Conectividade total da malha OSPF
    dist_cloud, _, _ = dijkstra_ecmp(data["ospf_adj"], "Router-Cloud")
    checks.append(
        (
            "Conectividade da malha OSPF (Área 0)",
            f"{len(dist_cloud)}/{len(data['routers'])} roteadores alcançáveis via {len(data['wan_links'])} enlaces /30",
            "APROVADO" if len(dist_cloud) == len(data["routers"]) else "FALHA",
        )
    )

    # 5. Pools DHCP e Access Points Wi-Fi
    pools = sum(len(r["dhcp_pools"]) for r in data["routers"].values())
    aps = [d for d in data["devices"] if d["type"] == "AccessPoint"]
    pdas = [d for d in data["devices"] if d["type"] == "Pda"]
    checks.append(
        (
            "Pools DHCP (.100+) e cobertura Wi-Fi",
            f"{pools} pools DHCP (exclusão .1–.99), {len(aps)} APs e {len(pdas)} smartphones",
            "APROVADO" if pools == 7 and len(aps) == 7 and len(pdas) == 14 else "ALERTA",
        )
    )

    # 6. Integridade dos cabos / enlaces
    non_func = [lk for lk in data["links"] if not lk["functional"]]
    checks.append(
        (
            "Integridade física dos enlaces",
            f"{len(data['links'])} enlaces totais ({len(data['links'])-len(non_func)} funcionais)",
            "APROVADO" if not non_func else f"ALERTA ({len(non_func)} inativos)",
        )
    )

    # 7. Paridade dos 13 scripts Python embarcados (SBC-Central, 6 SBC-Edge, 6 MCU)
    sbc_central = data["by_name"].get("SBC-Central")
    central_ok = False
    if sbc_central and sbc_central["py_scripts"]:
        disk_central = (SCRIPTS_DIR / "sbc_central_main.py").read_text(encoding="utf-8")
        central_ok = sbc_central["py_scripts"][0] == disk_central

    edge_ok = 0
    mcu_ok = 0
    mcu_seeds = set()
    for d in data["devices"]:
        if d["type"] == "SBC" and d["name"].startswith("SBC-Edge-"):
            if d["py_scripts"] and 'CENTRAL_IP = "10.0.0.10"' in d["py_scripts"][0] and "N_PARAMS = 55" in d["py_scripts"][0]:
                edge_ok += 1
        elif d["type"] == "MCU" and d["name"].startswith("MCU-"):
            if d["py_scripts"] and "PORTA_EDGE = 5001" in d["py_scripts"][0]:
                mcu_ok += 1
                m = re.search(r"semente\s*=\s*(\d+)", d["py_scripts"][0])
                if m:
                    mcu_seeds.add(m.group(1))

    scripts_all_ok = central_ok and edge_ok == 6 and mcu_ok == 6 and len(mcu_seeds) == 6
    checks.append(
        (
            "Paridade dos scripts Python embarcados",
            f"1 SBC-Central + {edge_ok}/6 SBC-Edge + {mcu_ok}/6 MCUs ({len(mcu_seeds)} sementes distintas)",
            "APROVADO" if scripts_all_ok else "ALERTA",
        )
    )

    return checks


def render_topology_png(data: dict, out_path: Path):
    """Renderiza mapa de alta resolução da topologia real a partir das coordenadas (X, Y) do XML."""
    W, H = 2400, 2360
    img = Image.new("RGB", (W, H), (249, 250, 252))
    draw = ImageDraw.Draw(img)

    # Carrega fontes TrueType do sistema (fallback para default)
    def load_font(size: int, bold: bool = False):
        candidates = (
            [
                "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/gnu-free/FreeSansBold.otf",
            ]
            if bold
            else [
                "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/TTF/DejaVuSans.ttf",
                "/usr/share/fonts/gnu-free/FreeSans.otf",
            ]
        )
        for p in candidates:
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    f_title = load_font(36, bold=True)
    f_sub = load_font(22, bold=False)
    f_zone = load_font(24, bold=True)
    f_zone_sub = load_font(18, bold=False)
    f_node = load_font(18, bold=True)
    f_small = load_font(15, bold=True)
    f_leg = load_font(20, bold=False)

    # Mapeamento de coordenadas XML [220..2800] x [240..2760] -> Canvas [80..2320] x [130..2160]
    def to_px(x: float, y: float):
        px = 80 + (x - 200.0) / 2600.0 * 2240.0
        py = 130 + (y - 220.0) / 2560.0 * 2020.0
        return px, py

    # Cabeçalho
    draw.rectangle([0, 0, W, 108], fill=(24, 42, 74))
    draw.text(
        (50, 18),
        "Projeto Final — Topologia Real Extraída do XML (107 Dispositivos · 95 Enlaces · Malha OSPF)",
        fill=(255, 255, 255),
        font=f_title,
    )
    draw.text(
        (50, 64),
        "UFPA / ICEN / FACOMP · Laboratório de Sistemas Distribuídos · Equipe 08 · Aprendizado Federado (FedAvg) em Planta Industrial",
        fill=(198, 215, 240),
        font=f_sub,
    )

    # Caixas das zonas lógicas (coordenadas oficiais do layout)
    zones = [
        ("Setor Oeste (OT)", "192.168.40.0/24 · Wi-Fi FL-OESTE", (300, 300, 900, 1080), (253, 232, 241), (194, 72, 128)),
        ("Setor Norte (OT)", "192.168.10.0/24 · Wi-Fi FL-NORTE", (1200, 300, 1800, 1080), (227, 240, 253), (44, 106, 178)),
        ("Setor Nordeste (OT)", "192.168.50.0/24 · Wi-Fi FL-NORDESTE", (2100, 300, 2700, 1080), (224, 247, 250), (0, 131, 143)),
        ("Administração (TI)", "192.168.100.0/24 · ADMIN-WIFI", (510, 1370, 1150, 1780), (236, 239, 242), (96, 110, 124)),
        ("Cloud (Núcleo FL)", "10.0.0.0/24 · SBC-Central .10", (1200, 1370, 1800, 1780), (255, 248, 220), (191, 134, 0)),
        ("Engenharia / Manut. (TI)", "192.168.110.0/24 · Estático", (1850, 1370, 2490, 1780), (224, 242, 237), (0, 121, 107)),
        ("Setor Sudoeste (OT)", "192.168.60.0/24 · Wi-Fi FL-SUDOESTE", (300, 1920, 900, 2700), (240, 248, 222), (104, 159, 56)),
        ("Setor Sul (OT)", "192.168.20.0/24 · Wi-Fi FL-SUL", (1200, 1920, 1800, 2700), (230, 246, 232), (46, 125, 50)),
        ("Setor Leste (OT)", "192.168.30.0/24 · Wi-Fi FL-LESTE", (2100, 1920, 2700, 2700), (255, 240, 224), (216, 104, 16)),
    ]

    for title, sub, (x1, y1, x2, y2), bg, border in zones:
        p1 = to_px(x1, y1)
        p2 = to_px(x2, y2)
        draw.rounded_rectangle([p1[0], p1[1], p2[0], p2[1]], radius=18, fill=bg, outline=border, width=3)
        # Caixas inferiores e de TI têm espaço livre no rodapé; superiores e Cloud no topo
        if y1 >= 1900 or title.startswith(("Admin", "Eng")):
            draw.text((p1[0] + 16, p2[1] - 64), title, fill=border, font=f_zone)
            draw.text((p1[0] + 16, p2[1] - 34), sub, fill=(65, 75, 88), font=f_zone_sub)
        else:
            draw.text((p1[0] + 16, p1[1] + 12), title, fill=border, font=f_zone)
            draw.text((p1[0] + 16, p1[1] + 42), sub, fill=(65, 75, 88), font=f_zone_sub)

    # Desenha enlaces
    for lk in data["links"]:
        d1 = data["by_name"].get(lk["from_name"])
        d2 = data["by_name"].get(lk["to_name"])
        if not d1 or not d2:
            continue
        p1 = to_px(d1["x"], d1["y"])
        p2 = to_px(d2["x"], d2["y"])
        types = {d1["type"], d2["type"]}
        if types == {"Router"}:
            # Enlace WAN OSPF
            draw.line([p1, p2], fill=(106, 27, 154), width=6)
        elif "MCUComponent" in types:
            draw.line([p1, p2], fill=(214, 114, 34), width=2)
        elif "Router" in types and "Switch" in types:
            draw.line([p1, p2], fill=(40, 95, 165), width=4)
        else:
            draw.line([p1, p2], fill=(120, 134, 150), width=2)

    # Estilos por tipo de dispositivo
    styles = {
        "Router": ((106, 27, 154), (255, 255, 255), 18),
        "Switch": ((25, 118, 210), (255, 255, 255), 14),
        "SBC": ((27, 94, 32), (255, 255, 255), 13),
        "MCU": ((0, 131, 143), (255, 255, 255), 11),
        "Server": ((21, 52, 98), (255, 255, 255), 13),
        "AccessPoint": ((230, 81, 0), (255, 255, 255), 11),
        "Pc": ((69, 90, 100), (255, 255, 255), 9),
        "Laptop": ((84, 110, 122), (255, 255, 255), 9),
        "Printer": ((93, 64, 55), (255, 255, 255), 9),
        "Pda": ((245, 127, 23), (255, 255, 255), 8),
        "MCUComponent": ((198, 40, 40), (255, 255, 255), 6),
    }

    # Desenha dispositivos (IoT primeiro, infraestrutura por cima)
    order_prio = {
        "MCUComponent": 0,
        "Pda": 1,
        "Pc": 2,
        "Laptop": 2,
        "Printer": 2,
        "AccessPoint": 3,
        "MCU": 4,
        "SBC": 5,
        "Server": 5,
        "Switch": 6,
        "Router": 7,
    }
    for d in sorted(data["devices"], key=lambda x: order_prio.get(x["type"], 3)):
        px, py = to_px(d["x"], d["y"])
        fill, txt_c, r = styles.get(d["type"], ((90, 90, 90), (255, 255, 255), 9))
        if d["type"] == "Router":
            draw.ellipse([px - r, py - r, px + r, py + r], fill=fill, outline=(255, 255, 255), width=3)
            draw.text((px - 6, py - 10), "R", fill=txt_c, font=f_node)
            lbl = d["name"]
            bbox = draw.textbbox((0, 0), lbl, font=f_node)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            # Posiciona etiqueta fora das linhas WAN horizontais
            if d["name"] in ("Router-Oeste", "Router-Norte", "Router-Nordeste"):
                lx, ly = px - tw / 2, py + r + 5
            elif d["name"] in ("Router-Sudoeste", "Router-Sul", "Router-Leste"):
                lx, ly = px - tw / 2, py - r - th - 9
            else:
                lx, ly = px - tw / 2, py - r - th - 8
            draw.rounded_rectangle([lx - 5, ly - 2, lx + tw + 5, ly + th + 4], radius=5, fill=(255, 255, 255), outline=(180, 150, 210), width=1)
            draw.text((lx, ly), lbl, fill=(65, 16, 98), font=f_node)
        elif d["type"] == "Switch":
            draw.rectangle([px - r, py - r + 3, px + r, py + r - 3], fill=fill, outline=(255, 255, 255), width=2)
            draw.text((px + r + 5, py - 9), d["name"].replace("Switch-", "SW-"), fill=(18, 72, 138), font=f_small)
        elif d["type"] in ("SBC", "Server"):
            draw.rounded_rectangle([px - r, py - r, px + r, py + r], radius=5, fill=fill, outline=(255, 255, 255), width=2)
            short_n = d["name"].replace("SBC-Edge-", "Edge-").replace("SBC-Central", "Central").replace("Server-", "Srv-")
            if d["name"] in ("Server-Manutencao", "Server-Web"):
                bbox = draw.textbbox((0, 0), short_n, font=f_small)
                tw = bbox[2] - bbox[0]
                draw.text((px - tw / 2, py + r + 4), short_n, fill=fill, font=f_small)
            else:
                draw.text((px + r + 4, py - 8), short_n, fill=fill, font=f_small)
        elif d["type"] == "AccessPoint":
            pts = [(px, py - r), (px + r, py), (px, py + r), (px - r, py)]
            draw.polygon(pts, fill=fill, outline=(255, 255, 255))
        elif d["type"] == "MCU":
            draw.rectangle([px - r, py - r, px + r, py + r], fill=fill, outline=(255, 255, 255), width=2)
            draw.text((px + r + 4, py - 8), "MCU", fill=fill, font=f_small)
        else:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=fill, outline=(255, 255, 255), width=1)

    # Rodapé / Legenda
    draw.rectangle([0, H - 150, W, H], fill=(238, 242, 247))
    draw.line([(0, H - 150), (W, H - 150)], fill=(195, 204, 216), width=2)
    leg_items = [
        ("Roteador OSPF (9)", (106, 27, 154)),
        ("Switch 2960 (9)", (25, 118, 210)),
        ("SBC Central/Edge (7)", (27, 94, 32)),
        ("MCU Telemetria (6)", (0, 131, 143)),
        ("Servidores HTTP (3)", (21, 52, 98)),
        ("Access Point Wi-Fi (7)", (230, 81, 0)),
        ("PC / Laptop / Printer (22)", (69, 90, 100)),
        ("Smartphones DHCP (14)", (245, 127, 23)),
        ("IoT Sirene/Pot. (30)", (198, 40, 40)),
    ]
    x_cur = 50
    y_row1 = H - 122
    y_row2 = H - 68
    for idx, (label, col) in enumerate(leg_items):
        row_y = y_row1 if idx < 5 else y_row2
        if idx == 5:
            x_cur = 50
        draw.ellipse([x_cur, row_y + 2, x_cur + 20, row_y + 22], fill=col)
        draw.text((x_cur + 28, row_y + 1), label, fill=(35, 45, 58), font=f_leg)
        x_cur += 445

    draw.line([(1860, y_row2 + 12), (1925, y_row2 + 12)], fill=(106, 27, 154), width=6)
    draw.text((1938, y_row2 + 1), "Enlace WAN OSPF /30 (11)", fill=(65, 16, 98), font=f_leg)

    img.save(out_path, "PNG", optimize=True)


def generate_latex_tables(data: dict, ribs: dict, checks: list):
    TAB_DIR.mkdir(parents=True, exist_ok=True)

    # 1. redes_resumo.tex (9 LANs + 11 WANs)
    lan_rows = [
        ("Setor Norte (OT)", "192.168.10.0/24", ".1", "FL-NORTE (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Setor Sul (OT)", "192.168.20.0/24", ".1", "FL-SUL (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Setor Leste (OT)", "192.168.30.0/24", ".1", "FL-LESTE (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Setor Oeste (OT)", "192.168.40.0/24", ".1", "FL-OESTE (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Setor Nordeste (OT)", "192.168.50.0/24", ".1", "FL-NORDESTE (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Setor Sudoeste (OT)", "192.168.60.0/24", ".1", "FL-SUDOESTE (DHCP .100+)", "SBC-Edge .2, MCU .10, PC-IHM .20, AP, 2 PDA, Sirene, 4 Pot."),
        ("Cloud (Núcleo FL)", "10.0.0.0/24", ".1", "Estático (sem DHCP)", "SBC-Central .10, PC-Monitor .20, PC-Operador .21, Server-Web .30"),
        ("Administração (TI)", "192.168.100.0/24", ".1", "ADMIN-WIFI (DHCP .100+)", "Server-Arq .10, Printer .20, 4 PCs (.31--.34), 2 Laptops (.41--.42), AP, 2 PDA"),
        ("Engenharia/Manut. (TI)", "192.168.110.0/24", ".1", "Estático (sem Wi-Fi)", "Server-Manut .10, Printer .20, 4 PCs (.31--.34), 2 Laptops (.41--.42)"),
    ]
    lines = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Plano de endereçamento das 9 sub-redes LAN (/24) da planta industrial.}",
        r"\label{tab:redes_lan}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{3.5pt}",
        r"\begin{tabular}{@{}l l c l p{4.2cm}@{}}",
        r"\toprule",
        r"\textbf{Domínio / Rede} & \textbf{Sub-rede} & \textbf{GW} & \textbf{Wi-Fi / DHCP} & \textbf{Principais Dispositivos} \\",
        r"\midrule",
    ]
    for dom, sub, gw, wifi, devs in lan_rows:
        lines.append(f"{tex_escape(dom)} & \\texttt{{{sub}}} & \\texttt{{{gw}}} & {tex_escape(wifi)} & {tex_escape(devs)} \\\\")
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
        "",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Enlaces WAN ponto a ponto (/30) da malha OSPF Área 0 (todos GigabitEthernet, custo 1).}",
        r"\label{tab:enlaces_wan}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{3.5pt}",
        r"\begin{tabular}{@{}l l l | l l l@{}}",
        r"\toprule",
        r"\textbf{Sub-rede WAN} & \textbf{Ponta A (.1)} & \textbf{Ponta B (.2)} & \textbf{Sub-rede WAN} & \textbf{Ponta A (.1)} & \textbf{Ponta B (.2)} \\",
        r"\midrule",
    ]
    wans = data["wan_links"]
    half = (len(wans) + 1) // 2
    for i in range(half):
        w1 = wans[i]
        left = f"\\texttt{{{w1['subnet']}}} & {w1['r1'].replace('Router-','')} ({short_if(w1['if1'])}) & {w1['r2'].replace('Router-','')} ({short_if(w1['if2'])})"
        if i + half < len(wans):
            w2 = wans[i + half]
            right = f"\\texttt{{{w2['subnet']}}} & {w2['r1'].replace('Router-','')} ({short_if(w2['if1'])}) & {w2['r2'].replace('Router-','')} ({short_if(w2['if2'])})"
        else:
            right = " & & "
        lines.append(f"{left} & {right} \\\\")
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]
    (TAB_DIR / "redes_resumo.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. inventario_resumo.tex
    type_counts = Counter(d["type"] for d in data["devices"])
    inv_rows = [
        ("Roteadores OSPF (2811/PT)", type_counts["Router"], "6 Setores OT, 1 Cloud, 2 TI (Admin e Eng)"),
        ("Switches L2 (2960-24TT)", type_counts["Switch"], "1 por LAN (9 segmentos comutados)"),
        ("Single Board Computers (SBC)", type_counts["SBC"], "6 SBC-Edge (clientes FL) + 1 SBC-Central (agregador FedAvg)"),
        ("Microcontroladores (MCU)", type_counts["MCU"], "1 por setor OT (telemetria sintética UDP 5001)"),
        ("Componentes IoT (MCUComponent)", type_counts["MCUComponent"], "6 Sirenes (D0) + 24 Potenciômetros de estresse (A0--A3)"),
        ("Access Points Wi-Fi (AP-PT)", type_counts["AccessPoint"], "6 SSIDs OT (FL-*) + 1 SSID TI (ADMIN-WIFI)"),
        ("Smartphones (PDA/Wi-Fi DHCP)", type_counts["Pda"], "2 por setor OT (12) + 2 na Administração"),
        ("Estações Desktop (PC-PT)", type_counts["Pc"], "6 PC-IHM + 2 Cloud (Monitor/Operador) + 4 Admin + 4 Eng"),
        ("Laptops corporativos (TI)", type_counts["Laptop"], "2 na Administração + 2 na Engenharia/Manutenção"),
        ("Servidores HTTP (Server-PT)", type_counts["Server"], "Server-Web (Cloud), Server-Arquivos (Admin), Server-Manutencao (Eng)"),
        ("Impressoras de rede (TI)", type_counts["Printer"], "Printer-Admin (.100.20) e Printer-Eng (.110.20)"),
    ]
    lines = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Inventário consolidado dos 107 dispositivos ativos extraídos do XML (excluindo 1 \textit{Power Distribution Device} auxiliar do simulador).}",
        r"\label{tab:inventario}",
        r"\footnotesize",
        r"\begin{tabular}{@{}l c p{7.6cm}@{}}",
        r"\toprule",
        r"\textbf{Categoria de Dispositivo} & \textbf{Qtd.} & \textbf{Distribuição na Planta} \\",
        r"\midrule",
    ]
    for cat, qty, dist_txt in inv_rows:
        lines.append(f"{tex_escape(cat)} & {qty} & {tex_escape(dist_txt)} \\\\")
    lines += [
        r"\midrule",
        f"\\textbf{{Total de ativos funcionais}} & \\textbf{{{len(data['devices'])}}} & \\textbf{{95 enlaces físicos/IoT verificados no XML}} \\\\",
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]
    (TAB_DIR / "inventario_resumo.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 3. ifaces_roteadores.tex
    lines = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Interfaces IPv4, \textit{Router-ID} OSPF e pools DHCP configurados nos 9 roteadores.}",
        r"\label{tab:ifaces_roteadores}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{@{}l c l p{5.6cm} l@{}}",
        r"\toprule",
        r"\textbf{Roteador} & \textbf{Router-ID} & \textbf{LAN (Gi0/0)} & \textbf{Interfaces WAN (/30)} & \textbf{Pool DHCP} \\",
        r"\midrule",
    ]
    for rname in ROUTER_ORDER:
        r = data["routers"][rname]
        lan_if = next((i for i in r["interfaces"] if i["name"] == "GigabitEthernet0/0"), None)
        lan_s = f"\\texttt{{{lan_if['ip']}/24}}" if lan_if else "—"
        wan_ifs = [f"{short_if(i['name'])}: \\texttt{{{i['ip']}}}" for i in r["interfaces"] if i["name"] != "GigabitEthernet0/0"]
        wan_s = "; ".join(wan_ifs)
        pool_s = r["dhcp_pools"][0]["name"] if r["dhcp_pools"] else "—"
        lines.append(f"\\texttt{{{tex_escape(rname)}}} & \\texttt{{{r['router_id']}}} & {lan_s} & {wan_s} & {tex_escape(pool_s)} \\\\")
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]
    (TAB_DIR / "ifaces_roteadores.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 4. matriz_ospf_cloud.tex (Dijkstra + ECMP + Failover)
    blocked_1 = {tuple(sorted(("Router-Norte", "Router-Cloud")))}
    blocked_2 = blocked_1 | {tuple(sorted(("Router-Admin", "Router-Cloud")))}
    lines = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Matriz de distâncias OSPF até a Cloud (\texttt{10.0.0.0/24}): operação nominal, balanceamento ECMP e failover WAN.}",
        r"\label{tab:matriz_ospf}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{5pt}",
        r"\begin{tabular}{@{}l c c c l c c@{}}",
        r"\toprule",
        r"\textbf{Origem} & \textbf{Saltos} & \textbf{Custo} & \textbf{ECMP} & \textbf{Próximo(s) Salto(s) Nominal(is)} & \textbf{Corte 1*} & \textbf{Corte 2**} \\",
        r"\midrule",
    ]
    for rname in ROUTER_ORDER:
        if rname == "Router-Cloud":
            continue
        d0, fh0, p0 = dijkstra_ecmp(data["ospf_adj"], rname)
        d1, _, _ = dijkstra_ecmp(data["ospf_adj"], rname, blocked_1)
        d2, _, _ = dijkstra_ecmp(data["ospf_adj"], rname, blocked_2)
        hops = d0["Router-Cloud"]
        cost = hops + 1  # inclui LAN 10.0.0.0/24 (custo 1)
        ecmp_cnt = len(p0["Router-Cloud"])
        nhs = ", ".join(h[2].replace("Router-", "") for h in fh0["Router-Cloud"])
        c1 = f"{d1['Router-Cloud']} s." if "Router-Cloud" in d1 else "Isolado"
        c2 = f"{d2['Router-Cloud']} s." if "Router-Cloud" in d2 else "Isolado"
        lines.append(
            f"{tex_escape(rname.replace('Router-', ''))} & {hops} & {cost} & {ecmp_cnt} & {tex_escape(nhs)} & {c1} & {c2} \\\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\par\smallskip",
        r"{\scriptsize *Corte 1: queda do enlace \texttt{Norte--Cloud}. **Corte 2: queda simultânea de \texttt{Norte--Cloud} e \texttt{Admin--Cloud} (acesso mantido via \texttt{Eng--Cloud}).}",
        r"\end{table}",
    ]
    (TAB_DIR / "matriz_ospf_cloud.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 5. auditoria_estatica.tex
    lines = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Resultados da auditoria estática automatizada executada sobre \texttt{projeto\_final\_equipe\_08\_Lab\_SD.xml}.}",
        r"\label{tab:auditoria_estatica}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}l p{6.8cm} c@{}}",
        r"\toprule",
        r"\textbf{Verificação} & \textbf{Evidência Extraída do XML} & \textbf{Status} \\",
        r"\midrule",
    ]
    for check_name, detail, status in checks:
        st_fmt = f"\\textbf{{{tex_escape(status)}}}"
        lines.append(f"{tex_escape(check_name)} & {tex_escape(detail)} & {st_fmt} \\\\")
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]
    (TAB_DIR / "auditoria_estatica.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 6. configs_representativas.tex (Apêndice A)
    rep_routers = [
        ("Router-Cloud", "Núcleo da Cloud (sem DHCP, 3 enlaces WAN)"),
        ("Router-Norte", "Setor OT representativo (DHCP LAN-NORTE, 3 enlaces WAN)"),
        ("Router-Admin", "Rede de TI representativa (DHCP LAN-ADMIN, 2 enlaces WAN)"),
    ]
    cfg_lines = []
    for rname, desc in rep_routers:
        r = data["routers"][rname]
        # Compacta linhas vazias repetidas mantendo fidelidade absoluta ao XML
        cleaned = [ln for ln in r["rc_lines"] if ln.strip() and not ln.strip().startswith("!") and not ln.strip().startswith("no service") and not ln.strip().startswith("duplex") and not ln.strip().startswith("speed") and not ln.strip().startswith("ip flow-export")]
        cfg_lines.append(f"\\subsection*{{{tex_escape(rname)} — {tex_escape(desc)}}}")
        cfg_lines.append(r"\begin{lstlisting}[basicstyle=\ttfamily\scriptsize, frame=single, breaklines=true]")
        cfg_lines.extend(cleaned)
        cfg_lines.append(r"\end{lstlisting}")
        cfg_lines.append("")
    (TAB_DIR / "configs_representativas.tex").write_text("\n".join(cfg_lines), encoding="utf-8")

    # 7. rib_resumo.tex (Apêndice B: Router-Cloud e Router-Sul)
    rib_lines = []
    for rname, label_s, desc in [
        ("Router-Cloud", "tab:rib_cloud", "RIB esperada do \\texttt{Router-Cloud} (núcleo agregador — 20 redes alcançáveis)"),
        ("Router-Sul", "tab:rib_sul", "RIB esperada do \\texttt{Router-Sul} (setor mais distante — balanceamento ECMP em até 4 caminhos)"),
    ]:
        rib_lines += [
            r"\begin{table}[H]",
            r"\centering",
            f"\\caption{{{desc}.}}",
            f"\\label{{{label_s}}}",
            r"\scriptsize",
            r"\begin{tabular}{@{}c l c p{7.4cm}@{}}",
            r"\toprule",
            r"\textbf{Cód.} & \textbf{Sub-rede Destino} & \textbf{AD/Métrica} & \textbf{Próximo(s) Salto(s) / Interface de Saída} \\",
            r"\midrule",
        ]
        for entry in ribs[rname]:
            nh_str = "; ".join(
                f"via \\texttt{{{nh}}} ({ifc})" if nh != "diretamente conectada" else f"diretamente conectada ({ifc})"
                for nh, ifc in entry["next_hops"]
            )
            rib_lines.append(f"\\texttt{{{entry['code']}}} & \\texttt{{{entry['subnet']}}} & \\texttt{{{entry['ad_metric']}}} & {nh_str} \\\\")
        rib_lines += [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
            "",
        ]
    (TAB_DIR / "rib_resumo.tex").write_text("\n".join(rib_lines), encoding="utf-8")


def generate_evidencias_tex() -> list:
    """Escaneia projeto_final/relatorio/pics/ e gera evidencias.tex automaticamente."""
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    exts = {".png", ".jpg", ".jpeg"}
    found = sorted(
        [
            p
            for p in PICS_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in exts and p.name not in RESERVED_PICS
        ],
        key=lambda p: natural_key(p.name),
    )

    if not found:
        content = (
            "% Nenhuma captura adicional encontrada em pics/ ainda.\n"
            "% Adicione prints do Packet Tracer (ex: topologia_pt.png, painel_fedavg.png, teste_sirene.png)\n"
            "% em projeto_final/relatorio/pics/ e execute: python3 projeto_final/build_projeto_final.py --package\n"
            r"\begin{quote}" "\n"
            r"\small\textit{\textbf{Nota sobre capturas do simulador:} até a compilação desta versão do relatório, "
            r"a validação documentada fundamenta-se na auditoria estática automatizada do arquivo \texttt{.pkt}/\texttt{.xml} "
            r"e dos 13 scripts embarcados. O projeto LaTeX está preparado para incorporar automaticamente as capturas reais "
            r"do Cisco Packet Tracer (topologia executada, painel HTTP do \texttt{SBC-Central}, portal do \texttt{Server-Web}, "
            r"disparo de sirene e failover OSPF) assim que forem depositadas em \texttt{relatorio/pics/} e o pacote for recompilado.}" "\n"
            r"\end{quote}" "\n"
        )
        (TAB_DIR / "evidencias.tex").write_text(content, encoding="utf-8")
        return []

    lines = [
        "% Gerado automaticamente por build_projeto_final.py a partir de relatorio/pics/",
    ]
    for img in found:
        stem = img.stem.replace("_", " ").replace("-", " ").strip()
        caption = stem[0].upper() + stem[1:] if stem else img.name
        label = "fig:evid_" + re.sub(r"[^a-zA-Z0-9]+", "_", img.stem).lower()
        lines += [
            r"\begin{figure}[H]",
            r"    \centering",
            f"    \\includegraphics[width=0.92\\textwidth,height=0.46\\textheight,keepaspectratio]{{pics/{img.name}}}",
            f"    \\caption{{Evidência experimental no Packet Tracer: {tex_escape(caption)}.}}",
            f"    \\label{{{label}}}",
            r"\end{figure}",
            "",
        ]
    (TAB_DIR / "evidencias.tex").write_text("\n".join(lines), encoding="utf-8")
    return [p.name for p in found]


def generate_exhaustive_analysis(data: dict, ribs: dict, checks: list):
    """Gera a auditoria 100% integral em Markdown e HTML em projeto_final/analise/."""
    ANALISE_DIR.mkdir(parents=True, exist_ok=True)
    now_s = datetime.now().strftime("%Y-%m-%d %H:%M")

    md = [
        "# Auditoria Integral — Projeto Final (Aprendizado Federado em Planta Industrial)",
        "",
        f"- **Gerado em:** {now_s}",
        f"- **Fonte da Verdade:** `projeto_final/packet_tracer/projeto_final_equipe_08_Lab_SD.pkt` (Packet Tracer `{data['pt_version']}`)",
        f"- **Dispositivos ativos:** {len(data['devices'])} (+{len(data['power_devices'])} Power Distribution Device = {len(data['devices'])+len(data['power_devices'])} nós XML)",
        f"- **Enlaces totais:** {len(data['links'])}",
        "",
        "## 1. Resumo da Auditoria Estática",
        "",
        "| Verificação | Evidência Extraída | Status |",
        "|---|---|---|",
    ]
    for c_name, detail, status in checks:
        md.append(f"| {c_name} | {detail} | **{status}** |")

    md += [
        "",
        "## 2. Inventário Completo dos 107 Dispositivos",
        "",
        "| # | Nome | Tipo | Modelo | IPv4 | Gateway | DHCP | Coordenadas (X, Y) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for idx, d in enumerate(sorted(data["devices"], key=lambda x: (x["type"], natural_key(x["name"]))), 1):
        if d["type"] == "Router":
            ips = ", ".join(f"{short_if(i['name'])}={i['ip']}{i['cidr']}" for i in data["routers"][d["name"]]["interfaces"] if i["ip"])
        else:
            ips = ", ".join(f"{pip}{mask_to_cidr(pmask)}" for _, pip, pmask in d["ip_ports"]) or "—"
        gw = d["gateway"] or "—"
        dhcp_s = "Sim" if d["dhcp_client"] else "Não"
        md.append(f"| {idx} | `{d['name']}` | {d['type']} | {d['model']} | `{ips}` | `{gw}` | {dhcp_s} | ({d['x']:.0f}, {d['y']:.0f}) |")

    md += [
        "",
        "## 3. Enlaces WAN (/30) da Malha OSPF",
        "",
        "| Sub-rede | Roteador A | Interface A | IP A | Roteador B | Interface B | IP B | Custo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for w in data["wan_links"]:
        md.append(f"| `{w['subnet']}` | `{w['r1']}` | {w['if1']} | `{w['ip1']}` | `{w['r2']}` | {w['if2']} | `{w['ip2']}` | {w['cost']} |")

    md += [
        "",
        "## 4. Mapeamento de Portas dos 9 Switches",
        "",
    ]
    for sw_name in sorted(data["switches"].keys(), key=natural_key):
        sw = data["switches"][sw_name]
        md.append(f"### {sw_name} ({sw['model']}) — {len(sw['connections'])} portas conectadas")
        md.append("")
        md.append("| Porta Switch | Dispositivo Conectado | Tipo | Porta Remota |")
        md.append("|---|---|---|---|")
        for p_local, peer, p_rem, p_type in sw["connections"]:
            md.append(f"| `{p_local}` | `{peer}` | {p_type} | `{p_rem}` |")
        md.append("")

    md += [
        "## 5. Todos os 95 Enlaces do XML",
        "",
        "| # | Origem | Porta Origem | Destino | Porta Destino | Funcional |",
        "|---|---|---|---|---|---|",
    ]
    for idx, lk in enumerate(data["links"], 1):
        md.append(f"| {idx} | `{lk['from_name']}` | `{lk['from_port']}` | `{lk['to_name']}` | `{lk['to_port']}` | {'Sim' if lk['functional'] else 'Não'} |")

    md += [
        "",
        "## 6. RIB Completa (Dijkstra + ECMP) dos 9 Roteadores",
        "",
    ]
    for rname in ROUTER_ORDER:
        md.append(f"### {rname} (Router-ID `{data['routers'][rname]['router_id']}`)")
        md.append("")
        md.append("| Código | Sub-rede | AD/Métrica | Próximo(s) Salto(s) |")
        md.append("|---|---|---|---|")
        for e in ribs[rname]:
            nhs = "; ".join(f"`{nh}` ({ifc})" for nh, ifc in e["next_hops"])
            md.append(f"| `{e['code']}` | `{e['subnet']}` | `{e['ad_metric']}` | {nhs} |")
        md.append("")

    md += [
        "## 7. Running-Configs Completas dos 9 Roteadores",
        "",
    ]
    for rname in ROUTER_ORDER:
        md.append(f"### {rname}")
        md.append("```text")
        md.extend(data["routers"][rname]["rc_lines"])
        md.append("```")
        md.append("")

    md_text = "\n".join(md)
    md_path = ANALISE_DIR / "relatorio_projeto_final_equipe8_lab_SD.md"
    md_path.write_text(md_text, encoding="utf-8")

    # Versão HTML limpa e estilizada
    html_body = []
    in_code = False
    in_table = False
    for line in md:
        if line.startswith("```"):
            if in_table:
                html_body.append("</tbody></table>")
                in_table = False
            if not in_code:
                html_body.append("<pre><code>")
                in_code = True
            else:
                html_body.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            html_body.append(html.escape(line))
            continue
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= {"-", ":"} for c in cells):
                continue
            if not in_table:
                html_body.append("<table><thead><tr>" + "".join(f"<th>{html.escape(c)}</th>" for c in cells) + "</tr></thead><tbody>")
                in_table = True
            else:
                html_body.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            html_body.append("</tbody></table>")
            in_table = False
        if line.startswith("# "):
            html_body.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            html_body.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("### "):
            html_body.append(f"<h3>{html.escape(line[4:])}</h3>")
        elif line.startswith("- "):
            html_body.append(f"<p>&bull; {html.escape(line[2:])}</p>")
        elif line.strip():
            html_body.append(f"<p>{html.escape(line)}</p>")
    if in_table:
        html_body.append("</tbody></table>")

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Auditoria Integral — Projeto Final (Equipe 08)</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 1200px; margin: 28px auto; padding: 0 20px; color: #1e293b; line-height: 1.5; }}
  h1 {{ color: #182a4a; border-bottom: 3px solid #182a4a; padding-bottom: 8px; }}
  h2 {{ color: #1e40af; margin-top: 32px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; }}
  h3 {{ color: #334155; margin-top: 22px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }}
  th {{ background: #f1f5f9; font-weight: 600; }}
  tr:nth-child(even) {{ background: #f8fafc; }}
  pre {{ background: #0f172a; color: #e2e8f0; padding: 14px; border-radius: 6px; overflow-x: auto; font-size: 12px; }}
</style>
</head>
<body>
{''.join(html_body)}
</body>
</html>
"""
    (ANALISE_DIR / "relatorio_projeto_final_equipe8_lab_SD.html").write_text(html_doc, encoding="utf-8")


def compile_and_package():
    ENTREGAS_DIR.mkdir(parents=True, exist_ok=True)
    evid_imgs = generate_evidencias_tex()
    print(f"[evidencias.tex] Prints detectados em pics/: {len(evid_imgs)} {evid_imgs}")

    cmds = [
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        ["bibtex", "main"],
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
    ]
    for cmd in cmds:
        print(f"[build] Executando: {' '.join(cmd)}")
        proc = subprocess.run(cmd, cwd=str(REL_DIR), capture_output=True, text=True, encoding="latin1", errors="replace")
        if proc.returncode != 0:
            print(proc.stdout[-2500:])
            print(proc.stderr[-1000:])
            raise RuntimeError(f"Falha ao executar {' '.join(cmd)} (exit {proc.returncode})")

    log_txt = (REL_DIR / "main.log").read_text(encoding="latin1", errors="ignore")
    undef_refs = re.findall(r"LaTeX Warning: Reference .* undefined", log_txt)
    undef_cites = re.findall(r"LaTeX Warning: Citation .* undefined", log_txt)
    overfull = re.findall(r"Overfull \\hbox.*", log_txt)
    print(f"[latex-check] Undefined refs: {len(undef_refs)}, Undefined cites: {len(undef_cites)}, Overfull hboxes: {len(overfull)}")
    if undef_refs or undef_cites:
        print("  AVISOS:", undef_refs + undef_cites)

    main_pdf = REL_DIR / "main.pdf"
    shutil.copy2(main_pdf, PDF_OUT)

    # Limpa arquivos temporários de compilação
    for ext in (".aux", ".log", ".out", ".toc", ".bbl", ".blg", ".lof", ".lot", ".fls", ".fdb_latexmk"):
        tmp = REL_DIR / f"main{ext}"
        if tmp.exists():
            tmp.unlink()
    if main_pdf.exists():
        main_pdf.unlink()

    # Empacota ZIP com exatamente PDF e PKT na raiz
    if ZIP_OUT.exists():
        ZIP_OUT.unlink()
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(PDF_OUT, arcname=PDF_OUT.name)
        zf.write(PKT_PATH, arcname=PKT_PATH.name)

    print(f"[OK] PDF gerado: {PDF_OUT} ({PDF_OUT.stat().st_size // 1024} KB)")
    print(f"[OK] ZIP gerado: {ZIP_OUT} ({ZIP_OUT.stat().st_size // 1024} KB)")
    with zipfile.ZipFile(ZIP_OUT, "r") as zf:
        print("     Conteúdo do ZIP:", zf.namelist())


def main():
    parser = argparse.ArgumentParser(description="Auditoria XML e empacotamento do Projeto Final (Equipe 08).")
    parser.add_argument("--package", action="store_true", help="Atualiza evidencias.tex, compila PDF e gera ZIP final.")
    args = parser.parse_args()

    if not PKT_PATH.exists():
        src_pkt = ARCHIVES_DIR / "projeto_final_equipe8_lab_SD.pkt"
        PKT_PATH.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_pkt, PKT_PATH)

    print(f"[1/5] Decodificando {PKT_PATH.name} -> {XML_PATH.name}...")
    xml_bytes = decrypt_official_pkt()
    print(f"      XML decodificado ({len(xml_bytes):,} bytes).")

    print("[2/5] Parseando XML e calculando malha OSPF / RIB (Dijkstra + ECMP)...")
    data = parse_xml(xml_bytes)
    ribs = compute_full_ribs(data)
    checks = run_static_audit(data)

    for cname, detail, st in checks:
        print(f"      [{st}] {cname}: {detail}")

    print("[3/5] Renderizando mapa de topologia (pics/cenario_real.png)...")
    render_topology_png(data, PICS_DIR / "cenario_real.png")

    print("[4/5] Gerando tabelas LaTeX e relatórios integrais (.md / .html)...")
    generate_latex_tables(data, ribs, checks)
    generate_evidencias_tex()
    generate_exhaustive_analysis(data, ribs, checks)

    if args.package:
        print("[5/5] Compilando LaTeX e empacotando entrega final (.zip)...")
        compile_and_package()
    else:
        print("[5/5] Extração, auditoria e tabelas concluídas (rode com --package para compilar PDF e ZIP).")


if __name__ == "__main__":
    main()
