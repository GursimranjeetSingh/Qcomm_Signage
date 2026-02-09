# import sys
# def generate_survey_html(data,skin,uri):
#     try:
    
#         if data['fullscreen_or_size']=='fullscreen':
#             height='100%'
#             width='100%'
#         else:
#             height=data['height']+'px'
#             width=data['width']+'px'

#         height='100%'
#         width='100%'

#         questions=data['questions']
#         questions=questions.encode('unicode_escape').decode()
#         if data['text_align']=='left':
#             html=''
#         else:
#             html='''
#             <style>
#             .right_text{
#                 text-align: right;
#                 justify-content: end;
#                 flex-direction: row-reverse;
#             }
#             </style>

#             '''
#         html=html+'''
#         <style>
#             @import url(http://fonts.cdnfonts.com/css/dubai);

#             body{
#             font-family: 'Dubai-Bold', sans-serif !important;
#             }
#             body{
#                 margin : 0px;
#             }
#                 .close {
#             font-size: 30px;
#             font-weight: 300;
#             display: inline-block;
#             transform: rotate(45deg);

#             }
#             .value {
#             text-align: center;
#             font-weight: bold;
#             font-size: 2em;
#             }
#             input[type="range"] {
#             display: block;
#             -webkit-appearance: none;
#             background-color: #bdc3c7;
#             width: 300px;
#             height: 5px;
#             border-radius: 5px;
#             margin: 0 auto;
#             outline: 0;
#             }
#             input[type="range"]::-webkit-slider-thumb {
#             -webkit-appearance: none;
#             background-color: #036b17;
#             width: 30px;
#             height: 30px;
#             border-radius: 50%;
#             border: 2px solid white;
#             cursor: pointer;
#             transition: 0.3s ease-in-out;
#             }
#             ​ input[type="range"]::-webkit-slider-thumb:hover {
#             background-color: white;
#             border: 2px solid #036b17;
#             }
#             input[type="range"]::-webkit-slider-thumb:active {
#             transform: scale(1.6);
#             }

#             #body-div::-webkit-scrollbar-track
#             {
#                 -webkit-box-shadow: inset 0 0 6px rgba(0,0,0,0.3);
#                 border-radius: 10px;
#                 background-color: #F5F5F5;
#             }

#             #body-div::-webkit-scrollbar
#             {
#                 width: 6px;
#                 background-color: #F5F5F5;
#             }

#             #body-div::-webkit-scrollbar-thumb
#             {
#                 border-radius: 10px;
#                 -webkit-box-shadow: inset 0 0 6px rgba(0,0,0,.3);
#                 background-color: #555;
#             }

#             </style>
#             <div style="display:flex; background: '''+skin['alert_background_color'] +'''; flex-direction: column; height: '''+str(height)+'''; width:'''+str(width)+'''; box-shadow: 0 0 0 '''+str(skin['border_thickness'])+'''px '''+skin['border_color']+''' inset">
#                 <div style="flex:1; display:flex; flex-direction: column; padding: '''+str(skin['border_thickness'])+'''px;">
#                     <div style="display:flex;  -webkit-app-region: drag; ">'''
#         # if skin['team_image_boolean']:
#         # html+=f'''
#         #     <div style="display:flex; align-items:center; padding: 0.5vw; background:{skin['header_background_color']}; justify-content: space-between; flex:1;">
#         #     '''
#         if skin['team_image_align']=='1':
#             html+=f'''
#             <div style="display:flex; align-items:center; padding: 0.5vw; background:{skin['header_background_color']}; justify-content: space-between; flex:1;">
#                 <image src="{skin['team_image']}" style="max-width:15rem; max-height:3rem; object-fit: contain;">
#                 <h2 title="{skin['header_custom_message']}" style="text-align: center; -webkit-app-region: no-drag; overflow: hidden; width: 50vw; white-space: nowrap; text-overflow: ellipsis; font-size: 1.3rem; margin:0px; color:{skin['header_text_color']};">{skin['header_custom_message']}</h2>
#                 <div style="top:10; right:10; margin-right:10px;">
                    
#                 </div>
#             </div>
#             '''

#         elif skin['team_image_align']=='2':
#             #align image and text in center and cross button on right
#             html+=f'''
#             <div style="display:flex; align-items:center; padding: 0.5vw; background:{skin['header_background_color']}; justify-content: center; flex:1; flex-direction: column;">
#                 <image src="{skin['team_image']}" style="max-width:15rem; max-height:3rem; object-fit: contain;">
#                 <h2 title="{skin['header_custom_message']}" style="text-align: center; -webkit-app-region: no-drag; overflow: hidden; width: 50vw; white-space: nowrap; text-overflow: ellipsis; font-size: 1.3rem; margin:0px; color:{skin['header_text_color']};">{skin['header_custom_message']}</h2>
#                 <div style="position: fixed; top:10; right:10; margin-right:10px;">
                    
#                 </div>
#             </div>
#             '''

#         elif skin['team_image_align']=='3':
#             #align image and text in left and cross button on right
#             html+=f'''
#             <div style="display:flex; align-items:center; padding: 0.5vw; background:{skin['header_background_color']}; justify-content: space-between; flex:1;">
#                 <div style="top:10; left:10; margin-left:10px;">

#                 </div>
#                 <h2 title="{skin['header_custom_message']}" style="text-align: center; -webkit-app-region: no-drag; overflow: hidden; width: 50vw; white-space: nowrap; text-overflow: ellipsis; font-size: 1.3rem; margin:0px; color:{skin['header_text_color']};">{skin['header_custom_message']}</h2>
#                 <image src="{skin['team_image']}" style="max-width:15rem; max-height:3rem; object-fit: contain;">
#             </div>
#             '''

#                     # This is cross button replace it on top 
#                     # <span style="cursor: pointer;" onclick="close_alert()" class="close">+</span>




#         # else:
#         #     html+='''
#         #     <div style="display:flex; height:68px; justify-content: '''+skin['team_image_align']+'''; flex:1;">
#         #     '''

#         # if data['allow_to_close']=='true' or data['allow_to_close']==True:
#         #     html+='''
#         #     <div style="position: fixed; top:10; right:10; margin-right:10px;">
#         #                     <span style="cursor: pointer;" onclick="close_alert()" class="close">+</span>
#         #                 </div>
#         #                 </div>
#         #     '''
#         else:
#             html+='''
#             <div style="top:10; right:10; margin-right:10px;">
                            
#             </div>
#             </div>
#             '''


#         html+='''              
#                     </div>
                    
#                     <div class="right_text" style="margin:5px;  display:flex; justify-content: space-between; -webkit-app-region: drag;">
#             '''

#         html+='''
                        
#                     <h2 style="font-size:1.5rem; margin: 0px;"> '''+data['title']+'''</h2>
#                     </div>
#                     <div class="right_text" id="body-div"  style="background: '''+ skin['alert_background_color'] +'''; padding:5px; flex: 1 1 0; min-height:0; overflow-y: auto;">
                        
                    
#                 </div>'''

#         if skin['show_footer_logo']:
#             if skin['footer_background_image']:
#                 iage_tag=f'''<image src="{skin['footer_background_image']}" style="max-width: 15rem;max-height: 3rem;">'''
#             else:
#                 iage_tag=''
#             html+='''
#                 <div style="padding: 5px; margin:5px; padding-top:0px; margin-top:0px; background-image: url("'''+ skin['footer_image'] +'''");  align-items: center; display: flex; justify-content : space-between; background-color:'''+skin['footer_background_color']+'''; ">
#                     <p style=" margin:10px; color: '''+skin['footer_text_color']+'''; font-size:1.3rem">'''+skin['footer_text']+'''</p>
#                         '''+iage_tag+'''
#                 </div>
#                 '''
#         html+='''
#             </div>

#             <script>
#             function slashEscape(contents) {
#         return contents
#             .replace('/\\n/g', '\\\\n');
#         }

#                 var user_response=[];
#                 var survey_type = "'''+data['type']+'''";
                
#                 current_question_index=0;
#                 body_div = document.getElementById('body-div');
#                 var questions=`'''+questions+'''`;
#                 var questions = JSON.parse(questions);
#                 function close_alert(){
#                     try {
#                     require('electron').ipcRenderer.send('closeAlert');
#                     }
#                     catch(err) {
#                     console.log('Error in closing alert in Electron');
#                     }

#                     try{
#                     new QWebChannel(qt.webChannelTransport, function (channel) {
#                         var cpp = channel.objects.JsInterface;
#                         cpp.closeWindow();
#                     });
#                     }
#                     catch(err) {
#                     console.log('Error in closing alert in Qt');
#                     }
#                 }

#                 function render_result(data)
#                 {
#                     console.log(data);
#                     body_div.innerHTML="";
#                     html='';

                    
#                     for(var i=0; i<data.length; i++)
#                     {
#                         html+=`<div style="border: 3px solid '''+skin['border_color']+'''; margin:5px; display:flex; flex-direction: column;">
#                             <h4 style="margin:5px;" >${data[i].question}</h5>
#                                 `;
#                                 for (var j=0; j<data[i].options.length; j++)
#                                 {
#                                     html+=`
#                                         <div style="display: flex; align-items:center;">
#                                             <p style="overflow-wrap: break-word; max-width:15%; min-width:15%; margin: 10px;"> ${data[i].options[j].answer_text} </p>
#                                             <img onerror="this.style.display='none'"  src="${data[i].options[j].image_url}" style=" max-height:50px; max-width:50px; height:auto; width:auto; display: block;">
#                                             <p style="max-width:5%; min-width:5%; margin: 10px;"> ${data[i].options[j].count} </p>
#                                             <div style="margin:15px; width:100%;">
#                                                 <div style="height:10px; width:${data[i].options[j].count}%; background-color:rgb(121, 76, 17)" ></div>
#                                             </div>
#                                         </div>
#                                         `;
#                                 }
                        
                            
#                         html+=`</div>
#                         `;
                            
                        
#                     }
#                     body_div.innerHTML= html+`<button onclick="close_alert()">Close</button>`;
                    
#                 }

#                 function showVal(val) {
#                     document.getElementById("range_value_display").innerHTML=val;
#                 }
#                 function next_range_step(question_text){
#                     value=document.getElementById("range_value_display").innerHTML;
#                     value=value.toString();
#                     data={
#                         question_text:question_text,
#                         type:"linear-scale",
#                         answer_text : value
                        
#                     }
#                     user_response.push(data);
#                     console.log(user_response);
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     render_content(questions[current_question_index]);

#                 }

#                 function next_free_answer(question_text)
#                 {
#                     value=document.getElementById("free_answer_input").value;
#                     data={
#                         question_text:question_text,
#                         type:"free-answer",
#                         answer_text : value
                        
#                     }
#                     user_response.push(data);
#                     console.log(user_response);
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     render_content(questions[current_question_index]);
#                 }

#                 function next_single_choice(question_text)
#                 {
#                     var selected_answer = document.querySelector('input[name="answer_radio_buttons"]:checked').value;
#                     data={
#                         question_text: question_text,
#                         type:"single-choice",
#                         answer_text: selected_answer.split('-')[0],
#                         answer_value: selected_answer.split('-')[1],
#                     }
#                     user_response.push(data);
#                     console.log(user_response);
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     render_content(questions[current_question_index]);
#                 }

#                 function next_multiple_choice(question_text)
#                 {
#                     var selected_answers = document.querySelectorAll('.answer_checkbox');
#                     var selected_answers_text = [];
#                     var selected_answers_value = [];
#                     for(var i=0; i<selected_answers.length; i++)
#                     {
#                         if (selected_answers[i].checked)
#                         {
#                             selected_answers_text.push((selected_answers[i].value).split('-')[0]);
#                         }
#                     }
#                     for(var i=0; i<selected_answers.length; i++)
#                     {
#                         if (selected_answers[i].checked)
#                         {
#                             selected_answers_value.push((selected_answers[i].value).split('-')[1]);
#                         }
#                     }
#                     data={
#                         question_text: question_text,
#                         type:"multiple-choice",
#                         answer_text: selected_answers_text,
#                         answer_value: selected_answers_value,
#                     }
#                     user_response.push(data);
#                     console.log(user_response);
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     render_content(questions[current_question_index]);
                    
#                 }
#                 function next_interm_step(question_text)
#                 {
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     render_content(questions[current_question_index]);
#                 }
#                 function exit_survey()
#                 {
#                     // api to send Response

#                     if (survey_type=='poll')
#                     {
#                             var data={
#                                 alert_id:alert_id,
#                                 user_response:user_response,
#                                 logon_name:logon_name,
#                                 machine_name:machine_name
#                             }

#                             var url = "'''+uri+'''survey_answers/";
#                             fetch(url, {
#                                 method: 'POST',
#                                 body: JSON.stringify(data),
#                                 headers: {
#                                     'Content-Type': 'application/json'
#                                 }
#                             }).then(function(response) {
#                                 return response.json();
#                             }).then(function(data) {
#                                 console.log(data);

#                                 if (data['status']==false)
#                                 {
#                                     body_div.innerHTML=`<h1>${data['message']}</h1>`;
#                                     body_div.innerHTML+=`<button onclick="close_alert()">Close</button>`;
#                                 }
#                                 else
#                                 {
#                                 var data1={
#                                     alert_id: alert_id,
#                                     logon_name: logon_name,
#                                     event_name: 'Feedback submit',
#                                     };
#                                 fetch("'''+uri+'''client_event/", 
#                                 {
#                                     method: "POST",headers: {'Content-Type': 'application/json'}, 
#                                     body: JSON.stringify(data1)
#                                 });
#                                 render_result(data['result']);
#                                 }

#                             });   
#                     }
#                     else
#                     {
#                         var data={
#                             alert_id:alert_id,
#                             user_response:user_response,
#                             logon_name:logon_name,
#                             machine_name:machine_name
#                         }

#                         var url = "'''+uri+'''survey_answers/";
#                         fetch(url, {
#                             method: 'POST',
#                             body: JSON.stringify(data),
#                             headers: {
#                                 'Content-Type': 'application/json'
#                             }
#                         }).then(function(response) {
#                             return response.json();
#                         }).then(function(data) {
#                             console.log(data);
#                             try {
#                             var data1={
#                                 alert_id: alert_id,
#                                 logon_name: logon_name,
#                                 event_name: 'Feedback Submit',
#                                 };
#                             fetch("'''+uri+'''client_event/", 
#                             {
#                                 method: "POST",headers: {'Content-Type': 'application/json'}, 
#                                 body: JSON.stringify(data1)
#                             });
#                             require('electron').ipcRenderer.send('closeAlert');
#                             }
#                             catch(err) {
#                             console.log('Error in closing alert in Electron');
#                             }

#                             try{
#                             new QWebChannel(qt.webChannelTransport, function (channel) {
#                                 var cpp = channel.objects.JsInterface;
#                                 cpp.closeWindow();
#                             });
#                             }
#                             catch(err) {
#                             console.log('Error in closing alert in Qt');
#                             }
                            

                            
                            
#                         });

#                     }


#                 }
#                 function early_survey_finish_next(question_text,exit_answers)
#                 {
#                     exit_answers= exit_answers.split(',');
#                     console.log(exit_answers);
#                     var selected_answer = document.querySelector('input[name="answer_radio_buttons"]:checked').value;
#                     data={
#                         question_text: question_text,
#                         type:"early-survey-finish",
#                         answer_text: selected_answer,
#                     }
#                     user_response.push(data);
#                     console.log(user_response);
#                     current_question_index++;
#                     body_div.innerHTML='';
#                     if (exit_answers.includes(selected_answer)) {
#                         body_div.innerHTML='';
#                         render_content(questions[questions.length-1]);
#                     }
#                     else
#                     {
#                         console.log('survey will continue');
#                         render_content(questions[current_question_index]);
#                     }
                    
#                 }
#                 function render_content(question)
#                 {
#                     console.log('function Working')
                    
#                     if (question.choice=='single-choice')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:500; font-size:1.1rem;margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;

#                         var answers = question.rowAns;

#                         for (j = 0; j < answers.length; j++) 
#                         {
#                             first_answer = answers[j];
#                             answer_text = first_answer.answer1;
#                             answer_id = j.toString();
#                             image_url = first_answer.Url;
#                             html_string += `<div class="right_text" style="display:flex; margin:2px;  align-items:center;"><input type="radio" name="answer_radio_buttons" value="${answer_id}-${answer_text}"></input> `;
#                             if (image_url!='')
#                             {
#                                 html_string += `<div style="display:flex; gap:5px; align-items:center; font-size:0.9rem;">
#                                                     <label style="font-size:1rem;">${answer_text}</label>
#                                                     <img src="${image_url}" style="width:100px; height:100px;">
#                                                 </div></div>`;
#                             }
#                             else
#                             {
#                                 html_string += `<label style="font-size:1rem;">${answer_text}</label></div>`;
#                             }


#                         }
                        
#                         html_string += `<button style="margin:10px; font-size:0.9rem" onclick="next_single_choice('${question_text}')" >Next</button>`;
#                         body_div.innerHTML += html_string;


#                     }
#                     else if (question.choice=='multiple-choice')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:700; margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;

#                         var answers = question.rowAns;

#                         for (j = 0; j < answers.length; j++) 
#                         {
#                             first_answer = answers[j];
#                             answer_text = first_answer.answer1;
#                             answer_id = j.toString();
#                             image_url = first_answer.Url;
                            
#                             html_string += `<div class="right_text" style="display:flex; margin:2px;  align-items:center;"><input type="checkbox" class="answer_checkbox" value="${answer_id}-${answer_text}"></input>`;
#                             if (image_url!='')
#                             {
#                                 html_string += `<div style="display:flex; gap:5px; align-items:center;">
#                                                     <label>${answer_text}</label>
#                                                     <img src="${image_url}" style="width:100px; height:100px;">
#                                                 </div></div>`;
#                             }
#                             else
#                             {
#                                 html_string += `<label>${answer_text}</label></div>`;
#                             }
#                         }

#                         html_string += `<button style="margin:10px;" onclick="next_multiple_choice('${question_text}')" >Next</button>`;
#                         body_div.innerHTML += html_string;
#                     }
#                     else if (question.choice=='intermediary-step')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:700; margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;
#                         html_string += `<p>${question.intermAnswer}</p>`;
#                         html_string += `<button style="margin:10px;" onclick="next_interm_step('${question_text}')" >Next</button>`;
#                         body_div.innerHTML += html_string;
#                     }
#                     else if (question.choice=='linear-scale')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:700; margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;
#                         html_string+=`<div class="value" id="range_value_display">${question.minNumber}</div>
#                                     <div style="display:flex;"><p>${question.minLabel}</p><input id="range_slider" oninput="showVal(this.value)" onchange="showVal(this.value)" type="range" min="${question.minNumber}" max="${question.maxNumber}" step="1" value="${question.minNumber}"><p>${question.maxLabel}</p></div>`;
#                         html_string += `<button style="margin:10px;" onclick="next_range_step('${question_text}')" >Next</button>`;
#                         body_div.innerHTML += html_string;
#                     }
#                     else if (question.choice=='free-answer')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:700; margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;
#                         html_string += `<textarea class="right_text" rows="5" id="free_answer_input" style="width:100%;"></textarea>`;
#                         html_string += `<button style="margin:10px;" onclick="next_free_answer('${question_text}')" >Next</button>`;
#                         body_div.innerHTML += html_string;
#                     }
#                     else if (question.choice=='early-survey-finish')
#                     {
#                         var question_text=question.question;
#                         html_string='';
#                         html_string += `<p style="font-weight:700; margin: 0px ">${question_text}</p>`;
#                         html_string += `<hr style="border-top: 3px solid #bbb;">`;

#                         var answers = question.rowAns;
#                         var exit_answers=[];

#                         for (j = 0; j < answers.length; j++) 
#                         {
#                             first_answer = answers[j];
#                             answer_text = first_answer.answer1;
#                             answer_id = j.toString();
#                             image_url = first_answer.Url;
#                             if (first_answer.selectedVal)
#                             {
#                                 exit_answers.push(answer_id);
#                             }
                            
#                             html_string += `<div style="display:flex; margin:2px;  align-items:center;"><input type="radio" name="answer_radio_buttons" value="${answer_id}-${answer_text}"></input> `;
#                             if (image_url!='')
#                             {
#                                 html_string += `<div style="display:flex; gap:5px; align-items:center;">
#                                                     <label>${answer_text}</label>
#                                                     <img src="${image_url}" style="width:100px; height:100px;">
#                                                 </div></div>`;
#                             }
#                             else
#                             {
#                                 html_string += `<label>${answer_text}</label></div>`;
#                             }


#                         }
#                         exit_answers=exit_answers.join(',');
#                         html_string += `<button style="margin:10px;" onclick="early_survey_finish_next('${question_text}','${exit_answers}')" >Next</button>`;
#                         body_div.innerHTML += html_string;


#                     }
#                     else if (question.choice=='Submitted')
#                     {
#                         body_div.innerHTML='';
#                         body_div.innerHTML += `<p style=" text-align:center; font-weight:700; font-size:1.2rem">Thank you for your participation!</p>`;
#                         body_div.innerHTML += `<p style=" text-align:center; font-size:1rem">Please click the button below to exit.</p>`;
#                         body_div.innerHTML += `<div style="display:flex; justify-content:center; "><button style="margin:10px; font-size:0.8rem" onclick="exit_survey()" >Submit and Exit</button></div>`;
#                     }

                    

#                 }



#                 render_content(questions[current_question_index]);

                
                
#             </script>
#         '''

#         return html
#     except Exception as e:
#         data={
#                 'status': False,
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#         raise Exception(data)
