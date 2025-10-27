#Purpose: is to call llm based on all the technical comparison I made in feedback report function. 
# This is to get a text summary in user friendly manner.

#from importall import *
from django.conf import settings #to access FEEDBACK_PATH
import os
import shutil
from openai import OpenAI
from PIL import Image
from io import BytesIO
import base64

def calling_llm(euclidean_dist_value,cosine_similarity_value,rms_loudness_orig,rms_loudness_user,initiallist1,beatonset_orig,initiallist2,beatonset_user,min_list_name_return1,min_list_name_return2,compare_waveform_llm_path,compare_chroma_llm_path,dtw_path,cost_matrix_path,recmatrix_llm_path,timestamp):

  print("euclidean_dist_value",euclidean_dist_value)
  print("cosine_similarity_value",cosine_similarity_value)
  print("rms_loudness_orig",rms_loudness_orig)
  print("rms_loudness_user",rms_loudness_user)
  print("initiallist1",initiallist1)
  print("beatonset_orig",beatonset_orig)
  print("initiallist2",initiallist1)
  print("beatonset_user",beatonset_orig)
  print("min_list_name_return1",min_list_name_return1)
  print("min_list_name_return2",min_list_name_return2)
  print("compare_waveform_llm_path",compare_waveform_llm_path)
  print("compare_chroma_llm_path",compare_chroma_llm_path)
  print("dtw_path",dtw_path)
  print("cost_matrix_path",cost_matrix_path)
  print("recmatrix_llm_path",recmatrix_llm_path)

  #this logic is to make sure I start with freshfile and there is no chance of sending old file to a user
  #sample_response_sum_path =  "./data/output/feedbackfiles/sample_response_sum.md"
  #shutil.copy(sample_response_sum_path,"./data/output/feedbackfiles/response_sum.md")
  #sample_response_sum_path_pdf =  "./data/output/feedbackfiles/sample_response_sum.pdf"
  #shutil.copy(sample_response_sum_path,"./data/output/feedbackfiles/response_sum.pdf")

  #sample_response_sum_path =  "./code/App/MusicApp/feedbackfiles/sample_response_sum.md"
  sample_response_sum_path = "./static/sample_response_sum.md"
  response_sum_md_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response_sum.md')
  shutil.copy(sample_response_sum_path,response_sum_md_path )
  sample_response_sum_path_pdf =  "./static/sample_response_sum.pdf"
  response_sum_pdf_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response_sum.pdf')
  shutil.copy(sample_response_sum_path,response_sum_pdf_path)
 
  #with open("./code/menu/apikey.txt", 'r') as file:
  with open("./static/apikey.txt", 'r') as file:
    lines = file.readlines()
  apikey=lines[0]
  #print("opening apikey file:", apikey) #commenting. needed only for debugging

  # Set the API key from the environment variable
  os.environ["OPENAI_API_KEY"] = apikey
  
  client = OpenAI()
  completion = client.chat.completions.create(
      model="gpt-4o",
      messages=[
          {"role": "system", "content": "You are a violin expert and good at analyzing and comparing two violin audio files."},
          {
              "role": "user",
              "content": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
              I have compared various technical features and calculated related technical parameters. 
              For now, I need you to take these 4 inputs and provide user friendly summary of the comparison.

              Euclidean distance between the audios: {euclidean_dist_value}
              Cosine similarity between the audios: {cosine_similarity_value}
              Loudness of original audio: {rms_loudness_orig}
              Loudness of recorded audio: {rms_loudness_user}

              '''
          }],
      max_tokens=500,
      temperature=0.7
  )

  response1 = completion.choices[0].message.content
  marker="%%EOF"
  #with open("./data/output/feedbackfiles/response1.md", "w") as f:
  response1_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response1.md')
  with open(response1_path, "w") as f:
    f.write(response1)
    f.write(f"\n{marker}\n")
  print('response1')

#############################################################################

  completion2 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a violin expert and good at analysing and comparing two violin audio files."},
        {
            "role": "user",
            "content": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
              I have calculated and compared notes played in both audio files. 
              I have also calculated and compared beat onset for both audio files.                   
              For now, I need you to take these 4 inputs and provide user friendly summary of the comparison.
                        
            notes of original audio = {initiallist1}
            beats onset of original audio = {beatonset_orig}
            notes of recorded audio = {initiallist2}
            beats onset of recorded audio = {beatonset_user}
            
            '''
        }],
      max_tokens=1000,
    temperature=0.7
    )

  response2 = completion2.choices[0].message.content
  #with open("./data/output/feedbackfiles/response2.md", "w") as f:
  response2_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response2.md')
  with open(response2_path, "w") as f:
    f.write(response2)
  print('response2')

#############################################################################

  completion3 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a violin expert and good at analysing and comparing two violin audio files."},
        {
            "role": "user",
            "content": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
             I have calculated and found differences in notes between original recording and user recording. 
             For now, I need you to take these 2 lists of notes which represents note difference between 2 audio files and provide user friendly summary of the comparison 
             and practice song suggestion.
                          
            first list of notes which needs practice = {min_list_name_return1}
            second list of notes which needs practice = {min_list_name_return2}                              
            '''
        }],
      max_tokens=700,
    temperature=0.7
    )

  response3 = completion3.choices[0].message.content
  #with open("./data/output/feedbackfiles/response3.md", "w") as f:
  response3_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response3.md')
  with open(response3_path, "w") as f:
    f.write(response3)
  print('response3')

  #############################################################################

  image_path = compare_waveform_llm_path
  image = Image.open(image_path) # Open the image using PIL

  # Convert the image to base64
  with BytesIO() as buffer:
    image = image.convert('RGB')  # Convert to RGB to remove alpha channel
    image.save(buffer, format="JPEG")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')

  # Construct the base64-encoded data URL
  data_url = f"data:image/jpeg;base64,{image_base64}"

  # Call OpenAI API to analyze the image using the public URL
  completion4 = client.chat.completions.create(
      model="gpt-4o",
      messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", 
                 "text": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
                    I have compared waveform of original and user recording and the same is attached here. 
                    For now, I need you to take waveform comparison image and provide user-friendly report of the comparison.'''
                 }, 
                {"type": "image_url",
                  "image_url": {"url": data_url,}
                },
            ],
        }
    ],
      max_tokens=300,
      temperature=0.7
  )

  # Extract the analysis from the response
  response4 = completion4.choices[0].message.content.strip()
  #with open("./data/output/feedbackfiles/response4.md", "w") as f:
  response4_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response4.md')
  with open(response4_path, "w") as f:
    f.write(response4)
  print('response4')

  #############################################################################

  image_path = compare_chroma_llm_path
  image = Image.open(image_path) # Open the image using PIL

  # Convert the image to base64
  with BytesIO() as buffer:
    image = image.convert('RGB')  # Convert to RGB to remove alpha channel
    image.save(buffer, format="JPEG")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')

  # Construct the base64-encoded data URL
  data_url = f"data:image/jpeg;base64,{image_base64}"

  # Call OpenAI API to analyze the image using the public URL
  completion5 = client.chat.completions.create(
      model="gpt-4o",
      messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", 
                 "text": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
                    I have compared chromogram of original and user recording and the same is attached here. 
                    For now, I need you to take chromogram comparison image and provide user-friendly report of the comparison.'''
                 },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": data_url,
                    }
                },
            ],
        }
    ],
      max_tokens=600,
      temperature=0.7
  )

  # Extract the analysis from the response
  response5 = completion5.choices[0].message.content.strip()
  #with open("./data/output/feedbackfiles/response5.md", "w") as f:
  response5_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response5.md')
  with open(response5_path, "w") as f:
    f.write(response5)
  print('response5')

  #############################################################################

  image_path = dtw_path
  image = Image.open(image_path) # Open the image using PIL

  # Convert the image to base64
  with BytesIO() as buffer:
    image = image.convert('RGB')  # Convert to RGB to remove alpha channel
    image.save(buffer, format="JPEG")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')

  # Construct the base64-encoded data URL
  data_url = f"data:image/jpeg;base64,{image_base64}"

  # Call OpenAI API to analyze the image using the public URL
  completion6 = client.chat.completions.create(
      model="gpt-4o",
      messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", 
                 "text": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
                    I have compared dynamic time wrap of original and user recording and the same is attached here. 
                    For now, I need you to take dynamic time wrap comparison image and provide user-friendly report of the comparison.''' 
                 }, 
                {
                    "type": "image_url",
                    "image_url": {
                        "url": data_url,
                    }
                },
            ],
        }
    ],
      max_tokens=600,
      temperature=0.7
  )

  # Extract the analysis from the response
  response6 = completion6.choices[0].message.content.strip()
  #with open("./data/output/feedbackfiles/response6.md", "w") as f:
  response6_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response6.md')
  with open(response6_path, "w") as f:
    f.write(response6)
  print('response6')

  #############################################################################

  image_path = cost_matrix_path
  image = Image.open(image_path) # Open the image using PIL

  # Convert the image to base64
  with BytesIO() as buffer:
    image = image.convert('RGB')  # Convert to RGB to remove alpha channel
    image.save(buffer, format="JPEG")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')

  # Construct the base64-encoded data URL
  data_url = f"data:image/jpeg;base64,{image_base64}"

  # Call OpenAI API to analyze the image using the public URL
  completion7 = client.chat.completions.create(
      model="gpt-4o",
      messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", 
                 "text":  f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
                    I have compared cost matrix of original and user recording and the same is attached here. 
                    For now, I need you to take cost matrix image and provide user-friendly report of the comparison.'''
                 }, 
                {
                    "type": "image_url",
                    "image_url": {
                        "url": data_url,
                    }
                },
            ],
        }
    ],
      max_tokens=300,
      temperature=0.7
  )

  # Extract the analysis from the response
  response7 = completion7.choices[0].message.content.strip()
  #with open("./data/output/feedbackfiles/response7.md", "w") as f:
  response7_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response7.md')
  with open(response7_path, "w") as f:
    f.write(response7)
  print('response7')

  #############################################################################

  image_path = recmatrix_llm_path
  image = Image.open(image_path) # Open the image using PIL

  # Convert the image to base64
  with BytesIO() as buffer:
    image = image.convert('RGB')  # Convert to RGB to remove alpha channel
    image.save(buffer, format="JPEG")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')

  # Construct the base64-encoded data URL
  data_url = f"data:image/jpeg;base64,{image_base64}"

  # Call OpenAI API to analyze the image using the public URL 
  completion8 = client.chat.completions.create(
      model="gpt-4o",
      messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", 
                 "text": f'''I am comparing 2 violin audio files. The original audio recording is to be compared with the user audio recording.
                    I have compared recurrance matrix of original and user recording and the same is attached here. 
                    For now, I need you to take recurrance matrix image and provide user-friendly report of the comparison.'''
                 },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": data_url,
                    }
                },
            ],
        }
    ],
      max_tokens=400,
      temperature=0.7
  )

  # Extract the analysis from the response
  response8 = completion8.choices[0].message.content.strip()
  #with open("./data/output/feedbackfiles/response8.md", "w") as f:
  response8_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response8.md')
  with open(response8_path, "w") as f:
    f.write(response8)
  print('response8')

  #############################################################################

  completion_sum = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a violin expert and good at analyzing and comparing two violin audio files."},
        {
            "role": "user",
            "content": f'''I have compared various technical features and calculated related technical parameters. Here are these technical parameter values.
                Euclidean distance between the audios: {euclidean_dist_value}
                Cosine similarity between the audios: {cosine_similarity_value}
                Loudness of original audio: {rms_loudness_orig}
                Loudness of recorded audio: {rms_loudness_user}
            I have calculated and compared notes played in both audio files. I have also calculated and compared beat onset for both audio files. Here are these notes and beat onsets.
                notes of original audio = {initiallist1}
                beats onset of original audio = {beatonset_orig}
                notes of recorded audio = {initiallist2}
                beats onset of recorded audio = {beatonset_user}
            I have calculated and found differences in notes between original recording and user recording. Here are the note differences                        
              first list of notes which needs practice = {min_list_name_return1}
              second list of notes which needs practice = {min_list_name_return2}    
            I also compared the waveforms, chromagram of both violin audio files, compared dynamic time wrap plot, cost matrix and recurrance matrix which I shared earlier.
              Now I want you take all the technical comparison feedback of the 2 audio files and generate a 450 words feedback summary in user friendly manner highlighting what was compared, what was good about user recording, what section needs improvement.
              Then based on how similar the user recording is to original recording, calculate and include a Smart Similarity Score on a percentage scale of 1 to 100 by giving equal weightage to all the provided technical inputs.
              At the end of page, wish user good luck and mention that the detailed report is attached and has suggestions on practice song.
            '''
        }],
      max_tokens=1100,
    temperature=0.7
    )

  response_sum = completion_sum.choices[0].message.content
  #with open("./data/output/feedbackfiles/response_sum.md", "w") as f:
  response_sum_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response_sum.md')
  with open(response_sum_path, "w") as f:
    f.write(response_sum)

  #############################################################################

  return response1,response2,response3,response4,response5,response6,response7,response8,response_sum

#Commenting this as its only needed for a spearate testing of the function
#edistance=82
#csimilarity=0.5
#origloudness=82
#userloudness=85
#initiallist1=['E ', 'D ', 'D ', 'G ', 'D ', 'D ', 'A ', 'A ', 'B ', 'B ', 'A ', 'A ', 'D ', 'D ', 'C# ', 'C# ', 'E ']
#diff_list2=['D ', 'A# ', 'D ', 'D ', 'D ', 'A ', 'A ', 'A ', 'B ', 'B ', 'A ', 'A ', 'G ', 'G ', 'B ', 'F# ', 'F# ']
#image_path1="/content/drive/MyDrive/cost_matrix.png"
#image_path2="/content/drive/MyDrive/compare_waveform.png"
#response1,response2,response3,response4 = calling_llm(edistance,csimilarity,origloudness,userloudness,initiallist1,diff_list2,image_path1,image_path2)
#print("response1",response1)
#print("response2",response2)
#print("response3",response3)
#print("response4",response4)