import sys
import xml.etree.ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from svgpathtools import parse_path

def add_svg_glyph(font_path, svg_path, output_path, codepoint=None, new_font_name=None):
    # Load font
    font = TTFont(font_path)
    
    # Auto-find empty codepoint if not specified
    if codepoint is None:
        # Search Private Use Area (E000-F8FF) for first empty slot
        codepoint = None
        for code in range(0xE000, 0xF8FF):
            found = False
            for table in font["cmap"].tables:
                if hasattr(table, 'cmap') and code in table.cmap:
                    found = True
                    break
            if not found:
                codepoint = code
                break
        
        if codepoint is None:
            raise ValueError("No empty slots found in Private Use Area (E000-F8FF)")
        
        print(f"🔍 Auto-selected empty slot: U+{codepoint:04X}")
    
    # Update font name if provided
    if new_font_name:
        name_table = font["name"]
        ps_name = new_font_name.replace(" ", "")
        # Update all name records with the new family name
        for record in name_table.names:
            if record.nameID == 1:  # Font Family name
                record.string = new_font_name
            elif record.nameID == 2:  # Font Subfamily name
                record.string = "Regular"
            elif record.nameID == 3:  # Unique identifier
                record.string = f"{ps_name}-Regular"
            elif record.nameID == 4:  # Full font name
                record.string = new_font_name
            elif record.nameID == 6:  # PostScript name
                record.string = ps_name
            elif record.nameID == 16:  # Typographic Family name
                record.string = new_font_name
            elif record.nameID == 17:  # Typographic Subfamily name
                record.string = "Regular"
            elif record.nameID == 18:  # Compatible Full name
                record.string = new_font_name

    # Parse SVG path
    tree = ET.parse(svg_path)
    root = tree.getroot()
    path_elements = root.findall(".//{http://www.w3.org/2000/svg}path")
    if not path_elements:
        raise ValueError("No <path> found in SVG")
    
    # Parse all paths and compute combined bounds
    all_paths = [parse_path(elem.attrib["d"]) for elem in path_elements]
    
    # Compute bounds across all paths
    xs = []
    ys = []
    for svg_path_obj in all_paths:
        for seg in svg_path_obj:
            xs.extend([seg.start.real, seg.end.real])
            ys.extend([seg.start.imag, seg.end.imag])
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    width = max_x - min_x
    height = max_y - min_y

    units_per_em = font["head"].unitsPerEm
    # Scale to match the capital height for better alignment with text
    # Most fonts have cap height around 70% of em, so we scale to that
    target_size = units_per_em * 1.2  # Make it slightly larger than cap height
    scale = target_size / max(width, height)
    
    # Calculate center of the SVG content
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    
    # Position the glyph to align with the baseline and capital height
    # Center horizontally in the em square
    translate_x = units_per_em / 2 - center_x * scale
    # Position vertically: baseline is at y=0, so center around cap height / 2
    # Typical cap height is around 1400-1500 units in a 2048 em square
    cap_height = units_per_em * 0.7  # Approximate cap height
    translate_y = cap_height / 2 + center_y * scale

    # Draw glyph with all paths
    pen = TTGlyphPen(None)
    tpen = TransformPen(pen, (scale, 0, 0, -scale, translate_x, translate_y))
    
    # Draw all paths
    for svg_path_obj in all_paths:
        # Start the path
        first_point = (svg_path_obj[0].start.real, svg_path_obj[0].start.imag)
        tpen.moveTo(first_point)
        
        for seg in svg_path_obj:
            end = (seg.end.real, seg.end.imag)
            if seg.__class__.__name__ == "Line":
                tpen.lineTo(end)
            elif seg.__class__.__name__ == "CubicBezier":
                ctrl1 = (seg.control1.real, seg.control1.imag)
                ctrl2 = (seg.control2.real, seg.control2.imag)
                tpen.curveTo(ctrl1, ctrl2, end)
            else:
                tpen.lineTo(end)
        
        # Close the path
        tpen.closePath()
    
    glyph = pen.glyph()

    # Add glyph
    glyph_name = f"gjensidige_{hex(codepoint)}"
    font["glyf"].glyphs[glyph_name] = glyph
    font["glyf"].glyphOrder.append(glyph_name)

    # Metrics - set proper advance width and left side bearing
    advance_width = int(units_per_em)
    # Left side bearing should match the glyph's xMin
    left_side_bearing = int(glyph.xMin) if hasattr(glyph, 'xMin') else 0
    font["hmtx"].metrics[glyph_name] = (advance_width, left_side_bearing)

    # cmap
    for table in font["cmap"].tables:
        # Only add to tables that support the codepoint range
        if hasattr(table, 'cmap') and (table.format == 4 and codepoint < 0xFFFF) or table.format in [12, 13]:
            table.cmap[codepoint] = glyph_name

    font.save(output_path)
    print(f"✅ Saved new font with glyph at U+{codepoint:04X}")
    print(f"📁 Output location: {output_path}")
    return output_path

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python font.py input_font.ttf input.svg output_font.ttf [new_font_name] [codepoint_hex]")
        print("Example: python font.py input.ttf logo.svg output.ttf \"Font Name\"")
        print("         python font.py input.ttf logo.svg output.ttf \"Font Name\" E00C")
        print("\nIf codepoint is not specified, it will auto-find the first empty slot in E000-F8FF")
    else:
        new_name = sys.argv[4] if len(sys.argv) > 4 else None
        codepoint = int(sys.argv[5], 16) if len(sys.argv) > 5 else None
        result = add_svg_glyph(sys.argv[1], sys.argv[2], sys.argv[3], codepoint=codepoint, new_font_name=new_name)
        print(f"\nFull path: {result}")