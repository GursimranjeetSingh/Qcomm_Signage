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


color_list = [
    '#352ba5','#004096','#13a6a6','#007680','#67e9e9','#14c8c8','#4896ff','#006af9','#887dfd','#5348ce'
]

def generate_report(data, output_path):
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

          title_text = "Feedback Alert Report"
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

        

        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])

        # Update font sizes in styles
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        second_title = 'Alert Name: ' + data['name']
        story.append(Paragraph(second_title, styles['Heading3']))
        story.append(Spacer(1, 5))  # Increased spacing

        simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
        third_title = 'Sent Date: ' + simplified_date
        story.append(Paragraph(third_title, styles['Heading3']))
        story.append(Spacer(1, 5))  # Increased spacing

        # Add the table for the questions
        alert_stats = [
            ['Feedback Alert Stats', 'Count'],
            ['Recipients', data['total_recipients']],
            ['Recipients who voted', data['voted']],
            ['Recipients who did not vote', data['displayed_but_not_voted']]
        ]

        content_width = letter[0] - 2*inch  # Width of the page minus margins
        question_table = Table(alert_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths
        question_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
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

        random_colors = random.sample(color_list, 2)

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
            plt.figure(figsize=(8, 6))
            plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=random_colors)
            plt.legend([option['option_text'] for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='medium')
            plt.axis('equal')
            plt.tight_layout()

            # Save chart to a BytesIO buffer
            image_buffer = io.BytesIO()
            plt.savefig(image_buffer, format='png')
            image_buffer.seek(0)
            plt.close()

            # Add the question box
            ques = "Question " + str(count + 1) + ": " + question['question_text']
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
            story.append(question_box)

            # Add the table for the options
            option_data = [['Option', 'Correct', 'Selected Count']]
            for option in question['options']:
                option_text = split_text(option['option_text'], 20)  # Split text to avoid stretching
                option_data.append([option_text, option['correct'], option['selected_count']])
            option_table = Table(option_data)
            option_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
            ]))

            # Create the shaded rectangle with chart and table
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
            story.append(Spacer(1, 10))  # Add space between rectangles

        # Build the PDF
        pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    except Exception as e:
        data = {
            "error": str(e),
            "line": str(e.__traceback__.tb_lineno)
        }
        raise Exception(data)

       

# color_list = [
#     '#352ba5','#004096','#13a6a6','#007680','67e9e9','#14c8c8','#4896ff','#006af9','#887dfd','5348ce'
# ]
# def generate_report(data, output_path):
#     try:
#         # Define logo path
#         logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm-logo.jpg')
#         if not os.path.isfile(logo_path):
#             raise FileNotFoundError(f"Logo file not found at {logo_path}")

#         # Create a PDF object
#         pdf = SimpleDocTemplate(output_path, pagesize=letter)
#         story = []
#         styles = getSampleStyleSheet()

#         # Header and Footer functions
#         def header_footer(canvas, doc):
#             width, height = letter

#             # Define margins for the top border
#             left_margin = 0.20 * inch
#             right_margin = 0.20 * inch
#             top_margin = 0.10 * inch  # Margin from the top
#             header_height = 0.75 * inch

#             # Calculate the width available for the top border
#             border_width = width - left_margin - right_margin

#             canvas.saveState()

#             # Draw top border with margins
#             canvas.setFillColor(HexColor('#264653'))  # Color for the top border
#             canvas.rect(left_margin, height - header_height - top_margin, border_width, header_height, stroke=0, fill=1)

#             title_text = "Feedback Alert Report"
#             canvas.setFillColor('white')
#             canvas.setFont('Helvetica-Bold', 16)  # Use the same font and size as in styles
#             canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

#             # Draw logo inside the top border
#             logo_width = 0.8 * inch
#             logo_height = 0.75 * inch
#             logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
#             header_logo = Image(logo_path, width=logo_width, height=logo_height)
#             header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border

#             # Footer
#             page_num_text = "Page %d" % (doc.page)
#             text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Page number font size
#             canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number

#             canvas.restoreState()

#         # Create a PageTemplate with the header/footer
#         frame = Frame(inch, inch, letter[0] - 2 * inch, letter[1] - 2 * inch, id='normal')
#         template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
#         pdf.addPageTemplates([template])

#         # Update font sizes in styles
#         styles['Heading3'].fontSize = 12
#         styles['Normal'].fontSize = 10

#         second_title = 'Alert Name: ' + data['name']
#         story.append(Paragraph(second_title, styles['Heading3']))
#         story.append(Spacer(1, 2))  # Increased spacing

#         simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
#         third_title = 'Sent Date: ' + simplified_date
#         story.append(Paragraph(third_title, styles['Heading3']))
#         story.append(Spacer(1, 5))  # Increased spacing

#         # Add the table for the questions
#         alert_stats = [
#             ['Feedback Alert Stats', 'Count'],
#             ['Recipients', data['total_recipients']],
#             ['Recipients who voted', data['voted']],
#             ['Recipients who did not vote', data['displayed_but_not_voted']]
#         ]

#         content_width = letter[0] - 2 * inch  # Width of the page minus margins
#         question_table = Table(alert_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths

#         question_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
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
        
#         random_colors = random.sample(color_list, 2)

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
#             plt.figure(figsize=(8, 6))
#             plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=random_colors)
#             plt.legend([option['option_text'] for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='medium')
#             plt.axis('equal')
#             plt.tight_layout()

#             # Save chart to a BytesIO buffer
#             image_buffer = io.BytesIO()
#             plt.savefig(image_buffer, format='png')
#             image_buffer.seek(0)
#             plt.close()

#             # Add the question box
#             ques = "Question " + str(count + 1) + ": " + question['question_text']
#             question_paragraph = Paragraph(ques, styles['Heading3'])
#             question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2 * inch])
#             question_box.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, -1), '#f2f0f5'),  # Color for the question box
#                 ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
#                 ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                 ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#                 ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
#                 ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
#                 ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#                 ('TOPPADDING', (0, 0), (-1, -1), 6),
#                 ('LEFTPADDING', (0, 0), (-1, -1), 6),
#                 ('RIGHTPADDING', (0, 0), (-1, -1), 6),
#                 ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#             ]))
#             story.append(question_box)

#             # Add the table for the options
#             option_data = [['Option', 'Correct', 'Selected Count']]
#             for option in question['options']:
#                 option_text = split_text(option['option_text'], 20)  # Split text to avoid stretching
#                 option_data.append([option_text, option['is_correct'], option['selected_count']])
#             option_table = Table(option_data)
#             option_table.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#                 ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                 ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#                 ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                 ('FONTSIZE', (0, 0), (-1, -1), 10),  # Smaller font size
#                 ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
#                 ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6'),
#                 ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
#             ]))

#             for row in range(1, len(option_data)):
#                 if row % 2 == 1:
#                     bg_color = None
#                 else:
#                     bg_color = '#f4f5f7'
#                 option_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

#             # Add chart and table to the story
#             chart_image = Image(image_buffer, width=letter[0] / 2.0, height=3.5 * inch)  # Reduced size
#             story.append(Table([[chart_image, option_table]], colWidths=[letter[0] / 2.0, letter[0] / 2.0], style=[
#                 ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
#             ]))
#             story.append(Spacer(1, 10))  # Reduced space

#         # Build the PDF
#         pdf.build(story)
#         print("PDF generated successfully.")
#     except Exception as e:
#         print(f"An error occurred: {e}")



    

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
    # Create a PDF object
    pdf = SimpleDocTemplate(output_path, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Add the title to the report
    title = 'Alert Report'
    title = Paragraph(title, styles['Title'])
    story.append(title)

    second_title = 'Alert Name: ' + data['name']
    second_title = Paragraph(second_title, styles['Heading3'])
    story.append(Spacer(1, 12))
    story.append(second_title)

    simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
    third_title = 'Sent Date: ' + simplified_date
    title = Paragraph(third_title, styles['Heading3'])
    story.append(title)
    story.append(Spacer(1, 12))

    # Add the table for the alert stats
    alert_stats = [['Alert Stats', 'Count']]
    alert_stats.append(['Recipients', data['total_recipients']])
    alert_stats.append(['Sent', data['sent']])
    alert_stats.append(['Received', data['received']])
    alert_stats.append(['Displayed', data['displayed']])
    alert_stats.append(['Acknowledged', data['acknowledged']])
    alert_stats.append(['Liked', data['liked']])
    alert_stats.append(['Not Received', data['not_received']])

    alert_stats_table = Table(alert_stats)
    alert_stats_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                                           ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                           ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                           ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                           ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                           ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
    story.append(alert_stats_table)
    story.append(Spacer(1, 12))

    # Build the PDF
    pdf.build(story)







# color_list = [
#     '#352ba5','#004096','#13a6a6','#007680','#67e9e9','#14c8c8','#4896ff','#006af9','#887dfd','#5348ce'
# ]


# def generate_rsvp_report(data, output_path):
#     try:
#         # Define logo path
#         logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm white.png')
#         if not os.path.isfile(logo_path):
#             raise FileNotFoundError(f"Logo file not found at {logo_path}")

#         # Create a PDF object
#         pdf = SimpleDocTemplate(output_path, pagesize=letter)
#         story = []
#         styles = getSampleStyleSheet()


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

#           title_text = "RSVP Report"
#           canvas.setFillColor('white')
#           canvas.setFont('Helvetica-Bold', 16)  # Use the same font and size as in styles
#           canvas.drawString(left_margin + 0.2 * inch, height - header_height - top_margin + 0.3 * inch, title_text)

#           # Draw logo inside the top border
#           logo_width = 0.8 * inch
#           logo_height = 0.75 * inch
#           logo_x_position = width - right_margin - logo_width  # Position logo to the extreme right
#           header_logo = Image(logo_path, width=logo_width, height=logo_height)
#           header_logo.drawOn(canvas, logo_x_position, height - header_height - top_margin + 0.02 * inch)  # Position logo within the border
          
#           # Footer
#           page_num_text = "Page %d" % (doc.page)
#           text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Page number font size
#           canvas.drawString((width - text_width) / 2.0, 0.75 * inch, page_num_text)  # Centered page number

#           canvas.restoreState()


#         # Create a PageTemplate with the header/footer
#         frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
#         template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
#         pdf.addPageTemplates([template])
#         styles['Heading3'].fontSize = 12
#         styles['Normal'].fontSize = 10

#         second_title = 'Alert Name: ' + data['name']
#         story.append(Paragraph(second_title, styles['Heading3']))
#         story.append(Spacer(1, 2))  # Increased spacing

#         simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
#         third_title = 'Sent Date: ' + simplified_date
#         story.append(Paragraph(third_title, styles['Heading3']))
#         story.append(Spacer(1, 5))  # Increased spacing

#         # Add the table for the stats
#         rsvp_stats = [
#             ['RSVP Stats', 'Count'],
#             ['Recipients', data['total_recipients']],
#             ['Sent', data['sent']],
#             ['Received', data['received']],
#             ['Displayed', data['displayed']],
#             ['Not Received', data['not_received']],
#             ['Voted', data['voted']],
#             ['Displayed but Not Voted', data['displayed_but_not_voted']],
#             ['Option 1', data['option_1']],
#             ['Option 1 Count', data['option_1_count']],
#             ['Option 2', data['option_2']],
#             ['Option 2 Count', data['option_2_count']],
#             ['Total Questions', data['total_question']],
#         ]

#         content_width = letter[0] - 2*inch  # Width of the page minus margins
#         stats_table = Table(rsvp_stats, colWidths=[content_width / 2.0] * 2)  # Adjust column widths

#         stats_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))

#         for row in range(1, len(rsvp_stats)):
#             if row % 2 == 1:
#                 bg_color = None
#             else:
#                 bg_color = '#f4f5f7'
#             stats_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))

#         story.append(stats_table)
#         story.append(Spacer(1, 20))  # Reduced space

#         # Generate chart for the two options
#         random_colors = random.sample(color_list, 2)  # Pick 2 random colors

#         plt.figure(figsize=(8,6))  # Adjusted chart size for better quality
#         plt.pie([data['option_1_count'], data['option_2_count']], 
#                 autopct='%1.1f%%', textprops={'fontsize': 25}, colors=random_colors)
#         plt.legend([data['option_1'], data['option_2']], 
#                    loc='center left', bbox_to_anchor=(1, 0.5), fontsize=35)  # Increased legend font size
#         plt.axis('equal')
#         plt.tight_layout()

#         # Save chart to a BytesIO buffer
#         image_buffer = io.BytesIO()
#         plt.savefig(image_buffer, format='png')
#         image_buffer.seek(0)
#         plt.close()

#         # Create a table for the option details
#         option_data = [['Option', 'Count']]
#         option_data.append([data['option_1'], data['option_1_count']])
#         option_data.append([data['option_2'], data['option_2_count']])
#         option_table = Table(option_data)
#         option_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))

#         # Create the question paragraph with a shaded box
#         ques = "RSVP Question: " + data['question_1_text']
#         question_paragraph = Paragraph(ques, styles['Heading3'])
#         question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
#         question_box.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, -1), '#f2f0f5'),  # Color for the question box
#             ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#             ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
#             ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size
#             ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#             ('TOPPADDING', (0, 0), (-1, -1), 6),
#             ('LEFTPADDING', (0, 0), (-1, -1), 6),
#             ('RIGHTPADDING', (0, 0), (-1, -1), 6),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))

#         # Dimensions for shaded rectangle
#         content_width = letter[0] - 2*inch
#         content_height = 2.5*inch  # Maintain height for rectangle

#         # Create the shaded rectangle with chart and table
#         shaded_rectangle = Table([
#             [Image(image_buffer, width=content_width / 2, height=content_height), option_table]
#         ])

#         shaded_rectangle.setStyle(TableStyle([
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))
#         for row in range(1, len(option_data)):
#             if row % 2 == 1:
#                 bg_color = None
#             else:
#                 bg_color = '#f4f5f7'
#             option_table.setStyle(TableStyle([('BACKGROUND', (0, row), (-1, row), bg_color)]))
#         story.append(question_box)
#         story.append(shaded_rectangle)

#         # Build the PDF
#         # Add footer with created date
#         created_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z')
#         created_date_str = created_date.strftime('%B %d, %Y - %I:%M %p')
#         footer_text = f"Report generated on {created_date_str}"
#         footer_paragraph = Paragraph(footer_text, styles['Normal'])
#         story.append(Spacer(1, 50))  # Increased space before footer
#         story.append(footer_paragraph)

#         # Build the PDF
#         pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
#         print(f'Report generated successfully: {output_path}')

#     except Exception as e:
#         print(f'Error generating report: {e}')





# Define a list of colors for charts
color_list = [
    '#352ba5', '#004096', '#13a6a6', '#007680', '#67e9e9', '#14c8c8', '#4896ff', '#006af9', '#887dfd', '#5348ce'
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
            header_height = 0.75 * inch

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
            page_num_text = "Page %d" % doc.page
            text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Page number font size
            canvas.drawString((width - text_width) / 2.0, 0.75 * inch, page_num_text)  # Centered page number

            canvas.restoreState()

        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2 * inch, letter[1] - 2 * inch - 0.75 * inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])

        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        second_title = 'Alert Name: ' + data['name']
        story.append(Paragraph(second_title, styles['Heading3']))
        story.append(Spacer(1, 2))  # Increased spacing

        simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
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

        content_width = letter[0] - 2 * inch  # Width of the page minus margins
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

        plt.figure(figsize=(8, 6))  # Adjusted chart size for better quality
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
        question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2 * inch])
        question_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), '#f2f0f5'),  # Color for the question box
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSize', (0, 0), (-1, -1), 10),  # Smaller font size for the question box
            ('LEFTPADDING', (0, 0), (-1, -1), 12),  # Smaller padding
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),  # Smaller padding
            ('TOPPADDING', (0, 0), (-1, -1), 12),  # Smaller padding
        ]))

        shaded_box = Table([[Image(image_buffer), option_table]], colWidths=[content_width / 2.0] * 2)
        shaded_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightblue),
            ('INNERGRID', (0, 0), (-1, -1), 1, colors.white),
            ('BOX', (0, 0), (-1, -1), 1, colors.white),
        ]))

        story.append(question_box)
        story.append(shaded_box)

        # Build the PDF
        pdf.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    except Exception as e:
        print(f"Error generating report: {e}")

