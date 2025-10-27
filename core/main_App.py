#Purpose: This is the main function for my application. This accepts user email, checks noise level before calling other required functions  
#from importall import *
from .feedbackreport_v12 import *
from .llm_call_v5 import *
from .pdfgenerator_v11 import *
from .sendgmail_v2 import *

from django.conf import settings
import os
import time
import shutil
import librosa


def main_app(timestamp):
  print("#************importing required libraries **************")

  #from posture_video_v3 import *
  #from inputscreen_v11 import *
  import json

  print("timestamp in main_app",timestamp)

  songChoice=''
  songPrediction = ''

  #set when running with Arduino. Can test/run independently 
  haptic_feedback_required=False 

  print("#********** Main Code calling Input Screen **********")

  #useremailfile = "./code/App/MusicApp/data/emails.txt"
  #jsondatafile = "./code/App/MusicApp/jsondatafile/data.json"
  useremailfile = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'emails.txt')
  jsondatafile = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'data.json')

  # Reading JSON data from the text file
  with open(jsondatafile, 'r') as json_file:
      loaded_data = json.load(json_file)  # Read the JSON content and convert it to a Python object

  print("Data loaded from the file:")
  print(loaded_data)
  print(f"songPrediction: {loaded_data['songPrediction']}")
  print(f"expected_bpm: {loaded_data['expected_bpm']}")
  print(f"originalRecordingTrim: {loaded_data['originalRecordingTrim']}")
  print(f"userfile: {loaded_data['userfile']}")
  print(f"userTrimDuration: {loaded_data['userTrimDuration']}")

  songChoice=loaded_data['songPrediction']
  expected_bpm=loaded_data['expected_bpm']
  originalRecordingTrim= loaded_data['originalRecordingTrim']
  userfile=loaded_data['userfile']
  userTrimDuration=loaded_data['userTrimDuration']

  y_orig_trim,sr = librosa.load(originalRecordingTrim,sr=22050,duration=userTrimDuration)
  y_trimmed,sr = librosa.load(userfile,sr=22050,duration=userTrimDuration)

  print("songChoice=",songChoice)
  print("userTrimDuration=",userTrimDuration)

  time.sleep(5)

  print("#********** Generate Feedback Report individual files **********")

  euclidean_dist_value,cosine_similarity_value,rms_loudness_orig,rms_loudness_user,initiallist1,beatonset_orig,initiallist2,beatonset_user,min_list_name_return1,min_list_name_return2,compare_waveform_llm_path,compare_chroma_llm_path,dtw_path,cost_matrix_path,recmatrix_llm_path=feedback_main(originalRecordingTrim,userfile,expected_bpm,y_orig_trim,y_trimmed,userTrimDuration,timestamp)
  print("euclidean_dist_value",euclidean_dist_value)
  print("cosine_similarity_value",cosine_similarity_value)
  print("rms_loudness_orig",rms_loudness_orig)
  print("rms_loudness_user",rms_loudness_user)
  print("initiallist1",initiallist1)
  print("beatonset_orig",beatonset_orig)
  print("initiallist2",initiallist2)
  print("beatonset_user",beatonset_user)
  print("min_list_name_return1",min_list_name_return1)
  print("min_list_name_return2",min_list_name_return2)
  print("compare_waveform_llm_path",compare_waveform_llm_path)
  print("compare_chroma_llm_path",compare_chroma_llm_path)
  print("dtw_path",dtw_path)
  print("cost_matrix_path",cost_matrix_path)
  print("recmatrix_llm_path",recmatrix_llm_path)

  print("#********** Calling Large Language Model (LLM) to improve generated feedback **********")

  try:
    response1,response2,response3,response4,response5,response6,response7,response8,response_sum = calling_llm(euclidean_dist_value,cosine_similarity_value,rms_loudness_orig,rms_loudness_user,initiallist1,beatonset_orig,initiallist2,beatonset_user,min_list_name_return1,min_list_name_return2,compare_waveform_llm_path,compare_chroma_llm_path,dtw_path,cost_matrix_path,recmatrix_llm_path,timestamp)
    print('**** LLM CALL COMPLETE ***')
    #print("response1",response1)
    #print("response2",response2)
    #print("response3",response3)
    #print("response4",response4)
    #print("response5",response5)
    #print("response6",response6)
    #print("response7",response7)
    #print("response8",response8)
    #print('response_sum',response_sum)

  except:                
    print("Unable to call LLM, possibly due to network issue. Proceeding....")

  try:
    with open(useremailfile, 'r') as file:
      # Read the first line of the file
      useremail = file.readline()
  except:
    useremail='' #this is to support case when there is no file and open fails. No file exists when in my testing I directrly go to practice screen

  print("#********** Generate PDF Report of the feedback and Practice Recommendations **********")
  if len(useremail) <=5: #a@b.c
    useremail = 'EmailNotShared@gmail.com' # if user did not share email id, using dummy value (EmailNotShared@gmail.com)
  
  feedbackReportPath = generate_pdf_report(songChoice,useremail,timestamp) #passing email to print on user feedback report 

  print("#********** Email Feedback Report and Practice Recommendations to the user **********")

  if len(useremail) >=6 and useremail != 'EmailNotShared@gmail.com': 
    send_gmail(useremail,feedbackReportPath)
  
  print("**** MAIN_APP call completed  for unique session id",timestamp)

  '''
  def delete_old_folders(directory):
    current_time = time.time()
    days_ago = current_time - (7 * 24 * 60 * 60) #7 days in seconds

    for folder_name in os.listdir(directory):
        folder_path = os.path.join(directory, folder_name)         
        folder_timestamp = int(folder_name)
        
        if folder_timestamp < days_ago:
            shutil.rmtree(folder_path)
            print(f"Folder Deleted with USI: {folder_name}")
        else:
            print(f"Folder Skipped with USI: {folder_name}")
      
  delete_old_folders(os.path.join(settings.FEEDBACK_FILE))
  '''