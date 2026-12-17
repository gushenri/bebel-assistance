# Bebel · Universo imersivo

Redesign de 15/12/2026, com skills design, figma-use, figma-create-new-file e figma-generate-design. Equipe Zela selecionada pelo usuário.

[Arquivo editável no Figma](https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4)

- [Abertura desktop — 1440 × 900](https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4?node-id=2-149)
- [Abertura móvel — 390 × 844](https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4?node-id=2-150)
- [Painel desktop — 1440 × 1000](https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4?node-id=2-151)

Telas com hierarquia, textos, imagens discretas e instâncias de componentes editáveis. Não são capturas achatadas da interface. Fontes auditadas: Space Grotesk, Manrope e IBM Plex Mono. Componentes Button e Navigation Pill da Simple Design System importados por chaves verificadas e adaptados à marca. Sem Code Connect configurado.

Direção adotada: universo contínuo em tela única, Bebel central, esculturas nas bordas e tipografia central ampla. Paleta da marca, abertura sem divisão em seções. No site, os objetos têm parallax e flutuação, e o campo Three.js cobre toda a tela. Figma documenta a composição estática; simulação de partículas e movimentos são implementação web.

## Curadoria dos materiais

| Original em img_marca | Derivado em src/assets | Aplicação |
| --- | --- | --- |
| Shape 4.svg | chrome.webp | Escultura cromada à esquerda |
| cyan_pink-View 3.svg | pearl.webp | Objeto holográfico e cartão do painel |
| Object.png | orbit.webp | Órbita na borda inferior direita |
| 3-11.svg | heart.webp | Coração e lembrete no painel |
| holo-38.svg | silk.webp | Preferências |
| BebelMascOficial.png | bebel.webp | Estado presença |
| Bebel-happy.png | bebel-happy.webp | Estado afeto |
| bebel-sleeping.png | bebel-sleeping.webp | Estado descanso |

SVGs decorativos inspecionados contêm raster embutido: não são modelos GLB/glTF ou vetores de volume. A imagem interna foi extraída e reduzida com cwebp, preservando transparência e originais. Procedência e tamanhos em src/assets/manifest.json. As cópias PNG Shape 3, Shape 12 e Shape 15 têm faixas/marcas incorporadas; ficaram fora da composição. Não se modificaram nem apagaram os arquivos fornecidos. Arquivos sem relação com identidade visual não foram usados.

A mascote oficial passou de ~2,23 MB para ~198 kB. Derivados decorativos: ~29–127 kB. Logo vetorial existente preservado. Fontes oficiais hospedadas localmente com fontes de download e licenças OFL em src/assets/fonts.

## Verificação

- Build com TypeScript estrito passou; git diff --check sem erros.
- Três composições Figma renderizadas e inspecionadas; famílias de fontes confirmadas por leitura das camadas.
- Navegador: abertura desktop, layouts 390 × 844 e 320 × 568, painel responsivo, sem overflow horizontal.
- Em 320 × 568, altura da página igual à viewport e espaço de ~15 px entre CTA e controles após correção.
- Estados presença/afeto/descanso, pausa, navegação, preferências e conclusão de tarefa fictícia exercitados.
- Conversa demonstrativa recebeu texto contendo marcação HTML como texto literal. Sem chamada de API e sem armazenamento persistente; DOM limitado a 21 mensagens.
- Console sem erros na revisão. FPS em hardware móvel, perda de contexto WebGL e preferência do sistema por movimento reduzido não foram emulados nesta revisão. Pausa manual foi testada.

Sem publicação, novas integrações ou dados reais no painel. Próxima etapa: revisão visual do usuário; depois medir desempenho e planejar a conexão do painel ao contrato da API em incremento próprio.

## Evolução local após o redesign

Em 15/12/2026, a pedido do usuário, o site recebeu mascote na conversa, mais gráficos e partículas. O arquivo Figma não foi modificado: aquelas telas representam a versão anterior. Estado atual e testes descritos no README de frontend.

## Revisão implementada em 15/12/2026

Nova composição diretamente em código com web-design-guidelines e text-to-lottie. O Figma anterior documenta a versão anterior; não foi atualizado nem usado nesta rodada. A implementação atual, overlays e verificações estão no [README do frontend](../README.md) e na [revisão de diretrizes](WEB_GUIDELINES.md).
