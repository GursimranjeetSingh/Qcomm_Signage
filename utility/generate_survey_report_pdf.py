import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,PageBreak,Frame, PageTemplate
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import datetime
import io
from alerts.settings import BASE_DIR
import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch





# def generate_report(data, output_path):
#     try:
#       #generate a pdf report to display the data
#       # make a table for the data and below that table 
#       #make a box for every question in that box make a chart of the options
#       #on on right side of that chart make a table for all options of that question

#       # Create a PDF object
#       pdf = SimpleDocTemplate(output_path, pagesize=letter)
#       story = []
#       styles = getSampleStyleSheet()

#       # Add the title to the report
#       title='Feedback Alert Report'
#       title = Paragraph(title, styles['Title'])
#       story.append(title)


#       second_title='Alert Name: '+data['name']
#       second_title = Paragraph(second_title, styles['Heading3'])
#       story.append(Spacer(1, 12))
#       story.append(second_title)

      
#       simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
#       third_title='Sent Date: '+simplified_date
#       title = Paragraph(third_title, styles['Heading3'])
#       # center the title
#       story.append(title)
#       story.append(Spacer(1, 12))


#       # Add the table for the questions
#       alert_stats = [['Feeback Alert Stats', 'Count']]
#       alert_stats.append(['Recipients', data['total_recipients']])
#       alert_stats.append(['Recipients who voted', data['voted']])
#       alert_stats.append(['Recipients who did not vote', data['displayed_but_not_voted']])


      
#       question_table = Table(alert_stats)
#       question_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
#                                           ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                                           ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                                           ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                                           ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#                                           ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
#       story.append(question_table)
#       story.append(Spacer(1, 12))


#       custom_colors=[
#           '#264653',
#         '#287271',
#         '#2a9d8f',
#         '#8ab17d',
#         '#babb74',
#         '#e9c46a',
#         '#efb366',
#         '#f4a261',
#         '#ee8959',
#         '#e76f51'
#       ]

#       # Add the charts and tables for the questions
#       for count,question in enumerate(data['questions']):
#           # Create a chart for the question
#           plt.figure(figsize=(8, 6))
#           plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%',textprops={'fontsize': 24}, colors=custom_colors)
#           plt.legend([option['option_text'] for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='x-large')
#           plt.subplots_adjust(left=0.1, right=0.7)
#           plt.axis('equal')
#           plt.tight_layout()
#           plt.savefig('chart.png')
#           image_buffer=io.BytesIO()
#           plt.savefig(image_buffer, format='png')
#           image_buffer.seek(0)
#           plt.close()

#           # Add the chart to the report
#           ques="Question "+str(count+1)+": "+question['question_text']
#           story.append(Paragraph(ques, styles['Heading3']))
          
#           story.append(Spacer(1, 12))

#           # Add the table for the options
#           option_data = [['Option', 'Correct', 'Selected Count']]
#           for option in question['options']:
              
#               option_data.append([option['option_text'], option['correct'], option['selected_count']])
#           option_table = Table(option_data)
#           option_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
#                                               ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                                               ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                                               ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                                               ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#                                               ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
          
#           # story.append(Image('chart.png', 300, 300))
#           # story.append(option_table)
#           #add image and table in horizontal line
#           # makeimage for 8 by 6 ratio
#           # image=Image(image_buffer, 150, 150)
#           image=Image(image_buffer, 8*25, 6*25)
#           data = [[image, option_table]]
#           table = Table(data)
#           #table inside align center, center
#           table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                                     ('VALIGN', (0, 0), (-1, -1), 'CENTER')]))
#           story.append(table)
#           story.append(PageBreak())

#       # Build the PDF
#       pdf.build(story)
#     except Exception as e:
#         data={
#             "error":str(e),
#             "line":str(e.__traceback__.tb_lineno)
#         }
#         raise Exception(data)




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
#             canvas.saveState()
#             width, height = letter
#             # Header
#             header_logo = Image(logo_path, width=0.8*inch, height=0.75*inch)  # Reduced logo size
#             header_logo.drawOn(canvas, width - 1.25*inch - 0.5*inch, height - 0.75*inch)  # Positioned logo on the right

#             # Footer
#             page_num_text = "Page %d" % (doc.page)
#             text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Smaller font size
#             canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number
#             canvas.restoreState()

#         # Create a PageTemplate with the header/footer
#         frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
#         template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
#         pdf.addPageTemplates([template])

#         # Update font sizes in styles
#         styles['Title'].fontSize = 16
#         styles['Heading3'].fontSize = 12
#         styles['Normal'].fontSize = 10

#         # Add the title to the report
#         title = 'Feedback Alert Report'
#         story.append(Paragraph(title, styles['Title']))
#         story.append(Spacer(1, 10))  # Increased spacing

#         second_title = 'Alert Name: ' + data['name']
#         story.append(Paragraph(second_title, styles['Heading3']))
#         story.append(Spacer(1, 5))  # Increased spacing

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

#         question_table = Table(alert_stats)
#         question_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))
#         story.append(question_table)
#         story.append(Spacer(1, 10))  # Reduced space

#         custom_colors = [
#             '#264653', '#287271', '#2a9d8f', '#8ab17d', '#babb74',
#             '#e9c46a', '#efb366', '#f4a261', '#ee8959', '#e76f51'
#         ]

#         # Add the charts and tables for the questions
#         for count, question in enumerate(data['questions']):
#             # Create a chart for the question
#             plt.figure(figsize=(8, 6))
#             plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=custom_colors)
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
#             question_box = Table([[question_paragraph]], colWidths=[letter[0] - 2*inch])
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
#             # story.append(Spacer(1, 10))

#             # Add the table for the options
#             option_data = [['Option', 'Correct', 'Selected Count']]
#             for option in question['options']:
#                 option_data.append([option['option_text'], option['correct'], option['selected_count']])
#             option_table = Table(option_data)
#             option_table.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#                 ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                 ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                 ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                 ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#                 ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#             ]))

#             # Create the shaded rectangle with chart and table
#             content_width = letter[0] - 2*inch
#             content_height = 2.5*inch  # Maintain height for rectangle

#             shaded_rectangle = Table([
#                 [Image(image_buffer, 8*25, 6*25), option_table]
#             ], colWidths=[content_width / 2] * 2, rowHeights=[content_height])

#             shaded_rectangle.setStyle(TableStyle([
#                 ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                 ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
#                 ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#             ]))

#             # Add shaded rectangle and page break
#             story.append(shaded_rectangle)
#             story.append(PageBreak())

#         # Build the PDF
#         pdf.build(story)

#     except Exception as e:
#         data = {
#             "error": str(e),
#             "line": str(e.__traceback__.tb_lineno)
#         }
#         raise Exception(data)

def generate_report(data, output_path):
    try:
        # Define logo path
        logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm-logo.jpg')
        if not os.path.isfile(logo_path):
            raise FileNotFoundError(f"Logo file not found at {logo_path}")

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Header and Footer functions
        def header_footer(canvas, doc):
            canvas.saveState()
            width, height = letter
            # Header
            header_logo = Image(logo_path, width=0.8*inch, height=0.75*inch)  # Reduced logo size
            header_logo.drawOn(canvas, width - 1.25*inch - 0.5*inch, height - 0.75*inch)  # Positioned logo on the right

            # Footer
            page_num_text = "Page %d" % (doc.page)
            text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Smaller font size
            canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number
            canvas.restoreState()

        # Create a PageTemplate with the header/footer
        frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
        template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
        pdf.addPageTemplates([template])

        # Update font sizes in styles
        styles['Title'].fontSize = 16
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        # Add the title to the report
        title = 'Feedback Alert Report'
        story.append(Paragraph(title, styles['Title']))
        story.append(Spacer(1, 10))  # Increased spacing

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

        question_table = Table(alert_stats)
        question_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))
        story.append(question_table)
        story.append(Spacer(1, 10))  # Reduced space

        custom_colors = [
            '#264653', '#287271', '#2a9d8f', '#8ab17d', '#babb74',
            '#e9c46a', '#efb366', '#f4a261', '#ee8959', '#e76f51'
        ]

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
            plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%', textprops={'fontsize': 20}, colors=custom_colors)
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

            shaded_rectangle = Table([
                [Image(image_buffer, 8*25, 6*25), option_table]
            ], colWidths=[content_width / 2] * 2, rowHeights=[content_height])

            shaded_rectangle.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
                ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
            ]))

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






# def generate_rsvp_report(data, output_path):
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
#             canvas.saveState()
#             width, height = letter
#             # Header
#             header_logo = Image(logo_path, width=0.8*inch, height=0.75*inch)  # Reduced logo size
#             header_logo.drawOn(canvas, width - 1.25*inch - 0.5*inch, height - 0.75*inch)  # Positioned logo on the right

#             # Footer
#             page_num_text = "Page %d" % (doc.page)
#             text_width = canvas.stringWidth(page_num_text, 'Helvetica', 8)  # Smaller font size
#             canvas.drawString((width - text_width) / 2, 0.75 * inch, page_num_text)  # Centered page number
#             canvas.restoreState()

#         # Create a PageTemplate with the header/footer
#         frame = Frame(inch, inch, letter[0] - 2*inch, letter[1] - 2*inch, id='normal')
#         template = PageTemplate(id='header_footer', frames=[frame], onPage=header_footer)
#         pdf.addPageTemplates([template])

#         # Update font sizes in styles
#         styles['Title'].fontSize = 16
#         styles['Heading3'].fontSize = 12
#         styles['Normal'].fontSize = 10

#         # Add the title to the report
#         title = 'RSVP Report'
#         story.append(Paragraph(title, styles['Title']))
#         story.append(Spacer(1, 10))  # Increased spacing

#         second_title = 'Alert Name: ' + data['name']
#         story.append(Paragraph(second_title, styles['Heading3']))
#         story.append(Spacer(1, 5))  # Increased spacing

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

#         stats_table = Table(rsvp_stats)
#         stats_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))
#         story.append(stats_table)
#         story.append(Spacer(1, 10))  # Reduced space

#         # Generate chart for the two options
#         custom_colors = ['#264653', '#2a9d8f']  # Adjust colors for the two options

#         plt.figure(figsize=(8,6))  # Adjusted chart size for better quality
#         plt.pie([data['option_1_count'], data['option_2_count']], 
#                 autopct='%1.1f%%', textprops={'fontsize': 25}, colors=custom_colors)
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
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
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
#         ], colWidths=[content_width / 2] * 2, rowHeights=[content_height])

#         shaded_rectangle.setStyle(TableStyle([
#             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#             ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
#             ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
#         ]))

#         # Add question box, shaded rectangle, and page break
#         story.append(question_box)
#         story.append(shaded_rectangle)
#         story.append(PageBreak())

#         # Build the PDF
#         pdf.build(story)

#     except Exception as e:
#         error_data = {
#             "error": str(e),
#             "line": str(e.__traceback__.tb_lineno)
#         }
#         raise Exception(error_data)





def generate_rsvp_report(data, output_path):
    try:
        # Define logo path
        logo_path = os.path.join(BASE_DIR, 'media', 'alerts', 'qcomm-logo.jpg')
        if not os.path.isfile(logo_path):
            raise FileNotFoundError(f"Logo file not found at {logo_path}")

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        def draw_watermark(canvas, width, height):
            canvas.saveState()
            canvas.setFont('Helvetica', 100)  # Increase font size for visibility
            canvas.setFillColor('#f2f0f5')  # Light color for watermark
            watermark_text = "QCOMM"
            text_width = canvas.stringWidth(watermark_text, 'Helvetica', 100)
            text_height = 100  # Approximate height of the watermark text

            # Diagonal watermark
            angle = 45  # Angle of rotation
            canvas.translate(width / 2, height / 2)  # Move origin to center
            canvas.rotate(angle)  # Rotate canvas

            # Position watermark centrally
            x_center = -text_width / 2
            y_center = -text_height / 2
            canvas.drawString(x_center, y_center, watermark_text)

            # Position watermark in the top-left corner
            x_top_left = width / 4 - text_width / 2
            y_top_left = height / 4 - text_height / 2
            canvas.saveState()
            canvas.rotate(angle)  # Rotate canvas
            canvas.drawString(x_top_left, y_top_left, watermark_text)
            canvas.restoreState()

            canvas.restoreState()



        # Header and Footer functions
        def header_footer(canvas, doc):
            width, height = letter
            # Draw watermark
            draw_watermark(canvas, width, height)
            
            canvas.saveState()
            # Header
            header_logo = Image(logo_path, width=0.8*inch, height=0.75*inch)  # Reduced logo size
            header_logo.drawOn(canvas, width - 1.25*inch - 0.5*inch, height - 0.75*inch)  # Positioned logo on the right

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
        styles['Title'].fontSize = 16
        styles['Heading3'].fontSize = 12
        styles['Normal'].fontSize = 10

        # Add the title to the report
        title = 'RSVP Report'
        story.append(Paragraph(title, styles['Title']))
        story.append(Spacer(1, 10))  # Increased spacing

        second_title = 'Alert Name: ' + data['name']
        story.append(Paragraph(second_title, styles['Heading3']))
        story.append(Spacer(1, 5))  # Increased spacing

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

        stats_table = Table(rsvp_stats)
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#f2f0f5'),  # Color for headings
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 10))  # Reduced space

        # Generate chart for the two options
        custom_colors = ['#264653', '#2a9d8f']  # Adjust colors for the two options

        plt.figure(figsize=(8,6))  # Adjusted chart size for better quality
        plt.pie([data['option_1_count'], data['option_2_count']], 
                autopct='%1.1f%%', textprops={'fontsize': 25}, colors=custom_colors)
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
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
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
        ], colWidths=[content_width / 2] * 2, rowHeights=[content_height])

        shaded_rectangle.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'CENTER'),  # Center content vertically
            ('GRID', (0, 0), (-1, -1), 1, '#d6d6d6')
        ]))

        story.append(question_box)
        story.append(Spacer(1, 12))  # Reduced space
        story.append(shaded_rectangle)

        # Build the PDF
        pdf.build(story)
        print(f'Report generated successfully: {output_path}')

    except Exception as e:
        print(f'Error generating report: {e}')
