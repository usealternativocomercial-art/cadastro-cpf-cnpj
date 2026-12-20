import re


def normalizar(valor):
    return re.sub(r"[.\-/\s]", "", valor.strip().upper())


def digito_cpf(base):
    soma = sum(int(n) * p for n, p in zip(base, range(len(base)+1, 1, -1)))
    resto = (soma * 10) % 11
    return str(resto if resto < 10 else 0)


def digito_cnpj(base):
    pesos = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2][-len(base):]
    resto = sum((ord(c) - 48) * p for c, p in zip(base, pesos)) % 11
    return str(0 if resto < 2 else 11-resto)


def validar(valor):
    doc = normalizar(valor)
    if re.fullmatch(r"[0-9]{11}", doc) and len(set(doc)) > 1:
        d1 = digito_cpf(doc[:9])
        if doc[-2:] == d1 + digito_cpf(doc[:9]+d1):
            return "CPF", doc
    if re.fullmatch(r"[0-9A-Z]{12}[0-9]{2}", doc) and len(set(doc)) > 1:
        d1 = digito_cnpj(doc[:12])
        if doc[-2:] == d1 + digito_cnpj(doc[:12]+d1):
            return "CNPJ", doc
    raise ValueError("Informe um CPF ou CNPJ válido.")


def formatar(doc):
    if len(doc) == 11:
        return f"{doc[:3]}.{doc[3:6]}.{doc[6:9]}-{doc[9:]}"
    return f"{doc[:2]}.{doc[2:5]}.{doc[5:8]}/{doc[8:12]}-{doc[12:]}"
