
import os
import html

from fastapi import APIRouter, HTTPException, status

from app.schemas.contact import ContactRequest, ContactResponse
from app.services.email_service import send_email


router = APIRouter(
    prefix="/contact",
    tags=["Contact"]
)


def build_admin_email(data: ContactRequest) -> str:

    name = html.escape(data.name)
    email = html.escape(str(data.email))
    subject = html.escape(data.subject)
    message = html.escape(data.message).replace("\n", "<br>")

    phone = html.escape(data.phone or "Not provided")
    company = html.escape(data.company or "Not provided")

    project_name = html.escape(
        os.getenv("PROJECT_NAME", "Website")
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6;">

        <h2>New Contact Form Submission</h2>

        <p>A new enquiry was submitted through {project_name}.</p>

        <p><strong>Name:</strong> {name}</p>
        <p><strong>Email:</strong> {email}</p>
        <p><strong>Phone:</strong> {phone}</p>
        <p><strong>Company:</strong> {company}</p>
        <p><strong>Subject:</strong> {subject}</p>

        <h3>Message</h3>
        <p>{message}</p>

    </body>
    </html>
    """


def build_confirmation_email(data: ContactRequest) -> str:

    name = html.escape(data.name)
    project_name = html.escape(
        os.getenv("PROJECT_NAME", "our website")
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6;">

        <h2>Thank you for contacting us!</h2>

        <p>Hello {name},</p>

        <p>
            We have successfully received your message through
            {project_name}.
        </p>

        <p>
            Thank you for reaching out. We will review your enquiry
            and get back to you using the contact details you provided.
        </p>

        <p>
            Kind regards,<br>
            Support Team
        </p>

        <p style="font-size: 12px; color: #777;">
            This is an automatic confirmation of your submission.
        </p>

    </body>
    </html>
    """


@router.post(
    "/submit",
    response_model=ContactResponse
)
def submit_contact(data: ContactRequest):

    admin_email = os.getenv("CONTACT_RECEIVER_EMAIL")

    if not admin_email:
        raise HTTPException(
            status_code=500,
            detail="Contact recipient is not configured."
        )

    # Send submitted information to the project owner.
    admin_sent = send_email(
        recipient=admin_email,
        subject=f"New Enquiry: {data.subject}",
        body=build_admin_email(data),
        html=True,
        reply_to=str(data.email)
    )

    # Send acknowledgement to the visitor.
    confirmation_sent = send_email(
        recipient=str(data.email),
        subject="We have received your message",
        body=build_confirmation_email(data),
        html=True
    )

    if not admin_sent and not confirmation_sent:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="We couldn't process your email requests. Please try again."
        )

    return ContactResponse(
        success=admin_sent,
        message=(
            "Your message has been submitted successfully."
            if admin_sent
            else "Your message confirmation could not be completed. Please try again."
        ),
        admin_notification_sent=admin_sent,
        confirmation_sent=confirmation_sent
    )
