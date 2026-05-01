from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, Frame, PageTemplate
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from alerts.settings import BASE_DIR
import os
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
import sys

def generate_screen_report(data, output_path):
    try:
        # Define logo path
        logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm white.png')
        if not os.path.isfile(logo_path):
            raise FileNotFoundError(f"Logo file not found at {logo_path}")

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        def header_footer(canvas, doc):
            width, height = letter
            left_margin = 0.20 * inch
            right_margin = 0.20 * inch
            top_margin = 0.10 * inch
            header_height = 0.75 * inch

            canvas.saveState()
            canvas.setFillColor(HexColor('#264653'))  # Top border color
            border_width = width - left_margin - right_margin
            canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

            title_text = "Scheduling Report"
            canvas.setFillColor('white')
            canvas.setFont('Helvetica-Bold', 16)
            canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

            logo_width = 0.8 * inch
            logo_height = 0.75 * inch
            logo_x_position = width - right_margin - logo_width
            header_logo = Image(logo_path, width=logo_width, height=logo_height)
            header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)

            # Footer for page number
            page_num_text = "Page %d" % (doc.page)
            text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)
            canvas.drawString((width - text_width) / 2.0, 0.75 * inch, page_num_text)

            canvas.restoreState()

        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2 * inch, letter[1] - 2 * inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        # Add screen details
        screen_title = 'Screen Name: ' + data['content_list'][0]['screen_name']  # Extract screen name from first item
        story.append(Paragraph(screen_title, styles['Heading3']))
        story.append(Spacer(1, 2))

        screen_code = f'Screen Code: {data["content_list"][0].get("screen_code", "N/A")}'
        story.append(Paragraph(screen_code, styles['Heading3']))
        story.append(Spacer(1, 2))

        # Add report date range
        start_date = data.get('main_start_time', 'N/A')
        end_date = data.get('main_end_time', 'N/A')
        date_range = f'Report Date Range: {start_date} to {end_date}'
        story.append(Paragraph(date_range, styles['Heading3']))
        story.append(Spacer(1, 5))

        # Prepare the table with content details
        content_data = [
            ['Event', 'Start Time (UTC)', 'End Time (UTC)', 'Content']
        ]
        for content in data.get('content_list', []):
            content_data.append([
                content.get('event', 'N/A'),
                content.get('start_time', 'N/A'),
                content.get('end_time', 'N/A'),
                content.get('details', 'N/A')
            ])

        content_width = letter[0] - 2 * inch  # Adjust width of the table
        content_table = Table(content_data, colWidths=[content_width / 4.0] * 4)

        # Set table styles
        content_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Header background color
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6'),
        ]))

        # Apply alternate row shading
        for row in range(1, len(content_data)):
            bg_color = '#f4f5f7' if row % 2 == 0 else None
            content_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

        story.append(content_table)
        story.append(Spacer(1, 20))  # Space at the end

        # Build the PDF
        pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
        # print(f'Scheduling report generated successfully: {output_path}')

        return {
            'status': True,
            'message': f'Report generated successfully: {output_path}',
            'data': data
        }

    except Exception as e:
        # print(f'Error generating report: {e}')
        return {
            'status': False,
            'message': 'Some error occurred',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }
