# Dicas: erros comuns e como evitar

Aprendidas modelando produtos reais e montando as famílias no Revit.

## Referência e medidas

- **Sem foto, procure uma antes de modelar.** Deduzir o formato pela categoria ("microfone de mesa tem garfo") gera uma família errada.
- A medida do fabricante costuma ser **só do corpo**. Conexões, pés e base somam: `Largura`, `Profundidade` e `Altura` são o total.
- TV e monitor: a medida da loja costuma ser do painel sem base. Some a altura dos pés para a `Altura` total.
- Sem catálogo, tire as proporções da foto de frente pela escala (altura conhecida ÷ altura em pixels) e diga na `descricao` que as medidas foram estimadas.
- Lojas grandes às vezes bloqueiam leitura automática e marketplaces pedem login. Vá à página do fabricante ou ao suporte dele.
- Leia a lista "este produto é composto por": o que vem montado no kit (filtro Y, fluxostato) entra na família. O que fica solto no cabo (controle, fonte) fica fora.

## Água e conectores

- Confira o **sentido do fluxo** pela seta gravada no produto e pelo esquema de instalação do manual antes de definir entrada e saída. É fácil inverter.
- Equipamento com água sempre com conector de **entrada** e de **saída**, cada um com o seu parâmetro de diâmetro (`Diametro entrada`, `Diametro saida`).
- Conexão com anel colorido: cilindro do bocal + cilindro de 2 mm de outra cor na ponta, e o conector na face externa do anel, apontando para fora.
- Aparelho sem água leva só conectores elétricos (potência e, se tiver, dados). Tensão e potência só quando a ficha informar. Aparelho só USB leva conector `dados`.

## Formas

- Equipamento horizontal: eixo principal em X e cilindros encadeados por `base` + `altura`. Anote onde cada peça termina para a próxima começar ali, sem folga nem sobreposição.
- Bomba em linha: carcaça cilíndrica com o eixo em Y (frente redonda olhando para -Y) e o tubo passando em X pelo centro.
- Tanque de pressão: `revolucao` com fundo e topo abaulados, perfil começando e terminando no eixo; 10 a 12 pontos bastam.
- Corpo com fundo arredondado e grade abaulada (microfone, luminária): `revolucao`.
- Painel fino (TV): caixa da moldura + caixa de 1 mm da tela na frente (cor mais escura e brilhante) + corpo traseiro menor. Pés em V: duas `varredura` por pé.
- Filtro Y: corpo cilíndrico no eixo do tubo + ramal inclinado ~40° para baixo e para a frente, com tampa sextavada na ponta.

## No Revit

- A geometria começa em Z = 0, a base do produto no piso. O plugin deixa a família baseada no plano de trabalho e sempre vertical, e já entra no "Colocar na face": a pessoa clica no piso, na laje ou na bancada.
- Marca de tipo e código de montagem saem automáticos. Deixe `marcaTipo` e `codigoMontagem` em branco, a não ser que a pessoa peça um código.
