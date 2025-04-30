import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,PageBreak,Frame, PageTemplate
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from datetime import datetime
import io
from alerts.settings import BASE_DIR
import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
import random
import sys
# Import necessary styles

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side
from datetime import datetime

import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side

import logging
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.pdfmetrics import registerFont

# Register the base fonts
registerFont(TTFont('Tajawal', '/usr/local/share/fonts/Tajawal-Regular.ttf'))
registerFont(TTFont('Tajawal-Bold', '/usr/local/share/fonts/Tajawal-Bold.ttf'))
registerFont(TTFont('Tajawal-Medium', '/usr/local/share/fonts/Tajawal-Medium.ttf'))
registerFont(TTFont('Tajawal-Black', '/usr/local/share/fonts/Tajawal-Black.ttf'))
registerFont(TTFont('Tajawal-ExtraLight', '/usr/local/share/fonts/Tajawal-ExtraLight.ttf'))
registerFont(TTFont('Tajawal-Light', '/usr/local/share/fonts/Tajawal-Light.ttf'))
registerFont(TTFont('Tajawal-ExtraBold', '/usr/local/share/fonts/Tajawal-ExtraBold.ttf'))

# Register a font family so styles like Heading3 can map bold/italic properly
registerFontFamily(
    'Tajawal',
    normal='Tajawal',
    bold='Tajawal-Bold',
    italic='Tajawal',  # Tajawal doesn't have a real italic variant
    boldItalic='Tajawal-Bold'  # Same here — fallback to bold
)




# Create a logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create a file handler
file_handler = logging.FileHandler('feedback_alert_report.log')
file_handler.setLevel(logging.INFO)

# Create a console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create a formatter and set it for the handlers
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add the handlers to the logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)



def generate_survey_report_excel(stats_data, excel_file_path, survey_type):
    # Create a workbook and add sheets
    wb = Workbook()
    
    # Define border style for differentiation
    thin_border = Border(left=Side(style='thin'), 
                         right=Side(style='thin'), 
                         top=Side(style='thin'), 
                         bottom=Side(style='thin'))
    
    # Define bold font style
    bold_font = Font(bold=True)

    # Create the first sheet for the summary data
    summary_sheet = wb.active
    summary_sheet.title = "Summary"
    
    # Rename the summary fields for proper display
    field_mapping = {
        "total_recipients": "Total Recipients",
        "sent": "Sent",
        "recieved": "Received",
        "displayed": "Displayed",
        "not_recieved": "Not Received",
        "voted": "Voted",
        "displayed_but_not_voted": "Displayed But Not Voted",
        "total_question": "Total Questions",
        "name": "Name",
        "created_date": "Created Date"
    }
    
    # Populate the summary data in the first sheet
    row_num = 1
    for key, value in stats_data.items():
        # Skip Survey ID field
        if key == "id":
            continue
        if key != "questions":  # Exclude questions data for the summary
            field_name = field_mapping.get(key, key)  # Map to proper display name
            summary_sheet.cell(row=row_num, column=1, value=field_name)
            summary_sheet.cell(row=row_num, column=2, value=value)
            # Apply border to each cell in the summary
            summary_sheet.cell(row=row_num, column=1).border = thin_border
            summary_sheet.cell(row=row_num, column=2).border = thin_border
            row_num += 1

    # Loop through each question and create a new sheet for each question
    for i, question in enumerate(stats_data['questions'], start=1):
        # Create a new sheet for each question
        question_sheet = wb.create_sheet(title=f"Question {i}")
        
        # Add question text with border and bold font
        question_sheet.cell(row=1, column=1, value="Question")
        question_sheet.cell(row=1, column=2, value=question['question_text'])
        question_sheet.cell(row=1, column=1).border = thin_border
        question_sheet.cell(row=1, column=2).border = thin_border
        question_sheet.cell(row=1, column=1).font = bold_font
        question_sheet.cell(row=1, column=2).font = bold_font

        # Handle question options if available
        if 'options' in question:
            # Add headers with border and bold font
            question_sheet.cell(row=3, column=1, value="Options")
            question_sheet.cell(row=3, column=2, value="Selected Count")
            
            if survey_type == 'quiz':
                question_sheet.cell(row=3, column=3, value="Correct Answer")
                question_sheet.cell(row=3, column=3).border = thin_border
                question_sheet.cell(row=3, column=3).font = bold_font

            question_sheet.cell(row=3, column=1).border = thin_border
            question_sheet.cell(row=3, column=2).border = thin_border
            question_sheet.cell(row=3, column=1).font = bold_font
            question_sheet.cell(row=3, column=2).font = bold_font

            # Add each option with selected count and correct indicator (if quiz)
            for row, option in enumerate(question['options'], start=4):
                question_sheet.cell(row=row, column=1, value=option['option_text'])
                question_sheet.cell(row=row, column=2, value=option['selected_count'])

                if survey_type == 'quiz':
                    question_sheet.cell(row=row, column=3, value="Yes" if option['correct'] else "No")
                    question_sheet.cell(row=row, column=3).border = thin_border

                # Apply border to other option rows
                question_sheet.cell(row=row, column=1).border = thin_border
                question_sheet.cell(row=row, column=2).border = thin_border

        # Handle responses if available
        if 'response' in question:
            row_offset = 4 + len(question.get('options', [])) + 2  # Start responses after options
            question_sheet.cell(row=row_offset, column=1, value="Responses")
            question_sheet.cell(row=row_offset, column=1).font = bold_font
            question_sheet.cell(row=row_offset + 1, column=1, value="User")
            question_sheet.cell(row=row_offset + 1, column=2, value="Answer")
            
            # Apply borders and bold font to the headers for responses
            question_sheet.cell(row=row_offset, column=1).border = thin_border
            question_sheet.cell(row=row_offset + 1, column=1).border = thin_border
            question_sheet.cell(row=row_offset + 1, column=2).border = thin_border
            question_sheet.cell(row=row_offset + 1, column=1).font = bold_font
            question_sheet.cell(row=row_offset + 1, column=2).font = bold_font
            
            # Add each user response with borders
            for row, response in enumerate(question['response'], start=row_offset + 2):
                question_sheet.cell(row=row, column=1, value=response['user'])
                question_sheet.cell(row=row, column=2, value=response['answer'])
                
                # Apply border to each response row
                question_sheet.cell(row=row, column=1).border = thin_border
                question_sheet.cell(row=row, column=2).border = thin_border

    # Save the workbook
    wb.save(excel_file_path)




color_list = [
    '#352ba5','#004096','#13a6a6','#007680','#67e9e9','#14c8c8','#4896ff','#006af9','#887dfd','#5348ce'
]


# import arabic_reshaper
# from bidi.algorithm import get_display

# def process_text(text):
#     try:
#         reshaped = arabic_reshaper.reshape(text)
#         bidi_text = get_display(reshaped)
#         return bidi_text
#     except Exception:
#         return text
    

# def generate_report(data, output_path,survey_type):
#     try:
#         # Define logo path
#         logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm white.png')
#         if not os.path.isfile(logo_path):
#             raise FileNotFoundError(f"Logo file not found at {logo_path}")

#         # Create a PDF object
#         pdf = SimpleDocTemplate(output_path, pagesize=letter)
#         story = []
#         styles = getSampleStyleSheet()

#         # Header and Footer functions
#         def header_footer(canvas, doc):
#           width, height = letter

#           # Define margins for the top border
#           left_margin = 0.20 * inch
#           right_margin = 0.20 * inch
#           top_margin = 0.10 * inch  # Margin from the top
#           header_height = 0.75* inch
          
#           # Calculate the width available for the top border
#           border_width = width - left_margin - right_margin

#           canvas.saveState()
          
#           # Draw top border with margins
#           canvas.setFillColor(HexColor('#264653'))  # Color for the top border
#           canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

#           title_text = "Feedback Alert Report"
#           canvas.setFillColor('white')
#           canvas.setFont('Tajawal-Bold', 16)  # Use the same font and size as in styles
#           canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

#           # Draw logo inside the top border
#           logo_width = 0.8 * inch
#           logo_height = 0.75 * inch
#           logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
#           header_logo = Image(logo_path, width=logo_width, height=logo_height)
#           header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border
          
#           # Footer
#           page_num_text = "Page %d" % (doc.page)
#           text_width = canvas.stringWidth(page_num_text, 'Tajawal', 8)  # Page number font size
#           canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number

#           canvas.restoreState()

        

#         # Create a PageTemplate with the header/footer
#         frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
#         template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
#         pdf.addPageTemplates([template])

#         # Update font sizes in styles
#         styles['Heading3'].fontSize = 12
#         styles['Normal'].fontSize = 10
#         styles['Heading3'].fontName = 'Tajawal-Bold'  # Use the registered font

#         second_title = 'Alert Name: ' + data['name']
#         p=Paragraph(second_title, styles['Heading3'])
        
#         story.append(p)
#         story.append(Spacer(1, 5))  # Increased spacing

#         simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
#         third_title = 'Sent Date: ' + simplified_date
#         p=Paragraph(third_title, styles['Heading3'])
#         story.append(p)
#         story.append(Spacer(1, 5))  # Increased spacing

#         # Add the table for the questions
#         alert_stats = [
#             ['Feedback Alert Stats', 'Count'],
#             ['Recipients', data['total_recipients']],
#             ['Recipients who voted', data['voted']],
#             ['Recipients who did not vote', data['displayed_but_not_voted']]
#         ]

#         content_width = letter[0] - 2*inch  # Width of the page minus margins
#         question_table = Table(alert_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths
#         question_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
#             ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))
#         for row in range(1, len(alert_stats)):
#             if row % 2 == 1:
#                 bg_color = None
#             else:
#                 bg_color = '#f4f5f7'
#             question_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
#         story.append(question_table)
#         story.append(Spacer(1, 10))  # Reduced space

#         random_colors = random.sample(color_list, 10)

#         # Function to split text into lines
#         def split_text(text, length):
#             words = text.split()
#             lines = []
#             line = ""
#             for word in words:
#                 if len(line) + len(word) + 1 > length:
#                     lines.append(line)
#                     line = word
#                 else:
#                     if line:
#                         line += " " + word
#                     else:
#                         line = word
#             if line:
#                 lines.append(line)
#             return "\n".join(lines)

#         # Add the charts and tables for the questions
#         for count, question in enumerate(data['questions']):
#             # Create a chart for the question
#             if question['type'] in ['single-choice', 'multiple-choice']:
#                 plt.figure(figsize=(8, 6))
#                 plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=random_colors)
#                 plt.legend([option['option_text'] for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='medium')
#                 plt.axis('equal')
#                 plt.tight_layout()

#                 # Save chart to a BytesIO buffer
#                 image_buffer = io.BytesIO()
#                 plt.savefig(image_buffer, format='png')
#                 image_buffer.seek(0)
#                 plt.close()


                

#                 # Add the question box
#                 ques = "Question " + str(count + 1) + ": " + question['question_text']
#                 paragraph_styles=getSampleStyleSheet()
#                 heading_style = paragraph_styles['Heading3']
#                 heading_style.textColor=colors.white
#                 heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
#                 question_paragraph = Paragraph(ques, heading_style)
#                 question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
#                 question_box.setStyle(TableStyle([
#                     ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
#                     ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
#                     ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#                     ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),
#                     ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
#                     ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#                     ('TOPPADDING', (0, 0), (-1, -1), 6),
#                     ('LEFTPADDING', (0, 0), (-1, -1), 6),
#                     ('RIGHTPADDING', (0, 0), (-1, -1), 6),
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))
#                 story.append(question_box)

#                 # Add the table for the options
#                 if survey_type == 'quiz':
#                     option_data = [['Option', 'Correct', 'Selected Count']]
#                     for option in question['options']:
#                         option_text = split_text(option['option_text'], 20)  # Split text to avoid stretching
#                         option_data.append([option_text, option['correct'], option['selected_count']])
#                     option_table = Table(option_data)
#                     option_table.setStyle(TableStyle([
#                         ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#                         ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                         ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                         ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
#                         ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
#                         ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#                         ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                     ]))
                    
#                 else:
#                     option_data = [['Option','Selected Count']]
#                     for option in question['options']:
#                         option_text = split_text(option['option_text'], 20)  # Split text to avoid stretching
#                         option_data.append([option_text, option['selected_count']])
#                     option_table = Table(option_data)
#                     option_table.setStyle(TableStyle([
#                         ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#                         ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                         ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                         ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
#                         ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
#                         ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#                         ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                     ]))

#                 # Create the shaded rectangle with chart and table
#                 content_width = letter[0] - 2*inch
#                 content_height = 2.5*inch  # Maintain height for rectangle

#                 shaded_rectangle = Table(
#                     [
#                     [Image(image_buffer, 8*25, 6*25), option_table]
#                 ], colWidths=[content_width / 2] * 2)

#                 shaded_rectangle.setStyle(TableStyle([
#                     ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                     ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))

#                 for row in range(1, len(option_data)):
#                     if row % 2 == 1:
#                         bg_color = None
#                     else:
#                         bg_color = '#f4f5f7'
#                     option_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

#                 # Add shaded rectangle
#                 story.append(shaded_rectangle)
#                 story.append(Spacer(1, 10))        
#                                 # Add the question box
#                 ques = "Responses"
#                 paragraph_styles=getSampleStyleSheet()
#                 heading_style = paragraph_styles['Heading3']
#                 heading_style.textColor=colors.white
#                 heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
#                 question_paragraph = Paragraph(ques, heading_style)

#                 question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
#                 question_box.setStyle(TableStyle([
#                     ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
#                     ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
#                     ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#                     ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),
#                     ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
#                     ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#                     ('TOPPADDING', (0, 0), (-1, -1), 6),
#                     ('LEFTPADDING', (0, 0), (-1, -1), 6),
#                     ('RIGHTPADDING', (0, 0), (-1, -1), 6),
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))
#                 story.append(question_box)

#                 response_data = [['User', 'Answer']]
#                 for response in question['response']:
#                     # Split answer text to avoid stretching
#                     answer_text = split_text(response['answer'], 40)
#                     response_data.append([response['user'], answer_text])

#                 response_table = Table(response_data,colWidths=[content_width / 2.0] * 2)
#                 response_table.setStyle(TableStyle([
#                     ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Header background color
#                     ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                     ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#                     ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
#                     ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))

#                 # Alternate row colors
#                 for row in range(1, len(response_data)):
#                     if row % 2 == 1:
#                         bg_color = None
#                     else:
#                         bg_color = '#f4f5f7'
#                     response_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
                
#                 story.append(response_table)
#                 story.append(Spacer(1, 30))  # Add space between rectangles

#             elif question['type'] == 'free-answer':
#                 # Display the question
#                 ques = "Question " + str(count + 1) + ": " + question['question_text']
#                 paragraph_styles=getSampleStyleSheet()
#                 heading_style = paragraph_styles['Heading3']
#                 heading_style.textColor=colors.white
#                 heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
#                 question_paragraph = Paragraph(ques, heading_style)
#                 question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
#                 question_box.setStyle(TableStyle([
#                     ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
#                     ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
#                     ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#                     ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),                    
#                     ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
#                     ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#                     ('TOPPADDING', (0, 0), (-1, -1), 6),
#                     ('LEFTPADDING', (0, 0), (-1, -1), 6),
#                     ('RIGHTPADDING', (0, 0), (-1, -1), 6),
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))
#                 story.append(question_box)

#                 # Create a table to display each user's response
#                 response_data = [['User', 'Answer']]
#                 for response in question['response']:
#                     # Split answer text to avoid stretching
#                     answer_text = split_text(response['answer'], 40)
#                     response_data.append([response['user'], answer_text])

#                 response_table = Table(response_data,colWidths=[content_width / 2.0] * 2)
#                 response_table.setStyle(TableStyle([
#                     ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Header background color
#                     ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                     ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#                     ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
#                     ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
#                     ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#                 ]))

#                 # Alternate row colors
#                 for row in range(1, len(response_data)):
#                     if row % 2 == 1:
#                         bg_color = None
#                     else:
#                         bg_color = '#f4f5f7'
#                     response_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

#                 story.append(response_table)
#                 story.append(Spacer(1, 10))  # Add space between questions

#         # Build the PDF
#         pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

#     except Exception as e:
#         data = {
#             "error": str(e),
#             "line": str(e.__traceback__.tb_lineno)
#         }
#         raise Exception(data)





import arabic_reshaper
from bidi.algorithm import get_display

def process_text(text):
    try:
        reshaped = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped)
        return bidi_text
    except Exception:
        return text

def generate_report(data, output_path, survey_type):
    try:
        # Define logo path
        logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm white.png')
        if not os.path.isfile(logo_path):
            raise FileNotFoundError(f"Logo file not found at {logo_path}")

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Header and Footer functions
        def header_footer(canvas, doc):
            width, height = letter

            # Define margins for the top border
            left_margin = 0.20 * inch
            right_margin = 0.20 * inch
            top_margin = 0.10 * inch  # Margin from the top
            header_height = 0.75* inch

            # Calculate the width available for the top border
            border_width = width - left_margin - right_margin

            canvas.saveState()

            # Draw top border with margins
            canvas.setFillColor(HexColor('#264653'))  # Color for the top border
            canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

            title_text = process_text("Feedback Alert Report")  # Processing Arabic title if needed
            canvas.setFillColor('white')
            canvas.setFont('Tajawal-Bold', 16)  # Use the same font and size as in styles
            canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

            # Draw logo inside the top border
            logo_width = 0.8 * inch
            logo_height = 0.75 * inch
            logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
            header_logo = Image(logo_path, width=logo_width, height=logo_height)
            header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border

            # Footer
            page_num_text = "Page %d" % (doc.page)
            text_width = canvas.stringWidth(page_num_text, 'Tajawal', 8)  # Page number font size
            canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number

            canvas.restoreState()

        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])

        # Update font sizes in styles
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10
        styles['Heading3'].fontName = 'Tajawal-Bold'  # Use the registered font

        second_title = process_text('Alert Name: ') + process_text(data['name'])  # Applying text processing here
        p = Paragraph(second_title, styles['Heading3'])
        story.append(p)
        story.append(Spacer(1, 5))  # Increased spacing

        simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
        third_title = process_text('Sent Date: ') + process_text(simplified_date)  # Processing Arabic dates too
        p = Paragraph(third_title, styles['Heading3'])
        story.append(p)
        story.append(Spacer(1, 5))  # Increased spacing

        # Add the table for the questions
        alert_stats = [
            [process_text('Feedback Alert Stats'), process_text('Count')],
            [process_text('Recipients'), data['total_recipients']],
            [process_text('Recipients who voted'), data['voted']],
            [process_text('Recipients who did not vote'), data['displayed_but_not_voted']]
        ]

        content_width = letter[0] - 2*inch  # Width of the page minus margins
        question_table = Table(alert_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths
        question_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))
        for row in range(1, len(alert_stats)):
            if row % 2 == 1:
                bg_color = None
            else:
                bg_color = '#f4f5f7'
            question_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
        story.append(question_table)
        story.append(Spacer(1, 10))  # Reduced space

        random_colors = random.sample(color_list, 10)

        # Function to split text into lines
        def split_text(text, length):
            words = text.split()
            lines = []
            line = ""
            for word in words:
                if len(line) + len(word) + 1 > length:
                    lines.append(line)
                    line = word
                else:
                    if line:
                        line += " " + word
                    else:
                        line = word
            if line:
                lines.append(line)
            return "\n".join(lines)

        # Add the charts and tables for the questions
        for count, question in enumerate(data['questions']):
            # Create a chart for the question
            if question['type'] in ['single-choice', 'multiple-choice']:
                plt.figure(figsize=(8, 6))
                plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=random_colors)
                plt.legend([process_text(option['option_text']) for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='medium')  # Processing option text
                plt.axis('equal')
                plt.tight_layout()

                # Save chart to a BytesIO buffer
                image_buffer = io.BytesIO()
                plt.savefig(image_buffer, format='png')
                image_buffer.seek(0)
                plt.close()

                # Add the question box
                ques = process_text("Question " + str(count + 1) + ": " + question['question_text'])  # Processing question text
                paragraph_styles = getSampleStyleSheet()
                heading_style = paragraph_styles['Heading3']
                heading_style.textColor = colors.white
                heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
                question_paragraph = Paragraph(ques, heading_style)
                question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
                question_box.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),
                    ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))
                story.append(question_box)

                # Add the table for the options (quiz or survey)
                if survey_type == 'quiz':
                    option_data = [['Option', 'Selected Count']]
                    for option in question['options']:
                        option_text = split_text(process_text(option['option_text']), 20)  # Split text to avoid stretching
                        option_data.append([option_text, option['selected_count']])

                    option_table = Table(option_data)
                    option_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
                        ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),  # Body font (add this line)
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                        ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                    ]))
                else:
                    option_data = [['Option','Selected Count']]
                    for option in question['options']:
                        option_text = split_text(process_text(option['option_text']), 20)  # Split text to avoid stretching
                        option_data.append([option_text, option['selected_count']])
                    option_table = Table(option_data)
                    option_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
                        ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                        ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                    ]))


                content_width = letter[0] - 2*inch
                content_height = 2.5*inch  # Maintain height for rectangle

                shaded_rectangle = Table(
                    [
                        [Image(image_buffer, 8*25, 6*25), option_table]
                    ], colWidths=[content_width / 2] * 2)

                shaded_rectangle.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))

                for row in range(1, len(option_data)):
                    if row % 2 == 1:
                        bg_color = None
                    else:
                        bg_color = '#f4f5f7'
                    option_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

                # Add shaded rectangle
                story.append(shaded_rectangle)
                story.append(Spacer(1, 10))        
                                # Add the question box
                ques = "Responses"
                paragraph_styles=getSampleStyleSheet()
                heading_style = paragraph_styles['Heading3']
                heading_style.textColor=colors.white
                heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
                question_paragraph = Paragraph(ques, heading_style)

                question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
                question_box.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),
                    ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))
                story.append(question_box)

                response_data = [['User', 'Answer']]
                for response in question['response']:
                    # Split answer text to avoid stretching
                    answer_text = split_text(response['answer'], 40)
                    response_data.append([response['user'], answer_text])

                response_table = Table(response_data,colWidths=[content_width / 2.0] * 2)
                response_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Header background color
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))

                # Alternate row colors
                for row in range(1, len(response_data)):
                    if row % 2 == 1:
                        bg_color = None
                    else:
                        bg_color = '#f4f5f7'
                    response_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
                
                story.append(response_table)
                story.append(Spacer(1, 30))  # Add space between rectangles

            elif question['type'] == 'free-answer':
                # Display the question
                ques = "Question " + str(count + 1) + ": " + question['question_text']
                paragraph_styles=getSampleStyleSheet()
                heading_style = paragraph_styles['Heading3']
                heading_style.textColor=colors.white
                heading_style.fontName = 'Tajawal-Bold'  # Use the registered font
                question_paragraph = Paragraph(ques, heading_style)
                question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
                question_box.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), '#264653'),  # Color for the question box
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Tajawal'),                    
                    ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))
                story.append(question_box)

                # Create a table to display each user's response
                response_data = [['User', 'Answer']]
                for response in question['response']:
                    # Split answer text to avoid stretching
                    answer_text = split_text(response['answer'], 40)
                    response_data.append([response['user'], answer_text])

                response_table = Table(response_data,colWidths=[content_width / 2.0] * 2)
                response_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Header background color
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Tajawal-Bold'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Tajawal'),      # Body font (add this line)
                    ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
                ]))

                # Alternate row colors
                for row in range(1, len(response_data)):
                    if row % 2 == 1:
                        bg_color = None
                    else:
                        bg_color = '#f4f5f7'
                    response_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

                story.append(response_table)
                story.append(Spacer(1, 10))  # Add space between questions

        # Build the PDF
        pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    except Exception as e:
        data = {
            "error": str(e),
            "line": str(e.__traceback__.tb_lineno)
        }
        raise Exception(data)

       
 

# Example data dictionary
data={
    "total_recipients": 10,
    "sent": 0,
    "recieved": 0,
    "displayed": 2,
    "not_recieved": 8,
    "voted": 2,
    "displayed_but_not_voted": 0,
    "total_question": 3,
    "questions": [
      {
        "question_text": "What is your age group?",
        "options": [
          {
            "option_text": "Under 18",
            "correct": False,
            "selected_count": 0
          },
          {
            "option_text": "18-24",
            "correct": False,
            "selected_count": 1
          },
          {
            "option_text": "25-34",
            "correct": False,
            "selected_count": 1
          }
        ]
      },
      {
        "question_text": "What is your gender?",
        "options": [
          {
            "option_text": "Male",
            "correct": False,
            "selected_count": 0
          },
          {
            "option_text": "Female",
            "correct": False,
            "selected_count": 1
          },
          {
            "option_text": "Prefer not to say",
            "correct": False,
            "selected_count": 1
          }
        ]
      },
      {
        "question_text": "Which of the following best describes your employment status?",
        "options": [
          {
            "option_text": "Employed full-time ",
            "correct": False,
            "selected_count": 1
          },
          {
            "option_text": "Employed part-time ",
            "correct": False,
            "selected_count": 0
          },
          {
            "option_text": "Self-employed",
            "correct": False,
            "selected_count": 1
          }
        ]
      }
    ],
    "name": "Survey Test!!",
    "id": "519",
    "created_date": "2024-07-24T16:04:01.501109+04:00"
  }




def generate_alert_report(data, output_path):
    try:
        # Define logo path
        logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm white.png')
        if not os.path.isfile(logo_path):
            raise FileNotFoundError(f"Logo file not found at {logo_path}")

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Header and Footer
        def header_footer(canvas, doc):
          width, height = letter

          # Define margins for the top border
          left_margin = 0.20 * inch
          right_margin = 0.20 * inch
          top_margin = 0.10 * inch  # Margin from the top
          header_height = 0.75* inch
          
          # Calculate the width available for the top border
          border_width = width - left_margin - right_margin

          canvas.saveState()
          
          # Draw top border with margins
          canvas.setFillColor(HexColor('#264653'))  # Color for the top border
          canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

          title_text = "Alert Report"
          canvas.setFillColor('white')
          canvas.setFont('Helvetica-Bold', 16)  # Use the same font and size as in styles
          canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

          # Draw logo inside the top border
          logo_width = 0.8 * inch
          logo_height = 0.75 * inch
          logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
          header_logo = Image(logo_path, width=logo_width, height=logo_height)
          header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border
          
          # Footer
          page_num_text = "Page %d" % (doc.page)
          text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Page number font size
          canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number

          canvas.restoreState()
        # PageTemplate for header/footer
        frame = Frame(inch, inch, letter[0] - 2 * inch, letter[1] - 2 * inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])

        # Report title and date
        story.append(Paragraph(f"Alert Name: {data['name']}", styles['Heading3']))
        story.append(Spacer(1, 5))
        story.append(Paragraph(f"Sent Date: {datetime.strptime(data['created_date'], '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')}", styles['Heading3']))
        story.append(Spacer(1, 5))

        # Table of Alert Stats
        alert_stats = [['Feedback Alert Stats', 'Count'],
                       ['Recipients', data['total_recipients']],
                       ['Sent', data['sent']],
                       ['Received', data['received']],
                       ['Displayed', data['displayed']],
                       ['Acknowledged', data['acknowledged']],
                       ['Liked', data['liked']],
                       ['Not Received', data['not_received']],
                       ]
        alert_table = Table(alert_stats, colWidths=[(letter[0] - 2 * inch) / 2.0] * 2)
        alert_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f2f0f5')),
                                         ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                         ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                         ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                                         ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d6d6d6'))]))
        for i in range(1, len(alert_stats)):
            bg_color = colors.HexColor('#f4f5f7') if i % 2 == 0 else None
            alert_table.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), bg_color)]))
        story.append(alert_table)
        story.append(Spacer(1, 10))
        pdf.build(story)

    except Exception as e:
        print("Error generating report:", e)


color_list = [
    '#352ba5','#004096','#13a6a6','#007680','#67e9e9','#14c8c8','#4896ff','#006af9','#887dfd','#5348ce'
]


def generate_rsvp_report(data, output_path):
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

          # Define margins for the top border
          left_margin = 0.20 * inch
          right_margin = 0.20 * inch
          top_margin = 0.10 * inch  # Margin from the top
          header_height = 0.75* inch
          
          # Calculate the width available for the top border
          border_width = width - left_margin - right_margin

          canvas.saveState()
          
          # Draw top border with margins
          canvas.setFillColor(HexColor('#264653'))  # Color for the top border
          canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

          title_text = "RSVP Report"
          canvas.setFillColor('white')
          canvas.setFont('Helvetica-Bold', 16)  # Use the same font and size as in styles
          canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

          # Draw logo inside the top border
          logo_width = 0.8 * inch
          logo_height = 0.75 * inch
          logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
          header_logo = Image(logo_path, width=logo_width, height=logo_height)
          header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border
          
          # Footer
          page_num_text = "Page %d" % (doc.page)
          text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Page number font size
          canvas.drawString((width - text_width) / 2.0, 0.75 * inch, page_num_text)  # Centered page number

          canvas.restoreState()


        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        second_title = 'Alert Name: ' + data['name']
        story.append(Paragraph(second_title, styles['Heading3']))
        story.append(Spacer(1, 2))  # Increased spacing

        simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
        third_title = 'Sent Date: ' + simplified_date
        story.append(Paragraph(third_title, styles['Heading3']))
        story.append(Spacer(1, 5))  # Increased spacing

        # Add the table for the stats
        rsvp_stats = [
            ['RSVP Stats', 'Count'],
            ['Recipients', data['total_recipients']],
            ['Sent', data['sent']],
            ['Received', data['received']],
            ['Displayed', data['displayed']],
            ['Not Received', data['not_received']],
            ['Voted', data['voted']],
            ['Displayed but Not Voted', data['displayed_but_not_voted']],
            ['Option 1', data['option_1']],
            ['Option 1 Count', data['option_1_count']],
            ['Option 2', data['option_2']],
            ['Option 2 Count', data['option_2_count']],
            ['Total Questions', data['total_question']],
        ]

        content_width = letter[0] - 2*inch  # Width of the page minus margins
        stats_table = Table(rsvp_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths

        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))

        for row in range(1, len(rsvp_stats)):
            if row % 2 == 1:
                bg_color = None
            else:
                bg_color = '#f4f5f7'
            stats_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

        story.append(stats_table)
        story.append(Spacer(1, 20))  # Reduced space

        # Generate chart for the two options
        random_colors = random.sample(color_list, 2)  # Pick 2 random colors

        plt.figure(figsize=(8,6))  # Adjusted chart size for better quality
        plt.pie([data['option_1_count'], data['option_2_count']], 
                autopct='%1.1f%%', textprops={'fontsize': 25}, colors=random_colors)
        plt.legend([data['option_1'], data['option_2']], 
                   loc='center left', bbox_to_anchor=(1, 0.5), fontsize=35)  # Increased legend font size
        plt.axis('equal')
        plt.tight_layout()

        # Save chart to a BytesIO buffer
        image_buffer = io.BytesIO()
        plt.savefig(image_buffer, format='png')
        image_buffer.seek(0)
        plt.close()

        # Create a table for the option details
        option_data = [['Option', 'Count']]
        option_data.append([data['option_1'], data['option_1_count']])
        option_data.append([data['option_2'], data['option_2_count']])
        option_table = Table(option_data)
        option_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))

        # Create the question paragraph with a shaded box
        ques = "RSVP Question: " + data['question_1_text']
        question_paragraph = Paragraph(ques, styles['Heading3'])
        question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
        question_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), '#f2f0f5'),  # Color for the question box
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))

        # Dimensions for shaded rectangle
        content_width = letter[0] - 2*inch
        content_height = 2.5*inch  # Maintain height for rectangle

        # Create the shaded rectangle with chart and table
        shaded_rectangle = Table([
            [Image(image_buffer, width=content_width / 2, height=content_height), option_table]
        ])

        shaded_rectangle.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))
        for row in range(1, len(option_data)):
            if row % 2 == 1:
                bg_color = None
            else:
                bg_color = '#f4f5f7'
            option_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
        story.append(question_box)
        story.append(shaded_rectangle)

        # Build the PDF
        pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
        # print(f'Report generated successfully: {output_path}')

        data={
            'status':True,
            'message':f'Report generated successfully: {output_path}'
        }
        return data

    except Exception as e:
        # print(f'Error generating report: {e}')
        data={
            'status':False,
            'message': 'Some Error Occurred',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }
        return data



def generate_rsvp_report_excel(data_to_send, excel_file_path):
    wb = Workbook()
    bold_font = Font(bold=True)
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                         top=Side(style='thin'), bottom=Side(style='thin'))

    # Add the first sheet for the summary
    summary_sheet = wb.active
    summary_sheet.title = "Summary"

    # Summary fields for the first sheet
    summary_fields = [
        ("Total Recipients", "total_recipients"),
        ("Sent", "sent"),
        ("Received", "received"),
        ("Displayed", "displayed"),
        ("Not Received", "not_received"),
        ("Voted", "voted"),
        ("Displayed But Not Voted", "displayed_but_not_voted"),
    ]

    # Populate the summary sheet
    row = 1
    for label, key in summary_fields:
        summary_sheet.cell(row=row, column=1, value=label).font = bold_font
        summary_sheet.cell(row=row, column=2, value=data_to_send.get(key, ""))
        summary_sheet.cell(row=row, column=1).border = thin_border
        summary_sheet.cell(row=row, column=2).border = thin_border
        summary_sheet.cell(row=row, column=1)
        summary_sheet.cell(row=row, column=2)
        row += 1

    # Add the second sheet for Question 1
    question_1_sheet = wb.create_sheet(title="Question 1")
    question_1_users = data_to_send.get("question_1_users", [])

    # Populate Question 1 sheet
    question_1_sheet.cell(row=1, column=1, value="Question").font = bold_font
    question_1_sheet.cell(row=1, column=2, value=data_to_send.get("question_1_text", ""))
    question_1_sheet.cell(row=2, column=1, value="Option 1").font = bold_font
    question_1_sheet.cell(row=2, column=2, value=data_to_send.get("option_1", ""))
    question_1_sheet.cell(row=3, column=1, value="Option 1 Count").font = bold_font
    question_1_sheet.cell(row=3, column=2, value=data_to_send.get("option_1_count", 0))
    question_1_sheet.cell(row=4, column=1, value="Option 2").font = bold_font
    question_1_sheet.cell(row=4, column=2, value=data_to_send.get("option_2", ""))
    question_1_sheet.cell(row=5, column=1, value="Option 2 Count").font = bold_font
    question_1_sheet.cell(row=5, column=2, value=data_to_send.get("option_2_count", 0))

    # Add Question 1 users
    question_1_sheet.cell(row=7, column=1, value="User").font = bold_font
    question_1_sheet.cell(row=7, column=2, value="Selected Answer").font = bold_font

    row = 8
    for user_data in question_1_users:
        question_1_sheet.cell(row=row, column=1, value=user_data.get("user", "")).border = thin_border
        question_1_sheet.cell(row=row, column=2, value=user_data.get("selected_answer", "")).border = thin_border
        row += 1

    # Add the third sheet for Question 2 (if applicable)
    if data_to_send.get("question_2_selected"):
        question_2_sheet = wb.create_sheet(title="Question 2")
        question_2_users = data_to_send.get("question_2_users", [])

        # Populate Question 2 sheet
        question_2_sheet.cell(row=1, column=1, value="Question").font = bold_font
        question_2_sheet.cell(row=1, column=2, value=data_to_send.get("question_2_text", ""))
        question_2_sheet.cell(row=2, column=1, value="Option 1").font = bold_font
        question_2_sheet.cell(row=2, column=2, value="Not Applicable")

        # Add Question 2 users
        question_2_sheet.cell(row=4, column=1, value="User").font = bold_font
        question_2_sheet.cell(row=4, column=2, value="Selected Answer").font = bold_font

        row = 5
        for user_data in question_2_users:
            question_2_sheet.cell(row=row, column=1, value=user_data.get("user", "")).border = thin_border
            question_2_sheet.cell(row=row, column=2, value=user_data.get("selected_answer", "")).border = thin_border
            row += 1

    # Save the Excel file
    wb.save(excel_file_path)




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
