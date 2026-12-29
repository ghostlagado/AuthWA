# wa_rpa

Automação de WhatsApp Desktop em Python. O pacote no PyPI se chama **wa_rpa**. O nome antigo, AuthWA, não recebe mais versões novas.

Com o `wa_rpa` você envia texto e imagem para um contato, monta uma imagem a partir de uma consulta SQL e deixa uma rotina repetir isso em horários definidos.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PyPI](https://img.shields.io/pypi/v/wa_rpa?label=wa_rpa)

## Antes de começar

A automação controla o teclado da máquina. Ela foi feita para o **Windows**, com o **WhatsApp Desktop** já instalado e com a sessão aberta.

Deixe assim antes de rodar o script:

1. Abra o WhatsApp Desktop e confirme que você está logado.
2. Abra o terminal por cima do WhatsApp. O script usa `Alt+Tab` para ir até a janela anterior, que precisa ser o WhatsApp.
3. Não mexa no mouse nem no teclado enquanto um envio estiver em andamento. Cada ação espera cerca de 1 segundo, e um envio completo leva mais alguns segundos.

O contato ou o número precisa ser encontrado pela busca do próprio WhatsApp.

## Instalação

```bash
pip install wa_rpa
```

Python compatível: 3.9 até 3.x anterior ao 4.

## Primeiro envio

```python
from wa_rpa import WA

whats = WA()
whats.enviar_msg(
    nome="Nome do contato",
    mensagem="Mensagem enviada pelo wa_rpa",
)
```

Com imagem, `mensagem` vira a legenda:

```python
whats.enviar_msg(
    nome="Nome do contato",
    mensagem="Segue o relatório",
    img="imagens/relatorio.png",
)
```

O caminho da imagem é o arquivo no seu computador. O retorno dos métodos de envio não devolve confirmação do WhatsApp: se a busca não achar o contato, o texto pode ir para a conversa que já estava aberta.

## Mensagens

| Método | Quando usar |
| --- | --- |
| `enviar_msg(nome, mensagem, img=None)` | Busca o contato pelo nome e envia texto ou imagem |
| `enviar_msg_nc(num, mensagem, img=None)` | Abre um chat novo pelo número |
| `continuos_msg(nome, listMsg, img=None)` | Várias mensagens seguidas para o mesmo contato |
| `enviar_msg_web(nome, mensagem, img=None)` | WhatsApp Web já aberto e em foco depois do `Alt+Tab` |

Várias mensagens para a mesma pessoa:

```python
whats.continuos_msg(
    nome="Nome do contato",
    listMsg=["Primeira linha", "Segunda linha"],
)
```

Número em chat novo. Use o formato que o WhatsApp aceita na busca, em geral com DDI e DDD:

```python
whats.enviar_msg_nc(
    num="5511999999999",
    mensagem="Olá",
)
```

WhatsApp Web: deixe o navegador logado em [web.whatsapp.com](https://web.whatsapp.com/) como janela anterior ao terminal e chame `enviar_msg_web`.

## Banco de dados

A conexão usa SQLAlchemy. Bancos aceitos em `bd`:

| `bd` | Banco | URL gerada |
| --- | --- | --- |
| `MSSQL` | SQL Server | ODBC Driver 18; `TrustServerCertificate` vem de `DB_TRUST_CERT` (default `no`) |
| `SQLITE` | SQLite | arquivo local |
| `MySQL` | MySQL | `mysql://` |
| `PSSQL` | PostgreSQL | `postgresql+psycopg2://` |

O padrão é `MSSQL`. No SQL Server, instale o [ODBC Driver 18](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server). MySQL e PostgreSQL pedem o driver correspondente no ambiente (`pymysql` ou `psycopg2`).

```python
from wa_rpa import WA

whats = WA()
whats.sql_connection(
    uid="usuario",
    pwd="senha",
    server="10.0.0.1",
    database="NOME_DO_BANCO",
    bd="MSSQL",
)
```

SQLite só usa o caminho do arquivo:

```python
whats.sql_connection(database="dados.db", bd="SQLITE")
```

`sql_connection` devolve o engine e também guarda ele em `whats.engine`. As funções de imagem usam essa conexão.

### Tabela em PNG

```python
caminho = whats.criar_imagem_SQL(
    consulta="SELECT Nome, Total FROM Vendas",
    arquivo="dist/vendas.png",  # opcional; o padrão é dist/temp.png
)
```

O retorno é o caminho do arquivo, não a imagem. Esse caminho entra em `img`:

```python
whats.enviar_msg(
    nome="Financeiro",
    mensagem="Vendas do dia",
    img=caminho,
)
```

`criar_imagem_SQL_GGPS` faz o mesmo e cola o logo `src/GPS.png` no topo. Se a consulta vier vazia e você passar `escalonadas=True`, o retorno é `src/zeradas.png`. Esses dois arquivos precisam existir na pasta de onde você roda o script.

## Rotina por horário

`Parcial` fica em loop e dispara funções quando o relógio chega na hora prevista. Por dentro ele já tem um `WA` em `p.whats`.

```python
from wa_rpa import Parcial

p = Parcial(hora_inicio=8, hora_final=18)

dia_de_semana = (
    lambda: p.whats.enviar_msg(nome="Equipe", mensagem="Parcial da manhã"),
    lambda: p.whats.enviar_msg(nome="Gestor", mensagem="Parcial da manhã"),
)

fim_de_semana = [
    lambda: p.whats.enviar_msg(nome="Plantão", mensagem="Estamos no fim de semana"),
]

p.main_loop([dia_de_semana, fim_de_semana])
```

Regras do agendamento:

- **Tupla** roda de segunda a sexta.
- **Lista** roda no sábado e no domingo.
- Use `lambda` para o envio não acontecer na hora de montar a lista.
- Cada lote concluído avança a próxima hora cheia. Se você ligar o script às 11:25 com início às 8, a primeira execução fica para as 12:00. Se ainda não chegou a hora de início, ele espera essa hora.
- `hora_inicio` e `hora_final` são horas inteiras. O padrão do código é `0` e `23`, o dia inteiro. Para expediente, passe `8` e `18`.
- Quando o relógio chega em `hora_final`, a próxima hora volta para `hora_inicio`.
- O terminal mostra a hora em que o próximo lote está marcado. O loop não termina sozinho.

Para já nascer conectado ao banco, passe os quatro dados. Os nomes são `uid`, `pwd`, `server` e `database`:

```python
p = Parcial(
    uid="usuario",
    pwd="senha",
    server="10.0.0.1",
    database="NOME_DO_BANCO",
    bd="MSSQL",
    hora_inicio=8,
    hora_final=18,
)
```

`tipo="web"` abre o WhatsApp Web no navegador ao entrar no loop. O envio pela web continua sendo `p.whats.enviar_msg_web`, com a sessão já autenticada.

Uma falha dentro do lote é registrada em `logs/error_logs.log`. Se o e-mail estiver configurado, o mesmo erro também é enviado.

## E-mail quando der erro

Nada de senha no código. Copie `.env.example` para `.env` na pasta de onde o programa roda, ou exporte as variáveis no sistema. O `.env` não entra no git.

| Variável | Função |
| --- | --- |
| `SMTP_EMAIL` | Remetente |
| `SMTP_PASSWORD` | Senha de app do SMTP |
| `SMTP_TO` | Quem recebe o aviso |
| `SMTP_HOST` | Servidor. Padrão: `smtp.gmail.com` |
| `SMTP_PORT` | Porta. Padrão: `587` |

`SMTP_PWD` ainda é aceita no lugar de `SMTP_PASSWORD`. Sem remetente, senha ou destinatário, o erro fica só no log.

No Gmail, a senha é uma senha de app, não a senha da conta.

## Onde os arquivos aparecem

| Caminho | Conteúdo |
| --- | --- |
| `logs/error_logs.log` | Falhas do envio e do agendamento |
| `dist/temp.png` | Imagem padrão gerada pela consulta |

`LOG_DIR` e `DIST_DIR` no `.env` trocam essas pastas.

## Import legado

O import novo é `from wa_rpa import WA, Parcial`. Quem ainda tem script antigo pode usar `import authWA`, que aponta para as mesmas classes. Pacote para instalar: `wa_rpa`, não `authwa`.

Código e issues: [github.com/ghostlagado/AuthWA](https://github.com/ghostlagado/AuthWA). Manual no Read the Docs: [authwa.readthedocs.io](https://authwa.readthedocs.io).
