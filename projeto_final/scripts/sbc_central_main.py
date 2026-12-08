# SBC-Central: agregador FedAvg por rodadas (TCP 5000) + painel HTTP (porta 80).
#
# Modelo: rede neural pequena (7 entradas -> 6 neuronios tanh -> 1 saida sigmoide,
# 55 pesos). Entradas: temp, vib, press, corr (/100) + zona em one-hot.
#
# Protocolo (texto, uma linha):
#   cliente -> central: UPDATE;setor;rodada_base;n;pesos(csv);perda;acc;riscos_zona(csv)
#   central -> cliente: GLOBAL;rodada;pesos(csv)
#
# Uma rodada fecha quando QUORUM clientes (4 de 6) enviaram UPDATE, ou TIMEOUT_RODADA
# segundos depois do primeiro UPDATE. Agregacao: FedAvg ponderado, w = soma(n_k * w_k) / soma(n_k).
# Updates de rodada antiga sao descartados. O modelo global e avaliado em um conjunto
# de teste fixo (90 amostras: 30 por zona).
from tcp import *
from http import *
from time import *

QUORUM = 4            # a rodada fecha com 4 dos 6 setores (ou por timeout)
TIMEOUT_RODADA = 20
OFFLINE_APOS = 30
HIST_MAX = 10
N_IN = 7
N_H = 6
N_PARAMS = 55

SETORES = ["NORTE", "SUL", "LESTE", "OESTE", "NORDESTE", "SUDOESTE"]
DESCR_SETOR = {"NORTE": "Linha Norte", "SUL": "Linha Sul", "LESTE": "Linha Leste",
               "OESTE": "Linha Oeste", "NORDESTE": "Linha Nordeste", "SUDOESTE": "Linha Sudoeste"}
# mesmas 3 zonas nos seis setores
ZONAS = [["Fornalha", "Aquecimento do material (temperatura nominal alta)"],
         ["Prensa", "Conformacao hidraulica (vibracao e pressao altas)"],
         ["Resfriamento", "Troca termica (temperatura e corrente baixas)"]]
NOMINAL = [[62.0, 28.0, 38.0, 48.0],
           [38.0, 57.0, 68.0, 62.0],
           [28.0, 22.0, 48.0, 32.0]]

rodada = 0
inicio_rodada = 0
updates = {}          # setor -> update recebido na rodada atual
historico = []        # ultimas rodadas fechadas
clientes = {}
for nome in SETORES:
    clientes[nome] = {"ultimo_contato": 0, "n": 0, "perda": 0.0, "acc": 0.0,
                      "riscos": [0.0, 0.0, 0.0]}

# ---------- utilidades numericas ----------
def f0(x):
    return "%.0f" % x

def f3(x):
    return "%.3f" % x

def exp_seguro(z):
    if z > 30.0:
        z = 30.0
    if z < -30.0:
        z = -30.0
    return 2.718281828 ** z

def sigmoide(z):
    return 1.0 / (1.0 + exp_seguro(-z))

def tanh_(z):
    e = exp_seguro(2.0 * z)
    return (e - 1.0) / (e + 1.0)

def pesos_iniciais():
    # mesma inicializacao dos clientes (semente fixa)
    s = 4242
    w = []
    for i in range(N_PARAMS):
        s = (1103515245 * s + 12345) % 2147483648
        r = (s / 2147483648.0 - 0.5)
        if i < 42 or (i >= 48 and i < 54):
            w.append(r)
        else:
            w.append(0.0)
    return w

modelo = pesos_iniciais()

def frente(w, x):
    s2 = w[54]
    for j in range(N_H):
        s = w[42 + j]
        for i in range(N_IN):
            s = s + w[j * N_IN + i] * x[i]
        s2 = s2 + w[48 + j] * tanh_(s)
    return sigmoide(s2)

# ---------- conjunto de teste global (mesmo gerador do MCU, sem estresse) ----------
semente = 777

def aleatorio():
    global semente
    semente = (1103515245 * semente + 12345) % 2147483648
    return semente / 2147483648.0

def limitar(x):
    if x < 0.0:
        return 0.0
    if x > 100.0:
        return 100.0
    return x

def rotulo(z, x):
    dt = x[0] - NOMINAL[z][0]
    dv = x[1] - NOMINAL[z][1]
    dp = x[2] - NOMINAL[z][2]
    dc = x[3] - NOMINAL[z][3]
    score = 0.4 * dt + 0.2 * dv + 0.2 * dp + 0.2 * dc
    if score > 9.0:
        return 1.0
    if dt > 16.0 and dp > 16.0:
        return 1.0
    if dv > 18.0 and dc > 18.0:
        return 1.0
    return 0.0

def gerar_teste(por_zona):
    lista = []
    for n in range(por_zona):
        for z in range(3):
            x = []
            for k in range(4):
                x.append(NOMINAL[z][k] + (aleatorio() * 2.0 - 1.0) * 7.0)
            if aleatorio() < 0.2:
                tipo = int(aleatorio() * 3.0)
                if tipo == 0:
                    x[0] = x[0] + 22.0 + aleatorio() * 14.0
                    x[2] = x[2] + 20.0 + aleatorio() * 12.0
                elif tipo == 1:
                    x[1] = x[1] + 26.0 + aleatorio() * 12.0
                    x[3] = x[3] + 20.0 + aleatorio() * 12.0
                else:
                    for k in range(4):
                        x[k] = x[k] + 10.0 + aleatorio() * 4.0
            for k in range(4):
                x[k] = limitar(x[k])
            ent = [x[0] / 100.0, x[1] / 100.0, x[2] / 100.0, x[3] / 100.0, 0.0, 0.0, 0.0]
            ent[4 + z] = 1.0
            lista.append((ent, rotulo(z, x)))
    return lista

TESTE = gerar_teste(30)

def avaliar_global():
    soma = 0.0
    certos = 0
    for (x, y) in TESTE:
        p = frente(modelo, x)
        soma = soma + (p - y) * (p - y)
        if (p >= 0.5) == (y >= 0.5):
            certos = certos + 1
    return soma / len(TESTE), certos * 100.0 / len(TESTE)

def registrar_historico(nomes, acc_local):
    perda, acc = avaliar_global()
    historico.append({"rodada": rodada, "clientes": nomes, "perda": perda,
                      "acc": acc, "acc_local": acc_local})
    while len(historico) > HIST_MAX:
        historico.pop(0)

registrar_historico("-", 0.0)

# ---------- agregacao ----------
def fechar_rodada():
    global rodada, inicio_rodada, updates, modelo
    total = 0.0
    for u in updates.values():
        total = total + u["n"]
    novo = []
    for i in range(N_PARAMS):
        novo.append(0.0)
    acc_local = 0.0
    for u in updates.values():
        if total > 0:
            peso = u["n"] / total
        else:
            peso = 1.0 / len(updates)
        for i in range(N_PARAMS):
            novo[i] = novo[i] + peso * u["w"][i]
        acc_local = acc_local + peso * u["acc"]
    nomes = ", ".join(updates.keys())
    modelo = novo
    rodada = rodada + 1
    registrar_historico(nomes, acc_local)
    updates = {}
    inicio_rodada = 0
    print("Rodada " + str(rodada) + " fechada (" + nomes + "): acc global " + f0(historico[-1]["acc"]) + "%")

def verificar_fechamento():
    if len(updates) == 0:
        return
    if len(updates) >= QUORUM or (time() - inicio_rodada) > TIMEOUT_RODADA:
        fechar_rodada()

def resposta_global():
    lista = []
    for i in range(N_PARAMS):
        lista.append("%.4f" % modelo[i])
    return "GLOBAL;" + str(rodada) + ";" + ",".join(lista)

# --- 1. SERVIDOR TCP (RECEBE UPDATES DOS SBC-EDGE NA PORTA 5000) ---
def on_nova_conexao(client):
    def on_dados_recebidos(data):
        try:
            tratar_dados(client, data)
        except Exception as erro:
            print("ERRO ao tratar dados: " + str(erro))

    client.onReceive(on_dados_recebidos)

def tratar_dados(client, data):
    global inicio_rodada
    partes = data.strip().split(";")
    if len(partes) == 8 and partes[0] == "UPDATE":
        nome = partes[1].upper()
        if nome in clientes:
            base = int(partes[2])
            clientes[nome]["ultimo_contato"] = time()
            if base == rodada:
                pesos = []
                for v in partes[4].split(","):
                    pesos.append(float(v))
                if len(pesos) == N_PARAMS:
                    if len(updates) == 0:
                        inicio_rodada = time()
                    n = float(partes[3])
                    updates[nome] = {"n": n, "w": pesos, "acc": float(partes[6])}
                    clientes[nome]["n"] = n
                    clientes[nome]["perda"] = float(partes[5])
                    clientes[nome]["acc"] = float(partes[6])
                    rz = partes[7].split(",")
                    if len(rz) == 3:
                        clientes[nome]["riscos"] = [float(rz[0]), float(rz[1]), float(rz[2])]
                    verificar_fechamento()
    client.send(resposta_global())

# --- 2. SERVIDOR HTTP (PAINEL NA PORTA 80) ---
def barra(pct, cor, rotulo):
    # Grafico de barra horizontal em HTML puro (tabela aninhada com bgcolor): o navegador
    # do Packet Tracer nao tem JavaScript/SVG. A barra ocupa ate 70% da celula; o resto
    # e do rotulo, que assim nunca fica cortado.
    w = int(pct * 0.7)
    if w < 0:
        w = 0
    if w > 70:
        w = 70
    t = "<table width='100%' border='0' cellspacing='0' cellpadding='0'><tr>"
    if w > 0:
        t = t + "<td width='" + str(w) + "%' bgcolor='" + cor + "'>&nbsp;&nbsp;</td>"
    return t + "<td>&nbsp;" + rotulo + "</td></tr></table>"

def cor_risco(r):
    if r > 70.0:
        return "#d9534f"
    if r > 40.0:
        return "#e8a33d"
    return "#5cb85c"

def estado_risco(r):
    if r > 70.0:
        return "<b style='color:red;'>CRITICO</b>"
    if r > 40.0:
        return "<b style='color:#d98200;'>ALERTA</b>"
    return "<b style='color:green;'>NORMAL</b>"

def montar_painel():
    verificar_fechamento()
    agora = time()
    perda_g, acc_g = avaliar_global()

    if len(updates) > 0:
        restante = TIMEOUT_RODADA - (agora - inicio_rodada)
        if restante < 0:
            restante = 0
        estado_rodada = str(len(updates)) + " de " + str(QUORUM) + " updates | fecha em ate " + f0(restante) + "s"
    else:
        estado_rodada = "aguardando updates"

    linhas_clientes = ""
    linhas_zonas = ""
    for nome in SETORES:
        info = clientes[nome]
        if info["ultimo_contato"] == 0:
            status = "<b style='color:gray;'>AGUARDANDO</b>"
        elif (agora - info["ultimo_contato"]) > OFFLINE_APOS:
            status = "<b style='color:red;'>OFFLINE (Timeout)</b>"
        else:
            status = "<b style='color:green;'>ONLINE</b>"
        entrega = "-"
        if nome in updates:
            entrega = "enviado"
        linhas_clientes = linhas_clientes + ("<tr><td>" + DESCR_SETOR[nome] + "</td><td>" + status + "</td><td>" + entrega +
                          "</td><td>" + f0(info["n"]) + "</td><td>" + f3(info["perda"]) +
                          "</td><td width='30%'>" + barra(info["acc"], "#4a90d9", f0(info["acc"]) + "%") + "</td></tr>")
        for z in range(3):
            r = info["riscos"][z]
            if info["ultimo_contato"] == 0:
                est = "-"
            else:
                est = estado_risco(r)
            linhas_zonas = linhas_zonas + ("<tr><td>" + DESCR_SETOR[nome] + "</td><td>" + ZONAS[z][0] +
                            "</td><td>" + ZONAS[z][1] + "</td><td width='30%'>" + barra(r, cor_risco(r), f0(r) + "%") +
                            "</td><td>" + est + "</td></tr>")

    maior_perda = 0.0001
    for h in historico:
        if h["perda"] > maior_perda:
            maior_perda = h["perda"]
    linhas_hist = ""
    k = len(historico) - 1
    while k >= 0:
        h = historico[k]
        linhas_hist = linhas_hist + ("<tr><td>" + str(h["rodada"]) + "</td><td>" + h["clientes"] +
                      "</td><td width='25%'>" + barra(h["perda"] / maior_perda * 100.0, "#d9534f", f3(h["perda"])) +
                      "</td><td width='25%'>" + barra(h["acc"], "#4a90d9", f0(h["acc"]) + "%") +
                      "</td><td width='25%'>" + barra(h["acc_local"], "#e8a33d", f0(h["acc_local"]) + "%") +
                      "</td></tr>")
        k = k - 1

    html = ("<html><head><meta http-equiv='refresh' content='3'>"
            "<title>Monitoramento FedAvg</title></head>"
            "<body style='font-family: Arial, sans-serif; margin: 20px;'>"
            "<h2>Painel do Modelo Global (Federated Learning)</h2>"
            "<p>Atualizacao a cada 3 s | Rodada atual: <b>" + str(rodada) + "</b> | " + estado_rodada + "</p>"
            "<div style='background-color:#f0f4f8; padding:12px; border:1px solid #ccc; margin-bottom:20px;'>"
            "<h3>Modelo Global</h3>"
            "<p>Rede neural 7-6-1 (" + str(N_PARAMS) + " pesos) | Sensores: temperatura, vibracao, pressao, corrente | 3 zonas por setor</p>"
            "<p><b>Acuracia no teste global:</b> " + f0(acc_g) + "% | <b>Perda (MSE):</b> " + f3(perda_g) + "</p></div>"
            "<h3>Zonas de cada setor (risco previsto pela ultima leitura)</h3>"
            "<table border='1' cellpadding='6' cellspacing='0' width='100%'>"
            "<tr style='background-color:#e0e0e0;'><th>Setor</th><th>Zona</th><th>Descricao</th>"
            "<th>Risco (verde &lt; 40%, laranja 40-70%, vermelho &gt; 70%)</th><th>Estado</th></tr>" + linhas_zonas + "</table>"
            "<h3>Clientes (SBC-Edge)</h3>"
            "<table border='1' cellpadding='6' cellspacing='0' width='100%'>"
            "<tr style='background-color:#e0e0e0;'><th>Setor</th><th>Estado</th><th>Update na rodada</th>"
            "<th>Amostras</th><th>Perda local</th><th>Acuracia local</th></tr>" + linhas_clientes + "</table>"
            "<h3>Evolucao por rodada (mais recente no topo)</h3>"
            "<p>Graficos de barras: <font color='#d9534f'><b>perda global</b></font> (escala relativa ao maior valor), "
            "<font color='#4a90d9'><b>acuracia do modelo global</b></font> e "
            "<font color='#e8a33d'><b>acuracia local media</b></font> dos clientes. "
            "Se o global ficar acima do local, a federacao esta ajudando.</p>"
            "<table border='1' cellpadding='6' cellspacing='0' width='100%'>"
            "<tr style='background-color:#e0e0e0;'><th>Rodada</th><th>Clientes agregados</th>"
            "<th>Perda global</th><th>Acuracia global</th><th>Acuracia local media</th></tr>" +
            linhas_hist + "</table></body></html>")
    return html

def renderizar_dashboard(url, response):
    print("HTTP: requisicao em " + str(url))
    try:
        response.send(montar_painel())
    except Exception as erro:
        print("ERRO no painel: " + str(erro))
        response.send("<html><body><h3>Erro ao montar o painel</h3><pre>" + str(erro) + "</pre></body></html>")

# Inicializa os dois servicos simultaneamente
tcp_server = TCPServer()
tcp_server.onNewClient(on_nova_conexao)
tcp_server.listen(5000)

HTTPServer.route("/", renderizar_dashboard)
HTTPServer.start(80)

print("SBC-Central ativo: Agregador TCP na porta 5000 e Dashboard HTTP na porta 80.")

while True:
    verificar_fechamento()
    delay(1000)
