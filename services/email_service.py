
import os
import base64
import traceback
from typing import Optional, List

import requests

from app.utils.tls import TLSAdapter


def send_email(
    recipient: str,
    subject: str,
    body: str,
    html: bool = False,
    attachments: Optional[List[str]] = None,
    reply_to: Optional[str] = None,
) -> bool:

    try:
        api_key = os.getenv("RESEND_API_KEY")

        if not api_key:
            print("RESEND_API_KEY missing")
            return False

        sender = os.getenv("EMAIL_SENDER")

        if not sender:
            print("EMAIL_SENDER missing")
            return False

        payload = {
            "from": sender,
            "to": [recipient],
            "subject": subject,
            "reply_to": reply_to or os.getenv(
                "DEFAULT_REPLY_TO",
                sender
            ),
        }

        if html:
            payload["html"] = body
        else:
            payload["text"] = body

        if attachments:
            payload["attachments"] = []

            for path in attachments:
                if not os.path.isfile(path):
                    print(f"Attachment missing: {path}")
                    continue

                with open(path, "rb") as file:
                    payload["attachments"].append({
                        "filename": os.path.basename(path),
                        "content": base64.b64encode(
                            file.read()
                        ).decode("utf-8")
                    })

        session = requests.Session()
        session.mount("https://", TLSAdapter())

        response = session.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            json=payload,
            timeout=20
        )

        if response.status_code >= 400:
            print("Resend error:", response.status_code, response.text)
            return False

        return True

    except requests.exceptions.Timeout:
        print("Email timeout")
        return False

    except Exception as error:
        print("SEND EMAIL ERROR:", error)
        traceback.print_exc()
        return False
