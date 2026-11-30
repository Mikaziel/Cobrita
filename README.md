# Cobrita

Cobrita é um jogo da cobrinha para desktop feito em Python com CustomTkinter. Clique em **Play**, escolha **Mig** ou **Bibia** e selecione **Maçã** ou **Morango** para começar.

A cobrita cresce e ganha um ponto a cada fruta. A velocidade aumenta a cada 5 pontos, até o intervalo mínimo de 60 ms entre movimentos. A partida termina ao bater na borda ou no próprio corpo. O recorde aparece na tela inicial e fica salvo entre sessões em `~/.cobrita/recorde.sqlite3`.

## Como executar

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
