# Font Glyph Addition Tool

This tool adds custom SVG glyphs to TrueType/OpenType fonts, creating new font families with additional icons.

## Setup

1. **Install dependencies:**
```bash
pip install fonttools svgpathtools
```

2. **Prepare your files:**
   - Source font file(s) (`.ttf` or `.otf`)
   - SVG file with the icon/logo to add
   - The SVG should contain `<path>` elements

## Usage

### Basic Command

```bash
python font.py INPUT_FONT.ttf INPUT_ICON.svg OUTPUT_FONT.ttf "New Font Family Name"
```

### Parameters

1. **INPUT_FONT.ttf** - Path to the source font file
2. **INPUT_ICON.svg** - Path to the SVG file containing the icon
3. **OUTPUT_FONT.ttf** - Path for the generated font file
4. **"New Font Family Name"** - Name for the new font family (in quotes if it contains spaces)

### Example: Single Font

```bash
python font.py "MesloLGS NF Regular.ttf" vectorized_logo.svg "MesloLGS_NF_Gjensidige_Regular.ttf" "MesloLGS NF Gjensidige"
```

### Example: Complete Font Family (4 variants)

Process all variants (Regular, Bold, Italic, Bold Italic) to create a complete font family:

```bash
# Regular
python font.py "MesloLGS NF Regular.ttf" vectorized_logo.svg "MesloLGS_NF_Gjensidige_Regular.ttf" "MesloLGS NF Gjensidige"

# Bold
python font.py "MesloLGS NF Bold.ttf" vectorized_logo.svg "MesloLGS_NF_Gjensidige_Bold.ttf" "MesloLGS NF Gjensidige"

# Italic
python font.py "MesloLGS NF Italic.ttf" vectorized_logo.svg "MesloLGS_NF_Gjensidige_Italic.ttf" "MesloLGS NF Gjensidige"

# Bold Italic
python font.py "MesloLGS NF Bold Italic.ttf" vectorized_logo.svg "MesloLGS_NF_Gjensidige_BoldItalic.ttf" "MesloLGS NF Gjensidige"
```

**Important:** Use the **same family name** for all variants so they group together as one font family.

### Batch Processing

Process all variants in one command:

```bash
python font.py "SourceFont-Regular.ttf" icon.svg "NewFont-Regular.ttf" "New Font Name" && \
python font.py "SourceFont-Bold.ttf" icon.svg "NewFont-Bold.ttf" "New Font Name" && \
python font.py "SourceFont-Italic.ttf" icon.svg "NewFont-Italic.ttf" "New Font Name" && \
python font.py "SourceFont-BoldItalic.ttf" icon.svg "NewFont-BoldItalic.ttf" "New Font Name"
```

## Installing Fonts

### macOS

```bash
# Copy to user fonts directory
cp NewFont*.ttf ~/Library/Fonts/

# Or open in Font Book
open -a "Font Book" NewFont.ttf
```

### Linux

```bash
# Copy to user fonts directory
cp NewFont*.ttf ~/.local/share/fonts/

# Refresh font cache
fc-cache -f -v
```

### Windows

```powershell
# Copy to Windows Fonts directory (requires admin)
Copy-Item NewFont*.ttf C:\Windows\Fonts\
```

## Glyph Location

The custom glyph is added at Unicode codepoint **U+E00C** (Private Use Area).

To use it:
- Type text in your new font
- Insert the glyph using Character Viewer (macOS: ⌃⌘Space) or Character Map (Windows)
- Search for codepoint E00C

## AI Agent Instructions

When processing fonts with this tool:

1. **Identify source fonts** - Use `list_dir` to find `.ttf` or `.otf` files
2. **Determine variants** - Look for files with naming patterns like:
   - `*Regular*` or no style suffix
   - `*Bold*`
   - `*Italic*`
   - `*BoldItalic*` or `*Bold Italic*`
3. **Create consistent naming** - Use pattern: `{BaseName}_{Style}.ttf`
4. **Use same family name** - All variants must use identical family name parameter
5. **Install fonts** - Copy generated fonts to appropriate system directory
6. **Verify output** - Check that fonts are created successfully before installation

### Example AI Agent Workflow

```python
# 1. List available fonts
fonts = list_dir("/path/to/fonts/")

# 2. Process each variant
variants = {
    "Regular": "SourceFont-Regular.ttf",
    "Bold": "SourceFont-Bold.ttf",
    "Italic": "SourceFont-Italic.ttf",
    "BoldItalic": "SourceFont-BoldItalic.ttf"
}

family_name = "New Font Family"
svg_icon = "logo.svg"

# 3. Generate all variants
for style, source_file in variants.items():
    output_file = f"NewFont_{style}.ttf"
    run_command(f'python font.py "{source_file}" "{svg_icon}" "{output_file}" "{family_name}"')

# 4. Install fonts
run_command("cp NewFont_*.ttf ~/Library/Fonts/")
```

## Customization

The script can be modified to adjust:

- **Codepoint** - Change `codepoint=0xE00C` parameter in `add_svg_glyph()` function
- **Size** - Modify `target_size = units_per_em * 1.2` (line ~47)
- **Vertical alignment** - Adjust `cap_height = units_per_em * 0.7` (line ~54)
- **Horizontal position** - Modify `translate_x` calculation (line ~52)

## Troubleshooting

**Font not appearing after installation:**
- Clear font cache (macOS: `atsutil databases -remove`)
- Restart the application
- Verify font is in `~/Library/Fonts/`

**Icon showing as box/question mark:**
- Check SVG has valid `<path>` elements
- Verify glyph was added: `python -c "from fontTools.ttLib import TTFont; print(TTFont('font.ttf').getGlyphOrder())"`

**Icon wrong size/position:**
- Adjust scaling factors in `font.py` (lines 47-56)
- Ensure SVG viewBox is set correctly

## File Structure

```
add-font/
├── font.py                          # Main script
├── vectorized_logo.svg              # Source icon
├── MesloLGS NF Regular.ttf         # Source fonts
├── MesloLGS NF Bold.ttf
├── MesloLGS NF Italic.ttf
├── MesloLGS NF Bold Italic.ttf
└── MesloLGS_NF_Gjensidige_*.ttf    # Generated fonts
```

## Output

The script outputs:
- ✅ Success message with codepoint
- 📁 Output file location
- Full path to generated font

Example output:
```
✅ Saved new font with glyph at U+E00C
📁 Output location: MesloLGS_NF_Gjensidige_Regular.ttf

Full path: MesloLGS_NF_Gjensidige_Regular.ttf
```
