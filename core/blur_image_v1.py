#Purpose: is to blur and cartoonize the image I take during video/posture prediction

#from importall import *
from PIL import Image,ImageFilter
import cv2

def blur_image(image_path, output_path, blur_radius=5):
    try:
        # Open the image
        original_image = Image.open(image_path)

        # Apply Gaussian Blur
        blurred_image = original_image.filter(ImageFilter.GaussianBlur(blur_radius))

        # Save the blurred image
        blurred_image.save(output_path)

        print("Image blurred successfully!")

    except Exception as e:
        print("Error blurring image:", e)

#image_path = "./data/output/feedbackfiles/posture1.jpg"
#output_path = "./data/output/feedbackfiles/posture1_blur.jpg"
#blur_radius = 5  # Adjust the blur intensity
#blur_image(image_path, output_path, blur_radius)

def cartoonize_image(image_path, output_path):
    """Cartoonizes an image and saves it to the specified path."""
    
    try:
        # Read the image
        img = cv2.imread(image_path)

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Apply median blur to reduce noise
        gray = cv2.medianBlur(gray, 5)

        # Detect edges 
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                    cv2.THRESH_BINARY, 9, 9)

        color = cv2.bilateralFilter(img, 10, 250, 250)

        # Combine the color image with the edges to create a cartoon effect
        cartoon = cv2.bitwise_and(color, color, mask=edges)

        # Save the cartoonized image
        cv2.imwrite(output_path, cartoon)
    except:
        print('no posture image')
#image_path = "./data/temp/frameforresearchpaper.jpg"
#output_path = "./data/temp/cartoon_frame.jpg" 
#cartoonize_image(image_path, output_path) #choosing cartoon over just blurr as I applied blurr in this funciton itself

#commenting as its only needed for individual testing of this function at time of writing
'''
image1_path = "./data/output/feedbackfiles/posture1.jpg"
output1_path = "./data/output/feedbackfiles/cartoon_posture1.jpg" 
cartoonize_image(image1_path, output1_path)
image2_path = "./data/output/feedbackfiles/posture2.jpg"
output2_path = "./data/output/feedbackfiles/cartoon_posture2.jpg" 
cartoonize_image(image2_path, output2_path)
image3_path = "./data/output/feedbackfiles/posture3.jpg"
output3_path = "./data/output/feedbackfiles/cartoon_posture3.jpg" 
cartoonize_image(image3_path, output3_path)
image4_path = "./data/output/feedbackfiles/posture4.jpg"
output4_path = "./data/output/feedbackfiles/cartoon_posture4.jpg" 
cartoonize_image(image4_path, output4_path)
'''