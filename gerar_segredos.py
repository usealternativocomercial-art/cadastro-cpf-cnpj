"""Gera os segredos offline: execute antes de publicar o aplicativo."""
import secrets
from cryptography.fernet import Fernet
from armazenamento import gerar_hash_senha

senha = secrets.token_urlsafe(24)
print("\nGuarde a senha administrativa em um gerenciador de senhas:")
print(senha)
print("\nCopie as duas linhas abaixo para Secrets do Streamlit:")
print(f'ADMIN_PASSWORD_HASH = "{gerar_hash_senha(senha)}"')
print(f'CHAVE_CRIPTOGRAFIA = "{Fernet.generate_key().decode()}"')
print("\nNão publique essas linhas no GitHub. Não altere a chave após receber cadastros.")
