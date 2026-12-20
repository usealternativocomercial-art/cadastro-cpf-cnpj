# Cadastro de CPF/CNPJ — V1

Site em Python + Streamlit. Formulário público para registro voluntário de interesse e painel administrativo para consulta dos documentos enviados.

## O que faz

- Valida os dígitos verificadores do CPF, CNPJ numérico e CNPJ alfanumérico (não verifica a existência ou situação do documento).
- Antes do envio, informa a finalidade, responsável, contato, retenção e que não há análise cadastral/de crédito. Exige autorização expressa.
- Após salvar, mostra: **Infelizmente, não conseguimos prosseguir com esse CPF/CNPJ.**
- Guarda documento criptografado, tipo, data/hora e texto do aviso no PostgreSQL. Cada envio é um registro independente.
- Permite consulta administrativa com senha, filtro por período, tipo e documento, exportação CSV e exclusão individual.
- Exige conexão TLS com o banco. O painel expira depois de 15 minutos.
- Usa nome da empresa e contato configuráveis, sem marca pré-definida.
- Datas exibidas no horário de Brasília.

## 1. Preparar o banco online

Crie um banco PostgreSQL dedicado de sua preferência (por exemplo, Neon ou Supabase). Copie sua URI de conexão PostgreSQL.

A URI tem formato parecido com:
```
postgresql://USUARIO:SENHA@HOST:5432/BANCO?sslmode=require
```

O aplicativo cria automaticamente sua tabela própria ao receber o primeiro cadastro ou quando você consulta o painel. Use uma conta de banco exclusiva para este aplicativo, não exponha o banco publicamente sem autenticação e mantenha os acessos restritos. Quando disponível, prefira a URI com verificação do certificado (sslmode=verify-full).

## 2. Gerar chave e senha

Extraia o ZIP em uma pasta. Abra o terminal nessa pasta, com Python 3.12 instalado:

```bash
python -m pip install -r requirements.txt
python gerar_segredos.py
```

Guarde a senha exibida e a chave de criptografia de maneira segura. O script não envia nada à internet. Anote o hash e a chave exibidos para a próxima etapa. A senha é aleatória.

**Não perca nem regenere a chave de criptografia enquanto existirem dados no banco**, pois os registros anteriores deixariam de ser legíveis. Não publique a senha, chave nem URI do banco no GitHub.

## 3. Criar o repositório no GitHub

1. Entre em https://github.com/ e crie um repositório (preferencialmente privado), por exemplo `cadastro-documentos`.
2. Envie o conteúdo extraído do ZIP ao repositório, incluindo a pasta oculta `.streamlit` com somente o arquivo `config.toml`. 
3. Não envie arquivos com segredos reais. O arquivo `secrets.exemplo.toml` é apenas um modelo sem credenciais.
4. Os arquivos `app.py`, `documentos.py`, `armazenamento.py` e `requirements.txt` devem ficar na raiz do repositório.

## 4. Publicar no Streamlit

1. Acesse https://share.streamlit.io/
2. Clique em **Create app** e escolha a opção de publicar um aplicativo existente.
3. Selecione o repositório criado, a branch `main` e o arquivo principal `app.py`.
4. Em **Advanced settings → Secrets**, cole as linhas abaixo, preenchendo todos os valores:

```toml
DATABASE_URL = "COLE_A_URI_REAL_DO_BANCO"
RESPONSAVEL = "NOME_REAL_DA_SUA_EMPRESA"
CONTATO_PRIVACIDADE = "E-MAIL_REAL_PARA_SOLICITACOES"
RETENCAO_DIAS = 90
ADMIN_PASSWORD_HASH = "COLE_O_HASH_GERADO"
CHAVE_CRIPTOGRAFIA = "COLE_A_CHAVE_GERADA"
```

5. Clique em **Deploy**. Configure o aplicativo como público nas opções de compartilhamento para que visitantes possam abrir o formulário sem conta do Streamlit. Não compartilhe o acesso ao workspace nem os segredos.

## 5. Links de acesso

Ao publicar, substitua o endereço de exemplo abaixo pelo endereço real do seu aplicativo.

- Formulário público: `https://cadastro-documentos.streamlit.app/`
- Área administrativa: `https://cadastro-documentos.streamlit.app/?admin=1`

Na área administrativa, digite a senha gerada no passo 2. Não é necessário divulgar esse link aos visitantes. O endereço administrativo não é a proteção: a senha é obrigatória.

## Testar localmente (opcional)

Crie `.streamlit/secrets.toml` com as mesmas configurações reais acima, sem enviá-lo ao GitHub. Execute:

```bash
python -m streamlit run app.py
```

Para executar testes automatizados sem banco externo, use:

```bash
python testar.py
```

## Cuidados antes de usar com dados reais

A V1 foi testada com banco simulado. Teste a conexão real e faça um envio de teste antes de divulgar. A validação é apenas matemática; não verifica a titularidade. Use o formulário somente quando houver uma finalidade legítima, autorização do próprio titular e transparência sobre a coleta, sem induzir o visitante a acreditar que há uma análise de crédito. Ajuste o aviso, contato e prazo de retenção à operação da empresa. O prazo é aplicado quando um novo cadastro ou consulta administrativa aciona a limpeza; para cumprimento de um prazo estrito mesmo sem visitas, programe também a limpeza no banco. Backups devem seguir a mesma política. Não divulgue CSVs.

A proteção contra tentativas de senha usa espera por sessão, além da senha aleatória e hash com PBKDF2. Ela não é um bloqueio global nem impede spam distribuído. Para operação pública de grande volume, complemente com autenticação gerenciada (MFA), limitação de requisições, proteção contra robôs, monitoramento e revisão de segurança. 

Documentação oficial:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
- https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/documentos-tecnicos/cnpj/manual-dv-cnpj.pdf
