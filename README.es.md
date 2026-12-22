# Modelador BIM

[Português](README.md) · [English](README.en.md) · **Español**

Skill gratuita para que tu agente de IA (ChatGPT, Claude, Gemini y otros) modele **familias paramétricas de Revit** a partir de la foto, el enlace o el nombre de un producto.

El agente escribe una **receta** (`receita.json`) con las piezas, los materiales, las medidas del fabricante y los conectores de agua, desagüe y electricidad. La importas en Revit con el botón **Modelador BIM** de la extensión **[GRIFO AI](https://ai.grifoeng.com.br/es)**, también gratuita para esto y sin iniciar sesión.

![Presurizador modelado con la skill](modelador-bim/exemplos/pressurizador-lorenzetti-pl20/previa-iso.png)

## Cómo funciona

1. Instala la skill en tu agente (ver abajo).
2. Pide: *"Modela la familia del presurizador Lorenzetti PL-20"*, o envía la foto o el enlace del producto.
3. El agente busca las medidas, escribe la receta y te entrega el archivo `receita.json`.
4. En Revit, pestaña **GRIFO AI** > **Modelador BIM**, elige el `receita.json`. La familia se crea, se guarda, queda en tu biblioteca (Minha Biblioteca) y lista para que hagas clic donde va.

Extensión GRIFO AI: [ai.grifoeng.com.br/es-download](https://ai.grifoeng.com.br/es-download) (Revit 2023 a 2027).

Las instrucciones de la skill están en portugués, pero el agente te habla en tu idioma. La receta mantiene los nombres de campos y parámetros de los ejemplos (`Largura` = ancho, `Profundidade` = profundidad, `Altura` = alto), así todas las familias siguen el mismo estándar.

## Instalar la skill

La skill es la carpeta [`modelador-bim`](modelador-bim). Descarga el repositorio en **Code > Download ZIP**.

### Claude (claude.ai y la app)

1. Dentro del ZIP descargado, comprime solo la carpeta `modelador-bim` en un nuevo `.zip`.
2. En **Configuración > Capacidades > Skills**, haz clic en **Subir skill** y elige ese `.zip`.

### Claude Code

Copia la carpeta `modelador-bim` en `~/.claude/skills/`.

### ChatGPT

1. Crea un GPT en **Explorar GPTs > Crear > Configurar**.
2. En **Instrucciones**, pega el contenido de `modelador-bim/SKILL.md`.
3. En **Conocimiento**, sube los otros archivos de la carpeta: `referencia/receita.schema.json`, `referencia/regras-de-modelagem.md`, `dicas.md` y las recetas de `exemplos/`.
4. Activa **Búsqueda en la web** e **Intérprete de código** (para buscar las medidas y revisar la vista previa 3D).

### Otros agentes (Gemini, Copilot y otros)

Usa el contenido de `SKILL.md` como instrucciones del agente y sube los archivos de `referencia/` como contexto. Cuanto más pueda el agente navegar por la web y ejecutar Python, mejor queda la familia.

## Qué trae la receta

- La categoría correcta de Revit (equipo mecánico, aparato sanitario, luminaria, mobiliario, accesorio y conexión de tubería, y otras)
- Las medidas del fabricante como parámetros (`Largura`, `Profundidade`, `Altura`, diámetros)
- Materiales con los colores del producto
- Conectores de tubería con sistema, sentido del flujo y diámetro, y conectores eléctricos
- Datos de identidad: modelo, fabricante, URL, descripción y costo

## Revisar la receta (opcional)

Con Python 3, `numpy` y `matplotlib` (y `jsonschema`, recomendado):

```bash
python modelador-bim/scripts/conferir.py ruta/receita.json
```

Valida el formato y dibuja las vistas previas en 3D junto a la receta.

## Licencia

[MIT](LICENSE). Hecho por [Grifo Engenharia](https://grifoeng.com.br).
