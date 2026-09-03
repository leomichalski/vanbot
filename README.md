### Como usar isso na prática no Wayland

Agora nós dividimos o script em duas partes que vivem no mesmo arquivo.

**Passo A:** Inicie o seu script no terminal (como você sempre faz) e **deixe essa janela do terminal aberta**.
```bash
./server.sh
```
*Ele vai carregar o EasyOCR e ficar lá, travado e pronto, esperando solicitações.*

**Passo B:** Configure o atalho no seu Gerenciador de Janelas.
Vá nas **Configurações de Teclado (Keyboard Shortcuts)** do seu sistema (GNOME Settings, KDE System Settings, etc.). Adicione um **Atalho Personalizado (Custom Shortcut)**:

*   **Nome:** Assistente IA
*   **Comando:** `python3 /caminho/completo/para/o/seu/script.py --trigger` *(Atenção: certifique-se de usar o caminho absoluto do seu projeto, ex: `/home/user/meu_projeto/script.py` e apontar para o `python` do seu ambiente virtual se estiver usando um)*
*   **Atalho:** Pressione `Ctrl + Alt + A`

### O que vai acontecer agora?
Toda vez que você pressionar o atalho global, o próprio Wayland tem a autorização para capturar isso. Ele executará aquele comandinho rápido (`--trigger`). O comandinho só entra no socket `/tmp/assistente_ia.sock`, fala a palavra "CAPTURA" pro servidor principal e se encerra em 0.01 segundos. O seu servidor, que já tem o EasyOCR na RAM, processa a captura imediatamente.
