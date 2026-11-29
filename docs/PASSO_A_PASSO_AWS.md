# Passo a passo: pipeline no AWS CodePipeline

Tempo estimado: 40–60 min. Use **uma única região** em tudo (ex.: `us-east-1`).

## 0. Subir o código para o GitHub

```bash
cd biblioteca
git init
git add .
git commit -m "Versão inicial da API de Biblioteca"
git branch -M main
git remote add origin https://github.com/<usuario>/<repositorio>.git
git push -u origin main
```

## 1. Criar o repositório de imagens (ECR)

1. Console AWS → **Elastic Container Registry** → **Create repository**.
2. Visibilidade: **Private**. Nome: `biblioteca-api` (tem que ser exatamente esse nome,
   ou altere `IMAGE_REPO_NAME` no `buildspec-release.yml`).
3. **Create**.

## 2. Criar o pipeline

Console AWS → **CodePipeline** → **Create pipeline**.

1. **Creation option:** *Build custom pipeline* → Next.
2. **Pipeline settings:** nome `biblioteca-pipeline`, tipo **V2**, *New service role* → Next.
3. **Source:**
   - Provider: **GitHub (via GitHub App)** → *Connect to GitHub* → autorize e instale o app
     no repositório.
   - Repository: o repositório do grupo. Default branch: `main`.
   - Trigger: **push** na branch `main` (já vem marcado por padrão).
   - Next.
4. **Build:**
   - Provider: **AWS CodeBuild** → **Create project** (abre uma janela):
     - Nome: `biblioteca-commit`
     - Environment: *Managed image* → *Ubuntu* → *Standard* → `aws/codebuild/standard:7.0`
     - Service role: *New service role*
     - Buildspec: *Use a buildspec file* → nome `buildspec-commit.yml`
     - **Continue to CodePipeline**
   - Next.
5. **Test** e **Deploy:** *Skip* (vamos adicionar manualmente a seguir).
6. **Create pipeline.** Ele já roda uma vez: a etapa Build deve ficar verde.

## 3. Adicionar a etapa de Teste de Aceitação

1. No pipeline → **Edit**.
2. (Opcional) Renomeie a etapa *Build* para **Commit**.
3. Abaixo da etapa Commit → **+ Add stage** → nome `TesteDeAceitacao`.
4. **+ Add action group**:
   - Action name: `Aceitacao`
   - Action provider: **AWS CodeBuild**
   - Input artifacts: **SourceArtifact**
   - Project name → **Create project**:
     - Nome `biblioteca-aceitacao`, mesma imagem `standard:7.0`,
       buildspec `buildspec-aceitacao.yml`
   - **Done**.

## 4. Adicionar a etapa de Lançamento

1. Ainda em **Edit** → **+ Add stage** no final → nome `Lancamento`.
2. **+ Add action group**:
   - Action name: `PublicarImagem`
   - Provider: **AWS CodeBuild**, Input artifacts: **SourceArtifact**
   - **Create project**:
     - Nome `biblioteca-release`, imagem `standard:7.0`
     - Marque **Privileged** (*Enable this flag if you want to build Docker images*)
     - Buildspec `buildspec-release.yml`
   - **Done** → **Save**.

## 5. Dar permissão de ECR ao projeto de lançamento

1. Console → **IAM** → **Roles** → procure `codebuild-biblioteca-release-service-role`.
2. **Add permissions** → **Attach policies** → `AmazonEC2ContainerRegistryPowerUser` → **Add**.

## 6. Testar o disparo automático

Faça qualquer alteração, commit e push na `main`:

```bash
git commit --allow-empty -m "Testando pipeline"
git push
```

O pipeline deve rodar sozinho: **Source → Commit → TesteDeAceitacao → Lancamento**.

**Tirem prints** para o relatório e os slides:
- O pipeline inteiro verde.
- Aba **Reports** do CodeBuild (relatório dos testes de unidade/integração/aceitação).
- A imagem com a tag do commit no ECR.
- Uma execução que falhou (quebre um teste de propósito, faça push e mostre o pipeline
  parando na etapa Commit) para demonstrar que o pipeline barra código com defeito.

## 7. Entrega para os usuários (rodar a imagem publicada)

Em qualquer máquina com Docker e AWS CLI configurada:

```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ID_CONTA>.dkr.ecr.us-east-1.amazonaws.com
docker run -p 5000:5000 <ID_CONTA>.dkr.ecr.us-east-1.amazonaws.com/biblioteca-api:latest
curl http://localhost:5000/health
```

## Problemas comuns

| Erro | Solução |
|---|---|
| `Cannot connect to the Docker daemon` | Faltou marcar **Privileged** no projeto `biblioteca-release` (CodeBuild → projeto → Edit → Environment). |
| `AccessDenied ... ecr` | Faltou o passo 5 (política do ECR). |
| `repository ... does not exist` | O repositório ECR não se chama `biblioteca-api` ou está em outra região. |
| `YAML_FILE_ERROR ... buildspec` | O nome do buildspec no projeto está diferente do arquivo no repositório. |
| Pipeline não dispara no push | Confira em Source se a branch é `main` e se o trigger de push está ativo. |

## Depois da apresentação

Apaguem pipeline, projetos CodeBuild e repositório ECR para não gerar custos.
