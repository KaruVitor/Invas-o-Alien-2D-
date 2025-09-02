# Aventura Alien

Este é um jogo de plataforma 2D simples e divertido, onde um herói alienígena coleta moedas e evita inimigos. O jogo foi criado usando a biblioteca **PgZero**, com foco em cumprir uma série de requisitos específicos de um projeto de programação para empresa de educação internacional Kodland.

---

## Recursos do Jogo

* **Gênero:** Plataforma.
* **Mecânicas:** Movimento horizontal, pulo com física aprimorada (incluindo "Coyote Time" e "Jump Buffer"), coleta de itens e colisão com inimigos.
* **Gráficos e Som:** Animações para o jogador e inimigos, música de fundo e efeitos sonoros para as ações (pulo, dano, coleta de moedas).
* **Estrutura:** O jogo possui um menu inicial, tela de "Game Over" e é construído com classes (`Player`, `AnimatedActor`, `PatrollingEnemy`) para uma organização limpa do código.

---

## Como Rodar o Jogo

Para executar o jogo, você precisará ter o **Python** e a biblioteca **PgZero** instalados.

1.  **Instale o PgZero:**
    ```bash
    pip install pgzero
    ```

2.  **Baixe os arquivos do jogo:**
    Clone este repositório ou baixe o arquivo `jogo.py` e as pastas `images` e `sounds`.

3.  **Execute o jogo:**
    Abra um terminal na pasta do projeto e use o comando:
    ```bash
    pgzrun jogo.py
    ```

---

## Requisitos do Projeto

O código foi desenvolvido seguindo rigorosamente a lista de requisitos:

-   Uso das bibliotecas `PgZero`, `math`, `random` e `pygame.Rect`.
-   Implementação do gênero de plataforma.
-   Um menu inicial com botões.
-   Música de fundo e efeitos sonoros.
-   Inimigos perigosos com movimentação.
-   Animações para os sprites do jogador e dos inimigos.
-   Uso de classes para implementar o comportamento dos personagens.
-   Nomes de variáveis e funções claros e em inglês.
-   Uma mecânica de jogo única e funcional.
-   Código independente e completo.

---

Aproveite o jogo!