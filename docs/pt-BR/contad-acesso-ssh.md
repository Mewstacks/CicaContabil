# Acesso SSH do CICA ao SVAPL02 (D-441)

O CICA passa a executar comandos no SVAPL02 por SSH, sem AnyDesk. O caminho é um Cloudflare Tunnel em modo rede
privada: o servidor da CONTAD abre um túnel de saída para a Cloudflare, e o Mac do responsável entra pelo app
WARP. Nenhuma porta é aberta no roteador da CONTAD e não é preciso domínio.

São três partes. A ordem importa: A, B e C.

O pacote para o servidor está em `~/Downloads/CICA-CONTAD-SSH-2026-12-02/`:

- `instalar-ssh-svapl02.ps1`;
- `salvar-credencial-dominio.ps1`;
- `CicaDominio.psm1`;
- `chave-publica-cica.pub`;
- `SHA256SUMS.txt`.

## A. Cloudflare, no seu navegador (uns 10 minutos)

1. Entre em <https://one.dash.cloudflare.com> com a sua conta Cloudflare e crie a organização Zero Trust:
   - escolha um nome de equipe (por exemplo `cica`); ele será usado no passo C;
   - escolha o plano **Free**;
   - a Cloudflare pode pedir um cartão mesmo no plano gratuito, mas não cobra nada.
2. Vá em **Networks → Tunnels → Create a tunnel → Cloudflared** e dê o nome `cica-svapl02`.
3. A tela mostra um comando de instalação. **Não rode esse comando.** Copie só o token: o trecho longo depois de
   `service install`, que começa com `eyJ`. Ele será colado no passo B.3.
4. Em **Settings → WARP Client → Device enrollment permissions**, crie uma regra que permita só o seu e-mail. O
   login é por código enviado ao e-mail (One-time PIN).
5. Em **Settings → WARP Client → Device settings**, abra o perfil **Default**:
   - em **Split Tunnels**, troque para **Include IPs and domains**. Assim, só o SVAPL02 passa pelo WARP e o resto
     da internet do Mac não muda;
   - o IP do servidor é incluído no passo B.5.
   - se houver a opção de modo do serviço, escolha **Traffic only**, para não mudar o DNS do Mac.

## B. No SVAPL02, pelo AnyDesk (uns 10 minutos)

1. Copie a pasta do pacote para `C:\CICA\acesso-remoto` no SVAPL02.
2. Abra o **Windows PowerShell como administrador** e rode:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass -Force
   cd C:\CICA\acesso-remoto
   .\instalar-ssh-svapl02.ps1 -ChavePublica .\chave-publica-cica.pub
   ```

3. Quando o script pedir, cole o token do passo A.3 e tecle Enter. O token não aparece na tela.
   - Se o Windows não conseguir instalar o OpenSSH (servidor com WSUS ou sem acesso ao Windows Update), rode de
     novo acrescentando `-UsarMsiOpenSsh`.
   - Se o script avisar que já existe um SSH ou um `cloudflared` no servidor, ele para sem mexer em nada. Nesse
     caso, me mande a mensagem.
4. Guarde a credencial somente leitura do Domínio:

   ```powershell
   .\salvar-credencial-dominio.ps1
   ```

   - Digite a senha do usuário **EXTERNO** na janela.
   - O script testa a conexão antes de gravar. A senha fica cifrada no servidor e eu nunca a vejo.
5. O script de instalação termina com um bloco verde. **Copie o bloco e cole no chat.** Ele traz o IP e a chave
   pública do servidor, e nenhum dos dois é segredo.
   - No painel da Cloudflare, abra o túnel `cica-svapl02` e, em **Private networks (CIDR)**, adicione o valor de
     `rota_privada` (por exemplo `192.168.0.10/32`).
   - Adicione o mesmo valor em **Split Tunnels** (passo A.5).

## C. No Mac (uns 5 minutos)

1. Instale o WARP. O instalador pede a senha do Mac:

   ```bash
   brew install --cask cloudflare-warp
   ```

2. Abra o Cloudflare WARP e vá em **Preferências → Conta → Login com Cloudflare Zero Trust**. Informe o nome da
   equipe do passo A.1 e o código que chegar no e-mail.
3. Deixe o WARP **ligado**.

Depois disso, eu faço sozinho:

- registro a chave do servidor em `~/.ssh/known_hosts_cica`;
- crio o atalho `svapl02` em `~/.ssh/config`;
- testo com `ssh svapl02 hostname`;
- registro o teste em VALIDACOES.

## O que eu faço e o que continua com você

| Pelo SSH, eu faço | Continua pedindo a você |
|---|---|
| Rodar as leituras do Domínio (`inspect-contad-*`), que só leem | Instalar ou atualizar o agente, reiniciar serviços |
| Ler logs, arquivos e o estado do agente e do serviço | Qualquer mudança de configuração do servidor |
| Trazer os resultados (JSON) para o Mac | Mudanças no painel da Cloudflare e o token |

- Nada é escrito no Domínio.
- Cada execução fica registrada em `VALIDACOES.md`.

## Como cortar o acesso

- **Na hora:** desligue o serviço `cloudflared` no SVAPL02 ou apague o túnel `cica-svapl02` no painel.
- **De vez:** no PowerShell do SVAPL02, como administrador:

  ```powershell
  Stop-Service cloudflared
  Disable-LocalUser cica-ssh
  Remove-NetFirewallRule -Name CICA-SSH-Tunel
  ```

  Depois, apague o túnel no painel da Cloudflare.

## Detalhes técnicos

- **Usuário:** `cica-ssh`, administrador, com senha aleatória descartada.
  - O SVAPL02 é o controlador do domínio `contad.local`. Por isso a conta é do domínio (`contad\cica-ssh`) e
    administra a rede inteira, não só o servidor. O responsável decidiu mantê-la assim (D-441, item 8).
  - O `AllowUsers` lista as duas formas do nome.
  - Só entra com a chave Ed25519
  `SHA256:hJWGhvhnIfz2mD2baHvCek/yDNjB63aq/Y8KYZRVCO8`, gerada só para isso e guardada em `~/.ssh/cica_svapl02`
  no Mac do responsável.
- **`sshd`:**
  - só aceita chave e só o usuário `cica-ssh`;
  - escuta em `127.0.0.1` e no IP do servidor;
  - não permite encaminhamento de portas.
- **Firewall:** as regras do OpenSSH ficam desligadas. A regra `CICA-SSH-Tunel` aceita a porta 22 só vinda do
  próprio servidor, de onde o `cloudflared` conecta. Outros computadores da rede da CONTAD não alcançam o SSH.
- **`cloudflared`:** versão 2026.11.2, MSI oficial com SHA-256
  `b74b40da283fdbb45122b32af4d00b4227c80fb222c3b5ec0634a82f712c5836`.
- **Credencial do Domínio:** fica em `C:\ProgramData\CICA\acesso-remoto\dominio-externo.bin`, cifrada com DPAPI
  de máquina e legível só por Administradores e SYSTEM.
  - Não é usado o cofre de credenciais do Windows porque a sessão SSH por chave não consegue abri-lo.
  - Os scripts usam o módulo `CicaDominio.psm1` e nunca exibem a senha.
