# HELPER - Sistema de Chamados

Sistema de gerenciamento de chamados desenvolvido em Flask.

## Deploy no Render

### Configuração Automática

Este projeto está configurado para deploy automático no Render usando o arquivo `render.yaml`.

### Passos para Deploy:

1. **Faça push do código para um repositório Git** (GitHub, GitLab, etc.)

2. **Crie uma conta no Render** (https://render.com)

3. **Conecte seu repositório:**
   - No dashboard do Render, clique em "New +"
   - Selecione "Web Service"
   - Conecte seu repositório GitHub/GitLab
   - Selecione o repositório do projeto

4. **Configuração será automática** graças ao `render.yaml`:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn -w 4 -b 0.0.0.0:$PORT app:app`
   - Variáveis de ambiente serão configuradas automaticamente

### Variáveis de Ambiente

As seguintes variáveis serão configuradas automaticamente:
- `SECRET_KEY`: Gerada automaticamente pelo Render
- `PORT`: Definida automaticamente pelo Render
- `FLASK_ENV`: Definida como "production"

### Banco de Dados

Por padrão, o projeto usa SQLite em desenvolvimento. Para produção no Render:

- **Opção 1 (Recomendada):** Adicionar um PostgreSQL Database no Render
  - No dashboard, clique em "New +" > "PostgreSQL"
  - Copie a DATABASE_URL e adicione como variável de ambiente no Web Service

- **Opção 2:** Continuar com SQLite (dados serão perdidos a cada deploy)

### Estrutura de Arquivos Adicionada:

- `render.yaml`: Configuração de deploy automático
- `.env.example`: Exemplo de variáveis de ambiente
- `requirements.txt`: Atualizado com `psycopg2-binary` para PostgreSQL

### Modificações no Código:

- `app.py` foi ajustado para:
  - Usar variáveis de ambiente para configurações
  - Configurar porta dinamicamente (`PORT`)
  - Suportar PostgreSQL em produção
  - Desabilitar debug em produção

## Desenvolvimento Local

Para desenvolvimento local, você pode usar SQLite e as configurações padrão:

```bash
pip install -r requirements.txt
python app.py
```

## Funcionalidades

- Sistema de login e registro
- Gerenciamento de chamados
- Níveis de usuário (admin/usuário comum)
- Interface web responsiva