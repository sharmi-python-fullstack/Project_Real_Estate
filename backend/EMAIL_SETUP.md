# Email delivery setup

Every new inquiry receives an acknowledgement. Every time an administrator changes an inquiry stage, the customer receives the matching stage-update email.
For local development, messages are printed in the Django server terminal so no email is accidentally sent.

To send real email, set these environment variables in the same PowerShell session before starting Django:

```powershell
$env:EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
$env:EMAIL_HOST = 'smtp.your-provider.com'
$env:EMAIL_PORT = '587'
$env:EMAIL_HOST_USER = 'your-smtp-username'
$env:EMAIL_HOST_PASSWORD = 'your-smtp-password-or-app-password'
$env:EMAIL_USE_TLS = 'true'
$env:DEFAULT_FROM_EMAIL = 'Nelo Real Estates <noreply@yourdomain.com>'
```

Set these variables in **Render > your API service > Environment**, then save them and redeploy:

- `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`
- `EMAIL_HOST` and `EMAIL_PORT`
- `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` (normally an app password)
- `EMAIL_USE_TLS=true`
- `DEFAULT_FROM_EMAIL=Nelo Real Estates <noreply@yourdomain.com>`

## Brevo SMTP on Render

In Brevo, first authenticate your sending domain and add a transactional sender. Then open **SMTP & API > SMTP**, copy the SMTP login, and create an **SMTP key**. Do not use a Brevo API key for this SMTP configuration.

Add the following values to **Render > nelo-real-estates-api > Environment**:

```text
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_HOST_USER=<the SMTP login shown in Brevo>
EMAIL_HOST_PASSWORD=<your Brevo SMTP key>
EMAIL_USE_TLS=false
DEFAULT_FROM_EMAIL=Nelo Real Estates <a verified sender address>
```

Brevo documents ports 587 and 2525 as non-encrypted SMTP relay ports; its encrypted option is port 465. This project is ready for the simple port-587 configuration above. Keep `EMAIL_HOST_PASSWORD` private and enter it only in Render's encrypted environment-variable form.

## Managing the customer workflow

In Django Admin:

1. Open **Inquiry type options** to edit the five dropdown labels shown on the website: buying, selling, renting, scheduling a tour, and booking a property.
2. Open **Inquiries**, select a customer request, choose its stage, optionally add a stage note, and save. Available stages are New inquiry, Buying, Selling, Renting, Tour scheduled, Property booked, Completed, and Cancelled.
3. Open **Inquiry email templates** to edit the subject and body sent for each stage. The templates support `{customer_name}`, `{company_name}`, `{property_title}`, `{inquiry_type_label}`, `{stage_label}`, and `{note}`.

Changing a stage sends one email AND one mobile SMS to that inquiry's customer. Existing sold-property notices remain enabled when a property itself is marked Sold, sending both email and SMS updates.

## Mobile SMS notification setup

By default (`SMS_BACKEND=console`), mobile SMS updates are logged to the server console and recorded in **Admin > Notification logs** as well as the registered user's **My Updates** modal.

To send real SMS messages to mobile numbers via Twilio, set these environment variables in PowerShell or in **Render > Environment**:

```text
SMS_BACKEND=twilio
TWILIO_ACCOUNT_SID=<your Twilio Account SID>
TWILIO_AUTH_TOKEN=<your Twilio Auth Token>
TWILIO_FROM_NUMBER=<your Twilio phone number e.g. +15551234567>
```

Or use **Brevo Transactional SMS** (using your Brevo API key):

```text
SMS_BACKEND=brevo
BREVO_API_KEY=<your Brevo v3 API key>
BREVO_SMS_SENDER=NeloEstates
```

Or use a generic webhook gateway by setting `SMS_BACKEND=webhook` and `SMS_WEBHOOK_URL=https://your-gateway-endpoint`.

## Optional Gemini LLM phrasing for Nelo AI Property Assistant

The AI Property Assistant runs deterministically against your live Django database and strictly refuses non-project questions. If you also want Gemini to polish responses (still strictly grounded in your database), set `GEMINI_API_KEY` in environment variables.
