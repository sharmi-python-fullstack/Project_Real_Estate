# Email delivery setup

Booking acknowledgements and sold-property notifications are wired into the application.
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

When a customer books a property, they receive an acknowledgement. When an administrator changes that property's status to **Sold**, everyone who has enquired about that property receives a sold notice.
