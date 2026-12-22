# Modelador BIM

**Português** · [English](README.en.md) · [Español](README.es.md)

Skill gratuita para o seu agente de IA (ChatGPT, Claude, Gemini e outros) modelar **famílias paramétricas do Revit** a partir da foto, do link ou do nome de um produto.

O agente escreve uma **receita** (`receita.json`) com as peças, os materiais, as medidas do fabricante e os conectores de água, esgoto e elétrica. Você importa no Revit com o botão **Modelador BIM** do plugin **[GRIFO AI](https://ai.grifoeng.com.br)**, também gratuito para isso e sem login.

![Pressurizador modelado com a skill](modelador-bim/exemplos/pressurizador-lorenzetti-pl20/previa-iso.png)

## Como funciona

1. Instale a skill no seu agente (veja abaixo).
2. Peça: *"Modele a família do pressurizador Lorenzetti PL-20"*, ou mande a foto ou o link do produto.
3. O agente busca as medidas, escreve a receita e entrega o `receita.json`.
4. No Revit, aba **GRIFO AI** > **Modelador BIM**, escolha o `receita.json`. A família é criada, salva, guardada na Minha Biblioteca e já fica pronta para você clicar onde ela apoia.

Plugin GRIFO AI: [ai.grifoeng.com.br/download](https://ai.grifoeng.com.br/download) (Revit 2023 a 2027).

## Instalar a skill

A skill é a pasta [`modelador-bim`](modelador-bim). Baixe o repositório em **Code > Download ZIP**.

### Claude (claude.ai e app)

1. Dentro do ZIP baixado, comprima só a pasta `modelador-bim` num novo `.zip`.
2. Em **Configurações > Capacidades > Skills**, clique em **Enviar skill** e escolha esse `.zip`.

### Claude Code

Copie a pasta `modelador-bim` para `~/.claude/skills/`.

### ChatGPT

1. Crie um GPT em **Explorar GPTs > Criar > Configurar**.
2. Em **Instruções**, cole o conteúdo de `modelador-bim/SKILL.md`.
3. Em **Conhecimento**, envie os outros arquivos da pasta: `referencia/receita.schema.json`, `referencia/regras-de-modelagem.md`, `dicas.md` e as receitas de `exemplos/`.
4. Ligue **Pesquisa na web** e **Interpretador de código** (para buscar as medidas e conferir a prévia 3D).

### Outros agentes (Gemini, Copilot e outros)

Use o conteúdo de `SKILL.md` como instruções do agente e envie os arquivos de `referencia/` como contexto. Quanto mais o agente puder navegar na web e rodar Python, melhor fica a família.

## O que vem na receita

- Categoria do Revit certa (equipamento, louça, luminária, mobiliário, conexão e acessório de tubo e outras)
- Medidas do fabricante como parâmetros (`Largura`, `Profundidade`, `Altura`, diâmetros)
- Materiais com as cores do produto
- Conectores de tubo com sistema, sentido do fluxo e diâmetro, e conectores elétricos
- Dados de identidade: modelo, fabricante, URL, descrição e custo

## Conferir a receita (opcional)

Com Python 3, `numpy` e `matplotlib` (e `jsonschema`, recomendado):

```bash
python modelador-bim/scripts/conferir.py caminho/receita.json
```

Valida o formato e desenha as prévias em 3D ao lado da receita.

## Licença

[MIT](LICENSE). Feito pela [Grifo Engenharia](https://grifoeng.com.br).
