import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

# --- CONFIGURATION (À remplir par vous) ---
fromEmail = 'noura.chninif2004@gmail.com' 
fromEmailPassword = 'pgizvcxdtmogfcha' # Ce n'est pas votre mot de passe habituel !
toEmail = 'noura.chninif2004@gmail.com' 

def sendEmail(image):
    try:
        msgRoot = MIMEMultipart('related')
        msgRoot['Subject'] = 'Alerte Sécurité - Groupe 4'
        msgRoot['From'] = fromEmail
        msgRoot['To'] = toEmail
        msgRoot.preamble = 'Mise à jour de la caméra de sécurité'

        msgAlternative = MIMEMultipart('alternative')
        msgRoot.attach(msgAlternative)
        
        # Message texte simple
        msgText = MIMEText('La caméra de sécurité a détecté un visage !')
        msgAlternative.attach(msgText)

        # Message avec l'image affichée
        msgText = MIMEText('<h2>Intrusion détectée !</h2><p>Voici une capture de la caméra :</p><img src="cid:image1">', 'html')
        msgAlternative.attach(msgText)

        # Attachement de l'image
        msgImage = MIMEImage(image)
        msgImage.add_header('Content-ID', '<image1>')
        msgRoot.attach(msgImage)

        # Connexion au serveur Gmail
        smtp = smtplib.SMTP('smtp.gmail.com', 587)
        smtp.starttls()
        smtp.login(fromEmail, fromEmailPassword)
        smtp.sendmail(fromEmail, toEmail, msgRoot.as_string())
        smtp.quit()
        print(">>> Succès : Email d'alerte envoyé !")
    except Exception as e:
        print(f">>> Erreur lors de l'envoi de l'email : {e}")