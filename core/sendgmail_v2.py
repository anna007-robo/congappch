# Purpose: This is to email feedback report from gmail account

# from importall import *

from email.message import EmailMessage
import smtplib
import os


def send_gmail(useremail, fileToAttach):

    # with open("./code/menu/gmailpassword.txt", 'r') as file:
    with open("./static/gmailpassword.txt", "r") as file:
        lines = file.readlines()

    # Check if the file is empty
    if not lines:
        print("Error: The password file is empty.")
        return

    password = lines[0]
    # print("opening password file:", password) #for debugging
    # Create the container email message.
    msg = EmailMessage()
    msg["Subject"] = (
        "SmartStrings: Violin Practice Feedback Report...<auto generated message>"
    )
    # me == the sender's email address
    # family = the list of all recipients' email addresses
    msg["From"] = "anusha.coding@gmail.com"  # Replace with your Gmail address
    msg["To"] = useremail
    msg.preamble = "You will not see this in a MIME-aware mail reader.\n"

    with open(fileToAttach, "rb") as fp:
        img_data = fp.read()
    msg.add_attachment(
        img_data, maintype="application", subtype="pdf"
    )  # my feedback report is a PDF file

    # using  Gmail's SMTP server.
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login("anusha.coding@gmail.com", password)
        s.send_message(msg)
        print("Email sent to :", useremail)


# commenting as below in only needed when debugging or testing this function separately
# fileToAttach = "./data/output/feedbackfiles/feedbackreport_20241231_184752_pst.pdf"
# send_gmail('anusha.coding@gmail.com',fileToAttach)
