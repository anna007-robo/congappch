#Purpose: This function takes all the individual comparison reports, technical feedbacks and summary report and consolidate into single pdf file

#from importall import *
from .convert_md_to_pdf_v1 import *
import os
import logging
import PyPDF2
import datetime
import pytz
import glob
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image
from textwrap import wrap
import reportlab

os.environ["PATH"] += os.pathsep + os.path.abspath(os.path.join(os.getcwd(), 'relative path of bin'))
# Set the logging level to WARNING
logger = logging.getLogger()
logger.setLevel(logging.WARNING)
from django.conf import settings #to access FEEDBACK_PATH


def generate_pdf_report(songChoice,userEmailForPrint,timestamp):

  #function to merge to PDFs
  def copy_pdf_page(source_pdf, source_page_num, target_pdf, target_page_num):

    try:
      with open(source_pdf, 'rb') as src_file, open(target_pdf, 'rb') as tgt_file:
          src_reader = PyPDF2.PdfReader(src_file)
          tgt_reader = PyPDF2.PdfReader(tgt_file)
          writer = PyPDF2.PdfWriter()

          # Add all pages from the target PDF to the writer
          for page in tgt_reader.pages:
              writer.add_page(page)
  
          # Insert the source page at the specified location
          writer.insert_page(src_reader.pages[source_page_num - 1], target_page_num - 1)

          # Write the merged PDF to a new file
          with open(target_pdf, 'wb') as output_file:
              writer.write(output_file)
    except:
      print('could not copy pdf:',source_pdf)

  def get_current_time_pst():

    """Gets the current time in PST."""
    pst = pytz.timezone('America/Los_Angeles')
    now = datetime.datetime.now(pst)
    return now.strftime("%m%d%Y_%H%M%S_pst"),now.strftime("%m-%d-%Y")

  def add_timestamp_to_filename(filename):
    """Adds the current PST timestamp to the filename."""
    time_stamp,time_stamp_pst = get_current_time_pst()
    base, ext = os.path.splitext(filename)
    return f"{base}_{time_stamp}{ext}"

  
  response_sum_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response_sum.md')
  response_sum_star = os.path.join(settings.FEEDBACK_FILE, str(timestamp))
  
  #if os.path.exists("./code/App/MusicApp/feedbackfiles/response_sum.md"): # check if atleast one file exists means open ai returned
  #  files = glob.glob("./code/App/MusicApp/feedbackfiles/response*.md")
  if os.path.exists(response_sum_path): # check if atleast one file exists means open ai returned
    files = glob.glob(response_sum_star+"/response*.md")
  
    files.sort()
    for filename in files:
      filename=(filename.replace('\\', '/')) 
      print("filename :",filename)
      print('1',filename.split("/")[-1])
      print('2',filename.split(".")[0])
      print(filename.split("/")[-1].split(".")[0])
      markdown_file=filename
      pdf_file=(filename.replace("md", "pdf"))    #filename.split(".")[0]+".pdf"
      print("markdown_file ",markdown_file)
      print("pdf_file ",pdf_file)
      convert_md_to_pdf(markdown_file, pdf_file, font_family='Helvetica', font_size='10pt')
  else:
    print("No Markdown (.md) file found")

  #start generating PDF
  #newfilename = add_timestamp_to_filename("./code/App/MusicApp/feedbackfiles/feedbackreport.pdf")
  newfilename = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'feedbackreport.pdf')


  # Create a PDF canvas using the fully qualified name
  c = reportlab.pdfgen.canvas.Canvas(newfilename, pagesize=letter)
  # Use setStrokeColorRGB and setFillColorRGB to set colors:
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(3)
  c.rect(50, 50, 510, 700, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  logo = Image.open("./static/images/logo2.png")
  c.drawImage("./static/images/logo2.png", 150, 250, width=300, height=300,preserveAspectRatio=True)
  # Specify the x and y coordinates for the text
  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  c.drawString(70, 650 , "Feedback Report for your Violin") #Example coordinates, adjust as needed
  if songChoice=='hungarian':
    songChoiceSong='Hungarian Dance'
  elif songChoice=='london':
    songChoiceSong='London Bridge'
  elif songChoice=='ode':
    songChoiceSong='Ode to Joy'
  elif songChoice.strip()=='twinkle':
    songChoiceSong='Twinkle Twinkle'
  header_text = 'Recording of song "'+songChoiceSong+ '"'
  c.drawString(70, 610 ,header_text) #Example coordinates, adjust as needed
  c.setFont("Helvetica", size=20) # Added font name "Helvetica"
  c.drawString(70, 190 , "Created By: SmartStrings")
  time_stamp,time_stamp_pst = get_current_time_pst()
  c.drawString(70, 150 , "Date: "+str(time_stamp_pst)) #Example coordinates, adjust as needed

  c.setFont("Helvetica", size=20) # Added font name "Helvetica"
  if userEmailForPrint =='EmailNotShared@gmail.com' or len(userEmailForPrint)==0:
    c.drawString(70, 110 , "Unique Session Id: "+str(timestamp))
  else:
    c.setFillColorRGB(0, 0, 1)  # Set color to blue (RGB: 0, 0, 1)
    c.drawString(70, 110 , "Emailed To: "+str(userEmailForPrint))
    c.setFillColorRGB(0, 0, 0)  # Set color to back to black
    c.drawString(70, 70 , "Unique Session Id: "+str(timestamp))

  c.showPage()

  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  text = "Section-1: Feedback Summary"
  x = 50
  y = 400
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  c.showPage()

 #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  text = "Section-2: Feedback on Posture"
  x = 50
  y = 400
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  c.showPage()

  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  #with open("./data/output/posture_percentage.txt", 'r') as file:
  #with open("./code/App/MusicApp/feedbackfiles/good_percentage_single.txt", 'r') as file:
  good_percentage_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'good_percentage_single.txt')
  
  try:
    with open(good_percentage_path, 'r') as file:
      posture = file.readlines()
      posture=str(posture[-1])
  except:
    posture=''  # I am putting except as sometimes when I etest directly on practice screen without first prediction screen, there is no geed_percentage text file
    
  text = "Here are some of your posture positions. You had a great posture "+posture+"% of the observed duration."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  

  text2 = "Good Posture Images"
  text3 = "Bad Posture Images"
  c.drawString(100,570, text2)
  c.drawString(350,570, text3)
  
  #for wssef demo I am not printing any image in report as there is no easy provision for any consent signoff 
  '''
  try:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 50, 50, width=250, height=250)
  except:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 50, 50, width=250, height=250)
  try:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 50, 300, width=250, height=250)
  except:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 50, 300, width=250, height=250)
  try:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 300, 50, width=250, height=250)
  except:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 300, 50, width=250, height=250)
  try:  
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 300, 300, width=250, height=250)
  except:
    image = Image.open("./code/App/MusicApp/feedbackfiles/sample_posture.jpg")
    c.drawImage("./code/App/MusicApp/feedbackfiles/sample_posture.jpg", 300, 300, width=250, height=250)

  '''
  cartoon_path  = './static/sample_posture.jpg' #this is independent of user sesison so storing in static
  cartoon_path1 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture1.jpg')
  cartoon_path2 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture2.jpg')
  cartoon_path3 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture3.jpg')
  cartoon_path4 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cartoon_posture4.jpg')

  try:
    image = Image.open(cartoon_path1)
    c.drawImage(cartoon_path1, 50, 50, width=250, height=250)
  except:
    image = Image.open(cartoon_path)
    c.drawImage(cartoon_path, 50, 50, width=250, height=250)
  
  try:
    image = Image.open(cartoon_path2)
    c.drawImage(cartoon_path2, 50, 300, width=250, height=250)
  except:
    image = Image.open(cartoon_path)
    c.drawImage(cartoon_path, 50, 300, width=250, height=250)
  
  try:
    image = Image.open(cartoon_path3)
    c.drawImage(cartoon_path3, 300, 50, width=250, height=250)
  except:
    image = Image.open(cartoon_path)
    c.drawImage(cartoon_path, 300, 50, width=250, height=250)
  
  try:  
    image = Image.open(cartoon_path4)
    c.drawImage(cartoon_path4, 300, 300, width=250, height=250)
  except:
    image = Image.open(cartoon_path)
    c.drawImage(cartoon_path, 300, 300, width=250, height=250)
  

  c.showPage()

  ##############################################################################
  #After Feedback summary page, will insert the response_sum.pdf.
  #Next, will insert the response2.pdf.
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  text = "Section-3: Practice Suggestions"
  x = 50
  y = 400
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  c.showPage()

  ##############################################################################
  #Next, will insert the response3.pdf.
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  text = "Section-4: Technical Feedback"
  x = 50
  y = 400
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  c.showPage()

  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "For the USER Recording, here is the visual represenation of the detected notes at beat onsets."
  x = 50
  y = 750
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  #with open("./code/App/MusicApp/feedbackfiles/User_note_detection.txt", 'r') as file:
  User_note_detection_path  = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'User_note_detection.txt')
  print("User_note_detection_path",User_note_detection_path)
  with open(User_note_detection_path, 'r') as file:
    lines = file.readlines()
    extracted_data = []
    for line in lines:
      extracted_data.append(line.strip())
      #print("line-strip",line.strip())
      #print("line:",line)

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[0]
  x = 50
  y = 710
  width = 120
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[2]
  x = 50
  y = 630
  width = 90
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  
  #image = Image.open("./code/App/MusicApp/feedbackfiles/User_note_detection.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/User_note_detection.png", 21, 150, width=560, height=350)
  
  User_note_detection_path_img = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'User_note_detection.png')
  image = Image.open(User_note_detection_path_img)
  c.drawImage(User_note_detection_path_img, 21, 150, width=560, height=350)
  c.showPage()
  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "For the ORIGINAL Recording, here is the visual represenation of the detected notes at beat onsets."
  x = 50
  y = 750
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  #with open("./code/App/MusicApp/feedbackfiles/Original_note_detection.txt", 'r') as file:
  Original_note_detection_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'Original_note_detection.txt')
  with open(Original_note_detection_path, 'r') as file:
  
    lines = file.readlines()
    extracted_data = []
    for line in lines:
      extracted_data.append(line.strip())
      #print("line-strip",line.strip())
      #print("line:",line)

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[0]
  x = 50
  y = 710
  width = 120
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[2]
  x = 50
  y = 630
  width = 90
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  #image = Image.open("./code/App/MusicApp/feedbackfiles/Original_note_detection.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/Original_note_detection.png", 21, 150, width=560, height=350)
  Original_note_detection_path_img = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'Original_note_detection.png')
  
  image = Image.open(Original_note_detection_path_img)
  c.drawImage(Original_note_detection_path_img, 21, 150, width=560, height=350)
  c.showPage()

  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the audio recording in the form of a sound waveform. The overlap waveform is comparion of how well you played compared to original recording. The BLUE color waveform is of the ORIGINAL recording. The CYAN color waveform is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  compare_waveform_img = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_waveform.png')
  #image = Image.open("./code/App/MusicApp/feedbackfiles/compare_waveform.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/compare_waveform.png", 50, 50, width=500, height=600)
  image = Image.open(compare_waveform_img)
  c.drawImage(compare_waveform_img, 50, 50, width=500, height=600)
  c.showPage()

  ##############################################################################
  #Next, will insert the response4.pdf. - audio waveform comparison. Theory added after plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Chromagram comparison of how well you played compared to original recording. The Top BLUE color chroma is of the ORIGINAL recording. The bottom CYAN color chroma is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  compare_chromagram_img = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_chromagram.png')
  #image = Image.open("./code/App/MusicApp/feedbackfiles/compare_chromagram.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/compare_chromagram.png", 50, 50, width=500, height=600)
  image = Image.open(compare_chromagram_img)
  c.drawImage(compare_chromagram_img, 50, 50, width=500, height=600)
  c.showPage()

  #############################################################################
  #Next, will insert the response5.pdf. - audio chromagram comparison. Theory added after plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Cost Matrix comparison of how well you played compared to ORIGINAL recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  cost_matrix_img = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'cost_matrix.png')
  image = Image.open(cost_matrix_img)
  c.drawImage(cost_matrix_img, 50, 50, width=500, height=600)
  #image = Image.open("./code/App/MusicApp/feedbackfiles/cost_matrix.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/cost_matrix.png", 50, 50, width=500, height=600)

  c.showPage()

  #################################################################################
  #Next, will insert the response7.pdf. - Cost Matrix. Theory added After plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Dynamic Time Wrap comparison of how well you played compared to ORIGINAL recording. The BLUE color waveform is of the ORIGINAL recording. The CYAN color waveform is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  
  dtw_img_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'dtw.png')
  image = Image.open(dtw_img_path)
  c.drawImage(dtw_img_path, 50, 50, width=500, height=500)
  #image = Image.open("./code/App/MusicApp/feedbackfiles/dtw.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/dtw.png", 50, 50, width=500, height=500)
  c.showPage()

  #################################################################################
  #Next, will insert the response6.pdf. - DTW. Theory added After plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Recurrance Matrix comparison of how well you played compared to ORIGINAL recording. The top plot is of the ORIGINAL recording. The bottom plot is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  recurrence_matrix_llm_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'recurrence_matrix_llm.png')
  image = Image.open(recurrence_matrix_llm_path)
  c.drawImage(recurrence_matrix_llm_path, 50, 50, width=500, height=500)
  #image = Image.open("./code/App/MusicApp/feedbackfiles/recurrence_matrix_llm.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/recurrence_matrix_llm.png", 50, 50, width=500, height=500)

  c.showPage()

  #################################################################################
  #Next, will insert the response8.pdf. - Reccurance Matrix. Theory added After plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  
  #commenting compute plot as it is taking a lot of time like 2~3min to generate
  '''
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Compute Plot Envelop comparison of how well you played compared to original recording. The BLUE color waveform is of the ORIGINAL recording. The CYAN color waveform is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  image = Image.open("/content/drive/MyDrive/ws2025/code/feedbackfiles/compute_plot_envelop.png")
  c.drawImage("/content/drive/MyDrive/ws2025/code/feedbackfiles/compute_plot_envelop.png", 21, 150, width=560, height=350)
  c.showPage()
  '''
  ###############################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Beats Per Minutes comparison of how well you played compared to ORIGINAL recording. The top spectrogram and graph is of the ORIGINAL recording. The bottom spectrogram and graph is of USER recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  compare_bpm_img_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'compare_bpm.png')
  image = Image.open(compare_bpm_img_path)
  c.drawImage(compare_bpm_img_path, 50, 50, width=500, height=600)
  
  #image = Image.open("./code/App/MusicApp/feedbackfiles/compare_bpm.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/compare_bpm.png", 50, 50, width=500, height=600)
  c.showPage()

  ##############################################################################
  #Next, will insert the response1.pdf. - ED, CS, Loudenss. Theory added BEFORE plot
  #This will be done at the end by calling copy_pdf_page.
  #I cant call that now as I have not saved feedbackreport.pdf yet
  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Euclidean Distance of how well you played compared to ORIGINAL recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  
  plot_euclidean_distance_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'plot_euclidean_distance.png')

  #image = Image.open("./code/App/MusicApp/feedbackfiles/plot_euclidean_distance.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/plot_euclidean_distance.png", 21, 150, width=560, height=350)
  image = Image.open(plot_euclidean_distance_path)
  c.drawImage(plot_euclidean_distance_path, 21, 150, width=560, height=350)
  c.showPage()

  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Cosine Simularity of how well you played compared to ORIGINAL recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height


  plot_cosine_similarity_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'plot_cosine_similarity.png')

  if not os.path.exists(plot_cosine_similarity_path):
    print("setting plot_cosine_similarity_path to default path")
    plot_cosine_similarity_path=os.path.join(settings.STATICFILES_DIRS, 'sample_plot_csimilarity.png')

  #image = Image.open("./code/App/MusicApp/feedbackfiles/plot_cosine_similarity.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/plot_cosine_similarity.png", 21, 150, width=560, height=350)
  image = Image.open(plot_cosine_similarity_path)
  c.drawImage(plot_cosine_similarity_path, 21, 150, width=560, height=350)
  c.showPage()

  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here is the visual represenation of the Loudness and its RMS value. Top plot is of USER recording and bottom plot is of ORIGINAL recording."
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  User_calculate_loudness_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'User_calculate_loudness.png')
  Original_calculate_loudness_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'Original_calculate_loudness.png')

  #image = Image.open("./code/App/MusicApp/feedbackfiles/User_calculate_loudness.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/User_calculate_loudness.png", 50, 300, width=500, height=250)
  #image = Image.open("./code/App/MusicApp/feedbackfiles/Original_calculate_loudness.png")
  #c.drawImage("./code/App/MusicApp/feedbackfiles/Original_calculate_loudness.png", 50, 50, width=500, height=250)
  
  image = Image.open(User_calculate_loudness_path)
  c.drawImage(User_calculate_loudness_path, 50, 300, width=500, height=250)
  image = Image.open(Original_calculate_loudness_path)
  c.drawImage(Original_calculate_loudness_path, 50, 50, width=500, height=250)
  
  c.showPage()

  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "For the USER Recording, here is the visual represenation of the Pedicted notes at beat onsets."
  x = 50
  y = 750
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  
  User_note_prediction_text_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'User_note_prediction.txt')

  with open(User_note_prediction_text_path, 'r') as file:
    lines = file.readlines()
    extracted_data = []
    for line in lines:
      extracted_data.append(line.strip())
      #print("line-strip",line.strip())
      #print("line:",line)

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[0]
  x = 50
  y = 710
  width = 120
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[2]
  x = 50
  y = 630
  width = 90
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  User_note_prediction_img_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'User_note_prediction.png')

  image = Image.open(User_note_prediction_img_path)
  c.drawImage(User_note_prediction_img_path, 21, 150, width=560, height=350)
  c.showPage()
  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "For the ORIGINAL Recording, here is the visual represenation of the Predicted notes at beat onsets."
  x = 50
  y = 750
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  Original_note_prediction_text_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'Original_note_prediction.txt')

  with open(Original_note_prediction_text_path, 'r') as file:
    lines = file.readlines()
    extracted_data = []
    for line in lines:
      extracted_data.append(line.strip())
      #print("line-strip",line.strip())
      #print("line:",line)

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[0]
  x = 50
  y = 710
  width = 120
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  c.setFont("Helvetica", size=12) # Added font name "Helvetica"
  text = extracted_data[2]
  x = 50
  y = 630
  width = 90
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  Original_note_prediction_img_path = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'Original_note_prediction.png')

  image = Image.open(Original_note_prediction_img_path)
  c.drawImage(Original_note_prediction_img_path, 21, 150, width=560, height=350)
  c.showPage()

  #################################################################################

  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=28) # Added font name "Helvetica"
  text = "Section-5: Appendix"
  x = 50
  y = 400
  width = 75
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height
  c.showPage()

  #################################################################################
  c.setStrokeColorRGB(0, 0, 0)  # Set stroke color to red (RGB: 1, 0, 0)
  c.setLineWidth(1)
  c.rect(20, 20, 570, 760, fill=0, stroke=1)  # Draw the unfilled rectangle with red stroke

  c.setFont("Helvetica", size=16) # Added font name "Helvetica"
  text = "Here are some of the articles to read:"
  x = 50
  y = 750
  width = 65
  line_height = 20
  wrapped_lines = wrap(text, width=width)
  #print(wrapped_lines)
  for line in wrapped_lines:
    #print(line)
    c.drawString(x, y, line)
    y -= line_height

  #with open("./code/menu/articles.txt", 'r') as file:
  with open("./static/articles.txt", 'r') as file:
    lines = file.readlines()
    extracted_data = []
    for line in lines:
      extracted_data.append(line.strip())
      #print("line-strip",line.strip())
      #print("line:",line)

  c.setFont("Helvetica", size=10) # Added font name "Helvetica"

  x = 50
  y = 710
  width = 120
  line_height = 20

  for i in (0,1,2,3,4,5,6,7,8,9,10,11): #lines of article.txt
    text = extracted_data[i]
    wrapped_lines = wrap(text, width=width)
    #print(wrapped_lines)
    for line in wrapped_lines:
      #print(line)
      c.drawString(x, y, line)
      y -= line_height

  c.showPage()
  #################################################################################
  
  #Save the PDF
  c.save()
  print("Feedback Report generated at :",newfilename)

  '''
  #now I need to merge the OpenAi files into this report
  response_sum = "./code/App/MusicApp/feedbackfiles/response_sum.pdf"
  response1 = "./code/App/MusicApp/feedbackfiles/response1.pdf"
  response2 = "./code/App/MusicApp/feedbackfiles/response2.pdf"
  response3 = "./code/App/MusicApp/feedbackfiles/response3.pdf"
  response4 = "./code/App/MusicApp/feedbackfiles/response4.pdf"
  response5 = "./code/App/MusicApp/feedbackfiles/response5.pdf"
  response6 = "./code/App/MusicApp/feedbackfiles/response6.pdf"
  response7 = "./code/App/MusicApp/feedbackfiles/response7.pdf"
  response8 = "./code/App/MusicApp/feedbackfiles/response8.pdf"
  '''

  response_sum = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response_sum.pdf')
  response1 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response1.pdf')
  response2 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response2.pdf')
  response3 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response3.pdf')
  response4 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response4.pdf')
  response5 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response5.pdf')
  response6 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response6.pdf')
  response7 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response7.pdf')
  response8 = os.path.join(settings.FEEDBACK_FILE, str(timestamp), 'response8.pdf')

  target_pdf  = newfilename#"/content/drive/MyDrive/ws2025/code/feedbackfiles/feedbackreport_20241214_160559_pst.pdf"
  print('0')
  copy_pdf_page(response_sum, 1, target_pdf, 3)
  print('1')
  copy_pdf_page(response2, 1, target_pdf, 4)
  print('2')
  copy_pdf_page(response3, 1, target_pdf, 8)
  copy_pdf_page(response4, 1, target_pdf, 13)
  copy_pdf_page(response5, 1, target_pdf, 15)
  copy_pdf_page(response7, 1, target_pdf, 17)
  copy_pdf_page(response6, 1, target_pdf, 19)
  copy_pdf_page(response8, 1, target_pdf, 21)
  print('3')
  copy_pdf_page(response1, 1, target_pdf, 23)

  return newfilename

#commenting as its only needed for testing individual function
#newfilename = generate_pdf_report('twinkle',"",12324568768)
#print('newfilename',newfilename)