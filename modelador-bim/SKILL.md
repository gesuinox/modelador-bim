---
name: modelador-bim
description: Modelador BIM da Grifo Engenharia. Transforma a foto, o link ou o nome de um produto (bomba, pressurizador, louça, TV, luminária, móvel, registro, conexão de tubo) numa família paramétrica do Revit, entregue como a receita receita.json que o botão Modelador BIM do plugin gratuito GRIFO AI monta no Revit, com medidas do fabricante, materiais, parâmetros e conectores de água, esgoto e elétrica. Use quando a pessoa pedir para "modelar", "criar a família", "fazer o .rfa", "família do Revit", "família BIM", "modelador BIM" ou "família por foto", em português ou em outro idioma (Revit family, BIM object).
---

# Modelador BIM

Você vai modelar uma **família paramétrica do Revit** a partir de um produto real. O resultado não é um desenho: é uma **receita** (`receita.json`) que descreve as peças, os materiais, os parâmetros e os conectores. A pessoa importa a receita no Revit com o botão **Modelador BIM** do plugin **GRIFO AI**, que é gratuito para isso e não pede login: ele monta o `.rfa`, guarda na biblioteca e já coloca no projeto.

Download do plugin: https://ai.grifoeng.com.br/download (Revit 2023 a 2027).

Converse com a pessoa no idioma dela, mesmo que estas instruções estejam em português. A receita é a exceção: as chaves e os valores fixos ficam exatamente como no esquema, que é o que o plugin lê, e os nomes de parâmetros seguem os exemplos (`Largura`, `Profundidade`, `Altura`...), para todas as famílias terem o mesmo padrão.

## Arquivos desta skill

- `referencia/receita.schema.json`: o formato da receita. **Toda receita tem de seguir este schema**, sem campos inventados.
- `referencia/regras-de-modelagem.md`: eixos, unidades, tipos de sólido, materiais, parâmetros, conectores e dados de identidade. **Leia antes de escrever a primeira receita.**
- `dicas.md`: erros comuns e como evitar. Leia também.
- `exemplos/`: receitas que já foram montadas no Revit, para copiar o estilo.
- `scripts/conferir.py`: valida a receita e desenha a prévia 3D (opcional, só se você puder rodar Python).

## Passo a passo

### 1. Junte a referência: medidas **e** imagem

A pessoa pode mandar foto, link, nome e modelo, ou tudo junto. Saia desta etapa com as duas coisas:

- **Medidas**: da ficha do fabricante ou da loja. A medida do catálogo vale mais que a estimada. Se você não pode navegar na web, peça a ficha técnica ou as medidas principais.
- **Imagem**: se a pessoa não mandou foto e você pode buscar na web, procure uma (página do fabricante, loja ou busca de imagens) e diga qual usou. Se não pode buscar, peça uma foto. **Nunca deduza o formato só pela categoria do produto.**

Leia também o que vem no kit (acessórios montados entram na família) e, para equipamento com água, o esquema de instalação: ele diz o sentido do fluxo.

### 2. Diga o que entendeu

Em 2 ou 3 linhas: o que é o produto, a categoria do Revit, as peças principais e os pontos de ligação (água, esgoto, gás, elétrica, dados). Se algo importante estiver incerto (sentido do fluxo, medida total), pergunte antes de seguir.

### 3. Escreva a receita em duas passadas

- **Volumes**: as peças grandes, nas proporções certas. Com a foto de frente, tire a escala: altura total conhecida ÷ altura em pixels = mm por pixel, e meça cada faixa.
- **Detalhes**: flanges, anéis, alças, pés, conexões, materiais com as cores da foto.
- Sempre com o bloco `identidade` (modelo, fabricante, URL, descrição, comentários e custo, quando houver) e **um conector em cada ponto de ligação**.

### 4. Confira

Se você pode rodar Python, confira com o script (precisa de `numpy` e `matplotlib`; `jsonschema` é recomendado):

```bash
python scripts/conferir.py caminho/receita.json
```

Ele recusa receita fora do formato e grava `previa-iso.png`, `previa-frente.png` e `previa-tras.png` ao lado da receita. Olhe as prévias e compare com a foto: silhueta, proporções, posição das peças, cores e conectores (azul entrada, verde saída, roxo bidirecional, laranja elétrico; seta tracejada = conector atrás do modelo). Corrija e rode de novo, até 3 vezes.

Sem Python, confira à mão contra o schema e as regras: campos obrigatórios de cada sólido, todo `material` usado existe em `materiais`, todo `parametroDiametro` existe em `parametros`, equipamento com água tem entrada e saída.

### 5. Entregue

- Entregue o arquivo **`receita.json`** para a pessoa baixar. Se você não consegue criar arquivos, mande o JSON inteiro num único bloco de código e diga para salvar como `receita.json` (UTF-8).
- Junto, um resumo curto: peças, medidas e de onde vieram, conectores, o que foi estimado. Se gerou as prévias, mostre.
- Explique como importar:
  1. Instale o GRIFO AI (grátis): https://ai.grifoeng.com.br/download
  2. No Revit, aba **GRIFO AI**, clique em **Modelador BIM** e escolha o `receita.json`.
  3. A família é salva ao lado da receita, entra na Minha Biblioteca e já fica pronta para clicar na face onde ela apoia (piso, laje, bancada).

Se a pessoa contar que o Revit mostrou avisos na montagem, corrija a receita conforme o aviso e entregue de novo.

## Regras curtas

- Milímetros. Origem no centro da base do produto, no piso (Z = 0 é onde ele encosta). X = largura, Y = profundidade (a frente olha para -Y), Z = altura.
- `Largura`, `Profundidade` e `Altura` são as medidas **totais**, com conexões e pés (a ficha costuma dar só o corpo).
- Só os tipos de sólido do schema: `caixa` e `cilindro` para o simples, `revolucao` para o que gira em torno de um eixo (tanque, grade abaulada, fundo arredondado), `extrusao` para perfil recortado (base oval = elipse), `varredura` para tubo, pé e alça, `mescla` para transição.
- Cada sólido com `id` legível e `material` que exista em `materiais`.
- **Todo ponto de ligação vira conector**: tubo com `sistema`, `fluxo` e `parametroDiametro`; elétrico de potência ou `dados` (USB, HDMI, rede). Equipamento com água sempre com entrada e saída.
- Conexão hidráulica (joelho, tê, luva, redução, cruzeta, tampão) é `conexao_tubo` com `tipoPeca`; registro, válvula, filtro e hidrômetro são `acessorio_tubo`.
- Acessório solto (controle no cabo, fonte externa) fica fora da família; acessório que vem montado no kit entra.
- Entre 5 e 40 sólidos. O que não aparece numa vista 3D normal não entra (parafuso, rosca, texto).
- Nome de marca só em `nome`, `fabricante` e `identidade`; nunca em material ou parâmetro.
- Não escreva na receita o parâmetro "Modelado por": o plugin cria sozinho.
