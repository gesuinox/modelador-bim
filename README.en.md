# BIM Modeler (Modelador BIM)

[Português](README.md) · **English** · [Español](README.es.md)

A free skill for your AI agent (ChatGPT, Claude, Gemini and others) to model **parametric Revit families** from a product's photo, link or name.

The agent writes a **recipe** (`receita.json`) with the parts, the materials, the manufacturer's dimensions and the water, drainage and electrical connectors. You import it into Revit with the **Modelador BIM** button of the **[GRIFO AI](https://ai.grifoeng.com.br/en)** add-in, which is also free for this and needs no login.

![Booster pump modeled with the skill](modelador-bim/exemplos/pressurizador-lorenzetti-pl20/previa-iso.png)

## How it works

1. Install the skill in your agent (see below).
2. Ask: *"Model the family for the Lorenzetti PL-20 booster pump"*, or send the product's photo or link.
3. The agent looks up the dimensions, writes the recipe and hands you the `receita.json` file.
4. In Revit, go to the **GRIFO AI** tab > **Modelador BIM** and pick the `receita.json`. The family is created, saved, stored in your library (Minha Biblioteca) and ready for you to click where it goes.

GRIFO AI add-in: [ai.grifoeng.com.br/en-download](https://ai.grifoeng.com.br/en-download) (Revit 2023 to 2027).

The skill's instructions are written in Portuguese, but the agent talks to you in your own language. The recipe keeps the field and parameter names shown in the examples (`Largura` = width, `Profundidade` = depth, `Altura` = height), so every family follows the same standard.

## Install the skill

The skill is the [`modelador-bim`](modelador-bim) folder. Download the repository with **Code > Download ZIP**.

### Claude (claude.ai and the app)

1. Inside the downloaded ZIP, compress only the `modelador-bim` folder into a new `.zip`.
2. In **Settings > Capabilities > Skills**, click **Upload skill** and choose that `.zip`.

### Claude Code

Copy the `modelador-bim` folder to `~/.claude/skills/`.

### ChatGPT

1. Create a GPT in **Explore GPTs > Create > Configure**.
2. In **Instructions**, paste the content of `modelador-bim/SKILL.md`.
3. In **Knowledge**, upload the other files in the folder: `referencia/receita.schema.json`, `referencia/regras-de-modelagem.md`, `dicas.md` and the recipes in `exemplos/`.
4. Turn on **Web search** and **Code interpreter** (to look up the dimensions and check the 3D preview).

### Other agents (Gemini, Copilot and others)

Use the content of `SKILL.md` as the agent's instructions and upload the files in `referencia/` as context. The more the agent can browse the web and run Python, the better the family.

## What the recipe includes

- The right Revit category (mechanical equipment, plumbing fixture, lighting fixture, furniture, pipe fitting and accessory, and others)
- The manufacturer's dimensions as parameters (`Largura`, `Profundidade`, `Altura`, diameters)
- Materials with the product's colors
- Pipe connectors with system, flow direction and diameter, and electrical connectors
- Identity data: model, manufacturer, URL, description and cost

## Check the recipe (optional)

With Python 3, `numpy` and `matplotlib` (and `jsonschema`, recommended):

```bash
python modelador-bim/scripts/conferir.py path/receita.json
```

It validates the format and draws the 3D previews next to the recipe.

## License

[MIT](LICENSE). Made by [Grifo Engenharia](https://grifoeng.com.br).
