# Assistente Bot

### Quickstart

TL;DR
```
sh quickstart.sh
# configure shortcuts (but how?)
```

### Como usar isso na prática no Ubuntu com Wayland (via Docker)

**Passo 1**: Cadastre suas chaves de API

Dentro da pasta do projeto, certifique-se de ter um arquivo chamado `.env`:

```bash
touch .env
nano .env
```

E adicione suas chaves:

```bash
export OPENAI_API_KEY=sua_chave_aqui
export GEMINI_API_KEY=sua_chave_aqui
```

**Passo 2**: Construa a imagem Docker

Com o `Dockerfile` incluído no projeto, construa a imagem do assistente rodando na raiz do projeto:

```bash
docker build -t aaaa-aaaaa .
```

**Passo 3**: Inicie o servidor no terminal

No terminal, inicie o servidor rodando o script `server.sh`. Ele vai invocar o container, carregar as bibliotecas (como EasyOCR e Gemini/OpenAI) e ficar esperando solicitações. Deixe essa janela do terminal aberta:

```bash
./server.sh
```

*(Caso prefira rodar manualmente, verifique o conteúdo de `server.sh` para ver como o container é invocado)*

**Passo 4**: Configure o atalho no seu Gerenciador de Janelas

Vá nas Configurações de Teclado (Keyboard Shortcuts) do seu sistema (GNOME Settings, KDE System Settings, etc.). Adicione um Atalho Personalizado (Custom Shortcut):

**Nome**: Assistente IA
**Comando**: `/home/jet/Desktop/disciplinas/sbd2/bot/trigger.sh`
*(Atenção: certifique-se de usar o caminho absoluto da pasta do seu projeto!)*
**Atalho**: Pressione `Ctrl + Alt + A` (ou o atalho que preferir)

**Segundo Atalho (Clipboard -> IA -> Caixa de Copiar):**

Adicione um segundo Atalho Personalizado (Custom Shortcut):

**Nome**: Assistente IA (Clipboard)
**Comando**: `/home/jet/Desktop/disciplinas/sbd2/bot/trigger_clipboard.sh`
**Atalho**: Escolha o atalho desejado (ex: `Ctrl + Alt + C`)

Quando acionado, ele lê o conteúdo atual da área de transferência (clipboard), envia para o provedor configurado (`gemini` ou `openai`) e exibe a resposta em uma pequena caixa branca com um único botão de copiar. Ao clicar no botão, a resposta completa é copiada para o clipboard e a caixa é fechada imediatamente.

### O que vai acontecer agora?

Toda vez que você pressionar o atalho global, o sistema executará o script `trigger.sh` que roda o container Docker do gatilho. Ele conecta no socket compartilhado `/tmp/assistente_ia.sock`, envia a mensagem "CAPTURA" para o servidor principal e se encerra em instantes. 

O servidor, que está rodando em outro container e já carregou o modelo em memória, recebe o comando, tira o print usando o dbus/Wayland no host, processa e exibe a resposta num overlay discreto no canto da tela!

### Criptografar / Descriptografar o `.env`

Caso queira armazenar ou compartilhar o arquivo `.env` de forma protegida por senha (sem dependências externas, usando apenas a biblioteca padrão do Python), utilize o script `env_crypto.py`:

```bash
# Criptografar .env -> .env.enc
python3 env_crypto.py encrypt

# Descriptografar .env.enc -> .env
python3 env_crypto.py decrypt
```

A senha será solicitada de forma oculta no terminal. Você também pode informar caminhos personalizados ou sobrescrever o arquivo de saída sem confirmação:

```bash
python3 env_crypto.py encrypt -i .env -o .env.enc -f
python3 env_crypto.py decrypt -i .env.enc -o .env -f
```

