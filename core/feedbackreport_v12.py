#Purpose: to compare 2 audio files and evaluate against defined rubric. Output files are saved. 
# Function feedback_main is called which then calls other functions

#from importall import *
from .blur_image_v1 import *
from .predict_note_v4 import *
from django.conf import settings #to access FEEDBACK_PATH
from scipy.spatial.distance import cosine
import soundfile as sf
import warnings
warnings.filterwarnings("ignore")
from math import sqrt
from fastdtw import fastdtw
from matplotlib.patches import ConnectionPatch

# ***** Function to trim silence of an audio file *****
def trim_silence(audio_file, top_db=20):

    y, sr = librosa.load(audio_file)
    #print(y.size)
    y_trimmed, _ = librosa.effects.trim(y, top_db=top_db)
    #print(y_trimmed.size)
    return y_trimmed, sr

# ***** Function to trim silence and save the file *****
def trim_file(input_file):
    #print("input_file",input_file) #FULLTWINKLE90
    y_trimmed, sr = trim_silence(input_file)
    #to save the trimmed audio
    trimfilepath=input_file[:-4]+".trim.wav"
    #print("trimfilepath",trimfilepath)
    sf.write(trimfilepath, y_trimmed, sr) #Changed to soundfile.write
    return trimfilepath

# ***** Function to trim and match size of 2 audio files *****
def trim_and_size_match(file1,file2):
  warnings.filterwarnings("ignore")
  trimfilepath1 = trim_file(file1)
  trimfilepath2 = trim_file(file2)

  y1, sr = librosa.load(trimfilepath1)
  y2, sr = librosa.load(trimfilepath2)

  #print((y1.size,y2.size))

  dur=min((y1.size,y2.size))
  #print('dur',dur)
  dur=int(dur/sr)
  #print(dur)

  y3,sr = librosa.load(trimfilepath1,duration=dur)
  y4,sr = librosa.load(trimfilepath2,duration=dur)

  #print((y1.size,y2.size))

  return trimfilepath1,trimfilepath2,y3,y4,dur,sr

# ***** Function to compare 2 loaded audio files *****
def compare_waveform(y1,y2,sr,timestamp):

  try:

    # Create a figure with 3 subplots
    fig, axs = plt.subplots(3, 1, figsize=(15, 9))

    # Plot the first waveshow
    librosa.display.waveshow(y1, sr=sr, color='blue',ax=axs[0])
    axs[0].set_title('Original Song Waveform')

    # Plot the second waveshow
    librosa.display.waveshow(y2, sr=sr,  color='cyan',ax=axs[1])
    axs[1].set_title('User Song Waveform')

    # Plot the third waveshow

    librosa.display.waveshow(y=y2, sr=sr, color='cyan', alpha=1, ax=axs[2])
    librosa.display.waveshow(y=y1, sr=sr, color='blue',alpha=0.5, ax=axs[2])

    axs[2].set_title('Compare Waveforms')

    plt.tight_layout()
    #plt.savefig("./data/output/feedbackfiles/compare_waveform.png")
    #plt.savefig("./code/App/MusicApp/feedbackfiles/compare_waveform.png")
    compare_waveform_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_waveform.png')
    plt.savefig(compare_waveform_path)
    #plt.show()

  except ValueError:
      print("Error in compare_waveform function")
  except Exception as e:
      print("Error in compare_waveform function; {0}".format(e))


# ***** Function to compare 2 loaded audio files and plot 2 waves only *****
def compare_waveform_for_llm(y1,y2,sr,timestamp):

  try:

    # Create a figure with 3 subplots
    fig, axs = plt.subplots(2, 1, figsize=(15, 6))

    # Plot the first waveshow
    librosa.display.waveshow(y1, sr=sr, color='blue',ax=axs[0])
    axs[0].set_title('Original Song Waveform')

    # Plot the second waveshow
    librosa.display.waveshow(y2, sr=sr,  color='cyan',ax=axs[1])
    axs[1].set_title('User Song Waveform')

    plt.tight_layout()
    #compare_waveform_llm_path = "./data/output/feedbackfiles/compare_waveform_for_llm.png"
    #compare_waveform_llm_path = "./code/App/MusicApp/feedbackfiles/compare_waveform_for_llm.png"
    compare_waveform_llm_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_waveform_for_llm.png')
    plt.savefig(compare_waveform_llm_path)
    #plt.show()

  except ValueError:
      print("Error in compare_waveform function")
  except Exception as e:
      print("Error in compare_waveform function; {0}".format(e))

  return compare_waveform_llm_path

# ***** Function to compute the waveform enveloping points *****
def compute_envelope(x, win_len_sec=0.01, Fs=4000):
    try:
      win_len_half = round(win_len_sec * Fs * 0.5)
      N = x.shape[0]
      env = np.zeros(N)
      env_upper = np.zeros(N)
      env_lower = np.zeros(N)

      print("win_len_half",win_len_half)
      print("N",N)
      print("env",env)
      print("env_upper",env_upper)
      print("env_lower",env_lower)

      # This is where max and min are being calculated using Sliding Window approach
      for i in range(N):
          i_start = max(0, i - win_len_half)
          i_end = min(N, i + win_len_half)
          env[i] = np.amax(np.abs(x)[i_start:i_end])
          env_upper[i] = np.amax(x[i_start:i_end])
          env_lower[i] = np.amin(x[i_start:i_end])
      return env, env_upper, env_lower

    except ValueError:
      print("Error in compute_envelope function")
    except Exception as e:
      print("Error in compute_envelope function; {0}".format(e))

# ***** Function to plot the envelop of waveform *****
def compute_plot_envelope(x1,x2, win_len_sec, Fs, figsize=(15, 5), title='',timestamp=''):  #null is default 
    try:
      t1 = np.arange(x1.size)/Fs #np.arange is a function in the NumPy library that creates a NumPy array with evenly spaced values within a specified range.
      t2 = np.arange(x2.size)/Fs

      # Find the minimum length between t1 and t2
      min_len = min(len(t1), len(t2))

      # Truncate both arrays to the minimum length
      t1 = t1[:min_len]
      t2 = t2[:min_len]

      t = np.minimum(t1, t2) #Now both arrays are of the same length so minimum will work.

      #print("t1",t1)
      #print("t2",t2)
      #print("t",t)

      #env1, env_upper1, env_lower1 = compute_envelope(x1, win_len_sec=win_len_sec, Fs=Fs)
      fig = plt.figure(figsize=figsize)
      plt.plot(t, x1, color='cyan', label='Waveform')
      #plt.plot(t, env_upper, linewidth=2, color='cyan', label='Upper envelope')
      #plt.plot(t, env_lower, linewidth=2, color='cyan', label='Lower envelope')
      #plt.plot(t, env, linewidth=2, color='red', label='Magnitude envelope')

      env2, env_upper2, env_lower2 = compute_envelope(x2, win_len_sec=win_len_sec, Fs=Fs)
      #fig = plt.figure(figsize=figsize)
      plt.plot(t, x2, color='none', label='Waveform')
      plt.plot(t, env_upper2, linewidth=2, color='blue', label='Upper envelope')
      plt.plot(t, env_lower2, linewidth=2, color='blue', label='Lower envelope')
      #plt.plot(t, env, linewidth=2, color='red', label='Magnitude envelope')
      plt.title(title)
      plt.xlabel('Time (seconds)')
      plt.ylabel('Amplitude')
      plt.xlim([t[0], t[-1]])
      #plt.ylim([-0.7, 0.7])
      plt.legend(loc='lower right')
      #plt.savefig("./data/output/feedbackfiles/compute_plot_envelop.png")
      #plt.savefig("./code/App/MusicApp/feedbackfiles/compute_plot_envelop.png")
      compute_plot_envelop_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compute_plot_envelop.png')
      plt.savefig(compute_plot_envelop_path)

      #plt.show()
      #ipd.display(ipd.Audio(data=x, rate=Fs))
      return fig

    except ValueError:
      print("Error in compute_plot_envelope function")
    except Exception as e:
      print("Error in compute_plot_envelope function; {0}".format(e))

# ***** Function to compare chromagrams of 2 loaded audio files *****
def compare_chromagram(y1,y2,sr,timestamp):

    n_fft=2048
    hop_length=512
    # Create a figure with 3 subplots
    fig, axs = plt.subplots(2, 1, figsize=(15, 9))

    chromagram1 = librosa.feature.chroma_stft(y=y1, sr=sr, hop_length=hop_length,tuning=0, norm=10)
    #plt.figure(figsize=(20, 5))
    librosa.display.specshow(chromagram1, x_axis='time', y_axis='chroma', hop_length=hop_length, cmap='coolwarm',ax=axs[0])
    axs[0].set_title('Original Song')

    chromagram2 = librosa.feature.chroma_stft(y=y2, sr=sr, hop_length=hop_length,tuning=0, norm=20)
    #plt.figure(figsize=(20,5))
    img=librosa.display.specshow(chromagram2, x_axis='time', y_axis='chroma', hop_length=hop_length, cmap='coolwarm',ax=axs[1])
    axs[1].set_title('User Song')
    #compare_chroma_llm_path = './data/output/feedbackfiles/compare_chromagram.png'
    #compare_chroma_llm_path = './code/App/MusicApp/feedbackfiles/compare_chromagram.png'
    compare_chroma_llm_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_chromagram.png')

    plt.savefig(compare_chroma_llm_path)

    return chromagram1,chromagram2,compare_chroma_llm_path

#***** Function to plot Cost Matrix *****
def cost_matrix(chromagram1,chromagram2):

  try:
    hop_size=512
    sr=22050
    D, wp = librosa.sequence.dtw(X=chromagram1, Y=chromagram2,metric='cosine')  # Call dtw from librosa.sequence

    wp_s = np.asarray(wp) * hop_size / sr

    fig = plt.figure(figsize=(15, 9))
    fig, ax = plt.subplots(1, 1) # Create a figure and an axes object
    librosa.display.specshow(D, x_axis='time', y_axis='time',
                            cmap='coolwarm', hop_length=hop_size)
    #imax = ax.imshow(D, cmap=plt.get_cmap('coolwarm'),
                    #origin='lower', interpolation='nearest')#, aspect='auto')
    ax.plot(wp_s[:, 1], wp_s[:, 0], marker='.', color='r')
    plt.title('Warping Path on Acc. Cost Matrix $D$')
    plt.colorbar()

  except ValueError:
    print("Error in cost_matrix function")
  except Exception as e:
    print("Error in cost_matrix function; {0}".format(e))

# ***** Function2 to plot Dynamic Time Wrap *****
def plot_dtw2(y1,y2,dtw_distance):
  try:

    fig, (ax1, ax2) = plt.subplots(nrows=2, sharex=True, sharey=True, figsize=(8,4))

    n_fft = 4410
    hop_size = 2205
    sr=22050

    # Plot x_2
    librosa.display.waveshow(y1, sr=sr, ax=ax2)
    title_preparation = 'DTW Plot of Y1. DTW Distance between Y1 and Y2 is: '+ str(round(dtw_distance,2))
    ax2.set(title=title_preparation)

    # Plot x_1
    librosa.display.waveshow(y2, sr=sr, ax=ax1)
    ax1.set(title='DTW Plot of Y2')
    ax1.label_outer()

    x_1_chroma = librosa.feature.chroma_stft(y=y1, sr=sr, tuning=0, norm=2,
                                          hop_length=hop_size, n_fft=n_fft)
    x_2_chroma = librosa.feature.chroma_stft(y=y2, sr=sr, tuning=0, norm=2,
                                          hop_length=hop_size, n_fft=n_fft)
    D, wp = librosa.sequence.dtw(X=x_1_chroma, Y=x_2_chroma, metric='cosine')  # Call dtw from librosa.sequence
    wp_s = np.asarray(wp) * hop_size / sr

    n_arrows = 20
    for tp1, tp2 in wp_s[::len(wp_s)//n_arrows]:
        # Create a connection patch between the aligned time points
        # in each subplot
        con = ConnectionPatch(xyA=(tp1, 0), xyB=(tp2, 0),
                              axesA=ax1, axesB=ax2,
                              coordsA='data', coordsB='data',
                              color='r', linestyle='--',
                              alpha=0.5)
        con.set_in_layout(False)  # This is needed to preserve layout
        ax2.add_artist(con)

  except ValueError:
    print("Error in plot_dtw2 function")
  except Exception as e:
    print("Error in plot_dtw2 function; {0}".format(e))

#***** Function to plot Recurrance Matrix *****
def recurrence_matrix(chromagram1,chromagram2,timestamp):

  try:
    R1 = librosa.segment.recurrence_matrix(chromagram1, mode='affinity')
    R2 = librosa.segment.recurrence_matrix(chromagram2, mode='affinity')

    #plt.figure(figsize=(10,8))
    fig, axs = plt.subplots(2, 1, figsize=(10, 10))

    librosa.display.specshow(R1, y_axis='time', x_axis='time',ax=axs[0])
    axs[0].set_title('Original Song')
    librosa.display.specshow(R2, y_axis='chroma', x_axis='chroma',ax=axs[1])
    axs[1].set_title('User Song')
    #plt.show()
    #recmatrix_llm_path = './data/output/feedbackfiles/recurrence_matrix_llm.png'
    #recmatrix_llm_path = './code/App/MusicApp/feedbackfiles/recurrence_matrix_llm.png'
    recmatrix_llm_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'recurrence_matrix_llm.png')

    plt.savefig(recmatrix_llm_path)

  except ValueError:
    print("Error in recurrence_matrix function")
  except Exception as e:
    print("Error in recurrence_matrix function; {0}".format(e))

  return recmatrix_llm_path

# ***** Function to calculate  euclidean_distance of 2 loaded audio and 2 chromas. 
def euclidean_distance(x,y,chroma1,chroma2,duration,timestamp):

  try:

    euclidean_distance1 = np.linalg.norm(x - y)
    euclidean_distance2 = np.sqrt(np.sum((x - y)**2))

    euclidean_distance3 = np.linalg.norm(chroma1 - chroma2)
    euclidean_distance4 = np.sqrt(np.sum((chroma1 - chroma2)**2))

    #print("Euclidean distance per unit:", euclidean_distance1/duration)
    ed = "Euclidean distance per unit: "+str(round(euclidean_distance1/duration,2))
    #print(ed)
    #with open("./data/output/feedbackfiles/euclidean_distance.txt", "w") as file:
    #with open("./code/App/MusicApp/feedbackfiles/euclidean_distance.txt", "w") as file:

    euclidean_distance_path=os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'euclidean_distance.txt')
    with open(euclidean_distance_path, "w") as file:        
    # Write the output of the function to the file
      file.write(str(ed))
    #print("Euclidean distance 2 per unit:", euclidean_distance2/duration)
    #print("Euclidean distance chroma 3 per unit:", euclidean_distance3/duration)
    #print("Euclidean distance chroma 4 per unit:", euclidean_distance4/duration)

  except ValueError:
    print("Error in euclidean_distance function")
  except Exception as e:
    print("Error in euclidean_distance function; {0}".format(e))

# ***** Function to calculate cosine similarity *****
def square_rooted(x):
    return round(sqrt(sum([a*a for a in x])),3)

def cosine_similarity(x,y):
    numerator = sum(a*b for a,b in zip(x,y))
    denominator = square_rooted(x)*square_rooted(y) # This line was incorrectly indented
    return round(numerator/float(denominator),3)

# ***** Function to calculate DTW Distance between 2 chromas *****
def compare_chromagrams_dtw(chroma1, chroma2,duration):
    try:
      distance, _ = fastdtw(chroma1.T, chroma2.T)
      ret=distance/duration
      return ret
    except ZeroDivisionError:
      print("Error in compare_chromagrams_dtw function")
    except ValueError:
      print("Error in compare_chromagrams_dtw function")
    except Exception as e:
      print("Error in compare_chromagrams_dtw function; {0}".format(e))

#***** Function to calculate loudness of the song *****
def calculate_loudness(filename,originalORuser,timestamp):

  try:
    # Load audio file
    data, rate = librosa.load(filename)#sf.read(filename)
    # Calculate RMS amplitude
    rms_loudness = np.sqrt(np.mean(data**2))
    # Convert to dB
    #db = 20 * np.log10(rms_loudness)
    rms_loudness_db = 20 * np.log10(rms_loudness / 0.00002) #this gives better DB result of say 82 for violin rather than -11
    #print("RMS loudness:", round(rms_loudness_db,2), "dB")

    rms_loudness = librosa.power_to_db(data**2, ref=np.max) #This line is changed

    # Plot RMS
    plt.figure()
    plt.plot(rms_loudness) #This line is changed
    plt.xlabel("Time (frames)")
    plt.ylabel("RMS")
    title_preparation = originalORuser+' Recording: RMS Loudness of: '+str(round(rms_loudness_db,2))+' dB'
    plt.title(title_preparation)
    #pngfilepath = "./data/output/feedbackfiles/"+originalORuser+"_calculate_loudness.png"
    #pngfilepath = "./code/App/MusicApp/feedbackfiles/"+originalORuser+"_calculate_loudness.png"
    pngfilepath=os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+"_calculate_loudness.png")


    plt.savefig(pngfilepath)
    #plt.show()

  except ValueError:
    print("Error in calculate_loudness function")
  except Exception as e:
    print("Error in calculate_loudness function; {0}".format(e))

  return str(round(rms_loudness_db,2))+' dB'

# *****Function to Estimate the tempo/bpm of audio *****
def compare_bpm(filename1,filename2,print_or_plot,duration):

  try:
    sr=22050
    hop_length=512
    y1,sr = librosa.load(filename1,duration=duration)
    y2,sr = librosa.load(filename2,duration=duration)
    #***    hop size = 512, total frames = 837900, beat_frame is the beat nth window where a beat was observed ***
    #***    so 92 means 92*512 = 47104 frame which is 47104/22050 = 2.13623 second ***

    tempo, beat_frames = librosa.beat.beat_track(y=y1, sr=sr,hop_length=hop_length)
    tempo = int(round(tempo[0],2))

    if print_or_plot=='print':
      print('')
      print("Original Audio Estimated Tempo(BPM):",tempo)
      #print("Y1 Beat Frames:",beat_frames)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr,hop_length=hop_length)
    beat_times = np.round(beat_times, decimals=2) # round beat_times as it is a np array so did this way
    if print_or_plot=='print':
      print("Original Audio Beat Times in Sec",beat_times)

    #another way to find beats, tempo and onset frames
    onset_env = librosa.onset.onset_strength(y=y1, sr=sr,aggregate=np.median)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env,sr=sr)
    #print("Estimated tempo:BPM:",tempo)
    #print("Beat_Frames:",beats)

    if print_or_plot=='plot':

      fig, ax = plt.subplots(nrows=2, ncols=2,sharex=True,figsize=(15,10))
      times = librosa.times_like(onset_env, sr=sr, hop_length=hop_length) # this gives TIMEstanp of each of total number of hop size windows
      #hop size = 512, total frames = 837900, do total times = 837900/512 = 1637
      #times[beats] gives those 44 time stamps from 1637 at which an average beat was noticed based on value

      M = librosa.feature.melspectrogram(y=y1, sr=sr, hop_length=hop_length)
      librosa.display.specshow(librosa.power_to_db(M, ref=np.max),
                              y_axis='mel', x_axis='time', hop_length=hop_length,
                              ax=ax[0][0])
      ax[0][0].label_outer()
      ax[0][0].set(title='Original Audio Mel spectrogram')
      title = "Original Audio Beats Onset. Actual BPM = "+str(tempo)
      ax[0][1].set(title=title)
      ax[0][1].plot(times, librosa.util.normalize(onset_env),
              label='Onset strength')
      ax[0][1].vlines(times[beats], 0, 1, alpha=0.5, color='r',
                linestyle='--', label='Beats')
      ax[0][1].legend()

    #+++++++++++++++++++++++++++ repeat for Y2 so that I can then plot

    tempo, beat_frames = librosa.beat.beat_track(y=y2, sr=sr,hop_length=hop_length)
    tempo = int(round(tempo[0],2))
    if print_or_plot=='print':
      print('')
      print("Recorded Audio Estimated tempo(BPM) :",tempo)
      #print("Y2 Beat Frames:",beat_frames)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr,hop_length=hop_length)
    beat_times = np.round(beat_times, decimals=2) # round beat_times as it is a np array so did this way
    if print_or_plot=='print':
      print("Recorded Audio Beat Times in Sec",beat_times)

    if print_or_plot=='plot':
      #hop_length = 512
      #fig, ax = plt.subplots(nrows=2, ncols=2,sharex=True,figsize=(15,10))
      times = librosa.times_like(onset_env, sr=sr, hop_length=hop_length) # this gives TIMEstanp of each of total number of hop size windows
      #hop size = 512, total frames = 837900, do total times = 837900/512 = 1637
      #times[beats] gives those 44 time stamps from 1637 at which an average beat was noticed based on value
      M = librosa.feature.melspectrogram(y=y1, sr=sr, hop_length=hop_length)
      librosa.display.specshow(librosa.power_to_db(M, ref=np.max),
                              y_axis='mel', x_axis='time', hop_length=hop_length,
                              ax=ax[1][0])
      ax[1][0].label_outer()
      ax[1][0].set(title='Recorded Audio Mel spectrogram')
      title = "Recorded Audio Beats Onset. Actual BPM = "+str(tempo)
      ax[1][1].set(title=title)

      ax[1][1].plot(times, librosa.util.normalize(onset_env),
              label='Onset strength')
      ax[1][1].vlines(times[beats], 0, 1, alpha=0.5, color='r',
                linestyle='--', label='Beats')
      ax[1][1].legend()

    #if print_or_plot=='plot':
      #plt.savefig('/content/drive/MyDrive/ws2025/code/compare_bpm.png')

  except ValueError:
    print("Error in compare_bpm function")
  except Exception as e:
    print("Error in compare_bpm function; {0}".format(e))

def note_detection(audio_file_path,expected_bpm,originalORuser,duration,timestamp):

  # Load the audio file
  y, sr = librosa.load(audio_file_path,duration=duration)
  #print(y.shape)

  #to calculate hop_length needed, divide total size by number of notes I expect in that duration
  #no of notes for full song (not initial 8) is factor of duration and bpm = total in sec (which is size/sr)/ bpm/60
  #for file size 264162 / 22050 = 11.98 sec / 60/120 = 24 so 24 notes
  #hop length = 261432/23
  #expected_bpm = 75 or 90 or 120
  #index1=audio_file_path.find('full-')
  #index2=audio_file_path.find('bpm')
  #print(index1)
  #print(index2)
  #expected_bpm = int(audio_file_path[index1+5:index2])
  #print(expected_bpm)
  file_size = y.size
  duration = file_size/sr
  number_of_notes = duration/60*expected_bpm
  #print(number_of_notes)
  # Compute the Chroma Short-Time Fourier Transform (chroma_stft)
  chromagram = librosa.feature.chroma_stft(y=y, sr=sr,hop_length=int(y.size/(number_of_notes-1)))
  chromagram=np.transpose(chromagram)
  #print('shape',chromagram.shape)
  #print(chromagram[0])
  #print(chromagram[1])
  #print(chromagram[2])
  #print(chromagram[3])
  #print(chromagram[4])
  #print(chromagram[5])
  #print(chromagram[6])
  #print(chromagram[7])
  #print(chromagram[8])
  # Calculate the mean chroma feature across time
  mean_chroma = np.argmax(chromagram, axis=1)
  #print(mean_chroma.shape)
  #print(mean_chroma)
  # Define the mapping of chroma features to keys
  chroma_to_key = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

  # Find the key by selecting the maximum chroma feature
  #estimated_key_index = np.argmax(mean_chroma)
  #print('estimated_key_index',estimated_key_index)
  estimated_key =[]
  for x in mean_chroma:
    if 0 <= x < len(chroma_to_key):  # Add boundary check before indexing
      estimated_key.append(chroma_to_key[x]+' ')
    else:
      estimated_key.append("Unknown" + " ")  # Handle cases outside the valid range

  # Print the detected key
  #print("Detected Key :", estimated_key)

  #print(len(estimated_key))
  #tempo, beat_frames = librosa.beat.beat_track(y=y, sr=22050,hop_length=512)
  #tempo = int(round(tempo[0],2))
  #bpm=tempo
  #divide_by=60/bpm
  #print("tempo before note_detection",tempo)
  divide_by=60/expected_bpm
  divisors = []
  r=int(len(estimated_key))
  for i in range(1,r+1):
    divisors.append(round(divide_by*i,2))
  #print("Beat Onset Times :",divisors)

  #print("Euclidean distance per unit:", euclidean_distance1/duration)
  dk = "Detected Key :"+str(estimated_key)
  bot= "Beat Onset Times :" + str(divisors)

  #txtfilepath = "./data/output/feedbackfiles/"+originalORuser+"_note_detection.txt"
  #txtfilepath = "./code/App/MusicApp/feedbackfiles/"+originalORuser+"_note_detection.txt"
  txtfilepath=os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+"_note_detection.txt")

  #print(ed)
  with open(txtfilepath, "w") as file:
  # Write the output of the function to the file
    file.write(str(dk))
    file.write("\n")
    file.write("\n")
    file.write(str(bot))
    file.write("\n")

  plt.figure(figsize=(12, 5))
  plt.bar(divisors, estimated_key)
  plt.gca().xaxis.set_major_formatter(plt.FormatStrFormatter('%.2f'))
  plt.scatter(divisors, estimated_key, marker='x', color='red')
  plt.xticks(divisors)  # Ensure all x-axis points are shown
  # Rotate x-axis labels vertically
  plt.xticks(rotation='vertical')
  #plt.plot(divisors, estimated_key,marker='x')
  plt.xlabel("beat Onset Time")
  plt.ylabel("Music Notes")
  title_preparation = originalORuser+' Recording: Notes played at beat onsets'
  plt.title(title_preparation)
  #pngfilepath = "./data/output/feedbackfiles/"+originalORuser+"_note_detection.png"
  #pngfilepath = "./code/App/MusicApp/feedbackfiles/"+originalORuser+"_note_detection.png"
  pngfilepath=os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+"_note_detection.png")

  plt.savefig(pngfilepath)

  #plt.show()
  return estimated_key,divisors

def note_prediction(audio_file_path,expected_bpm,originalORuser,duration,timestamp):

  estimated_key=[]
  estimated_key = main_prediction (audio_file_path,expected_bpm,originalORuser,duration,timestamp)
  divide_by=60/expected_bpm
  divisors = []
  r=int(len(estimated_key))
  for i in range(1,r+1):
    divisors.append(round(divide_by*i,2))
  #print("Beat Onset Times :",divisors)

  #print("Euclidean distance per unit:", euclidean_distance1/duration)
  dk = "Detected Key :"+str(estimated_key)
  bot= "Beat Onset Times :" + str(divisors)

  #txtfilepath = "./data/output/feedbackfiles/"+originalORuser+"_note_prediction.txt"
  #txtfilepath = "./code/App/MusicApp/feedbackfiles/"+originalORuser+"_note_prediction.txt"
  txtfilepath=os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+"_note_prediction.txt")

  #print(ed)
  with open(txtfilepath, "w") as file:
  # Write the output of the function to the file
    file.write(str(dk))
    file.write("\n")
    file.write("\n")
    file.write(str(bot))
    file.write("\n")

    plt.figure(figsize=(12, 5))
    plt.bar(divisors, estimated_key)
    plt.gca().xaxis.set_major_formatter(plt.FormatStrFormatter('%.2f'))
    plt.scatter(divisors, estimated_key, marker='x', color='red')
    plt.xticks(divisors)  # Ensure all x-axis points are shown
    # Rotate x-axis labels vertically
    plt.xticks(rotation='vertical')
    #plt.plot(divisors, estimated_key,marker='x')
    plt.xlabel("beat Onset Time")
    plt.ylabel("Music Notes")
    title_preparation = originalORuser+' Recording: Notes played at beat onsets'
    plt.title(title_preparation)
    #pngfilepath = "./data/output/feedbackfiles/"+originalORuser+"_note_prediction.png"
    #pngfilepath = "./code/App/MusicApp/feedbackfiles/"+originalORuser+"_note_prediction.png"
    pngfilepath=os.path.join(settings.FEEDBACK_FILE, str(timestamp),originalORuser+"_note_prediction.png")

    plt.savefig(pngfilepath)

  #plt.show()
  return estimated_key,divisors

def plot_cosine_similarity(y1,y2,timestamp):

  try:
    
    #I started getting value error only in plot cosine though other plots are similar code
    #it could exist I think if y1 y2 are of different lenght or one of it is zero so below is just to better handle code
    if len(y1) != len(y2):
      raise ValueError("y1-y2 not have same length.")
        
    if np.all(y1 == 0) or np.all(y2 == 0):
     raise ValueError("One of y1-y2 is all zeros, causing division by zero.")

    signal1=y1
    signal2 =y2

    def square_rooted(x):
      return round(sqrt(sum([a*a for a in x])),3)

    numerator = sum(a*b for a,b in zip(y1,y2))
    denominator = square_rooted(y1)*square_rooted(y2) # This line was incorrectly indented
    cosine_value= round(numerator/float(denominator),5)
    cosine_value_str= round(numerator/float(denominator),5)

    # Calculate overall cosine similarity between the two signals
    overall_similarity = 1 - cosine(signal1, signal2)

    # Calculate cosine similarity for each frame (e.g., every 512 samples)
    frame_size = 512
    num_frames = len(signal1) // frame_size
    frame_similarities = []
    for i in range(num_frames):
        start = i * frame_size
        end = (i + 1) * frame_size
        sim = 1 - cosine(signal1[start:end], signal2[start:end])
        frame_similarities.append(sim)

    print(f"Overall Cosine Similarity: {overall_similarity}")

    # Plot the signals and their cosine similarity
    plt.figure(figsize=(10, 3))
    plt.plot(frame_similarities, label='Frame-wise Cosine Similarity') #plot frame wise similarity
    plt.gca().yaxis.set_major_formatter(plt.FormatStrFormatter('%.15f'))
    plt.legend()
    title_preparation = 'Cosine Similarity Waveform: '+str(round(cosine_value_str,5))
    plt.title(title_preparation)
    plt.xlabel('Time')

    plt.tight_layout()
    #plt.savefig('./data/output/feedbackfiles/plot_cosine_similarity.png')
    #plt.savefig('./code/App/MusicApp/feedbackfiles/plot_cosine_similarity.png')
    
    pcsimilarity_path=os.path.join(settings.FEEDBACK_FILE, str(timestamp),"plot_cosine_similarity.png")
    
    print("pcsimilarity_path:",pcsimilarity_path)
    plt.savefig(pcsimilarity_path)
    print("saved")
    #plt.show()
  except ValueError as ve:
    print("Error in plot_cosine_similarity function")    
    print(f"ValueError: {ve}")
  except Exception as e:
    print("Error in plot_cosine_similarity function; {0}".format(e))
    print("cosine_value",cosine_value)
    print("cosine_value_str",cosine_value_str)    
  return cosine_value_str

def plot_euclidean_distance(y1, y2,timestamp):

  try:
    # Ensure both signals have the same length
    if len(y1) != len(y2):
        min_len = min(len(y1), len(y2))
        y1 = y1[:min_len]
        y2 = y2[:min_len]

    # Calculate Euclidean distance
    euclidean_dist = np.sqrt(np.sum((y1 - y2) ** 2))

    #print("Euclidean Distance:", euclidean_dist)

    # Plot Euclidean distance
    plt.figure(figsize=(10, 3))
    plt.plot(np.arange(len(y1)), np.abs(y1 - y2),color='green',  linestyle='dashed',linewidth=1, markersize=1)
    title_preparation = 'Euclidean Distance :: '+str(round(euclidean_dist,2))
    plt.title(title_preparation)
    plt.xlabel("Sample")
    plt.ylabel("Distance")

    plt.tight_layout()
    #plt.savefig('./data/output/feedbackfiles/plot_euclidean_distance.png')
    #plt.savefig('./code/App/MusicApp/feedbackfiles/plot_euclidean_distance.png')
    plot_euclidean_distance_path=os.path.join(settings.FEEDBACK_FILE, str(timestamp),"plot_euclidean_distance.png")
    plt.savefig(plot_euclidean_distance_path)
    #plt.show()

  except ValueError:
    print("Error in plot_euclidean_distance function")
  except Exception as e:
    print("Error in plot_euclidean_distance function; {0}".format(e))

  return euclidean_dist

def feedback_main(originalsongpath,usersongpath,expected_bpm,y_orig_trim,y_trimmed,userTrimDuration,timestamp):
  sr = 22050

  print('originalTrimsongpath',originalsongpath) #prints the path to the audio file
  print('usersongpath',usersongpath) #prints the path to the audio file
  print('y_orig_trim',y_orig_trim) #prints the path to the audio file
  print('y_trimmed',y_trimmed) #prints the path to the audio file
  print('userTrimDuration',userTrimDuration)
  print('timestamp in feedback_main',timestamp)
  originaltrimfile = originalsongpath
  usertrimfile = usersongpath
  y1 = y_orig_trim
  y2 = y_trimmed
  duration = userTrimDuration

  #calling compare waveform
  compare_waveform(y1,y2,sr,timestamp)

  compare_waveform_llm_path = compare_waveform_for_llm(y1,y2,sr,timestamp)
  print(compare_waveform_llm_path)

  #calling compute plot waveform
  Fs = 22050
  win_len_sec=0.05
  #commenting compute plot part as its timeconsuming upto 3mins
  #fig = compute_plot_envelope(y1,y2, win_len_sec=win_len_sec, Fs=Fs, title='Plot of a signal's envelope',timestamp)

  #calling compare_chromagram(y1,y2,sr) and getting result in chromagram1 and chromagram2
  chromagram1,chromagram2,compare_chroma_llm_path = compare_chromagram(y1,y2,sr,timestamp)

  #calling accumulated cost matrix funciton
  cost_matrix(chromagram1,chromagram2)
  #cost_matrix_path = './data/output/feedbackfiles/cost_matrix.png'
  #cost_matrix_path = './code/App/MusicApp/feedbackfiles/cost_matrix.png'
  cost_matrix_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cost_matrix.png')
  plt.savefig(cost_matrix_path)

  # calling function to find DTW based on chromas
  dtw_distance = compare_chromagrams_dtw(chromagram1, chromagram2,duration)
  #print(f"DTW distance: {dtw_distance}")

  #calling plot of DTW2
  plot_dtw2(y1,y2,dtw_distance)
  #dtw_path = './data/output/feedbackfiles/dtw.png'
  #dtw_path = './code/App/MusicApp/feedbackfiles/dtw.png'   
  dtw_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'dtw.png')

  plt.savefig(dtw_path)

  #calling recurrance matrix
  recmatrix_llm_path = recurrence_matrix(chromagram1,chromagram2,timestamp)
  print(recmatrix_llm_path)

  #calling compare bpm to plot
  print ("calling compare bpm to plot")
  compare_bpm(originaltrimfile,usertrimfile,'plot',duration)
  #plt.savefig('./data/output/feedbackfiles/compare_bpm.png')
  #plt.savefig('./code/App/MusicApp/feedbackfiles/compare_bpm.png')
  compare_bpm_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_bpm.png')
  plt.savefig(compare_bpm_path)

  #calling euclidean distance plot function
  euclidean_dist_value = plot_euclidean_distance(y1, y2,timestamp)
  print("euclidean_dist_value:",euclidean_dist_value)

  #Calling cosine similarity plot
  
  cosine_similarity_value = plot_cosine_similarity(y1,y2,timestamp)
  print("cosine_similarity_value",cosine_similarity_value)

  rms_loudness_orig= calculate_loudness(originaltrimfile,'Original',timestamp)
  rms_loudness_user = calculate_loudness(usertrimfile,'User',timestamp)

  #calling note detection function
  initiallist1,beatonset_orig =note_detection(originaltrimfile,expected_bpm,'Original',duration,timestamp)
  initiallist2,beatonset_user =note_detection(usertrimfile,expected_bpm,'User',duration,timestamp)

  #calling note prediction function
  predlist1,predonset_orig =note_prediction(originaltrimfile,expected_bpm,'Original',duration,timestamp)
  predlist2,predonset_user =note_prediction(usertrimfile,expected_bpm,'User',duration,timestamp)

  print(initiallist1)
  print(beatonset_orig)

  print(initiallist2)
  print(beatonset_user)

  shift_one_fwd_list2=initiallist2.copy()
  shift_one_back_list2=initiallist2.copy()

  shift_one_fwd_list2.insert(0, initiallist2[0])
  shift_one_back_list2.pop(0)

  def compare_lists(list1, list2):
    # Check which list is shorter
    if len(list1) < len(list2):
    # Add elements to list1
      list1.extend([None] * (len(list2) - len(list1)))
    else:
    # Add elements to list2
      list2.extend([None] * (len(list1) - len(list2)))

    # Create a DataFrame from the lists
    df = pd.DataFrame({'Original Notes': list1, 'User Notes': list2})
    df = df.rename_axis("Index")
    #print(df)
    #df.to_csv('./data/output/feedbackfiles/df_original_user_notes.txt', sep='\t', index=True)
    #df.to_csv('./code/App/MusicApp/feedbackfiles/df_original_user_notes.txt', sep='\t', index=True)
    
    df_original_user_notes_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'df_original_user_notes.txt')
    df.to_csv(df_original_user_notes_path, sep='\t', index=True)

    #create 2 empty lists to store index for new difference list1 and index for new difference list2
    indexfordifference1 = []
    indexfordifference2 = []

    #compare elements of list1 and list2 and if different then store the index in indexfordifferences1
    #also when i>0 means 2nd element onwards, when there is a difference, also store previous index and current
    #becasue of storing prev and current, this list will be a list of tuples

    for i, (element1, element2) in enumerate(zip(list1, list2)):
      if element1 != element2:
        indexfordifference1.append(i)
        if i>0:
          indexfordifference2.append((i-1,i))

    #print(indexfordifference1)
    #print(indexfordifference2)

    #these few lines are to convert the tuple to a list of distinct elements
    list_of_tuples = indexfordifference2
    distinctindexfordifference2 = []

    for tup in list_of_tuples:
        for element in tup:
            if element not in distinctindexfordifference2:
                distinctindexfordifference2.append(element)

    #now I have distinct list of indexes for my 2nd list
    #print(distinctindexfordifference2)  # Output: [1, 2, 3, 4]

    #now just convert the indexes into actual values and form 2 difference lists
    difference_list1=[]
    for i in indexfordifference1:
      difference_list1.append((list1[i]))
    #print(difference_list1)

    difference_list2=[]
    for i in distinctindexfordifference2:
      difference_list2.append((list1[i]))
    #print(difference_list2)

    return difference_list1,difference_list2

  diff_list1,diff_list11 = compare_lists(initiallist1,initiallist2)
  diff_list2,diff_list22 = compare_lists(initiallist1,shift_one_fwd_list2)
  diff_list3,diff_list33 = compare_lists(initiallist1,shift_one_back_list2)

  #Find the list with minimum length
  lists = {"diff_list1": diff_list1, "diff_list2": diff_list2, "diff_list3": diff_list3}
  min_list_name = min(lists, key=lambda x: len(lists[x]))
  print(min_list_name)

  match min_list_name:
    case "diff_list1":
        min_list_name = diff_list1
        min_list_name_return1 = diff_list1
        min_list_name_return2 = diff_list11
    case "diff_list2":
        min_list_name = diff_list2
        min_list_name_return1 = diff_list2
        min_list_name_return2 = diff_list22
    case "diff_list3":
        min_list_name = diff_list3
        min_list_name_return1 = diff_list3
        min_list_name_return2 = diff_list33

  print(min_list_name)

  NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
  #initiallist1 = [item.strip() for item in initiallist1] #remove 1 space at end of each element #this errored once when list had a None type so updated
  initiallist1 = [item.strip() if item is not None else '' for item in initiallist1] #remove 1 space at end of each element

  #min_list_name = [item.strip() for item in min_list_name] #remove 1 space at end of each element. #this errored once when list had a None type so updated
  min_list_name = [item.strip() if item is not None else '' for item in min_list_name] #remove 1 space at end of each element

  original_notes_count =[initiallist1.count(x) for x in NOTES] #count of initial.count(each element) where each element in NOTES
  difference_notes_count =[min_list_name.count(x) for x in NOTES]

  # Create a DataFrame from the lists
  df = pd.DataFrame({'Notes': NOTES, 'Count of Original Notes': original_notes_count,'Count of Incorrect Notes': difference_notes_count})
  df = df.rename_axis("Index")

  #print(df)
  #df.to_csv('./data/output/feedbackfiles/df_user_incorrect_notes.txt', sep='\t', index=True)
  #df.to_csv('./code/App/MusicApp/feedbackfiles/df_user_incorrect_notes.txt', sep='\t', index=True)

  df_user_incorrect_notes_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'df_user_incorrect_notes.txt')
  df.to_csv(df_user_incorrect_notes_path, sep='\t', index=True)


  #image1_path = "./data/output/feedbackfiles/posture1.jpg"
  #output1_path = "./data/output/feedbackfiles/cartoon_posture1.jpg" 
  #cartoonize_image(image1_path, output1_path)
  #image2_path = "./data/output/feedbackfiles/posture2.jpg"
  #output2_path = "./data/output/feedbackfiles/cartoon_posture2.jpg" 
  #cartoonize_image(image2_path, output2_path)
  #image3_path = "./data/output/feedbackfiles/posture3.jpg"
  #output3_path = "./data/output/feedbackfiles/cartoon_posture3.jpg" 
  #cartoonize_image(image3_path, output3_path)
  #image4_path = "./data/output/feedbackfiles/posture4.jpg"
  #output4_path = "./data/output/feedbackfiles/cartoon_posture4.jpg" 
  #cartoonize_image(image4_path, output4_path)

  '''
  image1_path = "./code/App/MusicApp/feedbackfiles/posture1.jpg"
  output1_path = "./code/App/MusicApp/feedbackfiles/cartoon_posture1.jpg" 
  cartoonize_image(image1_path, output1_path)
  image2_path = "./code/App/MusicApp/feedbackfiles/posture2.jpg"
  output2_path = "./code/App/MusicApp/feedbackfiles/cartoon_posture2.jpg" 
  cartoonize_image(image2_path, output2_path)
  image3_path = "./code/App/MusicApp/feedbackfiles/posture3.jpg"
  output3_path = "./code/App/MusicApp/feedbackfiles/cartoon_posture3.jpg" 
  cartoonize_image(image3_path, output3_path)
  image4_path = "./code/App/MusicApp/feedbackfiles/posture4.jpg"
  output4_path = "./code/App/MusicApp/feedbackfiles/cartoon_posture4.jpg" 
  cartoonize_image(image4_path, output4_path)
  '''
  
  image1_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'posture1.jpg')
  output1_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture1.jpg')
  cartoonize_image(image1_path, output1_path)
  image2_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'posture2.jpg')
  output2_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture2.jpg')
  cartoonize_image(image2_path, output2_path)
  image3_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'posture3.jpg')
  output3_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture3.jpg')
  cartoonize_image(image3_path, output3_path)
  image4_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'posture4.jpg')
  output4_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture4.jpg')
  cartoonize_image(image4_path, output4_path)

  #print('shift_one_fwd_list2',shift_one_fwd_list2)
  #print('shift_one_back_list2',shift_one_back_list2)
  #print('diff_list1',diff_list1)
  #print('diff_list11',diff_list11)
  #print('diff_list2',diff_list2)
  #print('diff_list22',diff_list22)
  #print('diff_list3',diff_list3)
  #print('diff_list33',diff_list33)

  return euclidean_dist_value,cosine_similarity_value,rms_loudness_orig,rms_loudness_user,initiallist1,beatonset_orig,initiallist2,beatonset_user,min_list_name_return1,min_list_name_return2,compare_waveform_llm_path,compare_chroma_llm_path,dtw_path,cost_matrix_path,recmatrix_llm_path