# Cobrita

Cobrita é um jogo da cobrinha para desktop feito em Python com CustomTkinter. Escolha **Solo** para jogar com Mig ou Bibia, ou **Dupla** para as duas somarem 20 frutas no mesmo teclado.

A cobrita cresce e ganha um ponto a cada fruta. A velocidade aumenta a cada 5 pontos, até o intervalo mínimo de 60 ms entre movimentos. A partida termina ao bater na borda ou no próprio corpo. O recorde aparece na tela inicial e fica salvo entre sessões em `~/.cobrita/recorde.sqlite3`.

## Jogar no Windows

Você pode jogar no **Windows de 64 bits (x64)** sem instalar Python. O `Cobrita.exe` já inclui tudo o que o jogo precisa.

1. [Baixe o Cobrita.exe v1.1.0 para Windows x64](https://github.com/Mikaziel/Cobrita/releases/download/v1.1.0/Cobrita.exe).
2. Na pasta **Downloads**, dê dois cliques em `Cobrita.exe` para abrir o jogo.
3. No Solo, use as **setas** ou **WASD**. Na Dupla, Mig usa **WASD** e Bibia usa as **setas**.

## Jogar no macOS

O app para **Mac com Apple Silicon (M1 ou posterior) e macOS 26 ou mais recente** já inclui o Python.

1. [Baixe o Cobrita v1.1.0 para Mac (.zip)](https://github.com/Mikaziel/Cobrita/releases/download/v1.1.0/Cobrita-v1.1.0-macOS-arm64.zip).
2. No Finder, descompacte o ZIP e dê dois cliques em `Cobrita.app` para jogar.

### Atalho para quem joga pelo código-fonte

No Finder, abra a pasta do Cobrita e dê dois cliques em `Jogar_Cobrita.command`. O atalho abre o Terminal e inicia o jogo.

Para usar o atalho, o comando `lpoogui` precisa estar configurado no Zsh e apontar para um Python com Tkinter e CustomTkinter disponíveis.

## Como executar pelo código-fonte

Use um Python com Tkinter disponível. O jogo foi testado no macOS com Python 3.14 e Tk 9. Você pode conferir o Tkinter com `python3 -m tkinter`, que abre uma janela de demonstração.

Na raiz do repositório, crie um ambiente virtual e instale a dependência. Os comandos abaixo são para o Terminal do macOS ou Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirement.txt
python cobrita.py
```

Se você já usa o atalho local `lpoogui` com CustomTkinter instalado, pode iniciar com `lpoogui cobrita.py` na raiz do repositório.

## Controles

| Tecla ou botão | Ação |
| --- | --- |
| Setas ou **W**, **A**, **S**, **D** | Iniciar o movimento e mudar de direção |
| **Espaço** | Pausar ou retomar a partida |
| **R** ou **Reiniciar** | Começar uma nova partida com as mesmas escolhas |
| **Voltar** | Retornar à tela anterior ou ao menu inicial |

## Estrutura do projeto

```text
cobrita.py              # Ponto de entrada do jogo
requirement.txt         # Dependência do projeto
jogo/
├── configuracao.py    # Tabuleiro, velocidade e direções
├── desenhos.py        # Personagens, frutas e cores dos efeitos
├── menus.py           # Tela inicial e seleção de personagem e fruta
├── partida.py         # Controles, movimento, colisões e resultado
└── recorde.py         # Leitura e gravação do recorde local
```
