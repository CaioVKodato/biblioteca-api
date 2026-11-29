# API de Biblioteca

API REST para gerenciar o acervo de uma biblioteca: livros, leitores, empréstimos,
devoluções e multas por atraso. Projeto do TP1 de Gerência de Configuração e Evolução
de Software.

**Stack:** Python 3.12 · Flask · SQLite · pytest · Docker · AWS CodePipeline + CodeBuild + ECR

## Regras de negócio

| Regra | Valor padrão | Variável de ambiente |
|---|---|---|
| Prazo de empréstimo | 14 dias | `PRAZO_EMPRESTIMO_DIAS` |
| Máximo de empréstimos ativos por leitor | 3 | `MAX_EMPRESTIMOS_ATIVOS` |
| Multa por dia de atraso | R$ 2,00 | `MULTA_POR_DIA` |
| Teto da multa por empréstimo | R$ 50,00 | `MULTA_MAXIMA` |

- Leitor com multa pendente não pode fazer novos empréstimos até pagar.
- Livro só pode ser emprestado se houver exemplar disponível.
- Livro com empréstimo ativo não pode ser removido.
- ISBN (10 ou 13 dígitos) e e-mail são únicos.

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Saúde da aplicação e versão |
| POST | `/livros` | Cadastra livro (`titulo`, `autor`, `isbn`, `quantidade`, `ano`) |
| GET | `/livros?busca=termo` | Lista/busca livros por título ou autor |
| GET / PUT / DELETE | `/livros/<id>` | Consulta, atualiza ou remove livro |
| POST | `/usuarios` | Cadastra leitor (`nome`, `email`) |
| GET | `/usuarios`, `/usuarios/<id>` | Lista/consulta leitores |
| GET | `/usuarios/<id>/emprestimos?ativos=true` | Empréstimos do leitor |
| POST | `/usuarios/<id>/multa/pagamento` | Quita a multa pendente |
| POST | `/emprestimos` | Empresta (`usuario_id`, `livro_id`, `data_emprestimo` opcional) |
| GET | `/emprestimos?ativos=true` | Lista empréstimos |
| GET | `/emprestimos/atrasados` | Empréstimos ativos em atraso |
| GET | `/emprestimos/<id>` | Consulta empréstimo |
| POST | `/emprestimos/<id>/devolucao` | Devolve (`data_devolucao` opcional) e calcula multa |

## Arquitetura

```
app/
├── __init__.py          # fábrica da aplicação (injeção de dependências)
├── config.py            # configurações via variáveis de ambiente
├── database.py          # conexão SQLite e schema
├── models.py            # entidades: Livro, Usuario, Emprestimo
├── exceptions.py        # erros de domínio -> status HTTP
├── errors.py            # handlers de erro (respostas JSON)
├── validators.py        # validações de entrada
├── repositories/        # persistência (SQL)
├── services/            # regras de negócio
└── routes/              # endpoints HTTP (Blueprints)
tests/
├── unit/                # serviços isolados com repositórios falsos
├── integration/         # API + banco SQLite real (em memória)
└── acceptance/          # cenários ponta a ponta via HTTP contra o servidor rodando
```

## Rodando localmente

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app wsgi run            # http://localhost:5000
```

Com Docker:

```bash
docker build -t biblioteca-api .
docker run -p 5000:5000 biblioteca-api
```

## Testes

```bash
pytest tests/unit                 # unidade
pytest tests/integration          # integração
# aceitação: com a aplicação rodando em outro terminal
BASE_URL=http://localhost:5000 pytest tests/acceptance
```

## Pipeline de implantação (AWS CodePipeline)

Disparado a cada push na branch `main`:

```
GitHub (main) ──► Commit ──► Teste de Aceitação ──► Lançamento
                  build        sobe a app e roda      docker build,
                  unidade      cenários via HTTP      smoke test e
                  integração                          push no ECR
```

| Etapa | Projeto CodeBuild | Arquivo |
|---|---|---|
| Commit | `biblioteca-commit` | `buildspec-commit.yml` |
| Teste de aceitação | `biblioteca-aceitacao` | `buildspec-aceitacao.yml` |
| Lançamento | `biblioteca-release` | `buildspec-release.yml` |

Passo a passo de configuração: [`docs/PASSO_A_PASSO_AWS.md`](docs/PASSO_A_PASSO_AWS.md).
