# Purpose: Consolidating the Import of required python libraries in single file


# pip install pyfirmata


import glob
import matplotlib.pyplot as plt
import os

os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
from matplotlib.image import imread
from IPython.display import HTML, Javascript, Audio, display
import base64

# pip install pydub
from pydub import AudioSegment

# pip install SpeechRecognition
import speech_recognition as sr

# pip install librosa
import librosa
import soundfile as sf
import numpy as np
import librosa.display
import warnings

warnings.filterwarnings("ignore")
# pip install pyloudnorm
import pyloudnorm as pyln
import datetime
import pytz

# pip install gtts
from gtts import gTTS
import smtplib
from email.message import EmailMessage
import re
from IPython.display import clear_output
import matplotlib
from math import *

# pip install fastdtw
from fastdtw import fastdtw
from matplotlib.patches import ConnectionPatch

# pip install canvas
# from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image
from scipy.spatial.distance import cosine
import pandas as pd
#import streamlit as st
import tensorflow as tf
from tensorflow import keras
import pickle
import logging
import markdown2

# from weasyprint import HTML,CSS
import markdown
from xhtml2pdf import pisa  #!after pip install xhtml2pdf
import markdown
from xhtml2pdf.default import DEFAULT_CSS
from textwrap import wrap
import openai
from openai import OpenAI
from io import BytesIO
import PyPDF2
import reportlab

# from js2py import eval_js
# import mediapipe as mp
import wave

# matplotlib.use("TkAgg")
# pip install natsort
from natsort import natsorted
from threading import Thread, Event
import warnings

warnings.filterwarnings("ignore")
# for noise_level
#import pyaudio
import time
import math
import audioop
import sounddevice as sd

# for posture_video
import cv2  # Import opencv
import csv
import warnings

warnings.filterwarnings("ignore")
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    ConfusionMatrixDisplay,
    mean_squared_error,
)  # Accuracy metrics
import matplotlib.pyplot as plt
from sklearn.preprocessing import OneHotEncoder
from threading import Thread, Event
import pandas as pd
import pickle
import time
import shutil

# for predict_note
from pydub import AudioSegment

# for inpurscreen
from PIL import Image
import threading
from threading import Thread

# for convert_md_to_pdf
import markdown
from xhtml2pdf import pisa
from xhtml2pdf.default import DEFAULT_CSS

# for blur_image
from PIL import Image, ImageFilter
