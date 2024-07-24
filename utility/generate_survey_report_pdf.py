# import reportlab as rl


# def generate_survey_report_pdf(data):
#     #sample data
# #     {
# #     "total_recipients": 1,
# #     "sent": 0,
# #     "recieved": 0,
# #     "displayed": 1,
# #     "not_recieved": 0,
# #     "voted": 1,
# #     "displayed_but_not_voted": 0,
# #     "total_question": 7,
# #     "questions": [
# #       {
# #         "question_text": "ques ",
# #         "options": [
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 1
# #           },
# #           {
# #             "option_text": "vaalue",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "vlaue",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "vaallue",
# #             "correct": false,
# #             "selected_count": 0
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "ques 2",
# #         "options": [
# #           {
# #             "option_text": "quest ",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "uest",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "ques",
# #             "correct": true,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "qures",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "qwer",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "dsfds",
# #             "correct": false,
# #             "selected_count": 1
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "ques 3",
# #         "options": [
# #           {
# #             "option_text": "value ",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value ",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 1
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "ques",
# #         "options": [
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 1
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 0
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "quest ",
# #         "options": [
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 1
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 0
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "Ques",
# #         "options": [
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 1
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           }
# #         ]
# #       },
# #       {
# #         "question_text": "quest",
# #         "options": [
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 0
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": false,
# #             "selected_count": 1
# #           },
# #           {
# #             "option_text": "value",
# #             "correct": true,
# #             "selected_count": 0
# #           }
# #         ]
# #       }
# #     ],
# #     "name": "quiz 1"
# #   }

#     doc=rl.platypus.SimpleDocTemplate("



