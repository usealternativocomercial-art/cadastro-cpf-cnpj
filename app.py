import csv
import io
import logging
import os
import time
from datetime import datetime, timedelta, time as hora
from zoneinfo import ZoneInfo

import streamlit as st
from documentos import validar, formatar, normalizar
from armazenamento import Banco, conferir_senha

st.set_page_config(page_title="Cadastro de documentos", page_icon="📋", layout="centered")
BR = ZoneInfo("America/Sao_Paulo")
MENSAGEM = "Infelizmente, não conseguimos prosseguir com esse CPF/CNPJ."

def config(nome):
    if nome in os.environ:
        return os.environ[nome]
    return st.secrets[nome]

st.markdown("""
<style>
.block-container {max-width: 760px; padding-top: 3.5rem; padding-bottom: 3rem;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stForm"] {border-radius: 20px; padding: 1.5rem; border: 1px solid #dbe3e8;}
h1 {letter-spacing: -0.045em;}
div[data-testid="stFormSubmitButton"] button {min-height: 3.15rem; border-radius: 10px; font-weight: 650;}
</style>
""", unsafe_allow_html=True)

def erro_servico():
    logging.error("Falha ao operar a base de cadastros.")
    st.error("Serviço temporariamente indisponível. Tente novamente mais tarde.")

try:
    responsavel = str(config("RESPONSAVEL")).strip()
    contato = str(config("CONTATO_PRIVACIDADE")).strip()
    dias = int(config("RETENCAO_DIAS"))
    banco = Banco(config("DATABASE_URL"), config("CHAVE_CRIPTOGRAFIA"), dias)
    if not responsavel or not contato:
        raise ValueError("Configuração incompleta")
except Exception:
    erro_servico()
    st.stop()

AVISO = (f"{responsavel} armazenará o CPF/CNPJ informado para registro de interesse e consulta interna, "
         f"com prazo de retenção configurado de {dias} dias. A limpeza dos registros vencidos ocorre no próximo cadastro ou acesso administrativo à base. "
         f"Para solicitar informações ou exclusão: {contato}. "
         "Não há consulta a bases externas ou análise de crédito. "
         "Neste momento, não há continuidade por este canal.")

def publico():
    st.caption(responsavel)
    st.title("Cadastro de CPF/CNPJ")
    st.write("Informe o seu documento para registrar seu interesse.")
    with st.form("formulario", clear_on_submit=False):
        documento = st.text_input("CPF ou CNPJ", placeholder="Digite seu CPF ou CNPJ", max_chars=32, help="Informe apenas um documento.")
        st.caption(AVISO)
        autorizado = st.checkbox("Li o aviso e autorizo o armazenamento do documento informado para a finalidade descrita.")
        enviar = st.form_submit_button("Enviar cadastro", type="primary", use_container_width=True)
    if enviar:
        if not autorizado:
            st.warning("É necessário autorizar o armazenamento antes de enviar.")
            return
        try:
            tipo, doc = validar(documento)
        except ValueError as erro:
            st.warning(str(erro))
            return
        try:
            banco.preparar()
            banco.inserir(tipo, doc, AVISO)
        except Exception:
            erro_servico()
            return
        st.session_state["cadastro_enviado"] = True
        st.rerun()

def admin():
    st.caption(responsavel)
    st.title("Área administrativa")
    agora = time.time()
    if st.session_state.get("aberta_ate", 0) <= agora:
        st.session_state.pop("aberta_ate", None)
        st.write("Acesso reservado ao responsável pelos cadastros.")
        if st.session_state.get("aguardar_ate", 0) > agora:
            st.warning("Aguarde alguns instantes antes de tentar novamente.")
            return
        with st.form("login"):
            senha = st.text_input("Senha administrativa", type="password", max_chars=256)
            entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
        if entrar:
            try:
                correta = conferir_senha(senha, config("ADMIN_PASSWORD_HASH"))
            except Exception:
                erro_servico()
                return
            if correta:
                st.session_state["aberta_ate"] = agora + 900
                st.session_state["falhas"] = 0
                st.rerun()
            else:
                st.session_state["falhas"] = st.session_state.get("falhas", 0) + 1
                if st.session_state["falhas"] >= 5:
                    st.session_state["aguardar_ate"] = agora + 60
                    st.session_state["falhas"] = 0
                st.error("Senha incorreta.")
        return
    if st.button("Sair", type="secondary"):
        st.session_state.pop("aberta_ate", None)
        st.rerun()
    st.subheader("Registros recebidos")
    hoje = datetime.now(BR).date()
    a, b = st.columns(2)
    inicio = a.date_input("Data inicial", hoje - timedelta(days=30), format="DD/MM/YYYY")
    fim = b.date_input("Data final", hoje, format="DD/MM/YYYY")
    tipo = st.selectbox("Tipo de documento", ["Todos", "CPF", "CNPJ"])
    busca = st.text_input("Pesquisar CPF/CNPJ", placeholder="Documento completo ou parte dele", max_chars=32)
    if inicio > fim:
        st.warning("A data inicial não pode ser posterior à final.")
        return
    try:
        banco.preparar()
        linhas = banco.listar(datetime.combine(inicio, hora.min, BR), datetime.combine(fim+timedelta(days=1), hora.min, BR), tipo)
    except Exception:
        erro_servico()
        return
    termo = normalizar(busca)
    if termo:
        linhas = [l for l in linhas if termo in l[2]]
    st.metric("Cadastros encontrados", len(linhas))
    registros = [{"ID": i, "TIPO": t, "CPF/CNPJ": formatar(d),
                 "DATA": dt.astimezone(BR).strftime("%d/%m/%Y"), "HORA": dt.astimezone(BR).strftime("%H:%M:%S")} for i,t,d,dt in linhas]
    if not registros:
        st.info("Nenhum cadastro encontrado.")
        return
    st.dataframe(registros, hide_index=True, use_container_width=True)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["ID", "TIPO", "CPF/CNPJ", "DATA", "HORA"], delimiter=";")
    writer.writeheader()
    writer.writerows(registros)
    st.download_button("Exportar registros em CSV", buffer.getvalue().encode("utf-8-sig"), "cadastros.csv", "text/csv")
    st.caption("O CSV contém documentos completos. Armazene-o somente em local protegido.")
    with st.expander("Excluir registro"):
        ids = [r["ID"] for r in registros]
        id_alvo = st.selectbox("ID do registro", ids)
        confirmar = st.checkbox("Confirmo a exclusão definitiva deste registro.")
        if st.button("Excluir registro", disabled=not confirmar):
            try:
                banco.excluir(id_alvo)
                st.rerun()
            except Exception:
                erro_servico()

if st.query_params.get("admin") == "1":
    admin()
elif st.session_state.get("cadastro_enviado"):
    st.caption(responsavel)
    st.title("Cadastro finalizado")
    st.warning(MENSAGEM)
    if st.button("Voltar", use_container_width=True):
        st.session_state.pop("cadastro_enviado", None)
        st.rerun()
else:
    publico()
