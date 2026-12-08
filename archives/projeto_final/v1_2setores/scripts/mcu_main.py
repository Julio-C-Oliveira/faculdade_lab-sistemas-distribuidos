# MCU-{SETOR}: gera telemetria sintetica deterministica das 3 zonas do setor e
# envia por UDP ao SBC-Edge (porta 5001). Uma leitura por segundo, zonas em rodizio:
#   zona 0 = Fornalha, zona 1 = Prensa, zona 2 = Resfriamento.
# Sensores por leitura: temperatura, vibracao, pressao e corrente (0 a 100).
# Potenciometros = botoes de estresse (deixe no MINIMO para operacao normal):
#   A0 = temperatura, A1 = vibracao, A2 = pressao, A3 = corrente (ate +40 cada).
# Mensagem: zona;temp;vib;press;corr;rotulo   (rotulo 1 = anomalia)
from gpio import *
from time import *
from udp import *

SBC_EDGE_IP = "{EDGE_IP}"
PORTA_EDGE = 5001
semente = {SEMENTE}

# valor nominal de cada sensor em cada zona: [temp, vib, press, corr]
NOMINAL = [[62.0, 28.0, 38.0, 48.0],
           [38.0, 57.0, 68.0, 62.0],
           [28.0, 22.0, 48.0, 32.0]]

zona_atual = 0
sock = UDPSocket()
sock.begin(5002)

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
        return 1
    if dt > 16.0 and dp > 16.0:
        return 1
    if dv > 18.0 and dc > 18.0:
        return 1
    return 0

def mensagem():
    global zona_atual
    z = zona_atual
    zona_atual = (zona_atual + 1) % 3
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
        x[k] = limitar(x[k] + analogRead(k) * 40.0 / 1023.0)
    y = rotulo(z, x)
    return "%d;%.1f;%.1f;%.1f;%.1f;%d" % (z, x[0], x[1], x[2], x[3], y)

def main():
    while True:
        sock.send(SBC_EDGE_IP, PORTA_EDGE, mensagem())
        delay(1000)

if __name__ == "__main__":
    main()
