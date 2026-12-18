# Formato Marli: especificação

Tirado do vídeo de referência aprovado (podcast, 43 s, 9:16, uma pessoa falando para a câmera com microfone).
Os números foram medidos quadro a quadro na referência em 720×1280. Aqui estão convertidos para 1080 de largura.

## 1. Estrutura de cada bloco
```
        as pessoas vão          ← frase pequena, as palavras surgem conforme são faladas
       falar                    ← UMA palavra gigante (ênfase)
          com você vivendo      ← continuação pequena embaixo (opcional)
```
- **Toda frase tem uma ênfase.** O ritmo é de uma palavra gigante a cada ~1,6 s (27 em 43 s).
- A ênfase é a palavra que carrega o sentido: verbo forte ou substantivo emocional (medo, falar, fazendo,
  vivendo, propósito, chamou, paralisa, poder, voz, capaz, mover, vida, pessoas). Nunca artigo, preposição
  ou pronome.
- A frase pequena **encosta** no topo da palavra grande, com entrelinha negativa. Lida junto, parece um logotipo.
- A continuação entra embaixo, também encostada, e vai se completando palavra a palavra.
- Bloco **centralizado**, centro em ~60% da altura (peito/microfone). **Nunca no rosto**: com `--rostos`,
  o bloco desce para o topo ficar abaixo do queixo.
- **Sempre na frente** da pessoa e do microfone. Não usa o recurso de texto atrás.
- Sem caixa, sem contorno e sem cor de destaque. Só uma sombra muito leve (0 2px 14px, 22% de preto).

## 2. Fontes (tudo em minúsculas)
| Camada | Fonte | Peso | Espaçamento |
|---|---|---|---|
| Frase pequena | Inter | Bold 700 | −0,025em |
| Ênfase "sans" | Inter | Black 900 | −0,05em (letras quase se tocando) |
| Ênfase "serif" | Playfair Display | Black 900 *itálico* | −0,02em |

- A ênfase **alterna sans / serif**. Essa alternância é o que dá o ritmo e substitui o uso de cor.
  `marli.py blocos` já alterna. Dá para forçar a fonte de um bloco editando `"fonte"`.
  Dica: a serif itálica cai bem em verbos e palavras de emoção (falar, vivendo, medo, capaz, vida),
  e a sans Black em palavras de força (poder, voz, chamou, mover, fazendo).
- Tamanhos aprovados pelo cliente (base 1080): frase **36 px**; ênfase **170 px** (~4,7× a frase), no máximo
  66% da largura. A referência original era maior (44/262 px), mas o cliente achou gigante e pediu menor;
  a ênfase continua bem maior que a frase.
- **Nunca caixa alta.** Nem na ênfase.

## 3. Cor
- Texto em **branco gelo #ECEAEA**, nunca branco puro.
- Nenhuma ênfase colorida no vídeo normal. A cor só aparece na tela cheia.

## 4. Dinâmica
- **Frase pequena**: cada palavra aparece 0,04 s antes de ser falada, com fade de ~2 quadros, sem movimento.
- **Palavra grande**: entra em ~0,2 s (6 quadros a 30 fps) com **fade + desfoque de movimento horizontal +
  escala 107%→100% + leve deslize lateral** (o lado alterna a cada bloco). Nos primeiros quadros ela aparece
  cinza, transparente e borrada, depois assenta nítida.
- **Saída**: corte seco. O bloco some quando começa o próximo, ou 0,35 s depois da última palavra.
- Não há variação de animação: é sempre a mesma entrada. A consistência faz parte do formato.

## 5. Tela de cor cheia (destaque de fala)
- Um **corte seco** do vídeo para uma cor sólida chapada, sem degradê, textura ou movimento. Na referência é o vermelho **#DC1A1B**.
- Dura o tempo da frase (≈1 s) e volta ao vídeo com outro corte seco.
- O texto é o mesmo sistema: frase pequena + ênfase, centralizado um pouco acima do meio (47%).
  A ênfase **ganha ponto final** ("que falem.") e de preferência sai em serif itálica.
- Use **1 vez** (no máximo 2) por vídeo, na frase central/gancho. A raridade é o que dá força.
  Na referência ela vem logo no início (3,6 s), como resposta a uma pergunta ("o que é que vão falar? → que falem.").
- Cores prontas em `--cor-tela`: vermelho #DC1A1B, preto #0E0E0E, vinho #5A1418, dourado #B8893A,
  azul #1240C8, branco #ECEAEA. Com a tela branca, o texto precisa de `--cor-texto` escuro.

## 6. Som
- **Preferência aprovada do cliente:** `--clique`, ou seja, clique seco em cada ênfase (4 variações, ~12–14 dB abaixo do pico
  da voz) e clique forte nos cortes para a tela de cor e de volta. Se uma imagem entrar no mesmo instante da
  saída da tela, não duplique o clique.
- Imagem de apoio (pedida pelo cliente): tela cheia 9:16 com corte seco, zoom lento de 100% para 105%, escurecimento
  suave na metade de baixo para a legenda branca ficar legível. Use só uma vez, no trecho em que a fala cita o assunto.

Referência original:
- **Nenhum efeito sonoro nas legendas.** As palavras entram em silêncio.
- Na tela de cor:
  1. a **trilha corta para silêncio**. Só a voz fica (funciona quando a trilha vem separada:
     `marli.py audio --trilha`);
  2. no fim da tela entra uma **subida grave** curta (`assets/sfx/subida_grave.wav`, 70→210 Hz, 0,42 s),
     terminando exatamente no corte de volta;
  3. a trilha volta junto com o vídeo.
- Volume: voz dominante, trilha discreta e grave; o vídeo final fica em torno de −14 LUFS.
- Em vídeo já mixado (voz e trilha juntas), não dá para silenciar só a trilha. Mantenha o áudio original
  e adicione apenas a subida grave.
