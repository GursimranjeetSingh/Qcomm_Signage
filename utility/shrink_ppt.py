from pptx import Presentation
from pptx.util import Pt

def shrink_ppt_text(input_file, output_file, scale=0.8):
    prs = Presentation(input_file)

    for slide in prs.slides:
        for shape in slide.shapes:
            # Only shapes that contain text frames
            if not shape.has_text_frame:
                continue

            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    font = run.font

                    # If font size exists, shrink it
                    if font.size is not None:
                        new_size = Pt(font.size.pt * scale)
                        font.size = new_size

    prs.save(output_file)
    print(f"Shrinking done! Created {output_file}")

# Usage example:
# shrink_ppt_text("test.pptx", "test_small.pptx", scale=0.8)
