"""Inspect and replace template text while retaining shapes and first-run style."""
import argparse
import json
from pathlib import Path
from pptx import Presentation

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets' / 'DAV_International_Template.pptx'

def shapes_recursive(shapes):
    for shape in shapes:
        yield shape
        if hasattr(shape, 'shapes'):
            yield from shapes_recursive(shape.shapes)

def replace_text(frame, text):
    paragraph = frame.paragraphs[0]
    run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
    run.text = text
    for extra in list(paragraph.runs)[1:]:
        paragraph._p.remove(extra._r)
    for extra in list(frame.paragraphs)[1:]:
        frame._txBody.remove(extra._p)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    inspect = sub.add_parser('inspect')
    inspect.add_argument('--template', type=Path, default=TEMPLATE)
    apply = sub.add_parser('apply')
    apply.add_argument('spec', type=Path)
    apply.add_argument('output', type=Path)
    apply.add_argument('--template', type=Path, default=TEMPLATE)
    args = parser.parse_args()
    presentation = Presentation(args.template)
    if args.command == 'inspect':
        records = []
        for number, slide in enumerate(presentation.slides, 1):
            for shape in shapes_recursive(slide.shapes):
                if shape.has_text_frame:
                    records.append(dict(slide=number, shape_id=shape.shape_id, text=shape.text))
                if shape.has_table:
                    for row, cells in enumerate(shape.table.rows):
                        for col, cell in enumerate(cells.cells):
                            records.append(dict(slide=number, shape_id=shape.shape_id,
                                                row=row, col=col, text=cell.text))
        print(json.dumps(records, ensure_ascii=False, indent=2))
        return
    if args.output.resolve() == args.template.resolve():
        parser.error('Output must differ from the source template.')
    spec = json.loads(args.spec.read_text(encoding='utf-8-sig'))
    replacements = spec.get('replacements')
    if not isinstance(replacements, list) or not replacements:
        parser.error('replacements must be a non-empty array.')
    targets = []
    seen = set()
    for entry in replacements:
        number, shape_id = entry['slide'], entry['shape_id']
        if type(number) is not int or not 1 <= number <= len(presentation.slides):
            parser.error('Invalid slide number.')
        if not isinstance(entry['text'], str):
            parser.error('text must be a string.')
        shape = next((s for s in shapes_recursive(presentation.slides[number-1].shapes)
                      if s.shape_id == shape_id), None)
        if shape is None:
            parser.error(f'Shape not found: slide={number}, shape_id={shape_id}')
        has_cell = 'row' in entry or 'col' in entry
        if has_cell:
            row, col = entry.get('row'), entry.get('col')
            if (not shape.has_table or type(row) is not int or type(col) is not int
                    or not 0 <= row < len(shape.table.rows)
                    or not 0 <= col < len(shape.table.columns)):
                parser.error('Invalid table cell.')
            frame = shape.table.cell(row, col).text_frame
        elif shape.has_text_frame:
            frame = shape.text_frame
        else:
            parser.error('Shape does not contain a text frame.')
        key = (number, shape_id, entry.get('row'), entry.get('col'))
        if key in seen:
            parser.error('Duplicate replacement target.')
        seen.add(key)
        targets.append((frame, entry['text']))
    for frame, text in targets:
        replace_text(frame, text)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(args.output)
    print(f'Saved: {args.output} ({len(targets)} replacements)')

if __name__ == '__main__':
    main()
