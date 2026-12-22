# Regras de modelagem da receita

## Eixos e unidades

- Tudo em **milímetros**.
- **Origem (0,0,0)**: centro da projeção do produto no piso. Para peça de parede (lavatório suspenso, quadro elétrico), a origem fica no centro da face encostada na parede, na altura do piso, e o produto cresce para -Y.
- **X** = largura, **Y** = profundidade, **Z** = altura. A frente do produto olha para **-Y**.
- Ângulos em graus.

## Tipos de sólido

| Tipo | Quando usar | Campos |
|---|---|---|
| `caixa` | Gabinete, base, chapa, tampa reta | `centro` [x,y,z], `tamanho` [dx,dy,dz], `rotacaoZ` (opcional) |
| `cilindro` | Motor, tubo curto, pé, botão, flange | `base` [x,y,z], `direcao` [x,y,z], `raio`, `altura` |
| `revolucao` | Tanque, cuba redonda, luminária, puxador torneado | `eixo` {`origem`, `direcao`}, `perfil` [[raio, altura], ...] em volta do eixo, `angulo` (padrão 360) |
| `extrusao` | Perfil recortado: porta com almofada, base com recorte, aleta | `plano` (`XY`, `XZ` ou `YZ`), `perfil` [[u,v], ...], `de`, `ate` (profundidade ao longo da normal do plano), `furos` (lista de perfis) |
| `varredura` | Tubo dobrado, alça, corrimão | `caminho` [[x,y,z], ...], `raio` (perfil circular) |
| `mescla` | Transição de seção: bico, funil, pé cônico quadrado | `plano`, `perfilBase`, `perfilTopo` (mesmo número de pontos), `de`, `ate` |

Todos aceitam `vazio: true` para recortar dos sólidos anteriores (furo, rebaixo, cuba). Use com moderação.

### Planos da extrusão e da mescla

- `XY`: perfil em (x, y), extrudado em Z de `de` até `ate`.
- `XZ`: perfil em (x, z), extrudado em Y de `de` até `ate`.
- `YZ`: perfil em (y, z), extrudado em X de `de` até `ate`.

Perfil fechado, sentido qualquer, sem repetir o primeiro ponto no fim. Para arco, use pontos suficientes (8 a 16 por quarto de volta).

### Perfil da revolução

Pares [raio, altura] medidos a partir de `eixo.origem`, ao longo de `eixo.direcao`. Comece e termine no eixo (raio 0) para um sólido fechado, por exemplo um tanque:
`[[0,0],[180,0],[190,20],[190,480],[150,560],[60,600],[0,600]]`.

## Quantas peças

- Comece pelos volumes que definem a silhueta: eles têm de estar certos em tamanho e posição.
- Depois os detalhes que o olho reconhece na vista 3D: flange, conexão com anel colorido, manômetro, alça, pés.
- Não modele parafuso a parafuso, rosca, texto ou etiqueta. Uma etiqueta pode virar uma caixa fina de outra cor.
- Alvo: 5 a 15 sólidos para mobiliário e louça; 15 a 40 para equipamento.

## Materiais

Cada material tem `nome` genérico (`Inox escovado`, `Plástico bege`, `Ferro fundido preto`), `cor` em hex e, se fizer diferença, `brilho` (0 a 1) e `transparencia` (0 a 1). Use as cores da foto.

## Parâmetros

- Sempre `Largura`, `Profundidade` e `Altura` (tipo `comprimento`) com os valores totais do produto.
- Equipamento com conexão: um parâmetro de diâmetro por conexão (`Diametro entrada`, `Diametro saida`).
- `instancia: false` por padrão (parâmetro de tipo).

## Conectores (ligação ao sistema)

Todo ponto onde o produto se liga a uma rede entra em `conectores`. É isso que faz a família, no Revit, se ligar ao tubo ou ao circuito e entrar no sistema certo; o sólido do bocal sozinho é só desenho.

- `tubo`:
  - `sistema`: `agua_fria`, `agua_quente`, `esgoto`, `ventilacao`, `pluvial`, `gas`, `incendio`, `outro`. Vira a classificação do sistema no Revit (Água fria doméstica, Sanitário, ...).
  - `fluxo`: `entrada` (a água chega no produto), `saida` (sai dele) ou `bidirecional` (conexões e acessórios).
  - `posicao`: centro da face da boca, onde o tubo encosta. `direcao`: para fora do produto, ao longo do eixo do tubo.
  - `diametro` (mm) e `parametroDiametro`: o nome do parâmetro de comprimento que controla esse diâmetro (ele tem de existir em `parametros`). Assim, mudar o parâmetro muda o conector junto.
  - `ligacao` (opcional): `rosca`, `solda`, `junta_elastica`, `flange`.
- `eletrico`: `sistema` (`potencia`, `iluminacao`, `dados`), `posicao`, `direcao`, `tensao` (V), `potencia` (W) quando souber, `polos` (1, 2 ou 3).

Regras:
- Equipamento com água (bomba, pressurizador, aquecedor, caixa d'água, louça): no mínimo um conector de **entrada** e um de **saída** (ou de esgoto, na louça), cada um com o seu parâmetro de diâmetro (`Diametro entrada`, `Diametro saida`).
- Equipamento com motor ou resistência: também um conector `eletrico`.
- O conector fica na face externa do bocal (ou do anel colorido, se houver), nunca no meio do sólido.

## Conexões e acessórios de tubulação

São famílias que entram no meio do tubo: o Revit as encaixa na tubulação pelos conectores.

- `categoria: "conexao_tubo"` com `tipoPeca`: `joelho`, `te`, `cruzeta`, `luva`, `reducao`, `tampao`, `uniao`, `transicao`. Todos os conectores com `fluxo: "bidirecional"` e o mesmo `sistema` (ou `outro`, para servir a qualquer rede).
- `categoria: "acessorio_tubo"` para registro, válvula, filtro, hidrômetro, caixa de hidrômetro com tubos: conectores nas pontas, alinhados ao eixo do tubo.
- Joelho de 90°: dois conectores com direções perpendiculares, as bocas à mesma distância do centro. Tê: três conectores, dois alinhados e um perpendicular. Redução: dois diâmetros, dois parâmetros.
- O corpo segue o diâmetro: modele o tubo da peça com raio = diâmetro/2 + espessura de parede, e a bolsa ou rosca um pouco maior.

## Categoria e gabarito

| `categoria` | Gabarito do Revit |
|---|---|
| `mobiliario` | Mobiliário |
| `louca` | Peças hidrossanitárias |
| `equipamento_mecanico` | Equipamento mecânico |
| `equipamento_eletrico` | Equipamento elétrico |
| `luminaria` | Luminária |
| `porta` | Porta (hospedeira: parede) |
| `janela` | Janela (hospedeira: parede) |
| `estrutura` | Pilar ou viga estrutural |
| `conexao_tubo` | Conexão de tubo (precisa de `tipoPeca`) |
| `acessorio_tubo` | Acessório de tubulação |
| `generico` | Modelo genérico |

## Dados de identidade

O bloco `identidade` preenche os "Dados de identidade" do tipo no Revit. Preencha sempre o que souber:

- `modelo` e `fabricante`: como no catálogo (`PL-20`, `Lorenzetti`).
- `url`: a página do produto que serviu de referência.
- `descricao`: uma linha do que é o produto. `comentarios`: o que ajuda quem especifica (tensão, vazão, peso, VESA).
- `custo`: o preço de referência em reais, se a página mostrar.
- `marcaTipo` e `codigoMontagem`: deixe em branco; o montador gera a marca (sigla da categoria + modelo, ex. `EQM-PL20`) e o código Uniformat pela categoria. Só preencha se a pessoa pedir um código específico.

O montador também cria o parâmetro **Modelado por** (créditos do GRIFO AI), preso a uma fórmula: no projeto ele não se edita. Não ponha esse texto na receita.
