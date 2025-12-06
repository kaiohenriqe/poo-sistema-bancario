import json
import os
import random
from datetime import datetime

ARQUIVO = "dados.json"


def carregar_dados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return {"contas": {}}


def salvar_dados(dados):
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f, indent=4)


def resetar_sistema():
    if os.path.exists(ARQUIVO):
        os.remove(ARQUIVO)
    print("\nSistema resetado com sucesso!\n")


class Conta:
    def __init__(self, numero_conta, usuario, endereco, agencia="0001", saldo_inicial=0, limite=500):
        self.usuario = usuario
        self.endereco = endereco
        self.saldo = float(saldo_inicial)
        self.numero = numero_conta
        self.agencia = agencia
        self.limite = limite
        self.historico_transacoes = []

    def sacar(self, valor):
        if valor <= 0:
            print("Valor inválido!")
            return False
        if valor > self.saldo:
            print("Saldo insuficiente!")
            return False
        self.saldo -= valor
        self.registrar_transacao("saque", valor)
        print("Saque realizado com sucesso!")
        return True

    def depositar(self, valor):
        if valor <= 0:
            print("Valor inválido!")
            return False
        self.saldo += valor
        self.registrar_transacao("depósito", valor)
        print("Depósito realizado com sucesso!")
        return True

    def transferir(self, valor, conta_destino):
        if valor <= 0:
            print("Valor inválido!")
            return False
        if valor > self.saldo:
            print("Saldo insuficiente!")
            return False

        # Debita da origem
        self.saldo -= valor
        self.registrar_transacao("transferência enviada", valor)

        # Credita na conta destino
        conta_destino.saldo += valor
        conta_destino.registrar_transacao("transferência recebida", valor)

        print(f"Transferência de R${valor:.2f} realizada para a conta {conta_destino.numero}.")
        return True

    def registrar_transacao(self, tipo, valor):
        self.historico_transacoes.append({
            "tipo": tipo,
            "valor": valor,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        })

    def mostrar_historico(self):
        print("\n------ HISTÓRICO DE TRANSAÇÕES ------")
        if len(self.historico_transacoes) == 0:
            print("Nenhuma movimentação.")
        else:
            for mov in self.historico_transacoes:
                print(mov)
        print(f"\nSaldo atual: R${self.saldo:.2f}")
        print("-------------------------------------\n")


def criar_conta(dados):
    print("\n--- CRIAR CONTA ---")
    usuario = input("Nome do usuário: ")
    endereco = input("Endereço do usuário: ")
    numero = str(random.randint(10000, 99999))
    saldo_aleatorio = random.randint(100, 1000)

    nova = Conta(numero, usuario, endereco, saldo_inicial=saldo_aleatorio)

    dados["contas"][numero] = {
        "usuario": nova.usuario,
        "endereco": nova.endereco,
        "saldo": nova.saldo,
        "historico_transacoes": nova.historico_transacoes,
        "agencia": nova.agencia
    }

    salvar_dados(dados)

    print("\nConta criada com sucesso!")
    print(f"Usuário: {nova.usuario}")
    print(f"Endereço: {nova.endereco}")
    print(f"Número da conta: {nova.numero}")
    print(f"Agencia: {nova.agencia}")
    print(f"Saldo inicial: R${nova.saldo:.2f}\n")


def login(dados):
    print("\n--- LOGIN DE CONTA ---")
    numero = input("Digite o número da conta: ")

    if numero not in dados["contas"]:
        print("\nEssa conta não existe!")
        opc = input("Deseja criar uma nova conta? (S/N): ").upper()
        if opc == "S":
            criar_conta(dados)
        return None

    print("\nLogin realizado com sucesso!\n")
    return numero


def menu_conta(dados, numero):
    info = dados["contas"][numero]

    conta = Conta(
        numero_conta=numero,
        usuario=info["usuario"],
        endereco=info["endereco"],
        saldo_inicial=info["saldo"],
        agencia=info["agencia"],
    )
    conta.historico_transacoes = info["historico_transacoes"]

    while True:
        print("\n-------------------------------------")
        print(f"Usuário: {conta.usuario}")
        print(f"Endereço: {conta.endereco}")
        print(f"Conta: {conta.numero}")
        print(f"Agencia: {conta.agencia}")
        print(f"Saldo: R${conta.saldo:.2f}")
        print("-------------------------------------")

        print("[S] Sacar")
        print("[D] Depositar")
        print("[H] Histórico de transações")
        print("[T] Transferir")
        print("[X] Sair da conta")
        print("-------------------------------------")

        opc = input("=> ").upper()

        if opc == "S":
            if conta.sacar(float(input("Valor: "))):
                salvar_dados_formatado(dados, conta)

        elif opc == "D":
            if conta.depositar(float(input("Valor: "))):
                salvar_dados_formatado(dados, conta)

        elif opc == "H":
            conta.mostrar_historico()

        elif opc == "T":
            destino = input("Número da conta de destino: ")
            if destino in dados["contas"] and destino != conta.numero:
                conta_destino_info = dados["contas"][destino]
                conta_destino = Conta(
                    numero_conta=destino,
                    usuario=conta_destino_info["usuario"],
                    endereco=conta_destino_info["endereco"],
                    agencia=conta_destino_info["agencia"],
                    saldo_inicial=conta_destino_info["saldo"]
                )
                conta_destino.historico_transacoes = conta_destino_info["historico_transacoes"]

                valor = float(input("Valor da transferência: "))
                if conta.transferir(valor, conta_destino):
                    salvar_dados_formatado(dados, conta)
                    salvar_dados_formatado(dados, conta_destino)
            else:
                print("Conta de destino inválida!")

        elif opc == "X":
            break

        else:
            print("\nOpção inválida!\n")


def salvar_dados_formatado(dados, conta):
    dados["contas"][conta.numero]["saldo"] = conta.saldo
    dados["contas"][conta.numero]["historico_transacoes"] = conta.historico_transacoes
    salvar_dados(dados)


def main():
    dados = carregar_dados()

    while True:
        print("========== SISTEMA BANCÁRIO ==========")
        print("[C] Criar conta")
        print("[L] Login em conta existente")
        print("[R] Resetar sistema")
        print("[X] Sair")
        print("======================================")

        opc = input("=> ").upper()

        if opc == "C":
            criar_conta(dados)

        elif opc == "L":
            numero = login(dados)
            if numero:
                menu_conta(dados, numero)

        elif opc == "R":
            resetar_sistema()
            dados = carregar_dados()

        elif opc == "X":
            print("\nEncerrando o sistema...")
            break

        else:
            print("\nOpção inválida!\n")


main()
