import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import datetime
import io


def generate_report(data, output_path):
    try:
      #generate a pdf report to display the data
      # make a table for the data and below that table 
      #make a box for every question in that box make a chart of the options
      #on on right side of that chart make a table for all options of that question

      # Create a PDF object
      pdf = SimpleDocTemplate(output_path, pagesize=letter)
      story = []
      styles = getSampleStyleSheet()

      # Add the title to the report
      title='Feedback Alert Report'
      title = Paragraph(title, styles['Title'])
      story.append(title)


      second_title='Alert Name: '+data['name']
      second_title = Paragraph(second_title, styles['Heading3'])
      story.append(Spacer(1, 12))
      story.append(second_title)

      
      simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
      third_title='Sent Date: '+simplified_date
      title = Paragraph(third_title, styles['Heading3'])
      # center the title
      story.append(title)
      story.append(Spacer(1, 12))


      # Add the table for the questions
      alert_stats = [['Feeback Alert Stats', 'Count']]
      alert_stats.append(['Recipients', data['total_recipients']])
      alert_stats.append(['Recipients who voted', data['voted']])
      alert_stats.append(['Recipients who did not vote', data['displayed_but_not_voted']])


      
      question_table = Table(alert_stats)
      question_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                                          ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                          ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                          ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                          ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                          ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
      story.append(question_table)
      story.append(Spacer(1, 12))


      custom_colors=[
          '#264653',
        '#287271',
        '#2a9d8f',
        '#8ab17d',
        '#babb74',
        '#e9c46a',
        '#efb366',
        '#f4a261',
        '#ee8959',
        '#e76f51'
      ]

      # Add the charts and tables for the questions
      for count,question in enumerate(data['questions']):
          # Create a chart for the question
          plt.figure(figsize=(8, 6))
          plt.pie([option['selected_count'] for option in question['options']], autopct='%1.1f%%',textprops={'fontsize': 24}, colors=custom_colors)
          plt.legend([option['option_text'] for option in question['options']], loc='center left', bbox_to_anchor=(1, 0.5), fontsize='x-large')
          plt.subplots_adjust(left=0.1, right=0.7)
          plt.axis('equal')
          plt.tight_layout()
          plt.savefig('chart.png')
          image_buffer=io.BytesIO()
          plt.savefig(image_buffer, format='png')
          image_buffer.seek(0)
          plt.close()

          # Add the chart to the report
          ques="Question "+str(count+1)+": "+question['question_text']
          story.append(Paragraph(ques, styles['Heading3']))
          
          story.append(Spacer(1, 12))

          # Add the table for the options
          option_data = [['Option', 'Correct', 'Selected Count']]
          for option in question['options']:
              
              option_data.append([option['option_text'], option['correct'], option['selected_count']])
          option_table = Table(option_data)
          option_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                                              ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                              ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                              ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                              ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                              ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
          
          # story.append(Image('chart.png', 300, 300))
          # story.append(option_table)
          #add image and table in horizontal line
          # makeimage for 8 by 6 ratio
          # image=Image(image_buffer, 150, 150)
          image=Image(image_buffer, 8*25, 6*25)
          data = [[image, option_table]]
          table = Table(data)
          #table inside align center, center
          table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                    ('VALIGN', (0, 0), (-1, -1), 'CENTER')]))
          story.append(table)
          story.append(PageBreak())

      # Build the PDF
      pdf.build(story)
    except Exception as e:
        data={
            "error":str(e),
            "line":str(e.__traceback__.tb_lineno)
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
#     # Create a PDF object
#     pdf = SimpleDocTemplate(output_path, pagesize=letter)
#     story = []
#     styles = getSampleStyleSheet()

#     # Add the title to the report
#     title = 'RSVP Report'
#     story.append(Paragraph(title, styles['Title']))

#     second_title = 'Alert Name: ' + data['name']
#     story.append(Paragraph(second_title, styles['Heading3']))
#     story.append(Spacer(1, 12))

#     simplified_date = datetime.strptime(data['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
#     third_title = 'Sent Date: ' + simplified_date
#     story.append(Paragraph(third_title, styles['Heading3']))
#     story.append(Spacer(1, 12))

#     # Add the table for the stats
#     rsvp_stats = [
#         ['RSVP Stats', 'Count'],
#         ['Recipients', data['total_recipients']],
#         ['Sent', data['sent']],
#         ['Received', data['received']],
#         ['Displayed', data['displayed']],
#         ['Not Received', data['not_received']],
#         ['Voted', data['voted']],
#         ['Displayed but Not Voted', data['displayed_but_not_voted']],
#         ['Option 1', data['option_1']],
#         ['Option 1 Count', data['option_1_count']],
#         ['Option 2', data['option_2']],
#         ['Option 2 Count', data['option_2_count']],
#         ['Total Questions', data['total_question']],
#     ]

#     stats_table = Table(rsvp_stats)
#     stats_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
#                                      ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                                      ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#                                      ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                                      ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#                                      ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
#     story.append(stats_table)
#     story.append(Spacer(1, 12))

#     # Build the PDF
#     pdf.build(story)





def generate_rsvp_report(data, output_path):
    try:
        # Define a function to handle NaN values
        def safe_int(value):
            if isinstance(value, (int, float)) and not np.isnan(value):
                return int(value)
            return 0

        def safe_str(value):
            if isinstance(value, str) and value.strip():
                return value.strip()
            return 'N/A'

        # Ensure all necessary fields are present and valid
        data_to_send = {
            'total_recipients': safe_int(data.get('total_recipients')),
            'sent': safe_int(data.get('sent')),
            'received': safe_int(data.get('received')),
            'displayed': safe_int(data.get('displayed')),
            'not_received': safe_int(data.get('not_received')),
            'voted': safe_int(data.get('voted')),
            'displayed_but_not_voted': safe_int(data.get('displayed_but_not_voted')),
            'option_1_count': safe_int(data.get('option_1_count')),
            'option_2_count': safe_int(data.get('option_2_count')),
            'total_question': safe_int(data.get('total_question')),
            'question_1_text': safe_str(data.get('question_1_text')),
            'option_1': safe_str(data.get('option_1')),
            'option_2': safe_str(data.get('option_2')),
            'name': safe_str(data.get('name')),
            'id': safe_int(data.get('id')),
            'created_date': safe_str(data.get('created_date'))
        }

        # Create a PDF object
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Add the title to the report
        title = 'RSVP Report'
        story.append(Paragraph(title, styles['Title']))

        second_title = f'Alert Name: {data_to_send["name"]}'
        story.append(Paragraph(second_title, styles['Heading3']))
        story.append(Spacer(1, 12))

        try:
            simplified_date = datetime.strptime(data_to_send['created_date'], '%Y-%m-%dT%H:%M:%S.%f%z').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            simplified_date = data_to_send['created_date']
        third_title = f'Sent Date: {simplified_date}'
        story.append(Paragraph(third_title, styles['Heading3']))
        story.append(Spacer(1, 12))

        # Add the table for the stats
        rsvp_stats = [
            ['RSVP Stats', 'Count'],
            ['Recipients', data_to_send['total_recipients']],
            ['Sent', data_to_send['sent']],
            ['Received', data_to_send['received']],
            ['Displayed', data_to_send['displayed']],
            ['Not Received', data_to_send['not_received']],
            ['Voted', data_to_send['voted']],
            ['Displayed but Not Voted', data_to_send['displayed_but_not_voted']],
            ['Option 1', data_to_send['option_1']],
            ['Option 1 Count', data_to_send['option_1_count']],
            ['Option 2', data_to_send['option_2']],
            ['Option 2 Count', data_to_send['option_2_count']],
            ['Total Questions', data_to_send['total_question']],
        ]

        stats_table = Table(rsvp_stats)
        stats_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                                         ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                         ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                         ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                         ('GRID', (0, 0), (-1, -1), 1, colors.black)]))
        story.append(stats_table)
        story.append(Spacer(1, 12))

        # Generate chart for the two options
        custom_colors = ['#264653', '#2a9d8f']  # Adjust colors for the two options

        plt.figure(figsize=(8, 6))
        plt.pie([data_to_send['option_1_count'], data_to_send['option_2_count']], 
                autopct='%1.1f%%', textprops={'fontsize': 24}, colors=custom_colors)
        plt.legend([data_to_send['option_1'], data_to_send['option_2']], 
                   loc='center left', bbox_to_anchor=(1, 0.5), fontsize='x-large')
        plt.subplots_adjust(left=0.1, right=0.7)
        plt.axis('equal')
        plt.tight_layout()

        # Save chart to a BytesIO buffer
        image_buffer = io.BytesIO()
        plt.savefig(image_buffer, format='png')
        image_buffer.seek(0)
        plt.close()

        # Add the chart and table for the options
        ques = "RSVP Question: " + data_to_send['question_1_text']
        story.append(Paragraph(ques, styles['Heading3']))
        story.append(Spacer(1, 12))

        # Create a table for the option details
        option_data = [['Option', 'Count']]
        option_data.append([data_to_send['option_1'], data_to_send['option_1_count']])
        option_data.append([data_to_send['option_2'], data_to_send['option_2_count']])
        option_table = Table(option_data)
        option_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                                          ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                                          ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                          ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                          ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                          ('GRID', (0, 0), (-1, -1), 1, colors.black)]))

        image = Image(image_buffer, 8*25, 6*25)
        data_table = [[image, option_table]]
        table = Table(data_table)
        table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                                  ('VALIGN', (0, 0), (-1, -1), 'CENTER')]))
        story.append(table)
        story.append(PageBreak())

        # Build the PDF
        pdf.build(story)

    except Exception as e:
        error_data = {
            "error": str(e),
            "line": str(e.__traceback__.tb_lineno)
        }
        raise Exception(error_data)
