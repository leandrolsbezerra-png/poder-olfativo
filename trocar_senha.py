#!/usr/bin/env python3
"""
Mostra o usuario do login do sistema e permite definir uma senha nova,
mexendo no arquivo WSGI onde as variaveis APP_USER / APP_PASSWORD moram.

Rodar no PythonAnywhere:
    python trocar_senha.py --revelar  # mostra o usuario e a senha atuais
    python trocar_senha.py --ver      # mostra o usuario, sem a senha
    python trocar_senha.py            # troca a senha por uma nova

A senha e digitada escondida (nao aparece na tela nem fica no historico do
terminal) e nunca e impressa de volta. Antes de gravar, o arquivo e copiado
para um backup com data e hora, e o resultado so e escrito se continuar
sendo Python valido - se qualquer coisa der errado, nada e alterado.

Depois de trocar, e preciso dar Reload na aba Web (ou rodar:
    touch /var/www/poderolfativo_pythonanywhere_com_wsgi.py
).
"""
import datetime
import getpass
import os
import re
import shutil
import sys

WSGI_PADRAO = '/var/www/poderolfativo_pythonanywhere_com_wsgi.py'


def achar_wsgi():
    if len(sys.argv) > 1 and sys.argv[1].endswith('.py') and os.path.exists(sys.argv[1]):
        return sys.argv[1]
    if os.path.exists(WSGI_PADRAO):
        return WSGI_PADRAO
    candidatos = [os.path.join('/var/www', f) for f in os.listdir('/var/www')
                  if f.endswith('_wsgi.py')] if os.path.isdir('/var/www') else []
    return candidatos[0] if candidatos else None


# os.environ['APP_USER'] = 'algo'   /   os.environ.setdefault("APP_USER", "algo")
def padrao(var):
    return re.compile(
        r"""(os\.environ(?:\.setdefault\(|\[)\s*['"]%s['"]\s*(?:\]\s*=|,)\s*)(['"])(.*?)(\2)""" % var
    )


def ler(conteudo, var):
    m = padrao(var).search(conteudo)
    return m.group(3) if m else None


def main():
    revelar = '--revelar' in sys.argv
    so_ver = '--ver' in sys.argv or revelar
    caminho = achar_wsgi()
    if not caminho:
        print("Nao encontrei o arquivo WSGI. Passe o caminho como argumento.")
        return

    print(f"arquivo: {caminho}\n")
    conteudo = open(caminho, encoding='utf-8').read()

    usuario = ler(conteudo, 'APP_USER')
    senha = ler(conteudo, 'APP_PASSWORD')
    tem_senha = senha is not None

    if usuario is None:
        print("Nao achei APP_USER definido nesse arquivo.")
    else:
        print(f"  usuario do login : {usuario}")
    if revelar and tem_senha:
        print(f"  senha            : {senha}")
    else:
        print(f"  senha definida   : {'sim' if tem_senha else 'NAO'}")

    if so_ver:
        if revelar:
            print("\nAnote e limpe a tela depois com:  clear")
        print("\n(nada foi alterado)")
        return
    if not tem_senha:
        print("\nSem APP_PASSWORD nesse arquivo, nao da pra trocar por aqui.")
        return

    print("\nDigite a senha nova (nao aparece na tela; Enter vazio cancela):")
    nova = getpass.getpass("  senha nova: ")
    if not nova:
        print("Cancelado. Nada foi alterado.")
        return
    if getpass.getpass("  repita    : ") != nova:
        print("As duas nao bateram. Nada foi alterado.")
        return
    if len(nova) < 6:
        print("Senha muito curta (minimo 6). Nada foi alterado.")
        return

    # repr() cuida de aspas e barras dentro da senha
    novo_conteudo = padrao('APP_PASSWORD').sub(
        lambda m: m.group(1) + repr(nova), conteudo, count=1)

    if novo_conteudo == conteudo:
        print("Nao consegui substituir. Nada foi alterado.")
        return
    try:
        compile(novo_conteudo, caminho, 'exec')
    except SyntaxError as e:
        print(f"O resultado nao ficou Python valido ({e}). Nada foi alterado.")
        return

    carimbo = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    backup = f"{caminho}.bak-{carimbo}"
    shutil.copyfile(caminho, backup)
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(novo_conteudo)

    print(f"\nSenha trocada. Backup do arquivo antigo em:\n  {backup}")
    print(f"\nAgora recarregue o site:\n  touch {caminho}")
    print(f"\nEntre com o usuario {usuario!r} e a senha que voce acabou de digitar.")


if __name__ == '__main__':
    main()
