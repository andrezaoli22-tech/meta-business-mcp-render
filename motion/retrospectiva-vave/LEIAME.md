# Retrospectiva 2026 — IVAV · Igreja Volte a Ver (motion)

Horizontal 16:9, 4K (3840×2160) e 1080p, 30 fps, **1:17** de duração, com efeitos sonoros leves.
Fundo preto, branco como cor principal, vermelho só em detalhes. Fonte Montserrat (`fontes/`).
Todos os vídeos dos ministérios entram em 4K e sem som (`midias/Mxx_4k.mp4`, gerados a partir dos originais).

## Cenas — cada uma dura o tempo do seu vídeo e tem uma entrada diferente
| Parte | Mídia (duração) | Minutagem | Entrada do vídeo |
|---|---|---|---|
| Abertura: contador 2022→2026, 2026 expande, tela branca | — | 0:00–0:08 | — |
| Visitantes | M01 (4,6 s) | 0:08–0:13 | linha vermelha abre na vertical |
| Batismos (vídeo horizontal, texto por cima) | M02 (5,5 s) | 0:13–0:18 | tela cheia crescendo do centro |
| Apresentação de bebês | M03 (4,8 s) | 0:18–0:23 | sobe de baixo, no centro |
| Firsts | M04 (5,7 s) | 0:23–0:29 | corte diagonal + título vazado |
| Flechas | M06 (6,7 s) | 0:29–0:36 | varre da esquerda + letras caindo |
| Cultos sobrenaturais | M08 (6,2 s) + M09 (6,7 s) | 0:36–0:43 | um desce, outro sobe |
| Emaús (sem número) | M10 (6,1 s) | 0:43–0:49 | círculo com anel vermelho |
| Retrospectiva (frase + vídeo longo + anos fixos) | M12 (8,7 s) | 0:49–1:00 | cresce do centro |
| Agradecimentos | — | 1:00–1:08 | — |
| 2027 + mensagem final + assinatura | — | 1:08–1:17 | — |

M03: o trecho que veio deitado na gravação (Apresentação do Ravi) foi desvirado e enquadrado.

## Como trocar o conteúdo
Bloco `CONFIG` no começo do script de `index.html`: textos, números do odômetro (`num`, ainda `00000`),
anos e vídeos (`midias.Mxx`: `src` e `dur`; a cena se ajusta sozinha à duração).

## Renderizar
`node render.cjs --saida retrospectiva_4k.mp4` (4K com sons; `--escala 1` = 1080p; `--audio nao` sem som).
Sons (`sons.py`): só tique macio no contador de anos, nota suave no 2026, sopro leve na abertura de cada vídeo.
Mixados bem baixos (pico −18 dBFS).
