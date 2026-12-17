# Overlays vetoriais Bebel

Arquivos autorais transparentes, 512×512, 30 fps. Cores rosa/ciano da interface; sem imagens, fontes, expressões ou links externos.

- scene-1/lottie.json: portal, frames 0–180 (6 s), loop.
- scene-2/lottie.json: aura, frames 0–240 (8 s); sleeping 0–60, curious 60–120, thinking 120–180, happy 180–240. Os três primeiros repetem; happy toca uma vez.
- controls.json em cada cena: controles de cores para autoria.

Gerar novamente, a partir da raiz: `python3 frontend/scripts/generate-lottie.py frontend/public/projects/bebel`. O script recusa sobrescrever cena de nome diferente.

Validação em 15/12/2026: player oficial diffusionstudio/lottie (Skia/Skottie), servidor temporário local, cenas renderizadas nos frames 0/90/179 e 0/90/120/200/239. Contornos, poeira e reação visíveis sem recorte. Integração web usa lottie-web light/SVG; não incorpora o player de autoria. Não há animação articulada da imagem da Bebel: são overlays vetoriais ao redor das poses oficiais.

## scene-3 — Troca de modo

Overlay transparente, 512×512, 30 fps, 60 frames (op exclusivo). Dois contornos rosa/ciano expandem e desaparecem; disparo único ao trocar modo, sem loop. Frames 0 e 59 transparentes por intenção; frame 30 mantém contornos legíveis sem recorte. Validado em Skia/Skottie no player oficial em 16/12/2026. Nenhum asset externo.
