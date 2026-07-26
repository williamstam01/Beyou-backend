# BE You — Backend

Backend da plataforma BE You: recomendação inteligente de vídeos educacionais.

## O que esse backend faz

Recebe um pedido do usuário (ex: *"quero aprender sobre citologia para o
ensino médio"*) e devolve os melhores vídeos do YouTube sobre o tema,
seguindo o pipeline:

1. Entende o pedido (tema + nível desejado)
2. Busca vídeos candidatos na YouTube
3. Filtra por nível de complexidade (funil)
4. Ranqueia por popularidade + credibilidade do canal + recência
5. Devolve o resultado final (com diversidade de nível quando o pedido for aberto)

## Estrutura de pastas

```
backend/
├── main.py                        → liga tudo, é o que você roda
├── config.py                      → configurações gerais
├── database.py                    → conexão com o banco
├── models/                        → tabelas do banco de dados
├── schemas/                       → formato de entrada/saída da API
├── services/                      → toda a lógica (o "cérebro")
│   ├── interpretador_busca.py     → entende o pedido do usuário
│   ├── youtube_api.py             → busca vídeos e canais no YouTube
│   ├── transcript.py              → extrai o texto falado do vídeo
│   ├── complexidade.py            → classifica o nível do vídeo
│   ├── credibilidade.py           → calcula credibilidade do canal
│   ├── ranking.py                 → calcula o ranking final
│   └── orquestrador.py            → executa tudo na ordem certa
└── routers/
    └── recomendacao.py            → a rota que o frontend vai chamar
```

## Como rodar (passo a passo)

### 1. Instalar o Python
Se ainda não tiver, baixe em https://www.python.org/downloads/ (versão 3.11 ou mais nova).

### 2. Instalar o PostgreSQL
Baixe em https://www.postgresql.org/download/ e crie um banco vazio chamado `beyou_db`.

### 3. Instalar as dependências do projeto
Dentro da pasta `backend/`, rode no terminal:
```
pip install -r requirements.txt
```

### 4. Configurar suas chaves
Copie o arquivo `.env.example` para um novo arquivo chamado `.env`:
```
cp .env.example .env
```
Depois abra o `.env` e preencha:
- `DATABASE_URL` com os dados do seu PostgreSQL
- `YOUTUBE_API_KEY` — crie gratuitamente em https://console.cloud.google.com (ative a "YouTube Data API v3")
- `GEMINI_API_KEY` — **grátis, sem cartão de crédito** — crie em https://aistudio.google.com/apikey

### 5. Rodar o servidor
```
uvicorn main:app --reload
```

Se tudo der certo, você verá uma mensagem indicando que o servidor está
rodando em `http://127.0.0.1:8000`. Abra esse endereço no navegador —
se aparecer uma mensagem com `"status": "no ar"`, funcionou.

### 6. Testar a API
Acesse `http://127.0.0.1:8000/docs` no navegador — o FastAPI gera
automaticamente uma tela interativa onde você pode testar a rota de
recomendação sem precisar do frontend ainda.

## Como publicar de verdade (deploy)

Este backend já está pronto pra deploy via Docker. O caminho mais simples pra
quem está começando é o **Render** (tem plano gratuito, não pede cartão pro free tier):

1. Suba essa pasta `backend/` para um repositório no GitHub (pode ser privado).
2. Crie uma conta em https://render.com e conecte seu GitHub.
3. Clique em "New +" → "Blueprint" e aponte pro repositório — o arquivo
   `render.yaml` já está configurado com o banco PostgreSQL e o serviço web juntos.
4. Nas configurações do serviço, preencha as 3 variáveis de ambiente:
   `YOUTUBE_API_KEY`, `GEMINI_API_KEY` (a `DATABASE_URL` o próprio Render
   preenche sozinho, já que o banco foi criado junto pelo blueprint).
5. Espere o deploy terminar — o Render te dá uma URL pública, tipo
   `https://beyou-backend.onrender.com`.
6. Cola essa URL no campo "URL do backend" dentro do frontend (`beyou-frontend.html`,
   no painel "Modo de teste real") — a partir daí a plataforma usa o backend
   real automaticamente, com filtro de complexidade e tudo.

**Nota sobre o plano gratuito:** ele "dorme" depois de um tempo sem uso e demora
uns 30-50 segundos pra acordar na primeira chamada depois disso. Normal para testes;
se isso incomodar depois, dá pra migrar pra um plano pago quando fizer sentido.

## O que NÃO está incluído neste MVP (de propósito)
- Resumo, exercícios e reflexões pós-vídeo (fase seguinte — os dados
  já ficam salvos preparados para isso, como combinamos)
- Sistema de pagamento (o campo já existe no banco, reservado, mas sem lógica)
- Design e interface (isso é frontend, próxima etapa)

## Suporte
beyousupport@gmail.com
