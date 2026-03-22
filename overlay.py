import fitz
import os
import logging

def process(input_pdf, output_folder, header=None, footer=None):
    try:
        doc = fitz.open(input_pdf)

        for page in doc:
            rect = page.rect

            if header and os.path.exists(header):
                page.insert_image(
                    fitz.Rect(0, 0, rect.width, 100),
                    filename=header,
                    overlay=True
                )

            if footer and os.path.exists(footer):
                page.insert_image(
                    fitz.Rect(0, rect.height - 70, rect.width, rect.height),
                    filename=footer,
                    overlay=True
                )

        output_pdf = os.path.join(
            output_folder,
            "processed_" + os.path.basename(input_pdf)
        )

        doc.save(output_pdf)
        logging.info(f"Processed successfully: {output_pdf}")

    except Exception as e:
        logging.error(f"Overlay error: {e}")