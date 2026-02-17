from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from email.mime.image import MIMEImage
import datetime
from pathlib import Path

def SEND_OTP_EMAIL(sub: str, email: str, otp: str) -> None:
    subject = sub
    from_email = settings.EMAIL_HOST_USER  # or settings.DEFAULT_FROM_EMAIL
    to = [email]
    logo_cid = "company_icon"

    # Render HTML content
    html_content = render_to_string('otp_email.html', {
        'otp': otp,
        'year': datetime.datetime.now().year,
        'logo_cid': logo_cid,
    })

    # Plain text fallback (for email clients that don't support HTML)
    text_content = f"Your OTP is: {otp}"

    # Create email
    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")

    # Attach inline company icon for HTML email
    logo_path = Path(settings.BASE_DIR) / "icon.png"
    if logo_path.exists():
        with open(logo_path, "rb") as logo_file:
            logo = MIMEImage(logo_file.read())
            logo.add_header("Content-ID", f"<{logo_cid}>")
            logo.add_header("Content-Disposition", "inline", filename="icon.png")
            msg.attach(logo)

    msg.send(fail_silently=False)
    
