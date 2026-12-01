#!/bin/zsh -i

cd -- "${0:A:h}" || exit 1

if ! command -v lpoogui >/dev/null; then
    print -u2 -- 'O comando lpoogui não está disponível neste Terminal.'
    read '?Pressione Enter para fechar...'
    exit 1
fi

if ! lpoogui cobrita.py; then
    print -u2 -- 'O Cobrita encontrou um erro. Veja a mensagem acima.'
    read '?Pressione Enter para fechar...'
    exit 1
fi
