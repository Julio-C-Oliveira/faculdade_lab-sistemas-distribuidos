# SBC-Edge-{SETOR}: cliente federado do setor.
#   1. recebe a telemetria das 3 zonas (UDP 5001) e guarda as ultimas amostras rotuladas;
#   2. a cada MIN_AMOSTRAS novas treina localmente uma rede neural pequena
#      (7 entradas -> 6 neuronios tanh -> 1 saida sigmoide, 55 pesos) e envia o
#      UPDATE ao SBC-Central (TCP 5000);
#   3. aguarda o modelo GLOBAL da rodada seguinte (reenvia a cada 3 s se a rede falhar);
#   4. aciona a sirene (D0) quando o risco previsto de uma leitura passa de 70%.
# Entradas: temp, vib, press, corr (divididos por 100) + zona em one-hot (3).
from gpio import *
from time import *
from udp import *
from tcp import *

SETOR = "{SETOR}"
CENTRAL_IP = "10.0.0.10"
CENTRAL_PORTA = 5000
PINO_SIRENE = 0
LIMIAR_RISCO = 70.0
TAXA_APRENDIZADO = 0.1
EPOCAS = 3
BUFFER_MAX = 45
MIN_AMOSTRAS = 12
REENVIO_S = 3

N_IN = 7
N_H = 6
N_PARAMS = 55          # W1 (6x7) + b1 (6) + W2 (6) + b2 (1)

rodada = 0             # ultima rodada global recebida
aguardando = False
ultima_msg = ""
ultimo_envio = -100.0
novas = 0
buf = []               # (entrada, rotulo)
riscos = [0.0, 0.0, 0.0]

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
    # mesma inicializacao em todos os nos (semente fixa)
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

pesos = pesos_iniciais()

def entrada(z, t, v, p, c):
    x = [t / 100.0, v / 100.0, p / 100.0, c / 100.0, 0.0, 0.0, 0.0]
    x[4 + z] = 1.0
    return x

def frente(w, x):
    h = []
    for j in range(N_H):
        s = w[42 + j]
        for i in range(N_IN):
            s = s + w[j * N_IN + i] * x[i]
        h.append(tanh_(s))
    s = w[54]
    for j in range(N_H):
        s = s + w[48 + j] * h[j]
    return sigmoide(s), h

def treinar_amostra(x, y):
    p, h = frente(pesos, x)
    d2 = p - y
    for j in range(N_H):
        ds = d2 * pesos[48 + j] * (1.0 - h[j] * h[j])
        pesos[48 + j] = pesos[48 + j] - TAXA_APRENDIZADO * d2 * h[j]
        pesos[42 + j] = pesos[42 + j] - TAXA_APRENDIZADO * ds
        for i in range(N_IN):
            pesos[j * N_IN + i] = pesos[j * N_IN + i] - TAXA_APRENDIZADO * ds * x[i]
    pesos[54] = pesos[54] - TAXA_APRENDIZADO * d2

def treinar_local():
    for e in range(EPOCAS):
        for (x, y) in buf:
            treinar_amostra(x, y)

def metricas():
    if len(buf) == 0:
        return 0.0, 0.0
    soma = 0.0
    certos = 0
    for (x, y) in buf:
        p, h = frente(pesos, x)
        soma = soma + (p - y) * (p - y)
        if (p >= 0.5) == (y >= 0.5):
            certos = certos + 1
    return soma / len(buf), certos * 100.0 / len(buf)

def on_telemetria(ip, porta, data):
    global novas
    partes = data.strip().split(";")
    if len(partes) != 6:
        return
    z = int(partes[0])
    x = entrada(z, float(partes[1]), float(partes[2]), float(partes[3]), float(partes[4]))
    y = float(partes[5])
    buf.append((x, y))
    if len(buf) > BUFFER_MAX:
        buf.pop(0)
    novas = novas + 1
    p, h = frente(pesos, x)
    riscos[z] = p * 100.0
    if p * 100.0 > LIMIAR_RISCO:
        digitalWrite(PINO_SIRENE, HIGH)
    else:
        digitalWrite(PINO_SIRENE, LOW)

def on_global(data):
    global rodada, aguardando
    partes = data.strip().split(";")
    if len(partes) == 3 and partes[0] == "GLOBAL":
        r = int(partes[1])
        if r > rodada:
            vals = partes[2].split(",")
            if len(vals) == N_PARAMS:
                for i in range(N_PARAMS):
                    pesos[i] = float(vals[i])
                rodada = r
                aguardando = False
                print("Rodada " + str(r) + ": modelo global aplicado")

udp = UDPSocket()
udp.onReceive(on_telemetria)
udp.begin(5001)

cliente = TCPClient()
cliente.onReceive(on_global)

def enviar(msg):
    if not cliente.connected():
        cliente.connect(CENTRAL_IP, CENTRAL_PORTA)
    if cliente.connected():
        cliente.send(msg)

def iniciar_rodada():
    global aguardando, ultima_msg, novas
    treinar_local()
    perda, acc = metricas()
    lista = []
    for i in range(N_PARAMS):
        lista.append("%.4f" % pesos[i])
    # UPDATE;setor;rodada_base;n;pesos;perda;acc;risco_z0,risco_z1,risco_z2
    ultima_msg = "UPDATE;%s;%d;%d;%s;%.4f;%.1f;%.1f,%.1f,%.1f" % (
        SETOR, rodada, novas, ",".join(lista), perda, acc, riscos[0], riscos[1], riscos[2])
    novas = 0
    aguardando = True
    print("Update local enviado: perda=%.3f acc=%.0f%%" % (perda, acc))

pinMode(PINO_SIRENE, OUT)
print("SBC-Edge-" + SETOR + " ativo")

while True:
    agora = uptime()
    if not aguardando:
        if novas >= MIN_AMOSTRAS:
            iniciar_rodada()
            ultimo_envio = agora
            enviar(ultima_msg)
    elif agora - ultimo_envio >= REENVIO_S:
        ultimo_envio = agora
        enviar(ultima_msg)
    delay(500)
