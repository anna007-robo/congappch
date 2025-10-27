#Purpose: This it to predict the NOTES played based on the short audio recording. 
# This takesone large audio input, splits into multiple files and then predict each of the file and output as a list

#from importall import *
from django.conf import settings #to access FEEDBACK_PATH
import numpy as np
import librosa
import matplotlib.pyplot as plt
import tensorflow as tf
import os
import pandas as pd
from pydub import AudioSegment
from natsort import natsorted


def predict_note(usernotepath):

  #print('clearning cache....')
  #st.cache_resource.clear()

  def pad_spectrogram (X_input_numpy_array,length): #padding user file with zeroes to match the length of the original file
    if length == '':
      # Get the maximum length of the spectrograms along the second dimension
      max_len = max([x.shape[1] for x in X_input_numpy_array if x.ndim > 1], default=0)
    else:
      max_len=int(length)
    
    #print("max_len",max_len)
    # Pad the spectrograms to have the same length along the second dimension
    X1 = [np.pad(x, ((0, 0), (0, max_len - x.shape[1])), 'constant') if x.ndim > 1 and x.shape[1] < max_len else x for x in X_input_numpy_array]
    # Now convert to a NumPy array
    X1 = np.array(X1)
    #print('X1',X1[:2])
    #print("X1.shape",X1.shape)
    return X1

  def waveplot(data, sr, title): #to plot
    plt.figure(figsize=(10,4))
    plt.title(title, size=20)
    librosa.display.waveshow(data, sr=sr)
    plt.show()

  def melspectogram(data,sr, emotion): #to create spectrogram
    S = librosa.feature.melspectrogram(y=data,sr=sr,n_mels=256,hop_length=512,fmax=8000)
    #print("S.shape",S.shape)
    S_db = librosa.power_to_db(np.abs(S),ref=np.max)
    #print("S_db.shape",S_db.shape)
    #print('',type(S_db))
    #print("S_db=",S_db)
    #print("data =",data)
    melimage = plt.figure(figsize=(14,5))
    librosa.display.specshow(S_db,sr=sr,x_axis='time',y_axis='mel',fmax=8000)
    plt.colorbar()
    plt.show()

  def extract_spectrogram(filename):
    data, sr = librosa.load(filename, duration=1) #take first 5 seconds
    S = librosa.feature.melspectrogram(y=data,sr=sr,n_mels=128,hop_length=512,fmax=2000)
    S_db = librosa.power_to_db(np.abs(S),ref=np.max)
    #S_db = S_db/255
    return S_db #<************ choosing to return S_db instead of S

  def load_model_history(suffix):
    #print("tensor version**********",tf.__version__)
    #print("keras version**********",keras.__version__)

    try:
      history_loaded=np.load('./savedmodelhistory/hybrid_history_notes_saved#.npy', allow_pickle=True).item()
      with tf.keras.utils.custom_object_scope({'InputLayer': tf.keras.layers.InputLayer}):
        model_loaded = tf.keras.models.load_model('./savedmodelhistory/hybrid_model_notes_saved.keras')
      return history_loaded,model_loaded
    except ValueError:
      print("Error in load_model_history function")
    except Exception as e:
      print("Error in load_model_history function; {0}".format(e))

  list_test0 = []
  list_test1 = []
  '''
  for filename in glob.glob(usernotepath):
    list_test1.append(filename)
    print('filename',filename)   #
  '''
  
  #for filename in sorted(os.listdir("./data/temp/predict_note/segments/")):  # Loop through files in current directory
  for filename in sorted(os.listdir(usernotepath)):  # Loop through files in current directory    
    if filename.endswith(".wav"):  # Filter for text files (or any desired extension)
        #list_test0.append("./data/temp/predict_note/segments/"+filename)
        list_test0.append(usernotepath+filename)
    print('filename',filename)
  print("list:",list_test0) 
  list_test0=natsorted(list_test0) # this is to sort files naturally a1,a2,a10 instead od a1,a11,a2 before popping out last value
  #print("sorted list:",list_test0)
  list_test1 = list_test0[:-1] #pop out last file as thats not always same length and then prediciotn fails due to shape
  #could fix by padding but sometimes all files are more than 35 so padding not called. this is only for notes as model trained with 35
  #print("list:",list_test1)
  df_test1 = pd.DataFrame()
  df_test1['note'] = list_test1
  #print(list_test1) #
  #test1_data, sampling_rate = librosa.load(list_test1[0],duration=5) #
  #print('test1_data',test1_data) #
  #print("test1_data.shape",test1_data.shape) #
  #print('checkpoint2')
  #time.sleep(3)
  X_spectrogram_test1 = df_test1['note'].apply(lambda x: extract_spectrogram(x))
  #print('checkpoint3')
  #time.sleep(3)
  #X_spectrogram_test = df_test.apply(lambda x_test: extract_spectrogram(filename))
  #print('X_spectrogram_test1',X_spectrogram_test1)
  #print('X_spectrogram_test1.shape', X_spectrogram_test1.shape)
  X_spectrogram_test1 = np.array(X_spectrogram_test1)
  #print('X_spectrogram_test1.shape[0]',X_spectrogram_test1)
  X_spectrogram_test1= pad_spectrogram(X_spectrogram_test1,'35') # max_len from model training was 35

  X2D_spectrogram_test1 = [x for x in X_spectrogram_test1]
  X2D_spectrogram_test1 = np.array(X2D_spectrogram_test1)
  #print('X2D_spectrogram_test1',X2D_spectrogram_test1[:1])
  #print('new shapee',X2D_spectrogram_test1.shape)

  # Reshape to match expected input shape (None, 128, 35, 1)
  # The specific dimensions (128, 35) might need adjustment based on the model's input requirements
  X2D_spectrogram_test1 = X2D_spectrogram_test1.reshape(X2D_spectrogram_test1.shape[0], 1,128, 35, 1)  # Add this line to reshape
  #print('X2D_spectrogram_test1.shape',X2D_spectrogram_test1.shape)
  #X2D_spectrogram_test1 = X2D_spectrogram_test1.reshape(X2D_spectrogram_test1.shape[1], 1,128, 35, 1)  # Add this line to reshape
  #print('X2D_spectrogram_test1.shape',X2D_spectrogram_test1.shape)

  #to clear all cached resources:
  #print('clearning cache....')
  #st.cache_resource.clear()

  suffix='hybrid' #FINAL TO BE USED

  history_loaded,model_loaded = load_model_history(suffix)
  #print('loaded-history-model ************: ',suffix)

  output_df_label = pd.read_pickle('./savedmodelhistory/df_unique_noteslabels.pkl')
  #print(output_df_label)
  notePrediction=[]
 
  for i in range (len(list_test1)-1):
    #print('i:',i)
    #print(X2D_spectrogram_test1[i].shape)
    #print(X2D_spectrogram_test1[i])
    yhat = model_loaded.predict(X2D_spectrogram_test1[i])
    #print("yhat",yhat)
    #print("yhat",yhat.shape)
    #print(yhat.max().index())
    predicted_class_index = np.argmax(yhat)
    #print(predicted_class_index)
    #print("Predicted Note:", output_df_label['labels'][predicted_class_index])
    notePrediction.append(output_df_label['labels'][predicted_class_index])

  return notePrediction

def split_audio(input_file, output_dir, segment_length_ms):
    audio = AudioSegment.from_wav(input_file)
    # Ensure audio is mono
    if audio.channels != 1:
        raise ValueError("Input file must be mono channel.")
    #print('checkpoint2',len(audio))
    #print('segment_length_ms',segment_length_ms)
    segment_count = 1
    start = 0
    while start < len(audio):
        end = start + segment_length_ms
        segment = audio[start:end]
        output_file = f"{output_dir}/{segment_count}.wav"
        #print(output_file)
        segment.export(output_file, format="wav")
        segment_count += 1
        start = end

def main_prediction(input_file,expected_bpm,originalORuser,duration,timestamp):
  #input_file = "./data/temp/predict_note/twinklefull-75bpm-violin.trim.wav" 
  #output_dir = "./data/temp/predict_note/segments/"
  #output_dir = "./code/App/MusicApp/predict_note/segments/"
  output_dir = os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+'/notessegments/') 
  if not os.path.exists(output_dir):
      try:
          os.makedirs(output_dir)  # Create the folder
      except Exception as e:
          print ('Error in email_folder_path:',str(e))

  #expected_bpm = 75  # 30 seconds
  y, sr = librosa.load(input_file, sr=22050,duration=duration)
  file_size = y.size
  print(file_size)
  duration = file_size/sr
  number_of_notes = duration/60*expected_bpm
  #print("number_of_notes",number_of_notes)# Calculate segment length in samples
  segment_length_samples =int(y.size/(number_of_notes))
  #print('segment_length_samples2',segment_length_samples)
  segment_length_ms = segment_length_samples/22050*1000
  #print('segment_length_ms',segment_length_ms)

  split_audio(input_file, output_dir, segment_length_ms)

  #notePridiction_list = predict_note("./data/temp/predict_note/segments/*")
  notePridiction_list = predict_note(output_dir)
  print(notePridiction_list)
  
  return notePridiction_list