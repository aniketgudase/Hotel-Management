from django.core.mail import send_mail
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_email_view(email):
    subject = "Your new order and payment is successful!"
    message = 'Stay awake and wait for your order and enjoy your meal!'
    from_email = 'kushaalanabur6@gmail.com'
    recipient_list = [email]

    # render HTML email from a template
    html_message = render_to_string('bill_invoice.html')
    plain_message = strip_tags(html_message)

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=False,
        )
        return HttpResponse("Email sent successfully.")
    except Exception as e:
        return HttpResponse(f"Error sending email: {str(e)}")