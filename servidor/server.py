import os
import socket
import threading
import time


HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "5000"))
INGRESSOS_INICIAIS = int(os.getenv("INGRESSOS_INICIAIS", "12"))

ingressos_disponiveis = INGRESSOS_INICIAIS
lock_ingressos = threading.Lock()


def processar_compra(conn, addr):
    global ingressos_disponiveis

    nome_thread = threading.current_thread().name
    print(f"[SERVIDOR] Nova thread {nome_thread} atendendo {addr}", flush=True)

    try:
        mensagem = conn.recv(1024).decode().strip()
        print(f"[SERVIDOR] Pedido recebido de {addr}: {mensagem}", flush=True)

        time.sleep(0.4)

        with lock_ingressos:
            print(f"[SERVIDOR] {nome_thread} entrou na secao critica", flush=True)

            if ingressos_disponiveis > 0:
                ingressos_disponiveis -= 1
                resposta = "Reserva Confirmada"
                print(
                    f"[SERVIDOR] {nome_thread} confirmou reserva para {addr} | "
                    f"Ingressos restantes: {ingressos_disponiveis}",
                    flush=True,
                )
            else:
                resposta = "Ingressos Esgotados"
                print(
                    f"[SERVIDOR] {nome_thread} informou esgotado para {addr}",
                    flush=True,
                )

        conn.sendall(resposta.encode())
    except Exception as erro:
        print(f"[SERVIDOR] Erro ao atender {addr}: {erro}", flush=True)
    finally:
        conn.close()


def iniciar_servidor():
    print("[SERVIDOR] Sistema de venda de ingressos iniciado", flush=True)
    print(f"[SERVIDOR] Ingressos iniciais: {ingressos_disponiveis}", flush=True)
    print(f"[SERVIDOR] Escutando em {HOST}:{PORT}", flush=True)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, PORT))
        servidor.listen()

        while True:
            conn, addr = servidor.accept()
            print(f"[SERVIDOR] Cliente conectado: {addr}", flush=True)

            thread_cliente = threading.Thread(
                target=processar_compra,
                args=(conn, addr),
                daemon=True,
            )
            thread_cliente.start()


if __name__ == "__main__":
    iniciar_servidor()
