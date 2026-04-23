import os
import socket
import threading
import time


SERVER_HOST = os.getenv("SERVER_HOST", "servidor")
SERVER_PORT = int(os.getenv("SERVER_PORT", "5000"))
CLIENTE_NOME = os.getenv("CLIENTE_NOME", "cliente")
TOTAL_TENTATIVAS = int(os.getenv("TOTAL_TENTATIVAS", "5"))
THREADS_POR_CLIENTE = int(os.getenv("THREADS_POR_CLIENTE", "3"))
ATRASO_INICIAL = float(os.getenv("ATRASO_INICIAL", "2"))


def comprar_ingresso(numero_tentativa):
    nome_thread = threading.current_thread().name

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
            cliente.connect((SERVER_HOST, SERVER_PORT))
            mensagem = f"Pedido de compra {numero_tentativa} - {CLIENTE_NOME}"
            print(
                f"[{CLIENTE_NOME}] {nome_thread} conectou e enviou: {mensagem}",
                flush=True,
            )
            cliente.sendall(mensagem.encode())

            resposta = cliente.recv(1024).decode()
            print(
                f"[{CLIENTE_NOME}] {nome_thread} recebeu: {resposta}",
                flush=True,
            )
    except Exception as erro:
        print(
            f"[{CLIENTE_NOME}] {nome_thread} falhou ao comprar ingresso: {erro}",
            flush=True,
        )


def executar_cliente():
    print(
        f"[{CLIENTE_NOME}] Iniciando simulacao com {TOTAL_TENTATIVAS} tentativas "
        f"e {THREADS_POR_CLIENTE} threads locais",
        flush=True,
    )

    time.sleep(ATRASO_INICIAL)

    threads = []

    for tentativa in range(1, TOTAL_TENTATIVAS + 1):
        thread = threading.Thread(
            target=comprar_ingresso,
            args=(tentativa,),
            name=f"Thread-{tentativa}",
        )
        threads.append(thread)
        thread.start()

        if len(threads) >= THREADS_POR_CLIENTE:
            for item in threads:
                item.join()
            threads = []

    for item in threads:
        item.join()

    print(f"[{CLIENTE_NOME}] Simulacao encerrada", flush=True)


if __name__ == "__main__":
    executar_cliente()
