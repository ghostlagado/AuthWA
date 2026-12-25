# AuthWA

**Automação de tarefas no WhatsApp a partir de scripts Python.**

O AuthWA é uma biblioteca para automatizar interações com o WhatsApp Desktop, permitindo enviar mensagens, compartilhar imagens e transformar dados de bancos de dados em conteúdos visuais.

## Destaques

- Envio automatizado de mensagens e imagens.
- Rotinas programadas de comunicação com o módulo **Parcial**.
- Integração com bancos de dados por SQLAlchemy.
- Geração de imagens a partir de consultas SQL.

## Tecnologias

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white)
![WhatsApp](https://img.shields.io/badge/WhatsApp_Automation-25D366?logo=whatsapp&logoColor=white)

## Status

Biblioteca Python publicada como **wa_rpa**, evolução do projeto AuthWA. A automação depende da interface do WhatsApp Desktop e da disponibilidade da sessão aberta. O módulo antigo continua disponível em `import authWA`.

## Variáveis de ambiente

Credenciais ficam fora do código. Copie `.env.example` para `.env` (o arquivo `.env` não entra no git) e preencha:

| Variável | Uso |
| --- | --- |
| `SMTP_EMAIL` | Remetente |
| `SMTP_PASSWORD` | Senha de app do SMTP |
| `SMTP_TO` | Quem recebe o log de erro |
| `SMTP_HOST` | Servidor SMTP (padrão `smtp.gmail.com`) |
| `SMTP_PORT` | Porta SMTP (padrão `587`) |

`SMTP_PWD` ainda é aceita como alias de `SMTP_PASSWORD`. Sem essas variáveis o erro só vai para `logs/error_logs.log`.

[Documentação do projeto](https://authwa.readthedocs.io) · [Código-fonte](https://github.com/ghostlagado/AuthWA)
